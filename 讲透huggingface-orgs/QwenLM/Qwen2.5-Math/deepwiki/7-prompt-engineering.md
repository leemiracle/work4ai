<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Math · page 7 Prompt Engineering · fetched 2026-11-18 -->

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