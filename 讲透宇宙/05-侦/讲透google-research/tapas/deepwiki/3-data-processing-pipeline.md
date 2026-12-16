<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tapas · page 3 Data Processing Pipeline · fetched 2026-11-24 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MATE.md](MATE.md)
- [tapas/utils/task_utils.py](tapas/utils/task_utils.py)
- [tapas/utils/tf_example_utils.py](tapas/utils/tf_example_utils.py)

</details>



This document details the data processing pipeline for TAPAS, explaining how raw table and question data is transformed into model-ready TensorFlow examples. For information about model architecture, see [Core Architecture](#2), and for task execution details, see [Task Execution System](#4).

## Overview

The TAPAS data processing pipeline transforms raw tables and questions into a structured format suitable for training and inference. This pipeline is critical as it prepares the data with all necessary features for the TAPAS model to understand table structures and answer questions.

```mermaid
flowchart LR
    Raw["Raw Data\n(Tables & Questions)"] --> TaskUtils["task_utils.py\nConversion to Interactions"]
    TaskUtils --> Interactions["Interaction Protos"]
    Interactions --> TFExampleUtils["tf_example_utils.py\nConversion to TF Examples"]
    TFExampleUtils --> TFExamples["TensorFlow Examples"]
    TFExamples --> TableDataset["table_dataset.py\nModel Input Pipeline"]
    
    classDef highlight fill:#f9f,stroke:#333,stroke-width:1px
    class TFExampleUtils,TaskUtils highlight
```

Sources: [tapas/utils/tf_example_utils.py:15-25](), [tapas/utils/task_utils.py:15-20]()

## Pipeline Components

### 1. Task Utilities: Converting Raw Data to Interactions

The first step involves using task-specific utilities to convert raw data into interaction protocol buffers.

```mermaid
flowchart TD
    subgraph "Task-Specific Conversion"
        Raw["Raw Dataset Files"] --> TaskUtils
        
        TaskUtils --> |"SQA"| SQAConvert["sqa_utils.create_interactions()"]
        TaskUtils --> |"WTQ"| WTQConvert["wtq_utils.convert()"]
        TaskUtils --> |"WikiSQL"| WikiSQLConvert["wikisql_utils.convert()"]
        TaskUtils --> |"TabFact"| TabFactConvert["tabfact_utils.convert()"]
        
        SQAConvert --> InteractionProtos
        WTQConvert --> InteractionProtos
        WikiSQLConvert --> InteractionProtos
        TabFactConvert --> InteractionProtos
        
        InteractionProtos["Interaction Protocol Buffers"]
    end
    
    InteractionProtos --> TFRecord["TFRecord Files"]
```

Sources: [tapas/utils/task_utils.py:136-194]()

The `create_interactions` function in `task_utils.py` is the entry point for converting task-specific data formats. It handles different tasks by calling appropriate converters:

- For SQA: Uses direct TSV processing
- For WTQ: Calls `wtq_utils.convert()` to create TSV files first
- For WikiSQL: Uses `wikisql_utils.convert()`
- For TabFact: Uses `tabfact_utils.convert()`

The output is a collection of Interaction protocol buffer objects, which are then serialized to TFRecord files.

### 2. TF Example Conversion: Interactions to TensorFlow Examples

The next step transforms these interaction protos into TensorFlow examples suitable for model training.

```mermaid
classDiagram
    class ToTensorflowExampleBase {
        +_tokenizer: TapasTokenizer
        +_max_seq_length: int
        +_max_column_id: int
        +_max_row_id: int
        +_tokenize_table()
        +_serialize()
        +_to_features()
    }
    
    class ToPretrainingTensorflowExample {
        +_masked_lm_prob: float
        +convert()
        +_create_masked_lm_predictions()
    }
    
    class ToTrimmedTensorflowExample {
        +_cell_trim_length: int
        +_get_max_num_tokens()
    }
    
    class ToClassifierTensorflowExample {
        +_add_aggregation_candidates: bool
        +convert()
    }
    
    ToTensorflowExampleBase <|-- ToPretrainingTensorflowExample
    ToTensorflowExampleBase <|-- ToTrimmedTensorflowExample
    ToTrimmedTensorflowExample <|-- ToClassifierTensorflowExample
    
    class TapasTokenizer {
        +tokenize()
        +convert_tokens_to_ids()
    }
    
    ToTensorflowExampleBase --> TapasTokenizer : uses
```

Sources: [tapas/utils/tf_example_utils.py:423-445](), [tapas/utils/tf_example_utils.py:451-830](), [tapas/utils/tf_example_utils.py:833-1121](), [tapas/utils/tf_example_utils.py:1124-1216](), [tapas/utils/tf_example_utils.py:1217-1403]()

The conversion of interactions to TensorFlow examples is handled by the `tf_example_utils.py` module, which contains several specialized converter classes:

- `ToTensorflowExampleBase`: Base class providing common functionality
- `ToPretrainingTensorflowExample`: Used for pretraining data (includes masked language modeling)
- `ToTrimmedTensorflowExample`: Handles sequences that need to be trimmed to fit length constraints
- `ToClassifierTensorflowExample`: Used for fine-tuning data on classification tasks

### 3. Key Data Processing Steps

The data processing involves several key transformation steps:

```mermaid
flowchart TD
    subgraph "Data Processing Steps"
        direction TB
        Input["1. Input Text & Table"] --> Tokenize["2. Tokenize Question & Table"]
        Tokenize --> Serialize["3. Serialize with Special Tokens"]
        Serialize --> BuildFeatures["4. Build TF Feature Dictionary"]
        BuildFeatures --> AddNumeric["5. Add Numeric Features"]
        
        subgraph "Numeric Features"
            direction TB
            NumericRelation["Numeric Relations"]
            ColumnRanks["Column Ranks"]
            NumericValues["Cell Numeric Values"]
            NumericScale["Value Scaling"]
        end
        
        AddNumeric --> TFExample["6. Create TF Example"]
    end
```

Sources: [tapas/utils/tf_example_utils.py:461-496](), [tapas/utils/tf_example_utils.py:548-570](), [tapas/utils/tf_example_utils.py:781-829]()

The key steps include:

1. **Tokenization**: Tables and questions are tokenized using the `TapasTokenizer`, which wraps a BERT tokenizer with table-specific handling.

2. **Serialization**: The tokens are serialized with special tokens like `[CLS]` and `[SEP]`, and augmented with segment IDs, column IDs, and row IDs to maintain table structure.

3. **Feature Building**: A dictionary of TensorFlow features is constructed, including:
   - `input_ids`: Token IDs
   - `input_mask`: Mask for padding
   - `segment_ids`: Text vs. table segment indicators
   - `column_ids`: Column position indicators
   - `row_ids`: Row position indicators

4. **Numeric Feature Addition**: Several specialized numeric features are added:
   - Column ranks: Ordinal position in sorted columns
   - Numeric relations: Relationships between question and table values
   - Numeric values: Actual float values for computation
   - Value scaling: Weights for tokens based on word length

## Task-Specific Processing

TAPAS supports multiple table reasoning tasks, each with specific data handling requirements.

```mermaid
flowchart TD
    subgraph "Task-Specific Processing"
        Task{Task Type} --> |"SQA"| SQA["Sequential QA\nMulti-turn Interactions"]
        Task --> |"WTQ"| WTQ["WikiTableQuestions\nSingle Factual Questions"]
        Task --> |"WikiSQL"| WikiSQL["SQL-like Questions"]
        Task --> |"TabFact"| TabFact["Table Fact Verification"]
        
        SQA --> |"Supervision Mode"| SQAMode["NONE\nPreserve All Examples"]
        WTQ --> |"Supervision Mode"| WTQMode["REMOVE_ALL_STRICT\nRemove Ambiguous Examples"]
        WikiSQL --> |"Supervision Mode"| WikiSQLMode["REMOVE_ALL\nHandle Weak Supervision"]
        
        subgraph "Common Processing"
            CreateInteractions["Create Interactions"]
            ConvertTF["Convert to TF Examples"]
        end
        
        SQAMode --> CreateInteractions
        WTQMode --> CreateInteractions
        WikiSQLMode --> CreateInteractions
        TabFact --> CreateInteractions
        
        CreateInteractions --> ConvertTF
    end
```

Sources: [tapas/utils/task_utils.py:106-133](), [tapas/utils/task_utils.py:136-194]()

Different tasks require specific supervision modes:

- **SQA**: Uses `NONE` supervision mode, preserving all examples
- **WTQ**: Uses `REMOVE_ALL_STRICT` for training to remove ambiguous examples (where answers appear in multiple cells)
- **WikiSQL**: Uses `REMOVE_ALL` for training with weak supervision
- **TabFact**: Uses direct conversion to interactions without special supervision

## Table Representation

Tables are represented in a way that preserves their structure while making them compatible with the BERT-based architecture.

```mermaid
flowchart TD
    subgraph "Table Representation in TAPAS"
        Table["HTML/CSV Table"] --> TokenizedTable["Tokenized Table"]
        
        subgraph "TokenizedTable Structure"
            direction TB
            Rows["rows: List[List[List[Token]]]"]
            SelectedTokens["selected_tokens: List[TokenCoordinates]"]
        end
        
        TokenizedTable --> Serialized["Serialized Example"]
        
        subgraph "Token Metadata"
            direction TB
            Tokens["tokens: List[Token]"]
            SegmentIds["segment_ids: List[int]"]
            ColumnIds["column_ids: List[int]"]
            RowIds["row_ids: List[int]"]
        end
        
        Serialized --> TFFeatures["TF Features"]
    end
```

Sources: [tapas/utils/tf_example_utils.py:51-85](), [tapas/utils/tf_example_utils.py:461-496]()

The table representation includes:

1. **Tokenized Table**: Represented as a `TokenizedTable` structure with:
   - `rows`: A 3D list of tokens, organized by [row][column][token]
   - `selected_tokens`: List of token coordinates (row, column, token indices)

2. **Serialized Example**: Contains tokens with their metadata:
   - Original tokens
   - Segment IDs (0 for question, 1 for table)
   - Column IDs (position + 1, with 0 for question tokens)
   - Row IDs (position, with 0 for question tokens)

3. **Special Handling**: Column headers are optionally stripped, cells are trimmed to fit sequence length limits, and numeric values receive special processing for comparison operations.

## Numeric Value Processing

TAPAS has specialized handling for numeric values to support operations like comparison, aggregation, and ranking.

```mermaid
flowchart LR
    subgraph "Numeric Feature Processing"
        direction TB
        
        Cell["Table Cell"] --> |"Has numeric_value"| Extract["Extract Float Value"]
        
        Extract --> |"For each numeric column"| NumericFeatures
        
        subgraph "NumericFeatures"
            ColumnRanks["Column Ranks\n(Ordinal position)"]
            InvColumnRanks["Inverse Column Ranks\n(Reverse order)"]
            NumericRelations["Numeric Relations\n(EQ, LT, GT, etc.)"]
            NumericValues["Cell Numeric Values\n(Float values)"]
            NumericScale["Value Scaling\n(For multi-token values)"]
        end
        
        Question["Question Numeric Values"] --> Comparison["Compare with Table Values"]
        Comparison --> NumericRelations
    end
```

Sources: [tapas/utils/tf_example_utils.py:608-647](), [tapas/utils/tf_example_utils.py:672-719](), [tapas/utils/tf_example_utils.py:721-764]()

The numeric processing includes:

1. **Column Ranks**: For sortable numeric columns, adds rank information (position in sorted order)
2. **Numeric Relations**: Compares question values with table values to establish relationships (equal, less than, greater than)
3. **Value Representation**: Stores the actual float values for computation during inference
4. **Value Scaling**: Handles multi-token numeric values by scaling their importance

## Answer Annotation

For training data, answers need to be marked in the table:

```mermaid
flowchart TD
    subgraph "Answer Annotation Process"
        Question["Question with Answer"] --> |"Has answer coordinates"| Direct["Direct Annotation"]
        Question --> |"Has answer text"| TextMatch["Text Matching"]
        
        Direct --> AnswerIds["answer_ids Feature\n(Binary mask over tokens)"]
        TextMatch --> AnswerIds
        
        AnswerIds --> |"For question sequences"| PrevAnswerIds["Previous Question's Answer\n(For sequential QA)"]
        
        AnswerIds --> TFExample["TF Example with\nlabel_ids Feature"]
    end
```

Sources: [tapas/utils/tf_example_utils.py:220-350](), [tapas/utils/tf_example_utils.py:1217-1403]()

Answers are annotated in two ways:

1. **Direct Annotation**: When answer coordinates (row, column) are available, they're directly mapped to token positions
2. **Text Matching**: When only answer text is available, the pipeline searches for matching text in the table
3. **Previous Answers**: For sequential QA (like SQA), previous question answers are also tracked

## Complete Pipeline Flow

The complete data flow from raw data to model-ready examples:

```mermaid
flowchart LR
    RawData["Raw Task Data\n(CSV/JSON/etc.)"] --> TaskUtils["task_utils.py\nTask-Specific Conversion"]
    TaskUtils --> Interactions["Interaction Protos\n(.tfrecord files)"]
    
    Interactions --> TFExampleUtils["tf_example_utils.py\nInteraction → TF Example"]
    
    subgraph "TF Example Conversion"
        direction TB
        TokenizeTable["Tokenize Table & Question"]
        SerializeTokens["Serialize with Special Tokens"]
        AddFeatures["Add TF Features"]
        AddAnswerIds["Add Answer IDs (if training)"]
    end
    
    TFExampleUtils --> TokenizeTable
    TokenizeTable --> SerializeTokens
    SerializeTokens --> AddFeatures
    AddFeatures --> AddAnswerIds
    
    AddAnswerIds --> TFExamples["TensorFlow Examples\n(.tfrecord files)"]
    
    TFExamples --> ModelInput["TAPAS Model Input Pipeline"]
```

Sources: [tapas/utils/tf_example_utils.py](), [tapas/utils/task_utils.py]()

## Configuration and Parameters

The pipeline is configurable through different configuration classes:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `ConversionConfig` | Base configuration | `vocab_file`, `max_seq_length`, `max_column_id`, `max_row_id` |
| `PretrainConversionConfig` | Pretraining-specific | `masked_lm_prob`, `random_seed`, `min_question_length` |
| `TrimmedConversionConfig` | For handling large tables | `cell_trim_length` |
| `ClassifierConversionConfig` | For fine-tuning | `add_aggregation_candidates`, `expand_entity_descriptions` |

Sources: [tapas/utils/tf_example_utils.py:88-153]()

## Usage Example

When implementing the data processing pipeline, the typical flow is:

1. **Initialize converter with configuration**:
```python
config = ClassifierConversionConfig(
    vocab_file="path/to/vocab.txt",
    max_seq_length=512,
    max_column_id=32,
    max_row_id=64,
    cell_trim_length=20,
    add_aggregation_candidates=True
)
converter = ToClassifierTensorflowExample(config)
```

2. **Convert interaction to TF example**:
```python
# Load interaction from file
interaction = interaction_pb2.Interaction()
with tf.io.gfile.GFile(input_path, "rb") as f:
    interaction.ParseFromString(f.read())

# Convert to TF Example
tf_example = converter.convert(interaction, index=0)
```

3. **Write to TFRecord file**:
```python
with tf.io.TFRecordWriter(output_path) as writer:
    writer.write(tf_example.SerializeToString())
```

Sources: [tapas/utils/tf_example_utils.py:1217-1403](), [tapas/utils/task_utils.py:41-55]()

## Summary

The TAPAS data processing pipeline transforms raw table and question data into structured TensorFlow examples with rich features that capture table structure and numeric properties. The pipeline is flexible enough to handle different tasks (SQA, WTQ, WikiSQL, TabFact) and includes specialized processing for numeric values to support operations like comparison and aggregation.

Key components of the pipeline are `task_utils.py` for task-specific conversions and `tf_example_utils.py` for transforming interactions into TensorFlow examples with all the necessary features for the TAPAS model.

---

