<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongBench · page 7 Legacy Information · fetched 2026-11-19 -->

# Legacy Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LongBench/LICENSE](LongBench/LICENSE)
- [LongBench/README.md](LongBench/README.md)

</details>



This document provides historical context about the original LongBench (v1), its structure, and how it differs from the current version. For information about the current benchmark structure and usage, see [Benchmark Structure](#2).

## Overview of LongBench v1

LongBench was originally developed as the first bilingual, multitask benchmark specifically designed to assess long context understanding capabilities of large language models (LLMs). Version 1 was officially published alongside a paper on August 29, 2023, providing a standardized way to evaluate how well LLMs could process and reason with lengthy inputs.

The original benchmark featured a collection of tasks spanning across different categories, languages (primarily Chinese and English), and context lengths, with most tasks having average lengths ranging from 5,000 to 15,000 tokens.

Sources: [LongBench/README.md:9-15]()

## Architecture and Design Philosophy

LongBench v1 was built with several key design principles:

1. **Bilingual Coverage**: Including both Chinese and English tasks to provide a more comprehensive evaluation of multilingual capabilities with long contexts
2. **Multitask Evaluation**: Covering diverse types of tasks requiring different reasoning skills
3. **Automated Evaluation**: Employing fully automated metrics to evaluate model performance efficiently and at low cost
4. **Long Context Focus**: Specifically testing model performance on inputs longer than typical benchmark datasets

```mermaid
flowchart TD
    A["LongBench v1"] --> B["Task Categories"]
    A --> C["Languages"]
    A --> D["Evaluation System"]
    
    B --> B1["Single-document QA"]
    B --> B2["Multi-document QA"]
    B --> B3["Summarization"]
    B --> B4["Few-shot learning"]
    B --> B5["Synthetic Tasks"]
    B --> B6["Code Completion"]
    
    C --> C1["English (14 tasks)"]
    C --> C2["Chinese (5 tasks)"]
    C --> C3["Code (2 tasks)"]
    
    D --> D1["Automated Metrics"]
    D --> D2["Zero-shot Evaluation"]
    D --> D3["Middle Truncation"]
```

Sources: [LongBench/README.md:10-13](), [LongBench/README.md:17-24]()

## Task Categories and Datasets

The original LongBench comprised six major categories with 21 different tasks. The distribution across languages was:
- 14 English tasks
- 5 Chinese tasks
- 2 code tasks

```mermaid
mindmap
  root(("LongBench v1"))
    Task Categories
      Multi-document QA
        HotpotQA
        2WikiMQA
        Musique
        DuReader "(zh)"
      Single-document QA
        NarrativeQA
        Qasper
        MultiFieldQA-en
        MultiFieldQA-zh
      Summarization
        GovReport
        QMSum
        VCSUM "(zh)"
      Few-shot learning
        TREC
        TriviaQA
        NQ
        LSHT "(zh)" 
      Synthetic Tasks
        PassageCount
        PassageRetrieval-en
        PassageRetrieval-zh
      Code Completion
        LCC
        RepoBench-P
```

The table below shows the task distribution across languages in the original benchmark:

| Task Type | #English Tasks | #Chinese Tasks | #Code Tasks |
|:-------:|:--------------------:|:--------------------:|:------------------:|
| Multi-document QA | 3 | 1 | - |
| Single-document QA | 3 | 1 | - |
| Summarization | 3 | 1 | - |
| Few-shot learning | 3 | 1 | - |
| Synthetic Tasks | 2 | 1 | - |
| Code Completion | - | - | 2 |

Sources: [LongBench/README.md:17-24](), [LongBench/README.md:157-228]()

## Data Format and Structure

In LongBench v1, all data followed a standardized format to ensure consistent evaluation across different tasks:

```json
{
    "input": "The input/command for the task, usually short, such as questions in QA, queries in Few-shot tasks, etc",
    "context": "The long context required for the task, such as documents, cross-file code, few-shot examples in Few-shot tasks",
    "answers": "A List of all true answers",
    "length": "Total length of the first three items (counted in characters for Chinese and words for English)",
    "dataset": "The name of the dataset to which this piece of data belongs",
    "language": "The language of this piece of data",
    "all_classes": "All categories in classification tasks, null for non-classification tasks",
    "_id": "Random id for each piece of data"
}
```

This consistent data format allowed for straightforward model evaluation across diverse task types while maintaining structural uniformity.

Sources: [LongBench/README.md:114-126]()

## Evaluation Methodology

LongBench v1 employed several key evaluation methodologies:

### Context Handling

For text exceeding the processing length capability of a model, the original benchmark truncated from the middle of the text, preserving information from the beginning and end. This approach was based on research from "Lost in the Middle" which found that this truncation method has the least impact on model performance.

### Evaluation Pipeline

```mermaid
sequenceDiagram
    participant DataLoader as "Dataset Loader"
    participant Model as "LLM Model"
    participant Evaluator as "Evaluation Script"
    
    DataLoader->>DataLoader: Load task dataset
    DataLoader->>Model: Send prompt with context
    
    alt Context too long
        Model->>Model: Middle truncation
    end
    
    Model->>Model: Generate response
    Model->>Evaluator: Return prediction
    Evaluator->>Evaluator: Apply task-specific metrics
    Evaluator->>Evaluator: Calculate scores
```

The evaluation focused on zero-shot performance, where models had to respond to queries without additional training or fine-tuning specifically for the benchmark tasks.

Sources: [LongBench/README.md:49-50](), [LongBench/README.md:128-143]()

## Transition to Current Version

On August 29, 2023, with the release of the LongBench paper, several significant updates were made to the benchmark, marking the transition to what is effectively LongBench v2:

1. **Dataset Enhancements**:
   - Added MultiNews dataset for multi-document summarization
   - Added SAMSum to Few-shot learning tasks, replacing the previous QA task NQ (Natural Questions)
   - Resampled TriviaQA and RepoBench-P to ensure more appropriate data lengths

2. **Length Distribution Improvements**:
   - Introduced LongBench-E with uniform sampling according to length
   - Created comparable amounts of test data in the length intervals of 0-4k, 4-8k, and 8k+
   - Provided better evaluation of model performance across different input lengths

3. **Code and Evaluation Tools**:
   - Made all evaluation codes public
   - Added code for retrieval-based and summarization-based long context compression strategies

```mermaid
flowchart LR
    subgraph "LongBench v1"
        A1["Original Datasets"]
        A2["Variable Length Distribution"]
        A3["Limited Evaluation Code"]
    end
    
    subgraph "LongBench v2"
        B1["Enhanced Datasets (MultiNews, SAMSum)"]
        B2["LongBench-E (Uniform Length)"]
        B3["Public Evaluation Code"]
        B4["Compression Strategies"]
    end
    
    A1 --> B1
    A2 --> B2
    A3 --> B3
    A3 -.-> B4
```

Sources: [LongBench/README.md:33-36]()

## Legacy Model Performance

The original LongBench provided performance metrics for various models across different task categories. Below is a representative sample of model performance from LongBench v1:

| Model | English Avg | Chinese Avg | Single-Doc QA | Multi-Doc QA | Summarization | Few-shot Learning | Code Completion | Synthetic Tasks |
|-------|:-------:|:-------:|:-------:|:-------:|:-------:|:-------:|:-------:|:-------:|
| GPT-3.5-Turbo-16k | 44.0 | 44.5 | 39.8/61.2 | 38.7/28.7 | 26.5/16.0 | 67.1/29.2 | 54.1 | 37.8/77.5 |
| ChatGLM2-6B-32k | 40.9 | 41.7 | 32.9/51.6 | 33.7/37.6 | 27.6/16.2 | 59.1/27.7 | 52.7 | 39.2/64.5 |
| Llama2-7B-chat-4k | 31.0 | 14.3 | 24.9/11.9 | 22.6/5.2 | 24.7/0.2 | 60.0/19.8 | 48.1 | 5.9/0.5 |

*Note: Where two values are shown (x/y), the first is for English tasks and the second for Chinese tasks.*

These results formed the initial benchmark for comparing long-context capabilities of different LLMs, with GPT-3.5-Turbo-16k showing the strongest overall performance in the original evaluation.

Sources: [LongBench/README.md:51-74]()

## Acknowledgements

The original LongBench built upon numerous datasets created by previous researchers, including HotpotQA, 2WikiMultihopQA, MuSiQue, DuReader, NarrativeQA, Qasper, GovReport, QMSum, MultiNews, VCSUM, TriviaQA, TREC, SAMSum, LSHT, LCC, and RepoBench-P.

Sources: [LongBench/README.md:231-233](), [LongBench/LICENSE:1-21]()