<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/understand-r1-zero · page 4 Evaluation System · fetched 2026-11-13 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/benchmark.png](assets/benchmark.png)
- [datasets/evaluation_suite/dataset_dict.json](datasets/evaluation_suite/dataset_dict.json)
- [understand-r1-zero.pdf](understand-r1-zero.pdf)

</details>



The Evaluation System is a comprehensive framework for assessing the mathematical reasoning capabilities of language models trained with R1-Zero-like techniques. It provides standardized benchmarking across multiple mathematical datasets of varying difficulty levels and enables comparative analysis of model performance.

For information about analyzing the evaluation results, see [Analysis Tools](#5).

## 1. System Overview

The Evaluation System takes trained language models (Qwen, Llama, DeepSeek) as input and evaluates their performance on standardized mathematical benchmark datasets. The system handles the entire process from loading models and datasets to processing outputs and calculating accuracy metrics.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EM["evaluate_model.py"]
        ED["datasets/evaluation_suite"]
        ES["Evaluation Splits"]
    end
    
    subgraph "Models"
        QM["Qwen Models"]
        LLAMA["Llama Models"]
        DSK["DeepSeek Models"]
    end
    
    subgraph "Analysis System"
        AA["answering_ability.py"]
        SR["sr_detection.py"] 
        KC["keyword_count.py"]
    end
    
    QM --> EM
    LLAMA --> EM
    DSK --> EM
    
    ED --> ES
    ES --> EM
    
    EM --> AA
    EM --> SR
    SR --> KC
```

Diagram: Evaluation System Integration

Sources: [README.md:172-186]()

## 2. Core Components

### 2.1 Evaluation Script

The primary component of the evaluation system is the `evaluate_model.py` script, which serves as the entry point for model assessment. This script:

1. Loads the specified model(s)
2. Prepares evaluation datasets
3. Generates responses to mathematical problems
4. Calculates accuracy metrics
5. Produces evaluation reports

The script supports various command-line arguments for configuring the evaluation process, including model selection, template choice, and output formatting.

```mermaid
flowchart LR
    subgraph "evaluate_model.py"
        LA["Load Arguments"]
        LM["Load Model"]
        LD["Load Datasets"]
        GR["Generate Responses"]
        CA["Calculate Accuracy"]
        SR["Save Results"]
    end
    
    LA --> LM --> LD --> GR --> CA --> SR
```

Diagram: Evaluation Script Workflow

Sources: [README.md:172-186]()

### 2.2 Evaluation Datasets

The evaluation datasets are organized in the `datasets/evaluation_suite` directory and include several mathematical benchmark collections of varying difficulty:

| Dataset | Description | Difficulty |
|---------|-------------|------------|
| AIME | American Invitational Mathematics Examination | High |
| AMC | American Mathematics Competition | Medium |
| MATH | Mathematics dataset with various categories | Mixed |
| Minerva | Mathematics problems dataset | Medium |
| Olympiad Bench | Mathematical Olympiad problems | Very High |

Each dataset is structured with a consistent format that includes problem statements and reference answers, allowing for automated assessment of model responses.

Sources: [datasets/evaluation_suite/dataset_dict.json:1]()

## 3. Evaluation Process

### 3.1 Model Loading and Configuration

The evaluation system supports multiple model types and configurations. When evaluating a model, the system can be configured with:

- Model name or path
- Template type (e.g., r1, qwen_math)
- Temperature and sampling parameters
- Maximum sequence length
- Batch size

For example, evaluating the Qwen2.5-Math-7B model can be done with:

```
python evaluate_model.py --model_name sail/Qwen2.5-Math-7B-Oat-Zero
```

Sources: [README.md:173-175]()

### 3.2 Dataset Processing

The evaluation system processes datasets from the `datasets/evaluation_suite` directory. The datasets are loaded according to the specified splits and prepared for model evaluation.

```mermaid
flowchart TD
    subgraph "Dataset Processing"
        DSL["Dataset Loader"]
        DP["Dataset Processor"]
        BS["Batch Sampler"]
    end
    
    subgraph "Evaluation Splits"
        AIME["AIME"]
        AMC["AMC"]
        MATH["MATH"]
        MINERVA["Minerva"]
        OLYMPIAD["Olympiad Bench"]
    end
    
    AIME --> DSL
    AMC --> DSL
    MATH --> DSL
    MINERVA --> DSL
    OLYMPIAD --> DSL
    
    DSL --> DP --> BS
```

Diagram: Dataset Processing Flow

Sources: [README.md:172-186]()

### 3.3 Response Generation

The evaluation system generates responses by:

1. Formatting each problem with the appropriate template
2. Sending batched inputs to the model
3. Collecting and post-processing model outputs

The response generation supports various configurations:

- Temperature settings for controlling randomness
- Maximum generation length
- Batch size optimization for hardware efficiency
- Template formatting specific to model types

Sources: [README.md:172-186]()

### 3.4 Accuracy Calculation

Accuracy calculation involves:

1. Extracting final answers from model responses
2. Comparing them against reference answers
3. Computing accuracy metrics for each dataset and category

The system handles various answer formats and employs normalization techniques to ensure fair comparison between model-generated answers and reference solutions.

```mermaid
flowchart LR
    subgraph "Accuracy Calculation"
        EA["Extract Answers"]
        NA["Normalize Answers"]
        CA["Compare Answers"]
        CM["Calculate Metrics"]
    end
    
    subgraph "Math Grader"
        BF["Boxed Answers"]
        AR["Answer Recognition"]
        NF["Normalization Functions"]
    end
    
    EA --> NA --> CA --> CM
    BF --> CA
    AR --> CA
    NF --> NA
```

Diagram: Accuracy Calculation Process

Sources: [README.md:172-186]()

## 4. Evaluation Output

The evaluation system produces detailed reports on model performance, including:

| Metric | Description |
|--------|-------------|
| Overall Accuracy | Aggregate score across all datasets |
| Dataset-specific Accuracy | Performance on individual datasets (AIME, AMC, MATH, etc.) |
| Category Breakdown | Performance by mathematical category (algebra, geometry, etc.) |
| Difficulty Analysis | Performance across different difficulty levels |

These outputs serve as the foundation for further analysis using the analysis tools described in the [Analysis Tools](#5) section.

Sources: [README.md:91-92]()

## 5. Integration with Analysis Tools

The evaluation system integrates with several analysis tools that provide deeper insights into model behavior and performance:

### 5.1 Answering Ability Analysis

The `answering_ability.py` tool analyzes whether models attempt to answer questions or exhibit avoidance behaviors. This helps understand if models are genuinely engaging with the problem-solving task.

### 5.2 Self-Reflection Detection

The `sr_detection.py` tool detects and analyzes self-reflection behaviors in model responses, which is particularly relevant for understanding R1-Zero-like training dynamics.

### 5.3 Keyword Count Analysis

The `keyword_count.py` tool performs lexical analysis on model outputs, tracking the frequency of relevant mathematical terms and reasoning indicators.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EM["evaluate_model.py"]
        ER["Evaluation Results"]
    end
    
    subgraph "Analysis System"
        AA["answering_ability.py"]
        SR["sr_detection.py"]
        KC["keyword_count.py"]
    end
    
    EM --> ER
    ER --> AA
    ER --> SR
    SR --> KC
```

Diagram: Evaluation-Analysis Integration

Sources: [README.md:172-186]()

## 6. Usage Examples

The evaluation system can be used to evaluate both models provided in the repository and external models for comparison:

### 6.1 Evaluating Repository Models

```
python evaluate_model.py --model_name sail/Qwen2.5-Math-7B-Oat-Zero
python evaluate_model.py --model_name sail/Qwen2.5-Math-1.5B-Oat-Zero
python evaluate_model.py --model_name sail/Llama-3.2-3B-Oat-Zero --template r1
```

### 6.2 Evaluating Baseline Models

```
python evaluate_model.py --model_name Qwen/Qwen2.5-Math-1.5B
python evaluate_model.py --model_name Qwen/Qwen2.5-Math-7B
python evaluate_model.py --model_name hkust-nlp/Qwen-2.5-Math-7B-SimpleRL-Zero
python evaluate_model.py --model_name PRIME-RL/Eurus-2-7B-PRIME-Zero
python evaluate_model.py --model_name Open-Reasoner-Zero/Open-Reasoner-Zero-7B
```

Sources: [README.md:173-185]()

## 7. Performance Benchmarks

The evaluation system has been used to benchmark various models, with the repository's R1-Zero implementation achieving state-of-the-art performance on mathematical reasoning tasks. This benchmark data is shown in the README.md and provides a reference point for comparing model performance.

For more detailed information about specific datasets used in evaluation, see [Evaluation Datasets](#4.1).

Sources: [README.md:91-92]()

---

