<!-- source: DeepWiki mcp.deepwiki.com · repo PRIME-RL/PRIME · page 4 Inference and Evaluation · fetched 2026-11-13 -->

# Inference and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/performance.png](figures/performance.png)

</details>



This document explains how to run inference with PRIME models and evaluate their performance on reasoning tasks. It covers inference methods, evaluation benchmarks, and the practical usage of evaluation scripts included in the repository. For information about training your own PRIME model, see [Training System](#2).

## Inference with PRIME Models

The PRIME models are designed to excel at complex reasoning tasks, particularly in mathematics and coding domains. This section describes how to run inference with these models.

### Inference Methods

PRIME models can be used through two primary methods:

1. **Direct API access**: Access models through the Hugging Face API
2. **Local deployment**: Deploy models using vLLM for efficient inference

```mermaid
flowchart LR
    A["User Query"] --> B["Query Formatting"]
    B --> C["Inference Engine (vLLM)"]
    C --> D["PRIME Model"]
    D --> E["Generated Response"]
    
    subgraph "Task-Specific Prompting"
        F["Math Prompt Template"]
        G["Coding Prompt Template"]
    end
    
    B -.-> F & G
```

Sources: [README.md:89-97](), [README.md:98-145]()

### Prompt Templates

PRIME models use tailored prompts for different types of tasks:

| Task Type | Prompt Template |
|-----------|----------------|
| Math | `{question} + "\n\nPresent the answer in LaTex format: \boxed{Your answer}"` |
| Coding | `{question} + "\n\nWrite Python code to solve the problem. Present the code in \n```python\nYour code\n```\nat the end."` |

### Example Usage

The following procedure demonstrates how to run inference with a PRIME model:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant LLM as "vLLM Inference Engine"
    participant Model as "PRIME Model"
    
    User->>Tokenizer: Initialize with model_path
    User->>Tokenizer: Format query with chat template
    User->>LLM: Initialize with model_path
    User->>LLM: Configure SamplingParams
    User->>LLM: Send formatted queries
    LLM->>Model: Process queries
    Model->>LLM: Return completions
    LLM->>User: Return results
```

Sources: [README.md:98-145]()

The repository includes example code for running inference with PRIME models using vLLM, which provides efficient batched inference. The key components of the inference process include:

1. **Model initialization**: Loading the model using vLLM with tensor parallelism
2. **Tokenization**: Formatting queries using the appropriate template
3. **Generation**: Configuring sampling parameters and generating responses
4. **Output processing**: Extracting the model completions

## Evaluation Framework

The PRIME repository provides evaluation scripts to measure model performance on various reasoning benchmarks.

### Evaluation Architecture

```mermaid
flowchart TD
    A["Evaluation Script"] --> B["Data Loader"]
    A --> C["Model Interface"]
    A --> D["Verifier"]
    A --> E["Metrics Calculator"]
    
    B --> F["Benchmark Datasets"]
    C --> G["vLLM/HF Interface"]
    D --> H["Math/Code Verifiers"]
    E --> I["Results Aggregation"]
    
    F --> |"Loading Test Cases"| A
    G --> |"Model Responses"| D
    H --> |"Verification Results"| E
    I --> |"Performance Metrics"| J["Evaluation Report"]
```

Sources: [README.md:149-161]()

### Supported Benchmarks

The evaluation framework supports several key reasoning benchmarks:

1. **Mathematical reasoning**:
   - AIME 2024: American Invitational Mathematics Examination
   - MATH-500: 500 selected problems from the MATH dataset
   - AMC: American Mathematics Competition problems
   - Minerva Math: General mathematical reasoning dataset
   - OlympiadBench: Math olympiad problems

2. **Coding benchmarks**:
   - While not explicitly mentioned in the provided README excerpt, the PRIME system also supports code evaluation as indicated by the prompt templates

### Evaluation Process

The evaluation process follows these steps:

1. **Dataset loading**: Load problems from the benchmark datasets
2. **Query formatting**: Format each problem with the appropriate task-specific template
3. **Model inference**: Run the problems through the model using vLLM
4. **Answer extraction**: Parse the model's responses to extract answers
5. **Verification**: Verify the correctness of answers using task-specific verifiers
6. **Metrics calculation**: Calculate accuracy and other performance metrics
7. **Results aggregation**: Aggregate results across different benchmarks

```mermaid
sequenceDiagram
    participant Script as "Evaluation Script"
    participant Data as "Dataset"
    participant Model as "PRIME Model"
    participant Verifier as "Task Verifier"
    
    Script->>Data: Load benchmark problems
    loop For each problem
        Script->>Script: Format with task template
        Script->>Model: Run inference
        Model->>Script: Return response
        Script->>Verifier: Verify correctness
        Verifier->>Script: Return verification result
    end
    Script->>Script: Calculate metrics
    Script->>Script: Generate report
```

Sources: [README.md:149-161]()

## Evaluation Results

The PRIME models have been evaluated against several state-of-the-art models on key reasoning benchmarks. The README provides a comparison table showing the performance of:

1. **Eurus-2-7B-PRIME**: The main PRIME model
2. **Eurus-2-7B-SFT**: The supervised fine-tuned base model
3. **Qwen-2.5-Math-7B-Instruct**: A commercial math-specialized model
4. **Llama-3.1-70B-Instruct**: A large general-purpose model
5. **GPT-4o**: A leading commercial model

The results demonstrate significant improvements of PRIME over the SFT baseline (16.7% on average), with particularly substantial gains on competitive math examinations like AIME 2024 (23.3% improvement) and AMC (27.7% improvement).

The PRIME model outperforms larger models on several benchmarks despite using fewer resources for training:

| Resource | Eurus-2-7B-PRIME | Qwen2.5-Math-7B-Instruct |
|----------|------------------|--------------------------|
| Base Model | Qwen2.5-Math-7B | Qwen2.5-Math-7B |
| SFT Data | 230K (open-source) | 2.5M (open-source and in-house) |
| RM Data | 0 | 618K (in-house) |
| RM | Eurus-2-7B-SFT | Qwen2.5-Math-RM (72B) |
| RL Data | 150K queries × 4 samples | 66K queries × 32 samples |

Sources: [README.md:149-171]()

## Running Evaluations

### Setting Up the Evaluation Environment

To run evaluations, you'll need to:

1. Clone the PRIME repository
2. Install the required dependencies
3. Download the evaluation benchmarks (if not included)
4. Prepare the model for evaluation

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Download Benchmarks"]
    C --> D["Prepare Model"]
    D --> E["Run Evaluation Scripts"]
    E --> F["Analyze Results"]
```

### Available Evaluation Scripts

The evaluation scripts are located in the `eval` directory of the repository. Based on the README, these scripts are designed to reproduce the PRIME results on various benchmarks.

While specific details of the evaluation scripts are not provided in the README excerpt, they likely include:

1. **Benchmark-specific evaluators**: Scripts tailored to each benchmark's format and verification requirements
2. **Common evaluation utilities**: Shared functions for model loading, response parsing, and metrics calculation
3. **Results aggregation**: Tools for combining results across benchmarks

### Best Practices for Evaluation

When evaluating PRIME models, consider the following best practices:

1. **Consistent prompting**: Use the standardized prompt templates for each task type
2. **Sufficient compute resources**: Ensure adequate GPU memory for efficient inference
3. **Batch processing**: Utilize vLLM's batching capabilities for faster evaluation
4. **Comprehensive benchmarking**: Evaluate across multiple benchmarks for a complete performance profile
5. **Controlled comparisons**: Compare against baseline models using identical evaluation protocols

## Additional Resources

For more information about the evaluation benchmarks and methodologies, you can refer to:

1. The evaluation scripts in the `eval` directory
2. The Eurus and Qwen2.5-Math repositories mentioned in the acknowledgments
3. The LiveCodeBench repository for code evaluation methodologies

Sources: [README.md:192-193]()

---

