<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2.5-Math · page 3 Reasoning Approaches · fetched 2026-11-18 -->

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

