<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/DocRED · page 1 DocRED Overview · fetched 2026-11-22 -->

# DocRED Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



DocRED is a large-scale document-level relation extraction (RE) dataset and baseline system developed by THUNLP [README.md:1-3](). Unlike traditional RE tasks that focus on intra-sentence relations for single entity pairs, DocRED requires models to synthesize information across multiple sentences to infer complex inter-sentence relations [README.md:4-7]().

The project provides a comprehensive framework for both supervised and weakly supervised learning, including human-annotated data, distantly supervised data, and neural baseline architectures [README.md:6-8]().

## System Purpose and Goals

The primary goal of the DocRED repository is to accelerate research in document-level RE by providing:
*   **Large-Scale Dataset**: The largest human-annotated dataset for document-level RE from plain text, constructed from Wikipedia and Wikidata [README.md:6-8]().
*   **Complex Inference**: A benchmark that requires reading multiple sentences to extract entities and their relations [README.md:7-8]().
*   **Baseline Models**: Implementations of various neural architectures (CNN, LSTM, BiLSTM, and Context-Aware models) to serve as benchmarks for the community.
*   **Evaluation Framework**: Tools for local evaluation and scripts for generating submissions to the official [Codalab competition](https://competitions.codalab.org/competitions/20717) [README.md:10-11]().

## Core Components

The repository is organized into three main functional areas: data management, model implementation, and execution pipelines.

### 1. Data and Background
DocRED utilizes a combination of human-annotated and distantly supervised data. The dataset includes named entity annotations, relation triples, and supporting evidence sentences.

For a detailed breakdown of the dataset construction and the Codalab platform, see [Project Background and Dataset](#1.1).

### 2. Repository Structure
The codebase is structured to separate raw data, preprocessed tensors, and the model source code. Key directories include `code/` for logic, `data/` for JSON inputs, and `prepro_data/` for generated numpy arrays.

For a guide on the directory layout and environment setup, see [Repository Structure and Setup](#1.2).

### 3. Baseline System Architecture
The repository provides baselines for two primary tasks:
*   **Relation Extraction (RE)**: Identifying the semantic relationship between entity pairs across a document.
*   **Evidence Extraction**: Identifying which specific sentences in the document support the predicted relation.

The following diagram illustrates the relationship between the high-level system components and the code entities:

### DocRED System Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Wikipedia Documents"]
        B["Wikidata Relations"]
    end

    subgraph "Code Entity Space (Data Processing)"
        C["gen_data.py"]
        D["data/train_annotated.json"]
        E["prepro_data/train_word.npy"]
    end

    subgraph "Code Entity Space (Modeling)"
        F["models/ContextAware.py"]
        G["models/LSTM_SP.py"]
        H["Config (config.py)"]
    end

    A --> C
    B --> C
    C --> D
    D --> H
    H --> E
    E --> F
    F --> G
```
Sources: [README.md:4-8](), [README.md:1-24]()

## Execution Workflow

The system follows a standard pipeline: preprocessing raw JSON data into tensors, training models using a centralized `Config` manager, and evaluating results against ground truth labels.

### High-Level Execution Flow
```mermaid
graph LR
    subgraph "Preprocessing"
        P1["gen_data.py"]
    end

    subgraph "Training"
        T1["train.py"]
        T2["Config Class"]
        T3["Model Registry"]
    end

    subgraph "Evaluation"
        E1["test.py"]
        E2["evaluation.py"]
    end

    P1 --> T2
    T2 --> T1
    T1 --> T3
    T3 --> E1
    E1 --> E2
```
Sources: [README.md:1-11]()

For details on the specific stages of the pipeline, refer to the following child pages:
*   **Data Handling**: See [Data Format and Preprocessing](#2) and its sub-pages for details on the JSON schema and `gen_data.py`.
*   **Modeling**: See [Baseline Model Architecture](#3) for details on the neural layers and evidence extraction logic.
*   **Execution**: See [Training and Inference Pipeline](#4) for details on `train.py`, `test.py`, and hyperparameter management.
*   **Scoring**: See [Evaluation](#5) for details on metrics like F1 and AUC.

## License
The DocRED codebase is released under the **MIT License** [LICENSE:1-21]().

---

