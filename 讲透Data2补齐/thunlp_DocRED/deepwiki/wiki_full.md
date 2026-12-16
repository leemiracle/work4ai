# Page: DocRED Overview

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

# Page: Project Background and Dataset

# Project Background and Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/README.md](data/README.md)

</details>



This page provides a detailed technical description of the DocRED dataset, its construction methodology, and the various subsets available for document-level relation extraction (RE). DocRED was designed to address the limitations of sentence-level RE by requiring models to synthesize information across multiple sentences to identify entity relations [README.md:4-8]().

## Dataset Construction and Scope

DocRED is constructed from Wikipedia articles and linked to Wikidata knowledge base entries. Unlike traditional datasets that focus on single-sentence extraction, DocRED requires reasoning over an entire document to identify complex inter-sentence relations [README.md:4-7]().

### Data Sources
*   **Wikipedia:** Used as the primary source for plain text documents and named entity mentions [README.md:6-7]().
*   **Wikidata:** Used to provide the ground-truth relations and entity types during the construction and distant supervision phases [README.md:4-6]().

### Scale and Composition
The dataset is partitioned into three distinct subsets to support different learning paradigms:

| Subset | Type | Description |
| :--- | :--- | :--- |
| **Annotated** | Human-Annotated | High-quality labels for entities, relations, and supporting evidence. Split into `train_annotated.json`, `dev.json`, and `test.json`. |
| **Distant** | Distantly Supervised | Large-scale data generated by aligning Wikipedia text with Wikidata triples, enabling weakly supervised learning. |
| **Supporting Evidence** | Human-Annotated | A subset of the annotated data where specific sentences are flagged as the "evidence" required to infer a relation. |

**Sources:** [README.md:6-9](), [data/README.md:26-33]()

---

## Technical Data Flow: From Wikipedia to Code Entities

The following diagram illustrates how raw Wikipedia data is transformed into the structured JSON format consumed by the codebase. It maps natural language concepts to the specific keys used in the Python dictionaries during preprocessing.

### Natural Language to Code Entity Mapping
"Document Processing Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (Wikipedia)"
        A["Raw Wikipedia Article"] --> B["Sentences"]
        A --> C["Named Entities (Mentions)"]
    end

    subgraph "Code Entity Space (JSON Schema)"
        B --> D["'sents': List[List[str]]"]
        C --> E["'vertexSet': List[List[Dict]]"]
        F["Wikidata Triples"] --> G["'labels': List[Dict]"]
    end

    subgraph "Data Structures in gen_data.py"
        D --> H["context_idxs (Tensor)"]
        E --> I["h_mapping / t_mapping"]
        G --> J["relation_multi_label"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [data/README.md:9-35](), [gen_data.py:1-100]()

---

## Dataset Components

### 1. Named Entities (`vertexSet`)
Entities in DocRED are represented as a `vertexSet`. Each element in the `vertexSet` is a list of mentions, as a single entity may be referred to multiple times across different sentences using different surface forms [data/README.md:16-25]().

*   **Mention Attributes:** Each mention contains `name` (text), `sent_id` (sentence index), `pos` (character/word span), and `type` (NER category) [data/README.md:18-21]().

### 2. Relations and Evidence (`labels`)
The `labels` field contains the semantic connections between entities.
*   **Head/Tail:** Identified by their indices in the `vertexSet` (`h` and `t`) [data/README.md:28-29]().
*   **Relation (`r`):** The Wikidata relation ID [data/README.md:30]().
*   **Evidence:** A list of `sent_id` indices pointing to the specific sentences in the `sents` array that justify the relation [data/README.md:31]().

### 3. Distant Supervision
To facilitate large-scale training, DocRED includes a distantly supervised subset. This is generated by automatically aligning entities found in Wikipedia text with known triples in Wikidata. This subset is significantly larger than the human-annotated set but contains inherent noise [README.md:8-9]().

---

## Evaluation and Codalab

The DocRED project utilizes the Codalab platform for official benchmarking, particularly for the hidden `test.json` set.

### Evaluation Metrics
The system evaluates performance using:
1.  **RE_F1:** Standard F1-score for relation extraction.
2.  **Ignore_F1:** A specialized metric that ignores relation triples already present in the training set, forcing the model to demonstrate generalization rather than memorization [evaluation.py:175-195]().
3.  **Evi_F1:** F1-score for identifying the correct supporting evidence sentences [evaluation.py:197-210]().

### Submission Pipeline
"Model Evaluation Workflow"
```mermaid
graph LR
    subgraph "Local Environment"
        A["test.py"] -- "Inference" --> B["result.json"]
        B -- "Optional" --> C["evaluation.py"]
    end

    subgraph "Official Benchmarking"
        B -- "Upload" --> D["Codalab Competition"]
        D -- "Hidden Ground Truth" --> E["Official Leaderboard"]
    end
```
**Sources:** [README.md:10-11](), [data/README.md:37](), [evaluation.py:240-260]()

---

## Summary of Data Scale
| Feature | Description |
| :--- | :--- |
| **Entities** | Annotated mentions with coreference resolution [README.md:6](). |
| **Relations** | Multi-label classification (multiple relations per entity pair) [data/README.md:26-33](). |
| **Reasoning** | Requires synthesis across `sents` boundaries [README.md:7](). |
| **Supervision** | Supports both fully supervised and distant supervision [README.md:8-9](). |

**Sources:** [README.md:1-24](), [data/README.md:1-38]()

---

# Page: Repository Structure and Setup

# Repository Structure and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/README.md](code/README.md)
- [code/prepro_data/README.md](code/prepro_data/README.md)
- [code/requirements.txt](code/requirements.txt)

</details>



This page provides a technical overview of the DocRED repository organization, the environment required to execute the baseline models, and the procedure for acquiring and preparing the necessary data assets.

## Repository Layout

The repository is organized into three primary directories that separate the source code, raw data, and processed artifacts.

| Directory | Purpose | Key Contents |
| :--- | :--- | :--- |
| `code/` | Contains all Python source code for preprocessing, training, and evaluation. | `gen_data.py`, `train.py`, `models/`, `config/` |
| `data/` | Storage for raw DocRED JSON files (e.g., `train_annotated.json`, `dev.json`). | Raw dataset files. |
| `prepro_data/` | Destination for generated `.npy` tensors and downloaded metadata assets. | `word2id.json`, `vec.npy`, `train_annotated.npy` |

**Sources:** [code/README.md:12-18](), [code/prepro_data/README.md:1-4]()

## Environment Requirements

The codebase is built on Python 3 and relies heavily on the PyTorch framework for deep learning operations.

### Dependencies
The following packages are required for the baseline system:
*   **Core:** `torch>=1.0.0`, `numpy>=1.16.0`
*   **NLP & Utilities:** `nltk>=3.4`, `tqdm>=4.29.1`
*   **Visualization & ML:** `matplotlib>=3.0.2`, `scikit_learn>=0.21.2`

Installation can be performed via the provided requirements file:
`pip3 install -r requirements.txt`

**Sources:** [code/README.md:3-10](), [code/requirements.txt:1-7]()

## Data Acquisition and Flow

The system requires two types of data: raw dataset files and external metadata (embeddings and vocabularies).

### 1. External Metadata Assets
Before preprocessing, users must download metadata files (e.g., pre-trained embeddings and mapping dictionaries) and place them in the `code/prepro_data/` directory. These assets are hosted at:
*   **TsinghuaCloud:** [Link](https://cloud.tsinghua.edu.cn/d/99e1c0805eb64736af95/)
*   **GoogleDrive:** [Link](https://drive.google.com/drive/folders/1Ri3LIILKKBi3aBJjUVCOBpGX5PpONHRK)

### 2. Preprocessing Pipeline
Once metadata is in place, the `gen_data.py` script transforms raw JSON data from the `data/` directory into numerical tensors required for model training.

**Diagram: Data Preparation Workflow**
```mermaid
graph TD
    subgraph "External Sources"
        TS["TsinghuaCloud/GoogleDrive"]
    end

    subgraph "Local Filesystem"
        RAW["data/*.json"]
        META["code/prepro_data/ (Metadata)"]
        PRO["code/prepro_data/ (Tensors)"]
    end

    subgraph "Code Entity Space"
        GEN["gen_data.py"]
    end

    TS -- "Download Metadata" --> META
    RAW -- "--in_path" --> GEN
    META -- "Load Mappings" --> GEN
    GEN -- "--out_path" --> PRO
```
**Sources:** [code/README.md:12-18](), [code/prepro_data/README.md:1-4]()

## Execution Entrypoints

The repository provides distinct entrypoints for Relation Extraction (RE) and Evidence Extraction (Supporting Proof - SP).

### System Component Interaction
The following diagram illustrates how the code entities interact to move from raw data to trained models.

**Diagram: System Execution Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        JSON["DocRED JSON Files"]
    end

    subgraph "Preprocessing (Code Entity Space)"
        GD["gen_data.py"]
        NPY["*.npy Tensors"]
    end

    subgraph "Training Pipelines (Code Entity Space)"
        TR["train.py (RE Task)"]
        TRSP["train_sp.py (SP Task)"]
    end

    subgraph "Models (Code Entity Space)"
        BL["BiLSTM / CNN3 / ContextAware"]
        LSP["LSTM_SP"]
    end

    JSON --> GD
    GD --> NPY
    NPY --> TR
    NPY --> TRSP
    TR --> BL
    TRSP --> LSP
```

### Execution Commands
*   **Preprocessing:** `python3 gen_data.py --in_path ../data --out_path prepro_data` [code/README.md:17-17]()
*   **RE Training:** `python3 train.py --model_name [Model] --save_name [Name]` [code/README.md:24-24]()
*   **SP Training:** `python3 train_sp.py --model_name LSTM_SP --save_name [Name]` [code/README.md:36-36]()

**Sources:** [code/README.md:17-42]()

---

# Page: Data Format and Preprocessing

# Data Format and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/gen_data.py](code/gen_data.py)
- [data/README.md](data/README.md)

</details>



This section provides an overview of the data lifecycle in the DocRED codebase, from the raw JSON structures to the vectorized tensors consumed by the neural models. The system handles document-level relation extraction, which necessitates complex data structures to manage multiple sentences, entity mentions, and overlapping relation triples.

### Overview of Data Transformation

The transition from raw data to model input involves mapping natural language tokens and entity annotations into a "Code Entity Space" where they are represented as numerical indices and multi-dimensional arrays.

**Natural Language Space to Code Entity Space Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Raw JSON)"
        A["'sents': [[word1, word2], ...]"]
        B["'vertexSet': [[mentions], ...]"]
        C["'labels': [{'h', 't', 'r', 'evidence'}]"]
    end

    subgraph "Preprocessing Logic (gen_data.py)"
        D["init() Function"]
        E["Coordinate Transformation (Sentence to Doc Offset)"]
        F["Negative Sampling (na_triple)"]
    end

    subgraph "Code Entity Space (Tensors/Numpy)"
        G["sen_word.npy (Word IDs)"]
        H["sen_pos.npy (Entity Indices)"]
        I["sen_ner.npy (NER Type IDs)"]
        J["sen_char.npy (Character Tensors)"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> G
    E --> H
    E --> I
    E --> J
    D --> F
```
Sources: [code/gen_data.py:27-112](), [data/README.md:9-35]()

---

### JSON Data Schema
The raw data is stored in JSON files (e.g., `train_annotated.json`, `dev.json`) [code/gen_data.py:16-19](). Each document is represented as a dictionary containing:
*   **`sents`**: A list of sentences, where each sentence is a list of word tokens [data/README.md:12-15]().
*   **`vertexSet`**: A list of entities, where each entity is a list of mentions. Each mention includes its sentence ID, position offsets, and NER type [data/README.md:16-25]().
*   **`labels`**: Relation triples connecting entities in the `vertexSet`, including indices for the head (`h`), tail (`t`), and relation (`r`), along with supporting evidence sentences [data/README.md:26-33]().

For a detailed specification of these fields and their constraints, see [JSON Data Schema](#2.1).

Sources: [data/README.md:9-35](), [code/gen_data.py:16-19]()

---

### Preprocessing Pipeline
The transformation of raw JSON into model-ready features is handled by `code/gen_data.py`. This script performs several critical operations:

1.  **Coordinate Transformation**: It converts sentence-level mention offsets into document-level offsets by calculating cumulative sentence lengths (`Ls`) [code/gen_data.py:37-54]().
2.  **Vocabulary Mapping**: It maps tokens, characters, and relations to their respective integer IDs using predefined mapping files like `word2id.json` and `rel2id.json` [code/gen_data.py:156-171]().
3.  **Negative Sampling**: It identifies entity pairs that do not have a defined relation in the ground truth and labels them as `na_triple` for negative training examples [code/gen_data.py:102-109]().
4.  **Tensor Construction**: It generates four primary `.npy` files for each data split:
    *   `sen_word`: Token indices [code/gen_data.py:145]().
    *   `sen_pos`: Entity index for each token position [code/gen_data.py:146]().
    *   `sen_ner`: NER type IDs for each token position [code/gen_data.py:147]().
    *   `sen_char`: Character-level tensors for each token [code/gen_data.py:148]().

**Data Flow in gen_data.py**
```mermaid
graph LR
    subgraph "Input Assets"
        JSON["Raw JSON Splits"]
        MAPS["rel2id / word2id / ner2id"]
    end

    subgraph "Processing (gen_data.py)"
        INIT["init()"]
        FEAT["Feature Extraction"]
    end

    subgraph "Output Tensors"
        WORD["sen_word.npy"]
        POS["sen_pos.npy"]
        NER["sen_ner.npy"]
        CHAR["sen_char.npy"]
    end

    JSON --> INIT
    MAPS --> INIT
    INIT --> FEAT
    FEAT --> WORD
    FEAT --> POS
    FEAT --> NER
    FEAT --> CHAR
```
Sources: [code/gen_data.py:27-185]()

For an in-depth walkthrough of the CLI arguments and internal logic of the preprocessing script, see [Preprocessing Pipeline (gen_data.py)](#2.2).

---

# Page: JSON Data Schema

# JSON Data Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)

</details>



The DocRED dataset utilizes a structured JSON format to represent documents, entity mentions, and relational facts. This schema is designed to support document-level relation extraction, where multiple mentions of the same entity (coreference) are grouped into a single vertex, and relations are annotated between these vertices across sentence boundaries.

## Document Structure Overview

Each document in the DocRED dataset is a single JSON object containing four primary keys: `title`, `sents`, `vertexSet`, and `labels`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `title` | `string` | The Wikipedia page title from which the document was extracted. |
| `sents` | `list[list[string]]` | A list of sentences, where each sentence is a list of tokenized words. |
| `vertexSet` | `list[list[dict]]` | A list of entities. Each entity is a list of its mentions within the document. |
| `labels` | `list[dict]` | A list of relational triples (head, tail, relation) and their supporting evidence. |

**Sources:** [data/README.md:9-35]()

## Entity and Mention Representation (`vertexSet`)

The `vertexSet` represents the "Code Entity Space" for document entities. Instead of treating every mention as an independent unit, DocRED clusters mentions into a single entity index.

### Mention Object Schema
Each dictionary within a `vertexSet` entry represents a specific mention:
*   `name`: The surface text of the mention [data/README.md:18]().
*   `sent_id`: The zero-indexed ID of the sentence in the `sents` list where this mention occurs [data/README.md:19]().
*   `pos`: A list `[start, end]` representing the token offsets within the sentence (exclusive of the end index) [data/README.md:20]().
*   `type`: The Named Entity Recognition (NER) tag (e.g., ORG, LOC, TIME) [data/README.md:21]().

### Data Flow: Mention to Vertex
The following diagram illustrates how raw text mentions are mapped to the `vertexSet` structure used by the model.

**Entity Cluster Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (sents)"
        S0["Sent 0: 'Trump was born in New York.'"]
        S1["Sent 1: 'He later moved...'"]
    end

    subgraph "Code Entity Space (vertexSet)"
        V0["vertexSet[0]: Entity 'Donald Trump'"]
        V1["vertexSet[1]: Entity 'New York'"]
    end

    M1["{ 'name': 'Trump', 'sent_id': 0, 'pos': [0,1] }"]
    M2["{ 'name': 'He', 'sent_id': 1, 'pos': [0,1] }"]
    M3["{ 'name': 'New York', 'sent_id': 0, 'pos': [4,6] }"]

    S0 --> M1
    S1 --> M2
    S0 --> M3

    M1 --> V0
    M2 --> V0
    M3 --> V1
```
**Sources:** [data/README.md:16-25]()

## Relational Annotations (`labels`)

The `labels` field contains the ground-truth relations identified between entities defined in the `vertexSet`.

### Label Object Schema
*   `h`: The index of the head entity in the `vertexSet` [data/README.md:28]().
*   `t`: The index of the tail entity in the `vertexSet` [data/README.md:29]().
*   `r`: The relation ID (e.g., "P17" for country) [data/README.md:30]().
*   `evidence`: A list of `sent_id` integers representing the sentences required to infer the relation [data/README.md:31]().

### Relation Triple Logic
Relations are defined at the entity level, not the mention level. This means if Entity 0 has three mentions and Entity 1 has two mentions, a single label entry for `h: 0, t: 1` covers all possible mention pairs between them.

**Relation and Evidence Association**
```mermaid
graph LR
    subgraph "vertexSet (Entities)"
        E0["Index 0: Barack Obama"]
        E1["Index 1: Honolulu"]
    end

    subgraph "labels (Relation Triples)"
        R1["{ 'h': 0, 't': 1, 'r': 'P19', 'evidence': [0, 2] }"]
    end

    subgraph "sents (Context)"
        Sent0["Sentence 0: Obama was born..."]
        Sent2["Sentence 2: ...in Honolulu."]
    end

    E0 --> R1
    E1 --> R1
    R1 -.-> Sent0
    R1 -.-> Sent2
```
**Sources:** [data/README.md:26-33]()

## Summary Table of Field Constraints

| Field | Constraint | Reference |
| :--- | :--- | :--- |
| `sent_id` | Must be `< len(sents)` | [data/README.md:19]() |
| `pos` | Indices relative to `sents[sent_id]` | [data/README.md:20]() |
| `h`, `t` | Must be `< len(vertexSet)` | [data/README.md:28-29]() |
| `evidence` | List of indices from `sents` | [data/README.md:31]() |

**Sources:** [data/README.md:1-38]()

---

# Page: Preprocessing Pipeline (gen_data.py)

# Preprocessing Pipeline (gen_data.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/gen_data.py](code/gen_data.py)

</details>



The `gen_data.py` script serves as the primary ingestion engine for the DocRED dataset. It transforms raw JSON files containing sentence-level annotations into document-level tensors and structured metadata required for model training and evaluation. Its primary responsibilities include coordinate transformation of entity spans, negative sampling for relation extraction, and the generation of numerical feature arrays (`.npy`).

## Execution Flow and CLI Arguments

The script is executed as a standalone utility. It expects pre-existing mapping files (like `rel2id.json`, `word2id.json`, `char2id.json`, and `ner2id.json`) to exist in the output directory before execution [code/gen_data.py:21-23]().

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--in_path` | `str` | `"../data"` | Path to raw DocRED JSON files (`train_distant.json`, etc.) |
| `--out_path` | `str` | `"prepro_data"` | Destination for processed `.json` and `.npy` files |

The script processes the four data splits in a specific sequence to populate global fact sets used for "ignore" metrics [code/gen_data.py:189-192]():
1. **Distant Training**: `train_distant.json` (Sets `is_training=True`)
2. **Annotated Training**: `train_annotated.json` (Sets `suffix='_train'`)
3. **Development**: `dev.json` (Sets `suffix='_dev'`)
4. **Test**: `test.json` (Sets `suffix='_test'`)

### Data Flow Diagram
This diagram illustrates the transformation from raw JSON input to the tensorized output format managed by `gen_data.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["raw_data (JSON)"] --> B["sents (Sentence List)"]
        A --> C["vertexSet (Entity Mentions)"]
        A --> D["labels (Triples)"]
    end

    subgraph "Code Entity Space: gen_data.py"
        B --> E["init()"]
        C --> E
        D --> E
        E --> F["Coordinate Transformation"]
        E --> G["Negative Sampling (na_triple)"]
        E --> H["Fact Tracking (fact_in_train)"]
        
        F --> I["sen_word (npy)"]
        F --> J["sen_pos (npy)"]
        F --> K["sen_ner (npy)"]
        F --> L["sen_char (npy)"]
    end

    subgraph "Storage"
        I --> M["prepro_data/train_word.npy"]
        J --> N["prepro_data/train_pos.npy"]
        K --> O["prepro_data/train_ner.npy"]
        L --> P["prepro_data/train_char.npy"]
    end
```
**Sources:** [code/gen_data.py:27-34](), [code/gen_data.py:181-184](), [code/gen_data.py:189-192]()

## Coordinate Transformation

In raw DocRED data, entity mention positions (`pos`) are relative to the start of the specific sentence they appear in. `gen_data.py` converts these into document-level offsets.

1. **Sentence Length Accumulation**: The script calculates `Ls`, a list of cumulative sentence lengths [code/gen_data.py:37-41]().
2. **Offset Application**: For every mention in the `vertexSet`, the sentence-level start/end indices are incremented by the cumulative length of all preceding sentences (`dl`) [code/gen_data.py:49-53]().

**Sources:** [code/gen_data.py:37-55]()

## Fact Tracking and Negative Sampling

The script maintains two global sets, `fact_in_train` and `fact_in_dev_train`, to track which triples have been seen during training. This is critical for calculating metrics that "ignore" facts already present in the training set [code/gen_data.py:24-25]().

### Fact Tracking Logic
*   When processing training data, every ground-truth triple is decomposed into its entity names and relation ID, then added to the global sets [code/gen_data.py:77-81]().
*   When processing Dev/Test data, each label is tagged with `intrain` or `indev_train` booleans if the entity-name pair and relation exist in the global sets [code/gen_data.py:87-95]().

### Negative Sampling (`na_triple`)
For every document, the script identifies all possible entity pairs $(j, k)$ that do **not** have an annotated relation. These are stored in the `na_triple` list [code/gen_data.py:102-109](). This allows the model to learn to predict "No Relation" (NA) for these pairs during training.

**Sources:** [code/gen_data.py:71-95](), [code/gen_data.py:102-109]()

## Tensor Construction

The `init()` function generates four primary NumPy arrays for each split, all padded or truncated to a `max_length` (default 512) [code/gen_data.py:145-148]().

| Array | Shape | Description | Implementation |
| :--- | :--- | :--- | :--- |
| `sen_word` | `(N, 512)` | Word IDs from `word2id.json`. | Uses `.lower()` and `UNK` for missing words [code/gen_data.py:156-163](). |
| `sen_pos` | `(N, 512)` | Entity IDs. | Maps each token to the index of the entity it belongs to in `vertexSet` [code/gen_data.py:175-177](). |
| `sen_ner` | `(N, 512)` | NER Type IDs. | Maps tokens to the `ner2id` value of their entity type [code/gen_data.py:178](). |
| `sen_char` | `(N, 512, 16)` | Character IDs. | Stores up to 16 characters per word using `char2id.json` [code/gen_data.py:165-168](). |

### Internal Logic Diagram: `init()`
This diagram details the logic within the `init()` function as it iterates through the dataset.

```mermaid
flowchart TD
    Start(["init(data_file_name)"]) --> Load["Load JSON Data"]
    Load --> LoopDocs{For each Doc}
    
    subgraph "Coordinate Mapping"
        LoopDocs --> CalcLs["Calculate Ls (Cumulative Sent Lengths)"]
        CalcLs --> ShiftPos["Shift vertexSet[pos] by Ls[sent_id]"]
    end
    
    subgraph "Triple Processing"
        ShiftPos --> LabelLoop["Process labels"]
        LabelLoop --> GlobalFacts["Update fact_in_train / fact_in_dev_train"]
        LabelLoop --> NegSample["Generate na_triple (Non-annotated pairs)"]
    end
    
    subgraph "Tensorization"
        NegSample --> WordMap["Map words to word2id"]
        WordMap --> CharMap["Map chars to char2id (limit 16)"]
        CharMap --> EntityMap["Map sen_pos and sen_ner using vertexSet"]
    end
    
    EntityMap --> Save["Save .json and .npy files"]
    Save --> LoopDocs
    LoopDocs --> End([End])
```
**Sources:** [code/gen_data.py:27-30](), [code/gen_data.py:37-55](), [code/gen_data.py:102-109](), [code/gen_data.py:150-184]()

---

# Page: Baseline Model Architecture

# Baseline Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/models/BiLSTM.py](code/models/BiLSTM.py)
- [code/models/CNN3.py](code/models/CNN3.py)
- [code/models/ContextAware.py](code/models/ContextAware.py)
- [code/models/LSTM.py](code/models/LSTM.py)
- [code/models/LSTM_SP.py](code/models/LSTM_SP.py)
- [code/models/__init__.py](code/models/__init__.py)

</details>



This page provides a high-level overview of the neural architectures implemented as baselines for the DocRED dataset. The repository includes two primary categories of models: those designed for **Relation Extraction (RE)** and those designed for **Evidence Extraction (Supporting Proof)**.

All models are implemented using PyTorch and follow a modular structure for document encoding, entity representation, and relation scoring.

### Shared Architectural Components

The baseline models share a common pipeline for transforming raw document tokens into structured representations:

1.  **Embedding Fusion**: Models combine pre-trained word embeddings with Named Entity Recognition (NER) type embeddings and coreference (entity ID) embeddings [code/models/BiLSTM.py:64-69]().
2.  **Document Encoding**: A sequence encoder (CNN, LSTM, or BiLSTM) processes the fused embeddings to generate context-aware hidden states for every token in the document [code/models/CNN3.py:57-72](), [code/models/BiLSTM.py:72-74]().
3.  **Entity Mapping**: The system uses `h_mapping` and `t_mapping` matrices to aggregate token-level hidden states into entity-level representations [code/models/BiLSTM.py:77-78]().
4.  **Distance Embeddings**: Relative distances between head and tail entities are embedded and concatenated to the entity representations [code/models/CNN3.py:76-77]().
5.  **Bilinear Scoring**: A bilinear layer computes the final score for each possible relation type between entity pairs [code/models/BiLSTM.py:84-86]().

### Relation Extraction Models

The relation extraction models focus on predicting the set of relations existing between all entity pairs within a document. The repository provides four distinct architectures for this task:

*   **CNN3**: A 3-layer convolutional neural network with max-pooling and ReLU activations [code/models/CNN3.py:35-39]().
*   **LSTM**: A unidirectional Long Short-Term Memory network [code/models/LSTM.py:38]().
*   **BiLSTM**: A bidirectional LSTM that captures context from both directions [code/models/BiLSTM.py:49]().
*   **ContextAware**: An extension of the BiLSTM that incorporates a self-attention mechanism to capture inter-dependencies between different relation triples in the same document [code/models/ContextAware.py:42]().

For detailed implementation specifics of these four architectures, see [Relation Extraction Models (CNN3, LSTM, BiLSTM, ContextAware)](#3.1).

#### RE Model Data Flow
The following diagram illustrates how the `BiLSTM` model bridges the gap between input tensors and the final relation prediction.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Document Tokens & Entity Mentions"]
    end

    subgraph "Code Entity Space: BiLSTM.forward()"
        WordEmb["word_emb (Embedding)"]
        NEREmb["ner_emb (Embedding)"]
        CorefEmb["entity_embed (Embedding)"]
        
        Concat["torch.cat()"]
        
        Encoder["EncoderLSTM (rnn)"]
        
        MapH["h_mapping (Matrix Mult)"]
        MapT["t_mapping (Matrix Mult)"]
        
        Dist["dis_embed (Embedding)"]
        
        Bili["Bilinear (bili)"]
    end

    Input --> WordEmb
    Input --> NEREmb
    Input --> CorefEmb
    
    WordEmb --> Concat
    NEREmb --> Concat
    CorefEmb --> Concat
    
    Concat --> Encoder
    Encoder --> MapH
    Encoder --> MapT
    
    MapH --> Bili
    MapT --> Bili
    Dist --> Bili
    
    Bili --> Output["predict_re (Relation Logits)"]
```
Sources: [code/models/BiLSTM.py:14-88](), [code/models/BiLSTM.py:168-204]()

---

### Evidence Extraction Model

The evidence extraction task requires identifying which specific sentences in the document serve as supporting evidence for a predicted relation. This is handled by the **LSTM_SP** model.

Unlike the RE models, `LSTM_SP` incorporates the predicted relation itself as an input feature via a `relation_embed` lookup [code/models/LSTM_SP.py:40](). It utilizes sentence-level mapping (`sent_h_mapping` and `sent_t_mapping`) to aggregate information at the sentence boundary rather than the document level [code/models/LSTM_SP.py:61-62]().

For details on the sentence-level aggregation and evidence scoring, see [Evidence Extraction Model (LSTM_SP)](#3.2).

#### Evidence Extraction Architecture
This diagram maps the `LSTM_SP` logic to the evidence prediction process.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document Sentences"]
        Rel["Predicted Relation Type"]
    end

    subgraph "Code Entity Space: LSTM_SP.forward()"
        WordEmb["word_emb"]
        RelEmb["relation_embed"]
        
        Encoder["EncoderLSTM (rnn)"]
        LinearT["linear_t (ReLU)"]
        
        SentH["sent_h_mapping"]
        SentT["sent_t_mapping"]
        
        FeatConcat["torch.cat([start, end, re_embed])"]
        
        Scorer["linear_re (Linear)"]
    end

    Doc --> WordEmb
    WordEmb --> Encoder
    Encoder --> LinearT
    
    LinearT --> SentH
    LinearT --> SentT
    
    Rel --> RelEmb
    
    SentH --> FeatConcat
    SentT --> FeatConcat
    RelEmb --> FeatConcat
    
    FeatConcat --> Scorer
    Scorer --> EviOutput["predict_sent (Evidence Scores)"]
```
Sources: [code/models/LSTM_SP.py:14-69](), [code/models/LSTM_SP.py:149-198]()

---

### Model Registry

The `models` package exposes these architectures through a unified interface in the initialization script, allowing the training pipeline to dispatch models based on string identifiers.

| Model Name | Class Name | File |
| :--- | :--- | :--- |
| `cnn3` | `CNN3` | [code/models/CNN3.py:8]() |
| `lstm` | `LSTM` | [code/models/LSTM.py:14]() |
| `bilstm` | `BiLSTM` | [code/models/BiLSTM.py:14]() |
| `context_aware` | `ContextAware` | [code/models/ContextAware.py:14]() |
| `lstm_sp` | `LSTM_SP` | [code/models/LSTM_SP.py:14]() |

Sources: [code/models/__init__.py:1-5]()

---

# Page: Relation Extraction Models (CNN3, LSTM, BiLSTM, ContextAware)

# Relation Extraction Models (CNN3, LSTM, BiLSTM, ContextAware)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/models/BiLSTM.py](code/models/BiLSTM.py)
- [code/models/CNN3.py](code/models/CNN3.py)
- [code/models/ContextAware.py](code/models/ContextAware.py)
- [code/models/LSTM.py](code/models/LSTM.py)
- [code/models/__init__.py](code/models/__init__.py)

</details>



This page provides a technical deep dive into the four baseline relation extraction (RE) model architectures provided in the DocRED repository. These models are designed to process document-level context and predict relations between entity pairs by leveraging semantic embeddings, sequential or convolutional encoding, and entity-aware bilinear scoring.

## Shared Components and Data Flow

All four models share a common infrastructure for embedding fusion, sequence regularization, and entity-level feature extraction.

### 1. Embedding Fusion
The models initialize word embeddings using pre-trained vectors (e.g., GloVe) and keep them fixed during training `[code/models/BiLSTM.py:20-23]()`. In addition to word embeddings, the models concatenate:
*   **Entity Type (NER) Embeddings**: Maps NER tags to a low-dimensional vector `[code/models/CNN3.py:24]()`.
*   **Coreference (Entity) Embeddings**: Uses the `pos` (position/coref) input to associate tokens with specific entity IDs `[code/models/BiLSTM.py:45]()`.
*   **Distance Embeddings**: Captures the relative distance between head and tail entities using `dis_embed` `[code/models/CNN3.py:44]()`.

### 2. Encoder Wrappers
The repository implements custom wrappers around PyTorch RNN cells to handle variable-length sequences and specific dropout patterns:
*   **`LockedDropout`**: Implements Variational Dropout, which applies the same dropout mask across all time steps in a sequence `[code/models/BiLSTM.py:91-104]()`.
*   **`EncoderLSTM` / `EncoderRNN`**: Wrappers that manage multi-layer initialization, `pack_padded_sequence` for efficiency, and hidden state management `[code/models/BiLSTM.py:105-163]()`.

### 3. Entity Mapping and Scoring
To extract entity representations from the document sequence:
*   **Mapping Matrices**: The models use `h_mapping` and `t_mapping` tensors. These are multiplied with the document hidden states (`context_output`) to aggregate representations for the head and tail entities respectively `[code/models/BiLSTM.py:77-78]()`.
*   **Bilinear Scoring**: A `nn.Bilinear` layer computes the compatibility between the head representation (`s_rep`) and tail representation (`t_rep`) across all possible relation types `[code/models/BiLSTM.py:84]()`.

### Code-to-System Architecture Diagram
The following diagram illustrates how the PyTorch class structures correspond to the logical flow of the Relation Extraction task.

**Model Logic Flow**
```mermaid
graph TD
    subgraph "Input Space"
        CI["context_idxs (Word IDs)"]
        P["pos (Coref IDs)"]
        CN["context_ner (NER IDs)"]
    end

    subgraph "Embedding Layer (Code Entity Space)"
        WE["word_emb (nn.Embedding)"]
        EE["entity_embed (nn.Embedding)"]
        NE["ner_emb (nn.Embedding)"]
    end

    subgraph "Encoding Backbone"
        RNN["EncoderLSTM (BiLSTM.py)"]
        CNN["CNN3 (CNN3.py)"]
    end

    subgraph "Entity Extraction & Scoring"
        HM["h_mapping (Matrix Mult)"]
        TM["t_mapping (Matrix Mult)"]
        DE["dis_embed (Distance)"]
        BILI["nn.Bilinear (Scoring)"]
    end

    CI --> WE
    P --> EE
    CN --> NE
    WE & EE & NE --> RNN
    WE & EE & NE --> CNN
    RNN & CNN --> HM
    RNN & CNN --> TM
    HM & TM & DE --> BILI
    BILI --> OUT["predict_re (Relation Logits)"]
```
**Sources:** `[code/models/BiLSTM.py:14-88]()`, `[code/models/CNN3.py:8-81]()`, `[code/models/ContextAware.py:14-72]()`.

---

## Model Architectures

### CNN3 (3-Layer Convolutional)
The `CNN3` model utilizes three 1D convolutional layers with max-pooling and ReLU activations.
*   **Architecture**: It uses a kernel size of 3 with padding to maintain sequence length `[code/models/CNN3.py:31-33]()`.
*   **Flow**: `Conv1d` -> `MaxPool1d` -> `ReLU` -> `Dropout`. This sequence is repeated three times before the output is permuted for entity mapping `[code/models/CNN3.py:57-72]()`.
*   **Sources:** `[code/models/CNN3.py:8-81]()`.

### LSTM and BiLSTM
These models use the `EncoderLSTM` wrapper to process the document.
*   **LSTM**: A unidirectional LSTM (set by `bidir=False` in `EncoderLSTM`) `[code/models/LSTM.py:38]()`.
*   **BiLSTM**: A bidirectional LSTM that concatenates forward and backward hidden states, resulting in a `hidden_size * 2` representation `[code/models/BiLSTM.py:49-50]()`.
*   **Sources:** `[code/models/LSTM.py:14-74]()`, `[code/models/BiLSTM.py:14-88]()`.

### ContextAware
The `ContextAware` model extends the BiLSTM architecture by adding a self-attention mechanism to capture global dependencies between predicted relations.
*   **Self-Attention**: After the bilinear layer computes initial relation representations (`re_rep`), a `SelfAttention` module is applied `[code/models/ContextAware.py:69]()`.
*   **Output**: The attended representations are passed through a final `nn.Linear` layer to produce the relation logits `[code/models/ContextAware.py:72]()`.
*   **Sources:** `[code/models/ContextAware.py:14-72]()`.

---

## Technical Implementation Details

### Data Flow Comparison
The table below summarizes the structural differences in the `forward()` methods across the models.

| Component | CNN3 | LSTM | BiLSTM | ContextAware |
| :--- | :--- | :--- | :--- | :--- |
| **Encoder** | 3x `nn.Conv1d` | 1-layer LSTM | 1-layer BiLSTM | 1-layer BiLSTM |
| **Non-Linearity** | ReLU `[code/models/CNN3.py:39]()` | ReLU `[code/models/LSTM.py:61]()` | ReLU `[code/models/BiLSTM.py:74]()` | ReLU `[code/models/ContextAware.py:59]()` |
| **Entity Rep** | `torch.matmul` | `torch.matmul` | `torch.matmul` | `torch.matmul` |
| **Distance** | Concatenated | Concatenated | Concatenated | Concatenated |
| **Scoring** | `nn.Bilinear` | `nn.Bilinear` | `nn.Bilinear` | `nn.Bilinear` + `SelfAttention` |

### Detailed Class Interaction
This diagram tracks the tensor transformations within the `BiLSTM` and `ContextAware` forward passes.

**Tensor Transformation Pipeline**
```mermaid
sequenceDiagram
    participant D as Data (context_idxs, pos)
    participant E as Embeddings (word_emb, entity_embed)
    participant R as RNN (EncoderLSTM)
    participant M as Mapping (h_mapping, t_mapping)
    participant S as Scorer (Bilinear)

    D->>E: Word IDs & Coref IDs
    E->>R: Concatenated Tensors (bsz, seq_len, dim)
    Note over R: LockedDropout applied
    R->>M: context_output (bsz, seq_len, hidden*2)
    M->>S: start_re_output / end_re_output
    Note over S: Bilinear(s_rep, t_rep)
    S->>D: predict_re (bsz, pair_num, relation_num)
```
**Sources:** `[code/models/BiLSTM.py:58-88]()`, `[code/models/ContextAware.py:50-72]()`, `[code/models/LSTM.py:49-74]()`.

### Distance Embedding Logic
All models incorporate the relative distance between entities. The distance is calculated during preprocessing and passed as `dis_h_2_t` (head to tail) and `dis_t_2_h` (tail to head). These are mapped through `self.dis_embed` and concatenated to the entity representations before the bilinear scoring `[code/models/BiLSTM.py:81-84]()`.

**Sources:**
* `code/models/CNN3.py`
* `code/models/LSTM.py`
* `code/models/BiLSTM.py`
* `code/models/ContextAware.py`
* `code/models/__init__.py`

---

# Page: Evidence Extraction Model (LSTM_SP)

# Evidence Extraction Model (LSTM_SP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/models/LSTM_SP.py](code/models/LSTM_SP.py)

</details>



The `LSTM_SP` (Supporting Proof) model is a specialized neural architecture designed for the **Evidence Extraction** task in DocRED. Unlike Relation Extraction (RE) models that predict relations between entity pairs, `LSTM_SP` identifies which specific sentences in a document serve as supporting evidence for a given relation triplet (Head Entity, Tail Entity, Relation).

## Architecture Overview

The `LSTM_SP` model utilizes a bidirectional LSTM encoder to process document-level context and employs a scoring mechanism that integrates entity representations with the specific relation being queried.

### Model Components
*   **Embedding Layer**: Combines word embeddings, coreference (position) embeddings, and NER type embeddings [code/models/LSTM_SP.py:54-54]().
*   **Encoder**: A bidirectional `EncoderLSTM` that generates contextualized token representations [code/models/LSTM_SP.py:59-59]().
*   **Relation Embedding**: A lookup table for relation types, allowing the model to condition evidence selection on the specific relation identified [code/models/LSTM_SP.py:40-40]().
*   **Sentence Aggregator**: Uses `sent_h_mapping` and `sent_t_mapping` to aggregate token-level hidden states into sentence-level entity representations [code/models/LSTM_SP.py:61-62]().

### Data Flow Diagram (Natural Language to Code Space)

The following diagram illustrates how raw document components are transformed into tensor representations within the `LSTM_SP` forward pass.

**Evidence Extraction Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Doc["Document Sentences"]
        Rel["Target Relation (e.g., 'country of origin')"]
        Entities["Head/Tail Entities"]
    end

    subgraph "Code Entity Space (LSTM_SP.py)"
        Embed["word_emb + coref_embed + ner_emb"]
        RNN["EncoderLSTM (self.rnn)"]
        RelEmbed["self.relation_embed"]
        Mapping["sent_h_mapping / sent_t_mapping"]
        Linear["self.linear_re"]
    end

    Doc --> Embed
    Embed --> RNN
    Rel --> RelEmbed
    RNN --> Mapping
    Mapping -->|"Matrix Mult"| AggStates["Sentence-level Entity States"]
    AggStates -->|"Concat with RelEmbed"| FinalFeature["sent_output"]
    FinalFeature --> Linear
    Linear --> Out["predict_sent (Scalar Scores)"]
```
Sources: [code/models/LSTM_SP.py:14-69]()

## Sentence-Level Aggregation

A key distinction of the `LSTM_SP` model is how it handles the granularity of evidence. While RE models often aggregate entity mentions across the whole document, `LSTM_SP` must evaluate every sentence.

### Mapping Tensors
The model uses two specific mapping matrices passed to the `forward` function: `sent_h_mapping` and `sent_t_mapping` [code/models/LSTM_SP.py:49-49]().

1.  **Contextual Encoding**: The document is encoded into `context_output` (shape: `[batch, max_length, hidden_size]`) [code/models/LSTM_SP.py:59-60]().
2.  **Sentence-Entity Extraction**:
    *   `sent_h_mapping` (shape: `[batch, num_sentences, max_length]`) is multiplied by `context_output` to extract the head entity's representation *within each specific sentence* [code/models/LSTM_SP.py:61-61]().
    *   `sent_t_mapping` performs the same operation for the tail entity [code/models/LSTM_SP.py:62-62]().
3.  **Result**: If an entity does not appear in a sentence, the mapping for that index is typically zeroed, resulting in a null representation for that sentence-entity pair.

## Scoring Mechanism

The final evidence prediction is a binary classification (or scalar score) for every sentence in the document regarding its relevance to the triplet $(h, r, t)$.

| Feature | Code Variable | Source |
| :--- | :--- | :--- |
| **Head Rep** | `start_re_output` | Sentence-aggregated head entity hidden states [code/models/LSTM_SP.py:61-61]() |
| **Tail Rep** | `end_re_output` | Sentence-aggregated tail entity hidden states [code/models/LSTM_SP.py:62-62]() |
| **Relation Rep** | `re_embed` | Expanded embedding of the target relation [code/models/LSTM_SP.py:57-58]() |

These three vectors are concatenated into `sent_output` [code/models/LSTM_SP.py:64-64](). The model then applies a linear transformation `self.linear_re` to project the concatenated vector (size `hidden_size * 3`) down to a single scalar per sentence [code/models/LSTM_SP.py:46-46](), [code/models/LSTM_SP.py:65-65]().

### Implementation Detail: Forward Pass

**Class Structure and Data Flow**
```mermaid
sequenceDiagram
    participant C as Config/EviConfig
    participant M as LSTM_SP (nn.Module)
    participant R as EncoderLSTM
    
    C->>M: forward(context_idxs, ..., sent_h_mapping, relation_label)
    M->>M: Embedding Lookup (Word, Coref, NER)
    M->>R: RNN Processing (sent, context_lens)
    R-->>M: context_output
    M->>M: ReLU(linear_t(context_output))
    M->>M: MatMul(sent_h_mapping, context_output)
    M->>M: MatMul(sent_t_mapping, context_output)
    M->>M: Concat(Head, Tail, Relation)
    M->>M: linear_re(sent_output)
    M-->>C: predict_sent (Scores per sentence)
```
Sources: [code/models/LSTM_SP.py:49-69]()

## Key Classes

### EncoderLSTM
A wrapper around `nn.LSTM` that handles bidirectional processing and packed sequences for varying document lengths [code/models/LSTM_SP.py:149-161](). It includes `LockedDropout` [code/models/LSTM_SP.py:72-84]() to prevent overfitting during training.

### LockedDropout
Implements a dropout mask that is consistent across all time steps in a sequence, which is more effective for recurrent architectures than standard dropout [code/models/LSTM_SP.py:81-84]().

Sources: [code/models/LSTM_SP.py:72-145](), [code/models/LSTM_SP.py:149-203]()

---

# Page: Training and Inference Pipeline

# Training and Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/README.md](code/README.md)
- [code/train.py](code/train.py)

</details>



The Training and Inference Pipeline in the DocRED repository provides a structured lifecycle for executing Relation Extraction (RE) and Evidence Extraction (EE) tasks. The pipeline transitions from raw data preprocessing to high-dimensional tensor construction, model optimization, and finally, threshold-based inference.

The execution flow is managed by specialized configuration objects that handle data orchestration, while entry-point scripts provide the command-line interface (CLI) for launching training and evaluation jobs.

### Execution Lifecycle Overview

The following diagram illustrates the high-level flow from data ingestion to the generation of prediction files.

**End-to-End Execution Flow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Raw JSON Data"] --> B["gen_data.py"]
        B --> C["prepro_data/ (.npy files)"]
    end

    subgraph "Execution Layer"
        C --> D["Config / EviConfig"]
        D --> E["train.py / train_sp.py"]
        E --> F["Model Checkpoint (.ckpt)"]
        F --> G["test.py / test_sp.py"]
    end

    subgraph "Output & Evaluation"
        G --> H["result.json"]
        H --> I["evaluation.py"]
    end

    style D stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [code/README.md:12-51](), [code/train.py:17-38]()

---

### Configuration and Batching System

The pipeline's core logic resides in the `Config` and `EviConfig` classes. These classes are responsible for more than just hyperparameter storage; they manage the entire data-to-tensor pipeline, including batch generation and the primary training loop.

*   **Data Loading:** Methods like `load_train_data` and `load_test_data` interface with the preprocessed `.npy` files to populate memory-mapped buffers.
*   **Tensor Construction:** During batch generation, the system constructs complex tensors such as `context_idxs` (word indices), `h_mapping`/`t_mapping` (entity position matrices), and `ht_pair_pos` (relative distances).
*   **Optimization:** The `Config` class implements the training loop using `BCEWithLogitsLoss` and handles the selection of the optimal threshold ($\theta$) by evaluating the Precision-Recall curve on the development set.

For details, see [Configuration System (Config and EviConfig)](#4.1).

**Sources:** [code/config.py:1-40](), [code/train.py:33-36]()

---

### Training Workflows

Training is initiated via task-specific scripts that initialize the environment and dispatch the model to the appropriate training routine.

| Task | Script | Primary Model Class |
| :--- | :--- | :--- |
| **Relation Extraction** | `train.py` | `BiLSTM`, `CNN3`, `ContextAware` |
| **Evidence Extraction** | `train_sp.py` | `LSTM_SP` |

The training scripts use an `argparse` interface to define the model architecture and data prefixes. The `model` registry maps string identifiers (e.g., `"BiLSTM"`) to the actual class implementations in `models.py`.

**Training Entry Point Logic**
```mermaid
graph LR
    subgraph "train.py Execution"
        direction TB
        START["CLI Arguments"] --> INIT_CON["Initialize config.Config(args)"]
        INIT_CON --> LOAD["con.load_train_data()"]
        LOAD --> TRAIN["con.train(model_class, save_name)"]
        TRAIN --> LOOP["BCEWithLogitsLoss Optimization"]
    end

    subgraph "Code Entity Space"
        model_class["models.BiLSTM"]
        save_name["checkpoint_name"]
    end

    TRAIN -.-> model_class
```

For details, see [Training Scripts (train.py and train_sp.py)](#4.2).

**Sources:** [code/train.py:17-38](), [code/README.md:22-37]()

---

### Inference and Thresholding

Inference in DocRED is not a simple forward pass; it requires a calibrated threshold ($\theta$) to convert sigmoid probabilities into binary relation labels. 

The inference scripts (`test.py` and `test_sp.py`) load a saved checkpoint and iterate over the test prefix data. The output is a `result.json` file containing the predicted triples and, in the case of `test_sp.py`, the supporting evidence sentences.

*   **Input Theta:** The `--input_theta` parameter is crucial for balancing precision and recall during inference.
*   **Result Generation:** The `testall()` function generates predictions in a format compatible with both the local `evaluation.py` and the Codalab competition server.

For details, see [Testing and Inference Scripts (test.py and test_sp.py)](#4.3).

**Sources:** [code/README.md:27-42](), [code/test.py:1-30]()

---

# Page: Configuration System (Config and EviConfig)

# Configuration System (Config and EviConfig)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/config/Config.py](code/config/Config.py)
- [code/config/EviConfig.py](code/config/EviConfig.py)
- [code/config/__init__.py](code/config/__init__.py)

</details>



The configuration system in DocRED serves as the central hub for hyperparameter management, data orchestration, and the training/evaluation loop logic. It is implemented through two primary classes: `Config` for Relation Extraction (RE) tasks and `EviConfig` for Supporting Evidence Extraction tasks.

## 1. Core Configuration Classes

The system utilizes two distinct configuration managers located in the `code/config/` directory. These classes encapsulate the environment settings, model hyperparameters, and data loading state.

*   **`Config`**: Manages the pipeline for the document-level relation extraction baseline models (CNN3, LSTM, BiLSTM, ContextAware) [code/config/Config.py:42]().
*   **`EviConfig`**: Specialized for the `LSTM_SP` model, focusing on sentence-level evidence classification [code/config/EviConfig.py:43]().

### Hyperparameter Management
Both classes initialize with default values for document processing, including:
*   `max_length`: Maximum tokens per document (default: 512) [code/config/Config.py:51]().
*   `relation_num`: Number of relation types (97 in DocRED) [code/config/Config.py:54]().
*   `h_t_limit`: Maximum number of entity pairs to process per document batch (default: 1800) [code/config/Config.py:76]().
*   `dis2idx`: A distance-to-index mapping array used to bucket relative distances between entity mentions into discrete embeddings [code/config/Config.py:82-91]().

## 2. Data Loading and Tensor Construction

The configuration system is responsible for loading preprocessed `.npy` and `.json` files into memory and organizing them for GPU consumption.

### Data Loading Methods
*   **`load_train_data()`**: Loads word, position, NER, and character tensors for the training set specified by `--train_prefix` [code/config/Config.py:135-144]().
*   **`load_test_data()`**: Loads the test/dev set and initializes the `rel2id` mapping and pre-trained word/character vectors (`vec.npy`, `char_vec.npy`) [code/config/Config.py:156-161]().

### Tensor Mapping Logic
A critical role of the Config system is constructing the mapping tensors that bridge token-level embeddings to entity-level and pair-level representations:

| Tensor Name | Description |
| :--- | :--- |
| `context_idxs` | Integer indices for word embeddings [code/config/Config.py:190](). |
| `h_mapping` | Binary matrix mapping tokens to the head entity mentions [code/config/Config.py:192](). |
| `t_mapping` | Binary matrix mapping tokens to the tail entity mentions [code/config/Config.py:193](). |
| `ht_pair_pos` | Relative distance between head and tail entities [code/config/Config.py:205](). |
| `relation_multi_label` | Multi-hot vector for all relations existing between a head and tail pair [code/config/Config.py:194](). |

### Entity Mapping Flow
The following diagram illustrates how `Config` transforms raw token sequences into structured entity pair representations for the model.

**Diagram: Token-to-Entity Mapping Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (JSON)"
        A["vertexSet (Entities)"]
        B["sents (Tokens)"]
    end

    subgraph "Code Entity Space (Config.py)"
        C["load_train_data()"]
        D["get_train_batch()"]
        E["h_mapping / t_mapping"]
        F["context_idxs"]
    end

    A --> C
    B --> C
    C --> D
    D --> F
    D --> E
    E -- "Averages token vectors" --> G["Entity Representation"]
```
Sources: [code/config/Config.py:135-155](), [code/config/Config.py:187-206]()

## 3. Batch Generation and Training Loops

The configuration classes implement the logic for iterating through data and calculating losses.

### RE Batch Generation (`get_train_batch`)
`Config.get_train_batch()` shuffles the training order and yields tensors. It handles the "NA" (No Relation) problem by sampling `na_triple` (negative examples) to balance the dataset against positive relation triples [code/config/Config.py:187-227]().

### Evidence Batch Generation (`get_N2_train_batch`)
`EviConfig.get_N2_train_batch()` is specialized for evidence extraction. It constructs `sent_h_mapping` and `sent_t_mapping` to aggregate entity information at the sentence level rather than the document level, allowing the model to predict which specific sentences support a relation [code/config/EviConfig.py:209-224]().

### Training Loop and Loss
The system uses `BCEWithLogitsLoss` for multi-label classification.
*   **Loss Calculation**: The model output is compared against `relation_multi_label` [code/config/Config.py:194]().
*   **Optimization**: Defaults to the `Adam` optimizer [code/config/Config.py:59]().
*   **Accuracy Tracking**: The `Accuracy` class tracks `acc_NA` (accuracy on negative pairs) and `acc_not_NA` (accuracy on positive pairs) separately to monitor performance on the long-tail distribution [code/config/Config.py:25-41]().

## 4. Evaluation and Visualization

The configuration system manages the transition from raw logits to final metrics.

### PR-Curve and Optimal Theta
Since DocRED RE is a multi-label task, the system evaluates performance across a range of thresholds ($\theta$).
1.  **PR-Curve**: During `testall()`, the system calculates Precision and Recall at various logit thresholds [code/config/Config.py:516-520]().
2.  **Optimal Theta Selection**: The system identifies the threshold $\theta$ that maximizes the F1-score on the development set [code/config/Config.py:522-525]().
3.  **Visualization**: It generates PR-curve plots using `matplotlib` and saves them to the `fig_result_dir` [code/config/Config.py:63](), [code/config/Config.py:530-540]().

### Logging Subsystem
The system automatically creates a `log` directory [code/config/Config.py:98-99]() and records training progress, including loss per epoch and intermediate F1 scores, which are printed via `tqdm` progress bars during training iterations [code/config/Config.py:13]().

**Diagram: Training and Evaluation Lifecycle**
```mermaid
graph LR
    subgraph "Training Phase"
        T1["get_train_batch()"] --> T2["Model Forward"]
        T2 --> T3["BCEWithLogitsLoss"]
        T3 --> T4["Optimizer Step"]
    end

    subgraph "Evaluation Phase"
        E1["testall()"] --> E2["Generate Logits"]
        E2 --> E3["Scan Theta (Threshold)"]
        E3 --> E4["Select Optimal Theta"]
        E4 --> E5["Save result.json"]
    end

    T4 -- "Epoch Complete" --> E1
```
Sources: [code/config/Config.py:42-100](), [code/config/Config.py:490-550](), [code/config/EviConfig.py:43-97]()

Sources:
- [code/config/Config.py:1-100]()
- [code/config/Config.py:135-227]()
- [code/config/EviConfig.py:1-97]()
- [code/config/EviConfig.py:209-224]()
- [code/config/__init__.py:1-3]()

---

# Page: Training Scripts (train.py and train_sp.py)

# Training Scripts (train.py and train_sp.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/train.py](code/train.py)
- [code/train_sp.py](code/train_sp.py)

</details>



The training scripts `train.py` and `train_sp.py` serve as the primary entrypoints for the DocRED baseline system. These scripts manage the orchestration between command-line configurations, data loading via the `config` module, and the model registry dispatch for training execution. While `train.py` focuses on the Relation Extraction (RE) task, `train_sp.py` is specialized for Supporting Proof (evidence) extraction.

### Script Entrypoints and CLI Arguments

Both scripts utilize `argparse.ArgumentParser` to define the execution environment and model parameters. The following arguments are standard across both entrypoints:

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--model_name` | `str` | `BiLSTM` / `pcnn_att` | The key used to select a model architecture from the internal registry. |
| `--save_name` | `str` | N/A | The filename used to save the model checkpoints during and after training. |
| `--train_prefix` | `str` | `dev_train` | The prefix for the training data files (e.g., `dev_train.npy`). |
| `--test_prefix` | `str` | `dev_dev` | The prefix for the validation/test data files. |
| `--output_file` | `str` | `result.json` | (train_sp.py only) The destination for inference results. |

**Sources:**
- [code/train.py:17-25]()
- [code/train_sp.py:17-25]()

---

### Model Registry and Dispatch

The scripts maintain a local dictionary that maps string identifiers to model classes defined in the `models` package. This dispatch table allows the user to switch architectures via the `--model_name` CLI flag without modifying the training logic.

#### RE Model Registry (train.py)
The `train.py` script supports four baseline architectures for relation extraction:
- `CNN3`: 3-layer Convolutional Neural Network.
- `LSTM`: Unidirectional Long Short-Term Memory.
- `BiLSTM`: Bidirectional LSTM.
- `ContextAware`: BiLSTM with a self-attention mechanism.

**Sources:**
- [code/train.py:26-31]()

#### Evidence Model Registry (train_sp.py)
The `train_sp.py` script is currently configured to dispatch to the `LSTM_SP` model, which is optimized for sentence-level evidence classification.

**Sources:**
- [code/train_sp.py:27-33]()

---

### Initialization and Execution Sequence

The training lifecycle follows a rigid sequence of object initialization and data preparation. The interaction between the entrypoint script and the `Config` / `EviConfig` classes is visualized below.

**Training Initialization Flow**
```mermaid
graph TD
    A["CLI Invocation (train.py / train_sp.py)"] --> B["argparse.parse_args()"]
    B --> C["Model Registry Lookup"]
    C --> D["Config / EviConfig Initialization"]
    D --> E["con.set_max_epoch(200)"]
    E --> F["con.load_train_data()"]
    F --> G["con.load_test_data()"]
    G --> H["con.train(model_class, save_name)"]
    
    subgraph "Data Loading (config.py)"
    F
    G
    end
    
    subgraph "Training Loop (config.py)"
    H
    end
```

**Sources:**
- [code/train.py:33-38]()
- [code/train_sp.py:35-40]()

---

### Data Flow: Entrypoint to Config

The scripts act as a bridge between the raw CLI input and the high-level `Config` manager. Once the `con` object (either `config.Config` or `config.EviConfig`) is instantiated with the parsed arguments, it takes responsibility for loading the `.npy` files generated during preprocessing.

**Component Interaction Diagram**
```mermaid
sequenceDiagram
    participant User
    participant Script as "train.py / train_sp.py"
    participant Config as "config.Config / EviConfig"
    participant Model as "models.ModelClass"

    User->>Script: Run with --model_name BiLSTM
    Script->>Config: __init__(args)
    Script->>Config: load_train_data()
    Config-->>Script: Load .npy tensors (context, h_mapping, etc.)
    Script->>Config: train(model_class, save_name)
    loop Every Epoch
        Config->>Model: Forward Pass
        Model-->>Config: Logits
        Config->>Config: BCEWithLogitsLoss
        Config->>Config: Optimizer Step
    end
    Config-->>Script: Save best model to save_name
```

**Sources:**
- [code/train.py:33-38]()
- [code/train_sp.py:35-40]()

### Launching GPU Training

Training is typically launched via the command line. The system automatically utilizes available GPU resources as configured within the `Config.train` method. 

**Example RE Training Command:**
```bash
python3 train.py --model_name BiLSTM --save_name bilstm_checkpoint --train_prefix dev_train --test_prefix dev_dev
```

**Example Evidence Training Command:**
```bash
python3 train_sp.py --model_name LSTM_SP --save_name sp_checkpoint --train_prefix dev_train --test_prefix dev_dev
```

**Sources:**
- [code/train.py:17-25]()
- [code/train_sp.py:17-25]()

---

# Page: Testing and Inference Scripts (test.py and test_sp.py)

# Testing and Inference Scripts (test.py and test_sp.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/test.py](code/test.py)
- [code/test_sp.py](code/test_sp.py)

</details>



This page details the entrypoint scripts used for evaluating trained models and generating inference results on the DocRED dataset. The repository provides two primary scripts: `test.py` for Relation Extraction (RE) models and `test_sp.py` for models incorporating Supporting Proof (evidence) extraction.

## Overview of Inference Entrypoints

The testing scripts serve as thin wrappers around the `Config` and `EviConfig` classes. Their primary role is to initialize the environment, load the specified model architecture, and trigger the `testall()` method, which handles the batch-wise forward pass and result serialization.

### Core Logic Flow
The execution flow for both scripts follows a standardized sequence:
1.  **Argument Parsing**: Defines the model type, checkpoint to load, and the data split to evaluate.
2.  **Model Registry**: Maps string identifiers (e.g., `'CNN3'`, `'LSTM_SP'`) to their respective class implementations in the `models` module.
3.  **Configuration Initialization**: Instantiates `config.Config` or `config.EviConfig`.
4.  **Data Loading**: Invokes `load_test_data()` to populate the internal test buffers.
5.  **Execution**: Calls `testall()` to perform inference and write the `result.json` file.

### Code-to-Entity Mapping: Inference Execution

The following diagram illustrates how the `test.py` and `test_sp.py` scripts interact with the configuration and model entities.

**Inference Orchestration Diagram**
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        TEST["code/test.py"]
        TEST_SP["code/test_sp.py"]
    end

    subgraph "Logic Controllers"
        CON["config.Config"]
        EVICON["config.EviConfig"]
    end

    subgraph "Model Registry"
        RE_MODELS["models.CNN3 / models.LSTM / models.BiLSTM / models.ContextAware"]
        SP_MODELS["models.LSTM_SP"]
    end

    TEST -- "instantiates" --> CON
    TEST_SP -- "instantiates" --> EVICON

    TEST -- "dispatches" --> RE_MODELS
    TEST_SP -- "dispatches" --> SP_MODELS

    CON -- "calls testall()" --> RE_MODELS
    EVICON -- "calls testall()" --> SP_MODELS

    RE_MODELS -- "outputs" --> RES["result.json"]
    SP_MODELS -- "outputs" --> RES
```
**Sources:** [code/test.py:28-40](), [code/test_sp.py:28-36]()

---

## Command Line Arguments

Both scripts utilize `argparse` to configure the inference environment.

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--model_name` | `str` | `'LSTM'` | The architecture to use. `test.py` supports RE models; `test_sp.py` supports `LSTM_SP`. |
| `--save_name` | `str` | N/A | The path/name of the checkpoint file to be loaded for inference. |
| `--train_prefix` | `str` | `'train'` | Prefix for training data (used for internal metadata). |
| `--test_prefix` | `str` | `'dev_dev'` | The data split to evaluate (e.g., `dev_dev` for development, `test` for hidden test). |
| `--input_theta` | `float` | `-1` | The classification threshold. If `-1`, the model typically uses the best theta found during training. |
| `--output_file` | `str` | `"result.json"` | (Only in `test_sp.py`) The filename for the generated predictions. |

**Sources:** [code/test.py:17-27](), [code/test_sp.py:17-25]()

---

## Thresholding with `--input_theta`

The `input_theta` parameter is critical for determining the precision-recall trade-off during inference. 

In the DocRED baseline, relation extraction is treated as a multi-label classification problem where each entity pair is evaluated against all possible relations. The model outputs a logit for each relation. 
- If `input_theta` is provided (positive value), the script uses this fixed threshold to decide if a relation exists (i.e., `logit > input_theta`). 
- If `input_theta` is set to `-1` (default), the `testall()` function uses the optimal threshold calculated during the validation phase of the training process.

**Sources:** [code/test.py:23](), [code/test.py:40](), [code/test_sp.py:23](), [code/test_sp.py:36]()

---

## The `testall()` Invocation

The `testall()` method is the core execution block for inference. While the implementation details reside within the `Config` classes, the entrypoint scripts are responsible for passing the correct model class and parameters.

### Execution Sequence in `test.py`
1.  **Model Mapping**: The script selects the model class from the `model` dictionary based on `--model_name` [code/test.py:28-34]().
2.  **Config Setup**: `config.Config(args)` is initialized, which sets up hyperparameters and GPU settings [code/test.py:36]().
3.  **Data Loading**: `con.load_test_data()` reads the preprocessed `.npy` files corresponding to the `--test_prefix` [code/test.py:38]().
4.  **Inference**: `con.testall()` is called. This method loads the weights from `--save_name`, iterates through the test batches, applies the `input_theta`, and generates the final JSON output [code/test.py:40]().

### Execution Sequence in `test_sp.py`
`test_sp.py` follows an identical pattern but utilizes `config.EviConfig` and targets the `LSTM_SP` model [code/test_sp.py:29-36](). It is specifically designed for tasks requiring supporting evidence (sentences) for each predicted relation triple.

---

## Output Format: `result.json`

The output of these scripts is a JSON file, typically named `result.json`. This file is formatted for compatibility with the DocRED evaluation script and the Codalab submission server.

**Data Flow: From Tensors to JSON**
```mermaid
graph LR
    subgraph "Input Space"
        TENSORS["Test Tensors (.npy)"]
    end

    subgraph "Processing (testall)"
        MODEL["Model Forward Pass"]
        THETA["Apply input_theta"]
        MAP["Map IDs to Wikidata IDs"]
    end

    subgraph "Output Space"
        JSON["result.json"]
    end

    TENSORS --> MODEL
    MODEL --> THETA
    THETA --> MAP
    MAP --> JSON
```

The resulting `result.json` contains a list of predicted facts. Each entry includes:
- `title`: The document title.
- `h_idx`: The index of the head entity in the `vertexSet`.
- `t_idx`: The index of the tail entity in the `vertexSet`.
- `r`: The predicted relation ID (e.g., 'P17').
- `evidence`: (For `test_sp.py`) A list of sentence indices supporting the relation.

**Sources:** [code/test.py:40](), [code/test_sp.py:24](), [code/test_sp.py:36]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/evaluation.py](code/evaluation.py)

</details>



The DocRED evaluation framework provides standardized metrics for measuring performance on both relation extraction (RE) and evidence extraction tasks. Evaluation can be performed locally using the provided scripts or through the official Codalab competition platform for leaderboard ranking.

The system evaluates models based on their ability to identify correct relation triples `(head_entity, tail_entity, relation)` and the supporting evidence sentences that justify those relations. A key feature of DocRED evaluation is the use of "ignore" metrics, which filter out facts already present in the training sets to better measure a model's generalization capabilities [code/evaluation.py:158-159]().

### Evaluation Workflow

The evaluation process involves comparing a model's `result.json` output against the ground truth labels. The workflow distinguishes between internal development (using the dev set) and official competition submission (using the hidden test set).

#### Code Entity to Evaluation Space
The following diagram illustrates how the `evaluation.py` script processes data entities from the filesystem and transforms them into final metrics.

```mermaid
graph TD
    subgraph "Filesystem (Data Space)"
        A["result.json (submission_answer)"]
        B["dev_test.json (truth)"]
        C["train_annotated.json"]
        D["train_distant.json"]
    end

    subgraph "Code Entity Space (evaluation.py)"
        E["gen_train_facts()"]
        F["std (Dictionary)"]
        G["fact_in_train_annotated"]
        H["fact_in_train_distant"]
        I["correct_re / correct_evidence"]
    end

    subgraph "Metric Space"
        J["RE_F1"]
        K["Evi_F1"]
        L["RE_ignore_annotated_F1"]
    end

    C --> E
    D --> E
    E --> G
    E --> H
    B --> F
    A --> I
    F --> I
    G --> I
    H --> I
    I --> J
    I --> K
    I --> L
```
**Sources:** [code/evaluation.py:7-30](), [code/evaluation.py:45-54](), [code/evaluation.py:110-125]()

### Local Evaluation Script
The primary tool for local performance measurement is `evaluation.py`. This script calculates Precision, Recall, and F1 scores for relation extraction and evidence identification. It also implements logic to cache training facts to accelerate the calculation of "ignore" metrics [code/evaluation.py:7-16]().

Key functionalities include:
*   **Fact Caching**: Extracting unique triples from training files to identify which predicted facts are novel [code/evaluation.py:18-28]().
*   **Evidence Matching**: Validating if the predicted sentence indices match the annotated evidence for a specific relation [code/evaluation.py:112-113]().
*   **Filtering**: Removing duplicate predictions from the model output before scoring [code/evaluation.py:79-85]().

For a detailed walkthrough of the script logic and CLI arguments, see [Evaluation Script (evaluation.py)](#5.1).

**Sources:** [code/evaluation.py:7-30](), [code/evaluation.py:79-85](), [code/evaluation.py:110-113]()

### Codalab and Metrics
DocRED uses the Codalab platform for its official leaderboard [README.md:10-11](). Because the test set labels are hidden, users must submit a formatted `result.json` to the platform to receive scores.

The evaluation employs several specific metrics:
*   **RE_F1**: Standard F1 score for relation extraction [code/evaluation.py:132]().
*   **Evi_F1**: F1 score for supporting evidence sentence extraction [code/evaluation.py:139]().
*   **Ignore Metrics**: Versions of RE_F1 that exclude triples found in the annotated or distantly supervised training sets [code/evaluation.py:141-152]().

The following diagram maps the logical flow of calculating these metrics within the codebase.

```mermaid
graph LR
    subgraph "Input Entities"
        S["std (Truth Map)"]
        P["submission_answer"]
    end

    subgraph "Processing Logic"
        direction TB
        M1["Check (title, r, h, t) in std"]
        M2["Intersection of 'evidence' sets"]
        M3["Check (n1, n2, r) in train_facts"]
    end

    subgraph "Final Metrics"
        RE["RE_F1"]
        EVI["Evi_F1"]
        IGN["RE_ignore_F1"]
    end

    P --> M1
    S --> M1
    M1 --> RE
    
    P --> M2
    S --> M2
    M2 --> EVI

    M1 --> M3
    M3 --> IGN
```
**Sources:** [code/evaluation.py:110-125](), [code/evaluation.py:127-152]()

For details on metric formulas and the Codalab submission process, see [Metrics and Codalab Submission](#5.2).

**Sources:** [README.md:10-11](), [code/evaluation.py:127-152]()

---

# Page: Evaluation Script (evaluation.py)

# Evaluation Script (evaluation.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/evaluation.py](code/evaluation.py)

</details>



The `evaluation.py` script serves as the official scoring utility for the DocRED dataset. It is designed to evaluate model predictions against ground truth labels for both Relation Extraction (RE) and Evidence Extraction (supporting proof) tasks. A key feature of this script is its ability to calculate "Ignore" metrics, which filter out facts already present in the training sets to better measure a model's generalization capabilities.

## CLI Interface and Directory Structure

The script follows a standard competitive evaluation interface, typically used in environments like Codalab. It expects two positional command-line arguments: `input_dir` and `output_dir` [code/evaluation.py:32-33]().

### Directory Layout
The `input_dir` must contain two specific subdirectories:
*   **res/**: Contains the `result.json` file generated by the model inference [code/evaluation.py:35,77]().
*   **ref/**: Contains the ground truth data, specifically `dev_test.json` [code/evaluation.py:36,51]().

The results are written to `scores.txt` within the specified `output_dir` [code/evaluation.py:48-49]().

### Data Flow Overview
The following diagram illustrates the flow from raw input files to the final calculated metrics.

**Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        REF_DIR["ref/ (Truth)"]
        RES_DIR["res/ (Predictions)"]
        TRAIN_DATA["train_annotated.json / train_distant.json"]
    end

    subgraph "Code Entity Space: evaluation.py"
        GEN_FACTS["gen_train_facts()"]
        STD_MAP["std (Dictionary)"]
        SUB_ANS["submission_answer (List)"]
        CALC["Metric Calculation Logic"]
    end

    REF_DIR -->|"dev_test.json"| STD_MAP
    RES_DIR -->|"result.json"| SUB_ANS
    TRAIN_DATA --> GEN_FACTS
    GEN_FACTS -->|"fact_in_train_*"| CALC
    STD_MAP --> CALC
    SUB_ANS --> CALC
    CALC -->|"scores.txt"| OUTPUT["Output Directory"]
```
Sources: [code/evaluation.py:32-52](), [code/evaluation.py:77-85]()

---

## Fact Caching Logic (gen_train_facts)

The function `gen_train_facts` is responsible for identifying all relational triples present in the training data [code/evaluation.py:7-30](). This is used to determine if a correctly predicted relation in the dev/test set was already seen during training.

1.  **Cache Check**: It first checks for an existing `.fact` file in the `truth_dir`. If it exists, it loads the cached triples directly [code/evaluation.py:11-16]().
2.  **Triple Extraction**: If no cache exists, it iterates through the training JSON. For every label, it expands the entity head (`h`) and tail (`t`) indices into their respective mention strings within the `vertexSet` [code/evaluation.py:20-25]().
3.  **Normalization**: Facts are stored as tuples of `(head_name, tail_name, relation_id)` [code/evaluation.py:26]().
4.  **Persistence**: The resulting set is saved as a JSON list in a `.fact` file for future use [code/evaluation.py:28]().

Sources: [code/evaluation.py:7-30]()

---

## Truth Mapping and Prediction Processing

The script builds a reference dictionary `std` and processes the submission file to ensure uniqueness and alignment.

### Ground Truth (std)
The `std` dictionary uses the tuple `(title, r, h_idx, t_idx)` as a key [code/evaluation.py:72](). Its value is a `set` of sentence indices representing the evidence (supporting facts) for that relation [code/evaluation.py:72]().

### Submission Processing
The script performs a deduplication step on the model's `result.json`:
1.  Sorts predictions by `title`, `h_idx`, `t_idx`, and `r` [code/evaluation.py:79]().
2.  Iterates through the sorted list and keeps only unique entries, preventing models from inflating scores through duplicate submissions [code/evaluation.py:80-85]().

Sources: [code/evaluation.py:54-85]()

---

## Metric Calculation Logic

The script tracks several counters during a single pass over the `submission_answer` list [code/evaluation.py:94]().

### Correctness Tracking
*   **RE Correctness**: A prediction is `correct_re` if its `(title, r, h_idx, t_idx)` exists in `std` [code/evaluation.py:110-111]().
*   **Evidence Correctness**: If the RE is correct, the script calculates the intersection between the predicted evidence set and the ground truth evidence set [code/evaluation.py:112-113]().
*   **Ignore-Train Filtering**: For every correct RE, the script checks if any mention of the head entity and tail entity in the training set (annotated or distant) shares the same relation [code/evaluation.py:115-120](). If found, `correct_in_train_annotated` or `correct_in_train_distant` is incremented [code/evaluation.py:122-125]().

### Formulae
The script calculates Precision ($P$), Recall ($R$), and F1-score ($F1$) for four categories:

| Metric | Precision Calculation | Recall Calculation |
| :--- | :--- | :--- |
| **RE** | `correct_re / len(submission_answer)` [code/evaluation.py:127]() | `correct_re / tot_relations` [code/evaluation.py:128]() |
| **Evidence** | `correct_evidence / pred_evi` [code/evaluation.py:134]() | `correct_evidence / tot_evidences` [code/evaluation.py:135]() |
| **Ignore Annotated** | `(correct_re - correct_in_train_annotated) / (len(submission_answer) - correct_in_train_annotated)` [code/evaluation.py:141]() | Same as RE Recall [code/evaluation.py:147]() |
| **Ignore Distant** | `(correct_re - correct_in_train_distant) / (len(submission_answer) - correct_in_train_distant)` [code/evaluation.py:142]() | Same as RE Recall [code/evaluation.py:152]() |

**Logic for Ignore-Train F1**
```mermaid
graph TD
    subgraph "Code Entity: submission_loop"
        PRED["Prediction x"]
        MATCH{"x in std?"}
        CHECK_TRAIN{"Check vertexSet mentions in fact_in_train"}
        INC_RE["correct_re += 1"]
        INC_IGN["correct_in_train_annotated += 1"]
    end

    PRED --> MATCH
    MATCH -- "Yes" --> INC_RE
    INC_RE --> CHECK_TRAIN
    CHECK_TRAIN -- "Found in Train" --> INC_IGN
    
    subgraph "Metric Formulae"
        F1["RE_F1"]
        F1_IGN["RE_ignore_annotated_F1"]
    end

    INC_RE --> F1
    INC_IGN --> F1_IGN
```
Sources: [code/evaluation.py:127-152]()

---

## Output Metrics

The script outputs four primary metrics to the console and `scores.txt` [code/evaluation.py:156-165]():

1.  **RE_F1**: Standard F1 for relation extraction.
2.  **Evi_F1**: F1 for evidence sentence identification.
3.  **RE_ignore_annotated_F1**: RE F1 excluding relations that appeared in the human-annotated training set.
4.  **RE_ignore_distant_F1**: RE F1 excluding relations that appeared in the distantly supervised training set.

Sources: [code/evaluation.py:156-165]()

---

# Page: Metrics and Codalab Submission

# Metrics and Codalab Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/config/Config.py](code/config/Config.py)
- [code/evaluation.py](code/evaluation.py)

</details>



This page details the evaluation methodology for the DocRED dataset, including the mathematical definitions of metrics, the implementation of "ignore" metrics to measure generalization, and the procedure for submitting results to the Codalab competition.

## Evaluation Metrics

DocRED evaluation focuses on two primary tasks: **Relation Extraction (RE)** and **Evidence Extraction**. Both tasks are evaluated using Precision, Recall, and F1-score. Additionally, Area Under the Curve (AUC) is used to measure the model's ranking performance across different thresholds.

### Relation Extraction (RE) Metrics
RE performance is calculated based on the retrieval of triples $(h, r, t)$ where $h$ is the head entity index, $r$ is the relation ID, and $t$ is the tail entity index.

| Metric | Code Implementation | Description |
| :--- | :--- | :--- |
| **Precision** | `re_p` [code/evaluation.py:127]() | Ratio of correctly predicted triples to total predicted triples. |
| **Recall** | `re_r` [code/evaluation.py:128]() | Ratio of correctly predicted triples to total ground truth triples. |
| **F1-Score** | `re_f1` [code/evaluation.py:132]() | Harmonic mean of Precision and Recall. |
| **AUC** | `sklearn.metrics.precision_recall_curve` | Measures the area under the Precision-Recall curve by varying the classification threshold $\theta$. |

### Evidence Extraction Metrics
Evidence extraction measures the model's ability to identify the specific sentences in a document that support a predicted relation.

*   **Evidence Precision (`evi_p`)**: Correct evidence sentences divided by total predicted evidence sentences [code/evaluation.py:134]().
*   **Evidence Recall (`evi_r`)**: Correct evidence sentences divided by total ground truth evidence sentences [code/evaluation.py:135]().
*   **Evidence F1 (`evi_f1`)**: Harmonic mean of the above [code/evaluation.py:139]().

**Sources:** [code/evaluation.py:127-139](), [code/config/Config.py:12]()

---

## Ignore Metrics and Generalization

A significant portion of the DocRED development and test sets contains relation facts that also appear in the training sets (either human-annotated or distantly supervised). To measure a model's ability to extract **new** knowledge rather than simply memorizing training facts, the system calculates "Ignore" metrics.

### Implementation Logic
The `evaluation.py` script identifies "overlapping" facts by comparing triples in the evaluation set against a cached set of facts from the training data [code/evaluation.py:45-46]().

1.  **Fact Generation**: `gen_train_facts` extracts all `(n1['name'], n2['name'], rel)` tuples from the training JSON files [code/evaluation.py:7-30]().
2.  **Filtering**: During evaluation, if a correctly predicted triple exists in the training set, it is flagged as `in_train_annotated` or `in_train_distant` [code/evaluation.py:114-125]().
3.  **Adjusted Precision**: The precision is recalculated by subtracting these overlapping correct predictions from both the numerator and denominator [code/evaluation.py:141-142]().

### Data Flow for Metric Calculation
The following diagram illustrates how the `evaluation.py` script processes ground truth and predictions to produce the final scores.

**Evaluation Logic and Metric Flow**
```mermaid
graph TD
    subgraph "Input Space"
        REF["ref/dev_test.json (Truth)"]
        RES["res/result.json (Predictions)"]
        TRAIN_A["train_annotated.json"]
        TRAIN_D["train_distant.json"]
    end

    subgraph "Code Entity Space: evaluation.py"
        GT_LOAD["std dictionary"]
        PRED_LOAD["submission_answer list"]
        GEN_FACTS["gen_train_facts()"]
        
        MATCH["Match Loop"]
        
        CALC_RE["Calculate RE_F1"]
        CALC_IGN["Calculate RE_ignore_F1"]
    end

    REF --> GT_LOAD
    RES --> PRED_LOAD
    TRAIN_A --> GEN_FACTS
    TRAIN_D --> GEN_FACTS
    
    GT_LOAD --> MATCH
    PRED_LOAD --> MATCH
    GEN_FACTS --> MATCH
    
    MATCH --> CALC_RE
    MATCH --> CALC_IGN
    
    CALC_RE --> OUT["scores.txt"]
    CALC_IGN --> OUT
```
**Sources:** [code/evaluation.py:7-168]()

---

## Codalab Submission Workflow

The DocRED competition is hosted on Codalab. Because the test set labels are hidden, users must submit a formatted `result.json` file for evaluation.

### Result Format
The submission file must be a JSON list of dictionaries. Each dictionary represents a predicted relation and its supporting evidence.

| Field | Type | Description |
| :--- | :--- | :--- |
| `title` | string | The unique title of the Wikipedia document. |
| `h_idx` | int | Index of the head entity in the `vertexSet`. |
| `t_idx` | int | Index of the tail entity in the `vertexSet`. |
| `r` | string | The relation ID (e.g., "P17"). |
| `evidence` | list[int] | Indices of sentences serving as evidence (optional for RE-only). |

### Submission Procedure
1.  **Inference**: Run `test.py` or `test_sp.py` with the `--test_prefix` set to `test` [code/config/Config.py:163]().
2.  **Thresholding**: Ensure the model uses the optimal $\theta$ (input via `--input_theta`) to filter predictions.
3.  **Packaging**:
    *   Create a folder named `res`.
    *   Save the output as `res/result.json`.
    *   Zip the `res` folder: `zip -r submission.zip res`.
4.  **Upload**: Submit `submission.zip` to the [DocRED Codalab Competition](https://competitions.codalab.org/competitions/20717).

### Prediction Generation Flow
The following diagram maps the internal model output to the format required for Codalab.

**From Tensors to result.json**
```mermaid
graph LR
    subgraph "Natural Language Space"
        DOC["Wikipedia Document"]
        REL["Extracted Relation"]
    end

    subgraph "Code Entity Space"
        MODEL["Model Forward Pass"]
        THETA["input_theta (Threshold)"]
        TEST_FUNC["testall() in test.py"]
        OUT_FILE["result.json"]
    end

    DOC --> MODEL
    MODEL --> TEST_FUNC
    THETA --> TEST_FUNC
    TEST_FUNC --> REL
    TEST_FUNC --> OUT_FILE
```
**Sources:** [README.md:11](), [code/evaluation.py:77-85](), [code/config/Config.py:163-170]()

---

## Summary of Metric Implementation
The `evaluation.py` script serves as the source of truth for all performance measurements.

| Function/Variable | Purpose | File Reference |
| :--- | :--- | :--- |
| `gen_train_facts` | Caches training triples to calculate "ignore" metrics. | [code/evaluation.py:7]() |
| `std` | Dictionary mapping `(title, r, h_idx, t_idx)` to evidence sets. | [code/evaluation.py:54]() |
| `submission_answer` | Cleaned and deduplicated list of model predictions. | [code/evaluation.py:80]() |
| `correct_re` | Counter for true positive relation extractions. | [code/evaluation.py:87]() |
| `re_f1_ignore_train` | F1 score excluding facts seen in distant supervision. | [code/evaluation.py:152]() |

**Sources:** [code/evaluation.py:7-168]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/config/Config.py](code/config/Config.py)
- [code/config/EviConfig.py](code/config/EviConfig.py)
- [code/evaluation.py](code/evaluation.py)
- [code/gen_data.py](code/gen_data.py)
- [code/models/BiLSTM.py](code/models/BiLSTM.py)
- [code/models/ContextAware.py](code/models/ContextAware.py)
- [code/models/LSTM_SP.py](code/models/LSTM_SP.py)
- [data/README.md](data/README.md)

</details>



This page provides technical definitions for codebase-specific terms, abbreviations, and domain concepts used in the DocRED repository. It serves as a reference for engineers to understand the data structures and implementation details of the document-level relation extraction and evidence extraction pipelines.

## Data Structure Terms

### vertexSet
A `vertexSet` is the core representation of entities within a document. Unlike sentence-level RE, where an entity is a single span, DocRED groups all mentions of the same entity across the entire document into a single vertex [data/README.md:16-25]().

| Attribute | Description | Code Pointer |
| :--- | :--- | :--- |
| `name` | The text string of the mention. | [data/README.md:18]() |
| `sent_id` | The 0-indexed ID of the sentence containing the mention. | [data/README.md:19]() |
| `pos` | The start and end offsets of the mention. | [data/README.md:20]() |
| `type` | The Named Entity Recognition (NER) category. | [data/README.md:21]() |

### labels
The `labels` field contains the ground-truth relation triples and their supporting evidence.
*   **h**: The index of the head entity in the `vertexSet` [data/README.md:28]().
*   **t**: The index of the tail entity in the `vertexSet` [data/README.md:29]().
*   **r**: The relation ID (e.g., P17) [data/README.md:30]().
*   **evidence**: A list of sentence indices that justify the relation [data/README.md:31]().

### na_triple
"Not Applicable" triples. These are entity pairs `(j, k)` within a document that do not have any annotated relation in the `labels` set [code/gen_data.py:102-109](). During training, these are used as negative samples.

**Sources:** [data/README.md:8-35](), [code/gen_data.py:58-112]()

---

## Model Architecture Components

### Mapping Tensors (`h_mapping`, `t_mapping`)
These tensors are used to aggregate word-level hidden states into entity-level representations. Since an entity can have multiple mentions, the mapping acts as a selection matrix.

*   **h_mapping**: A tensor of shape `(batch_size, limit, max_length)` used to extract the hidden states of head entities [code/config/Config.py:192]().
*   **t_mapping**: A similar tensor for tail entities [code/config/Config.py:193]().
*   **Implementation**: The models perform a matrix multiplication between the mapping and the `context_output` (RNN hidden states) to obtain the entity representation [code/models/BiLSTM.py:77-78]().

### Supporting Proof (SP) Extraction
The task of identifying which sentences in a document provide evidence for a relation.
*   **sent_h_mapping / sent_t_mapping**: Specialized mappings used in `LSTM_SP` that aggregate entity mentions specifically within the context of individual sentences [code/config/EviConfig.py:222-223]().
*   **relation_embed**: In `LSTM_SP`, the relation itself is treated as an input feature via an embedding layer [code/models/LSTM_SP.py:40]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how raw text entities and relations are transformed into the tensor representations used by the `BiLSTM` and `ContextAware` models.

**Entity Representation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Document Text"]
        B["Entity Mentions (vertexSet)"]
    end

    subgraph "Code Entity Space"
        C["word_emb (nn.Embedding)"]
        D["ner_emb (nn.Embedding)"]
        E["entity_embed (nn.Embedding)"]
        F["EncoderLSTM (rnn)"]
        G["h_mapping (Tensor)"]
        H["t_mapping (Tensor)"]
        I["predict_re (Bilinear)"]
    end

    A --> C
    B --> D
    B --> E
    C & D & E --> F
    F --> G
    F --> H
    G & H --> I
```
**Sources:** [code/models/BiLSTM.py:14-88](), [code/config/Config.py:190-205]()

---

## Preprocessing & Evaluation Concepts

### Distance Indexing (`dis2idx`)
DocRED models use relative distance between entities as a feature. The `dis2idx` array maps raw token distances into buckets to reduce sparsity.
*   Distances are bucketed into 10 categories (e.g., 1, 2, 4, 8, 16...) [code/config/Config.py:82-91]().
*   These indices are then passed to a `dis_embed` layer [code/models/BiLSTM.py:53]().

### Ignore Metrics
Due to the overlap between the training set and dev/test sets in DocRED (entities appearing in both), evaluation provides "ignore" metrics to measure true generalization.
*   **RE_ignore_annotated_F1**: F1 score calculated by excluding facts already present in the human-annotated training set [code/evaluation.py:158]().
*   **RE_ignore_distant_F1**: F1 score calculated by excluding facts present in the distantly supervised training set [code/evaluation.py:159]().

**Evidence Extraction Logic**
```mermaid
graph LR
    subgraph "Input Data"
        J["relation_label"]
        K["sent_h_mapping"]
        L["sent_t_mapping"]
    end

    subgraph "LSTM_SP Model"
        M["relation_embed"]
        N["EncoderLSTM"]
        O["linear_re"]
        P["predict_sent (Scalar Score)"]
    end

    J --> M
    K & L --> N
    N & M --> O
    O --> P
```
**Sources:** [code/models/LSTM_SP.py:14-69](), [code/evaluation.py:141-165]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Definition |
| :--- | :--- | :--- |
| **RE** | Relation Extraction | The task of identifying semantic relations between entity pairs. |
| **Evi** | Evidence | Sentences that support the existence of a relation. |
| **NA** | Not Applicable | A pair of entities with no defined relation [code/config/Config.py:44](). |
| **coref** | Coreference | The resolution of different mentions to the same entity [code/config/Config.py:56](). |
| **AUC** | Area Under Curve | Metric used to evaluate the Precision-Recall trade-off [code/config/Config.py:277](). |
| **BCE** | Binary Cross Entropy | The loss function used for multi-label relation classification [code/config/Config.py:255](). |

**Sources:** [code/config/Config.py:44-277](), [code/evaluation.py:156-165]()