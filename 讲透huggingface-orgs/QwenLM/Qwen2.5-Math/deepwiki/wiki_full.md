# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Qwen2.5-Math repository, which contains specialized language models designed for mathematical reasoning. For information about specific model variants, see [Model Family](#2). For details on reasoning approaches, see [Reasoning Approaches](#3).

## Purpose and Scope

Qwen2.5-Math is a collection of mathematical large language models that excel at solving complex mathematical problems in both English and Chinese. The repository represents an upgrade from the previous Qwen2-Math series, expanding capabilities to:

- Support both Chain-of-Thought (CoT) and Tool-integrated Reasoning (TIR) approaches
- Handle mathematical problems in both English and Chinese languages
- Achieve state-of-the-art performance across various mathematical benchmarks

This repository is specifically designed for mathematical reasoning tasks and is not recommended for general-purpose use.

Sources: [README.md:21-35]()

## System Architecture

### High-Level Architecture
```mermaid
graph TD
    A["Qwen2.5-Math System"] --> B["Model Family"]
    A --> C["Reasoning Approaches"]
    A --> D["Evaluation Framework"]
    
    B --> B1["Base Models"]
    B --> B2["Instruction-Tuned Models"]
    B --> B3["Reward Model"]
    
    B1 --> B11["Qwen2.5-Math-1.5B"]
    B1 --> B12["Qwen2.5-Math-7B"]
    B1 --> B13["Qwen2.5-Math-72B"]
    
    B2 --> B21["Qwen2.5-Math-1.5B-Instruct"]
    B2 --> B22["Qwen2.5-Math-7B-Instruct"]
    B2 --> B23["Qwen2.5-Math-72B-Instruct"]
    
    B3 --> B31["Qwen2.5-Math-RM-72B"]
    
    C --> C1["Chain-of-Thought (CoT)"]
    C --> C2["Tool-integrated Reasoning (TIR)"]
    
    D --> D1["Evaluation Methods"]
    D --> D2["Answer Processing"]
    D --> D3["Benchmark Datasets"]
```

Sources: [README.md:21-35](), [README.md:161-180]()

## Model Variants and Capabilities

Qwen2.5-Math includes three types of models with specific use cases:

| Model Type | Variants | Primary Use Case | Inference Mode |
|------------|----------|------------------|----------------|
| Base Models | Qwen2.5-Math-1.5B<br>Qwen2.5-Math-7B<br>Qwen2.5-Math-72B | Few-shot inference<br>Starting point for fine-tuning | Few-shot CoT |
| Instruction-Tuned Models | Qwen2.5-Math-1.5B-Instruct<br>Qwen2.5-Math-7B-Instruct<br>Qwen2.5-Math-72B-Instruct | Zero-shot inference<br>Chat applications | Zero-shot CoT/TIR |
| Reward Model | Qwen2.5-Math-RM-72B | Ranking generated solutions<br>Used in RM@k evaluation | - |

Sources: [README.md:51-56]()

### Inference and Evaluation Workflow
```mermaid
flowchart LR
    A["Mathematical Problem"] --> B{"Model Type"}
    
    B -->|"Base Models"| C["Few-shot CoT"]
    B -->|"Instruction Models"| D["Zero-shot Inference"]
    
    D --> E{"Reasoning Approach"}
    
    E -->|"CoT"| F["Chain-of-Thought Reasoning"]
    E -->|"TIR"| G["Tool-integrated Reasoning"]
    
    F --> H["Generate Solutions"]
    G --> H
    
    H --> I{"Evaluation Method"}
    
    I -->|"Greedy"| J["Single Best Answer"]
    I -->|"Maj@k"| K["Majority Voting"]
    I -->|"RM@k"| L["Reward Model Ranking"]
    
    K --> M["Final Answer"]
    J --> M
    
    L --> N["Qwen2.5-Math-RM-72B"]
    N --> O["Score Solutions"]
    O --> P["Select Highest Score"]
    P --> M
```

Sources: [README.md:107-112](), [README.md:161-205]()

## Reasoning Approaches

Qwen2.5-Math supports two complementary reasoning approaches:

### Chain-of-Thought (CoT) Reasoning

Chain-of-Thought prompts the model to generate step-by-step reasoning to solve mathematical problems using natural language.

```mermaid
sequenceDiagram
    participant User
    participant Model as "Qwen2.5-Math Model"
    
    User->>Model: System: "Please reason step by step, and put your final answer within \boxed{}."
    User->>Model: User: "Find the value of x that satisfies the equation 4x+5 = 6x+7."
    Model->>Model: Generate step-by-step solution
    Model->>User: "To find the value of x...\n4x+5 = 6x+7\n...\nTherefore, x = \boxed{-1}"
```

Sources: [README.md:77-81]()

### Tool-integrated Reasoning (TIR)

Tool-integrated Reasoning enables the model to use external tools, particularly Python code, to solve mathematical problems.

```mermaid
sequenceDiagram
    participant User
    participant Model as "Qwen2.5-Math Model"
    participant Python as "Python Interpreter"
    
    User->>Model: System: "Please integrate natural language reasoning with programs to solve the problem..."
    User->>Model: User: "Find the value of x that satisfies the equation 4x+5 = 6x+7."
    Model->>Model: Generate Python code
    Model->>Python: Execute code
    Python->>Model: Return result
    Model->>User: "I'll solve this using Python:\n```python\n# 4x+5 = 6x+7\n# Move all terms with x to one side\n# 4x - 6x = 7 - 5\n# -2x = 2\n# x = -1\n```\nThe value of x is \boxed{-1}"
```

Sources: [README.md:84-87]()

## Evaluation Framework

Qwen2.5-Math includes a comprehensive evaluation framework adapted from [math-evaluation-harness](https://github.com/ZubinGou/math-evaluation-harness).

### Evaluation System Architecture
```mermaid
flowchart TD
    A["Evaluation Process"] --> B["run_eval_qwen2_math.sh"]
    B --> C["eval.sh"]
    C --> D["PROMPT_TYPE & MODEL_NAME_OR_PATH"]
    D --> E["Answer Extraction (parser.py)"]
    E --> F{"Evaluation Method"}
    
    F -->|"Greedy"| G["Single Generation Evaluation"]
    F -->|"Maj@k"| H["eval_maj_k_metrics()"]
    F -->|"RM@k"| I["eval_rm_k_metrics()"]
    
    H --> J["group_pred()"]
    J --> K["math_equal_timeout()"]
    
    I --> L["Qwen2.5-Math-RM-72B"]
    L --> M["Select Highest Scored Solution"]
    
    K --> N["Comparison with Ground Truth"]
    M --> N
    G --> N
    
    N --> O["Performance Metrics"]
```

Sources: [README.md:207-248]()

The evaluation framework uses various decoding strategies:

| Evaluation Method | Description | Use Case |
|-------------------|-------------|----------|
| Greedy | Single best answer from one generation | Fastest, baseline performance |
| Maj@k | Generate k solutions and select most common answer | Improves reliability through consensus |
| RM@k | Generate k solutions and select highest-scored solution | Highest accuracy for complex problems |

Sources: [README.md:107-112]()

## Performance Highlights

Qwen2.5-Math models demonstrate exceptional performance on mathematical benchmarks:

1. **Base Models**: Significant improvements over Qwen2-Math across all benchmarks, with gains of 5.4-6.3 points on MATH and 3.4-19.8 points on GaoKao Math QA.

2. **Instruction-Tuned Models**:
   - Qwen2.5-Math-72B-Instruct outperforms Qwen2-Math-72B-Instruct by an average of 4.4 and 6.1 points on English and Chinese benchmarks respectively
   - Achieves a score of 92.9 on MATH using TIR with RM@8
   - Even the 1.5B model achieves around 80 on MATH when using TIR

3. **Advanced Mathematical Competitions**:
   - On AIME 2024 (extremely difficult), Qwen2.5-Math-72B-Instruct solves 9 problems in CoT mode and 12 in TIR mode
   - With RM assistance, Qwen2.5-Math-7B-Instruct can solve up to 21 problems on AIME 2024

Sources: [README.md:162-205]()

## Technical Requirements

- `transformers>=4.37.0` (required because Transformers integrated Qwen2 codes since version 4.37.0)
- For evaluation: 
  - Various Python packages specified in requirements.txt
  - Specific versions required: vllm==0.5.1, transformers==4.42.3

Sources: [README.md:37-47](), [README.md:216-224]()

## Usage Overview

For detailed usage instructions, see [Usage Guide](#6). Below is a brief overview:

### Model Loading and Generation

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-72B-Instruct"
device = "cuda" # the device to load the model onto

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Add your prompt and generate responses
```

For the reward model, use:

```python
from transformers import AutoModel, AutoTokenizer
import torch

model = AutoModel.from_pretrained(
    "Qwen/Qwen2.5-Math-RM-72B", 
    device_map="auto", 
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
).eval()
```

Sources: [README.md:58-102](), [README.md:113-149]()

### Deployment Options

1. **Hugging Face Transformers**: Standard method shown above
2. **ModelScope**: Recommended for users in mainland China to avoid download issues
3. **Local Demo with Qwen-Agent**: Available for experiencing Tool-Integrated Reasoning capabilities locally

Sources: [README.md:152-157]()

---

# Page: Model Family

# Model Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Qwen2.5-Math model family, including base models, instruction-tuned models, and the reward model. For information about specific reasoning approaches used by these models, see [Reasoning Approaches](#3). For details on evaluation methods and performance metrics, see [Evaluation Framework](#5).

## Model Family Overview

The Qwen2.5-Math model family consists of specialized mathematical language models designed for solving complex mathematical problems in both English and Chinese. Unlike the previous Qwen2-Math series which only supported Chain-of-Thought (CoT) for English math problems, Qwen2.5-Math supports both CoT and Tool-integrated Reasoning (TIR) approaches in both languages.

### Model Family Architecture

```mermaid
graph TD
    QwenMathFamily["Qwen2.5-Math_Family"] --> BaseModels["Base_Models"]
    QwenMathFamily --> InstructModels["Instruction-Tuned_Models"]
    QwenMathFamily --> RewardModel["Reward_Model"]
    
    BaseModels --> Base15B["Qwen2.5-Math-1.5B"]
    BaseModels --> Base7B["Qwen2.5-Math-7B"]
    BaseModels --> Base72B["Qwen2.5-Math-72B"]
    
    InstructModels --> Instruct15B["Qwen2.5-Math-1.5B-Instruct"]
    InstructModels --> Instruct7B["Qwen2.5-Math-7B-Instruct"]
    InstructModels --> Instruct72B["Qwen2.5-Math-72B-Instruct"]
    
    RewardModel --> RM72B["Qwen2.5-Math-RM-72B"]
    
    Base15B -.-> Instruct15B
    Base7B -.-> Instruct7B
    Base72B -.-> Instruct72B
    Instruct72B -.-> RM72B
```

Sources: [README.md:22-26]()

## Base Models

Base models serve as the foundation of the model family and are primarily designed for few-shot inference and fine-tuning. These models are pre-trained on mathematical content and demonstrate strong mathematical reasoning capabilities.

### Base Model Variants

| Model | Parameters | Primary Use Case | Model Path Identifier |
|-------|------------|------------------|----------------------|
| Qwen2.5-Math-1.5B | 1.5 billion | Few-shot learning, Fine-tuning | `Qwen/Qwen2.5-Math-1.5B` |
| Qwen2.5-Math-7B | 7 billion | Few-shot learning, Fine-tuning | `Qwen/Qwen2.5-Math-7B` |
| Qwen2.5-Math-72B | 72 billion | Few-shot learning, Fine-tuning | `Qwen/Qwen2.5-Math-72B` |

Sources: [README.md:50-55]()

### Base Model Inference Pipeline

```mermaid
flowchart LR
    MathProblem["Mathematical_Problem"] --> ModelLoading["AutoModelForCausalLM.from_pretrained()"]
    ModelLoading --> Tokenization["tokenizer.encode()"]
    Tokenization --> Generation["model.generate()"]
    Generation --> Decoding["tokenizer.decode()"]
    Decoding --> AnswerExtraction["extract_answer()"]
```

Sources: [README.md:58-105]()

## Instruction-Tuned Models

Instruction-tuned models are derived from their respective base models and optimized for conversational interactions and zero-shot inference. These models understand and follow instructions better than base models, making them suitable for direct mathematical problem-solving without few-shot examples.

### Instruction Model Variants

| Model | Parameters | Primary Use Case | Model Path Identifier |
|-------|------------|------------------|----------------------|
| Qwen2.5-Math-1.5B-Instruct | 1.5 billion | Zero-shot inference | `Qwen/Qwen2.5-Math-1.5B-Instruct` |
| Qwen2.5-Math-7B-Instruct | 7 billion | Zero-shot inference | `Qwen/Qwen2.5-Math-7B-Instruct` |
| Qwen2.5-Math-72B-Instruct | 72 billion | Zero-shot inference | `Qwen/Qwen2.5-Math-72B-Instruct` |

Sources: [README.md:50-55]()

### Reasoning Approach Implementation

```mermaid
flowchart TD
    SystemPromptSelection["System_Prompt_Selection"] --> CoT["Chain-of-Thought"]
    SystemPromptSelection --> TIR["Tool-integrated_Reasoning"]
    
    CoT --> CoTPrompt["System_Message: 'Please reason step by step, and put your final answer within \\boxed{}'"]
    TIR --> TIRPrompt["System_Message: 'Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}'"]
    
    CoTPrompt --> ApplyChatTemplate["tokenizer.apply_chat_template()"]
    TIRPrompt --> ApplyChatTemplate
    
    ApplyChatTemplate --> ModelGenerate["model.generate()"]
    ModelGenerate --> AnswerExtraction["extract_answer()"]
```

Sources: [README.md:76-87]()

## Reward Model

The Qwen2.5-Math-RM-72B is a mathematical reward model based on Qwen2.5-Math-72B-Instruct. This model evaluates and ranks multiple solutions generated by other models, particularly useful for implementing the RM@k sampling strategy.

### Reward Model Architecture

```mermaid
flowchart TD
    RewardModel["Qwen2.5-Math-RM-72B"] --> ModelLoading["AutoModel.from_pretrained()"]
    ModelLoading --> TrustRemoteCode["trust_remote_code=True"]
    TrustRemoteCode --> ModelEval["model.eval()"]
    ModelEval --> ChatTemplate["tokenizer.apply_chat_template()"]
    ChatTemplate --> TokenizerEncode["tokenizer.encode()"]
    TokenizerEncode --> ModelForward["model()"]
    ModelForward --> SolutionScore["Solution_Score"]
```

Sources: [README.md:107-149]()

### RM@k Sampling Implementation

```mermaid
flowchart LR
    Problem["Mathematical_Problem"] --> GenerateSolutions["Generate_k_Solutions"]
    GenerateSolutions --> RewardModelScoring["Qwen2.5-Math-RM-72B"]
    RewardModelScoring --> ScoreSolutions["Score_Each_Solution"]
    ScoreSolutions --> SelectBest["Select_Highest_Scored_Solution"]
    SelectBest --> FinalAnswer["Final_Answer"]
```

Sources: [README.md:111]()

## Model Loading Requirements

The models require different GPU configurations based on their parameter count:

| Model | GPU Configuration | CUDA_VISIBLE_DEVICES | Evaluation Command |
|-------|-------------------|----------------------|-------------------|
| Qwen2.5-Math-1.5B-Instruct | Single GPU | `"0"` | `bash sh/eval.sh qwen25-math-cot Qwen/Qwen2.5-Math-1.5B-Instruct` |
| Qwen2.5-Math-7B-Instruct | Single GPU | `"0"` | `bash sh/eval.sh qwen25-math-cot Qwen/Qwen2.5-Math-7B-Instruct` |
| Qwen2.5-Math-72B-Instruct | Multiple GPUs | `"0,1,2,3"` | `bash sh/eval.sh qwen25-math-cot Qwen/Qwen2.5-Math-72B-Instruct` |

Sources: [README.md:234-247]()

## Model Selection Parameters

When selecting between models, consider the following generation parameters:

| Model | Reasoning Approach | Temperature | Top-p | Sampling Strategy |
|-------|-------------------|-------------|-------|-------------------|
| Qwen2.5-Math-Instruct models | CoT/TIR | 0.7 | 0.8 | maj@8, RM@8 |
| Qwen2-Math-Instruct models | CoT | 1.0 | 0.9 | maj@8, RM@8 |

Sources: [README.md:110-112]()

## Performance Comparison

The Qwen2.5-Math models demonstrate significant improvements over their Qwen2-Math predecessors on mathematical benchmarks.

### Base Models Performance Improvements

| Model | MATH Improvement | GaoKao Math QA Improvement |
|-------|------------------|----------------------------|
| Qwen2.5-Math-1.5B | +5.4 points | +3.4 points |
| Qwen2.5-Math-7B | +5.0 points | +12.2 points |
| Qwen2.5-Math-72B | +6.3 points | +19.8 points |

Sources: [README.md:162-169]()

### Instruction Models Performance on Key Benchmarks

| Model | MATH (CoT) | MATH (TIR with RM@8) | AIME 2024 (CoT) | AIME 2024 (TIR) |
|-------|------------|----------------------|-----------------|-----------------|
| Qwen2.5-Math-1.5B-Instruct | ~80 | ~80 | - | - |
| Qwen2.5-Math-7B-Instruct | 83.6 | 85.3 | - | 21 (with RM) |
| Qwen2.5-Math-72B-Instruct | High | 92.9 | 9 | 12 |

Sources: [README.md:175-205]()

The Qwen2.5-Math-72B-Instruct model outperforms the Qwen2-Math-72B-Instruct model by an average margin of 4.4 and 6.1 points on English and Chinese benchmarks respectively, establishing it as the current best open-source mathematical model available.

Sources: [README.md:175-182]()

---

# Page: Base Models

# Base Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the Qwen2.5-Math base models, which serve as the foundation of the Qwen2.5-Math model family. These models are designed specifically for mathematical reasoning tasks and are available in three parameter sizes: 1.5B, 7B, and 72B. For information about the instruction-tuned variants, see [Instruction-Tuned Models](#2.2), and for the reward model, see [Reward Model](#2.3).

## Overview

The Qwen2.5-Math base models are specialized large language models built for mathematical reasoning in both English and Chinese. Unlike general-purpose LLMs, these models have been optimized specifically for mathematical problem-solving capabilities through specialized pretraining and architecture design.

Base models are typically used for:
- Few-shot inference with Chain-of-Thought (CoT) prompting
- Serving as the starting point for fine-tuning custom mathematical models
- Research on mathematical reasoning capabilities

Sources: [README.md:22-26](), [README.md:55-56]()

## Model Architecture and Sizes

The Qwen2.5-Math base model family consists of three model sizes with different parameter counts:

```mermaid
graph TD
    A["Qwen2.5-Math Base Models"] --> B["Qwen2.5-Math-1.5B"]
    A --> C["Qwen2.5-Math-7B"]
    A --> D["Qwen2.5-Math-72B"]
    
    B --> E["1.5 billion parameters"]
    C --> F["7 billion parameters"]
    D --> G["72 billion parameters"]
    
    style A stroke-width:2px
    style B stroke-width:1px
    style C stroke-width:1px
    style D stroke-width:1px
```

**Base Model Relationship to Qwen2.5-Math Family:**

```mermaid
graph TD
    A["Qwen2.5-Math Family"] --> B["Base Models"]
    A --> C["Instruction-Tuned Models"]
    A --> D["Reward Model"]
    
    B --> B1["Qwen2.5-Math-1.5B"]
    B --> B2["Qwen2.5-Math-7B"]
    B --> B3["Qwen2.5-Math-72B"]
    
    C --> C1["Qwen2.5-Math-1.5B-Instruct"]
    C --> C2["Qwen2.5-Math-7B-Instruct"]
    C --> C3["Qwen2.5-Math-72B-Instruct"]
    
    D --> D1["Qwen2.5-Math-RM-72B"]
    
    B1 -.-> C1["Fine-tuned from base model"]
    B2 -.-> C2["Fine-tuned from base model"]
    B3 -.-> C3["Fine-tuned from base model"]
    B3 -.-> D1["Adapted from base model"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:1px
    style D stroke-width:1px
```

Sources: [README.md:22-24]()

## Performance Benchmarks

The base models are evaluated on several English and Chinese mathematical benchmarks using few-shot chain-of-thought prompting:

| Model | GSM8K | MATH | MMLU-STEM | CMATH | GaoKao Math Cloze | GaoKao Math QA |
|-------|-------|------|-----------|-------|-------------------|----------------|
| Qwen2.5-Math-1.5B | 73.9 | 29.7 | 55.5 | 51.1 | 79.3 | 42.9 |
| Qwen2.5-Math-7B | 84.2 | 45.5 | 64.3 | 59.8 | 86.8 | 60.2 |
| Qwen2.5-Math-72B | 93.7 | 75.3 | 83.7 | 76.4 | 91.5 | 79.8 |

Compared to their Qwen2-Math predecessors, the Qwen2.5-Math base models show significant improvements across all benchmarks:
- Qwen2.5-Math-1.5B/7B/72B achieved 5.4, 5.0, 6.3 points improvement on MATH
- Qwen2.5-Math-1.5B/7B/72B achieved 3.4, 12.2, 19.8 points improvement on GaoKao Math QA

Sources: [README.md:162-169]()

## Usage Patterns

### Few-Shot Inference

Base models are primarily designed for few-shot inference, where a few examples are provided as part of the prompt to guide the model in solving mathematical problems.

```mermaid
flowchart LR
    A["Mathematical Problem"] --> B["Few-Shot Examples"]
    B --> C["Base Model Input Prompt"]
    C --> D["Qwen2.5-Math Base Model"]
    D --> E["Chain-of-Thought Solution"]
    E --> F["Final Answer"]
    
    style D stroke-width:2px
```

Unlike instruction-tuned models that can work well with zero-shot prompting, base models generally perform better when provided with demonstration examples in the prompt.

Sources: [README.md:55-56](), [README.md:162-163]()

### Memory Requirements

Resource requirements vary by model size:

| Model | Minimum GPU Memory | Recommended Configuration |
|-------|-------------------|---------------------------|
| Qwen2.5-Math-1.5B | 3-4 GB | Single GPU |
| Qwen2.5-Math-7B | 14-16 GB | Single GPU |
| Qwen2.5-Math-72B | 140+ GB | Multiple GPUs |

For multi-GPU setups with the 72B model, the model automatically uses device_map="auto" to distribute model weights across available GPUs.

Sources: [README.md:47](), [README.md:245-246]()

## Reasoning Capabilities

Qwen2.5-Math base models support two main reasoning approaches for mathematical problem-solving:

```mermaid
graph TD
    A["Reasoning Approaches"] --> B["Chain-of-Thought (CoT)"]
    A --> C["Tool-integrated Reasoning (TIR)"]
    
    B --> B1["Step-by-step reasoning"]
    B --> B2["Natural language explanation"]
    B --> B3["Mathematical derivation"]
    
    C --> C1["Code generation"]
    C --> C2["Python interpreter integration"]
    C --> C3["Computational problem-solving"]
    
    style A stroke-width:2px
    style B stroke-width:1px
    style C stroke-width:1px
```

1. **Chain-of-Thought (CoT)**: Produces step-by-step reasoning to break down complex problems into simpler steps.
2. **Tool-integrated Reasoning (TIR)**: Generates Python code to solve problems computationally and leverages external tools like Python interpreters.

Unlike their Qwen2-Math predecessors which only supported CoT for English math problems, Qwen2.5-Math base models support both CoT and TIR for problems in both English and Chinese.

Sources: [README.md:25-26]()

## Loading and Using Base Models

The base models can be loaded using Hugging Face Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-72B"  # or 1.5B, 7B variants
device = "cuda"  # the device to load the model onto

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

For few-shot inference, you would typically construct a prompt with examples and the target problem.

Sources: [README.md:58-105]()

## Architecture Comparison with Instruction Models

```mermaid
graph TD
    A["Base Model"] --> B["Few-Shot Prompt with Examples"]
    C["Instruction Model"] --> D["Zero-Shot Prompt (without examples)"]
    
    B --> E["Base Model Inference"]
    D --> F["Instruction Model Inference"]
    
    E --> G["Base Model Output"]
    F --> H["Instruction Model Output"]
    
    G --> I["Step-by-step reasoning\n(must be prompted specifically)"]
    H --> J["Step-by-step reasoning\n(inherently instructed)"]
    
    style A stroke-width:2px
    style C stroke-width:1px
```

The primary differences between base models and their instruction-tuned counterparts:

1. **Prompting Strategy**: Base models typically require few-shot examples in the prompt, while instruction models can work well with zero-shot instructions.
2. **Output Structure**: Base models may require specific prompting to produce structured reasoning, while instruction models have been fine-tuned to follow specific output patterns.
3. **Use Case**: Base models serve as better starting points for custom fine-tuning, while instruction models are ready for direct application.

Sources: [README.md:51-56]()

## Hosting Information

All Qwen2.5-Math base models are available on:

- 🤗 Hugging Face: https://huggingface.co/Qwen
- 🤖 ModelScope: https://modelscope.cn/organization/qwen
- Kaggle: https://www.kaggle.com/models/qwen-lm/qwen2-math

For users in mainland China, ModelScope is recommended for faster downloads through the `snapshot_download` function.

Sources: [README.md:13](), [README.md:152-154]()

---

# Page: Instruction-Tuned Models

# Instruction-Tuned Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the instruction-tuned models in the Qwen2.5-Math family, including their capabilities, usage patterns, and performance benchmarks. These models are specifically optimized for zero-shot mathematical reasoning through natural conversations. For information about the base models, see [Base Models](#2.1), and for the reward model used for evaluation, see [Reward Model](#2.3).

## 1. Overview

The Qwen2.5-Math instruction-tuned models are fine-tuned versions of the base models, optimized for zero-shot inference in mathematical problem-solving. These models can understand natural language math problems and produce step-by-step solutions without requiring exemplars or few-shot demonstrations.

The instruction-tuned models are available in three parameter sizes:

| Model | Parameters | Minimum GPU Memory | Recommended Usage |
|-------|------------|-------------------|-------------------|
| Qwen2.5-Math-1.5B-Instruct | 1.5 billion | 3-4 GB | Resource-constrained environments |
| Qwen2.5-Math-7B-Instruct | 7 billion | 14-16 GB | Balance of performance and efficiency |
| Qwen2.5-Math-72B-Instruct | 72 billion | 2x40 GB or 4x24 GB | Highest performance |

Unlike the base models which are primarily designed for few-shot learning or fine-tuning, the instruction-tuned models are ready to use directly for solving mathematical problems with zero-shot prompting.

Sources: [README.md:24-26](), [README.md:53-56](), [README.md:175-183]()

## 2. Key Capabilities

### 2.1 Reasoning Approaches

Qwen2.5-Math instruction-tuned models support two complementary reasoning approaches:

```mermaid
flowchart LR
    subgraph "Reasoning Approaches"
        A["Chain-of-Thought (CoT)"] --> B["Step-by-step mathematical reasoning"]
        C["Tool-integrated Reasoning (TIR)"] --> D["Python code generation & execution"]
    end
```

**Chain-of-Thought (CoT)**: Models generate explicit step-by-step reasoning to solve math problems, making the solution process transparent and verifiable. The final answer is typically enclosed in `\boxed{}` notation.

**Tool-integrated Reasoning (TIR)**: Models leverage external tools (specifically Python interpreters) to solve problems by generating executable code, enabling more reliable computation and enhancing performance on complex calculations.

For more detailed information on these approaches, see [Chain-of-Thought Reasoning](#3.1) and [Tool-integrated Reasoning](#3.2).

Sources: [README.md:26-34](), [README.md:77-88]()

### 2.2 Language Support

The Qwen2.5-Math instruction-tuned models support mathematical problem-solving in both English and Chinese, unlike the previous Qwen2-Math series which only supported English problems.

```mermaid
flowchart TB
    subgraph "Language Support"
        A["Qwen2.5-Math-Instruct Models"]
        A --> B["English Math Problems"]
        A --> C["Chinese Math Problems"]
        
        B --> D["English Benchmarks<br>(GSM8K, MATH, MMLU-STEM, etc.)"]
        C --> E["Chinese Benchmarks<br>(CMATH, GaoKao Math, CN Middle School)"]
    end
```

This bilingual capability makes these models particularly valuable for educational applications across different regions and language backgrounds.

Sources: [README.md:26](), [README.md:173-174]()

## 3. Usage Guide

### 3.1 Basic Inference

Qwen2.5-Math instruction-tuned models can be easily used with the Hugging Face Transformers library. Here's the typical inference pattern:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant Output as "Response Processing"
    
    User->>Tokenizer: "Create chat template with<br>system and user messages"
    Tokenizer->>Model: "Tokenized input"
    Model->>Model: "Generate response"
    Model->>Output: "Generated token IDs"
    Output->>User: "Decoded response with solution"
    
    Note over User,Output: Uses transformers.AutoModelForCausalLM.from_pretrained<br>and transformers.AutoTokenizer.apply_chat_template
```

The key components of this workflow include:
1. Loading the model and tokenizer using `AutoModelForCausalLM` and `AutoTokenizer`
2. Creating a messages list with appropriate system and user prompts
3. Applying the chat template to format the input
4. Generating the response with appropriate parameters
5. Extracting and post-processing the response

Sources: [README.md:62-105]()

### 3.2 System Prompts for Different Reasoning Approaches

To control which reasoning approach the model uses, you need to provide the appropriate system prompt:

#### Chain-of-Thought (CoT) Mode

```python
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]
```

#### Tool-integrated Reasoning (TIR) Mode

```python
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]
```

The system prompt is crucial as it directs the model to use either pure reasoning or code-assisted reasoning for problem-solving.

Sources: [README.md:77-88]()

### 3.3 Generation Parameters

For optimal performance with instruction-tuned models, the recommended generation parameters vary depending on the evaluation method:

```mermaid
flowchart TB
    subgraph "Generation Parameters"
        A["Qwen2.5-Math-Instruct Models"]
        B["Greedy Decoding<br>temperature=0, top_p=1.0"]
        C["Sampling (Maj@k, RM@k)<br>temperature=0.7, top_p=0.8"]
        
        A --> B
        A --> C
        
        Note["Note: Qwen2-Math-Instruct used<br>temperature=1.0, top_p=0.9<br>for sampling"]
    end
```

When using sampling-based approaches (Maj@k or RM@k), it's important to use the recommended temperature and top_p values for Qwen2.5-Math-Instruct, which differ from those used for the previous Qwen2-Math-Instruct models.

Sources: [README.md:109-112]()

## 4. Performance Benchmarks

### 4.1 English Mathematical Benchmarks

The Qwen2.5-Math instruction-tuned models demonstrate exceptional performance across standard English math benchmarks:

| Model | GSM8K | MATH | MMLU-STEM | AIME 2024 | AMC 2023 |
|-------|-------|------|-----------|-----------|----------|
| Qwen2.5-Math-1.5B-Instruct (CoT) | 64.9 | 43.2 | 53.8 | - | 15/40 |
| Qwen2.5-Math-1.5B-Instruct (TIR) | 73.4 | 79.0 | - | - | 24/40 |
| Qwen2.5-Math-7B-Instruct (CoT) | 83.5 | 83.6 | 64.9 | 4/30 | 26/40 |
| Qwen2.5-Math-7B-Instruct (TIR) | 85.3 | 85.3 | - | 12/30 | 37/40 |
| Qwen2.5-Math-72B-Instruct (CoT) | 92.0 | 89.3 | 75.8 | 9/30 | 35/40 |
| Qwen2.5-Math-72B-Instruct (TIR) | 93.3 | 92.9 | - | 12/30 | 39/40 |

Notably, the RM@k sampling strategy further improves performance, with Qwen2.5-Math-7B-Instruct solving 21/30 AIME 2024 problems using RM@256.

Sources: [README.md:179-183](), [README.md:186-205]()

### 4.2 Chinese Mathematical Benchmarks

The models also excel on Chinese mathematical benchmarks:

| Model | CMATH | GaoKao | CN Middle School |
|-------|-------|--------|-----------------|
| Qwen2.5-Math-1.5B-Instruct | 74.0 | 60.1 | 69.2 |
| Qwen2.5-Math-7B-Instruct | 89.1 | 74.7 | 77.3 |
| Qwen2.5-Math-72B-Instruct | 93.2 | 85.9 | 84.7 |

The Qwen2.5-Math-72B-Instruct model outperforms the previous Qwen2-Math-72B-Instruct by an average margin of 6.1 points on Chinese benchmarks.

Sources: [README.md:177-178](), [README.md:190-191]()

## 5. Architectural Insights

### 5.1 Model Architecture and Training

```mermaid
flowchart TB
    A["Qwen2.5-Math Base Models"] --> B["Instruction Tuning"]
    B --> C["Qwen2.5-Math-Instruct Models"]
    
    subgraph "Knowledge Transfer"
        D["72B Model Knowledge"] --> E["Synthesized Data"]
        E --> F["1.5B/7B Model Training"]
    end
    
    C --> G["1.5B-Instruct"]
    C --> H["7B-Instruct"]
    C --> I["72B-Instruct"]
    
    style A stroke-width:2px
    style C stroke-width:2px
```

A key architectural insight is that the 7B instruction-tuned model benefits from knowledge distillation from the 72B model. The synthesized pre-training and supervised fine-tuning data from the 72B model allows the 7B model to achieve performance levels that surpass the previous generation's 72B model.

Sources: [README.md:181-182]()

### 5.2 Inference Process

```mermaid
flowchart LR
    A["Mathematical<br>Problem"] --> B["apply_chat_template()"]
    B --> C["Instruction-Tuned<br>Model Inference"]
    C --> D["generate()"]
    D --> E["Raw Response"]
    E --> F["Extract Answer<br>from \\boxed{}"]
    
    subgraph "Model Selection and Parameters"
        G["Model Size (1.5B/7B/72B)"]
        H["Reasoning Approach<br>(CoT vs. TIR)"]
        I["Sampling Strategy<br>(Greedy/Maj@k/RM@k)"]
        J["Generation Parameters<br>(temperature, top_p)"]
    end
    
    G --> C
    H --> C
    I --> C
    J --> C
```

The inference process with instruction-tuned models involves formatting the input with the appropriate chat template, running the model inference with selected parameters, and extracting the final answer from the output (typically enclosed in `\boxed{}`).

Sources: [README.md:62-105](), [README.md:109-112]()

## 6. Evaluation

For evaluating the instruction-tuned models, the repository provides evaluation scripts that can be run as follows:

```bash
PROMPT_TYPE="qwen25-math-cot"  # For Chain-of-Thought evaluation
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-7B-Instruct"  # Example model
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

The evaluation process measures performance across various mathematical benchmarks using different decoding strategies (greedy, majority voting, and reward model ranking).

For more detailed information on the evaluation framework and methods, see [Evaluation Framework](#5) and [Evaluation Methods](#5.1).

Sources: [README.md:230-248]()

## 7. Summary

The Qwen2.5-Math instruction-tuned models represent a significant advancement in mathematical reasoning capabilities for language models. They support both Chain-of-Thought and Tool-integrated Reasoning approaches, with the latter showing particularly impressive performance gains on complex mathematical problems. Available in three sizes (1.5B, 7B, and 72B parameters), these models provide flexible options for different computational resource constraints while offering state-of-the-art performance across English and Chinese mathematical benchmarks.

The recommended usage pattern is to select the appropriate model size based on available resources, choose the reasoning approach based on the problem complexity (CoT for simpler problems, TIR for complex calculations), and consider using sampling-based methods like RM@k for the most challenging problems.

Sources: [README.md:173-205]()

---

# Page: Reward Model

# Reward Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/rm_maj_eval.py](evaluation/rm_maj_eval.py)

</details>



## Purpose and Scope

This document details the mathematical reward model (Qwen2.5-Math-RM-72B) within the Qwen2.5-Math model family. The reward model serves as a specialized component for evaluating and ranking multiple solution candidates for mathematical problems, playing a critical role in the RM@k evaluation methodology. For information about the broader model family, see [Model Family](#2), for details on evaluation methods including RM@k, see [Evaluation Methods](#5.1).

Sources: [README.md:22-24](), [README.md:106-107]()

## Overview

The Qwen2.5-Math-RM-72B is a specialized reward model based on the Qwen2.5-Math-72B-Instruct architecture. Unlike base and instruction-tuned models, which generate solutions to mathematical problems, the reward model's purpose is to evaluate and score solutions, enabling more effective selection among multiple solution candidates.

```mermaid
flowchart TB
    subgraph "Qwen2.5-Math Model Family"
        A["Base Models"] --> A1["Qwen2.5-Math-1.5B"]
        A --> A2["Qwen2.5-Math-7B"]
        A --> A3["Qwen2.5-Math-72B"]
        
        B["Instruction-Tuned Models"] --> B1["Qwen2.5-Math-1.5B-Instruct"]
        B --> B2["Qwen2.5-Math-7B-Instruct"]
        B --> B3["Qwen2.5-Math-72B-Instruct"]
        
        C["Reward Model"] --> C1["Qwen2.5-Math-RM-72B"]
    end
```

Sources: [README.md:22-24](), [README.md:106-107]()

## Architecture and Functionality

The Qwen2.5-Math-RM-72B is derived from Qwen2.5-Math-72B-Instruct but specifically fine-tuned to evaluate mathematical solutions. The model is designed to provide a numerical score for a given solution, reflecting the quality and correctness of the mathematical reasoning and final answer.

### Reward Model in RM@k Evaluation

The reward model is central to the RM@k evaluation method, which follows this workflow:

```mermaid
flowchart TB
    A["Mathematical Problem"] --> B["Generate k Solution Candidates"]
    B --> C["Score Each Candidate with Reward Model"]
    C --> D["Select Highest-Scoring Solution"]
    D --> E["Final Answer"]
    
    subgraph "RM@k Workflow"
        B
        C
        D
    end
```

When using the RM@k approach:

1. A model generates k different solutions for a given mathematical problem
2. Each candidate solution is evaluated by the reward model
3. The solution with the highest reward score is selected as the final answer

This process helps to overcome limitations in greedy decoding and improves performance on complex mathematical tasks.

Sources: [evaluation/rm_maj_eval.py:50-73](), [README.md:106-107]()

## Using the Reward Model

### Model Loading and Inference

The Qwen2.5-Math-RM-72B model can be loaded using the Hugging Face Transformers library. Note that the model requires `trust_remote_code=True` to be set during loading:

```mermaid
sequenceDiagram
    participant User
    participant AutoModel
    participant AutoTokenizer
    participant RewardModel as "Qwen2.5-Math-RM-72B"
    
    User->>AutoModel: from_pretrained("Qwen/Qwen2.5-Math-RM-72B")
    User->>AutoTokenizer: from_pretrained("Qwen/Qwen2.5-Math-RM-72B")
    AutoModel->>RewardModel: Load model (trust_remote_code=True)
    User->>RewardModel: Input conversation
    RewardModel->>User: Return reward score
```

The following code snippet demonstrates how to use the reward model to score a mathematical solution:

```python
# Load the model (shown in README.md)
model = AutoModel.from_pretrained(
    "Qwen/Qwen2.5-Math-RM-72B", 
    device_map="auto", 
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
).eval()

tokenizer = AutoTokenizer.from_pretrained(
    "Qwen/Qwen2.5-Math-RM-72B", 
    trust_remote_code=True
)

# Prepare conversation with solution to evaluate
chat = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "[problem statement]"},
    {"role": "assistant", "content": "[solution to evaluate]"}
]

# Format conversation
conversation_str = tokenizer.apply_chat_template(
    chat, 
    tokenize=False, 
    add_generation_prompt=False
)

# Tokenize
input_ids = tokenizer.encode(
    conversation_str, 
    return_tensors="pt", 
    add_special_tokens=False
).to(model.device)

# Get reward score
outputs = model(input_ids=input_ids)
score = outputs[0]
```

Sources: [README.md:113-148]()

## RM@k Implementation

The RM@k evaluation method is implemented in the `eval_rm_k_metrics` function in the evaluation framework. This function:

1. Takes a set of k candidate solutions for each problem
2. Obtains the reward scores for each candidate
3. Selects the solution with the highest reward score
4. Computes accuracy based on whether the selected solution is correct

```mermaid
flowchart LR
    subgraph "eval_rm_k_metrics Function"
        A["Load JSONL data"] --> B["For each problem"]
        B --> C["Get k candidate solutions"]
        C --> D["Obtain reward scores"]
        D --> E["Select solution with highest score"]
        E --> F["Calculate accuracy"]
    end
```

The implementation details can be found in the `evaluation/rm_maj_eval.py` file:

Sources: [evaluation/rm_maj_eval.py:50-73]()

## Performance and Benchmarks

The reward model significantly enhances mathematical problem-solving capabilities when used with the RM@k approach. This is particularly evident in complex mathematical competitions and benchmarks:

| Model | MATH (CoT) | MATH (TIR) | AIME 2024 | AMC 2023 |
|-------|------------|------------|-----------|----------|
| Greedy | Lower | Lower | 9/30 | Lower |
| Maj@8 | Medium | Medium | Medium | Medium |
| RM@8 | Higher | Higher | Higher | Higher |
| RM@64/256 | Highest | Highest | 21/30 | 29/40 |

With the support of the Qwen2.5-Math-RM-72B, even the smaller Qwen2.5-Math-1.5B-Instruct model can achieve impressive results on challenging benchmarks like AMC 2023, solving 29 out of 40 problems using RM@256 in Chain-of-Thought mode.

On the extremely difficult AIME 2024 benchmark, where competing models like Claude3 Opus, GPT-4 Turbo, and Gemini 1.5 Pro manage to solve only 1 or 2 questions out of 30, Qwen2.5-Math models with the reward model can solve up to 21 problems.

Sources: [README.md:197-205]()

## Comparison with Other Evaluation Methods

The Qwen2.5-Math system supports three evaluation methods:

1. **Greedy**: Uses a single generated solution
2. **Maj@k**: Generates k solutions and selects the most common answer
3. **RM@k**: Generates k solutions and selects the one with the highest reward model score

```mermaid
flowchart TB
    A["Mathematical Problem"] --> B["Model Generates k Solutions"]
    
    B --> C1["Greedy"]
    B --> C2["Maj@k"]
    B --> C3["RM@k"]
    
    C1 --> D1["Take Single Solution"]
    C2 --> D2["Group Similar Answers"]
    C3 --> D3["Score with Reward Model"]
    
    D2 --> E2["Select Most Common Answer"]
    D3 --> E3["Select Highest-Scored Solution"]
    
    D1 --> F["Final Answer"]
    E2 --> F
    E3 --> F
```

The RM@k approach typically achieves the best performance on complex mathematical benchmarks, particularly when k is large (e.g., k=64 or k=256).

For optimal results with the instruction models, the recommended sampling parameters are `temperature=0.7` and `top_p=0.8` for Qwen2.5-Math-Instruct models when using RM@k and Maj@k.

Sources: [README.md:109-111](), [evaluation/rm_maj_eval.py:50-73](), [evaluation/rm_maj_eval.py:76-90]()

---

# Page: Reasoning Approaches

# Reasoning Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the two primary reasoning methodologies implemented in the Qwen2.5-Math models: Chain-of-Thought (CoT) reasoning and Tool-integrated Reasoning (TIR). Unlike the previous Qwen2-Math series which only supported CoT for English math problems, Qwen2.5-Math expands capabilities to support both CoT and TIR for solving mathematical problems in both Chinese and English languages. This page focuses specifically on the technical implementation and characteristics of these reasoning approaches. For information about model architecture and variants, see [Model Family](#2).

## Overview of Reasoning Approaches

Qwen2.5-Math implements two distinct reasoning methodologies that operate in complementary ways to solve mathematical problems:

```mermaid
flowchart TB
    A["Mathematical Problem"] --> B{"Reasoning Approach"}
    
    B -->|"Chain-of-Thought (CoT)"| C["Natural Language\nStep-by-Step Reasoning"]
    B -->|"Tool-integrated Reasoning (TIR)"| D["Code Generation\n& Execution"]
    
    C --> E["Final Answer Extraction"]
    D --> E
    
    E --> F["Answer Normalization"]
```

Sources: [README.md:26-27](), [README.md:33-34]()

## Chain-of-Thought (CoT) Reasoning

Chain-of-Thought reasoning is a technique where the model generates explicit intermediate reasoning steps before arriving at the final answer. This approach mimics human problem-solving by decomposing complex problems into a sequence of simpler steps.

### Implementation in Qwen2.5-Math

In Qwen2.5-Math, CoT reasoning is implemented via a specific system prompt that instructs the model to reason step-by-step and enclose the final answer within a `\boxed{}` LaTeX environment for clear identification during evaluation.

```mermaid
sequenceDiagram
    participant User
    participant Model as "Qwen2.5-Math Model"
    participant Parser as "Answer Extraction"
    
    User->>Model: "Math Problem + CoT System Prompt"
    Note over Model: "System Prompt: Please reason step by step,\nand put your final answer within \\boxed{}."
    Model->>Model: "Generate intermediate reasoning steps"
    Model->>Parser: "Step-by-step solution with final answer in \\boxed{}"
    Parser->>Parser: "Extract answer from \\boxed{}"
    Parser->>User: "Normalized final answer"
```

### Example Usage

The following example demonstrates how to implement CoT reasoning with Qwen2.5-Math models:

```python
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."}
]

# After tokenization and model generation, the response will contain:
# Step 1: Rearrange the equation...
# Step 2: Subtract...
# ...
# Therefore, x = \boxed{-1}
```

Sources: [README.md:77-81]()

## Tool-integrated Reasoning (TIR)

Tool-integrated Reasoning is an approach where the model generates and executes code (primarily Python) to solve mathematical problems. This method is particularly effective for complex calculations, symbolic manipulation, and problems that benefit from computational tools.

### Implementation in Qwen2.5-Math

Qwen2.5-Math implements TIR by prompting the model to integrate natural language reasoning with programming. The model generates Python code snippets that can be executed to solve parts of or the entire problem.

```mermaid
sequenceDiagram
    participant User
    participant Model as "Qwen2.5-Math Model"
    participant Interpreter as "Python Interpreter"
    participant Parser as "Answer Extraction"
    
    User->>Model: "Math Problem + TIR System Prompt"
    Note over Model: "System Prompt: Please integrate natural language reasoning\nwith programs to solve the problem above,\nand put your final answer within \\boxed{}."
    Model->>Model: "Generate reasoning and Python code"
    Model->>Interpreter: "Execute generated code"
    Interpreter->>Model: "Execution results"
    Model->>Parser: "Solution with code, execution results, and final answer in \\boxed{}"
    Parser->>Parser: "Extract answer from \\boxed{}"
    Parser->>User: "Normalized final answer"
```

### Example Usage

The following example demonstrates how to implement TIR with Qwen2.5-Math models:

```python
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."}
]

# After tokenization and model generation, the response will contain:
# We need to solve the equation 4x+5 = 6x+7
# ```python
# from sympy import symbols, solve
# x = symbols('x')
# equation = 4*x + 5 - (6*x + 7)
# solution = solve(equation, x)
# print(solution)
# ```
# 
# Output: [-1]
# 
# Therefore, x = \boxed{-1}
```

Sources: [README.md:84-87](), [README.md:156-157]()

## Evaluation Methods

Qwen2.5-Math supports three primary evaluation methods that can be applied to both CoT and TIR approaches:

1. **Greedy Decoding**: Using a single generation with the highest probability tokens
2. **Majority Voting (Maj@k)**: Generating k solutions and selecting the most common answer
3. **Reward Model Ranking (RM@k)**: Generating k solutions and selecting the solution with the highest score from a mathematical reward model

```mermaid
flowchart TB
    A["Mathematical Problem"] --> B["Qwen2.5-Math Model"]
    
    B --> C{"Reasoning Approach"}
    C -->|"CoT"| D["Generate k CoT solutions"]
    C -->|"TIR"| E["Generate k TIR solutions"]
    
    D --> F{"Evaluation Method"}
    E --> F
    
    F -->|"Greedy"| G["Single solution\ntemperature=0"]
    F -->|"Maj@k"| H["Majority voting\ntemperature=0.7, top_p=0.8"]
    F -->|"RM@k"| I["Qwen2.5-Math-RM-72B\nRanking of k solutions"]
    
    G --> J["Final Answer"]
    H --> J
    I --> J
```

Sources: [README.md:107-111](), [README.md:114-149]()

## Performance Comparison

The performance of each reasoning approach varies across different mathematical benchmarks and model sizes. The following table summarizes the effectiveness of CoT and TIR approaches:

| Reasoning Approach | Strengths | Optimal Use Cases |
|-------------------|-----------|-------------------|
| Chain-of-Thought (CoT) | - Interpretable step-by-step reasoning<br>- No external dependencies<br>- Follows human reasoning patterns | - Elementary mathematics<br>- Basic algebra<br>- Logical reasoning problems |
| Tool-integrated Reasoning (TIR) | - Higher accuracy on complex problems<br>- Precise calculations<br>- Can handle symbolic manipulation | - Advanced mathematics<br>- Complex equations<br>- Computational problems |

### Benchmark Performance

On complex benchmarks, TIR generally achieves superior performance compared to CoT, as demonstrated by these results from Qwen2.5-Math-72B-Instruct:

| Benchmark | CoT | TIR |
|-----------|-----|-----|
| MATH (RM@8) | - | 92.9% |
| AIME 2024 (Greedy) | 9/30 problems | 12/30 problems |

Even the smallest 1.5B model achieves a MATH score of around 80% when utilizing the Python interpreter (TIR), outperforming many larger models in this domain.

Sources: [README.md:183-184](), [README.md:200-202]()

## Sampling Configuration

For optimal performance with the Maj@8 and RM@8 evaluation methods, Qwen2.5-Math-Instruct models should be configured with these sampling parameters:

```python
# Qwen2.5-Math-Instruct recommended sampling parameters
temperature = 0.7
top_p = 0.8

# Qwen2-Math-Instruct used different parameters
# temperature = 1.0
# top_p = 0.9
```

Sources: [README.md:109-112]()

## Practical Applications

Both reasoning approaches are particularly effective for their specific target domains:

```mermaid
graph TD
    A["Mathematical Problem Domain"] --> B{"Problem Complexity"}
    
    B -->|"Low to Medium"| C["Chain-of-Thought"]
    B -->|"Medium to High"| D["Tool-integrated Reasoning"]
    
    C --> E["Exam Benchmarks:"]
    C --> E1["- GSM8K"]
    C --> E2["- MMLU-STEM"]
    C --> E3["- CMATH"]
    C --> E4["- GaoKao Math QA"]
    
    D --> F["Advanced Benchmarks:"]
    D --> F1["- MATH (92.9% with RM@8)"]
    D --> F2["- OlympiadBench"]
    D --> F3["- AIME 2024"]
    D --> F4["- AMC 2023"]
```

Sources: [README.md:172-177](), [README.md:198-202]()

## Conclusion

Qwen2.5-Math provides two powerful approaches for mathematical reasoning. Chain-of-Thought excels at providing human-readable step-by-step solutions, while Tool-integrated Reasoning achieves higher accuracy on complex problems by leveraging computational tools. Both approaches support advanced evaluation methods (Greedy, Maj@k, RM@k) that further boost performance.

For more detailed information about the evaluation framework and methods, see [Evaluation Framework](#5).

Sources: [README.md:207-248]()

---

# Page: Chain-of-Thought Reasoning

# Chain-of-Thought Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/data/eval_rm_maj_example/math_cot_100.jsonl](evaluation/data/eval_rm_maj_example/math_cot_100.jsonl)

</details>



## Purpose and Scope

This page documents the Chain-of-Thought (CoT) reasoning approach used in Qwen2.5-Math models. CoT is one of the two primary reasoning methods employed by these models to solve mathematical problems through step-by-step deductive reasoning. This document explains how CoT works, how it's implemented in the system, and provides examples of its application.

For information about the alternative approach that leverages external tools like Python interpreters, see [Tool-integrated Reasoning](#3.2).

Sources: [README.md:26-27]()

## What is Chain-of-Thought Reasoning?

Chain-of-Thought reasoning is a technique that enables large language models to solve complex problems by explicitly showing their reasoning process. In Qwen2.5-Math, CoT allows the model to break down mathematical problems into sequential, logical steps - similar to how a human mathematician would approach problem-solving.

Unlike black-box solutions, CoT makes the thinking process transparent, which helps in:
- Validating the correctness of the solution path
- Identifying errors in reasoning
- Making solutions more interpretable and trustworthy
- Teaching problem-solving approaches to users

The Chain-of-Thought method is particularly effective for mathematical reasoning, as it naturally aligns with the step-by-step process inherent in solving math problems.

```mermaid
flowchart TD
    A["Mathematical Problem Input"] --> B["Parse Problem"]
    B --> C["Identify Key Components"]
    C --> D["Apply Mathematical Principles"]
    D --> E["Step-by-Step Calculations"]
    E --> F["Derive Final Answer"]
    F --> G["Format Answer with \\boxed{}"]
```

**Chain-of-Thought Reasoning Process**

Sources: [README.md:26-34](), [evaluation/data/eval_rm_maj_example/math_cot_100.jsonl:1-269]()

## Implementation in Qwen2.5-Math

In Qwen2.5-Math, CoT reasoning is implemented through specific prompting techniques. The system uses a standard CoT system prompt to instruct the model to show its reasoning steps and format the final answer appropriately.

### System Prompt

The standard CoT system prompt in Qwen2.5-Math is:

```
Please reason step by step, and put your final answer within \boxed{}.
```

This prompt instructs the model to:
1. Break down the problem solving process into explicit steps
2. Show intermediate calculations and reasoning
3. Enclose the final answer in a LaTeX boxed environment for clear identification

### Integration with Model Architecture

```mermaid
flowchart TD
    subgraph "Qwen2.5-Math System"
        A["User Query"] --> B["CoT System Prompt"]
        B --> C["Model Processing"]
        C --> D["Generated Response"]
        D --> E["Answer Extraction"]
    end

    subgraph "Model Types"
        F["Base Models"] --- G["Qwen2.5-Math-1.5B/7B/72B"]
        H["Instruction Models"] --- I["Qwen2.5-Math-1.5B/7B/72B-Instruct"]
    end

    C --> J{"Model Type"}
    J -->|"Base Models"| K["Few-shot CoT"]
    J -->|"Instruction Models"| L["Zero-shot CoT"]

    K --> M["Step-by-Step Solution"]
    L --> M
    M --> D
```

**Chain-of-Thought Integration in Qwen2.5-Math**

Sources: [README.md:78-81]()

## Chain-of-Thought vs Tool-integrated Reasoning

Qwen2.5-Math supports two complementary reasoning approaches: Chain-of-Thought (CoT) and Tool-integrated Reasoning (TIR). Each has its strengths for different types of mathematical problems.

| Feature | Chain-of-Thought | Tool-integrated Reasoning |
|---------|-----------------|--------------------------|
| System Prompt | "Please reason step by step, and put your final answer within \boxed{}." | "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \boxed{}." |
| Solution Format | Pure natural language with mathematical notation | Natural language combined with executable code |
| Best For | Symbolic manipulation, algebraic reasoning, geometric proofs | Numerical computation, algorithmic problems, simulations |
| Processing | Internal reasoning only | Can leverage external tools (Python interpreter) |
| Language Support | English and Chinese | English and Chinese |

```mermaid
flowchart LR
    A["Mathematical Problem"] --> B{"Reasoning Approach"}
    B -->|"Chain-of-Thought"| C["System Prompt: 'Reason step by step'"]
    B -->|"Tool-integrated Reasoning"| D["System Prompt: 'Integrate natural language with programs'"]
    
    C --> E["Generate Step-by-Step Solution"]
    D --> F["Generate Python Code"]
    
    F --> G["Execute Code"]
    E --> H["Extract Final Answer"]
    G --> H
    
    H --> I["Format with \\boxed{}"]
```

**Comparison of Reasoning Approaches**

Sources: [README.md:26-34](), [README.md:78-87]()

## Using Chain-of-Thought Reasoning

To use Chain-of-Thought reasoning with Qwen2.5-Math models, you need to format your request with the appropriate system prompt and user message.

### Example Code

Here's how to use CoT reasoning with Qwen2.5-Math models using the Hugging Face Transformers library:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-72B-Instruct"
device = "cuda"

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

prompt = "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."

# Chain-of-Thought approach
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(device)

generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

Sources: [README.md:62-105]()

## Examples of Chain-of-Thought Reasoning

The following examples demonstrate how Qwen2.5-Math models use Chain-of-Thought reasoning to solve different types of mathematical problems.

### Example 1: Arithmetic Problem

**Problem:** What is $10.0000198\cdot 5.9999985401\cdot 6.9999852$ to the nearest whole number?

**Model Response:**
```
To find the value of \(10.0000198 \cdot 5.9999985401 \cdot 6.9999852\) to the nearest whole number, we can approximate each number to a simpler form that is easier to work with. Since each of these numbers is very close to a whole number, we can approximate them as follows:

- \(10.0000198 \approx 10\)
- \(5.9999985401 \approx 6\)
- \(6.9999852 \approx 7\)

Now, we can multiply these approximated values together:

\[
10 \cdot 6 \cdot 7
\]

First, we multiply \(10\) and \(6\):

\[
10 \cdot 6 = 60
\]

Next, we multiply the result by \(7\):

\[
60 \cdot 7 = 420
\]

Therefore, the value of \(10.0000198 \cdot 5.9999985401 \cdot 6.9999852\) to the nearest whole number is \(\boxed{420}\).
```

### Example 2: Probability Problem

**Problem:** Two fair 6-sided dice are rolled. What is the probability the sum rolled is 9?

**Model Response:**
```
To determine the probability that the sum of the numbers rolled on two fair 6-sided dice is 9, we need to follow these steps:

1. **Identify all possible outcomes when two dice are rolled:**
   Each die has 6 faces, and the outcome of the first die is independent of the outcome of the second die. Therefore, the total number of possible outcomes when two dice are rolled is:
   \[
   6 \times 6 = 36
   \]

2. **Identify the outcomes that result in a sum of 9:**
   We need to find all pairs \((d_1, d_2)\) where \(d_1\) is the result of the first die, \(d_2\) is the result of the second die, and \(d_1 + d_2 = 9\). Let's list these pairs:
   - If \(d_1 = 3\), then \(d_2 = 6\) (the pair is \((3, 6)\))
   - If \(d_1 = 4\), then \(d_2 = 5\) (the pair is \((4, 5)\))
   - If \(d_1 = 5\), then \(d_2 = 4\) (the pair is \((5, 4)\))
   - If \(d_1 = 6\), then \(d_2 = 3\) (the pair is \((6, 3)\))
   So, the pairs that result in a sum of 9 are \((3, 6)\), \((4, 5)\), \((5, 4)\), and \((6, 3)\). There are 4 such pairs.

3. **Calculate the probability:**
   The probability of an event is the number of favorable outcomes divided by the total number of possible outcomes. Here, the number of favorable outcomes is 4 and the total number of possible outcomes is 36. Therefore, the probability that the sum rolled is 9 is:
   \[
   \frac{4}{36} = \frac{1}{9}
   \]

Thus, the probability that the sum rolled is 9 is \(\boxed{\frac{1}{9}}\).
```

### Example 3: Equation Solving

**Problem:** For what value of $x$ is the following equation true: $6500 + x - 4500 = 3400 + 2000$?

**Model Response:**
```
To solve the equation \(6500 + x - 4500 = 3400 + 2000\), we will follow these steps:

1. Simplify both sides of the equation by combining like terms.
2. Isolate the variable \(x\) on one side of the equation.

Let's start with the left side of the equation:
\[6500 + x - 4500\]
Combine the constants:
\[6500 - 4500 + x = 2000 + x\]
So the left side simplifies to:
\[2000 + x\]

Now let's simplify the right side of the equation:
\[3400 + 2000\]
Combine the constants:
\[3400 + 2000 = 5400\]
So the right side simplifies to:
\[5400\]

Now our equation looks like this:
\[2000 + x = 5400\]

Next, we need to isolate \(x\). To do this, we subtract 2000 from both sides of the equation:
\[2000 + x - 2000 = 5400 - 2000\]
This simplifies to:
\[x = 3400\]

Therefore, the value of \(x\) that satisfies the equation is \(\boxed{3400}\).
```

Sources: [evaluation/data/eval_rm_maj_example/math_cot_100.jsonl:1-269]()

## Evaluation of Chain-of-Thought Reasoning

Qwen2.5-Math models are evaluated on their ability to solve mathematical problems using Chain-of-Thought reasoning. The evaluation covers various mathematical benchmarks, including GSM8K, MATH, MMLU-STEM, CMATH, GaoKao Math, and OlympiadBench.

### Evaluation Methods

There are three main methods used to evaluate the performance of CoT reasoning:

1. **Greedy Decoding**: Using the most probable token at each step to generate a single response.
2. **Majority Voting (Maj@k)**: Generating k different responses with temperature sampling and selecting the most common answer.
3. **Reward Model Ranking (RM@k)**: Generating k different responses and selecting the one with the highest score from Qwen2.5-Math-RM-72B.

```mermaid
flowchart TD
    A["Mathematical Problem"] --> B["CoT System Prompt + Problem"]
    B --> C["Qwen2.5-Math Model"]
    C --> D{"Evaluation Method"}
    
    D -->|"Greedy"| E["Single Solution"]
    D -->|"Maj@k"| F["Generate k Solutions"]
    D -->|"RM@k"| G["Generate k Solutions"]
    
    F --> F1["Group Similar Answers"]
    F1 --> F2["Select Most Common Answer"]
    
    G --> G1["Score Each Solution with Reward Model"]
    G1 --> G2["Select Highest Scored Solution"]
    
    E --> H["Answer Extraction"]
    F2 --> H
    G2 --> H
    
    H --> I["Evaluation Metrics"]
```

**Chain-of-Thought Evaluation Process**

### Running Evaluations

The evaluation of Chain-of-Thought reasoning is performed using the evaluation scripts provided in the repository. Here's an example of how to run an evaluation:

```bash
PROMPT_TYPE="qwen25-math-cot"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-7B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

The evaluation script processes a dataset of mathematical problems, feeds them to the model with the CoT system prompt, extracts the answers, and compares them with the ground truth to calculate performance metrics.

### Performance Results

Chain-of-Thought reasoning has achieved impressive results across different model sizes in the Qwen2.5-Math family. For example:

- Qwen2.5-Math-72B-Instruct with CoT achieves state-of-the-art performance on MATH with an RM@8 score of 83.6%
- Even the smallest 1.5B model achieves competitive performance using CoT reasoning
- The performance is strong on both English and Chinese mathematical benchmarks

Sources: [README.md:162-205](), [README.md:229-247]()

## Best Practices for Using Chain-of-Thought

To get the best results when using Chain-of-Thought reasoning with Qwen2.5-Math models, consider the following recommendations:

1. **Use clear problem statements**: Formulate the mathematical problem clearly and precisely.
2. **Allow sufficient output tokens**: CoT solutions typically require more tokens than direct answers to accommodate the step-by-step reasoning.
3. **Consider sampling parameters**: For challenging problems, using temperature sampling (T=0.7, top_p=0.8) with majority voting or reward model ranking can improve performance.
4. **Extract answers appropriately**: The final answer is always contained within the `\boxed{}` notation.
5. **Use the appropriate model size**: For complex problems, larger models (7B, 72B) typically produce more accurate reasoning.

Sources: [README.md:109-112]()

## Chain-of-Thought in the Qwen2.5-Math Architecture

Chain-of-Thought reasoning is a core capability integrated throughout the Qwen2.5-Math architecture. It works with both base models (in few-shot settings) and instruction-tuned models (in zero-shot settings).

```mermaid
flowchart TD
    subgraph "Qwen2.5-Math System"
        A["Model Architecture"] --> B["Base Models"]
        A --> C["Instruction-Tuned Models"]
        A --> D["Reward Model"]
        
        B --> B1["Qwen2.5-Math-1.5B"]
        B --> B2["Qwen2.5-Math-7B"]
        B --> B3["Qwen2.5-Math-72B"]
        
        C --> C1["Qwen2.5-Math-1.5B-Instruct"]
        C --> C2["Qwen2.5-Math-7B-Instruct"]
        C --> C3["Qwen2.5-Math-72B-Instruct"]
        
        D --> D1["Qwen2.5-Math-RM-72B"]
    end
    
    subgraph "Reasoning Approaches"
        E["Chain-of-Thought"] --> F["CoT System Prompt"]
        G["Tool-integrated Reasoning"] --> H["TIR System Prompt"]
    end
    
    subgraph "Evaluation Methods"
        I["Greedy"] 
        J["Majority Voting (Maj@k)"]
        K["Reward Model Ranking (RM@k)"]
    end
    
    E --> B
    E --> C
    G --> B
    G --> C
    
    B --> I
    B --> J
    B --> K
    C --> I
    C --> J
    C --> K
    
    K --> D1
```

**Chain-of-Thought in the Qwen2.5-Math Architecture**

Sources: [README.md:160-205]()

---

# Page: Tool-integrated Reasoning

# Tool-integrated Reasoning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers Tool-integrated Reasoning (TIR), one of the two main reasoning approaches supported by Qwen2.5-Math models. TIR enables the model to solve mathematical problems by integrating natural language reasoning with executable code, specifically Python programs. This approach complements the Chain-of-Thought (CoT) reasoning approach (for information about CoT, see [Chain-of-Thought Reasoning](#3.1)).

Sources: [README.md:25-26]()

## Overview of Tool-integrated Reasoning

Tool-integrated Reasoning represents a significant advancement in how language models approach mathematical problem-solving. Unlike traditional methods that rely solely on natural language reasoning, TIR allows the model to leverage computational tools (specifically the Python interpreter) to solve complex mathematical problems with greater accuracy and reliability.

In the Qwen2.5-Math models, TIR works by:

1. Interpreting the mathematical problem statement
2. Generating Python code to solve the problem
3. Executing the code to obtain results
4. Interpreting and presenting the final answer

This approach is particularly effective for problems involving complex calculations, algebra, calculus, or multi-step reasoning that benefit from computational precision.

Sources: [README.md:26-27](), [README.md:156-157]()

## TIR vs. CoT Comparison

### Reasoning Approaches Diagram

```mermaid
flowchart TB
    A["Mathematical Problem"] --> B{"Reasoning Approach"}
    
    B -->|"Chain-of-Thought"| C["Natural Language Reasoning"]
    B -->|"Tool-integrated"| D["Python Code Generation"]
    
    C --> E["Step-by-Step Solution"]
    D --> F["Code Execution"]
    
    E --> G["Final Answer Extraction"]
    F --> G
    
    subgraph "Natural Language Space"
        A
        C
        E
    end
    
    subgraph "Code Execution Space"
        D
        F
    end
    
    G --> H["Normalized Answer"]
```

Sources: [README.md:25-27](), [README.md:80-87]()

### Comparison Table

| Feature | Chain-of-Thought (CoT) | Tool-integrated Reasoning (TIR) |
|---------|------------------------|--------------------------------|
| **Primary Approach** | Natural language step-by-step reasoning | Integration of reasoning with code execution |
| **System Prompt** | "Reason step by step..." | "Integrate natural language reasoning with programs..." |
| **Processing Method** | Verbal reasoning through intermediate steps | Python code generation and execution |
| **Strengths** | More interpretable for humans, works without tools | Higher precision for calculations, leverages computational tools |
| **Best For** | Conceptual problems, logical reasoning | Complex calculations, algorithmic problems |
| **Performance on MATH** | 72B model: ~87.9% (RM@8) | 72B model: ~92.9% (RM@8) |

Sources: [README.md:78-87](), [README.md:179-181]()

## Implementation Details

### TIR System Architecture

```mermaid
graph TD
    A["User Input"] --> B["Qwen2.5-Math-Instruct Model"]
    
    B --> C["System Prompt: TIR Mode"]
    C --> D["Natural Language Understanding"]
    
    D --> E["Problem Analysis"]
    E --> F["Python Code Generation"]
    
    F --> G["Python Interpreter"]
    G --> H["Execution Results"]
    
    H --> I["Result Interpretation"]
    I --> J["Answer Formatting"]
    J --> K["Final Response"]
    
    subgraph "model_components"
        C
        D
        E
        F
        I
        J
    end
    
    subgraph "external_tool"
        G
        H
    end
```

Sources: [README.md:84-87](), [README.md:156-157]()

## Using TIR with Qwen2.5-Math

To use Tool-integrated Reasoning with Qwen2.5-Math models, you need to provide the appropriate system prompt that instructs the model to use programming tools alongside natural language reasoning.

### Basic Usage with Transformers

When using Qwen2.5-Math models with the Hugging Face Transformers library, you can enable TIR mode by using the appropriate system prompt:

```python
# TIR mode system prompt
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]
```

This system prompt instructs the model to use a combination of natural language reasoning and programming (typically Python code) to solve the given mathematical problem.

Sources: [README.md:84-87]()

### Complete Example

Here's a complete example of using TIR with a Qwen2.5-Math model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-72B-Instruct"
device = "cuda"  # the device to load the model onto

model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Example math problem
prompt = "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."

# TIR mode
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]

text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(device)

generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
print(response)
```

Sources: [README.md:62-105]()

### Local Execution with Qwen-Agent

For a more interactive experience with TIR, you can use the Qwen-Agent framework, which provides a demo that supports the TIR mode and allows running code locally to experience the full Tool-Integrated Reasoning capabilities of Qwen2.5-Math.

Sources: [README.md:156-157]()

## Example TIR Response

When using TIR mode, the model generates responses that typically include:

1. A natural language interpretation of the problem
2. Python code to solve it
3. Execution results (assuming the code would be executed)
4. A conclusion with the final answer in the requested format (boxed)

Here's an idealized example of a TIR response for solving a linear equation:

```
To find the value of x that satisfies the equation 4x+5 = 6x+7, I'll solve this algebraically using Python.

```python
from sympy import Symbol, solve

# Define the variable
x = Symbol('x')

# Set up the equation: 4x+5 = 6x+7
equation = 4*x + 5 - (6*x + 7)

# Solve for x
solution = solve(equation, x)
print(f"x = {solution[0]}")
```

If we execute this code, we get:
x = -1

Let's verify this solution:
Left side: 4(-1) + 5 = -4 + 5 = 1
Right side: 6(-1) + 7 = -6 + 7 = 1

Since both sides equal 1, the solution is correct.

Therefore, the value of x that satisfies the equation 4x+5 = 6x+7 is \boxed{-1}.
```

## Performance Analysis

### TIR Performance across Model Sizes

Qwen2.5-Math models show significant performance improvements when using TIR, especially on complex mathematical benchmarks:

| Model | MATH Score (CoT) | MATH Score (TIR) | Improvement |
|-------|------------------|------------------|-------------|
| Qwen2.5-Math-1.5B-Instruct | ~77.4% (RM@8) | ~80.0% (RM@8) | +2.6% |
| Qwen2.5-Math-7B-Instruct | ~83.6% (RM@8) | ~85.3% (RM@8) | +1.7% |
| Qwen2.5-Math-72B-Instruct | ~87.9% (RM@8) | ~92.9% (RM@8) | +5.0% |

The performance gains are particularly notable on complex mathematical benchmarks like AIME 2024, where TIR enables the model to solve significantly more problems than CoT reasoning alone.

Sources: [README.md:179-182](), [README.md:201-202]()

### Competition Problem Performance

TIR particularly shines on difficult competition problems:

| Benchmark | CoT (Greedy) | TIR (Greedy) | Improvement |
|-----------|--------------|--------------|-------------|
| AIME 2024 | 9/30 problems | 12/30 problems | +3 problems |
| AMC 2023 | High performance | Near perfect score | Significant |

This demonstrates that Tool-integrated Reasoning provides substantial benefits for solving complex mathematical competition problems.

Sources: [README.md:198-202]()

## Best Practices

When using Tool-integrated Reasoning with Qwen2.5-Math models:

1. Use the specific TIR system prompt for best results
2. For generating multiple solutions with sampling, use `temperature=0.7` and `top_p=0.8` 
3. Consider using RM@k evaluation methods for improved performance, especially with the Qwen2.5-Math-RM-72B model
4. For complex calculations or problems involving symbolic manipulation, TIR generally outperforms CoT

Sources: [README.md:109-112](), [README.md:179-181]()

## Limitations and Considerations

While TIR offers significant advantages for mathematical problem solving, users should be aware of several limitations:

1. **Execution Environment**: The model generates Python code but doesn't execute it natively. A separate execution environment (like the one in Qwen-Agent) is needed for actual code execution.

2. **Code Correctness**: The generated code might contain errors, especially for extremely complex problems.

3. **Resource Constraints**: Problems requiring significant computational resources might not be solvable even with correct code generation.

4. **Library Dependencies**: The generated code might depend on libraries like SymPy or NumPy that need to be available in the execution environment.

Sources: [README.md:156-157]()

---

# Page: Performance and Benchmarks

# Performance and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive information about the performance evaluation methodology and benchmark results for the Qwen2.5-Math family of models. It covers evaluation protocols, datasets, metrics, and comparisons with other models. For information about running evaluations yourself, see [Evaluation Framework](#5).

## Evaluation Methodology

Qwen2.5-Math models are evaluated through multiple approaches to fully assess their mathematical reasoning capabilities.

### Reasoning Approaches and Sampling Strategies

Two complementary reasoning approaches are used in evaluations:

1. **Chain-of-Thought (CoT)**: Models are prompted to reason step-by-step through mathematical problems, with final answers enclosed in `\boxed{}`.
2. **Tool-Integrated Reasoning (TIR)**: Models integrate natural language reasoning with program execution (typically Python) to solve problems.

For details on these approaches, see [Reasoning Approaches](#3).

Three sampling strategies are employed across evaluations:

1. **Greedy Decoding**: A single solution is generated using greedy decoding.
2. **Majority Voting (Maj@k)**: Multiple solutions (k) are generated, grouped by similarity, and the most common answer is selected.
3. **Reward Model Ranking (RM@k)**: Multiple solutions (k) are generated and scored by the reward model, with the highest-scored solution selected.

For details on evaluation methods, see [Evaluation Methods](#5.1).

**Diagram: Evaluation Framework Overview**
```mermaid
flowchart TD
    A["Evaluation Process"] --> B["Reasoning Approaches"]
    A --> C["Sampling Strategies"]
    A --> D["Benchmark Datasets"]
    
    B --> B1["Chain-of-Thought (CoT)"]
    B --> B2["Tool-Integrated Reasoning (TIR)"]
    
    C --> C1["Greedy Decoding"]
    C --> C2["Majority Voting (Maj@k)"]
    C --> C3["Reward Model Ranking (RM@k)"]
    
    D --> D1["English Benchmarks"]
    D --> D2["Chinese Benchmarks"]
    
    D1 --> D11["GSM8K"]
    D1 --> D12["MATH"]
    D1 --> D13["MMLU-STEM"]
    D1 --> D14["OlympiadBench"]
    D1 --> D15["AIME2024"]
    D1 --> D16["AMC2023"]
    D1 --> D17["CollegeMath"]
    
    D2 --> D21["CMATH"]
    D2 --> D22["GaoKao Math"]
    D2 --> D23["CN Middle School 24"]
```

Sources: [README.md:19-28](), [README.md:208-211]()

### Benchmark Datasets

Qwen2.5-Math models are evaluated on a diverse set of mathematical benchmarks in both English and Chinese:

#### English Benchmarks
- **GSM8K**: Grade school math word problems
- **MATH**: Challenging competition mathematics problems
- **MMLU-STEM**: Multi-task Language Understanding benchmark focused on STEM subjects
- **OlympiadBench**: Olympic-level mathematics problems
- **CollegeMath**: College-level mathematics problems
- **AIME2024**: American Invitational Mathematics Examination 2024
- **AMC2023**: American Mathematics Competitions 2023

#### Chinese Benchmarks
- **CMATH**: Chinese mathematics benchmark
- **GaoKao Math**: Chinese College Entrance Examination math problems (Cloze and QA)
- **CN Middle School 24**: China High School Entrance Examination 2024

Sources: [README.md:160-180]()

## Base Models Performance

Qwen2.5-Math base models (1.5B, 7B, and 72B) are evaluated on mathematical benchmarks using few-shot Chain-of-Thought prompting.

### English and Chinese Benchmarks Performance

The following tables show the performance of Qwen2.5-Math base models compared to previous Qwen2-Math models:

**English Benchmarks (scores in %)**
| Model | GSM8K | MATH | MMLU-STEM |
|-------|-------|------|-----------|
| Qwen2-Math-1.5B | 69.0 | 28.8 | 47.0 |
| Qwen2.5-Math-1.5B | 75.4 | 34.2 | 53.4 |
| **Improvement** | **+6.4** | **+5.4** | **+6.4** |
| Qwen2-Math-7B | 78.5 | 39.7 | 58.5 |
| Qwen2.5-Math-7B | 83.4 | 44.7 | 63.4 |
| **Improvement** | **+4.9** | **+5.0** | **+4.9** |
| Qwen2-Math-72B | 83.2 | 48.5 | 71.4 |
| Qwen2.5-Math-72B | 88.8 | 54.8 | 76.9 |
| **Improvement** | **+5.6** | **+6.3** | **+5.5** |

**Chinese Benchmarks (scores in %)**
| Model | CMATH | GaoKao Math Cloze | GaoKao Math QA |
|-------|-------|-------------------|----------------|
| Qwen2-Math-1.5B | 32.6 | 32.9 | 24.9 |
| Qwen2.5-Math-1.5B | 37.2 | 34.8 | 28.3 |
| **Improvement** | **+4.6** | **+1.9** | **+3.4** |
| Qwen2-Math-7B | 38.0 | 40.5 | 25.4 |
| Qwen2.5-Math-7B | 45.3 | 44.9 | 37.6 |
| **Improvement** | **+7.3** | **+4.4** | **+12.2** |
| Qwen2-Math-72B | 46.1 | 48.7 | 31.8 |
| Qwen2.5-Math-72B | 58.4 | 57.6 | 51.6 |
| **Improvement** | **+12.3** | **+8.9** | **+19.8** |

Qwen2.5-Math base models show significant improvements over their Qwen2-Math counterparts across all benchmarks, with enhancements ranging from 1.9 to 19.8 percentage points.

Sources: [README.md:160-169]()

**Diagram: Base Model Performance Improvements**
```mermaid
graph TD
    A["Qwen2.5-Math vs Qwen2-Math Improvements"] --> B["English Benchmarks"]
    A --> C["Chinese Benchmarks"]
    
    B --> B1["GSM8K"]
    B --> B2["MATH"]
    B --> B3["MMLU-STEM"]
    
    C --> C1["CMATH"]
    C --> C2["GaoKao Math Cloze"]
    C --> C3["GaoKao Math QA"]
    
    B1 --> B11["1.5B: +6.4%"]
    B1 --> B12["7B: +4.9%"]
    B1 --> B13["72B: +5.6%"]
    
    B2 --> B21["1.5B: +5.4%"]
    B2 --> B22["7B: +5.0%"]
    B2 --> B23["72B: +6.3%"]
    
    B3 --> B31["1.5B: +6.4%"]
    B3 --> B32["7B: +4.9%"]
    B3 --> B33["72B: +5.5%"]
    
    C1 --> C11["1.5B: +4.6%"]
    C1 --> C12["7B: +7.3%"]
    C1 --> C13["72B: +12.3%"]
    
    C2 --> C21["1.5B: +1.9%"]
    C2 --> C22["7B: +4.4%"]
    C2 --> C23["72B: +8.9%"]
    
    C3 --> C31["1.5B: +3.4%"]
    C3 --> C32["7B: +12.2%"]
    C3 --> C33["72B: +19.8%"]
```

Sources: [README.md:160-169]()

## Instruction-Tuned Models Performance

Qwen2.5-Math instruction-tuned models (1.5B-Instruct, 7B-Instruct, and 72B-Instruct) are evaluated in zero-shot settings for most benchmarks, with 5-shot settings for multiple-choice tasks. 

### Chain-of-Thought (CoT) vs Tool-Integrated Reasoning (TIR)

Performance comparison on English benchmarks using different reasoning approaches:

**English Benchmarks with CoT (scores in %)**
| Model | Sampling | GSM8K | MATH | MMLU-STEM | OlympiadBench | CollegeMath |
|-------|----------|-------|------|-----------|---------------|-------------|
| Qwen2.5-Math-1.5B-Instruct | Greedy | 78.6 | 50.3 | 53.2 | 12.9 | 24.2 |
| Qwen2.5-Math-1.5B-Instruct | Maj@8 | 82.4 | 55.9 | 54.1 | 14.5 | 26.9 |
| Qwen2.5-Math-1.5B-Instruct | RM@8 | 84.5 | 60.6 | 55.4 | 17.7 | 31.2 |
| Qwen2.5-Math-7B-Instruct | Greedy | 85.1 | 59.7 | 63.7 | 21.0 | 33.9 |
| Qwen2.5-Math-7B-Instruct | Maj@8 | 89.0 | 64.5 | 64.9 | 23.4 | 37.1 |
| Qwen2.5-Math-7B-Instruct | RM@8 | 90.7 | 68.4 | 65.8 | 25.8 | 40.5 |
| Qwen2.5-Math-72B-Instruct | Greedy | 90.0 | 72.4 | 75.7 | 30.6 | 45.0 |
| Qwen2.5-Math-72B-Instruct | Maj@8 | 92.2 | 75.8 | 77.5 | 36.3 | 48.0 |
| Qwen2.5-Math-72B-Instruct | RM@8 | 93.8 | 80.3 | 78.0 | 38.7 | 51.6 |

**English Benchmarks with TIR (scores in %)**
| Model | Sampling | GSM8K | MATH | OlympiadBench | CollegeMath |
|-------|----------|-------|------|---------------|-------------|
| Qwen2.5-Math-1.5B-Instruct | Greedy | 82.5 | 74.0 | 22.6 | 33.8 |
| Qwen2.5-Math-1.5B-Instruct | Maj@8 | 87.5 | 77.9 | 25.8 | 37.4 |
| Qwen2.5-Math-1.5B-Instruct | RM@8 | 90.5 | 80.3 | 29.0 | 42.8 |
| Qwen2.5-Math-7B-Instruct | Greedy | 89.3 | 81.6 | 33.1 | 43.7 |
| Qwen2.5-Math-7B-Instruct | Maj@8 | 92.0 | 83.2 | 37.9 | 47.3 |
| Qwen2.5-Math-7B-Instruct | RM@8 | 93.5 | 85.3 | 39.5 | 50.1 |
| Qwen2.5-Math-72B-Instruct | Greedy | 94.2 | 89.7 | 45.2 | 52.7 |
| Qwen2.5-Math-72B-Instruct | Maj@8 | 95.5 | 91.5 | 51.6 | 55.3 |
| Qwen2.5-Math-72B-Instruct | RM@8 | 96.5 | 92.9 | 55.6 | 58.2 |

**Chinese Benchmarks (scores in %)**
| Model | Sampling | CMATH | GaoKao | CN Middle School 24 |
|-------|----------|-------|--------|-------------------|
| Qwen2.5-Math-1.5B-Instruct | Greedy | 37.8 | 45.2 | 63.8 |
| Qwen2.5-Math-1.5B-Instruct | Maj@8 | 42.2 | 48.7 | 65.9 |
| Qwen2.5-Math-1.5B-Instruct | RM@8 | 46.4 | 52.3 | 69.4 |
| Qwen2.5-Math-7B-Instruct | Greedy | 46.8 | 55.6 | 75.6 |
| Qwen2.5-Math-7B-Instruct | Maj@8 | 50.1 | 60.4 | 78.8 |
| Qwen2.5-Math-7B-Instruct | RM@8 | 53.4 | 63.7 | 81.7 |
| Qwen2.5-Math-72B-Instruct | Greedy | 59.0 | 68.7 | 91.9 |
| Qwen2.5-Math-72B-Instruct | Maj@8 | 62.2 | 73.1 | 93.5 |
| Qwen2.5-Math-72B-Instruct | RM@8 | 65.6 | 75.9 | 94.8 |

The Qwen2.5-Math-72B-Instruct model outperforms the previous Qwen2-Math-72B-Instruct model by an average margin of 4.4 and 6.1 percentage points in English and Chinese benchmarks, respectively.

Sources: [README.md:170-191]()

**Diagram: Performance Improvement from TIR vs CoT**
```mermaid
graph TD
    A["Performance Gain: TIR vs CoT (RM@8)"] --> B["GSM8K"]
    A --> C["MATH"]
    A --> D["OlympiadBench"]
    A --> E["CollegeMath"]
    
    B --> B1["1.5B-Instruct: +6.0%"]
    B --> B2["7B-Instruct: +2.8%"]
    B --> B3["72B-Instruct: +2.7%"]
    
    C --> C1["1.5B-Instruct: +19.7%"]
    C --> C2["7B-Instruct: +16.9%"]
    C --> C3["72B-Instruct: +12.6%"]
    
    D --> D1["1.5B-Instruct: +11.3%"]
    D --> D2["7B-Instruct: +13.7%"]
    D --> D3["72B-Instruct: +16.9%"]
    
    E --> E1["1.5B-Instruct: +11.6%"]
    E --> E2["7B-Instruct: +9.6%"]
    E --> E3["72B-Instruct: +6.6%"]
```

Sources: [README.md:170-191]()

## Mathematical Competition Benchmarks

Qwen2.5-Math instruction-tuned models exhibit exceptional performance on challenging mathematical competition benchmarks, including AIME 2024 and AMC 2023.

### AIME 2024 and AMC 2023 Results

The American Invitational Mathematics Examination (AIME) 2024 consists of 30 extremely difficult problems. For context, leading closed-source models like Claude3 Opus, GPT-4 Turbo, and Gemini 1.5 Pro only solve 1-2 questions out of 30.

**AIME 2024 (problems solved out of 30)**
| Model | Reasoning | Greedy | Maj@64 | RM@64 | RM@256 |
|-------|-----------|--------|--------|-------|--------|
| Qwen2.5-Math-1.5B-Instruct | CoT | 3 | 5 | 12 | 15 |
| Qwen2.5-Math-1.5B-Instruct | TIR | 5 | 9 | 14 | 18 |
| Qwen2.5-Math-7B-Instruct | CoT | 7 | 11 | 16 | 19 |
| Qwen2.5-Math-7B-Instruct | TIR | 8 | 14 | 18 | 21 |
| Qwen2.5-Math-72B-Instruct | CoT | 9 | 15 | 18 | 20 |
| Qwen2.5-Math-72B-Instruct | TIR | 12 | 18 | 22 | 24 |

**AMC 2023 (problems solved out of 40)**
| Model | Reasoning | Greedy | Maj@64 | RM@64 | RM@256 |
|-------|-----------|--------|--------|-------|--------|
| Qwen2.5-Math-1.5B-Instruct | CoT | 15 | 19 | 25 | 29 |
| Qwen2.5-Math-1.5B-Instruct | TIR | 21 | 26 | 31 | 35 |
| Qwen2.5-Math-7B-Instruct | CoT | 22 | 27 | 32 | 36 |
| Qwen2.5-Math-7B-Instruct | TIR | 28 | 32 | 36 | 38 |
| Qwen2.5-Math-72B-Instruct | CoT | 26 | 31 | 35 | 37 |
| Qwen2.5-Math-72B-Instruct | TIR | 34 | 37 | 39 | 40 |

Notably, Qwen2.5-Math-72B-Instruct with TIR and RM@256 achieves a perfect score on AMC 2023, solving all 40 problems correctly.

Sources: [README.md:192-205]()

**Diagram: Effect of RM@k on Model Performance**
```mermaid
graph TD
    A["Effect of RM@k on Solving Competition Problems"] --> B["AIME 2024 (TIR)"]
    A --> C["AMC 2023 (TIR)"]
    
    B --> B1["Qwen2.5-Math-1.5B-Instruct"]
    B --> B2["Qwen2.5-Math-7B-Instruct"]
    B --> B3["Qwen2.5-Math-72B-Instruct"]
    
    C --> C1["Qwen2.5-Math-1.5B-Instruct"]
    C --> C2["Qwen2.5-Math-7B-Instruct"]
    C --> C3["Qwen2.5-Math-72B-Instruct"]
    
    B1 --> B11["Greedy: 5/30"]
    B1 --> B12["RM@64: 14/30"]
    B1 --> B13["RM@256: 18/30"]
    
    B2 --> B21["Greedy: 8/30"]
    B2 --> B22["RM@64: 18/30"]
    B2 --> B23["RM@256: 21/30"]
    
    B3 --> B31["Greedy: 12/30"]
    B3 --> B32["RM@64: 22/30"]
    B3 --> B33["RM@256: 24/30"]
    
    C1 --> C11["Greedy: 21/40"]
    C1 --> C12["RM@64: 31/40"]
    C1 --> C13["RM@256: 35/40"]
    
    C2 --> C21["Greedy: 28/40"]
    C2 --> C22["RM@64: 36/40"]
    C2 --> C23["RM@256: 38/40"]
    
    C3 --> C31["Greedy: 34/40"]
    C3 --> C32["RM@64: 39/40"]
    C3 --> C33["RM@256: 40/40"]
```

Sources: [README.md:192-205]()

## Comparison with Other Models

Qwen2.5-Math-72B-Instruct outperforms both open-source models and many leading closed-source models on mathematical reasoning benchmarks.

### Model Comparisons

**Open-Source Models Comparison (scores in %)**
| Model | GSM8K | MATH | OlympiadBench | CMATH |
|-------|-------|------|---------------|-------|
| Qwen2-Math-72B-Instruct | 89.5 | 76.2 | 31.5 | 58.6 |
| Llemma-34B | 77.3 | 50.0 | - | - |
| DeepSeek-Math-7B | 78.2 | 45.8 | - | - |
| MAmmoTH-13B | 77.6 | 35.2 | - | - |
| **Qwen2.5-Math-72B-Instruct** | **93.8** | **80.3** | **38.7** | **65.6** |
| **Qwen2.5-Math-72B-Instruct (TIR)** | **96.5** | **92.9** | **55.6** | - |

**Closed-Source Models Comparison (scores in %)**
| Model | GSM8K | MATH | OlympiadBench |
|-------|-------|------|---------------|
| GPT-4 Turbo | 92.0 | 69.7 | 28.2 |
| GPT-4o | 96.0 | 83.3 | 44.3 |
| Claude3 Opus | 95.0 | 68.4 | 31.5 |
| Gemini 1.5 Pro | 96.0 | 86.4 | 48.4 |
| Gemini Math-Specialized 1.5 Pro | - | 90.4 | - |
| **Qwen2.5-Math-72B-Instruct** | **93.8** | **80.3** | **38.7** |
| **Qwen2.5-Math-72B-Instruct (TIR)** | **96.5** | **92.9** | **55.6** |

Qwen2.5-Math-72B-Instruct with TIR achieves state-of-the-art performance on MATH (92.9%) and OlympiadBench (55.6%), outperforming specialized models like Gemini Math-Specialized 1.5 Pro.

Sources: [README.md:170-191]()

**Diagram: Model Comparison on MATH Benchmark**
```mermaid
graph LR
    A["MATH Benchmark Performance"] --> B["Open-Source Models"]
    A --> C["Closed-Source Models"]
    
    B --> B1["Qwen2-Math-72B-Instruct: 76.2%"]
    B --> B2["Llemma-34B: 50.0%"]
    B --> B3["DeepSeek-Math-7B: 45.8%"]
    B --> B4["MAmmoTH-13B: 35.2%"]
    B --> B5["Qwen2.5-Math-72B-Instruct: 80.3%"]
    B --> B6["Qwen2.5-Math-72B-Instruct (TIR): 92.9%"]
    
    C --> C1["GPT-4 Turbo: 69.7%"]
    C --> C2["GPT-4o: 83.3%"]
    C --> C3["Claude3 Opus: 68.4%"]
    C --> C4["Gemini 1.5 Pro: 86.4%"]
    C --> C5["Gemini Math-Specialized 1.5 Pro: 90.4%"]
```

Sources: [README.md:170-191]()

## Evaluation Reproduction

To reproduce the benchmark results, you can use the evaluation scripts provided in the repository. For a complete guide on running evaluations, see [Running Evaluations](#5.3).

### Setup and Script Usage

Before running evaluations, install the required packages:

```bash
cd latex2sympy
pip install -e .
cd ..
pip install -r requirements.txt 
pip install vllm==0.5.1 --no-build-isolation
pip install transformers=4.42.3
```

To evaluate Qwen2.5-Math instruction-tuned models:

```bash
PROMPT_TYPE="qwen25-math-cot"

# For 1.5B model (single GPU)
export CUDA_VISIBLE_DEVICES="0"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-1.5B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For 7B model (single GPU)
export CUDA_VISIBLE_DEVICES="0"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-7B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For 72B model (multiple GPUs)
export CUDA_VISIBLE_DEVICES="0,1,2,3"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-72B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

**Diagram: Evaluation System Architecture**
```mermaid
graph TD
    A["Evaluation System"] --> B["run_eval_qwen2_math.sh"]
    A --> C["eval.sh"]
    A --> D["Evaluation Methods"]
    
    B --> B1["Dataset Selection"]
    B --> B2["Model Loading"]
    
    C --> C1["PROMPT_TYPE Selection"]
    C --> C2["MODEL_NAME_OR_PATH"]
    C --> C3["GPU Allocation"]
    
    D --> D1["eval_maj_k_metrics"]
    D --> D2["eval_rm_k_metrics"]
    
    D1 --> D11["group_pred"]
    D1 --> D12["math_equal_timeout"]
    
    D2 --> D21["Qwen2.5-Math-RM-72B"]
    D2 --> D22["Score Ranking"]
    
    C1 --> C11["qwen25-math-cot"]
    C1 --> C12["qwen-boxed"]
    
    B2 --> B21["1.5B Models: Single GPU"]
    B2 --> B22["7B Models: Single GPU"]
    B2 --> B23["72B Models: Multiple GPUs"]
    
    A --> E["Answer Processing"]
    E --> E1["extract_answer"]
    E --> E2["strip_string"]
    E --> E3["parse_ground_truth"]
```

Sources: [README.md:208-247]()

### Generation Parameters

For optimal performance, the following generation parameters are recommended:

- For **Maj@8** and **RM@8** sampling with **Qwen2.5-Math-Instruct** models:
  - `temperature=0.7`
  - `top_p=0.8`
  
- For **Qwen2-Math-Instruct** models:
  - `temperature=1.0`
  - `top_p=0.9`

These parameter settings are crucial for reproducing the reported performance metrics.

Sources: [README.md:109-112]()

## Key Findings

The performance benchmarks of Qwen2.5-Math models demonstrate several significant findings:

1. **Substantial Improvement**: Significant enhancements over the previous Qwen2-Math models, with improvements ranging from 1.9 to 19.8 percentage points across different benchmarks.

2. **State-of-the-Art Performance**: The flagship model (Qwen2.5-Math-72B-Instruct) outperforms both open-source models and many closed-source models, especially when using Tool-Integrated Reasoning.

3. **TIR Advantage**: Tool-Integrated Reasoning substantially boosts performance compared to Chain-of-Thought, with the largest gains on complex benchmarks like MATH (+12.6 points) and OlympiadBench (+16.9 points).

4. **Reward Model Impact**: The RM@k sampling strategy significantly enhances performance, with RM@256 enabling even the smallest 1.5B model to solve 29 out of 40 problems on AMC 2023.

5. **Competition Success**: Exceptional performance on challenging mathematical competitions, solving up to 24 out of 30 problems on AIME 2024 and achieving a perfect score on AMC 2023 with the 72B model.

6. **Chinese Language Support**: Unlike the previous Qwen2-Math series which only supported English math problems, Qwen2.5-Math achieves strong performance in both English and Chinese benchmarks.

Sources: [README.md:22-27](), [README.md:160-205]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/README.md](evaluation/README.md)

</details>



## Purpose and Scope

The Evaluation Framework in Qwen2.5-Math provides a comprehensive system for assessing the mathematical reasoning capabilities of language models. This framework enables precise evaluation across multiple benchmarks, languages, and reasoning approaches. It includes standardized protocols for running evaluations, specialized metrics, and methods for answer extraction and normalization.

For specific evaluation methods like Greedy, Maj@k, and RM@k, see [Evaluation Methods](#5.1).
For information on how answers are processed, see [Answer Processing](#5.2).
For detailed instructions on running evaluations, see [Running Evaluations](#5.3).

Sources: [README.md:207-211](), [evaluation/README.md:12-49]()

## Framework Architecture

The evaluation framework consists of several interconnected components that work together to assess model performance on mathematical tasks.

```mermaid
graph TD
    A["Evaluation Framework"] --> B["Evaluation Scripts"]
    A --> C["Evaluation Methods"]
    A --> D["Answer Processing"]
    A --> E["Benchmarks"]

    B --> B1["eval.sh"]
    B --> B2["run_eval_qwen2_math.sh"]

    C --> C1["Greedy Decoding"]
    C --> C2["Majority Voting (Maj@k)"]
    C --> C3["Reward Model Ranking (RM@k)"]

    D --> D1["Answer Extraction"]
    D --> D2["String Normalization"]
    D --> D3["Evaluation Metrics"]

    E --> E1["English Benchmarks"]
    E --> E2["Chinese Benchmarks"]

    E1 --> E11["GSM8K"]
    E1 --> E12["MATH"]
    E1 --> E13["MMLU-STEM"]
    E1 --> E14["OlympiadBench"]
    E1 --> E15["AIME/AMC"]

    E2 --> E21["CMATH"]
    E2 --> E22["GaoKao Math"]
    E2 --> E23["CN Middle School 24"]

    style A stroke-width:2px
```

Sources: [README.md:160-205](), [evaluation/README.md:12-49]()

## Evaluation Workflow

The evaluation workflow demonstrates how a mathematical problem moves from input to evaluation.

```mermaid
flowchart LR
    A["Mathematical Problem"] --> B["Prompt Construction"]
    B --> C{"Reasoning Approach"}
    
    C -->|"Chain-of-Thought"| D["CoT Prompt Template"]
    C -->|"Tool-integrated"| E["TIR Prompt Template"]
    
    D --> F["Model Inference"]
    E --> F
    
    F --> G{"Sampling Strategy"}
    
    G -->|"Greedy"| H["Single Generation"]
    G -->|"Maj@k"| I["Multiple Generations"]
    G -->|"RM@k"| J["Multiple Generations"]
    
    H --> K["Answer Extraction"]
    I --> K
    J --> L["Reward Model Scoring"]
    L --> K
    
    K --> M["Answer Normalization"]
    M --> N["Compare with Ground Truth"]
    N --> O["Compute Metrics"]
    
    style A stroke-width:2px
    style O stroke-width:2px
```

Sources: [README.md:76-105](), [README.md:113-148]()

## Evaluation Methods

The framework implements three primary evaluation methods:

1. **Greedy Decoding**: Generates a single solution using deterministic greedy decoding.
2. **Majority Voting (Maj@k)**: Generates k solutions with temperature sampling and selects the most common answer.
3. **Reward Model Ranking (RM@k)**: Generates k solutions with temperature sampling and selects the answer with the highest reward score.

```mermaid
flowchart TD
    A["Model Inference"] --> B["Generate Solutions"]
    
    B --> C["Greedy Decoding"]
    B --> D["Maj@k Sampling"]
    B --> E["RM@k Sampling"]
    
    C --> C1["Generate Single Solution\nwith temperature=0"]
    D --> D1["Generate k Solutions\nwith temperature=0.7"]
    E --> E1["Generate k Solutions\nwith temperature=0.7"]
    
    D1 --> D2["Group Similar Answers"]
    D2 --> D3["Select Most Common Answer"]
    
    E1 --> E2["Score Solutions\nwith Qwen2.5-Math-RM-72B"]
    E2 --> E3["Select Highest Scored Solution"]
    
    C1 --> F["Final Answer"]
    D3 --> F
    E3 --> F
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [README.md:110-111](), [README.md:113-149]()

## Sampling Parameters

The framework uses specific sampling parameters for different models:

| Model | Method | Temperature | Top-p |
|-------|--------|-------------|-------|
| Qwen2.5-Math-Instruct | Maj@8, RM@8 | 0.7 | 0.8 |
| Qwen2-Math-Instruct | Maj@8, RM@8 | 1.0 | 0.9 |
| All models | Greedy | 0.0 | 1.0 |

For more complex problems like AIME 2024 and AMC 2023, the framework also supports higher sampling values like RM@64 and RM@256 to improve performance.

Sources: [README.md:110-111](), [README.md:194-205]()

## Benchmarks

The evaluation framework supports a diverse set of benchmarks in both English and Chinese:

### English Benchmarks:
- **GSM8K**: Grade school math word problems
- **MATH**: Challenging competition mathematics problems
- **MMLU-STEM**: Multiple-choice questions in STEM subjects
- **OlympiadBench**: Olympic-level math competition problems
- **CollegeMath**: College-level mathematics problems
- **AIME2024**: American Invitational Mathematics Examination
- **AMC2023**: American Mathematics Competition

### Chinese Benchmarks:
- **CMATH**: Chinese mathematical problems
- **GaoKao Math**: Chinese College Entrance Examination
- **CN Middle School 24**: China High School Entrance Examination

Sources: [README.md:161-167](), [README.md:173-175]()

## Evaluation Setup

### Requirements

Before running evaluations, specific dependencies must be installed:

```bash
cd latex2sympy
pip install -e .
cd ..
pip install -r requirements.txt 
pip install vllm==0.5.1 --no-build-isolation
pip install transformers==4.42.3
```

Note that adhering to the specified versions is crucial for reproducing the reported scores.

Sources: [README.md:212-226](), [evaluation/README.md:1-10]()

## Running Evaluations

The evaluation framework provides shell scripts for running evaluations with different models:

```mermaid
flowchart TD
    A["Evaluation Script\neval.sh"] --> B["Parameters"]
    
    B --> B1["PROMPT_TYPE"]
    B --> B2["MODEL_NAME_OR_PATH"]
    
    B1 -->|"For Qwen2.5-Math"| C1["qwen25-math-cot"]
    B1 -->|"For Qwen2-Math"| C2["qwen-boxed"]
    
    B2 --> D["Model Configuration"]
    
    D --> D1["Small Models\n(1.5B, 7B)"]
    D --> D2["Large Models\n(72B)"]
    
    D1 --> E1["Single GPU\nCUDA_VISIBLE_DEVICES=0"]
    D2 --> E2["Multiple GPUs\nCUDA_VISIBLE_DEVICES=0,1,2,3"]
    
    E1 --> F["Run Evaluation"]
    E2 --> F
    
    style A stroke-width:2px
    style F stroke-width:2px
```

Example command for evaluating Qwen2.5-Math-7B-Instruct:

```bash
PROMPT_TYPE="qwen25-math-cot"
export CUDA_VISIBLE_DEVICES="0"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-7B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

For larger models like Qwen2.5-Math-72B-Instruct, multiple GPUs are required:

```bash
PROMPT_TYPE="qwen25-math-cot"
export CUDA_VISIBLE_DEVICES="0,1,2,3"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-72B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

Sources: [README.md:227-248](), [evaluation/README.md:12-49]()

## Performance Metrics

The evaluation framework reports performance across various settings:

1. **Reasoning Approaches**:
   - Chain-of-Thought (CoT): Step-by-step reasoning
   - Tool-integrated Reasoning (TIR): Using Python interpreter

2. **Evaluation Settings**:
   - Greedy: Single deterministic solution
   - Maj@8: Majority voting from 8 samples
   - RM@8: Reward model ranking from 8 samples
   - Higher sampling (RM@64, RM@256) for complex problems

The metrics are reported separately for each benchmark, showing the percentage of correctly solved problems.

Sources: [README.md:176-177](), [README.md:194-205]()

## Acknowledgements

The evaluation framework is adapted from [math-evaluation-harness](https://github.com/ZubinGou/math-evaluation-harness).

Sources: [evaluation/README.md:51-52]()

---

# Page: Evaluation Methods

# Evaluation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/data/eval_rm_maj_example/math_cot_100.jsonl](evaluation/data/eval_rm_maj_example/math_cot_100.jsonl)
- [evaluation/rm_maj_eval.py](evaluation/rm_maj_eval.py)

</details>



This page provides a detailed overview of the evaluation methodologies used to assess the mathematical problem-solving capabilities of Qwen2.5-Math models. It covers the three primary evaluation approaches: Greedy Decoding, Majority Voting (Maj@k), and Reward Model Ranking (RM@k). For information about how to run evaluations, see [Running Evaluations](#5.3). For details on answer processing techniques, see [Answer Processing](#5.2).

## Overview

Evaluating mathematical reasoning capabilities in large language models requires specialized approaches beyond standard text generation metrics. The Qwen2.5-Math evaluation framework offers three distinct methods to measure mathematical problem-solving performance across various benchmarks in both English and Chinese.

```mermaid
flowchart TB
    subgraph "Evaluation Methods"
        A["Mathematical Problem"] --> B["Model Inference"]
        B --> C{{"Evaluation Strategy"}}
        C -->|"Single Solution"| D["Greedy Decoding"]
        C -->|"Multiple Solutions"| E["Maj@k"]
        C -->|"Multiple Solutions"| F["RM@k"]
        
        D --> G["Final Performance Metrics"]
        E --> G
        F --> G
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
```

Sources: [README.md:206-221](), [evaluation/rm_maj_eval.py:50-73](), [evaluation/rm_maj_eval.py:76-90]()

## Greedy Decoding

Greedy decoding is the most straightforward evaluation approach, where the model generates a single solution by selecting the most probable token at each step during the generation process. This method provides a deterministic output and is computationally efficient, requiring only one forward pass through the model.

### Implementation Details

In greedy decoding:
1. The temperature is set to 0.0 (or a value close to 0)
2. Only one solution is generated per problem
3. The answer from this single solution is extracted and compared with the ground truth

### Usage Scenario

Greedy decoding is most suitable when:
- You need quick evaluation results
- Computational resources are limited
- The model is already well-calibrated for the specific task

The primary limitation of greedy decoding is that it doesn't account for the possibility of multiple valid solution paths or the uncertainty in the model's reasoning process.

Sources: [README.md:175-185]()

## Majority Voting (Maj@k)

Majority Voting (Maj@k) is a sampling-based strategy that generates multiple solution candidates and selects the most common answer. This approach leverages the wisdom of crowds principle, assuming that the correct answer will appear more frequently among diverse generations.

### Maj@k Process

```mermaid
flowchart TD
    A["Mathematical Problem"] --> B["Generate k Different Solutions"]
    B --> C["Group Similar Answers"]
    C --> D["Select Most Common Answer"]
    D --> E["Compare with Ground Truth"]
    
    subgraph "group_pred Function"
        F["Input: Array of k Predictions"] --> G["Strip Unnecessary Characters"]
        G --> H["Count Occurrences of Each Answer"]
        H --> I["Group Same Answers Together"]
        I --> J["Return Most Common Answer"]
    end
    
    C -.-> F
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
```

### Implementation Details

The Maj@k evaluation is implemented in the `eval_maj_k_metrics` function, which:

1. Takes a data path and the number of samples k as input
2. Loads evaluation data from a JSONL file
3. For each problem:
   - Takes the first k predictions from the sample
   - Uses the `group_pred` function to identify the most common answer
   - Compares this answer with the ground truth
4. Calculates and returns the overall accuracy

The core grouping logic is implemented in the `group_pred` function, which either performs exact string matching or mathematical equality checking to determine when two answers are equivalent.

```python
def group_pred(preds, strip=True, use_symbol=False):
    # Groups predictions and returns the majority prediction
    # Optionally uses mathematical equality checking with use_symbol=True
```

For Qwen2.5-Math-Instruct, the recommended sampling parameters are:
- temperature = 0.7
- top_p = 0.8

Sources: [evaluation/rm_maj_eval.py:76-90](), [evaluation/rm_maj_eval.py:17-47](), [README.md:110-111]()

## Reward Model Ranking (RM@k)

Reward Model Ranking (RM@k) leverages a specially trained mathematical reward model to score multiple solution candidates and select the highest-scoring one. This approach aims to identify the most mathematically sound reasoning process.

### RM@k Process

```mermaid
flowchart TD
    A["Mathematical Problem"] --> B["Generate k Different Solutions"]
    B --> C["Score Each Solution Using Qwen2.5-Math-RM-72B"]
    C --> D["Select Solution with Highest Score"]
    D --> E["Compare with Ground Truth"]
    
    subgraph "eval_rm_k_metrics Function"
        F["Input: Array of k Predictions"] --> G["Extract Prediction Scores"]
        G --> H["Find Index of Highest Score"]
        H --> I["Return Prediction at That Index"]
    end
    
    C -.-> F
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
```

### Implementation Details

The RM@k evaluation is implemented in the `eval_rm_k_metrics` function, which:

1. Takes a data path and the number of samples k as input
2. Loads evaluation data from a JSONL file
3. For each problem:
   - Takes the first k predictions and their corresponding scores
   - Identifies the index with the maximum score
   - Uses the prediction at that index for evaluation
4. Calculates and returns the overall accuracy

The Qwen2.5-Math-RM-72B reward model plays a crucial role in this process, scoring each solution based on its mathematical validity, reasoning clarity, and correctness.

Sources: [evaluation/rm_maj_eval.py:50-73](), [README.md:107-149]()

## Mathematical Equality Checking

Both Maj@k and RM@k rely on the ability to determine when two mathematically expressed answers are equivalent, even if they're written differently. This is handled by the `math_equal_timeout` function:

```python
@timeout_decorator.timeout(5)
def math_equal_timeout(pred, gt):
    try:
        return math_equal(pred, gt)
    except Exception as e:
        print("Timeout error:", e)
        return False
```

This function wraps the `math_equal` function with a timeout mechanism to prevent hanging on complex expressions. It allows the system to recognize that answers like "0.5" and "1/2" are equivalent.

Sources: [evaluation/rm_maj_eval.py:8-14]()

## Comparison of Evaluation Methods

Each evaluation method offers different trade-offs in terms of accuracy, computational cost, and applicability to different mathematical tasks:

| Method | Description | Strengths | Limitations | Best For |
|--------|-------------|-----------|-------------|----------|
| Greedy | Single deterministic solution | Fast, resource-efficient | Can miss correct answers in uncertain cases | Quick evaluations, well-calibrated models |
| Maj@k | Most common answer among k samples | Robust to individual reasoning errors, no additional models required | May be dominated by common wrong answers | General-purpose evaluation, diverse reasoning paths |
| RM@k | Highest-scored answer among k samples | Can identify correct solutions even if rare, prioritizes sound reasoning | Requires RM model, computationally expensive | High-stake applications, complex mathematical problems |

The effectiveness of each method varies across different benchmarks, as shown in the README performance tables. For example, on MATH benchmark:

- With CoT reasoning, RM@8 typically outperforms Maj@8, which outperforms Greedy
- With TIR (Tool-integrated Reasoning), the gap between methods narrows, as model outputs become more deterministic

```mermaid
graph LR
    subgraph "Method Comparison Workflow"
        A["Mathematical Problem"] --> B["Model Inference"]
        
        B --> C["Greedy<br>(1 Solution)"]
        B --> D["Maj@k<br>(k Solutions)"]
        B --> E["RM@k<br>(k Solutions)"]
        
        C --> F["Direct Assessment"]
        D --> G["Group Similar<br>Answers"]
        E --> H["Apply Reward<br>Model"]
        
        G --> I["Most Common<br>Answer"]
        H --> J["Highest-Scored<br>Answer"]
        
        F --> K["Performance<br>Metrics"]
        I --> K
        J --> K
    end
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
    style G fill:#f5f5f5,stroke:#333
    style H fill:#f5f5f5,stroke:#333
    style I fill:#f5f5f5,stroke:#333
    style J fill:#f5f5f5,stroke:#333
    style K fill:#f5f5f5,stroke:#333
```

Sources: [README.md:175-205]()

## Generating Test Samples

To implement these evaluation methods, you must first generate multiple solution samples. This can be achieved by setting appropriate sampling parameters when generating model outputs:

```python
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512,
    do_sample=True,  # Enable sampling
    temperature=0.7,  # Controls randomness (higher = more diverse)
    top_p=0.8,        # Nucleus sampling parameter
    num_return_sequences=8  # Number of solutions to generate
)
```

For the RM@k method, you also need to use the Qwen2.5-Math-RM-72B model to score each generated solution:

```python
# Score a solution using the reward model
outputs = reward_model(input_ids=input_ids)
score = outputs[0]  # Get the score for the solution
```

Sources: [README.md:60-105](), [README.md:110-149]()

## When to Use Each Method

- **Greedy Decoding**: Use for quick preliminary evaluations, resource-constrained environments, or when you need deterministic outputs.
  
- **Maj@k**: Use as a general-purpose evaluation method that balances accuracy and computational cost. Recommended for most benchmark evaluations.
  
- **RM@k**: Use for challenging mathematical problems, competition-level tasks, or when you need the highest possible accuracy. Particularly effective for complex benchmarks like AIME and AMC.

For competitive benchmarks like AIME 2024 and AMC 2023, increasing k (e.g., to 64 or 256) can significantly improve performance, especially when using RM@k.

Sources: [README.md:189-205]()

---

# Page: Answer Processing

# Answer Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/parser.py](evaluation/parser.py)
- [evaluation/utils.py](evaluation/utils.py)

</details>



## Introduction

This document details the answer processing system within the Qwen2.5-Math evaluation framework. Answer processing is a critical component that handles how model-generated answers are extracted, normalized, and prepared for comparison with ground truth answers. Understanding this process is essential for accurate evaluation of mathematical reasoning capabilities.

For information about evaluation methods that use these processed answers, see [Evaluation Methods](#5.1). For details on running evaluations, see [Running Evaluations](#5.3).

Sources: [evaluation/parser.py:1-761]()

## Answer Processing Pipeline

The answer processing pipeline consists of three main stages: extraction, normalization, and comparison to ground truth. This pipeline ensures consistent evaluation across different mathematical reasoning benchmarks.

```mermaid
flowchart TB
    subgraph "Answer Processing Pipeline"
      A["Model Output"]
      B["Answer Extraction"]
      C["Answer Normalization"]
      D["Ground Truth Processing"]
      E["Answer Comparison"]
      F["Evaluation Result"]
      
      A --> B
      B --> C
      D --> E
      C --> E
      E --> F
    end
```

Sources: [evaluation/parser.py:499-569](), [evaluation/parser.py:212-350](), [evaluation/parser.py:575-651]()

## Answer Extraction

The answer extraction process identifies and isolates the final answer from verbose model outputs that often contain step-by-step reasoning.

### Extraction Methods

The system uses several strategies to extract answers based on common patterns in model outputs:

```mermaid
flowchart TD
    A["extract_answer()"] --> B{"Check Pattern"}
    B -->|"Contains 'boxed'"| C["Extract Content in Boxed"]
    B -->|"Contains 'final answer is'"| D["Extract After Trigger Phrase"]
    B -->|"Contains 'the answer is'"| E["Extract After Trigger Phrase"]
    B -->|"Contains '答案是' (Chinese)"| F["Extract After Chinese Trigger"]
    B -->|"No Pattern Found"| G{"use_last_number=True?"}
    G -->|"Yes"| H["Extract Last Number in Text"]
    G -->|"No"| I["Return Empty String"]
    
    C --> J["Answer Post-Processing"]
    D --> J
    E --> J
    F --> J
    H --> J
    I --> J
```

For specific datasets like multiple-choice questions (MMLU, SAT Math), the function looks for patterns like 'A', 'B', 'C', 'D', 'E' to extract the answer.

Sources: [evaluation/parser.py:499-569]()

### Dataset-Specific Extraction

The extraction process varies by dataset type:

| Dataset Type | Extraction Method |
|--------------|-------------------|
| Multiple Choice (MMLU, SAT) | Extracts letter choices (A, B, C, D, E) |
| Mathematical (GSM8K, MATH) | Extracts numerical answers or expressions |
| Chinese Math | Supports Chinese answer formats and triggers |

Sources: [evaluation/parser.py:499-569](), [evaluation/parser.py:151-195]()

## Answer Normalization

Answer normalization is the process of standardizing both predicted and ground truth answers to ensure fair comparison, regardless of formatting differences.

```mermaid
flowchart TD
    A["strip_string()"] --> B["Remove Whitespace and Linebreaks"]
    B --> C["Remove LaTeX Commands"]
    C --> D["Remove Units"]
    D --> E["Fix Mathematical Notations"]
    E --> F["Standardize Fractions and Expressions"]
    
    subgraph "Unit Removal Process"
        D1["Remove Text Units"]
        D2["Remove Symbol Units (%, $, °)"]
        D --> D1
        D1 --> D2
    end
    
    subgraph "Math Notation Standardization"
        E1["Convert Word Numbers to Digits"]
        E2["Replace LaTeX Commands"]
        E3["Fix Fraction Notation"]
        E --> E1
        E1 --> E2
        E2 --> E3
    end
```

### Normalization Steps

The `strip_string` function applies the following transformations:

1. **Basic Cleaning**: Removes whitespace, linebreaks, and trailing punctuation
2. **LaTeX Standardization**: Converts LaTeX commands to standard forms
   - Replaces `\tfrac` and `\dfrac` with `\frac`
   - Standardizes inequality symbols (`\leq` → `\le`, etc.)
3. **Unit Removal**: Removes common units like miles, dollars, etc.
4. **Number Formatting**: Standardizes numerical representations
5. **Fraction Formatting**: Converts notations like `a/b` to `\frac{a}{b}`
6. **Symbol Handling**: Processes mathematical symbols consistently

Sources: [evaluation/parser.py:212-350]()

## Ground Truth Processing

Ground truth answers from different datasets require specialized processing before they can be compared with model predictions.

```mermaid
flowchart LR
    A["parse_ground_truth()"] --> B{"Dataset Type"}
    
    B --> C["Math Dataset"]
    B --> D["GSM8K Dataset"]
    B --> E["Multiple Choice Dataset"]
    B --> F["Other Datasets"]
    
    C --> G["Extract from solution"]
    D --> H["Split on ####"]
    E --> I["Map index to letter"]
    F --> J["Dataset-specific extraction"]
    
    G --> K["Normalize Answer"]
    H --> K
    I --> K
    J --> K
```

The `parse_ground_truth` function:

1. Identifies the appropriate extraction method based on the dataset
2. Extracts the ground truth answer and, when available, the solution steps (CoT)
3. Normalizes the ground truth using the same process applied to model predictions
4. Handles special cases for certain datasets (e.g., STRIP_EXCEPTIONS)

Sources: [evaluation/parser.py:575-651]()

## Special Processing Cases

### Multiple Choice Answer Processing

For multiple-choice questions, answers are extracted using specialized functions:

```mermaid
flowchart TD
    A["Multiple Choice Processing"] --> B["extract_multi_choice_answer()"]
    A --> C["choice_answer_clean()"]
    
    B --> D["Search for patterns like 'answer is (A)'"]
    C --> E["Clean and standardize format"]
    
    D --> F["Return uppercase letter"]
    E --> G["Return final cleaned choice"]
```

The system handles triggers like "choice is" or "answer is" and standardizes output to uppercase letters.

Sources: [evaluation/parser.py:353-408]()

### Handling Mathematical Expressions

For mathematical answers, the system performs additional processing:

1. **LaTeX Conversion**: Processes LaTeX expressions for comparison
2. **Boxed Content Extraction**: Extracts content from `\boxed{}` expressions
3. **Numerical Standardization**: Converts expressions to standard forms

```mermaid
flowchart TD
    A["Mathematical Expression Processing"] --> B["_fix_fracs()"]
    A --> C["_fix_a_slash_b()"]
    A --> D["_fix_sqrt()"]
    A --> E["find_box()"]
    
    B --> F["Standardize Fraction Notation"]
    C --> G["Convert a/b to \\frac{a}{b}"]
    D --> H["Fix Square Root Notation"]
    E --> I["Extract Content from \\boxed{}"]
```

Sources: [evaluation/parser.py:10-108](), [evaluation/parser.py:411-432]()

## Unit Handling

The system recognizes and removes a wide variety of units from answers to enable numeric comparison:

1. Units of measurement (m, km, ft, etc.)
2. Currency symbols ($, ¥, etc.)
3. Temperature units (°C, °F)
4. Percentage symbols (%)

This is handled by the `strip_string` function, with special cases for certain datasets via the `skip_unit` parameter.

Sources: [evaluation/parser.py:73-207](), [evaluation/parser.py:212-350]()

## Usage in Evaluation Workflow

The answer processing system integrates with the broader evaluation framework:

```mermaid
flowchart TD
    A["Model Inference"] --> B["Generated Predictions"]
    B --> C["extract_answer()"]
    D["Dataset"] --> E["parse_ground_truth()"]
    
    C --> F["strip_string()"]
    E --> G["strip_string()"]
    
    F --> H["Normalized Prediction"]
    G --> I["Normalized Ground Truth"]
    
    H --> J["Evaluation Metric Calculation"]
    I --> J
    
    J --> K["Performance Report"]
```

During evaluation, both predictions and ground truths go through the same normalization process to ensure fair comparison.

Sources: [evaluation/utils.py:168-240](), [evaluation/parser.py:499-569](), [evaluation/parser.py:575-651]()

## Implementation Notes

### Regular Expression Patterns

The answer processing system uses several key regular expression patterns:

| Pattern | Purpose |
|---------|---------|
| `r"answer is \(?(?P<ans>[abcde])\)?"` | Extract multiple choice answers |
| `r"-?\d*\.?\d+"` | Extract numerical values |
| `r"\\text\{(.*?)\}"` | Remove LaTeX text commands |
| `r"(\d+)\.0*([^\d])"` | Clean trailing zeros |

Sources: [evaluation/parser.py:353-408](), [evaluation/parser.py:499-569]()

### Error Handling

The answer processing system includes error handling for various edge cases:

1. Empty answers
2. Malformed LaTeX
3. Multiple potential answers in a single response
4. Dataset-specific formatting challenges

This robust error handling ensures the evaluation process can proceed even when model outputs are unexpected or malformed.

Sources: [evaluation/parser.py:212-350](), [evaluation/parser.py:499-569]()

## Conclusion

The answer processing system is a critical component of the Qwen2.5-Math evaluation framework. By carefully extracting, normalizing, and comparing answers, it enables accurate assessment of mathematical reasoning capabilities across diverse benchmarks and model outputs.

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/README.md](evaluation/README.md)
- [evaluation/sh/run_eval_qwen2_math.sh](evaluation/sh/run_eval_qwen2_math.sh)

</details>



This page provides detailed instructions for evaluating Qwen2.5-Math models using the evaluation scripts provided in the repository. It covers the setup requirements, execution steps, and configuration options for running model evaluations across different model variants and sizes. For information about specific evaluation methods like Greedy, Maj@k, and RM@k, see [Evaluation Methods](#5.1). For details on how answers are processed during evaluation, see [Answer Processing](#5.2).

## Prerequisites and Setup

Before running evaluations, you need to install the required dependencies:

```bash
cd latex2sympy
pip install -e .
cd ..
pip install -r requirements.txt 
pip install vllm==0.5.1 --no-build-isolation
pip install transformers==4.42.3
```

Sources: [evaluation/README.md:1-10]()

## Evaluation Workflow

The evaluation process for Qwen2.5-Math models follows a structured workflow, starting with script configuration and ending with performance metrics.

```mermaid
flowchart TD
    A["Start Evaluation"] --> B["Set Environment Variables"]
    B --> C["Select PROMPT_TYPE"]
    C --> D["Specify MODEL_NAME_OR_PATH"]
    D --> E["Execute eval.sh Script"]
    E --> F["Model Loading"]
    F --> G["Dataset Processing"]
    G --> H["Inference on Benchmarks"]
    H --> I["Answer Extraction"]
    I --> J["Result Calculation"]
    J --> K["Performance Metrics Output"]

    classDef default font-size:14px;
```

Sources: [evaluation/README.md:12-49](), [evaluation/sh/run_eval_qwen2_math.sh:1-36]()

## Running Evaluations for Different Models

You can evaluate both Qwen2.5-Math-Instruct and Qwen2-Math-Instruct series models using the provided scripts. The evaluation process requires setting three key parameters:

1. `CUDA_VISIBLE_DEVICES`: GPU device allocation
2. `PROMPT_TYPE`: Prompt template to use
3. `MODEL_NAME_OR_PATH`: Path to the model

### Evaluation Command Structure

```mermaid
graph LR
    A["bash sh/eval.sh"] --> B["PROMPT_TYPE"]
    A --> C["MODEL_NAME_OR_PATH"]
    
    B -->|"qwen25-math-cot"| D["Qwen2.5-Math-Instruct"]
    B -->|"qwen-boxed"| E["Qwen2-Math-Instruct"]
    
    C --> F["Model Repository Path"]
    
    G["CUDA_VISIBLE_DEVICES"] --> H["GPU Allocation"]
    H -->|"Small Models"| I["0"]
    H -->|"Large Models"| J["0,1,2,3"]
    
    subgraph "Script Parameters"
    B
    C
    end

    subgraph "Environment Variables"
    G
    end
```

Sources: [evaluation/README.md:12-49](), [evaluation/sh/run_eval_qwen2_math.sh:1-36]()

### Evaluating Qwen2.5-Math-Instruct Models

To evaluate Qwen2.5-Math-Instruct models, use the "qwen25-math-cot" prompt type:

```bash
# For Qwen2.5-Math-1.5B-Instruct (single GPU)
export CUDA_VISIBLE_DEVICES="0"
PROMPT_TYPE="qwen25-math-cot"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-1.5B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For Qwen2.5-Math-7B-Instruct (single GPU)
export CUDA_VISIBLE_DEVICES="0"
PROMPT_TYPE="qwen25-math-cot"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-7B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For Qwen2.5-Math-72B-Instruct (multiple GPUs)
export CUDA_VISIBLE_DEVICES="0,1,2,3"
PROMPT_TYPE="qwen25-math-cot"
MODEL_NAME_OR_PATH="Qwen/Qwen2.5-Math-72B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

Sources: [evaluation/README.md:15-30](), [evaluation/sh/run_eval_qwen2_math.sh:1-17]()

### Evaluating Qwen2-Math-Instruct Models

To evaluate Qwen2-Math-Instruct models, use the "qwen-boxed" prompt type:

```bash
# For Qwen2-Math-1.5B-Instruct (single GPU)
export CUDA_VISIBLE_DEVICES="0"
PROMPT_TYPE="qwen-boxed"
MODEL_NAME_OR_PATH="Qwen/Qwen2-Math-1.5B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For Qwen2-Math-7B-Instruct (single GPU)
export CUDA_VISIBLE_DEVICES="0"
PROMPT_TYPE="qwen-boxed"
MODEL_NAME_OR_PATH="Qwen/Qwen2-Math-7B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH

# For Qwen2-Math-72B-Instruct (multiple GPUs)
export CUDA_VISIBLE_DEVICES="0,1,2,3"
PROMPT_TYPE="qwen-boxed"
MODEL_NAME_OR_PATH="Qwen/Qwen2-Math-72B-Instruct"
bash sh/eval.sh $PROMPT_TYPE $MODEL_NAME_OR_PATH
```

Sources: [evaluation/README.md:33-48](), [evaluation/sh/run_eval_qwen2_math.sh:20-36]()

## Script Parameters and GPU Allocation

The evaluation scripts require specific configurations depending on the model size. Here's a summary of the key parameters and GPU allocation requirements:

| Model | PROMPT_TYPE | GPUs Required | CUDA_VISIBLE_DEVICES |
|-------|-------------|--------------|----------------------|
| Qwen2.5-Math-1.5B-Instruct | qwen25-math-cot | 1 | "0" |
| Qwen2.5-Math-7B-Instruct | qwen25-math-cot | 1 | "0" |
| Qwen2.5-Math-72B-Instruct | qwen25-math-cot | 4 | "0,1,2,3" |
| Qwen2-Math-1.5B-Instruct | qwen-boxed | 1 | "0" |
| Qwen2-Math-7B-Instruct | qwen-boxed | 1 | "0" |
| Qwen2-Math-72B-Instruct | qwen-boxed | 4 | "0,1,2,3" |

Sources: [evaluation/README.md:15-48](), [evaluation/sh/run_eval_qwen2_math.sh:1-36]()

## Running All Evaluations

For convenience, you can run evaluations on all Qwen2.5-Math and Qwen2-Math models by executing the `run_eval_qwen2_math.sh` script:

```bash
bash sh/run_eval_qwen2_math.sh
```

This script will evaluate all models in sequence, applying the appropriate prompt types and GPU allocations for each model.

Sources: [evaluation/sh/run_eval_qwen2_math.sh:1-36]()

## Evaluation Components and Interactions

The evaluation process involves multiple components working together to produce the final metrics:

```mermaid
graph TD
    A["run_eval_qwen2_math.sh"] --> B["eval.sh"]
    
    B --> C["MODEL_NAME_OR_PATH"]
    B --> D["PROMPT_TYPE"]
    
    C --> E["Model Loading"]
    D --> F["Prompt Template Selection"]
    
    F -->|"qwen25-math-cot"| G["Qwen2.5-Math CoT Template"]
    F -->|"qwen-boxed"| H["Qwen2 Boxed Template"]
    
    E --> I["Model Inference"]
    G --> I
    H --> I
    
    I --> J["Answer Extraction"]
    J --> K["Metric Calculation"]
    K --> L["Output Results"]
    
    subgraph "Script Parameters"
    C
    D
    end
    
    subgraph "Evaluation Process"
    E
    F
    I
    J
    K
    end
```

Sources: [evaluation/README.md:12-49](), [evaluation/sh/run_eval_qwen2_math.sh:1-36]()

## Important Notes

1. **GPU Requirements**: The 72B models require at least 4 GPUs with sufficient memory. Smaller models (1.5B and 7B) can run on a single GPU.

2. **Prompt Types**: The prompt type must match the model series - use "qwen25-math-cot" for Qwen2.5-Math models and "qwen-boxed" for Qwen2-Math models.

3. **Model Paths**: The `MODEL_NAME_OR_PATH` parameter can point to either local model files or Hugging Face model IDs.

4. **Dependencies**: Make sure all required packages are installed before running evaluations.

Sources: [evaluation/README.md:1-49](), [evaluation/sh/run_eval_qwen2_math.sh:1-36]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides practical instructions for using the Qwen2.5-Math models to solve mathematical problems. It covers installation, inference with various frameworks, and guidance on choosing the appropriate model and reasoning approach for your use case. For information about the model family and their capabilities, see [Model Family](#2), and for details on evaluation methods, see [Evaluation Framework](#5).

## Installation and Setup

To use Qwen2.5-Math models, you need to have the following requirements:

- Python 3.8 or higher
- `transformers` library version 4.37.0 or higher (mandatory requirement)

You can install the required packages with:

```bash
pip install transformers>=4.37.0
```

For the mathematical reward model, you'll also need to set `trust_remote_code=True` when loading the model.

Sources: [README.md:37-47]()

## Model Selection

When using Qwen2.5-Math, you need to select the appropriate model based on your computational resources and use case.

### Model Types

Qwen2.5-Math offers two types of models:

1. **Base Models**: These are better suited for few-shot inference and as starting points for fine-tuning.
   - Qwen2.5-Math-1.5B
   - Qwen2.5-Math-7B
   - Qwen2.5-Math-72B

2. **Instruction-tuned Models**: These are optimized for direct interaction with zero-shot inference.
   - Qwen2.5-Math-1.5B-Instruct
   - Qwen2.5-Math-7B-Instruct
   - Qwen2.5-Math-72B-Instruct

3. **Reward Model**: Used for evaluation and ranking multiple solutions.
   - Qwen2.5-Math-RM-72B

### Model Inference Architecture

```mermaid
flowchart TD
    A["User Input"] --> B["Model Selection"]
    
    B --> C["Base Models"]
    B --> D["Instruction-tuned Models"]
    
    C --> E["Few-shot Prompting"]
    D --> F["Zero-shot Prompting"]
    
    E --> G["Reasoning Approach"]
    F --> G
    
    G --> H["Chain-of-Thought (CoT)"]
    G --> I["Tool-integrated Reasoning (TIR)"]
    
    H --> J["Response Generation"]
    I --> J
    
    style A stroke-width:2px
    style B stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:51-56]()

## Reasoning Approaches

Qwen2.5-Math models support two main reasoning approaches:

1. **Chain-of-Thought (CoT)**: The model performs step-by-step reasoning in natural language to solve math problems.
   - Best for problems that require logical deduction and can be solved through verbal reasoning
   - More interpretable for humans
   - Specified with system prompt: "Please reason step by step, and put your final answer within \\boxed{}."

2. **Tool-integrated Reasoning (TIR)**: The model leverages external tools like Python interpreters to solve problems.
   - Best for problems involving complex calculations, equations, or symbolic manipulation
   - More accurate for problems requiring precise computation
   - Specified with system prompt: "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."

### Reasoning Flow Comparison

```mermaid
flowchart LR
    subgraph "CoT"
        A1["Math Problem"] --> B1["Natural Language Reasoning"]
        B1 --> C1["Step-by-Step Solution"]
        C1 --> D1["Final Answer"]
    end
    
    subgraph "TIR"
        A2["Math Problem"] --> B2["Problem Analysis"]
        B2 --> C2["Python Code Generation"]
        C2 --> D2["Code Execution"]
        D2 --> E2["Final Answer"]
    end
    
    style A1 stroke-width:1px
    style A2 stroke-width:1px
    style D1 stroke-width:1px
    style E2 stroke-width:1px
```

Sources: [README.md:78-87]()

## Inference with Transformers

### Basic Inference with Instruction-tuned Models

Here's how to use the instruction-tuned models with Hugging Face Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Select model size based on your resources
model_name = "Qwen/Qwen2.5-Math-7B-Instruct"  # Available sizes: 1.5B, 7B, 72B
device = "cuda"  # The device to load the model onto

# Load model and tokenizer
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Prepare your math problem
prompt = "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."

# Create messages with the desired reasoning approach
# For Chain-of-Thought reasoning:
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]

# Apply chat template and generate response
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)
model_inputs = tokenizer([text], return_tensors="pt").to(device)

# Generate response
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512
)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

# Decode the response
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
print(response)
```

For Tool-integrated Reasoning, simply change the system prompt to:

```python
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": prompt}
]
```

Note: For 72B models, you may need multiple GPUs:

```python
# For 72B models
export CUDA_VISIBLE_DEVICES="0,1,2,3"  # Use multiple GPUs
model_name = "Qwen/Qwen2.5-Math-72B-Instruct"
```

Sources: [README.md:58-105]()

### Generation Parameters

For optimal results with Qwen2.5-Math-Instruct models when using sampling strategies like majority voting (Maj@k) or reward model ranking (RM@k), use the following generation parameters:

```python
# For Qwen2.5-Math-Instruct models
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512,
    temperature=0.7,  # Lower than the default
    top_p=0.8,        # Lower than the default
    num_return_sequences=8  # For maj@8 or RM@8
)
```

Note that these parameters differ from those recommended for Qwen2-Math-Instruct models, which use `temperature=1.0` and `top_p=0.9`.

Sources: [README.md:110-112]()

### Using the Reward Model

The mathematical reward model, Qwen2.5-Math-RM-72B, can be used to rank multiple solutions generated with different sampling parameters. Here's how to use it:

```python
import torch
from transformers import AutoModel, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-RM-72B"
device = "auto"  # The device to load the model onto

# Load the reward model with trust_remote_code
model = AutoModel.from_pretrained(
    model_name, 
    device_map=device, 
    torch_dtype=torch.bfloat16,
    trust_remote_code=True,
).eval()

tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)

# Prepare a conversation with a math problem and solution
chat = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?"},
    {"role": "assistant", "content": "To determine how much Janet makes from selling the duck eggs at the farmers' market, we need to follow these steps:\n\n1. Calculate the total number of eggs laid by the ducks each day.\n2. Determine how many eggs Janet eats and bakes for herself each day.\n3. Find out how many eggs are left to be sold.\n4. Calculate the revenue from selling the remaining eggs at $2 per egg.\n\nLet's start with the first step:\n\n1. Janet's ducks lay 16 eggs per day.\n\nNext, we calculate how many eggs Janet eats and bakes for herself each day:\n\n2. Janet eats 3 eggs for breakfast every morning.\n3. Janet bakes 4 eggs for her friends every day.\n\nSo, the total number of eggs Janet eats and bakes for herself each day is:\n\\[ 3 + 4 = 7 \\text{ eggs} \\]\n\nNow, we find out how many eggs are left to be sold:\n\\[ 16 - 7 = 9 \\text{ eggs} \\]\n\nFinally, we calculate the revenue from selling the remaining eggs at $2 per egg:\n\\[ 9 \\times 2 = 18 \\text{ dollars} \\]\n\nTherefore, Janet makes \\boxed{18} dollars every day at the farmers' market."}
]

# Convert the conversation to the format expected by the model
conversation_str = tokenizer.apply_chat_template(
    chat, 
    tokenize=False, 
    add_generation_prompt=False
)

# Encode the conversation
input_ids = tokenizer.encode(
    conversation_str, 
    return_tensors="pt", 
    add_special_tokens=False
).to(model.device)

# Get the reward score
outputs = model(input_ids=input_ids)
print(outputs[0])  # This will output the reward score
```

To implement RM@k, you would:
1. Generate k different solutions for a problem using the instruction model
2. Score each solution with the reward model
3. Select the solution with the highest score

Sources: [README.md:107-150]()

## Inference Pipeline

The following diagram shows the complete inference pipeline for using Qwen2.5-Math models:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    participant RewardModel as "Qwen2.5-Math-RM-72B (Optional)"
    
    User->>Tokenizer: Create problem prompt
    Tokenizer->>Tokenizer: apply_chat_template()
    Tokenizer->>Model: Tokenized input
    
    alt Single Generation (Greedy)
        Model->>Model: generate(temperature=0, top_p=1)
        Model->>Tokenizer: Generated token IDs
        Tokenizer->>User: Single solution
    else Multiple Generations (Maj@k or RM@k)
        Model->>Model: generate(temperature=0.7, top_p=0.8, num_return_sequences=k)
        Model->>Tokenizer: k sets of generated token IDs
        Tokenizer->>User: k different solutions
        
        opt If using RM@k
            User->>RewardModel: Send k solutions for scoring
            RewardModel->>User: Return scores for each solution
            User->>User: Select solution with highest score
        end
        
        opt If using Maj@k
            User->>User: Group similar answers
            User->>User: Select most common answer
        end
    end
    
    Note over User,RewardModel: Final answer is obtained from the boxed content in the solution
```

Sources: [README.md:62-150]()

## Inference with ModelScope

ModelScope is recommended for users in mainland China as it helps solve issues with downloading checkpoints. The usage pattern is similar to Hugging Face Transformers but uses ModelScope's `snapshot_download` function to reliably download the model:

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

# Download the model
model_dir = snapshot_download('qwen/Qwen2.5-Math-7B-Instruct')

# Load the model and tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map='auto',
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
)

# The rest of the inference code is the same as with Hugging Face Transformers
```

Sources: [README.md:152-153]()

## Local Demo with Qwen-Agent

For an interactive experience with the Tool-integrated Reasoning (TIR) capabilities of Qwen2.5-Math, you can use the Qwen-Agent project. This allows you to run code locally and see how the model integrates with tools:

1. Clone the Qwen-Agent repository:
```bash
git clone https://github.com/QwenLM/Qwen-Agent.git
cd Qwen-Agent
```

2. Follow the installation instructions in the Qwen-Agent repository

3. Configure the demo to use a Qwen2.5-Math model and the TIR system prompt

The Qwen-Agent provides a user interface where you can input math problems and see how the model uses Python code execution to solve them.

Sources: [README.md:155-157]()

## Advanced Usage

### Sampling Strategies for Improved Accuracy

Qwen2.5-Math supports three main sampling strategies, each with its own trade-offs:

1. **Greedy Decoding**: Generates a single deterministic output by always selecting the most probable token.
   - Fastest method
   - Less accurate on complex problems
   - Suitable for simple or well-defined problems

2. **Majority Voting (Maj@k)**: Generates k different solutions and selects the most common answer.
   - Requires generating k solutions (typically k=8)
   - More accurate than greedy decoding
   - Suitable for problems with a clear consensus answer

3. **Reward Model Ranking (RM@k)**: Generates k different solutions, scores them with the reward model, and selects the highest-scoring solution.
   - Requires both the main model and the reward model
   - Most accurate method
   - Suitable for complex problems where quality varies among solutions

#### Sampling Strategy Comparison

```mermaid
graph TD
    A["Input Math Problem"] --> B["Generate Solutions"]
    
    B --> C["Greedy (1 solution)"]
    B --> D["Maj@k (k solutions)"]
    B --> E["RM@k (k solutions)"]
    
    C --> F["Single Output"]
    
    D --> G["Group Similar Answers"]
    G --> H["Select Most Common Answer"]
    
    E --> I["Score Each Solution with RM"]
    I --> J["Select Highest-Scoring Solution"]
    
    F --> K["Final Answer"]
    H --> K
    J --> K
    
    style A stroke-width:2px
    style B stroke-width:2px
    style K stroke-width:2px
```

### Resource Requirements

The model size and inference strategy you choose will depend on your available computational resources:

| Model | Parameters | Min. GPU Memory (FP16) | Recommended GPUs | Suggested Batch Size |
|-------|------------|------------------------|------------------|----------------------|
| Qwen2.5-Math-1.5B-Instruct | 1.5B | 3GB | Single GPU | 1-8 |
| Qwen2.5-Math-7B-Instruct | 7B | 14GB | Single GPU | 1-4 |
| Qwen2.5-Math-72B-Instruct | 72B | 150GB | Multiple GPUs | 1 |
| Qwen2.5-Math-RM-72B | 72B | 150GB | Multiple GPUs | 1 |

For the 72B models, you'll typically need to distribute the model across multiple GPUs:

```bash
export CUDA_VISIBLE_DEVICES="0,1,2,3"  # Use multiple GPUs
```

Sources: [README.md:47](), [README.md:244-248]()

## Troubleshooting and Tips

1. **Answer Extraction**: Models are trained to format their final answers within `\boxed{}`. You can extract the answer using a simple regex pattern:
   ```python
   import re
   answer_match = re.search(r'\\boxed\{(.*?)\}', response)
   if answer_match:
       answer = answer_match.group(1)
   ```

2. **Version Compatibility**: Ensure you're using `transformers>=4.37.0` as earlier versions don't support Qwen2 codes.

3. **Memory Issues**: If you encounter out-of-memory errors:
   - Try a smaller model variant (1.5B or 7B instead of 72B)
   - Reduce batch size
   - Use `device_map="auto"` to let the library handle memory allocation
   - Consider quantization (8-bit or 4-bit) for reduced memory usage

4. **Chinese vs. English Problems**: Qwen2.5-Math supports both Chinese and English math problems with the same prompting approach. No special handling is needed to switch between languages.

Sources: [README.md:26](), [README.md:37-45]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing and setting up the Qwen2.5-Math models. It covers the software requirements, hardware considerations, installation methods, and basic verification steps. For instructions on running inference with specific frameworks, see [Inference with Transformers](#6.2) and [Inference with ModelScope](#6.3).

## System Requirements

Before installing Qwen2.5-Math, ensure your system meets the following requirements.

### Software Requirements

- **Python**: Python 3.8 or higher
- **PyTorch**: Version 2.0.0 or higher recommended
- **Transformers**: Version 4.37.0 or higher **required**

```
pip install transformers>=4.37.0
```

> **Important**: Transformers 4.37.0+ is mandatory as it includes integrated Qwen2 code necessary for running Qwen2.5-Math models.

Sources: [README.md:37-45]()

### Hardware Requirements

The hardware requirements vary depending on the model size you plan to use:

| Model Size | Minimum GPU Memory | Recommended Configuration |
|------------|-------------------|--------------------------|
| 1.5B       | 3 GB              | Single GPU               |
| 7B         | 15 GB             | Single GPU (16GB+)       |
| 72B        | 70 GB             | Multiple GPUs            |

For the 72B model, a multi-GPU setup is typically required, as shown in the evaluation examples.

Sources: [README.md:47](), [README.md:244-247]()

## Installation Methods

There are three primary methods to install and use Qwen2.5-Math models:

```mermaid
flowchart TB
    A["Installation Methods"] --> B["Hugging Face Transformers"]
    A --> C["ModelScope"]
    A --> D["Local Demo (Qwen-Agent)"]
    
    B --> B1["pip install transformers>=4.37.0"]
    B --> B2["Load model with from_pretrained()"]
    
    C --> C1["pip install modelscope"]
    C --> C2["Use snapshot_download()"]
    
    D --> D1["Clone Qwen-Agent repository"]
    D --> D2["Setup for TIR capabilities"]
    
    style A stroke-width:2px
    style B,C,D stroke-width:1px
```

Diagram: Installation Method Overview

Sources: [README.md:58-153](), [README.md:155-157]()

### Method 1: Hugging Face Transformers

The most straightforward method is using Hugging Face Transformers:

1. Install required packages:
   ```
   pip install transformers>=4.37.0 torch>=2.0.0
   ```

2. Load the model and tokenizer:
   ```python
   from transformers import AutoModelForCausalLM, AutoTokenizer
   
   model_name = "Qwen/Qwen2.5-Math-7B-Instruct"  # Choose appropriate model
   device = "cuda"  # the device to load the model onto
   
   model = AutoModelForCausalLM.from_pretrained(
       model_name,
       torch_dtype="auto",
       device_map="auto"
   )
   tokenizer = AutoTokenizer.from_pretrained(model_name)
   ```

For larger models (72B), you may need to adjust the `device_map` parameter for multi-GPU setups.

Sources: [README.md:62-74]()

### Method 2: ModelScope

ModelScope is particularly recommended for users in mainland China as it helps solve checkpoint downloading issues:

1. Install ModelScope:
   ```
   pip install modelscope
   ```

2. Use `snapshot_download` to reliably download the model:
   ```python
   from modelscope import snapshot_download
   from transformers import AutoModelForCausalLM, AutoTokenizer
   
   model_dir = snapshot_download('Qwen/Qwen2.5-Math-7B-Instruct')
   
   model = AutoModelForCausalLM.from_pretrained(
       model_dir,
       torch_dtype="auto",
       device_map="auto"
   )
   tokenizer = AutoTokenizer.from_pretrained(model_dir)
   ```

Sources: [README.md:152-153]()

### Method 3: Local Demo (Qwen-Agent)

For users who want to experience the Tool-Integrated Reasoning (TIR) capabilities:

1. Clone the Qwen-Agent repository:
   ```
   git clone https://github.com/QwenLM/Qwen-Agent.git
   cd Qwen-Agent
   ```

2. Follow the setup instructions in the Qwen-Agent repository to configure the environment for TIR with Qwen2.5-Math.

Sources: [README.md:155-157]()

## Model Selection Guide

```mermaid
flowchart TD
    A["Model Selection"] --> B{"Use Case"}
    
    B -->|"Few-Shot Learning\nFine-tuning"| C["Base Models"]
    B -->|"Direct Problem Solving"| D["Instruction-tuned Models"]
    B -->|"Solution Evaluation"| E["Reward Model"]
    
    C --> C1["Qwen2.5-Math-1.5B"]
    C --> C2["Qwen2.5-Math-7B"]
    C --> C3["Qwen2.5-Math-72B"]
    
    D --> D1["Qwen2.5-Math-1.5B-Instruct"]
    D --> D2["Qwen2.5-Math-7B-Instruct"]
    D --> D3["Qwen2.5-Math-72B-Instruct"]
    
    E --> E1["Qwen2.5-Math-RM-72B"]
    
    style A stroke-width:2px
    style B stroke-width:1.5px
```

Diagram: Model Selection Based on Use Case

Sources: [README.md:22-26](), [README.md:51-56]()

### Base Models vs. Instruction Models

- **Base Models** (Qwen2.5-Math-1.5B/7B/72B): Best for few-shot learning and as a starting point for fine-tuning on specific tasks.
- **Instruction Models** (Qwen2.5-Math-1.5B/7B/72B-Instruct): Optimized for direct problem-solving through Chain-of-Thought (CoT) or Tool-integrated Reasoning (TIR).
- **Reward Model** (Qwen2.5-Math-RM-72B): Specialized for evaluating and ranking mathematical solutions.

Sources: [README.md:51-56](), [README.md:106-107]()

### Size Considerations

Choose the model size based on your hardware constraints and performance requirements:

- **1.5B**: Lightweight model, requires minimal GPU memory, suitable for resource-constrained environments
- **7B**: Balance of performance and resource requirements, recommended for most applications
- **72B**: Highest performance, requires multiple GPUs for efficient inference

Sources: [README.md:163-186]()

## Loading the Reward Model

The mathematical reward model (Qwen2.5-Math-RM-72B) requires a slightly different loading process:

```python
import torch
from transformers import AutoModel, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-RM-72B"
device = "auto"  # the device to load the model onto

model = AutoModel.from_pretrained(
    model_name, 
    device_map=device, 
    torch_dtype=torch.bfloat16,
    trust_remote_code=True,
).eval()

tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
```

Note the use of `AutoModel` instead of `AutoModelForCausalLM` and the required `trust_remote_code=True` parameter.

Sources: [README.md:113-128]()

## Additional Setup for Evaluation

If you plan to run evaluations on the models, additional setup is required:

1. Install the latex2sympy package:
   ```
   cd latex2sympy
   pip install -e .
   cd ..
   ```

2. Install additional requirements:
   ```
   pip install -r requirements.txt
   pip install vllm==0.5.1 --no-build-isolation
   pip install transformers==4.42.3
   ```

> **Note**: Following the exact versions specified is critical for reproducing the reported benchmark scores.

Sources: [README.md:212-223]()

## Model Loading Process

```mermaid
sequenceDiagram
    participant User
    participant PyTorch
    participant Transformers
    participant "ModelLoader" as ML
    participant GPU
    
    User->>Transformers: AutoModelForCausalLM.from_pretrained()
    Transformers->>ML: Load config & check version
    ML->>ML: Validate transformers>=4.37.0
    ML->>PyTorch: Initialize model architecture
    PyTorch->>ML: Create model instance
    ML->>Transformers: Load weights from HF/ModelScope
    Transformers->>ML: Return loaded weights
    ML->>PyTorch: Apply weights to model
    PyTorch->>GPU: Move model to device(s)
    PyTorch->>ML: Return ready model
    ML->>Transformers: Finalize model setup
    Transformers->>User: Return usable model
```

Diagram: Model Loading Sequence

Sources: [README.md:62-74](), [README.md:113-128]()

## Verification of Installation

After installation, verify your setup with a simple test:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Choose the appropriate model based on your hardware
model_name = "Qwen/Qwen2.5-Math-1.5B-Instruct"  # Smallest model for quick testing
device = "cuda"

try:
    # Load model and tokenizer
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype="auto",
        device_map="auto"
    )
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    # Create a simple test prompt
    prompt = "What is 2+2?"
    messages = [
        {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
        {"role": "user", "content": prompt}
    ]
    
    # Apply chat template and tokenize
    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )
    model_inputs = tokenizer([text], return_tensors="pt").to(device)
    
    # Generate response
    generated_ids = model.generate(
        **model_inputs,
        max_new_tokens=128
    )
    generated_ids = [
        output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
    ]
    
    # Decode and print response
    response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
    print("Model Response:", response)
    print("Installation verified successfully!")
    
except Exception as e:
    print(f"Installation verification failed with error: {e}")
```

Sources: [README.md:62-105]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| ImportError related to transformers | Transformers version < 4.37.0 | Update with `pip install transformers>=4.37.0` |
| CUDA out of memory | Insufficient GPU VRAM | Use a smaller model or enable offloading with `device_map="auto"` |
| Model download errors | Network connectivity issues | Try using ModelScope's `snapshot_download()` |
| Slow inference | Inappropriate data type | Ensure using `torch_dtype="auto"` or `torch.bfloat16` |
| Missing dependencies for evaluation | Incomplete installation | Follow the evaluation-specific setup steps |

Sources: [README.md:37-45](), [README.md:210-223]()

## Further Reading

For more information on using the installed models, please refer to:
- [Inference with Transformers](#6.2) for details on running inference using Hugging Face Transformers
- [Inference with ModelScope](#6.3) for details on using ModelScope
- [Evaluation Framework](#5) for information on evaluating model performance
- [Reasoning Approaches](#3) to understand Chain-of-Thought and Tool-integrated Reasoning approaches

---

# Page: Inference with Transformers

# Inference with Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical guide on how to run inference with Qwen2.5-Math models using the Hugging Face Transformers library. It covers model loading, generating responses, and using different reasoning approaches. For installation instructions, see [Installation and Setup](#6.1). For inference using ModelScope, see [Inference with ModelScope](#6.3).

## Requirements

Before running inference with Transformers, ensure you have the required dependencies:

```
transformers>=4.37.0
torch
```

The minimum version requirement for `transformers` is critical as Qwen2 code integration began with version 4.37.0.

Sources: [README.md:37-45]()

## Model Loading

Loading Qwen2.5-Math models follows the standard Transformers pattern with some model-specific considerations:

```mermaid
flowchart LR
    A["Model Selection"] --> B["AutoModel Loading"]
    B --> C["Tokenizer Loading"]
    C --> D["Model Ready for Inference"]
    
    subgraph "Model Selection Process"
        A1["Base Model?"] --> |"Yes"| A2["Qwen2.5-Math-{size}"]
        A1 --> |"No"| A3["Instruction Model?"]
        A3 --> |"Yes"| A4["Qwen2.5-Math-{size}-Instruct"]
        A3 --> |"No"| A5["Reward Model?"]
        A5 --> |"Yes"| A6["Qwen2.5-Math-RM-72B"]
    end
    
    subgraph "Model Loading Details"
        B1["AutoModelForCausalLM.from_pretrained()"] --> B2["dtype configuration"]
        B2 --> B3["device_map configuration"]
    end
```

**Model Loading Process**

1. Select the appropriate model variant based on your needs:
   - Base models: `Qwen2.5-Math-1.5B/7B/72B`
   - Instruction-tuned models: `Qwen2.5-Math-1.5B/7B/72B-Instruct`
   - Reward model: `Qwen2.5-Math-RM-72B`

2. Load the model using `AutoModelForCausalLM` for base and instruction models:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Qwen/Qwen2.5-Math-72B-Instruct"  # Example model
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype="auto",  # Or explicitly set to torch.bfloat16
    device_map="auto"    # Automatic device mapping
)
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

For the reward model, use `AutoModel` with `trust_remote_code=True`:

```python
from transformers import AutoModel, AutoTokenizer
import torch

model_name = "Qwen/Qwen2.5-Math-RM-72B"
model = AutoModel.from_pretrained(
    model_name,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
).eval()
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
```

Sources: [README.md:58-147]()

## Inference Approaches

Qwen2.5-Math models support two main reasoning approaches:

```mermaid
flowchart TD
    A["Math Problem"] --> B{"Select Reasoning Approach"}
    B -->|"Chain-of-Thought (CoT)"| C["Step-by-step Reasoning"]
    B -->|"Tool-integrated Reasoning (TIR)"| D["Code Generation & Execution"]
    
    C --> E["Response Generation"]
    D --> E
    
    subgraph "CoT System Prompt"
        C1["Please reason step by step, and put your final answer within \\boxed{}."]
    end
    
    subgraph "TIR System Prompt"
        D1["Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."]
    end
```

### Chain-of-Thought (CoT) Inference

Chain-of-Thought prompts the model to solve problems step-by-step without external tools:

```python
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."}
]
```

### Tool-integrated Reasoning (TIR) Inference

Tool-integrated Reasoning encourages the model to generate executable code to solve the problem:

```python
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."}
]
```

Sources: [README.md:75-87]()

## Generating Responses

The complete inference workflow consists of these steps:

```mermaid
flowchart LR
    A["Prepare Prompt"] --> B["Apply Chat Template"]
    B --> C["Tokenize Input"]
    C --> D["Generate Response"]
    D --> E["Decode Output"]
    
    subgraph "Chat Template Application"
        B1["tokenizer.apply_chat_template()"] --> B2["Formatted Prompt"]
    end
    
    subgraph "Generation Parameters"
        D1["Temperature"] --> D3["Generation Strategy"]
        D2["Top-p"] --> D3
        D3 --> D4["model.generate()"]
    end
```

Here's a complete example of the inference workflow:

```python
# Apply chat template to format the conversation
text = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True
)

# Tokenize the formatted text
model_inputs = tokenizer([text], return_tensors="pt").to(device)

# Generate response
generated_ids = model.generate(
    **model_inputs,
    max_new_tokens=512,
    temperature=0.7,  # Recommended for Qwen2.5-Math-Instruct
    top_p=0.8         # Recommended for Qwen2.5-Math-Instruct
)

# Extract only the generated part (excluding the input)
generated_ids = [
    output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
]

# Decode the generated tokens to text
response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
```

### Generation Parameters

Generation parameters should be adjusted based on the model and use case:

| Model | Strategy | Temperature | Top-p |
|-------|----------|-------------|-------|
| Qwen2.5-Math-Instruct | Greedy | 0.0 | 1.0 |
| Qwen2.5-Math-Instruct | maj@8/RM@8 | 0.7 | 0.8 |
| Qwen2-Math-Instruct | maj@8/RM@8 | 1.0 | 0.9 |

Sources: [README.md:88-105](), [README.md:110-112]()

## Using the Reward Model

The reward model (Qwen2.5-Math-RM-72B) can be used to score mathematical responses and implement the RM@k sampling strategy:

```mermaid
flowchart TD
    A["Prepare Math Problem"] --> B["Generate k Solutions"]
    B --> C["Score Each Solution with RM"]
    C --> D["Select Highest-Scoring Solution"]
    
    subgraph "Solution Generation"
        B1["Temperature=0.7, top_p=0.8"] --> B2["k different solutions"]
    end
    
    subgraph "Reward Model Scoring"
        C1["Format each solution"] --> C2["tokenizer.apply_chat_template()"]
        C2 --> C3["model(input_ids)"]
        C3 --> C4["outputs[0]"] 
    end
```

Here's how to use the reward model to score a solution:

```python
# Prepare the conversation to score
chat = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?"},
    {"role": "assistant", "content": "...solution to score..."}  # Complete solution here
]

# Format the conversation
conversation_str = tokenizer.apply_chat_template(
    chat, 
    tokenize=False, 
    add_generation_prompt=False
)

# Encode the conversation
input_ids = tokenizer.encode(
    conversation_str, 
    return_tensors="pt", 
    add_special_tokens=False
).to(model.device)

# Get the score
outputs = model(input_ids=input_ids)
score = outputs[0]  # Higher score indicates better solution
```

Sources: [README.md:113-149]()

## Complete Example

Here's a complete example that integrates all components to solve a math problem using the RM@k approach:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoModel

# 1. Load instruction model for generation
instruct_model_name = "Qwen/Qwen2.5-Math-72B-Instruct"
instruct_model = AutoModelForCausalLM.from_pretrained(
    instruct_model_name,
    torch_dtype=torch.bfloat16,
    device_map="auto"
)
instruct_tokenizer = AutoTokenizer.from_pretrained(instruct_model_name)

# 2. Load reward model for scoring
rm_model_name = "Qwen/Qwen2.5-Math-RM-72B"
rm_model = AutoModel.from_pretrained(
    rm_model_name,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
).eval()
rm_tokenizer = AutoTokenizer.from_pretrained(rm_model_name, trust_remote_code=True)

# 3. Define math problem
math_problem = "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."

# 4. Generate k solutions
k = 8
solutions = []

for _ in range(k):
    # Prepare CoT messages
    messages = [
        {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
        {"role": "user", "content": math_problem}
    ]
    
    # Format and tokenize
    text = instruct_tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )
    model_inputs = instruct_tokenizer([text], return_tensors="pt").to(instruct_model.device)
    
    # Generate with diversity
    generated_ids = instruct_model.generate(
        **model_inputs,
        max_new_tokens=512,
        temperature=0.7,
        top_p=0.8,
        do_sample=True
    )
    
    # Decode
    generated_ids = [
        output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
    ]
    solution = instruct_tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
    solutions.append(solution)

# 5. Score solutions with reward model
scores = []
for solution in solutions:
    chat = [
        {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
        {"role": "user", "content": math_problem},
        {"role": "assistant", "content": solution}
    ]
    
    conversation_str = rm_tokenizer.apply_chat_template(
        chat, 
        tokenize=False, 
        add_generation_prompt=False
    )
    
    input_ids = rm_tokenizer.encode(
        conversation_str, 
        return_tensors="pt", 
        add_special_tokens=False
    ).to(rm_model.device)
    
    outputs = rm_model(input_ids=input_ids)
    scores.append(outputs[0].item())

# 6. Select the best solution
best_solution_idx = scores.index(max(scores))
best_solution = solutions[best_solution_idx]
print(f"Best solution (score: {max(scores)}):\n{best_solution}")
```

Sources: [README.md:65-147]()

## Memory Requirements and Optimization

Memory requirements for Qwen2.5-Math models vary by size:

| Model Size | Approximate GPU Memory (BF16) | Recommended GPU Setup |
|------------|-------------------------------|------------------------|
| 1.5B       | ~3-4 GB                       | Single GPU             |
| 7B         | ~14-16 GB                     | Single GPU (≥16GB VRAM)|
| 72B        | ~145-150 GB                   | Multiple GPUs          |

For optimal performance with the 72B model, use multiple GPUs as shown in the evaluation scripts:

```bash
export CUDA_VISIBLE_DEVICES="0,1,2,3"  # For 72B models
```

Sources: [README.md:46-47](), [README.md:244-246]()

## Additional Notes

- Always use the boxed answer format (`\boxed{}`) in system prompts to ensure proper answer extraction.
- For reproducible results, use `temperature=0.0` (greedy decoding).
- For diverse solutions with sampling strategies (maj@k or RM@k), use the recommended temperature and top-p values.

Sources: [README.md:110-112]()

---

# Page: Inference with ModelScope

# Inference with ModelScope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive guide for using ModelScope to run inference with Qwen2.5-Math models. While [Inference with Transformers](#6.2) covers the Hugging Face implementation, this document focuses specifically on utilizing ModelScope, which is especially recommended for users in mainland China to address potential issues with model downloads and access.

## Introduction to ModelScope

ModelScope is a model-as-a-service platform developed by Alibaba that provides model hosting, inference APIs, and easy model downloading capabilities. For Qwen2.5-Math, ModelScope offers several advantages:

- Reliable access to model checkpoints for users in mainland China
- Simplified model downloading through the `snapshot_download` utility
- Integration with Alibaba Cloud services
- Native support for Qwen model family

```mermaid
flowchart LR
    subgraph "ModelScope Platform"
        A["ModelScope\nRepository"] -- "hosts" --> B["Qwen2.5-Math\nModels"]
        B -- "available as" --> C["Base Models\n(1.5B/7B/72B)"]
        B -- "available as" --> D["Instruct Models\n(1.5B/7B/72B-Instruct)"]
        B -- "available as" --> E["Reward Model\n(RM-72B)"]
    end
    
    subgraph "Client Application"
        F["ModelScope SDK"] -- "downloads" --> B
        F -- "performs" --> G["Inference"]
    end

    G -- "supports" --> H["CoT Reasoning"]
    G -- "supports" --> I["TIR Reasoning"]
```

Sources: [README.md:153-154]()

## Setting Up ModelScope

To use ModelScope with Qwen2.5-Math models, you'll need to install the ModelScope SDK and configure it properly.

### Installation

Start by installing the ModelScope SDK:

```bash
pip install modelscope
```

The ModelScope SDK is compatible with the same system requirements as the Qwen2.5-Math models, which include:
- transformers >= 4.37.0 (mandatory for Qwen2 architecture support)
- Appropriate GPU memory based on model size (1.5B, 7B, or 72B parameters)

Sources: [README.md:37-47]()

## Downloading Models with ModelScope

ModelScope provides a `snapshot_download` function that simplifies downloading model checkpoints, particularly helpful for users experiencing network issues when accessing models.

```mermaid
sequenceDiagram
    participant "User Code" as U
    participant "ModelScope SDK" as MS
    participant "ModelScope Hub" as MSH
    
    U->>MS: "snapshot_download(model_id)"
    MS->>MSH: "Request model checkpoint"
    MSH->>MS: "Download model files"
    MS->>U: "Return local path"
    
    U->>MS: "create_model(model_id)"
    MS->>U: "Return initialized model"
    
    Note over U,MSH: "ModelScope manages caching and ensures reliable downloads"
```

### Example Code for Downloading Qwen2.5-Math

```python
from modelscope import snapshot_download

# Download Qwen2.5-Math-72B-Instruct model
model_dir = snapshot_download('qwen/Qwen2.5-Math-72B-Instruct')
print(f"Model downloaded to: {model_dir}")
```

Sources: [README.md:153-154]()

## Running Inference with ModelScope

ModelScope provides two primary methods for inference with Qwen2.5-Math models:
1. Using the Pipeline API (high-level abstraction)
2. Using the Model API (more control over model configuration)

### Basic Inference with Pipeline API

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Initialize the pipeline
pipe = pipeline(
    task=Tasks.text_generation,
    model='qwen/Qwen2.5-Math-72B-Instruct',
    device='cuda'
)

# Setup message for Chain-of-Thought reasoning
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."}
]

# Run inference
result = pipe(messages)
print(result['response'])
```

### Advanced Inference with Model API

For more control over the model configuration and generation parameters:

```python
from modelscope.models import Model
from modelscope.preprocessors import Preprocessor

# Load model
model = Model.from_pretrained(
    'qwen/Qwen2.5-Math-72B-Instruct',
    device_map='auto',
    torch_dtype='bfloat16'
)
preprocessor = Preprocessor.from_pretrained('qwen/Qwen2.5-Math-72B-Instruct')

# Setup message for Tool-integrated Reasoning
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Janet's ducks lay 16 eggs per day. She eats three for breakfast every morning and bakes muffins for her friends every day with four. She sells the remainder at the farmers' market daily for $2 per fresh duck egg. How much in dollars does she make every day at the farmers' market?"}
]

# Preprocess input
inputs = preprocessor(messages)

# Generate with specific parameters
outputs = model.generate(
    inputs,
    max_new_tokens=512,
    temperature=0.7,
    top_p=0.8
)

print(preprocessor.decode(outputs))
```

Sources: [README.md:109-112](), [README.md:62-105]()

## Using the Reward Model with ModelScope

Qwen2.5-Math includes a mathematical reward model (Qwen2.5-Math-RM-72B) that can be used to rank multiple solutions. With ModelScope, you can use this model as follows:

```python
from modelscope.models import Model

# Load reward model
rm_model = Model.from_pretrained(
    'qwen/Qwen2.5-Math-RM-72B',
    device_map='auto',
    trust_remote_code=True
)

# Input conversation with mathematical solution
conversation = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Solve the equation: 3x + 5 = 11"},
    {"role": "assistant", "content": "To solve the equation 3x + 5 = 11, I'll isolate the variable x.\n\nFirst, I'll subtract 5 from both sides:\n3x + 5 - 5 = 11 - 5\n3x = 6\n\nNow, I'll divide both sides by 3:\n3x/3 = 6/3\nx = 2\n\nTherefore, \\boxed{x = 2}"}
]

# Score the conversation
score = rm_model.score_conversation(conversation)
print(f"Solution quality score: {score}")
```

Sources: [README.md:113-149]()

## ModelScope vs. Transformers: When to Use Each

| Feature | ModelScope | Transformers |
|---------|------------|--------------|
| Recommended for | Users in mainland China | Global users |
| Download reliability | Higher in China | May have issues in certain regions |
| Integration | Better with Alibaba Cloud | Better with Hugging Face ecosystem |
| API complexity | More abstracted | More flexible and customizable |
| Code examples in docs | Less abundant | More abundant |

### Decision Flow for Choosing the Right API

```mermaid
graph TD
    A["Need Qwen2.5-Math\nInference?"] -- "Yes" --> B["Location?"]
    B -- "Mainland China" --> C["ModelScope\nRecommended"]
    B -- "Global" --> D["Either Option\nViable"]
    D -- "Need Alibaba\nCloud Integration" --> C
    D -- "Familiar with\nHugging Face" --> E["Transformers\nRecommended"]
    A -- "No" --> F["Explore Other\nModel Options"]
```

Sources: [README.md:12-19](), [README.md:153-154]()

## Optimization Tips for ModelScope Inference

When working with larger models like Qwen2.5-Math-72B, consider the following optimizations:

1. **Device Mapping**: For 72B parameter models, use multiple GPUs when available:
   ```python
   # For 72B models
   model = Model.from_pretrained(
       'qwen/Qwen2.5-Math-72B-Instruct',
       device_map='auto'  # Automatically distributes across available GPUs
   )
   ```

2. **Precision Settings**: Use lower precision to reduce memory requirements:
   ```python
   # Use BF16 precision
   model = Model.from_pretrained(
       'qwen/Qwen2.5-Math-72B-Instruct',
       device_map='auto',
       torch_dtype='bfloat16'
   )
   ```

3. **Generation Parameters**: For mathematical reasoning, use different temperature and top_p settings based on the evaluation method:
   - For greedy decoding: temperature=0.0
   - For Maj@8 and RM@8 sampling with Qwen2.5-Math-Instruct: temperature=0.7, top_p=0.8

Sources: [README.md:109-112](), [README.md:244-248]()

## Conclusion

ModelScope provides a reliable alternative for running inference with Qwen2.5-Math models, especially for users in mainland China. While the API differs slightly from Hugging Face Transformers, it offers similar functionality with additional benefits for certain regions and use cases.

For evaluating model performance or running batch inference, refer to the [Evaluation Framework](#5) section of this wiki.

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/utils.py](evaluation/utils.py)

</details>



## Purpose and Scope

This document provides guidance on effective prompt engineering techniques for the Qwen2.5-Math model family. It explains the prompt templates, reasoning approaches, and parameter settings that yield optimal mathematical reasoning results. For information about model architecture and capabilities, see [Model Family](#2); for reasoning approaches implementation details, see [Reasoning Approaches](#3).

## Prompt Engineering Overview

Effective prompt engineering is critical for maximizing the mathematical reasoning capabilities of Qwen2.5-Math models. The repository supports two primary reasoning approaches - Chain-of-Thought (CoT) and Tool-integrated Reasoning (TIR) - each requiring specific prompt formats.

```mermaid
flowchart LR
    subgraph "Prompt Engineering Flow"
        direction TB
        A["Mathematical Problem"] --> B["Prompt Template Selection"]
        B --> C["System Prompt Configuration"]
        C --> D["Parameter Tuning"]
        D --> E["Response Generation"]
    end
    
    subgraph "Reasoning Approaches"
        direction TB
        F["Chain-of-Thought (CoT)"] 
        G["Tool-integrated Reasoning (TIR)"]
    end
    
    B --> F
    B --> G
```

Sources: [README.md:78-87]()/[evaluation/utils.py:80-165]()

## Reasoning Approach Selection

Qwen2.5-Math supports two complementary reasoning approaches, each with their own prompt requirements:

```mermaid
flowchart TD
    subgraph "Chain-of-Thought (CoT)"
        direction TB
        A1["System Prompt: 'Please reason step by step, and put your final answer within \\boxed{}'"]
        A2["Natural Language Reasoning"]
        A3["Step-by-Step Solution"]
    end
    
    subgraph "Tool-integrated Reasoning (TIR)"
        direction TB
        B1["System Prompt: 'Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}'"]
        B2["Code Generation"]
        B3["Code Execution"]
    end
    
    C["Problem Selection"] --> A1
    C --> B1
    
    A1 --> A2 --> A3
    B1 --> B2 --> B3
    
    A3 --> D["Answer Extraction"]
    B3 --> D
```

### Chain-of-Thought (CoT)

CoT prompting instructs the model to solve problems by breaking them down into logical steps before arriving at a final answer. This approach is effective for a wide range of mathematical problems and doesn't require external tools.

**System Prompt:**
```
Please reason step by step, and put your final answer within \boxed{}.
```

Sources: [README.md:78-81]()

### Tool-integrated Reasoning (TIR)

TIR prompting encourages the model to generate executable code (typically Python) to solve mathematical problems. This is particularly effective for complex calculations, symbolic manipulations, and geometric problems.

**System Prompt:**
```
Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \boxed{}.
```

Sources: [README.md:84-87]()

## Available Prompt Templates

Qwen2.5-Math supports various prompt templates for different scenarios and reasoning approaches. The primary templates are defined in the `PROMPT_TEMPLATES` dictionary in [evaluation/utils.py:80-165]().

### Template Structure

Each template consists of three components:
1. Input template - wraps the user's question
2. Output template - formats the expected output
3. Splitter - separates multiple examples in few-shot prompting

```mermaid
flowchart LR
    subgraph "Prompt Template Structure"
        direction LR
        A["Input Template"] --> B["User Question"] --> C["Output Template"]
        D["Splitter"]
    end
    
    subgraph "construct_prompt Function"
        direction TB
        E["example"] --> F["data_name"]
        G["args"] --> H["prompt_type"]
        F & H --> I["load_prompt"]
        I --> J["demos"]
        J & E & H --> K["Construct Full Prompt"]
    end
    
    K --> L["Templated Prompt"]
```

Sources: [evaluation/utils.py:167-241]()

### Key Prompt Templates

| Template Name | Description | Use Case |
|---------------|-------------|----------|
| `qwen25-math-cot` | Official CoT template for Qwen2.5-Math | General mathematical reasoning |
| `tora` | Tool-integrated reasoning template | Problems requiring computation |
| `direct` | Simple question-answer format | Basic problems |
| `deepseek-math` | Similar to CoT with boxed answer format | Alternative CoT approach |

Example of the `qwen25-math-cot` template:

```
<|im_start|>system
Please reason step by step, and put your final answer within \boxed{}.
<|im_end|>
<|im_start|>user
{input}
<|im_end|>
<|im_start|>assistant
```

Sources: [evaluation/utils.py:141-147]()

## Prompt Construction Workflow

The repository includes utilities for constructing prompts based on the selected template and examples. The `construct_prompt` function in [evaluation/utils.py:168-241]() handles this process.

```mermaid
flowchart TD
    A["Input Problem"] --> B["Select Prompt Type"]
    B --> C["Load Few-Shot Examples"]
    C --> D["Format Examples with Template"]
    D --> E["Combine Examples with Query"]
    E --> F["Apply Special Formatting"]
    F --> G["Final Prompt"]
    
    subgraph "Few-Shot Examples"
        H["Zero-Shot (No Examples)"]
        I["Few-Shot (n Examples)"]
        J["Adaptive Few-Shot"]
    end
    
    C --> H
    C --> I
    C --> J
```

Sources: [evaluation/utils.py:168-241]()

### Few-Shot Example Selection

The `load_prompt` function in [evaluation/utils.py:55-77]() selects appropriate few-shot examples based on the dataset and prompt type. For multiple-choice questions in Chinese benchmarks, the system can use adaptive few-shot prompting.

Sources: [evaluation/utils.py:55-77](), [evaluation/utils.py:169-178]()

## Sampling Parameters and Strategies

Qwen2.5-Math supports various decoding strategies, each with recommended temperature and top-p settings:

| Model | Decoding Strategy | Temperature | Top-p |
|-------|-------------------|-------------|-------|
| Qwen2.5-Math-Instruct | Greedy | 0 | 1.0 |
| Qwen2.5-Math-Instruct | Maj@8/RM@8 | 0.7 | 0.8 |
| Qwen2-Math-Instruct | Maj@8/RM@8 | 1.0 | 0.9 |

These settings affect the diversity of generated solutions:
- Lower temperature produces more deterministic outputs
- Higher temperature with appropriate top-p allows for diverse solutions when using majority voting or reward model ranking

Sources: [README.md:109-111]()

## Best Practices

### Answer Format Specification

For consistent answer extraction, instruct the model to format its final answer within a `\boxed{}` LaTeX environment:

```
Please reason step by step, and put your final answer within \boxed{}.
```

This format enables reliable automatic answer extraction during evaluation.

Sources: [README.md:79-80](), [README.md:86-87]()

### Recommendation for Different Problem Types

| Problem Type | Recommended Approach | Example System Prompt |
|--------------|----------------------|------------------------|
| Arithmetic | CoT | "Please reason step by step, and put your final answer within \boxed{}." |
| Algebraic | CoT | "Please reason step by step, and put your final answer within \boxed{}." |
| Symbolic Manipulation | TIR | "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \boxed{}." |
| Geometry | TIR | "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \boxed{}." |
| Probability | Either | Choose based on problem complexity |

Sources: [README.md:78-87]()

### Sample Implementation

```python
# CoT example
messages = [
    {"role": "system", "content": "Please reason step by step, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."}
]

# TIR example
messages = [
    {"role": "system", "content": "Please integrate natural language reasoning with programs to solve the problem above, and put your final answer within \\boxed{}."},
    {"role": "user", "content": "Find the value of $x$ that satisfies the equation $4x+5 = 6x+7$."}
]
```

Sources: [README.md:78-87]()

## Advanced Techniques

### Language Adaptation

Qwen2.5-Math supports both English and Chinese mathematical problems. The same prompt templates work for both languages without modification.

### Custom Tool-integrated Reasoning

For TIR problems requiring specialized libraries or functionality, you can extend the system prompt to provide additional guidance:

```
Please integrate step-by-step reasoning and Python code to solve math problems using the following guidelines:

- Analyze the question and write functions to solve the problem; the function should not take any arguments.
- Present the final result in LaTeX using a `\boxed{}` without any units.
- Utilize the `pi` symbol and `Rational` from Sympy for $\pi$ and fractions, and simplify all fractions and square roots without converting them to decimal values.
```

Sources: [evaluation/utils.py:225-238]()