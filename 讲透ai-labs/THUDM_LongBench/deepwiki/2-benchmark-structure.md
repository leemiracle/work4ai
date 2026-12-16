<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongBench · page 2 Benchmark Structure · fetched 2026-11-19 -->

# Benchmark Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the organization, task categories, and data format of the LongBench v2 benchmark. It explains how the benchmark is structured to evaluate the long-context understanding and reasoning capabilities of Large Language Models (LLMs). For information on how to use the benchmark for evaluation, see [Getting Started](#3).

## Overview

LongBench v2 is a comprehensive benchmark designed to assess LLMs' abilities to handle long-context problems requiring deep understanding and reasoning across real-world multitasks. The benchmark consists of 503 challenging multiple-choice questions with contexts ranging from 8,000 to 2,000,000 words.

```mermaid
mindmap
  root(("LongBench v2"))
    Key Features
      "Context range: 8K-2M words"
      "503 multiple-choice questions"
      "Human experts achieve only 53.7% accuracy"
      "Six task categories"
      "Standardized evaluation format"
    Design Goals
      "Deep understanding assessment"
      "Realistic long-context reasoning"
      "Reliable evaluation metrics"
      "Coverage of diverse use cases"
```

Sources: [README.md:12-14]()

## Task Categories

LongBench v2 encompasses six major task categories that cover a wide range of long-context understanding challenges:

| Category | Description | Key Characteristics |
|----------|-------------|---------------------|
| Single-document QA | Questions that require understanding of a single long document | Deep comprehension, information retrieval, factual reasoning |
| Multi-document QA | Questions that require synthesizing information across multiple documents | Cross-document reasoning, information integration |
| Long in-context learning | Tasks that require learning from examples within the context | Pattern recognition, adaptation to in-context examples |
| Long-dialogue history understanding | Understanding and reasoning over extended conversation histories | Dialogue coherence, contextual reference resolution |
| Code repo understanding | Comprehension of large code repositories | Code structure understanding, functionality analysis |
| Long structured data understanding | Analysis of structured data like tables, lists, or databases | Structure interpretation, data relationship comprehension |

```mermaid
graph TD
    A["LongBench v2 Categories"] --> B["Single-document QA"]
    A --> C["Multi-document QA"]
    A --> D["Long in-context learning"]
    A --> E["Long-dialogue history understanding"]
    A --> F["Code repo understanding"]
    A --> G["Long structured data understanding"]
    
    B --> B1["Deep single-document comprehension"]
    C --> C1["Cross-document reasoning"]
    D --> D1["Pattern recognition from examples"]
    E --> E1["Extended conversation understanding"]
    F --> F1["Code repository comprehension"]
    G --> G1["Structured data analysis"]
```

Sources: [README.md:14]()

## Data Organization

### Context Length Distribution

The benchmark is organized into three primary context length categories, allowing for evaluation across varying levels of context length requirements.

| Context Length Category | Word Count Range | Description |
|-------------------------|------------------|-------------|
| Short | 8K-32K words | Texts that fit within standard context windows of most LLMs |
| Medium | 32K-128K words | Extended contexts requiring specialized model capabilities |
| Long | 128K-2M words | Extremely long contexts pushing the boundaries of current models |

The majority of the dataset falls under 128K words, representing realistic use cases while still including extremely long contexts to test the limits of advanced models.

```mermaid
graph LR
    A["Context Length Categories"] --> B["Short (8K-32K words)"]
    A --> C["Medium (32K-128K words)"]
    A --> D["Long (128K-2M words)"]
    
    B --> B1["Standard context window range"]
    C --> C1["Extended context capabilities"]
    D --> D1["Boundary-pushing contexts"]
```

Sources: [README.md:12](), [README.md:19-20]()

### Difficulty Levels

LongBench v2 is specifically designed to be challenging, with two difficulty levels:

| Difficulty | Description |
|------------|-------------|
| Easy | Questions requiring straightforward information retrieval or understanding |
| Hard | Questions requiring deep reasoning, synthesis of multiple information pieces, or complex analysis |

The benchmark is intentionally challenging, with human experts achieving only 53.7% accuracy under a 15-minute time constraint, highlighting its value in evaluating advanced reasoning capabilities.

Sources: [README.md:14]()

## Data Format

All data in LongBench v2 follows a standardized format to ensure consistency across evaluation. Each entry is structured as a JSON object with the following fields:

```
{
    "_id": "Unique identifier for each piece of data",
    "domain": "The primary domain category of the data",
    "sub_domain": "The specific sub-domain category within the domain",
    "difficulty": "The difficulty level of the task, either 'easy' or 'hard'",
    "length": "The length category of the task, which can be 'short', 'medium', or 'long'",
    "question": "The input/command for the task",
    "choice_A": "Option A", "choice_B": "Option B", "choice_C": "Option C", "choice_D": "Option D",
    "answer": "The groundtruth answer, denoted as A, B, C, or D",
    "context": "The long context required for the task"
}
```

```mermaid
classDiagram
    class BenchmarkEntry {
        String _id
        String domain
        String sub_domain
        String difficulty
        String length
        String question
        String choice_A
        String choice_B
        String choice_C
        String choice_D
        String answer
        String context
    }
```

The multiple-choice format provides a reliable evaluation framework and enables consistent assessment across different models and task types.

Sources: [README.md:42-56]()

## Data Loading and Access

The LongBench v2 dataset is hosted on Hugging Face and can be loaded using the Hugging Face datasets library:

```python
from datasets import load_dataset
dataset = load_dataset('THUDM/LongBench-v2', split='train')
```

The dataset can also be downloaded directly from the Hugging Face repository for manual loading.

```mermaid
flowchart LR
    A["Dataset Access Methods"] --> B["Hugging Face datasets API"]
    A --> C["Direct download from HF repository"]
    
    B --> D["dataset = load_dataset('THUDM/LongBench-v2', split='train')"]
    C --> E["https://huggingface.co/datasets/THUDM/LongBench-v2"]
```

Sources: [README.md:34-38]()

## Benchmark Composition and Distribution

The benchmark's 503 questions are distributed across the six task categories, with varying levels of difficulty and context lengths. This distribution ensures comprehensive evaluation of long-context understanding capabilities across different domains and complexity levels.

```mermaid
graph TD
    A["LongBench v2 Composition"] --> B["Task Categories"]
    A --> C["Context Lengths"]
    A --> D["Difficulty Levels"]
    
    B --> B1["Single-document QA"]
    B --> B2["Multi-document QA"]
    B --> B3["Long in-context learning"]
    B --> B4["Long-dialogue history"]
    B --> B5["Code repo understanding"]
    B --> B6["Structured data understanding"]
    
    C --> C1["Short (8K-32K words)"]
    C --> C2["Medium (32K-128K words)"]
    C --> C3["Long (128K-2M words)"]
    
    D --> D1["Easy"]
    D --> D2["Hard"]
```

The benchmark was developed in collaboration with nearly 100 highly educated individuals from diverse professional backgrounds, ensuring breadth and practicality across various domains. Both automated and manual review processes were employed to maintain high quality and appropriate difficulty.

Sources: [README.md:14]()

## Relation to Original LongBench

LongBench v2 builds upon the original LongBench (v1), with significant improvements in length, difficulty, and coverage. The original LongBench files are maintained in the repository under the `LongBench/` directory for historical reference. For information about the original LongBench, see [Legacy Information](#7).

Sources: [README.md:10]()

---

