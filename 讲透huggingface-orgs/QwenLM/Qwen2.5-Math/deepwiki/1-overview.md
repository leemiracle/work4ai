<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Math · page 1 Overview · fetched 2026-11-18 -->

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

