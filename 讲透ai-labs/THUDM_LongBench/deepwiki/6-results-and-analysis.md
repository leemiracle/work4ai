<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongBench · page 6 Results and Analysis · fetched 2026-11-19 -->

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to process, export, and analyze evaluation results from LongBench v2. It covers the workflow for turning raw model predictions into meaningful evaluation metrics, methods for comparing model performance across different evaluation settings, and techniques for visualizing results. For information about running model inference to generate predictions, see [Prediction System (pred.py)](#4.1).

## Results Processing Workflow

After running model inference using `pred.py`, the raw predictions are stored in JSON files. These files contain the model's responses to each question in the benchmark. The `result.py` script processes these raw predictions to calculate accuracy metrics and generate summary statistics.

```mermaid
flowchart TD
    A["pred.py"] -->|"generates"| B["Raw Predictions 
    (predictions/{model_name}.json)"]
    B --> C["result.py"]
    C -->|"processes"| D["Accuracy Calculation"]
    C -->|"aggregates"| E["Category Stats"]
    C -->|"exports"| F["Final Results 
    (results/{model_name}.json)"]
    
    subgraph "Results Processing Pipeline"
        C
        D
        E
    end
```

Sources: README.md:87-89

## Exporting Evaluation Results

After completing model inference with `pred.py`, you can generate final evaluation results by running the `result.py` script. This script analyzes the raw predictions and calculates performance metrics.

```bash
python result.py
```

This script reads the prediction files from the `predictions/` directory and generates result files in the `results/` directory. The results are saved in JSON format with detailed metrics for each task category and subcategory.

Sources: README.md:87-89

## Understanding Results Format

The results exported by `result.py` are structured as follows:

```mermaid
classDiagram
    class ResultJSON {
        +float overall_accuracy
        +dict domain_accuracies
        +dict subdomain_accuracies
        +dict length_accuracies
        +dict difficulty_accuracies
        +dict question_details
    }
    
    class DomainAccuracies {
        +float single_document_qa
        +float multi_document_qa
        +float long_in_context_learning
        +float long_dialogue_history
        +float code_repo_understanding
        +float structured_data_understanding
    }
    
    ResultJSON --> DomainAccuracies
```

### Results Metrics

The key metrics in the results file include:

| Metric | Description |
|--------|-------------|
| overall_accuracy | The average accuracy across all questions in the benchmark |
| domain_accuracies | Accuracy broken down by main task categories |
| subdomain_accuracies | Accuracy broken down by specific subtask types |
| length_accuracies | Accuracy broken down by context length categories (short, medium, long) |
| difficulty_accuracies | Accuracy broken down by difficulty level (easy, hard) |
| question_details | Detailed per-question analysis including model prediction and correctness |

Sources: README.md:42-57

## Analyzing Results Across Evaluation Settings

LongBench v2 supports multiple evaluation settings to test different aspects of model capabilities. Analyzing results across these settings can provide deeper insights into model strengths and weaknesses.

```mermaid
flowchart LR
    A["Standard Setting"] -->|"Baseline performance"| E["Comparative Analysis"]
    B["Chain-of-Thought (--cot)"] -->|"Reasoning ability"| E
    C["No-Context (--no_context)"] -->|"Memorization ability"| E
    D["RAG (--rag N)"] -->|"Retrieval-enhanced performance"| E
    
    E --> F["Performance Analysis Across Settings"]
    
    subgraph "Evaluation Settings"
        A
        B
        C
        D
    end
```

To compare results across different settings:

1. Run model inference with each setting:
   ```bash
   # Standard setting
   python pred.py --model MODEL_NAME
   
   # Chain-of-Thought setting
   python pred.py --model MODEL_NAME --cot
   
   # No-Context setting
   python pred.py --model MODEL_NAME --no_context
   
   # RAG setting with top-10 retrieved contexts
   python pred.py --model MODEL_NAME --rag 10
   ```

2. Run `result.py` after each inference to generate results for that setting.

3. Compare the generated result files to analyze how different settings affect model performance.

Sources: README.md:80-86

## Standard vs. Chain-of-Thought Results

Chain-of-Thought (CoT) evaluation assesses a model's ability to reason through complex problems by prompting it to show its work before providing an answer. Comparing standard and CoT results can reveal whether a model benefits from explicit reasoning steps.

```mermaid
flowchart TD
    A["Model Prediction"] --> B{"Evaluation Setting"}
    B -->|"Standard"| C["Direct Answer Extraction"]
    B -->|"CoT"| D["Extract Reasoning Chain"]
    D --> E["Extract Final Answer"]
    
    C --> F["Accuracy Calculation"]
    E --> F
    
    F --> G["Standard vs. CoT Comparison"]
```

Typically, models that have strong reasoning capabilities show improved performance in the CoT setting compared to the standard setting, especially on complex reasoning tasks.

Sources: README.md:83

## Evaluating Memorization vs. Context Understanding

The `--no_context` evaluation setting tests a model's ability to answer questions without being provided the context document. This setting helps distinguish between a model's internal knowledge (memorization) and its ability to use the provided context.

```mermaid
flowchart LR
    A["With Context"] --> C["Performance Gap Analysis"]
    B["No Context (--no_context)"] --> C
    
    C --> D["Context-Dependent Performance"]
    C --> E["Memorization-Dependent Performance"]
```

A large performance drop when context is removed indicates that the model is effectively using the provided context rather than relying on memorized information.

Sources: README.md:84

## Retrieval-Augmented Generation Analysis

The RAG evaluation setting tests how well models can make use of retrieved information. This is particularly relevant for very long contexts that exceed the model's context window.

```mermaid
flowchart TD
    A["Full Context"] -->|"Too large?"| B{"Retrieval Needed?"}
    B -->|"No"| C["Standard Evaluation"]
    B -->|"Yes"| D["retrieve.py"]
    D -->|"Top-N Relevant Chunks"| E["RAG Evaluation"]
    
    C --> F["Compare RAG vs. Standard"]
    E --> F
```

Analyzing RAG results can help understand:
- How well a model can utilize retrieved information
- Whether retrieval helps or hurts performance on different task types
- The optimal number of retrieved chunks (N) for a given model

Sources: README.md:85-86

## Result Visualization Techniques

Visualizing results can provide more intuitive understanding of model performance. Here are some recommended visualization approaches:

### Performance by Category

Create bar charts showing performance across different task categories:

```
Category 1: ███████████ 55%
Category 2: ████████████████ 75% 
Category 3: ██████████████ 65%
```

### Length vs. Performance Analysis

Plot accuracy against context length to analyze how performance varies with increasing context length:

```
Accuracy (%)
^
80|    x     
70|  x   x
60|x       x
50|          x
40|            x
   +------------->
   8k   64k  128k  Context Length (words)
```

### Difficulty Analysis

Compare performance on easy vs. hard questions across different models:

| Model | Easy Questions | Hard Questions | Gap |
|-------|----------------|----------------|-----|
| Model A | 75% | 45% | 30% |
| Model B | 65% | 50% | 15% |
| Model C | 80% | 40% | 40% |

This can reveal which models are more robust to increasing difficulty.

Sources: README.md:44-56

## Benchmark Comparison

To understand how your model compares to state-of-the-art models, you can reference the LongBench v2 leaderboard mentioned in the README. This can help contextualize your model's performance relative to other leading models.

The current state-of-the-art performance is around 57.7% for the best model (o1-preview with reasoning), compared to the human expert baseline of 53.7%.

Sources: README.md:14-16, 26-27

## Advanced Analysis

For deeper analysis of model performance, consider these approaches:

1. **Error pattern analysis**: Examine the types of questions where the model most frequently makes mistakes to identify specific weakness areas.

2. **Cross-setting performance correlation**: Analyze the correlation between performance in different settings (standard, CoT, no-context, RAG) to understand the relationships between different model capabilities.

3. **Context utilization efficiency**: For different context lengths, calculate the "efficiency" metric that measures how well the model utilizes the available context.

4. **Reasoning chain quality assessment**: For CoT evaluation, analyze the quality and coherence of the reasoning chains to identify specific reasoning failures.

Sources: README.md:12-16, 83-85

---

