<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tapas · page 6 Specialized Systems · fetched 2026-11-24 -->

# Specialized Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DENSE_TABLE_RETRIEVER.md](DENSE_TABLE_RETRIEVER.md)
- [MATE.md](MATE.md)
- [tapas/experiments/table_retriever_experiment.py](tapas/experiments/table_retriever_experiment.py)
- [tapas/utils/task_utils.py](tapas/utils/task_utils.py)

</details>



This document provides an overview of specialized systems built on top of the core TAPAS framework. These systems extend the base TAPAS architecture to address specific challenges in table understanding and retrieval. For information about the core TAPAS model architecture, see [Core Architecture](#2) and [TAPAS Model Design](#2.1).

## Table of Specialized Systems

| System | Purpose | Key Features |
|--------|---------|-------------|
| Dense Table Retriever | Finding relevant tables from a large corpus | Dual encoder architecture, embedding tables and questions in same space |
| MATE | Efficient table attention mechanism | Specialized row/column attention heads for improved efficiency |
| DoT | Double Transformer architecture | Efficient table processing with separate transformers |

## Dense Table Retriever

The Dense Table Retriever is a system designed for open-domain question answering over tables. It enables efficient retrieval of relevant tables from a large corpus given a natural language query.

### Architecture and Components

```mermaid
flowchart TD
    subgraph "Dense Table Retriever System"
        direction TB
        Question["Question Encoder"] --> SharedProj["Shared Projection Layer"]
        Table["Table Encoder"] --> SharedProj
        SharedProj --> TableEmbeddings["Table Embeddings"]
        SharedProj --> QuestionEmbeddings["Question Embeddings"]
        QuestionEmbeddings --> Similarity["Similarity Computation"]
        TableEmbeddings --> Similarity
        Similarity --> Ranking["Table Ranking"]
        Ranking --> Reader["Reader Model"]
        Reader --> Answer["Final Answer"]
    end

    subgraph "Training Components"
        direction TB
        PositiveExamples["Positive Examples\n(Q+Relevant Table)"]
        NegativeExamples["Negative Examples\n(Q+Irrelevant Tables)"]
        HardNegatives["Hard Negative Mining"]
    end

    PositiveExamples --> Question
    PositiveExamples --> Table
    NegativeExamples --> Question
    NegativeExamples --> Table
    HardNegatives --> NegativeExamples
```

Sources: [DENSE_TABLE_RETRIEVER.md:5-15](), [DENSE_TABLE_RETRIEVER.md:23-28](), [DENSE_TABLE_RETRIEVER.md:75-89]()

The Dense Table Retriever consists of two main components:

1. **Retrieval Model**: A dual encoder that embeds questions and tables into the same vector space, allowing similarity-based retrieval.
2. **Reader Model**: Takes a question and retrieved tables and extracts the final answer.

The retrieval model uses a TAPAS-based architecture with:
- Separate encoders for questions and tables
- Optional projection layer to reduce embedding dimensions
- Support for different model sizes (TINY, SMALL, MEDIUM, LARGE)
- Hard negative mining capabilities

### Available Pretrained Models

The system provides several pretrained models that vary in:

| Size | Finetuned | Hard Negatives | Down Projection | Performance (Recall@1) |
|------|-----------|---------------|-----------------|------------------------|
| LARGE | Yes (NQ) | Yes | 256 | 44.2% |
| MEDIUM | Yes (NQ) | Yes | 256 | 44.9% |
| SMALL | Yes (NQ) | Yes | 256 | 41.8% |
| TINY | Yes (NQ) | Yes | 256 | 22.2% |

Sources: [DENSE_TABLE_RETRIEVER.md:7-21]()

### Retrieval Flow

The retrieval process follows these steps:

```mermaid
flowchart LR
    Pretrain["1. Pre-train Model"] --> Finetune["2. Fine-tune Model"]
    Finetune --> Select["3. Select Best Checkpoint"]
    Select --> Global["4. Produce Global Predictions"]
    Global --> Metrics["5. Generate Retrieval Metrics"]
    Metrics --> Reader["6. Train Reader Model"]
```

Sources: [DENSE_TABLE_RETRIEVER.md:75-89](), [DENSE_TABLE_RETRIEVER.md:90-135]()

The system supports Natural Questions (NQ) dataset where answers are part of tables, and includes utilities for preprocessing this data using the code in [tapas/scripts/preprocess_nq.py]().

Sources: [DENSE_TABLE_RETRIEVER.md:30-73](), [tapas/utils/task_utils.py:61-67]()

## MATE: Multi-view Attention for Table Transformer Efficiency

MATE (Multi-view Attention for Table Transformer Efficiency) is a specialized attention mechanism designed to make table transformers more efficient.

### Key Concept

```mermaid
flowchart TD
    subgraph "MATE Attention System"
        direction TB
        Input["Table Input"] --> TokenEmbed["Token Embeddings"]
        TokenEmbed --> RowHeads["Row Attention Heads"]
        TokenEmbed --> ColHeads["Column Attention Heads"]
        RowHeads --> Combined["Combined Representations"]
        ColHeads --> Combined
        Combined --> Output["Output Representations"]
    end

    subgraph "Attention Patterns"
        direction TB
        Traditional["Traditional Full Attention\n(Quadratic Complexity)"]
        RowAttention["Row Attention\n(Only tokens in same row)"]
        ColAttention["Column Attention\n(Only tokens in same column)"]
    end

    Traditional -.-> TokenEmbed
    RowAttention --> RowHeads
    ColAttention --> ColHeads
```

Sources: [MATE.md:6-13]()

MATE is based on the intuition that attention across tokens in different columns and rows is often unnecessary. It introduces two specialized types of attention heads:

1. **Column Heads**: Only attend to tokens within the same column
2. **Row Heads**: Only attend to tokens within the same row

This specialization reduces computational complexity while maintaining model effectiveness for table understanding tasks.

### Efficient Implementation

MATE can be implemented efficiently by:
- Sorting input tokens by column or row order (depending on head type)
- Bucketing the input
- Restricting attention to adjacent buckets

This approach adapts ideas from the Reformer architecture to achieve approximately linear complexity.

### Configuration Options

MATE can be configured through several flags in the TAPAS codebase:

| Configuration Flag | Purpose | Options |
|--------------------|---------|---------|
| `restrict_attention_mode` | Sets attention pattern | `same_column_or_row`, `headwise_same_column_or_row`, `headwise_efficient` |
| `restrict_attention_bucket_size` | Size of buckets for sparse attention | Integer value |
| `restrict_attention_header_size` | Size of section that attends to everything | Integer value |
| `restrict_attention_row_heads_ratio` | Proportion of row vs. column heads | Float (default 0.5) |

Sources: [MATE.md:20-37]()

## DoT: Double Transformer

DoT (Double Transformer) is a specialized variant of TAPAS that uses two separate transformer networks to process table inputs more efficiently.

```mermaid
flowchart TD
    subgraph "DoT System Architecture"
        direction TB
        Input["Table + Question Input"] --> Split["Split Processing"]
        Split --> StructureEncoder["Structure Transformer\n(Handles table structure)"]
        Split --> ContentEncoder["Content Transformer\n(Handles cell content)"]
        StructureEncoder --> Fusion["Feature Fusion Layer"]
        ContentEncoder --> Fusion
        Fusion --> TaskSpecific["Task-Specific Layers\n(Selection/Aggregation)"]
        TaskSpecific --> Output["Final Output"]
    end
```

The Double Transformer architecture divides the processing of tables into two separate paths:
1. **Structure Transformer**: Focuses on understanding the table structure, headers, and relationships
2. **Content Transformer**: Processes the actual content of cells and their relevance to the query

This separation allows for more efficient processing of large tables by specializing different parts of the model for different aspects of table understanding.

## Integration with TAPAS Framework

The specialized systems integrate with the core TAPAS framework as shown below:

```mermaid
flowchart TD
    subgraph "TAPAS Core"
        TapasModel["TAPAS Model"] --> TaskExecution["Task Execution System"]
        DataProcessing["Data Processing Utilities"] --> TaskExecution
    end
    
    subgraph "Specialized Systems"
        TableRetriever["Dense Table Retriever\n(table_retriever_experiment.py)"]
        MATE["MATE Attention\n(Multi-view Attention)"]
        DoT["DoT\n(Double Transformer)"]
    end
    
    TableRetriever --> TaskExecution
    MATE --> TapasModel
    DoT --> TapasModel
    
    subgraph "Applications"
        QA["Table Question Answering"]
        Retrieval["Open Domain Table Retrieval"]
        Fact["Table Fact Verification"]
    end
    
    TaskExecution --> QA
    TableRetriever --> Retrieval
    TaskExecution --> Fact
```

Sources: [tapas/experiments/table_retriever_experiment.py:15-16](), [MATE.md:1-2]()

## Using Specialized Systems

Each specialized system can be used through specific experiment scripts and configuration options in the TAPAS codebase:

- **Dense Table Retriever**: Use [tapas/experiments/table_retriever_experiment.py]() with appropriate flags for training and inference
- **MATE**: Configure through attention mode flags in the main TAPAS classifier experiment script
- **DoT**: Use the appropriate model configuration flags

### Example: Dense Table Retriever Execution

For the Dense Table Retriever, the execution flow involves:

1. Creating retrieval data:
```
python3 tapas/retrieval/create_retrieval_data_main.py
```

2. Training the dual encoder model:
```
python3 tapas/experiments/table_retriever_experiment.py --do_train
```

3. Generating embeddings for tables and queries:
```
python3 tapas/experiments/table_retriever_experiment.py --do_predict
```

4. Evaluating retrieval performance:
```
python tapas/scripts/eval_table_retriever.py
```

Sources: [DENSE_TABLE_RETRIEVER.md:100-112](), [DENSE_TABLE_RETRIEVER.md:118-133](), [DENSE_TABLE_RETRIEVER.md:157-163](), [DENSE_TABLE_RETRIEVER.md:190-205]()

These specialized systems extend the capabilities of the core TAPAS model to address specific challenges in table understanding, retrieval, and processing efficiency.

---

