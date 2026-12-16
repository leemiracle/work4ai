<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongWriter · page 6 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the evaluation framework used for assessing LongWriter models' performance. It covers the overall evaluation process, benchmarks, metrics, and implementation details. For more specific information about evaluation benchmarks, see [Evaluation Benchmarks](#6.1), and for detailed descriptions of the evaluation metrics, see [Evaluation Metrics](#6.2).

Sources: [README.md:70-77]()

## Overview of the Evaluation Process

The LongWriter evaluation framework is designed to assess two key aspects of long-form text generation:

1. **Quality**: How well-written, coherent, and relevant the generated content is
2. **Length**: The maximum length capability of the model

The evaluation process consists of three main steps:
1. Generating responses from models using benchmark prompts
2. Evaluating the quality of the generated content
3. Assessing the length capabilities of the models

```mermaid
flowchart TD
    subgraph "Evaluation Input"
        LM["LongWriter Models"]
        LBW["LongBench-Write Dataset"]
        LWR["LongWrite-Ruler Dataset"]
    end

    subgraph "Response Generation"
        PRED["pred.py"]
    end

    subgraph "Evaluation Process"
        EVALQ["eval_quality.py"]
        EVALL["eval_length.py"]
        GPT4["GPT-4o Quality Judge"]
    end

    subgraph "Evaluation Output"
        QUALITY["Quality Score (Sq)"]
        LENGTH["Length Score (Sl)"]
        RESULTS["Final Evaluation Results"]
    end

    LM --> PRED
    LBW --> PRED
    LWR --> PRED
    
    PRED --> EVALQ
    PRED --> EVALL
    
    GPT4 --> EVALQ
    
    EVALQ --> QUALITY
    EVALL --> LENGTH
    
    QUALITY --> RESULTS
    LENGTH --> RESULTS
```

The evaluation framework implements a comprehensive pipeline for assessing both the quality and length capabilities of LongWriter models, using specialized benchmarks and metrics.

Sources: [README.md:71-77]()

## Benchmarks for Evaluation

LongWriter utilizes two complementary benchmarks for comprehensive evaluation:

### LongBench-Write

LongBench-Write is a benchmark designed to measure both the quality of long-form text generation and the output length. It provides a suite of prompts that require models to generate coherent, well-structured, and contextually appropriate long-form content.

Key features:
- Focuses on quality evaluation
- Includes a diverse set of writing tasks
- Assesses both output length and quality
- Provides a foundation for human-like evaluation

### LongWrite-Ruler

LongWrite-Ruler serves as a lightweight stress test specifically designed to evaluate the maximum output length capability of models. It tests the model's ability to maintain coherence and quality when generating extremely long texts.

Key features:
- Specialized for testing maximum output length
- Lightweight implementation
- Serves as a stress test for model capabilities

```mermaid
graph TD
    subgraph "LongWriter Evaluation Benchmarks"
        LBW["LongBench-Write"]
        LWR["LongWrite-Ruler"]
    end

    subgraph "LongBench-Write Features"
        LBW --> LBQ["Quality Assessment"]
        LBW --> LBL["Length Measurement"]
        LBW --> LBD["Diverse Writing Tasks"]
    end

    subgraph "LongWrite-Ruler Features"
        LWR --> LWM["Maximum Length Testing"]
        LWR --> LWS["Stress Testing"]
        LWR --> LWL["Lightweight Implementation"]
    end

    subgraph "Evaluation Focus"
        LBQ --> EVALQ["Quality Score (Sq)"]
        LBL --> EVALL1["Length Component"]
        LWM --> EVALL2["Length Score (Sl)"]
    end

    EVALQ --> FINAL["Final Evaluation Results"]
    EVALL1 --> FINAL
    EVALL2 --> FINAL
```

Sources: [README.md:71-72]()

## Evaluation Implementation

The evaluation system consists of three primary Python scripts that work together to assess model performance.

### Response Generation (pred.py)

The `pred.py` script is responsible for generating text responses from LongWriter models using prompts from both LongBench-Write and LongWrite-Ruler benchmarks. It handles the process of:

1. Loading the benchmark datasets
2. Initializing the LongWriter models
3. Generating responses for each prompt
4. Saving the generated responses for evaluation

Example execution:
```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python pred.py
```

This script supports distributed execution across multiple GPUs for faster response generation.

### Quality Evaluation (eval_quality.py)

The `eval_quality.py` script evaluates the quality of generated responses, producing a quality score (Sq). This script:

1. Loads the generated responses
2. Uses GPT-4o as a judge to evaluate response quality
3. Computes quality metrics based on multiple criteria
4. Produces the final quality score (Sq)

This evaluation requires an OpenAI API key to be configured, as it uses GPT-4o for quality assessment.

### Length Evaluation (eval_length.py)

The `eval_length.py` script assesses the length capabilities of the models, producing a length score (Sl). This script:

1. Loads the generated responses
2. Analyzes the length characteristics of responses
3. Computes length-related metrics
4. Produces the final length score (Sl)

```mermaid
sequenceDiagram
    participant Models as "LongWriter Models"
    participant Pred as "pred.py"
    participant EvalQ as "eval_quality.py"
    participant EvalL as "eval_length.py"
    participant GPT4o as "GPT-4o API"
    participant Results as "Evaluation Results"
    
    Models->>Pred: Initialize models
    Note over Pred: Load benchmark datasets
    Pred->>Pred: Generate responses
    Pred->>EvalQ: Pass generated responses
    Pred->>EvalL: Pass generated responses
    
    EvalQ->>GPT4o: Send responses for quality judgment
    GPT4o->>EvalQ: Return quality assessments
    EvalQ->>EvalQ: Compute quality score (Sq)
    
    EvalL->>EvalL: Analyze response lengths
    EvalL->>EvalL: Compute length score (Sl)
    
    EvalQ->>Results: Report quality metrics
    EvalL->>Results: Report length metrics
    
    Note over Results: Combine scores for final evaluation
```

Sources: [README.md:73-77]()

## Evaluation Metrics

The evaluation framework uses two primary metrics to assess model performance:

### Quality Score (Sq)

The quality score (Sq) measures how well the generated content meets the criteria of good writing, including:

- Coherence and logical flow
- Relevance to the prompt
- Factual accuracy where applicable
- Writing style and readability
- Structure and organization

This score is determined by GPT-4o acting as a judge, evaluating the generated content against these criteria.

### Length Score (Sl)

The length score (Sl) evaluates the model's ability to generate long-form content, focusing on:

- Maximum output length
- Consistency in maintaining quality across long outputs
- The model's ability to generate complete texts without premature truncation

The combination of these two metrics provides a comprehensive assessment of LongWriter models' performance in generating high-quality, long-form content.

## Evaluation Results

The evaluation results presented in the LongWriter paper demonstrate the superior performance of LongWriter models compared to baseline models in generating long-form content.

### LongBench-Write Results

The LongBench-Write evaluation results show that LongWriter models achieve significant improvements in both quality and length metrics compared to baseline models.

![LongBench-Write Results](https://github.com/user-attachments/assets/8dbb6c02-09c4-4319-bd38-f1135457cd25)

Key findings from the LongBench-Write evaluation:
- LongWriter models consistently produce higher quality outputs
- They maintain coherence and relevance even in very long generations
- The models show better performance across diverse writing tasks

### LongWrite-Ruler Results

The LongWrite-Ruler evaluation results demonstrate the impressive maximum length capabilities of LongWriter models.

![LongWrite-Ruler Results](https://github.com/user-attachments/assets/471f6e74-ab2c-4ad7-b73f-9ec8d2c2cde5)

Key findings from the LongWrite-Ruler evaluation:
- LongWriter models can generate content exceeding 10,000 words
- The quality is maintained even at extreme lengths
- The models show robust performance in stress tests

Sources: [README.md:79-82]()

## Running the Evaluation

To evaluate a LongWriter model or compare multiple models, follow these steps:

1. **Generate responses**:
   ```bash
   CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 python pred.py
   ```

2. **Evaluate quality** (requires OpenAI API key):
   ```bash
   python eval_quality.py
   ```

3. **Evaluate length**:
   ```bash
   python eval_length.py
   ```

The evaluation scripts will produce outputs that can be used to assess and compare model performance.

Sources: [README.md:73-77]()

## Conclusion

The evaluation framework for LongWriter provides a comprehensive assessment of models' capabilities in generating high-quality, long-form content. By combining quality and length metrics, the framework offers insights into both the writing quality and length capabilities of the models.

The LongBench-Write and LongWrite-Ruler benchmarks provide complementary evaluations, with the former focusing on quality and length in typical writing tasks and the latter stress-testing the maximum length capabilities.

This evaluation system has demonstrated that LongWriter models significantly outperform baseline models in generating high-quality, long-form content, making them valuable tools for applications requiring extended text generation.

---

