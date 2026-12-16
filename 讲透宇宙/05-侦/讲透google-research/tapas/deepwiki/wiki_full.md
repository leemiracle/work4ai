# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



TAPAS (TAble PArSing) is a transformer-based model designed for question answering and fact verification over tables. This document provides a comprehensive overview of the TAPAS system architecture, its core components, and how they interact with each other.

For installation instructions and environment setup, see [Setup and Requirements](#8). For practical examples of using TAPAS, see [Example Applications](#7).

## System Purpose

TAPAS extends BERT (Bidirectional Encoder Representations from Transformers) specifically for understanding tabular data. The system enables several key capabilities:

- Question answering over tables (SQA, WTQ, WikiSQL)
- Fact verification over tables (TabFact)
- Table retrieval for open-domain question answering

The model can perform operations such as cell selection, aggregation operations (COUNT, SUM, AVERAGE), and fact verification through a specialized architecture built on top of BERT.

Sources: [README.md:1-4]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "Core Components"
        TAPASModel["TAPAS Model"] --> CellSelection["Cell Selection Module"]
        TAPASModel --> Aggregation["Aggregation Module"]
        TAPASModel --> Classification["Classification Module"]
    end
    
    subgraph "Data Pipeline"
        RawData["Raw Data\n(Tables & Questions)"] --> TaskUtils["task_utils.py\nData Conversion"]
        TaskUtils --> TFExampleUtils["tf_example_utils.py"]
        TFExampleUtils --> TableDataset["table_dataset.py"]
    end
    
    subgraph "Task Execution"
        RunTaskMain["run_task_main.py"] --> CreateData["Create TF Examples"]
        RunTaskMain --> TrainModel["Train Model"]
        RunTaskMain --> Predict["Predict & Evaluate"]
    end
    
    TableDataset --> TAPASModel
    TAPASModel --> Predict
```

The TAPAS architecture consists of three main components:
1. **Core Model**: The TAPAS model extends BERT with table-specific features
2. **Data Pipeline**: Transforms raw tabular data and questions into a format suitable for model training
3. **Task Execution System**: Orchestrates the entire workflow from data creation to training and evaluation

Sources: [README.md:61-66]()

## TAPAS Model Architecture

```mermaid
graph TD
    subgraph "TAPAS Model Components"
        BERTEncoder["BERT Encoder"] --> TokenRep["Token Representations"]
        TokenRep --> CellSelection["Cell Selection Module"]
        TokenRep --> Aggregation["Aggregation Module"]
        TokenRep --> Classification["Classification Module"]
        
        TableEmbedding["Table Embedding"] --> BERTEncoder
        TableEmbedding --> RowEmbedding["Row Position Embeddings"]
        TableEmbedding --> ColEmbedding["Column Position Embeddings"]
        TableEmbedding --> RankEmbedding["Rank Embeddings"]
    end
    
    subgraph "Input Processing"
        RawTable["Table Data"] --> Tokenization["Tokenization"]
        Question["Question Text"] --> Tokenization
        Tokenization --> TableEmbedding
    end
    
    subgraph "Output Heads"
        CellSelection --> AnswerPrediction["Answer Prediction"]
        Aggregation --> AnswerPrediction
        Classification --> AnswerPrediction
    end
```

TAPAS extends the standard BERT architecture with specialized components for understanding tabular data:

1. **Table-specific Embeddings**: 
   - Row position embeddings
   - Column position embeddings
   - Rank embeddings for numerical sorting
   - Optional position index reset per cell

2. **Specialized Output Layers**:
   - Cell selection for identifying relevant cells in the table
   - Aggregation operations (COUNT, SUM, AVERAGE) for numerical reasoning
   - Classification for tasks like TabFact

The model handles both table structures and questions in a joint representation, enabling complex reasoning over tables.

Sources: [README.md:4-4](), [README.md:51-52]()

## Data Processing Pipeline

```mermaid
flowchart LR
    RawData["Raw Tables & Questions"] --> TaskUtils["task_utils.py\nData Conversion"]
    TaskUtils --> Interactions["Interaction Protos"]
    Interactions --> TFExampleUtils["tf_example_utils.py\nTF Example Creation"]
    TFExampleUtils --> TFExamples["TF Examples"]
    TFExamples --> TableDataset["table_dataset.py\nData Loading"]
    TableDataset --> Model["TAPAS Model"]
    Model --> Predictions["Raw Predictions"]
    Predictions --> PredictionUtils["prediction_utils.py\nEvaluation"]
    PredictionUtils --> Results["Final Results"]
```

The data pipeline transforms raw tables and questions into a format suitable for the model:

1. **Raw Data Conversion**: Tables and questions are converted into interaction protos
2. **TF Example Creation**: Interactions are transformed into TensorFlow examples
3. **Data Loading**: Examples are loaded into the model during training
4. **Prediction & Evaluation**: Model outputs are processed and evaluated for different metrics

For different tasks (SQA, WTQ, WikiSQL, TabFact), the system provides specific data handling pipelines.

Sources: [README.md:358-373]()

## Task Execution System

The task execution system is primarily controlled through `run_task_main.py`, which handles different modes of operation:

| Mode | Description |
|------|-------------|
| `CREATE_DATA` | Converts raw data to TF examples for a specific task |
| `TRAIN` | Trains the model on a specific task |
| `PREDICT_AND_EVALUATE` | Generates predictions and evaluates them |
| `PREDICT` | Generates predictions only |
| `EVALUATE` | Evaluates existing predictions |

The system supports various tasks:
- **SQA**: Sequential question answering
- **WTQ**: WikiTableQuestions
- **WIKISQL**: SQL query generation
- **TABFACT**: Table fact verification

```mermaid
graph TD
    subgraph "Task Execution Flow"
        RunTaskMain["run_task_main.py"] --> Mode{{"Mode Selection"}}
        
        Mode -->|"CREATE_DATA"| CreateData["Create TF Examples"]
        Mode -->|"TRAIN"| TrainModel["Train Model"]
        Mode -->|"PREDICT_AND_EVALUATE"| PredictEval["Predict & Evaluate"]
        
        CreateData --> TaskType{{"Task Type"}}
        TaskType -->|"SQA"| SQAConvert["SQA Conversion"]
        TaskType -->|"WTQ"| WTQConvert["WTQ Conversion"]
        TaskType -->|"WIKISQL"| WikiSQLConvert["WikiSQL Conversion"]
        TaskType -->|"TABFACT"| TabFactConvert["TabFact Conversion"]
        
        TrainModel --> TAPASClassifier["TAPAS Classifier Model"]
        PredictEval --> PredictionUtils["prediction_utils.py"]
    end
```

Sources: [README.md:374-404]()

## Training Pipeline

TAPAS follows a multi-stage training approach:

1. **Pre-training**: Masked language modeling on a large corpus of tables and text
2. **Intermediate Pre-training**: Task-specific pre-training for numerical reasoning
3. **Fine-tuning**: Task-specific fine-tuning for SQA, WTQ, WikiSQL, or TabFact

The system provides flexibility in model sizes (TINY, MINI, SMALL, MEDIUM, BASE, LARGE) to accommodate different computational resources and accuracy requirements.

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        MaskLM["Masked LM Pre-training"] --> IntermediatePretrain["Intermediate Pre-training"]
        IntermediatePretrain --> TaskFinetuning["Task-specific Fine-tuning"]
        
        TaskFinetuning --> SQA["SQA"]
        TaskFinetuning --> WTQ["WTQ"]
        TaskFinetuning --> WikiSQL["WikiSQL"]
        TaskFinetuning --> TabFact["TabFact"]
    end
    
    subgraph "Optimization Components"
        AdamW["AdamWeightDecayOptimizer"] --> TaskFinetuning
        GradAccum["Gradient Accumulation"] --> TaskFinetuning
        WarmupSchedule["Learning Rate Schedule"] --> TaskFinetuning
    end
```

Sources: [README.md:278-288](), [README.md:436-443]()

## Specialized Systems

TAPAS has been extended with several specialized systems:

### Dense Table Retriever

A system for retrieving relevant tables from a large corpus for open-domain question answering. It implements dense retrieval techniques to find the most relevant tables for a given question.

### MATE: Multi-view Attention

MATE (Multi-view Attention for Table Transformer Efficiency) implements a sparse attention mechanism for efficient processing of tables, especially useful for large tables.

### DoT: Double Transformer

DoT (Double Transformer) architecture increases efficiency when working with tables by using a specialized architecture with two transformer components.

```mermaid
graph TD
    subgraph "Specialized Extensions"
        TAPAS["Core TAPAS Model"] --> DTR["Dense Table Retriever\nTable Retrieval"]
        TAPAS --> MATE["MATE\nEfficient Attention"]
        TAPAS --> DoT["DoT\nDouble Transformer"]
    end
    
    subgraph "Applications"
        DTR --> OpenDomainQA["Open-domain QA"]
        MATE --> LargeTables["Large Table Processing"]
        DoT --> EfficientProcessing["Efficient Table Processing"]
    end
```

Sources: [README.md:9-23]()

## Model Variants and Performance

TAPAS provides multiple pre-trained models of different sizes and configurations:

| Size | Description | Hardware Requirements |
|------|-------------|----------------------|
| TINY | Smallest model, lowest accuracy | Can run on CPU |
| MINI | Small model with better performance | GPU recommended |
| SMALL | Balanced size and performance | GPU required |
| MEDIUM | Medium-sized model | GPU required |
| BASE | BERT-base equivalent | GPU/TPU recommended |
| LARGE | BERT-large equivalent, highest accuracy | TPU recommended |

Each model variant also has a "reset" version where position indices are reset for each cell, which generally improves performance for most tasks.

Sources: [README.md:98-196](), [README.md:433-443]()

## Conclusion

TAPAS represents a comprehensive system for table understanding, question answering, and fact verification. By extending BERT with table-specific features, it achieves strong performance across multiple benchmarks while providing a flexible architecture that can be adapted to various table-related tasks.

For detailed usage instructions, see [Quick Start Guide](#1.1). For more information about specialized components, see [Core Architecture](#2).

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [tox.ini](tox.ini)

</details>



This guide provides practical instructions for getting started with TAPAS (TAble PArSing), a transformer-based model for table understanding and question answering. It covers installation, downloading pre-trained models, and running basic examples. For detailed information about the model architecture, see [Core Architecture](#2), and for training procedures, see [Training and Optimization](#5).

## 1. Installation

TAPAS requires Python 3.6+ and several dependencies. The easiest way to set up is:

```bash
# Clone the repository
git clone https://github.com/google-research/tapas
cd tapas

# Install the package and dependencies
pip install -e .
```

The repository requires the `protoc` compiler to run. On Ubuntu/Debian systems:

```bash
sudo apt-get install protobuf-compiler
```

For other operating systems, download the appropriate binary from the protobuf releases.

### System Requirements

- TPUs are recommended for training large models
- GPUs can be used for inference and training smaller models
- Training with `max_seq_length=512` will require a TPU or multiple GPUs with gradient accumulation

Sources: [README.md:62-88](), [requirements.txt:1-16]()

## 2. Pre-trained Models

TAPAS provides a variety of pre-trained checkpoints of different sizes and for different tasks:

```mermaid
flowchart TD
    subgraph "Model Types"
        M["Model Selection"]
        M --> S["Size Selection"]
        M --> T["Task Selection"]
        
        S --> S1["TINY"]
        S --> S2["MINI"]
        S --> S3["SMALL"]
        S --> S4["MEDIUM"]
        S --> S5["BASE"]
        S --> S6["LARGE"]
        
        T --> T1["MASKLM\n(Basic Pre-training)"]
        T --> T2["SQA\n(Sequential QA)"]
        T --> T3["WIKISQL\n(SQL Generation)"]
        T --> T4["WTQ\n(Web Table Questions)"]
        T --> T5["TABFACT\n(Table Fact Checking)"]
        T --> T6["INTERMEDIATE\n(Enhanced Numerical Reasoning)"]
    end
```

Sources: [README.md:90-277]()

### Downloading Pre-trained Models

To download a pre-trained model, use the links provided in the repository. For example, to download the TAPAS BASE model fine-tuned on SQA:

```bash
wget https://storage.googleapis.com/tapas_models/2020_08_05/tapas_sqa_masklm_base_reset.zip
unzip tapas_sqa_masklm_base_reset.zip
```

The most recent models include:
1. Models with intermediate pre-training (enhanced numerical reasoning)
2. Small models with position index reset options
3. Original TAPAS models

Model naming follows the pattern: `tapas_[task]_[training_sequence]_[size]_[reset]`. For example, `tapas_sqa_masklm_base_reset.zip` is a base-sized model trained first on MaskLM then on SQA, with position index reset.

Sources: [README.md:90-277]()

## 3. Quick Inference with Colab

The fastest way to try TAPAS without setup is through one of the provided Colab notebooks:

- [SQA Colab](http://tiny.cc/tapas-colab): For sequential question answering
- [WTQ Colab](http://tiny.cc/tapas-wtq-colab): For web table question answering
- [TabFact Colab](http://tiny.cc/tapas-tabfact-colab): For table fact verification
- [Retrieval Colab](http://tiny.cc/tapas-retrieval-colab): For open domain question answering

Sources: [README.md:11-44](), [README.md:62-67]()

## 4. Using TAPAS for Inference

```mermaid
flowchart LR
    subgraph "TAPAS Inference Pipeline"
        direction LR
        I["Input\n(Table + Question)"] --> P["Preprocessing\ntf_example_utils.py"]
        P --> M["Model\nInference"]
        M --> A["Answer\nGeneration"]
        
        subgraph "run_task_main.py"
            M
            A
        end
        
        subgraph "Data Processing"
            I
            P
        end
    end
```

Sources: [README.md:357-404]()

### Basic Usage Example

Here's a simplified example of how to use TAPAS for inference:

```python
# Load a pre-trained model
model_name = "tapas_sqa_masklm_base_reset"
model_dir = "/path/to/downloaded/model"

# Prepare your data (table and question)
table_data = {...}  # Your table data
question = "What is the population of New York?"

# Run inference
predictions = run_inference(model_dir, table_data, question)
```

To run actual predictions using the command line:

```bash
python3 tapas/run_task_main.py \
  --task="SQA" \
  --output_dir="/path/to/output" \
  --bert_config_file="/path/to/model/bert_config.json" \
  --init_checkpoint="/path/to/model/model.ckpt" \
  --mode="predict_and_evaluate"
```

Sources: [README.md:394-400]()

## 5. Data Preparation

Before running training or inference, you need to convert your data to the format expected by TAPAS:

```bash
python3 tapas/run_task_main.py \
  --task="SQA" \
  --input_dir="/path/to/data" \
  --output_dir="/path/to/output" \
  --bert_vocab_file="/path/to/model/vocab.txt" \
  --mode="create_data"
```

### Task-Specific Data

TAPAS supports several tasks, each with its own dataset:

| Task | Dataset | Description | Download Link |
|------|---------|-------------|--------------|
| SQA | Sequential QA | Multi-turn question answering | [SQA](http://aka.ms/sqa) |
| WikiSQL | SQL Generation | Generating SQL from questions | [WikiSQL](https://github.com/salesforce/WikiSQL) |
| WTQ | Web Table Questions | Complex reasoning over tables | [WTQ 1.0](https://github.com/ppasupat/WikiTableQuestions) |
| TabFact | Table Fact Checking | Verifying facts against tables | [TabFact](https://github.com/wenhuchen/Table-Fact-Checking) |

Sources: [README.md:290-296](), [README.md:357-375]()

## 6. Fine-tuning TAPAS

To fine-tune a pre-trained model on your task:

1. First, create the TF examples as shown in the Data Preparation section
2. Run training:

```bash
python3 tapas/run_task_main.py \
  --task="SQA" \
  --output_dir="/path/to/output" \
  --init_checkpoint="/path/to/pretrained/model.ckpt" \
  --bert_config_file="/path/to/pretrained/bert_config.json" \
  --mode="train" \
  --use_tpu  # Optional, for TPU training
```

3. Run evaluation:

```bash
python3 tapas/run_task_main.py \
  --task="SQA" \
  --output_dir="/path/to/output" \
  --init_checkpoint="/path/to/pretrained/model.ckpt" \
  --bert_config_file="/path/to/pretrained/bert_config.json" \
  --mode="predict_and_evaluate"
```

### Hyperparameter Configuration

For task-specific hyperparameters, refer to the [Hyperparameter Configuration](#4.2) page. You can also customize hyperparameters using command line flags with `tapas_classifier_experiment.py`.

Sources: [README.md:376-406]()

## 7. Hardware Considerations

- **TPUs**: Recommended for training large models with sequence length 512
- **GPUs**: Can be used for inference and training smaller models
- **Memory Optimization**:
  - Reduce `max_seq_length` to create shorter sequences (affects accuracy)
  - Reduce `train_batch_size` (affects accuracy)
  - Use `gradient_accumulation_steps` to split gradient over multiple batches
  - Default test batch size (32) should be possible on GPU

Sources: [README.md:432-444]()

## 8. Troubleshooting

To run the test suite, use the [tox](https://tox.readthedocs.io/en/latest/) library:

```bash
pip install tox
tox
```

Common issues:
- Out of memory errors: See the Hardware Considerations section
- Protobuf compilation errors: Ensure you have the correct `protoc` version installed
- Dependency conflicts: Check compatibility with the versions in `requirements.txt`

Sources: [README.md:84-88](), [tox.ini:1-6]()

## 9. Next Steps

After getting started with TAPAS, you might want to explore:

- [Core Architecture](#2) for understanding the model design
- [Data Processing Pipeline](#3) for details on data handling
- [Task Execution System](#4) for more on running different tasks
- [Training and Optimization](#5) for advanced training strategies
- [Specialized Systems](#6) for extensions like Dense Table Retriever and MATE

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/models/tapas_classifier_model.py](tapas/models/tapas_classifier_model.py)
- [tapas/run_task_main.py](tapas/run_task_main.py)

</details>



This document explains the high-level architecture of TAPAS (Table Parser) and how its components interact to enable question answering and fact verification over tabular data. For details about specific model components, see [TAPAS Model Design](#2.1).

## Overview

TAPAS consists of interconnected systems that work together to process tabular data, train models, and answer questions. The core architecture provides a framework for:

1. **Data Processing**: Converting raw tables and questions into machine-readable formats
2. **Model Training**: Fine-tuning the TAPAS classifier model for various tasks
3. **Prediction and Evaluation**: Executing trained models to answer questions and verify facts
4. **Task Orchestration**: Managing the complete lifecycle of different table understanding tasks

```mermaid
flowchart TD
    subgraph "Core Components"
        TapasModel["TapasClassifierModel"]
        TaskExecution["Task Execution System"]
        DataUtils["Data Processing Utilities"]
        PredUtils["Prediction Utilities"]
    end

    subgraph "Task Management"
        runTaskMain["run_task_main.py"]
        TaskModes["Task Modes: CREATE_DATA,
        TRAIN, PREDICT, EVALUATE"]
    end

    subgraph "Model Components"
        BertEncoder["BERT Encoder"]
        CellSelection["Cell Selection Module"]
        Aggregation["Aggregation Module"]
        Classification["Classification Module"]
    end

    runTaskMain --> TaskModes
    TaskModes --> TapasModel
    TaskModes --> DataUtils
    
    TapasModel --> BertEncoder
    TapasModel --> CellSelection
    TapasModel --> Aggregation
    TapasModel --> Classification
    
    BertEncoder --> CellSelection
    
    TaskExecution --> runTaskMain
    DataUtils --> TaskExecution
    PredUtils --> TaskExecution
```

Sources: [tapas/run_task_main.py:153-158](), [tapas/models/tapas_classifier_model.py:15-16]()

## Task Execution System

The Task Execution System is the central orchestrator of TAPAS, responsible for managing the entire workflow from data creation to evaluation. It is implemented in `run_task_main.py` and supports five main operation modes:

1. **CREATE_DATA**: Converts raw tables and questions into TensorFlow examples
2. **TRAIN**: Trains the TAPAS model on prepared examples
3. **PREDICT**: Generates predictions using a trained model
4. **EVALUATE**: Calculates evaluation metrics for generated predictions
5. **PREDICT_AND_EVALUATE**: Combines prediction and evaluation in one operation

```mermaid
flowchart LR
    subgraph "run_task_main.py"
        modeSelection["Mode Selection"]
        dataCreation["Create Data"]
        modelTraining["Train Model"]
        modelPrediction["Predict"]
        modelEvaluation["Evaluate"]
    end

    modeSelection -->|"Mode.CREATE_DATA"| dataCreation
    modeSelection -->|"Mode.TRAIN"| modelTraining
    modeSelection -->|"Mode.PREDICT"| modelPrediction
    modeSelection -->|"Mode.EVALUATE"| modelEvaluation
    modeSelection -->|"Mode.PREDICT_AND_EVALUATE"| combinedMode["Predict & Evaluate"]

    subgraph "Task Types"
        SQA["SQA"]
        WTQ["WTQ"]
        WIKISQL["WIKISQL"]
        TABFACT["TABFACT"]
    end

    dataCreation --> taskUtils["task_utils.create_interactions()"]
    taskUtils --> SQA
    taskUtils --> WTQ
    taskUtils --> WIKISQL
    taskUtils --> TABFACT

    modelTraining --> TapasModel["TapasClassifierModel"]
    modelPrediction --> predictionUtils["prediction_utils"]
    modelEvaluation --> calcMetrics["calc_metrics_utils"]
```

Sources: [tapas/run_task_main.py:153-158](), [tapas/run_task_main.py:379-408](), [tapas/run_task_main.py:474-507]()

## Model Architecture

At the heart of TAPAS is the classifier model, which extends BERT to handle tabular data and answer questions. The model consists of several key components:

### TAPAS Classifier Model

The `TapasClassifierModel` is the core model architecture that handles:

1. **Cell Selection**: Identifying relevant cells in the table
2. **Aggregation**: Applying mathematical operations (sum, average, count) to selected cells
3. **Classification**: Determining the class for fact verification tasks

The model is configured through `TapasClassifierConfig`, which specifies parameters for model behavior, training, and optimization.

```mermaid
flowchart TD
    subgraph "TapasClassifierModel"
        BertEncoder["BERT Encoder"]
        TokenRepresentations["Token Representations"]
        CellSelection["Cell Selection Module"]
        AggregationLogits["Aggregation Logits"]
        ClassificationLogits["Classification Logits"]
        SpanPrediction["Span Prediction Module"]
    end

    BertEncoder --> TokenRepresentations
    TokenRepresentations --> CellSelection
    TokenRepresentations -->|"model.get_pooled_output()"| AggregationLogits
    TokenRepresentations -->|"model.get_pooled_output()"| ClassificationLogits
    TokenRepresentations --> SpanPrediction
    
    subgraph "Model Outputs"
        SelectedCells["Selected Cells"]
        AggregationFunction["Aggregation Function"]
        ClassificationLabel["Classification Label"]
        AnswerSpans["Answer Spans"]
    end
    
    CellSelection --> SelectedCells
    AggregationLogits --> AggregationFunction
    ClassificationLogits --> ClassificationLabel
    SpanPrediction --> AnswerSpans
    
    TotalLoss["Total Loss"]
    CellSelection -->|"Selection Loss"| TotalLoss
    AggregationLogits -->|"Aggregation Loss"| TotalLoss
    ClassificationLogits -->|"Classification Loss"| TotalLoss
    SpanPrediction -->|"Span Loss"| TotalLoss
```

Sources: [tapas/models/tapas_classifier_model.py:49-167](), [tapas/models/tapas_classifier_model.py:613-851]()

### Model Training and Inference

TAPAS uses a `model_fn_builder` to create a function compatible with TensorFlow's Estimator API. This function handles:

1. **Training**: Calculating losses and optimizing model parameters
2. **Evaluation**: Computing evaluation metrics
3. **Prediction**: Generating predictions for new examples

```mermaid
flowchart TD
    subgraph "model_fn_builder"
        ModelFn["model_fn"]
        CreateModel["table_bert.create_model()"]
        ClassificationOutputs["_get_classification_outputs()"]
        LossCalculation["Loss Calculation"]
        Optimization["optimization.create_optimizer()"]
    end

    ModelFn -->|"features, mode"| CreateModel
    CreateModel --> TAPAS["TAPAS Model"]
    TAPAS -->|"output_layer"| ClassificationOutputs
    ClassificationOutputs --> Outputs["Outputs (loss, logits, probs)"]
    Outputs --> LossCalculation
    
    subgraph "Modes"
        Train["TRAIN"]
        Eval["EVAL"]
        Predict["PREDICT"]
    end
    
    ModelFn -->|"Check mode"| Modes
    Modes --> Train
    Modes --> Eval
    Modes --> Predict
    
    Train --> Optimization
    Eval -->|"_calculate_eval_metrics_fn"| EvalMetrics["Evaluation Metrics"]
    Predict --> Predictions["Prediction Outputs"]
```

Sources: [tapas/models/tapas_classifier_model.py:931-1187](), [tapas/models/tapas_classifier_model.py:855-929]()

## Data Processing Pipeline

The TAPAS data pipeline transforms raw tables and questions into a format suitable for model training and prediction:

```mermaid
flowchart LR
    subgraph "Data Pipeline"
        RawData["Raw Tables & Questions"]
        Interactions["Interaction Protos"]
        TFExamples["TensorFlow Examples"]
        ModelInput["Model-Ready Data"]
    end
    
    RawData -->|"task_utils.create_interactions()"| Interactions
    Interactions -->|"tf_example_utils.ToClassifierTensorflowExample"| TFExamples
    TFExamples -->|"input_fn"| ModelInput
    
    subgraph "Task-Specific Handling"
        SQAConversion["SQA Conversion"]
        WTQConversion["WTQ Conversion"] 
        WikiSQLConversion["WikiSQL Conversion"]
        TabFactConversion["TabFact Conversion"]
    end
    
    Interactions --> SQAConversion
    Interactions --> WTQConversion
    Interactions --> WikiSQLConversion
    Interactions --> TabFactConversion
    
    SQAConversion --> TFExamples
    WTQConversion --> TFExamples
    WikiSQLConversion --> TFExamples
    TabFactConversion --> TFExamples
```

Sources: [tapas/run_task_main.py:239-308](), [tapas/models/tapas_classifier_model.py:1190-1224]()

## System Integration and Workflow

The complete workflow of TAPAS integrates all components to perform table-based question answering:

```mermaid
flowchart TD
    RunTaskMain["run_task_main.py"] -->|"Orchestrate Tasks"| TaskFlow
    
    subgraph "TaskFlow"
        CreateData["Create TF Examples"]
        Train["Train Model"]
        Predict["Predict"]
        Evaluate["Evaluate"]
    end
    
    CreateData -->|"TF Examples"| Train
    Train -->|"Trained Model"| Predict
    Predict -->|"Predictions"| Evaluate
    
    subgraph "Model Components"
        TapasClassifier["TapasClassifierModel"]
        BertEncoder["table_bert.create_model()"]
        ClassificationOutputs["_get_classification_outputs()"]
    end
    
    Train --> TapasClassifier
    TapasClassifier --> BertEncoder
    BertEncoder --> ClassificationOutputs
    
    subgraph "Prediction Components"
        PredictionUtils["prediction_utils"]
        CalcMetricsUtils["calc_metrics_utils"]
    end
    
    Predict --> PredictionUtils
    Evaluate --> CalcMetricsUtils
    
    PredictionUtils -->|"Prediction Results"| Results["Final Results"]
    CalcMetricsUtils -->|"Evaluation Metrics"| Results
```

Sources: [tapas/run_task_main.py:846-907](), [tapas/run_task_main.py:379-474]()

## Key Configuration Parameters

The TAPAS model is highly configurable through `TapasClassifierConfig`, which defines model behavior, architecture, and training parameters:

| Parameter Group | Key Parameters | Description |
|-----------------|----------------|-------------|
| Model Architecture | `bert_config` | BERT model configuration |
|  | `num_aggregation_labels` | Number of aggregation classes to predict |
|  | `num_classification_labels` | Number of classification classes |
|  | `span_prediction` | Mode for span prediction |
| Training | `learning_rate` | Optimizer learning rate |
|  | `num_train_steps` | Total training steps |
|  | `num_warmup_steps` | Steps for learning rate warmup |
|  | `grad_clipping` | Gradient clipping value |
| Loss Configuration | `positive_weight` | Weight for positive labels |
|  | `aggregation_loss_importance` | Weight for aggregation loss |
|  | `answer_loss_importance` | Weight for regression loss |
|  | `huber_loss_delta` | Delta parameter for regression loss |
| Table Processing | `max_num_rows` | Maximum number of rows |
|  | `max_num_columns` | Maximum number of columns |
|  | `reset_position_index_per_cell` | Reset position indexes at cell boundaries |
|  | `select_one_column` | Only select cells from a single column |

Sources: [tapas/models/tapas_classifier_model.py:49-167](), [tapas/run_task_main.py:431-472]()

## Conclusion

The TAPAS core architecture provides a comprehensive framework for understanding tables and answering questions. The system integrates specialized components for table representation, cell selection, aggregation, and classification, all built on the foundation of BERT. The task execution system manages the entire workflow, from data preparation to evaluation, supporting various table understanding tasks.

For more details about the specific TAPAS model architecture and table-specific extensions to BERT, see [TAPAS Model Design](#2.1) and [BERT Foundation](#2.2).

---

# Page: TAPAS Model Design

# TAPAS Model Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/models/tapas_classifier_model.py](tapas/models/tapas_classifier_model.py)
- [tapas/models/tapas_classifier_model_test.py](tapas/models/tapas_classifier_model_test.py)

</details>



The TAPAS (Table Parser) model is designed for question answering and fact verification over tabular data. This document details the core architecture and components of the TAPAS model implemented in this codebase. For information about how TAPAS extends BERT specifically, see [BERT Foundation](#2.2).

## 1. Architecture Overview

TAPAS extends BERT by adding table-specific features that enable it to understand and reason about structured tabular data. The model architecture combines cell selection, aggregation operations, and classification mechanisms to answer questions about tables or verify facts.

```mermaid
flowchart TD
    subgraph "TAPAS Model Architecture"
        direction TB
        input["Input Tokens + Table Structure"] --> bert["BERT Encoder"]
        bert --> outputs["Token Representations"]
        outputs --> cellSelect["Cell Selection Module"]
        outputs --> agg["Aggregation Module"]
        outputs --> cls["Classification Module"]
        
        cellSelect --> cellProbs["Cell Selection Probabilities"]
        agg --> aggProbs["Aggregation Probabilities"]
        cls --> clsProbs["Classification Probabilities"]
        
        cellProbs --> answer["Answer Prediction"]
        aggProbs --> answer
        numericValues["Numeric Values"] --> answer
    end
```

Sources: [tapas/models/tapas_classifier_model.py:15-847]()

## 2. Core Components

### 2.1 TapasClassifierConfig

The model is configured through the `TapasClassifierConfig` class, which controls all aspects of model behavior from cell selection preferences to loss calculations.

Key configuration parameters include:
- `num_aggregation_labels`: Number of aggregation functions to predict
- `num_classification_labels`: Number of classes for classification tasks
- `temperature`: Controls the skewness of cell selection probabilities
- `use_answer_as_supervision`: Whether to use answer values for supervision
- `select_one_column`: Constrains the model to select cells from a single column

Sources: [tapas/models/tapas_classifier_model.py:49-187]()

### 2.2 Input Representation

TAPAS processes tables along with questions by mapping them to a joint token sequence with special positional and segment embeddings.

```mermaid
flowchart LR
    subgraph "Input Representation"
        direction TB
        question["Question Tokens"] --> tokens["Joint Token Sequence"]
        table["Table Cells"] --> tokens
        
        tokens --> inputEmbed["Input Embeddings"]
        
        segIds["Segment IDs\n(Question/Table)"] --> inputEmbed
        rowIds["Row IDs"] --> inputEmbed
        colIds["Column IDs"] --> inputEmbed
        rankEmb["Rank Embeddings"] --> inputEmbed
        
        inputEmbed --> bert["BERT Encoder"]
    end
```

Each token in the input is tagged with:
- Segment IDs (question vs. table)
- Row IDs (indicating which row a token belongs to)
- Column IDs (indicating which column a token belongs to)
- Optional rank embeddings (for numerical reasoning)

Sources: [tapas/models/tapas_classifier_model.py:1000-1010]()

## 3. Cell Selection Module

The cell selection module identifies which cells in the table contain the answer to a question. It computes logits for each token and can be configured to select individual cells or entire columns.

```mermaid
flowchart TD
    subgraph "Cell Selection Process"
        direction TB
        output["BERT Output Layer"] --> logits["Token Logits"]
        logits --> dist["Cell Selection Distribution"]
        
        dist --> singleCol{{"select_one_column?"}}
        
        singleCol -->|"Yes"| colLogits["Column Logits"]
        colLogits --> colDist["Column Distribution"]
        colDist --> selectedCol["Selected Column"]
        selectedCol --> restrictedLogits["Restricted Cell Logits"]
        restrictedLogits --> finalProbs["Final Cell Probabilities"]
        
        singleCol -->|"No"| cellProbs["Cell Probabilities"]
        cellProbs --> finalProbs
    end
```

Key functions:
- `utils.compute_token_logits()`: Computes logits for token selection
- `utils.compute_column_logits()`: Computes logits for column selection (if `select_one_column=True`)
- `_single_column_cell_selection_loss()`: Hierarchical log-likelihood for constrained cell selection

Sources: [tapas/models/tapas_classifier_model.py:673-677](), [tapas/models/tapas_classifier_model.py:744-752]()

## 4. Aggregation Module

The aggregation module determines what operation (if any) should be applied to the selected cells. It supports operations like COUNT, SUM, and AVERAGE.

```mermaid
flowchart TD
    subgraph "Aggregation Process"
        direction TB
        pooled["Pooled CLS Output"] --> aggWeights["Aggregation Weights"]
        aggWeights --> logitsAgg["Aggregation Logits"]
        
        logitsAgg --> aggDist["Aggregation Distribution"]
        
        cellProbs["Cell Selection Probabilities"] --> count["COUNT Result"]
        cellProbs --> sumOp["SUM Operation"]
        numValues["Numeric Values"] --> sumOp
        sumOp --> sum["SUM Result"]
        
        cellProbs --> avgOp["AVERAGE Operation"]
        numValues --> avgOp
        avgOp --> avg["AVERAGE Result"]
        
        count --> results["Aggregation Results"]
        sum --> results
        avg --> results
        
        aggDist --> weighted["Weighted Results"]
        results --> weighted
    end
```

The model uses different approximation methods for calculating aggregations:
- `RATIO`: Simple division for average calculation
- `FIRST_ORDER`: First-order approximation for better gradient flow
- `SECOND_ORDER`: Second-order approximation accounting for selection variance

Sources: [tapas/models/tapas_classifier_model.py:332-357](), [tapas/models/tapas_classifier_model.py:693-701]()

## 5. Classification Module

The classification module is used for tasks like fact verification, where the model needs to classify statements about the table as true or false.

```mermaid
flowchart LR
    pooled["Pooled CLS Output"] --> clsWeights["Classification Weights"]
    clsWeights --> logitsCls["Classification Logits"]
    logitsCls --> probsCls["Classification Probabilities"]
```

The classification output is computed from the pooled representation using a simple linear layer followed by a softmax function.

Sources: [tapas/models/tapas_classifier_model.py:485-506](), [tapas/models/tapas_classifier_model.py:705-707]()

## 6. Training and Loss Functions

TAPAS uses multiple loss components that are combined during training:

### 6.1 Cell Selection Loss

For selecting the correct cells containing the answer:
- Standard cross-entropy loss for multi-cell selection
- Hierarchical log-likelihood for single-column selection
- Optional hard or soft EM for ambiguous cases

### 6.2 Aggregation Loss

For predicting the correct aggregation operation:
- Cross-entropy loss when aggregation type is known
- Specialized loss for weakly supervised settings

### 6.3 Regression Loss

For predicting numeric answers through aggregation:
- Huber loss between predicted and expected aggregation result
- Optional normalization to handle varying numeric scales

### 6.4 Classification Loss

For classification tasks like fact verification:
- Cross-entropy loss with optional per-class weighting

```mermaid
flowchart TD
    subgraph "Loss Computation"
        direction TB
        logits["Cell Logits"] --> cellLoss["Cell Selection Loss"]
        logitsAgg["Aggregation Logits"] --> aggLoss["Aggregation Loss"]
        
        cellProbs["Cell Probabilities"] --> regLoss["Regression Loss"]
        numValues["Numeric Values"] --> regLoss
        answer["Gold Answer"] --> regLoss
        logitsAgg --> regLoss
        
        logitsCls["Classification Logits"] --> clsLoss["Classification Loss"]
        
        cellLoss --> totalLoss["Total Loss"]
        aggLoss --> totalLoss
        regLoss --> totalLoss
        clsLoss --> totalLoss
    end
```

Sources: [tapas/models/tapas_classifier_model.py:709-842]()

## 7. Weak Supervision and Answer Approximation

A key feature of TAPAS is its ability to train with weak supervision, using only the final answer without explicit cell annotations.

### 7.1 Answer Approximation

When using weak supervision, TAPAS must determine:
1. Whether to select cells directly or apply an aggregation
2. Which cells to select to produce the correct answer
3. Which aggregation function to apply

This is handled through functions like:
- `_calculate_aggregate_mask()`: Determines whether to use aggregation
- `_calculate_expected_result()`: Computes the expected answer from cell selections
- `_calculate_regression_loss()`: Compares predicted and actual answers

Sources: [tapas/models/tapas_classifier_model.py:440-482](), [tapas/models/tapas_classifier_model.py:402-437]()

## 8. Prediction and Evaluation

During prediction, TAPAS produces:
- Cell selection probabilities
- Aggregation operation probabilities
- Classification probabilities

Evaluation metrics include:
- Cell selection accuracy
- Aggregation accuracy
- Joint accuracy (both cell and aggregation correct)
- Classification accuracy
- Denotation accuracy (final answer correct)

Sources: [tapas/models/tapas_classifier_model.py:855-928](), [tapas/models/tapas_classifier_model.py:1133-1184]()

## 9. Implementation Details

The model is implemented using TensorFlow with support for both TPU and GPU training. Key implementation details include:

- Gradient accumulation for larger effective batch sizes
- Support for various attention modes (including efficient table-specific attention)
- Customizable prediction outputs for different applications
- Integration with TensorFlow's Estimator API

Sources: [tapas/models/tapas_classifier_model.py:1098-1106](), [tapas/models/tapas_classifier_model.py:931-1187]()

---

# Page: BERT Foundation

# BERT Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/models/bert/modeling.py](tapas/models/bert/modeling.py)
- [tapas/models/bert/table_bert.py](tapas/models/bert/table_bert.py)

</details>



This document explains how TAPAS extends BERT (Bidirectional Encoder Representations from Transformers) as its foundation for table understanding and question answering. This page covers the core BERT architecture used in TAPAS, table-specific extensions made to BERT, and how these components integrate with the overall TAPAS system. For information about the specific TAPAS model design built on top of this foundation, see [TAPAS Model Design](#2.1).

## 1. Core BERT Architecture in TAPAS

TAPAS uses a modified version of BERT as its foundational encoder. The system implements a complete BERT architecture with all standard components while adding table-specific enhancements.

```mermaid
flowchart TD
    subgraph "BERT Architecture in TAPAS"
        Input["Input Tokens"]
        Embed["Embedding Layer"]
        Trans["Transformer Encoder Layers"]
        Output["Contextualized Representations"]
        
        Input --> Embed
        Embed --> Trans
        Trans --> Output
        
        subgraph "Embedding Components"
            WordEmbed["Word Embeddings"]
            PosEmbed["Position Embeddings"]
            TypeEmbed["Token Type Embeddings"]
            LayerNorm["Layer Normalization"]

            WordEmbed & PosEmbed & TypeEmbed --> EmSum["Embedding Sum"]
            EmSum --> LayerNorm
        end

        subgraph "Transformer Layer"
            SelfAtt["Self-Attention"]
            FeedFwd["Feed-Forward Network"]
            LN1["Layer Norm"]
            LN2["Layer Norm"]
            
            SelfAtt --> LN1
            LN1 --> FeedFwd
            FeedFwd --> LN2
        end
        
        Embed --- WordEmbed
        Trans --- SelfAtt
    end
```

Sources: [tapas/models/bert/modeling.py:115-309]()

### 1.1 BERT Configuration

TAPAS uses the standard BERT configuration with customizable parameters:

- `vocab_size`: Vocabulary size for token embeddings
- `hidden_size`: Dimension of hidden layers (default: 768)
- `num_hidden_layers`: Number of transformer encoder layers (default: 12)
- `num_attention_heads`: Number of attention heads (default: 12)
- `intermediate_size`: Dimension of feed-forward layer (default: 3072)
- `hidden_act`: Activation function (default: "gelu")
- `softmax_temperature`: Temperature for attention softmax (default: 1.0)

The configuration can be loaded from JSON files or created programmatically through the `BertConfig` class.

Sources: [tapas/models/bert/modeling.py:31-113]()

### 1.2 BertModel Implementation

The core `BertModel` class implements the entire BERT architecture, including:

1. **Embedding layer** - Combines word embeddings, position embeddings, and token type embeddings
2. **Transformer encoder** - Multi-layer transformer with self-attention mechanism
3. **Pooler layer** - Generates a fixed-dimensional representation of the input sequence

```mermaid
sequenceDiagram
    participant Input as "Input Tensors"
    participant EmbLayer as "Embedding Layer"
    participant EncLayer as "Encoder Layers"
    participant Pooler as "Pooler"
    participant Output as "Model Outputs"
    
    Input->>EmbLayer: "input_ids", "token_type_ids", "input_mask"
    Note over EmbLayer: embedding_lookup()
    Note over EmbLayer: embedding_postprocessor()
    EmbLayer->>EncLayer: embedding_output
    
    loop For each transformer layer
        Note over EncLayer: attention_layer()
        Note over EncLayer: layer_norm()
        Note over EncLayer: feed-forward network
        Note over EncLayer: layer_norm()
    end
    
    EncLayer->>Pooler: sequence_output
    Note over Pooler: Dense(tanh)
    
    Pooler->>Output: pooled_output
    EncLayer->>Output: sequence_output
```

Sources: [tapas/models/bert/modeling.py:115-309]()

## 2. Table-Specific BERT Extensions

TAPAS extends BERT with table-specific features to enable reasoning over tabular data. These extensions focus on representing the structural information of tables.

### 2.1 Token Type Embeddings for Tables

TAPAS introduces several table-specific token type embeddings:

| Token Type Feature | Purpose |
|-------------------|---------|
| `segment_ids` | Distinguishes between table headers, table cells, and question tokens |
| `column_ids` | Identifies which column a token belongs to |
| `row_ids` | Identifies which row a token belongs to |
| `prev_label_ids` | For sequential QA, identifies cells selected in previous questions |
| `column_ranks` | Represents the rank of columns (for numerical ordering) |
| `inv_column_ranks` | Inverse of column ranks |
| `numeric_relations` | Encodes numerical relationships between cells |

These token type embeddings are added to the word embeddings and position embeddings to create a rich representation of table structure.

```mermaid
flowchart TD
    subgraph "TAPAS Token Type Embeddings"
        InputIds["input_ids"]
        TokTypes["Token Type Features"]
        
        InputIds --> WordEmb["Word Embeddings"]
        TokTypes --> TypeEmbs["Token Type Embeddings"]
        
        subgraph "Table-Specific Token Types"
            SegIds["segment_ids"]
            ColIds["column_ids"]
            RowIds["row_ids"]
            PrevIds["prev_label_ids"]
            ColRanks["column_ranks"]
            InvRanks["inv_column_ranks"]
            NumRel["numeric_relations"]
        end
        
        TokTypes --- SegIds & ColIds & RowIds & PrevIds & ColRanks & InvRanks & NumRel
        
        WordEmb --> Sum(("+"))
        TypeEmbs --> Sum
        PosEmb["Position Embeddings"] --> Sum
        
        Sum --> LayerNorm["Layer Normalization"]
        LayerNorm --> Dropout["Dropout"]
        Dropout --> Output["Embedding Output"]
    end
```

Sources: [tapas/models/bert/table_bert.py:47-62](), [tapas/models/bert/modeling.py:515-631]()

### 2.2 Position Embeddings for Tables

TAPAS offers two modes for position embeddings:

1. **Standard position embeddings** - Similar to vanilla BERT, where positions are counted sequentially
2. **Cell-relative position embeddings** - Position indices restart for each cell, helping with longer tables

The cell-relative position embeddings are implemented through the `reset_position_index_per_cell` parameter, which uses structural information from token type IDs to reset position counters at cell boundaries.

Sources: [tapas/models/bert/modeling.py:459-619]()

## 3. Custom Attention Mechanisms for Tables

TAPAS implements multiple specialized attention mechanisms designed specifically for tables:

### 3.1 Attention Modes

| Attention Mode | Description |
|----------------|-------------|
| `FULL` | Standard BERT attention where every token attends to all other tokens |
| `SAME_COLUMN_OR_ROW` | Each token primarily attends to tokens in the same row or column |
| `HEADWISE_SAME_COLUMN_OR_ROW` | Different attention heads specialize in row-wise or column-wise attention |
| `HEADWISE_EFFICIENT` | Bucketed attention for efficient processing of large tables |
| `TABLE_ATTENTION` | Uses relative position information for table-aware attention |

```mermaid
flowchart TD
    subgraph "TAPAS Custom Attention Mechanisms"
        RestrMode["restrict_attention_mode"]
        
        RestrMode -->|"FULL"| FullAtt["Standard BERT Attention"]
        RestrMode -->|"SAME_COLUMN_OR_ROW"| StructAtt["Structure-aware Attention"]
        RestrMode -->|"HEADWISE_SAME_COLUMN_OR_ROW"| HeadAtt["Head-specialized Attention"]
        RestrMode -->|"HEADWISE_EFFICIENT"| BucketAtt["Bucketed Attention"]
        RestrMode -->|"TABLE_ATTENTION"| RelAtt["Relative Position Attention"]
        
        FullAtt & StructAtt & HeadAtt & BucketAtt & RelAtt --> CustomAttn["Custom Attention Layer"]
        
        CustomAttn --> BertModel["BERT Model"]
    end
```

Sources: [tapas/models/bert/table_bert.py:65-116]()

### 3.2 Attention Implementation

The core attention mechanism is implemented in the `attention_layer` function, which computes multi-headed attention:

1. Queries, keys, and values are derived from the input tensors
2. Attention scores are computed as dot products between queries and keys
3. Optional attention mask restricts which tokens can attend to which others
4. Attention scores are scaled, softmaxed, and used to weight value vectors
5. Table-specific customizations include relative position embeddings and specialized attention patterns

Sources: [tapas/models/bert/modeling.py:839-1049]()

## 4. Integration with the TAPAS System

### 4.1 Table BERT Creation

The `create_model` function in `table_bert.py` serves as the main entry point for creating a BERT model with table-specific extensions:

```mermaid
flowchart LR
    subgraph "TAPAS Model Creation Flow"
        Features["Input Features"]
        TokenTypes["Token Type Features"]
        CustomAttn["Custom Attention"]
        BertModel["BERT Model"]
        
        Features --> TokenTypes["Extract Token Types"]
        TokenTypes --> Disabled["Determine Disabled Features"]
        
        Features --> CustomAttn["Run Custom Attention"]
        
        TokenTypes & Disabled & CustomAttn --> BertModel["Create BERT Model"]
        
        BertModel --> Sequence["Sequence Output"]
        BertModel --> Pooled["Pooled Output"]
    end
```

Sources: [tapas/models/bert/table_bert.py:118-169]()

### 4.2 Pre-trained Model Initialization

TAPAS can be initialized from standard pre-trained BERT models, with the table-specific embeddings initialized randomly. The function `get_assignment_map_from_checkpoint` handles the mapping between the pre-trained model's variables and TAPAS's variables.

Sources: [tapas/models/bert/modeling.py:365-392]()

## 5. Technical Details

### 5.1 Transformer Implementation

The transformer encoder is implemented in the `transformer_model` function, which stacks multiple transformer layers. Each layer consists of:

1. Multi-head self-attention
2. Layer normalization
3. Feed-forward neural network
4. Another layer normalization

The implementation follows the original "Attention is All You Need" paper with table-specific customizations.

Sources: [tapas/models/bert/modeling.py:1052-1183]()

### 5.2 Embedding Lookup and Postprocessing

The embedding layer is implemented through two main functions:

1. `embedding_lookup` - Retrieves word embeddings for the input tokens
2. `embedding_postprocessor` - Adds position embeddings and token type embeddings, and applies layer normalization

These functions carefully handle the table-specific modifications while maintaining compatibility with standard BERT.

Sources: [tapas/models/bert/modeling.py:431-631]()

### 5.3 Activation Functions

TAPAS supports multiple activation functions, including the GELU (Gaussian Error Linear Unit) activation used in the original BERT:

```
gelu(x) = x * 0.5 * (1.0 + tanh((sqrt(2/π) * (x + 0.044715 * x³)))
```

Sources: [tapas/models/bert/modeling.py:312-362]()

---

# Page: Data Processing Pipeline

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

# Page: Converting Data to TF Examples

# Converting Data to TF Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/protos/interaction.proto](tapas/protos/interaction.proto)
- [tapas/utils/number_annotation_utils.py](tapas/utils/number_annotation_utils.py)
- [tapas/utils/sqa_utils.py](tapas/utils/sqa_utils.py)
- [tapas/utils/tf_example_utils.py](tapas/utils/tf_example_utils.py)
- [tapas/utils/tf_example_utils_test.py](tapas/utils/tf_example_utils_test.py)

</details>



This document explains how TAPAS converts interaction data (tables and questions) into TensorFlow examples suitable for model training, prediction, and evaluation. It details the conversion pipeline, tokenization process, and feature generation required for TAPAS table understanding tasks. For information about task-specific data handling, see [Task-Specific Data Handling](#3.2).

## Data Conversion Pipeline Overview

The following diagram illustrates how TAPAS converts raw tabular data and questions into TensorFlow examples:

```mermaid
flowchart LR
    I[Interaction Proto] --> TOK["TapasTokenizer\nTokenize text & tables"]
    TOK --> SER["Serialize\nText + Table"]
    SER --> FEAT["Feature Generation\nCreate TF features"]
    FEAT --> EX["TF Example"]
    
    subgraph Configuration
    CC["ConversionConfig"] --- CCC["ClassifierConversionConfig"]
    CC --- PC["PretrainConversionConfig"]
    CC --- RC["RetrievalConversionConfig"]
    end
    
    Configuration --> TOK
    Configuration --> FEAT
```

Sources: [tapas/utils/tf_example_utils.py:88-162]()

## Conversion Configurations

TAPAS supports different conversion configurations based on the intended task:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `ConversionConfig` | Base configuration | `vocab_file`, `max_seq_length`, `max_column_id`, `max_row_id` |
| `ClassifierConversionConfig` | For QA tasks | `add_aggregation_candidates`, `drop_rows_to_fit`, `update_answer_coordinates` |
| `PretrainConversionConfig` | For pretraining | `max_predictions_per_seq`, `masked_lm_prob`, `min_question_length` |
| `RetrievalConversionConfig` | For table retrieval | `use_document_title` |

The base `ConversionConfig` includes:
- `vocab_file`: Path to BERT vocabulary file
- `max_seq_length`: Maximum sequence length in word pieces
- `max_column_id`: Maximum column ID to extract
- `max_row_id`: Maximum row ID to extract
- `strip_column_names`: Whether to add empty strings instead of column names

Sources: [tapas/utils/tf_example_utils.py:88-162]()

## TAPAS Tokenization

The `TapasTokenizer` class wraps a BERT tokenizer with table-specific functionality:

```mermaid
flowchart TD
    Text["Input Text\n(Question/Cell)"] --> BASIC["BasicTokenizer\nSplit into tokens"]
    BASIC --> WP["WordPieceTokenizer\nSplit into wordpieces"]
    WP --> TOK["Token Objects\n(original_text + piece)"]
    
    subgraph "Special Tokens"
    CLS["[CLS] - Start of sequence"]
    SEP["[SEP] - Separator token"]
    EMPTY["[EMPTY] - Empty cell"]
    MASK["[MASK] - Masked token"]
    end
```

The tokenization process:
1. Split text into tokens using BERT's `BasicTokenizer`
2. Split tokens into wordpieces using BERT's `WordPieceTokenizer`
3. Create `Token` objects containing both original text and wordpiece
4. Special tokens like `[CLS]`, `[SEP]`, `[EMPTY]`, and `[MASK]` are used for structuring the input

Sources: [tapas/utils/tf_example_utils.py:51-56](), [tapas/utils/tf_example_utils.py:423-449]()

## Table Tokenization Process

Tables require special tokenization to preserve their structure:

```mermaid
flowchart TD
    Table["Table Proto"] --> TokenizeTable["_tokenize_table\nTokenizes column names and cells"]
    TokenizeTable --> TokenizedTable["TokenizedTable\n(rows + selected_tokens)"]
    TokenizedTable --> GetTableValues["_get_table_values\nSelects tokens within limits"]
    GetTableValues --> TS["Tokens, Column IDs, Row IDs"]
    TS --> Serialize["_serialize\nCombines with question"]
    Serialize --> SE["SerializedExample"]
```

Key aspects of table tokenization:
- Column names and all cells are tokenized
- Structure information is maintained via position tracking
- Cell coordinates (row, column, token position) are retained
- Token selection may be limited by budget constraints

Sources: [tapas/utils/tf_example_utils.py:461-496]()

## Feature Generation

The conversion process generates the following features for each example:

| Feature | Description | Type |
|---------|-------------|------|
| `input_ids` | Token IDs for input sequence | int |
| `input_mask` | Mask indicating real tokens (1) vs padding (0) | int |
| `segment_ids` | Identifies question (0) vs table (1) segments | int |
| `column_ids` | Column index for each token (0 for question) | int |
| `row_ids` | Row index for each token (0 for question/header) | int |
| `column_ranks` | Relative rank of cell in a numeric column | int |
| `inv_column_ranks` | Inverse rank in numeric column | int |
| `numeric_relations` | Relation between cell value and question value | int |
| `numeric_values` | Float value for numeric cells | float |
| `numeric_values_scale` | Scale to down-weigh long words | float |

Additional task-specific features:
- For pretraining: `masked_lm_positions`, `masked_lm_ids`, `is_random_table`
- For classification: `label_ids`, `question_id`, `aggregation_function_id`

Sources: [tapas/utils/tf_example_utils.py:781-823](), [tapas/utils/tf_example_utils.py:862-882]()

## Numeric Feature Processing

TAPAS handles numeric values with special care to enable reasoning:

```mermaid
flowchart LR
    subgraph Table Processing
        NT["Numeric Table Values"] --> CR["_add_numeric_column_ranks\nComputes cell ranks"]
        NT --> NV["_add_numeric_values\nExtract float values"]
        NT --> NVS["_add_numeric_values_scale\nHandle multi-token cells"]
    end
    
    subgraph Question Processing
        QA["Question Annotations"] --> NR["_add_numeric_relations\nCompare with table values"]
    end
    
    CR --> TFE["TF Example Features"]
    NR --> TFE
    NV --> TFE
    NVS --> TFE
```

The numeric processing includes:
1. Extracting numeric values from table cells
2. Computing column ranks for ordering comparison
3. Establishing numeric relations between question values and table values
4. Special handling of multi-token cells with scaling

Sources: [tapas/utils/tf_example_utils.py:598-764](), [tapas/utils/number_annotation_utils.py:189-202]()

## Converting Answer Coordinates

For question answering, answer coordinates are converted to token indices:

```mermaid
flowchart TD
    Q["Question with\nAnswer Coordinates"] --> AID["_get_answer_ids\nMap coordinates to tokens"]
    Q --> ATX["answer_texts"]
    ATX --> FAT["_find_answer_ids_from_answer_texts\nFind tokens by text"]
    
    AID --> LID["label_ids\n(1 for answer tokens, 0 otherwise)"]
    FAT --> LID
```

Two methods for identifying answer tokens:
1. From explicit coordinates in the answer (row/column indices)
2. From answer text by finding matching text in the table

Sources: [tapas/utils/tf_example_utils.py:220-340]()

## Conversion Classes Hierarchy

TAPAS provides several converter classes for different tasks:

```mermaid
classDiagram
    ToTensorflowExampleBase <|-- ToPretrainingTensorflowExample
    ToTensorflowExampleBase <|-- ToClassifierTensorflowExample
    ToTensorflowExampleBase <|-- ToRetrievalTensorflowExample
    
    class ToTensorflowExampleBase {
        +_tokenizer: TapasTokenizer
        +_max_seq_length: int
        +_max_column_id: int
        +_max_row_id: int
        +_strip_column_names: bool
        +_tokenize_table()
        +_serialize()
        +_to_features()
    }
    
    class ToPretrainingTensorflowExample {
        +_max_predictions_per_seq: int
        +_masked_lm_prob: float
        +_create_masked_lm_predictions()
        +convert()
    }
    
    class ToClassifierTensorflowExample {
        +_add_aggregation_candidates: bool
        +_update_answer_coordinates: bool
        +convert()
    }
```

Each converter class handles specific requirements:
- `ToTensorflowExampleBase`: Common functionality for tokenization and feature creation
- `ToPretrainingTensorflowExample`: Adds masked token prediction for pretraining
- `ToClassifierTensorflowExample`: Handles answer coordination and classification tasks
- `ToRetrievalTensorflowExample`: Specialized for table retrieval tasks

Sources: [tapas/utils/tf_example_utils.py:451-831](), [tapas/utils/tf_example_utils.py:833-1054](), [tapas/utils/tf_example_utils.py:2250-3050]()

## Usage Example: Converting an Interaction

The process to convert an interaction to a TF example involves initializing a converter with the appropriate configuration and calling its `convert` method:

1. Create a configuration object (`ClassifierConversionConfig`, `PretrainConversionConfig`, etc.)
2. Initialize the appropriate converter class
3. Call the `convert` method with an interaction proto

The converter will:
1. Tokenize the question and table
2. Create token IDs, segment IDs, column IDs, and row IDs
3. Generate all required features
4. Return a TensorFlow example

Sources: [tapas/utils/tf_example_utils_test.py:79-132](), [tapas/utils/sqa_utils.py:148-157]()

## Advanced Feature: Entity Descriptions

TAPAS can enhance table cells with entity descriptions to provide additional context:

```mermaid
flowchart TD
    Table["Table with Entity Annotations"] --> EX["_add_entity_descriptions_to_table()"]
    Q["Question"] --> EX
    D["Entity Descriptions"] --> EX
    EX --> ET["Expanded Table\nwith descriptions in cells"]
```

This process:
1. Tokenizes entity descriptions into sentences
2. Ranks sentences by similarity to the question
3. Selects the top N most relevant sentences
4. Adds the descriptions to cells containing entity mentions

Sources: [tapas/utils/tf_example_utils.py:359-421](), [tapas/utils/tf_example_utils_test.py:397-468]()

## Summary

The TF example conversion process is a critical component in the TAPAS pipeline, transforming structured table data and questions into a format suitable for model training and inference. It preserves table structure through special tokens and IDs while enriching the representation with numeric features to enable complex reasoning.

---

# Page: Task-Specific Data Handling

# Task-Specific Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INTERMEDIATE_PRETRAIN_DATA.md](INTERMEDIATE_PRETRAIN_DATA.md)
- [MATE.md](MATE.md)
- [tapas/datasets/table_dataset.py](tapas/datasets/table_dataset.py)
- [tapas/datasets/table_dataset_test.py](tapas/datasets/table_dataset_test.py)
- [tapas/datasets/table_dataset_test_utils.py](tapas/datasets/table_dataset_test_utils.py)
- [tapas/utils/task_utils.py](tapas/utils/task_utils.py)

</details>



## Purpose and Scope

This document explains how TAPAS processes data for different table understanding tasks, including SQA (Sequential Question Answering), WTQ (WikiTableQuestions), WikiSQL, TabFact, and HybridQA. Each task has unique data requirements and formats that must be properly handled for effective model training and inference.

For information about the general data processing pipeline, see [Data Processing Pipeline](#3). For details on converting interactions to TensorFlow examples, see [Converting Data to TF Examples](#3.1).

## Data Flow Overview

The TAPAS system includes a comprehensive pipeline for handling task-specific data that converts raw task data into a format suitable for model consumption.

```mermaid
flowchart LR
    subgraph "Task-Specific Data Sources"
        SQA["SQA Data\n(TSV format)"]
        WTQ["WTQ Data"]
        WikiSQL["WikiSQL Data"]
        TabFact["TabFact Data"]
        HybridQA["HybridQA Data"]
        NQRET["NQ Retrieval Data"]
    end
    
    subgraph "Conversion Process"
        task_utils["task_utils.py\ncreate_interactions()"]
        task_specific["Task-Specific Utils\n(sqa_utils, wtq_utils, etc.)"]
    end
    
    subgraph "Common Format"
        interactions["Interaction Protos"]
    end
    
    subgraph "TensorFlow Pipeline"
        tfrecords["TFRecord Files"]
        parser["table_dataset.py\nparse_table_examples()"]
    end
    
    SQA --> task_utils
    WTQ --> task_utils
    WikiSQL --> task_utils
    TabFact --> task_utils
    HybridQA --> task_utils
    NQRET --> task_utils
    
    task_utils --> task_specific
    task_specific --> interactions
    interactions --> tfrecords
    tfrecords --> parser
```

Sources: [tapas/utils/task_utils.py:136-194](), [tapas/datasets/table_dataset.py:31-221]()

## Conversion Process by Task

Each task in TAPAS requires specific data handling techniques due to differences in data formats and learning objectives.

### Task-Specific Conversion Paths

```mermaid
flowchart TD
    task_utils["task_utils.py\ncreate_interactions()"]
    
    task_utils --> |"task == Task.SQA"| sqa_path["Use existing TSV directly"]
    task_utils --> |"task == Task.WTQ"| wtq_path["Convert to TSV first\nwtq_utils.convert()"]
    task_utils --> |"task == Task.WIKISQL"| wikisql_path["Convert to TSV first\nwikisql_utils.convert()"]
    task_utils --> |"task == Task.TABFACT"| tabfact_path["Direct conversion\ntabfact_utils.convert()"]
    task_utils --> |"task == Task.HYBRIDQA"| hybridqa_path["Direct conversion\nhybridqa_utils.convert()"]
    
    sqa_path --> sqa_utils["sqa_utils.create_interactions()"]
    wtq_path --> tsv_dir["TSV Directory"]
    wikisql_path --> tsv_dir
    tsv_dir --> sqa_utils
    
    tabfact_path --> to_tfrecord["Convert to TFRecord"]
    hybridqa_path --> to_tfrecord
    sqa_utils --> interactions["Interaction Protos"]
    interactions --> to_tfrecord
```

Sources: [tapas/utils/task_utils.py:136-194]()

### Task-Specific Details

1. **SQA (Sequential Question Answering)**
   - Input is already in TSV format
   - Directly processed using `sqa_utils.create_interactions()`
   - Uses `NONE` supervision mode (preserves all examples)

2. **WTQ (WikiTableQuestions)**
   - Raw data first converted to TSV format using `wtq_utils.convert()`
   - TSV data then processed using `sqa_utils.create_interactions()`
   - Uses `REMOVE_ALL_STRICT` supervision mode for training (removes ambiguous examples)
   - Uses `REMOVE_ALL` supervision mode for testing

3. **WikiSQL**
   - Raw data first converted to TSV format using `wikisql_utils.convert()`
   - TSV data then processed using `sqa_utils.create_interactions()`
   - Uses `REMOVE_ALL` supervision mode for training
   - Uses `NONE` supervision mode for evaluation

4. **TabFact**
   - Directly converted to interactions using `tabfact_utils.convert()`
   - Uses `NONE` supervision mode (preserves all examples)

5. **HybridQA**
   - Directly converted to interactions using `hybridqa_utils.convert()`
   - Uses `NONE` supervision mode (preserves all examples)

Sources: [tapas/utils/task_utils.py:106-133](), [tapas/utils/task_utils.py:159-187]()

## Task-Specific Features

Different tasks require different features in the TensorFlow examples. The `table_dataset.py` module configures the appropriate features based on the task type and additional options.

### Base Features (All Tasks)

All tasks include these base features:
- `input_ids` - Token IDs for the combined question and table
- `input_mask` - Mask indicating which tokens are padding (0) vs. real (1)
- `segment_ids` - Segment IDs to distinguish different parts of the input
- `column_ids` - Column ID for each token
- `row_ids` - Row ID for each token
- `prev_label_ids` - Previous answer labels for sequential tasks
- `column_ranks` - Rank of each column
- `inv_column_ranks` - Inverse rank of each column
- `numeric_relations` - Numeric relations between cells

### Task-Specific Feature Configuration

```mermaid
flowchart TD
    parse_fn["table_dataset.py\nparse_table_examples()"]
    
    parse_fn --> task{Task Type}
    
    task --> |"CLASSIFICATION"| class_features["Basic Features +\n- label_ids\n- question_id_ints"]
    task --> |"PRETRAINING"| pretrain_features["Basic Features +\n- masked_lm_positions\n- masked_lm_ids\n- masked_lm_weights\n- next_sentence_labels"]
    task --> |"RETRIEVAL"| retrieval_features["Basic Features +\n- question_input_ids\n- question_input_mask\n- table_id_hash\n- question_hash"]
    
    class_features --> options{Additional Options}
    
    options --> |"add_aggregation_function_id=True"| agg_features["+ aggregation_function_id"]
    options --> |"add_classification_labels=True"| classification_features["+ classification_class_index"]
    options --> |"add_answer=True"| weak_supervision["+ numeric_values\n+ numeric_values_scale\n+ answer"]
    options --> |"include_id=True"| id_feature["+ question_id"]
    options --> |"add_candidate_answers=True"| candidate_features["+ can_label_ids\n+ can_aggregation_function_ids\n+ can_sizes"]
```

Sources: [tapas/datasets/table_dataset.py:31-236]()

### Feature Requirements by Task

The table below shows which feature sets are used by each task:

| Task | Classification | Aggregation | Weak Supervision | Classification Labels |
|------|---------------|-------------|------------------|----------------------|
| SQA | ✓ | ✓ | ✗ | ✗ |
| WTQ | ✓ | ✓ | ✓ | ✗ |
| WikiSQL | ✓ | ✓ | ✓ | ✗ |
| TabFact | ✓ | ✗ | ✗ | ✓ |
| HybridQA | ✓ | ✗ | ✗ | ✗ |

Sources: [tapas/datasets/table_dataset.py:63-191](), [tapas/datasets/table_dataset_test.py:30-53]()

## Supervision Modes

Each task in TAPAS uses specific supervision modes to control how examples are processed:

```mermaid
flowchart TD
    get_supervision_modes["get_supervision_modes(task)"]
    
    get_supervision_modes --> task{Task}
    
    task --> |"WIKISQL"| wikisql_modes["train.tsv: REMOVE_ALL\ndev.tsv: NONE\ntest.tsv: NONE"]
    task --> |"WTQ"| wtq_modes["train.tsv: REMOVE_ALL_STRICT\ntest.tsv: REMOVE_ALL\nrandom-split-*-train.tsv: REMOVE_ALL_STRICT\nrandom-split-*-dev.tsv: REMOVE_ALL"]
    task --> |"SQA/TABFACT/HYBRIDQA"| default_mode["All files: NONE"]
    
    wikisql_modes --> modes_meaning["Supervision Modes:\n- NONE: Keep all examples\n- REMOVE_ALL: Remove examples where answer occurs in multiple cells\n- REMOVE_ALL_STRICT: Stricter version of REMOVE_ALL"]
    wtq_modes --> modes_meaning
    default_mode --> modes_meaning
```

Sources: [tapas/utils/task_utils.py:106-133]()

## Data Split Handling

TAPAS provides utility functions to get the correct filenames for train, dev, and test splits across different tasks:

- `get_train_filename(task)` - Returns the appropriate training data filename
- `get_dev_filename(task)` - Returns the appropriate development data filename
- `get_test_filename(task)` - Returns the appropriate test data filename

For SQA and WTQ tasks, the functions return `random-split-1-train` and `random-split-1-dev` respectively, while for other tasks they return the standard `train`, `dev`, and `test` filenames.

Sources: [tapas/utils/task_utils.py:58-103]()

## Relationship with Other Components

The task-specific data handling pipeline feeds into the model training and evaluation pipeline:

```mermaid
flowchart LR
    task_utils["task_utils.py\ncreate_interactions()"]
    
    raw_data["Raw Task Data"] --> task_utils
    task_utils --> interactions["Interaction Protos"]
    interactions --> tf_examples["TF Examples"]
    tf_examples --> task_mode{Task Mode}
    
    task_mode --> |"TRAIN"| train["Model Training"]
    task_mode --> |"PREDICT"| predict["Model Inference"]
    task_mode --> |"EVALUATE"| evaluate["Model Evaluation"]
    
    train --> model["TAPAS Model"]
    predict --> model
    evaluate --> model
    
    model --> prediction_utils["prediction_utils.py\nProcess Predictions"]
    prediction_utils --> results["Final Results\n(Denotation Accuracy)"]
```

Sources: [tapas/utils/task_utils.py:136-194]()

## Special Case: Intermediate Pretraining

For intermediate pretraining, TAPAS uses two special binary classification tasks:

1. **Synthetic Examples**
   - Generated using a grammar for numerical reasoning
   - Examples compare two SQL-like phrases
   - Binary classification based on truth value

2. **Counterfactual Examples**
   - Created by replacing entities in natural sentences
   - Model detects whether a statement has been corrupted

These tasks help improve the model's numerical reasoning and logical inference capabilities before fine-tuning on the main tasks.

Sources: [INTERMEDIATE_PRETRAIN_DATA.md:1-93]()

---

# Page: Task Execution System

# Task Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/experiments/tapas_classifier_experiment.py](tapas/experiments/tapas_classifier_experiment.py)
- [tapas/run_task_main.py](tapas/run_task_main.py)

</details>



The Task Execution System is the central orchestration mechanism in TAPAS that provides an end-to-end pipeline for executing table-based question answering and fact verification tasks. This system handles everything from data preparation to model training, prediction generation, and evaluation of results. For information about the specific TAPAS model architecture, see [TAPAS Model Design](#2.1).

## System Overview

The Task Execution System is primarily implemented in [tapas/run_task_main.py]() and provides a unified command-line interface for executing different stages of the machine learning pipeline. It supports multiple table understanding tasks and handles the complexities of data processing, model configuration, and evaluation.

```mermaid
graph TD
    subgraph "Task Execution System Components"
        RunTaskMain["run_task_main.py"]
        TaskUtils["task_utils.py"]
        TFExampleUtils["tf_example_utils.py"]
        PredUtils["prediction_utils.py"]
        MetricsUtils["calc_metrics_utils.py"]
    end
    
    subgraph "Input Resources"
        RawData["Raw Tables & Questions"]
        VocabFile["BERT Vocabulary"]
        ConfigFile["BERT Config"]
        InitCheckpoint["Initial Checkpoint"]
    end
    
    subgraph "Generated Artifacts"
        Interactions["Interaction Protos"]
        TFExamples["TF Examples"]
        Checkpoints["Model Checkpoints"]
        Predictions["Prediction Files"]
        Metrics["Evaluation Metrics"]
    end
    
    RawData --> TaskUtils
    TaskUtils --> Interactions
    Interactions --> TFExampleUtils
    VocabFile --> TFExampleUtils
    TFExampleUtils --> TFExamples
    
    TFExamples --> RunTaskMain
    ConfigFile --> RunTaskMain
    InitCheckpoint --> RunTaskMain
    
    RunTaskMain --> Checkpoints
    RunTaskMain --> Predictions
    
    Predictions --> PredUtils
    Interactions --> PredUtils
    PredUtils --> MetricsUtils
    MetricsUtils --> Metrics
```

Sources: [tapas/run_task_main.py:15-22](), [tapas/run_task_main.py:28-40]()

## Execution Modes

The Task Execution System operates in several distinct modes, each handling a specific part of the ML pipeline:

```mermaid
flowchart TD
    subgraph "Task Execution System Modes"
        direction TB
        Main["run_task_main.py - main()"]
        
        CreateData["CREATE_DATA\nConvert raw data to TF examples"]
        Train["TRAIN\nTrain model from TF examples"]
        Predict["PREDICT\nGenerate predictions"]
        Evaluate["EVALUATE\nCompute metrics"]
        PredictEval["PREDICT_AND_EVALUATE\nGenerate predictions and evaluate"]
        
        Main --> ModeSelect{"Mode Selection"}
        ModeSelect -->|"--mode=CREATE_DATA"| CreateData
        ModeSelect -->|"--mode=TRAIN"| Train
        ModeSelect -->|"--mode=PREDICT"| Predict
        ModeSelect -->|"--mode=EVALUATE"| Evaluate
        ModeSelect -->|"--mode=PREDICT_AND_EVALUATE"| PredictEval
        
        PredictEval --> Predict
        PredictEval --> Evaluate
    end
```

Sources: [tapas/run_task_main.py:153-158](), [tapas/run_task_main.py:846-907]()

### CREATE_DATA Mode

In this mode, the system:
1. Creates interaction protos from raw data using `task_utils.create_interactions()`
2. Converts interaction protos to TF examples using `_create_examples()`
3. Handles special preprocessing for each task type

```python
# Example command for creating data
python -m tapas.run_task_main \
  --task=SQA \
  --input_dir=/path/to/data \
  --output_dir=/output \
  --bert_vocab_file=/path/to/vocab.txt \
  --mode=CREATE_DATA
```

Sources: [tapas/run_task_main.py:200-225](), [tapas/run_task_main.py:239-307]()

### TRAIN Mode

This mode:
1. Configures a TAPAS classifier model based on the task
2. Sets up training parameters (learning rate, steps, etc.)
3. Creates a TensorFlow Estimator for training
4. Executes the training loop and saves checkpoints

```python
# Example command for training
python -m tapas.run_task_main \
  --task=SQA \
  --output_dir=/output \
  --model_dir=/model \
  --bert_config_file=/path/to/bert_config.json \
  --init_checkpoint=/path/to/checkpoint \
  --mode=TRAIN
```

Sources: [tapas/run_task_main.py:509-530]()

### PREDICT and EVALUATE Modes

These modes:
1. Load model checkpoints
2. Generate predictions on test/dev sets
3. Compute evaluation metrics like denotation accuracy
4. Write results to files and TensorBoard

```python
# Example command for prediction and evaluation
python -m tapas.run_task_main \
  --task=SQA \
  --output_dir=/output \
  --model_dir=/model \
  --mode=PREDICT_AND_EVALUATE
```

Sources: [tapas/run_task_main.py:532-573](), [tapas/run_task_main.py:576-638](), [tapas/run_task_main.py:708-815]()

## Data Processing Pipeline

The data processing pipeline transforms raw tables and questions into model-ready TensorFlow examples:

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        RawData["Raw Tables & Questions"] --> CreateInteractions["task_utils.create_interactions()"]
        CreateInteractions --> Interactions["Interaction Protos"]
        Interactions --> CreateExamples["_create_examples()"]
        CreateExamples --> TFExamples["TF Examples"]
        
        subgraph "Pre-processing Steps"
            TokenPruning["Token Pruning\n(Optional)"]
            NumericAnnotation["Number Annotation"]
            Tokenization["BERT Tokenization"]
            FeatureExtraction["Feature Extraction"]
        end
        
        CreateInteractions --> TokenPruning
        TokenPruning --> NumericAnnotation
        Interactions --> NumericAnnotation
        NumericAnnotation --> Tokenization
        Tokenization --> FeatureExtraction
        FeatureExtraction --> CreateExamples
    end
    
    TFExamples --> Training["Model Training"]
    TFExamples --> Prediction["Model Prediction"]
```

Sources: [tapas/run_task_main.py:200-225](), [tapas/run_task_main.py:239-307](), [tapas/run_task_main.py:271-277]()

### Interaction Creation

Raw data (tables and questions) is first converted to Interaction protos:
- Task-specific conversion logic is applied based on the task type
- Tables can be optionally pruned to fit within sequence length limits
- Numeric values are annotated for better reasoning capabilities

Sources: [tapas/run_task_main.py:864-865]()

### TF Example Creation

Interaction protos are then converted to TensorFlow examples:
- BERT tokenization is applied to text
- Special embeddings are added for table structure
- Task-specific features are included:
  - SQA: cell coordinates
  - WTQ/WIKISQL: aggregation operators
  - TABFACT: classification labels

Sources: [tapas/run_task_main.py:252-269]()

## Task Configuration

The Task Execution System supports multiple table understanding tasks, each with distinct configurations:

| Task | Description | Aggregation Labels | Classification Labels | Answer Supervision |
|------|-------------|-------------------|----------------------|-------------------|
| SQA | Sequential question answering | 0 | 0 | False |
| WTQ | Complex table questions | 4 | 0 | True |
| WIKISQL | SQL-based table questions | 4 | 0 | Configurable |
| TABFACT | Fact verification | 0 | 2 | True |
| NQ_RETRIEVAL | Table retrieval | 0 | 2 | False |

Sources: [tapas/run_task_main.py:386-405]()

### Task-Specific Model Configuration

When training a model, the system configures the TAPAS classifier based on the task requirements:

```mermaid
graph TD
    subgraph "Task-Specific Model Configuration"
        TaskType["Task Type"] --> ConfigParams["Configure Parameters"]
        
        ConfigParams --> AggLabels["Set num_aggregation_labels"]
        ConfigParams --> ClassLabels["Set num_classification_labels"]
        ConfigParams --> AnswerSuper["Set use_answer_as_supervision"]
        
        AggLabels --> TapasConfig["TapasClassifierConfig"]
        ClassLabels --> TapasConfig
        AnswerSuper --> TapasConfig
        
        TapasConfig --> ModelFn["Create model_fn"]
        ModelFn --> Estimator["Create Estimator"]
    end
```

Sources: [tapas/run_task_main.py:370-472]()

## Prediction and Evaluation

The system generates predictions and evaluates results:

### Prediction Generation

For each checkpoint:
1. Load the model from checkpoint
2. Run prediction on test/dev TF examples
3. Write predictions to TSV files
4. For SQA, additionally run sequence-based prediction (optional)

Sources: [tapas/run_task_main.py:576-638](), [tapas/run_task_main.py:641-674]()

### Evaluation Metrics

Based on task type:
- For QA tasks (SQA, WTQ, WIKISQL): compute denotation accuracy
- For TABFACT: compute classification accuracy
- For NQ_RETRIEVAL: compute retrieval metrics

Results are written to files and TensorBoard for visualization.

Sources: [tapas/run_task_main.py:708-815](), [tapas/run_task_main.py:755-803]()

## Continuous Training and Evaluation

The system supports continuous evaluation during training:

```mermaid
sequenceDiagram
    participant Train as Training Loop
    participant CheckpointMgr as Checkpoint Manager
    participant Predict as Prediction System
    participant Eval as Evaluation System
    
    Train->>CheckpointMgr: Save checkpoint
    loop For each new checkpoint
        Predict->>CheckpointMgr: Check for new checkpoint
        CheckpointMgr-->>Predict: Return latest checkpoint
        Predict->>Predict: Generate predictions
        Predict->>Eval: Pass predictions
        Eval->>Eval: Compute metrics
        Eval->>Train: Report metrics
    end
```

Sources: [tapas/run_task_main.py:532-570]()

## Configuration Options

The Task Execution System provides numerous configuration options through command-line flags:

### Basic Configuration

- `--task`: The task to run (SQA, WTQ, WIKISQL, TABFACT, etc.)
- `--mode`: Execution mode (CREATE_DATA, TRAIN, etc.)
- `--input_dir`: Directory with raw data
- `--output_dir`: Directory for output data
- `--model_dir`: Directory for model checkpoints

### Model Configuration

- `--bert_config_file`: BERT configuration file
- `--bert_vocab_file`: BERT vocabulary file
- `--init_checkpoint`: Initial model checkpoint
- `--max_seq_length`: Maximum sequence length
- `--train_batch_size`: Batch size for training
- `--test_batch_size`: Batch size for evaluation

### TPU Configuration

- `--use_tpu`: Whether to use TPU
- `--tpu_name`: Name of the TPU to use
- `--num_tpu_cores`: Number of TPU cores
- `--iterations_per_loop`: Number of iterations before returning to host

Sources: [tapas/run_task_main.py:47-146]()

## Usage Examples

### Complete Pipeline Example

To run a complete pipeline for the SQA task:

```bash
# Step 1: Create TF examples
python -m tapas.run_task_main \
  --task=SQA \
  --input_dir=/path/to/sqa_data \
  --output_dir=/path/to/output \
  --bert_vocab_file=/path/to/vocab.txt \
  --mode=CREATE_DATA

# Step 2: Train model
python -m tapas.run_task_main \
  --task=SQA \
  --output_dir=/path/to/output \
  --model_dir=/path/to/model \
  --bert_config_file=/path/to/bert_config.json \
  --init_checkpoint=/path/to/bert_checkpoint \
  --mode=TRAIN

# Step 3: Predict and evaluate
python -m tapas.run_task_main \
  --task=SQA \
  --output_dir=/path/to/output \
  --model_dir=/path/to/model \
  --mode=PREDICT_AND_EVALUATE
```

Sources: [tapas/run_task_main.py:846-907]()

## Integration with Other Components

The Task Execution System integrates with other TAPAS components:

1. **TAPAS Classifier Model**: The core model used for prediction
2. **Data Processing Utilities**: For converting data formats
3. **Prediction Utilities**: For generating and formatting predictions
4. **Evaluation Utilities**: For computing performance metrics

For custom experiments or more fine-grained control, see the [Classifier Experiments](#5.3) page.

Sources: [tapas/experiments/tapas_classifier_experiment.py:15-16](), [tapas/run_task_main.py:28-40]()

---

# Page: Prediction and Evaluation

# Prediction and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/experiments/prediction_utils.py](tapas/experiments/prediction_utils.py)
- [tapas/experiments/prediction_utils_test.py](tapas/experiments/prediction_utils_test.py)
- [tapas/scripts/calc_metrics_utils.py](tapas/scripts/calc_metrics_utils.py)
- [tapas/scripts/prediction_utils.py](tapas/scripts/prediction_utils.py)
- [tapas/scripts/prediction_utils_test.py](tapas/scripts/prediction_utils_test.py)
- [tapas/utils/experiment_utils.py](tapas/utils/experiment_utils.py)
- [tapas/utils/text_utils.py](tapas/utils/text_utils.py)
- [tapas/utils/text_utils_test.py](tapas/utils/text_utils_test.py)

</details>



This page documents the prediction and evaluation components of TAPAS, which are responsible for generating predictions from trained models and evaluating their accuracy. These components form an essential part of the task execution system, handling the final stages of the TAPAS pipeline after model training.

## Overview

The prediction and evaluation system in TAPAS serves several key functions:

1. Generating predictions from trained models across various tasks
2. Processing and formatting predictions for output
3. Evaluating predictions against ground truth answers
4. Calculating performance metrics

For information about training models, see [Training and Optimization](#5); for task-specific data handling, see [Task-Specific Data Handling](#3.2).

```mermaid
flowchart LR
    subgraph "Prediction Process"
        InputData["TF Examples"] --> Estimator[/"TAPAS Estimator"/]
        Estimator --> RawPred["Raw Predictions"]
        RawPred --> PredUtils["prediction_utils.py\nProcessing"]
        PredUtils --> FormattedPred["Formatted Predictions (TSV)"]
    end
    
    subgraph "Evaluation Process"
        FormattedPred --> CalcMetrics["calc_metrics_utils.py"]
        GoldAnswers["Ground Truth Answers"] --> CalcMetrics
        CalcMetrics --> StructMetrics["Structure Metrics\n- Cell Selection Accuracy\n- Aggregation Accuracy"]
        CalcMetrics --> DenotMetrics["Denotation Accuracy\n(Final Answer Correctness)"]
        StructMetrics --> Results["Final Metrics"]
        DenotMetrics --> Results
    end
```

Sources: 
- [tapas/experiments/prediction_utils.py:373-432]()
- [tapas/scripts/calc_metrics_utils.py:52-64]()

## Prediction Generation

TAPAS generates predictions through a multi-stage process that involves running examples through a trained model and collecting the outputs.

### Reading Classifier Datasets

The prediction process begins by reading the dataset for prediction. The system supports various data formats and configurations:

```mermaid
flowchart TD
    subgraph "read_classifier_dataset"
        Input["TF Record Files"] --> Dataset["TapasClassifier Input Fn"]
        Dataset --> Iterator["One-Shot Iterator"]
        Iterator --> Examples["Examples by Position"]
    end
    
    subgraph "Example Structure"
        ExData["Example Data"] --> |"contains"| QuestionID["question_id"]
        ExData --> |"contains"| InputFeatures["input_ids, segment_ids,\ncolumn_ids, row_ids, etc."]
        ExData --> |"contains"| Labels["label_ids"]
    end
```

Sources:
- [tapas/experiments/prediction_utils.py:31-69]()

The `read_classifier_dataset` function processes TensorFlow record files into an in-memory dataset, organizing examples by their position in a sequence (for sequential question answering tasks). This function handles various features like:

- Maximum sequence length
- Predictions per sequence
- Addition of aggregation function IDs
- Addition of classification labels

### Generating Sequential Predictions

For tasks like SQA (Sequential Question Answering), predictions for each question can depend on previous answers. TAPAS handles this using the `compute_prediction_sequence` function:

```mermaid
flowchart TD
    subgraph "compute_prediction_sequence"
        Input["examples_by_position"] --> LoopPositions["For each position"]
        LoopPositions --> ModelInference["Run model.predict"]
        ModelInference --> CollectResults["Collect results"]
        
        subgraph "Previous Answer Incorporation"
            direction LR
            PrevAnswers["Previous answers"] --> UpdateExamples["Update examples\nwith prev_label_ids"]
            UpdateExamples --> NextModelInference["Next prediction"]
        end
    end
```

Sources:
- [tapas/experiments/prediction_utils.py:91-137]()

This function:
1. Processes examples position by position
2. Incorporates previous answers into subsequent predictions
3. Tracks cell coordinates and probabilities
4. Returns the complete prediction sequence

## Prediction Processing

### Cell Selection and Token Answers

TAPAS processes raw model outputs to identify selected cells and token answers:

```mermaid
flowchart LR
    subgraph "Cell Selection Processing"
        Probabilities["Token Probabilities"] --> TokenProbs["get_cell_token_probs()"]
        TokenProbs --> CellProbs["get_mean_cell_probs()"]
        CellProbs --> TokenAnswers["_get_token_answers()"]
    end
    
    subgraph "Token Answer Types"
        direction TB
        SpanBased["Span-based answers\n(start/end indices)"]
        TokenBased["Token-based answers\n(probability threshold)"]
    end
```

Sources:
- [tapas/experiments/prediction_utils.py:150-229]()

The system supports two approaches for determining answers:
1. **Span-based answers**: Select the best span (start/end indices) based on logits
2. **Token-based answers**: Select tokens above a classification threshold and aggregate them

The `TokenAnswer` dataclass stores information about answers, including:
- Column and row indices
- Token indices within the cell
- Token IDs
- Answer score

### Writing Predictions

Predictions are written to TSV files with various optional fields depending on the task type:

```mermaid
flowchart TD
    subgraph "write_predictions"
        Input["Model predictions"] --> FormatCheck["Format prediction data"]
        FormatCheck --> WriteHeader["Write TSV header"]
        WriteHeader --> WriteRows["Write prediction rows"]
    end
    
    subgraph "Prediction Fields"
        direction LR
        BaseFields["question_id, id,\nannotator, position"]
        TokenAnswers["answer_coordinates,\nanswers"]
        TokenProbs["token_probabilities"]
        AggregationFields["gold_aggr, pred_aggr"]
        ClassificationFields["gold_cls, pred_cls,\nlogits_cls"]
    end
```

Sources:
- [tapas/experiments/prediction_utils.py:373-432]()

The output prediction format includes:
- Base information (question ID, annotator, position)
- Answer coordinates and token answers (optional)
- Token probabilities (optional)
- Aggregation information (optional)
- Classification information (optional)

This flexible output format supports different TAPAS tasks, from simple cell selection to complex aggregation and classification.

## Evaluation System

### Evaluation Metrics

TAPAS evaluates predictions using multiple metrics to capture different aspects of model performance:

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        input["Predictions + Ground Truth"] --> StructMetrics["Structure Metrics"]
        input --> DenotMetrics["Denotation Metrics"]
        
        StructMetrics --> AggAcc["Aggregation Accuracy"]
        StructMetrics --> CellAcc["Cell Selection Accuracy"]
        StructMetrics --> JointAcc["Joint Accuracy"]
        
        DenotMetrics --> DenAcc["Denotation Accuracy"]
        DenotMetrics --> WeightedDenAcc["Weighted Denotation Accuracy"]
    end
```

Sources:
- [tapas/scripts/calc_metrics_utils.py:141-221]()
- [tapas/scripts/calc_metrics_utils.py:387-452]()

#### Structure Metrics

Structure metrics evaluate the correctness of the predicted structure:

1. **Aggregation Accuracy**: Measures whether the correct aggregation function was predicted
2. **Cell Selection Accuracy**: Evaluates if the correct cells were selected
3. **Joint Accuracy**: Checks if both aggregation and cell selection are correct

These metrics are calculated in `calc_structure_metrics()` function, which:
- Compares predicted and gold aggregation functions
- Compares predicted and gold cell coordinates
- Computes confusion matrices and F1 scores for aggregation functions

#### Denotation Metrics

Denotation metrics measure whether the final answer derived from selected cells and aggregation is correct:

1. **Denotation Accuracy**: The percentage of examples where the predicted answer matches the ground truth
2. **Weighted Denotation Accuracy**: Similar to denotation accuracy but weighted by confidence scores

These metrics are calculated using the `calc_weighted_denotation_accuracy()` and `calc_denotation_accuracy()` functions.

### Answer Execution

To calculate denotation accuracy, TAPAS executes the predicted structure against the table to produce the denotation:

```mermaid
flowchart LR
    subgraph "execute() function"
        input["Aggregation + Cell Coordinates + Table"] --> CollectCells["Collect Cell Values"]
        CollectCells --> ParseValues["Parse Values"]
        ParseValues --> AggregateCheck{{"Aggregation Type?"}}
        
        AggregateCheck -->|"NONE"| ReturnValues["Return Values"]
        AggregateCheck -->|"COUNT"| CountValues["Count Values"]
        AggregateCheck -->|"SUM/AVERAGE"| ConvertFloat["Convert to Float"]
        ConvertFloat --> PerformAgg["Perform Aggregation"]
        
        CountValues --> FinalDenotation["Return Denotation"]
        PerformAgg --> FinalDenotation
    end
```

Sources:
- [tapas/scripts/calc_metrics_utils.py:256-285]()

The `execute()` function:
1. Collects cell values from the table using coordinates
2. Parses values (converts to numeric when possible)
3. Applies the appropriate aggregation function (NONE, COUNT, SUM, AVERAGE)
4. Returns the final denotation (answer)

### Denotation Stats Calculation

The evaluation process produces detailed statistics for each example:

```mermaid
flowchart TD
    subgraph "get_denotation_stats"
        input["Example"] --> PredResult["_get_pred_denotation_result()"]
        input --> GoldResult["_get_gold_denotation_result()"]
        PredResult --> Compare["Compare Denotations"]
        GoldResult --> Compare
        Compare --> Stats["DenotationStats"]
    end
    
    subgraph "DenotationResult Structure"
        direction LR
        Denotation["denotation: answer values"]
        Values["values: raw cell values"]
        AggFunction["agg_function: aggregation type"]
        CellCoordinates["cell_coordinates: selected cells"]
    end
```

Sources:
- [tapas/scripts/calc_metrics_utils.py:371-384]()
- [tapas/scripts/calc_metrics_utils.py:288-323]()

This process:
1. Gets predicted denotation by executing the model's prediction
2. Gets gold denotation from ground truth
3. Compares the denotations for equality
4. Tracks detailed information for debugging and analysis

## Utility Functions

### TensorBoard Integration

Evaluation metrics are written to TensorBoard for visualization:

```mermaid
flowchart LR
    subgraph "write_to_tensorboard"
        Metrics["Metrics Dictionary"] --> CreateSummaries["Create TF Summaries"]
        CreateSummaries --> WriteToTensorboard["Write to TensorBoard"]
    end
```

Sources:
- [tapas/scripts/calc_metrics_utils.py:52-64]()
- [tapas/utils/experiment_utils.py:244-257]()

The `write_to_tensorboard()` function takes metrics and writes them to TensorBoard, allowing for visualization of performance over time.

### Finding Best Checkpoint

For using the best model, TAPAS provides utility to find the checkpoint with the best metric:

```mermaid
flowchart TD
    subgraph "get_best_step_for_metric"
        input["model_dir, metric_name"] --> FindFiles["Find Metric Files"]
        FindFiles --> LoadMeasurements["Load Measurements"]
        LoadMeasurements --> FindBest["Find Maximum Value"]
        FindBest --> ReturnStep["Return Best Step"]
    end
```

Sources:
- [tapas/utils/experiment_utils.py:259-286]()

This function:
1. Finds all metric files in the model directory
2. Loads measurements for the specified metric
3. Returns the step with the best metric value

## Working with Checkpoints

TAPAS provides utilities to iterate through checkpoints and evaluate each one:

```mermaid
flowchart TD
    subgraph "iterate_checkpoints"
        input["model_dir, marker_file_prefix, total_steps"] --> SingleCheck{{"Single Step Mode?"}}
        SingleCheck -->|"Yes"| ReturnSingle["Return single checkpoint"]
        SingleCheck -->|"No"| FindAll["Find all checkpoints"]
        FindAll --> FilterDone["Filter already processed"]
        FilterDone --> YieldCheckpoints["Yield checkpoints sequentially"]
        YieldCheckpoints --> CheckComplete["Check if complete"]
        CheckComplete -->|"Not complete"| Sleep["Sleep and continue"]
        CheckComplete -->|"Complete"| Return["Return"]
    end
```

Sources:
- [tapas/utils/experiment_utils.py:179-242]()

This function:
1. Allows processing checkpoints one by one
2. Uses marker files to track which checkpoints have been processed
3. Supports both single-step mode and continuous monitoring
4. Provides checkpoints in a way that's resilient to restarts

## End-to-End Example

The following diagram illustrates the end-to-end process for prediction and evaluation:

```mermaid
sequenceDiagram
    participant TF as TF Examples
    participant Model as TAPAS Model
    participant PredUtils as prediction_utils.py
    participant MetricsUtils as calc_metrics_utils.py
    participant Results as Evaluation Results
    
    TF->>Model: Input through Estimator.predict()
    Model->>PredUtils: Raw prediction outputs
    PredUtils->>PredUtils: Process cell probabilities
    PredUtils->>PredUtils: Build token answers
    PredUtils->>PredUtils: Format predictions
    PredUtils->>MetricsUtils: Predictions TSV
    MetricsUtils->>MetricsUtils: Read predictions
    MetricsUtils->>MetricsUtils: Read gold data
    MetricsUtils->>MetricsUtils: Calculate structure metrics
    MetricsUtils->>MetricsUtils: Calculate denotation metrics
    MetricsUtils->>Results: Final metrics
    MetricsUtils->>Results: Write to TensorBoard
```

Sources:
- [tapas/experiments/prediction_utils.py]()
- [tapas/scripts/calc_metrics_utils.py]()
- [tapas/utils/experiment_utils.py:244-257]()

## Practical Usage

To use the prediction and evaluation components:

1. **Generate predictions**:
   - Call the appropriate prediction function with your trained model
   - For sequential tasks, use `compute_prediction_sequence()`
   - For non-sequential tasks, use standard prediction

2. **Write predictions to file**:
   - Use `write_predictions()` with appropriate parameters
   - Configure which fields to include based on your task

3. **Evaluate predictions**:
   - Use `calc_structure_metrics()` for structure evaluation
   - Use `calc_denotation_accuracy()` for answer evaluation
   - Or use `calc_weighted_denotation_accuracy()` for confidence-weighted evaluation

4. **Analyze results**:
   - Review the metrics in TensorBoard
   - Examine detailed prediction files for error analysis

5. **Find best model**:
   - Use `get_best_step_for_metric()` to identify the best checkpoint

Sources:
- [tapas/experiments/prediction_utils.py:373-432]()
- [tapas/scripts/calc_metrics_utils.py:141-221]()
- [tapas/scripts/calc_metrics_utils.py:387-452]()
- [tapas/utils/experiment_utils.py:259-286]()

## Summary

The Prediction and Evaluation components of TAPAS provide a comprehensive system for generating predictions from trained models and evaluating their performance. The system supports various tasks (cell selection, aggregation, classification) and provides detailed metrics for assessment.

By separating prediction generation from evaluation, TAPAS offers flexibility in how models are assessed and enables detailed analysis of model performance at different levels (structure correctness vs. final answer correctness).

---

# Page: Hyperparameter Configuration

# Hyperparameter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/experiments/tapas_classifier_experiment.py](tapas/experiments/tapas_classifier_experiment.py)
- [tapas/utils/hparam_utils.py](tapas/utils/hparam_utils.py)
- [tapas/utils/tasks.py](tapas/utils/tasks.py)

</details>



This page documents the hyperparameter configuration system in TAPAS, explaining how to set and tune parameters for different table understanding tasks. For information about training and optimization processes, see [Training and Optimization](#5).

## 1. Overview of Hyperparameter Configuration

The TAPAS system uses a comprehensive hyperparameter configuration framework to control model behavior across different tasks. These configurations affect model architecture, training dynamics, and inference processes.

```mermaid
flowchart LR
    subgraph "Hyperparameter Sources"
        HparamUtils["hparam_utils.py\nTask-specific defaults"]
        FlagDefs["Flag definitions\ntapas_classifier_experiment.py"]
        CustomValues["Custom values\nCommand line arguments"]
    end
    
    subgraph "Configuration Flow"
        HparamUtils --> ModelConfig["TapasClassifierConfig"]
        FlagDefs --> ModelConfig
        CustomValues --> ModelConfig
        ModelConfig --> ModelFn["model_fn_builder()"]
        ModelFn --> Estimator["TF Estimator"]
    end
    
    subgraph "Task Execution"
        Estimator --> Training["Training"]
        Estimator --> Evaluation["Evaluation"]
        Estimator --> Prediction["Prediction"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:392-458](), [tapas/utils/hparam_utils.py:53-178]()

## 2. Core Hyperparameter Categories

TAPAS hyperparameters can be grouped into several functional categories:

### 2.1 Model Architecture Parameters

These parameters define the structure and capabilities of the TAPAS model:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_seq_length` | Maximum sequence length after tokenization | 128 |
| `max_num_columns` | Maximum number of columns in a table | 32 |
| `max_num_rows` | Maximum number of rows in a table | 64 |
| `num_aggregation_labels` | Number of aggregation classes to predict | 0 |
| `num_classification_labels` | Number of classification classes | 0 |

Architecture parameters also include settings for attention mechanisms:

```mermaid
flowchart TD
    subgraph "Attention Configuration"
        AttentionMode["restrict_attention_mode"]
        
        AttentionMode --> FullAttention["full\nDefault attention"]
        AttentionMode --> SparseAttention["same_colum_or_row\nRestricted to same row/column"]
        AttentionMode --> HeadwiseSparse["headwise_same_colum_or_row\nHeadwise restricted"]
        AttentionMode --> HeadwiseEfficient["headwise_efficient\nOptimized sparse attention"]
        AttentionMode --> TableAttention["table_attention\nTable-aware attention"]
        
        BucketSize["restrict_attention_bucket_size"]
        HeaderSize["restrict_attention_header_size"]
        RowHeadsRatio["restrict_attention_row_heads_ratio"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:65-79](), [tapas/experiments/tapas_classifier_experiment.py:214-236]()

### 2.2 Training Parameters

These parameters control the training process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `learning_rate` | Learning rate for optimization | Task-specific |
| `train_batch_size` | Batch size for training | Task-specific |
| `num_train_steps` | Total number of training steps | Calculated |
| `num_warmup_steps` | Steps for learning rate warmup | Calculated |
| `grad_clipping` | Gradient clipping threshold | Task-specific |

Sources: [tapas/experiments/tapas_classifier_experiment.py:194-196](), [tapas/utils/hparam_utils.py:66-69]()

### 2.3 Task-Specific Parameters

These parameters control task-specific behavior:

| Parameter | Description | Used For |
|-----------|-------------|----------|
| `use_answer_as_supervision` | Use answer as supervision | Weakly supervised settings |
| `answer_loss_importance` | Weight for answer loss | Weakly supervised settings |
| `aggregation_loss_importance` | Weight for aggregation loss | When using aggregation |
| `cell_select_pref` | Preference for cell selection | Ambiguous float answers |
| `huber_loss_delta` | Delta for Huber loss | Weakly supervised settings |

Sources: [tapas/experiments/tapas_classifier_experiment.py:133-167]()

## 3. Task-Specific Hyperparameter Configurations

TAPAS includes optimized hyperparameter configurations for different tasks, accessible through the `hparam_utils.py` module:

```mermaid
flowchart LR
    subgraph "Task Enum"
        Task["tasks.Task"]
        Task --> SQA["SQA"]
        Task --> WTQ["WTQ"]
        Task --> WIKISQL["WIKISQL"]
        Task --> WIKISQL_SUPER["WIKISQL_SUPERVISED"]
        Task --> TABFACT["TABFACT"]
        Task --> NQ["NQ_RETRIEVAL"]
        Task --> HYBRIDQA["HYBRIDQA"]
    end
    
    subgraph "Hyperparameter Functions"
        GetHparams["get_hparams()"]
        GetSQA["get_sqa_hparams()"]
        GetWTQ["get_wtq_hparams()"]
        GetWikiSQL["get_wikisql_hparams()"]
        GetTabFact["get_tabfact_hparams()"]
    end
    
    SQA --> GetSQA
    WTQ --> GetWTQ
    WIKISQL --> GetWikiSQL
    TABFACT --> GetTabFact
    
    GetSQA --> GetHparams
    GetWTQ --> GetHparams
    GetWikiSQL --> GetHparams
    GetTabFact --> GetHparams
    
    GetHparams --> HparamDict["Task-specific hyperparameters"]
```

Sources: [tapas/utils/tasks.py:20-32](), [tapas/utils/hparam_utils.py:16-54]()

### 3.1 SQA Configuration

Sequential Question Answering (SQA) task uses these specific hyperparameters:

```python
{
    'init_cell_selection_weights_to_zero': False,
    'learning_rate': 5e-5 * (128 / 512),
    'num_train_examples': 200000 * 128,
    'select_one_column': True,
    'allow_empty_column_selection': False,
    'train_batch_size': 128,
    'warmup_ratio': 0.01,
}
```

Sources: [tapas/utils/hparam_utils.py:56-64]()

### 3.2 WTQ Configuration

WikiTableQuestions (WTQ) task has optimized parameters for numerical reasoning:

```python
{
    'answer_loss_cutoff': 0.664694,
    'cell_select_pref': 0.207951,
    'huber_loss_delta': 0.121194,
    'init_cell_selection_weights_to_zero': True,
    'learning_rate': 0.0000193581,
    'select_one_column': True,
    'allow_empty_column_selection': False,
    'temperature': 0.0352513,
    'warmup_ratio': 0.128960,
}
```

Sources: [tapas/utils/hparam_utils.py:71-81]()

### 3.3 WikiSQL Configuration

WikiSQL task uses different parameters depending on whether it's in supervised or weakly supervised mode:

#### 3.3.1 Weakly Supervised WikiSQL

```python
{
    'answer_loss_cutoff': 0.185567,
    'cell_select_pref': 0.611754,
    'huber_loss_delta': 1265.74,
    'init_cell_selection_weights_to_zero': False,
    'learning_rate': 0.0000617164,
    'select_one_column': False,
    'allow_empty_column_selection': False,
    'temperature': 0.107515,
    'warmup_ratio': 0.142400,
}
```

#### 3.3.2 Supervised WikiSQL

```python
{
    'answer_loss_cutoff': 36.4519,
    'cell_select_pref': 0.903421,
    'huber_loss_delta': 222.088,
    'init_cell_selection_weights_to_zero': True,
    'learning_rate': 0.0000412331,
    'select_one_column': True,
    'allow_empty_column_selection': True,
    'temperature': 0.763141,
    'warmup_ratio': 0.168479,
}
```

Sources: [tapas/utils/hparam_utils.py:83-105]()

### 3.4 TabFact Configuration

Table fact verification tasks use classification-focused parameters:

```python
{
    'disable_per_token_loss': True,
    'num_classification_labels': 2,
    'learning_rate': 2e-5,
    'warmup_ratio': 0.05,
    'num_aggregation_labels': 0,
    'num_train_examples': 80000 * 512,
    'bert_config_attention_probs_dropout_prob': 0.0,
    'bert_config_hidden_dropout_prob': 0.07,
    'compute_denotation_accuracy': False,
    'init_cell_selection_weights_to_zero': False,
    'select_one_column': False,
    'allow_empty_column_selection': False,
}
```

Sources: [tapas/utils/hparam_utils.py:106-120]()

## 4. Configuration Implementation

The hyperparameter configuration system in TAPAS is implemented through:

1. Flag definitions in `tapas_classifier_experiment.py`
2. Default configurations in `hparam_utils.py`
3. The `TapasClassifierConfig` class that collects all settings

### 4.1 TapasClassifierConfig Construction

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        FlagValues["Command line flags"]
        DefaultHparams["Task default hparams"]
        BertConfig["BERT configuration"]
    end
    
    subgraph "Configuration Creation"
        FlagValues --> TapasConfig["TapasClassifierConfig"]
        DefaultHparams --> TapasConfig
        BertConfig --> TapasConfig
        
        TapasConfig --> ModelFn["model_fn_builder()"]
        ModelFn --> TFEstimator["TF Estimator"]
    end
    
    subgraph "Parameter Validation"
        TapasConfig --> ValidateClassWeights["Validate classification_label_weight"]
        TapasConfig --> ValidatePruningConfig["Validate table_pruning_config"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:396-455](), [tapas/experiments/tapas_classifier_experiment.py:460-467]()

### 4.2 Configuration Methods

There are three main ways to configure hyperparameters in TAPAS:

1. **Command-line flags**: Set parameters directly when launching training or prediction tasks
   ```shell
   python -m tapas.experiments.tapas_classifier_experiment \
     --task="SQA" \
     --learning_rate=5e-5 \
     --num_train_steps=20000 \
     --warmup_ratio=0.01
   ```

2. **Task-specific defaults**: Import and use default configurations
   ```python
   from tapas.utils import hparam_utils
   
   # Get default hyperparameters for SQA
   sqa_params = hparam_utils.get_sqa_hparams()
   ```

3. **Custom configuration**: Manually create a `TapasClassifierConfig` instance
   ```python
   from tapas.models import tapas_classifier_model
   
   config = tapas_classifier_model.TapasClassifierConfig(
       bert_config=bert_config,
       learning_rate=5e-5,
       num_train_steps=20000,
       num_warmup_steps=200,
       ...
   )
   ```

Sources: [tapas/experiments/tapas_classifier_experiment.py:396-455](), [tapas/utils/hparam_utils.py:21-50]()

## 5. Advanced Configuration Options

### 5.1 Attention Mechanism Configuration

TAPAS supports several attention configurations to optimize how the model processes tables:

| Attention Mode | Description | Use Case |
|----------------|-------------|----------|
| `full` | Standard BERT attention | Default |
| `same_column_or_row` | Restricts attention to tokens in same row/column | Medium-sized tables |
| `headwise_same_column_or_row` | Different heads focus on rows vs columns | Medium-sized tables |
| `headwise_efficient` | Optimized implementation of headwise attention | Larger tables |
| `table_attention` | Table-aware attention with structural biases | Complex tables |

Additional parameters:
- `restrict_attention_bucket_size`: For sparse attention, size of consecutive buckets
- `restrict_attention_header_size`: Size of the first section that attends to everything
- `restrict_attention_row_heads_ratio`: Proportion of heads focusing on rows vs columns

Sources: [tapas/experiments/tapas_classifier_experiment.py:214-236]()

### 5.2 Loss Function Configuration

Various parameters control the loss function behavior:

- `positive_weight`: Weight for positive labels in cell selection (default: 10.0)
- `cell_classification_threshold`: Threshold for selecting cells (default: 0.5)
- `cell_cross_entropy`: Whether to use cross-entropy for cell selection loss
- `cell_cross_entropy_hard_em`: Whether to use hard EM with cross-entropy loss
- `use_normalized_answer_loss`: Whether to normalize loss by max of predicted/expected value
- `answer_loss_cutoff`: Cutoff for scalar answer loss to update model weights
- `huber_loss_delta`: Delta parameter for Huber loss

Sources: [tapas/experiments/tapas_classifier_experiment.py:88-91](), [tapas/experiments/tapas_classifier_experiment.py:133-167](), [tapas/experiments/tapas_classifier_experiment.py:238-244]()

## 6. Best Practices

### 6.1 Task-Specific Recommendations

1. **Question Answering (SQA, WTQ)**:
   - Use `select_one_column: True` as most answers come from a single column
   - For SQA, use a smaller batch size (128) as questions are related
   - For WTQ, numeric reasoning requires careful tuning of `cell_select_pref` and `huber_loss_delta`

2. **Fact Verification (TabFact)**:
   - Use `disable_per_token_loss: True` to focus on classification
   - Set `num_classification_labels: 2` for binary verification
   - Use larger dropout rates to prevent overfitting

3. **Large Tables (HybridQA)**:
   - Enable sparse attention with `restrict_attention_mode` not set to "full"
   - Configure `restrict_attention_bucket_size` and `restrict_attention_header_size`
   - Consider increasing `max_seq_length` to accommodate larger tables

Sources: [tapas/utils/hparam_utils.py:55-175]()

### 6.2 Hyperparameter Tuning Guidelines

When tuning hyperparameters for a new task or dataset:

1. Start with the closest pre-defined task configuration
2. Adjust learning rate and batch size based on your compute resources
3. For weakly supervised settings, tune:
   - `answer_loss_importance`
   - `cell_select_pref`
   - `huber_loss_delta`
4. For large tables, experiment with different attention mechanisms
5. For classification tasks, tune classification-specific parameters

Sources: [tapas/utils/hparam_utils.py:53-178]()

## 7. Summary

The hyperparameter configuration system in TAPAS provides flexible control over model architecture, training dynamics, and task-specific behavior. By leveraging pre-defined configurations and carefully tuning key parameters, you can optimize TAPAS for different table understanding tasks.

To explore model training and optimization, see [Training and Optimization](#5). For task-specific data handling, see [Task-Specific Data Handling](#3.2).

---

# Page: Training and Optimization

# Training and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/experiments/tapas_classifier_experiment.py](tapas/experiments/tapas_classifier_experiment.py)
- [tapas/models/bert/optimization.py](tapas/models/bert/optimization.py)
- [tapas/utils/text_index.py](tapas/utils/text_index.py)
- [tapas/utils/text_index_test.py](tapas/utils/text_index_test.py)

</details>



This page provides a comprehensive overview of how models are trained and optimized in the TAPAS system. It covers the training pipeline, optimization techniques, hyperparameter configuration, and the multi-stage training approach used for TAPAS models. For specific details about pre-training, see [Pre-training Pipeline](#5.1). For information about intermediate pre-training for numerical reasoning, see [Intermediate Pre-training](#5.2). For fine-tuning processes, see [Fine-tuning Process](#5.3).

## Training Pipeline Overview

TAPAS employs a structured training pipeline that consists of multiple stages, from initial pre-training to task-specific fine-tuning. The training is managed through the experiment framework defined in `tapas_classifier_experiment.py`.

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        direction TB
        config["TapasClassifierConfig\nConfiguration Setup"] --> train["train_input_fn\nTraining Data Preparation"]
        train --> estimator["tf_estimator.Estimator\nModel Training"]
        estimator --> eval["eval_input_fn\nModel Evaluation"]
        eval --> predict["predict_input_fn\nModel Prediction"]
        predict --> results["Result Analysis\nMetrics Calculation"]
    end

    subgraph "Training Stages"
        direction TB
        mlm["Masked LM Pretraining"] --> ip["Intermediate Pretraining"]
        ip --> ft["Task-Specific Fine-tuning"]
        ft --> sqa["SQA"]
        ft --> wtq["WTQ"]
        ft --> wikisql["WikiSQL"]
        ft --> tabfact["TabFact"]
    end

    config -.- mlm
    estimator -.- ft
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:392-493]()

## Optimization Components

TAPAS implements several optimization techniques to improve training efficiency and model performance. The core components are detailed below.

### AdamWeightDecayOptimizer

The primary optimizer used in TAPAS is AdamWeightDecayOptimizer (AdamW), which extends the standard Adam optimizer with proper weight decay implementation. Unlike adding L2 regularization to the loss, AdamW applies weight decay directly to the parameters.

```mermaid
classDiagram
    class AdamWeightDecayOptimizer {
        +learning_rate
        +weight_decay_rate
        +beta_1
        +beta_2
        +epsilon
        +exclude_from_weight_decay
        +grad_clipping
        +apply_gradients()
        -_do_use_weight_decay()
        -_get_variable_name()
    }
    AdamWeightDecayOptimizer --|> tf.train.Optimizer
```

Key features:
- Applies weight decay directly to parameters (not through loss)
- Excludes certain parameters from weight decay (LayerNorm, biases)
- Optional gradient clipping

Sources: [tapas/models/bert/optimization.py:185-278]()

### Gradient Accumulation

For training with larger effective batch sizes, TAPAS implements gradient accumulation, which accumulates gradients over multiple mini-batches before applying them.

```mermaid
classDiagram
    class GradientAccumulationOptimizer {
        +steps
        +grad_clipping
        +apply_gradients()
        -_get_variable_name()
    }
    GradientAccumulationOptimizer --|> tf.train.Optimizer
```

Key features:
- Accumulates gradients over a specified number of steps
- Applies accumulated gradients periodically
- Supports gradient clipping scaled by accumulation steps

Sources: [tapas/models/bert/optimization.py:109-182]()

### Learning Rate Schedule

TAPAS uses a polynomial decay learning rate schedule with linear warmup to improve training stability and performance.

```mermaid
flowchart LR
    init["Initial Learning Rate"] --> warmup["Linear Warmup\n(num_warmup_steps)"]
    warmup --> decay["Polynomial Decay\n(power=poly_power)"]
    decay --> end["End Learning Rate = 0"]

    subgraph "create_optimizer"
        direction TB
        lr["Learning Rate Calculation"] --> opt["Optimizer Creation"]
        opt --> gradAccum["Gradient Accumulation\n(Optional)"]
        gradAccum --> tpu["TPU Optimization\n(if use_tpu=True)"]
        tpu --> gradClip["Global Gradient Clipping\n(clip_norm=1.0)"]
        gradClip --> train["Return train_op"]
    end
```

Key features:
- Linear warmup for a specified number of steps
- Polynomial decay to zero after warmup
- Support for delayed warmup start

Sources: [tapas/models/bert/optimization.py:22-106]()

## Training Configuration

TAPAS provides extensive configuration options to customize the training process for different tasks and datasets. These configurations are managed through the `TapasClassifierConfig` class.

### Key Hyperparameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `learning_rate` | Base learning rate | From flags |
| `num_train_steps` | Total number of training steps | From experiment_utils |
| `num_warmup_steps` | Steps for learning rate warmup | From experiment_utils |
| `grad_clipping` | Maximum gradient value if clipping enabled | From flags |
| `weight_decay_rate` | Weight decay rate for AdamW | 0.01 |
| `cell_select_pref` | Preference for cell selection in ambiguous cases | 0.5 |
| `positive_weight` | Weight for positive labels | 10.0 |
| `temperature` | Scaling factor for cell logits | 1.0 |
| `gradient_accumulation_steps` | Steps to accumulate gradients | 1 |

Sources: [tapas/experiments/tapas_classifier_experiment.py:396-455]()

### Training Flags

TAPAS provides numerous flags to customize the training process. The most important ones include:

| Flag | Description |
|------|-------------|
| `do_train` | Whether to run training |
| `do_eval` | Whether to run evaluation |
| `do_predict` | Whether to run prediction |
| `init_checkpoint` | Initial checkpoint for fine-tuning |
| `input_file_train` | Training data files |
| `input_file_eval` | Evaluation data files |
| `learning_rate` | Initial learning rate |
| `num_train_steps` | Number of training steps |
| `train_batch_size` | Batch size for training |
| `gradient_accumulation_steps` | Steps for gradient accumulation |

Sources: [tapas/experiments/tapas_classifier_experiment.py:96-106](), [tapas/experiments/tapas_classifier_experiment.py:62-64]()

## Multi-Stage Training Approach

TAPAS uses a multi-stage approach to training, starting with general pre-training and progressively focusing on specific tasks.

```mermaid
flowchart LR
    subgraph "Training Stages"
        direction TB
        bert["BERT Initialization"] --> mlm["Masked LM Pretraining"]
        mlm --> ip["Intermediate Pretraining"]
        ip --> ft["Task-Specific Fine-tuning"]
    end

    subgraph "Optimizer Configuration"
        direction TB
        lr["Learning Rate Schedule"] --> warmup["Warmup Steps"]
        warmup --> adamw["AdamW Optimizer"]
        adamw --> gradAccum["Gradient Accumulation"]
    end

    subgraph "Task Examples"
        direction TB
        sqa["SQA"]
        wtq["WTQ"]
        wikisql["WikiSQL"]
        tabfact["TabFact"]
    end

    ft --> sqa
    ft --> wtq
    ft --> wikisql
    ft --> tabfact
    
    adamw --> ft
```

### Pre-training

Initial pre-training uses the Masked Language Modeling (MLM) objective on a large corpus of tables and text to learn general representations of tabular data.

### Intermediate Pre-training

For tasks requiring numerical reasoning, an intermediate pre-training stage focuses on numerical operations using synthetic data. This stage helps the model learn to perform operations like counting, comparison, and arithmetic.

### Fine-tuning

The final stage fine-tunes the model for specific downstream tasks:
- Sequential Question Answering (SQA)
- WikiTableQuestions (WTQ)
- WikiSQL
- TabFact

Fine-tuning typically uses task-specific loss functions:
- Cell selection loss for identifying relevant cells
- Aggregation loss for choosing aggregation operations
- Answer loss for supervising with the correct answer value
- Classification loss for tasks like TabFact

Sources: [tapas/experiments/tapas_classifier_experiment.py:469-493]()

## Implementation Details

### Optimizer Creation

The optimizer is created in the `create_optimizer` function, which sets up:
1. Learning rate schedule with warmup
2. AdamW optimizer with weight decay
3. Optional gradient accumulation
4. TPU optimization if needed
5. Global gradient clipping

```mermaid
classDiagram
    class create_optimizer {
        +loss
        +init_lr
        +num_train_steps
        +num_warmup_steps
        +use_tpu
        +optimizer
        +poly_power
        +start_warmup_step
        +gradient_accumulation_steps
        +grad_clipping
    }
    
    class AdamWeightDecayOptimizer {
        +learning_rate
        +weight_decay_rate
        +beta_1
        +beta_2
        +epsilon
        +exclude_from_weight_decay
        +grad_clipping
    }
    
    class GradientAccumulationOptimizer {
        +steps
        +grad_clipping
    }
    
    create_optimizer --> AdamWeightDecayOptimizer: creates
    create_optimizer --> GradientAccumulationOptimizer: creates if steps > 1
```

Sources: [tapas/models/bert/optimization.py:22-106]()

### Training Loop Implementation

The training loop is implemented in the `tapas_classifier_experiment.py` file. Key components:

1. Model configuration through `TapasClassifierConfig`
2. Building the model function with `model_fn_builder`
3. Creating the estimator with `build_estimator`
4. Preparing training data with `train_input_fn`
5. Running training with `estimator.train`
6. Evaluation with `estimator.evaluate`
7. Prediction with `estimator.predict`

The training is managed by TensorFlow's Estimator API, which handles the training loop, checkpoint saving, and evaluation.

Sources: [tapas/experiments/tapas_classifier_experiment.py:392-493]()

## Best Practices for Training TAPAS Models

1. **Initialization**: Initialize from pre-trained checkpoints when possible
   ```python
   flags.DEFINE_string("init_checkpoint", None, "Initial checkpoint (usually from a pre-trained BERT model).")
   ```

2. **Learning Rate**: Use a learning rate of 5e-5 to 3e-5 for fine-tuning with appropriate warmup
   ```python
   flags.DEFINE_float("learning_rate", 5e-5, "The initial learning rate for Adam.")
   flags.DEFINE_float("warmup_ratio", 0.1, "Warmup ratio for learning rate schedule.")
   ```

3. **Batch Size**: Use the largest batch size that fits in memory or use gradient accumulation
   ```python
   flags.DEFINE_integer("train_batch_size", 32, "Total batch size for training.")
   flags.DEFINE_integer("gradient_accumulation_steps", 1, "Steps to accumulate gradients.")
   ```

4. **Cell Selection**: Adjust `positive_weight` and `cell_classification_threshold` for best performance
   ```python
   flags.DEFINE_float("positive_weight", 10.0, "Weight for positive labels.")
   flags.DEFINE_float("cell_classification_threshold", 0.5, "Threshold for selecting cells when predicting.")
   ```

5. **Aggregation**: Use `aggregation_loss_importance` to balance between cell selection and aggregation
   ```python
   flags.DEFINE_float("aggregation_loss_importance", 1.0, "Weight for aggregation loss.")
   ```

Sources: [tapas/experiments/tapas_classifier_experiment.py:88-167]()

---

# Page: Pre-training Pipeline

# Pre-training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/create_intermediate_pretrain_examples_main.py](tapas/create_intermediate_pretrain_examples_main.py)
- [tapas/create_pretrain_examples_main.py](tapas/create_pretrain_examples_main.py)
- [tapas/experiments/tapas_pretraining_experiment.py](tapas/experiments/tapas_pretraining_experiment.py)

</details>



This document explains the pre-training pipeline for TAPAS models. TAPAS extends BERT's pre-training approach with table-specific adaptations to enable the model to understand and reason over tabular data. This page covers the creation of pre-training examples, the pre-training model architecture, and how to execute pre-training. For information about intermediate pre-training, which enhances numerical reasoning capabilities, see [Intermediate Pre-training](#5.2).

## Table of Contents
- [Overview](#overview)
- [Pre-training Example Creation](#pre-training-example-creation)
- [Pre-training Model Architecture](#pre-training-model-architecture)
- [Executing Pre-training](#executing-pre-training)
- [Configuration Parameters](#configuration-parameters)

## Overview

The TAPAS pre-training pipeline consists of two main phases:

1. **Pre-training Example Creation**: Converting table interactions into masked language modeling examples
2. **Pre-training Model Execution**: Training the TAPAS model on these examples using masked language modeling objectives

```mermaid
flowchart LR
    subgraph "Pre-training Pipeline"
        direction LR
        RawData["Raw Tables & Text"]
        TxtProto["Interaction Protos"]
        TFExamples["TF Examples"]
        PretrainedModel["Pre-trained TAPAS Model"]
        
        RawData --> TxtProto
        TxtProto --> |"create_pretrain_examples_main.py"| TFExamples
        TFExamples --> |"tapas_pretraining_experiment.py"| PretrainedModel
    end
```

Sources: [tapas/create_pretrain_examples_main.py:39-111](), [tapas/experiments/tapas_pretraining_experiment.py:15-193]()

## Pre-training Example Creation

Pre-training examples are created from raw interaction protos using `create_pretrain_examples_main.py`. This process converts textual table interactions into TensorFlow examples suitable for masked language modeling (MLM) pre-training.

```mermaid
flowchart TD
    subgraph "Pre-training Example Creation"
        IProto["Interaction Proto"]
        Config["PretrainConversionConfig"]
        TokenExt["Token Extraction"]
        Masking["Token Masking"]
        Features["Feature Generation"]
        TFEx["TF Examples"]
        
        IProto --> TokenExt
        Config --> TokenExt
        Config --> Masking
        TokenExt --> Masking
        Masking --> Features
        Features --> TFEx
    end
```

The conversion process uses a `PretrainConversionConfig` that specifies key parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_seq_length` | 128 | Maximum sequence length after tokenization |
| `max_predictions_per_seq` | 20 | Maximum number of masked tokens per sequence |
| `masked_lm_prob` | 0.15 | Probability of masking a token |
| `dupe_factor` | 10 | Number of times to duplicate each example with different masks |
| `max_column_id` | 512 | Maximum column identifier |
| `max_row_id` | 512 | Maximum row identifier |

The pipeline is built and executed as follows:

```python
config = tf_example_utils.PretrainConversionConfig(...)
pipeline = create_data.build_pretraining_pipeline(
  input_file=input_file,
  output_dir=output_dir,
  config=config,
  dupe_factor=dupe_factor,
  ...)
beam_runner.run(pipeline)
```

Sources: [tapas/create_pretrain_examples_main.py:47-107]()

## Pre-training Model Architecture

The TAPAS pre-training model extends BERT's masked language modeling approach with table-specific features, including row and column embeddings.

```mermaid
flowchart TD
    subgraph "TAPAS Pre-training Model"
        direction TB
        InputIds["Input Token IDs"]
        SegmentIds["Segment IDs"]
        TableCoords["Table Coordinates\n(row_ids, column_ids)"]
        PositionIds["Position IDs"]
        
        InputEmb["Token Embeddings"]
        SegmentEmb["Segment Embeddings"]
        PositionEmb["Position Embeddings"]
        RowEmb["Row Embeddings"]
        ColEmb["Column Embeddings"]
        
        InputRep["Input Representation"]
        BertEnc["BERT Encoder"]
        MLMHead["Masked LM Head"]
        
        InputIds --> InputEmb
        SegmentIds --> SegmentEmb
        PositionIds --> PositionEmb
        TableCoords --> RowEmb
        TableCoords --> ColEmb
        
        InputEmb --> InputRep
        SegmentEmb --> InputRep
        PositionEmb --> InputRep
        RowEmb --> InputRep
        ColEmb --> InputRep
        
        InputRep --> BertEnc
        BertEnc --> MLMHead
    end
```

The model is created using `tapas_pretraining_model.model_fn_builder()`, which takes a variety of configuration parameters related to attention mechanisms and table-specific features.

Sources: [tapas/experiments/tapas_pretraining_experiment.py:116-137]()

## Executing Pre-training

Pre-training is executed using `tapas_pretraining_experiment.py`, which handles:
- Loading and processing TensorFlow examples
- Training the model
- Periodic evaluation
- Checkpointing

```mermaid
flowchart LR
    subgraph "Pre-training Execution Flow"
        InputTrain["Training TF Examples"]
        InputEval["Evaluation TF Examples"]
        ModelFn["Model Function"]
        Estimator["TF Estimator"]
        Training["Training Loop"]
        Eval["Evaluation Loop"]
        Checkpoint["Checkpoints"]
        
        InputTrain --> |"input_fn"| Training
        InputEval --> |"input_fn"| Eval
        ModelFn --> Estimator
        Estimator --> Training
        Estimator --> Eval
        Training --> Checkpoint
        Checkpoint --> Eval
    end
```

The script supports both training and evaluation modes:
- `do_train`: Run training
- `do_eval`: Run evaluation on the dev set
- `do_predict`: Run inference on the test set

Sources: [tapas/experiments/tapas_pretraining_experiment.py:140-189]()

## Configuration Parameters

The pre-training pipeline offers extensive configuration options:

### Model Configuration
- `init_checkpoint`: Initial checkpoint (usually from a pre-trained BERT model)
- `max_seq_length`: Maximum sequence length
- `max_predictions_per_seq`: Maximum number of masked tokens per sequence

### Attention Mechanisms
- `restrict_attention_mode`: Options to restrict attention (full, same_column_or_row, headwise_same_column_or_row, table_attention)
- `proj_value_length`: If > 0, down-project key and values in self-attention computation
- `attention_bias_disabled`: Attention bias to disable (for ablation studies)

### Training Parameters
- `learning_rate`: Learning rate for optimization
- `num_train_steps`: Total number of training steps
- `num_warmup_steps`: Number of warmup steps for learning rate

### Feature Controls
- `disabled_features`: Features to disable (for ablation studies)
- `disable_position_embeddings`: Whether to disable position embeddings
- `reset_position_index_per_cell`: Whether to restart position indexes at every cell

Sources: [tapas/experiments/tapas_pretraining_experiment.py:30-111]()

## Running the Pre-training Pipeline

To run the pre-training pipeline, you first need to create pre-training examples:

```bash
python3 tapas/create_pretrain_examples_main.py \
  --input_file="/path/to/interactions.txtpb.gz" \
  --output_dir="/path/to/output/" \
  --vocab_file="/path/to/vocab.txt" \
  --runner_type="DIRECT"
```

Then, run the pre-training experiment:

```bash
python -m tapas.experiments.tapas_pretraining_experiment \
  --input_file_train="/path/to/pretrain/examples/train.tfrecord" \
  --input_file_eval="/path/to/pretrain/examples/eval.tfrecord" \
  --init_checkpoint="/path/to/bert/checkpoint" \
  --model_dir="/path/to/model/output" \
  --do_train=true \
  --do_eval=true
```

Sources: [tapas/create_pretrain_examples_main.py:15-37](), [tapas/experiments/tapas_pretraining_experiment.py:114-191]()

---

# Page: Intermediate Pre-training

# Intermediate Pre-training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INTERMEDIATE_PRETRAIN_DATA.md](INTERMEDIATE_PRETRAIN_DATA.md)
- [tapas/datasets/table_dataset.py](tapas/datasets/table_dataset.py)
- [tapas/datasets/table_dataset_test.py](tapas/datasets/table_dataset_test.py)
- [tapas/datasets/table_dataset_test_utils.py](tapas/datasets/table_dataset_test_utils.py)
- [tapas/utils/beam_runner.py](tapas/utils/beam_runner.py)
- [tapas/utils/intermediate_pretrain_utils.py](tapas/utils/intermediate_pretrain_utils.py)
- [tapas/utils/intermediate_pretrain_utils_test.py](tapas/utils/intermediate_pretrain_utils_test.py)
- [tapas/utils/pretrain_utils.py](tapas/utils/pretrain_utils.py)

</details>



This document details the intermediate pre-training system in TAPAS, which enhances the model's numerical reasoning capabilities through specialized training objectives. Intermediate pre-training sits between the standard masked language modeling pre-training and task-specific fine-tuning phases in the TAPAS training pipeline. For information about the general pre-training pipeline, see [Pre-training Pipeline](#5.1).

## Overview

Intermediate pre-training introduces two specialized binary classification tasks that help the model learn numerical reasoning and improved table understanding before task-specific fine-tuning. This phase enhances TAPAS models' capabilities to handle complex numerical operations and verify statements based on tabular data.

```mermaid
flowchart LR
    subgraph "TAPAS Training Pipeline"
        direction LR
        MLM["Masked Language Model\nPre-training"] --> 
        IntPre["Intermediate Pre-training\n- Synthetic Examples\n- Counterfactual Examples"] --> 
        Fine["Task-specific Fine-tuning\n(SQA, WTQ, WikiSQL, TabFact)"]
    end
```

Sources: [INTERMEDIATE_PRETRAIN_DATA.md:3-4](), [tapas/utils/intermediate_pretrain_utils.py:15-16]()

## Training Objectives

Intermediate pre-training consists of two complementary binary classification tasks, both using real Wikipedia tables as their foundation.

### Synthetic Examples

Synthetic examples are generated using a simple grammar that creates SQL-like comparison statements about table content. The model must determine whether these statements are true or false based on the table data.

The statements include:
- Comparisons between constants and aggregated values
- Checks for equality or numerical relationships
- SQL-like operators including COUNT, SUM, and other aggregations

These examples help the model develop numerical reasoning skills by understanding relationships between values in the table. The total dataset contains approximately 3.7 million examples.

**Example Synthetic Statements:**
1. "**2** is less than **wins when Player is Lee Janzen**."
2. "**The sum of Earnings when Country is Australia** is **2,909,311**."

```mermaid
flowchart TD
    subgraph "Synthetic Examples Generation"
        direction TB
        Table["Wikipedia Table"] -->
        Grammar["SQL-like Grammar Generator"] -->
        Statement["Generate Statement\n(e.g., '2 is less than wins when Player is Lee Janzen')"] -->
        Evaluate["Evaluate Truth Value"] -->
        Label["Assign Binary Label\n(True/False)"]
    end
```

Sources: [INTERMEDIATE_PRETRAIN_DATA.md:14-33](), [tapas/utils/intermediate_pretrain_utils.py:50-64]()

### Counterfactual Examples

Counterfactual examples are created by taking existing statements about tables and randomly replacing an entity with another plausible entity from the same column of the table. This produces statements that sound natural but may no longer be factually correct.

The model is then tasked with detecting whether the statement has been corrupted (is false) or not (is true). The total dataset contains approximately 4.1 million examples.

**Example Counterfactual Statement:**
Original: "Greg Norman has the highest earnings"
Modified: "~~Greg Norman~~ **Steve Elkington** has the highest earnings."

```mermaid
flowchart TD
    subgraph "Counterfactual Examples Generation"
        direction TB
        TableText["Table + Related Text"] -->
        EntityExtract["Extract Entities"] -->
        Replace["Replace Entity with Another\nfrom Same Column"] -->
        NewStatement["Generate Modified Statement\n(e.g., 'Steve Elkington has the highest earnings')"] -->
        Label["Assign Binary Label\n(Original=True, Modified=False)"]
    end
```

Sources: [INTERMEDIATE_PRETRAIN_DATA.md:35-49](), [tapas/utils/intermediate_pretrain_utils.py:112-172]()

## Data Processing Pipeline

The intermediate pre-training system uses Apache Beam to create and process the training examples at scale. The pipeline consists of several stages, from input interactions to final TensorFlow examples.

```mermaid
flowchart LR
    Input["Input Interactions\n(Wikipedia Tables)"] --> 
    Preprocess["Preprocess & Shard Tables"] -->
    Generate["Generate Examples"]
    
    Generate --> |"Mode.SYNTHETIC"| Synthetic["Synthesize Examples\nusing SQL Grammar"]
    Generate --> |"Mode.CONTRASTIVE"| Contrastive["Create Contrastive Statements\nby Entity Replacement"]
    
    Synthetic --> Combine["Combine Examples"]
    Contrastive --> Combine
    
    Combine --> Convert["Convert to TF Examples"]
    Convert --> Split["Split into Train/Test"]
    Split --> Output["Output TFRecord Files"]
```

Sources: [tapas/utils/intermediate_pretrain_utils.py:204-273](), [tapas/utils/beam_runner.py:15-75]()

## Implementation Details

### Core Components

The intermediate pre-training system consists of several key components:

1. **Mode Selection**: Controls whether to generate synthetic examples, contrastive examples, or both.
   - `Mode.SYNTHETIC`: Generates statements using SQL-like grammar
   - `Mode.CONTRASTIVE`: Creates statements by entity replacement
   - `Mode.ALL`: Combines both approaches

2. **Beam Functions**:
   - `synthesize_fn`: Generates synthetic examples from interactions
   - `_to_contrastive_statements_fn`: Converts interactions to contrastive examples
   - `ToClassifierTensorflowExample`: Converts interactions to TensorFlow examples

3. **Pipeline Builder**:
   - `build_pipeline`: Creates the complete data generation pipeline

```mermaid
flowchart TD
    subgraph "Key Classes and Components"
        direction TB
        Mode["Mode Enum\n- SYNTHETIC\n- CONTRASTIVE\n- ALL"] -->
        Pipeline["build_pipeline()"]
        
        Pipeline --> Fns["Processing Functions"]
        
        Fns --> SynthFn["synthesize_fn()"]
        Fns --> ContrastiveFn["_to_contrastive_statements_fn()"]
        Fns --> ShardFn["shard_interaction_fn()"]
        
        Pipeline --> Conversion["ToClassifierTensorflowExample\nClass"]
    end
```

Sources: [tapas/utils/intermediate_pretrain_utils.py:36-40](), [tapas/utils/intermediate_pretrain_utils.py:175-202]()

### Feature Generation

The system generates specific features for the intermediate pre-training tasks:

| Feature Name | Description | Data Type |
|--------------|-------------|-----------|
| `input_ids` | Token IDs for the input sequence | int64 |
| `input_mask` | Mask indicating real tokens vs padding | int64 |
| `segment_ids` | Segment IDs for different sections | int64 |
| `column_ids` | Column identifiers for table cells | int64 |
| `row_ids` | Row identifiers for table cells | int64 |
| `classification_class_index` | Binary classification label | int64 |
| `numeric_values` | Numeric values for cells (for reasoning) | float32 |
| `numeric_values_scale` | Scale factors for numeric values | float32 |

Sources: [tapas/datasets/table_dataset.py:63-161](), [tapas/datasets/table_dataset_test.py:46-48]()

## Usage

### Running the Data Generation Pipeline

The intermediate pre-training data generation can be run using Apache Beam, either locally or on Google Cloud Dataflow:

```bash
python3 tapas/create_intermediate_pretrain_examples_main.py \
  --input_file="path/to/interactions.txtpb.gz" \
  --vocab_file="path/to/vocab.txt" \
  --output_dir="path/to/output" \
  --runner_type="DIRECT" or "DATAFLOW"
```

For large-scale processing with Google Cloud Dataflow:

```bash
python3 setup.py sdist
python3 tapas/create_intermediate_pretrain_examples_main.py \
  --input_file="gs://your_bucket/interactions.txtpb.gz" \
  --vocab_file="gs://your_bucket/vocab.txt" \
  --output_dir="gs://your_bucket/output" \
  --runner_type="DATAFLOW" \
  --gc_project="your-project-id" \
  --gc_region="us-west1" \
  --gc_job_name="create-intermediate" \
  --gc_staging_location="gs://your_bucket/staging" \
  --gc_temp_location="gs://your_bucket/tmp" \
  --extra_packages=dist/tapas-0.0.1.dev0.tar.gz
```

Sources: [INTERMEDIATE_PRETRAIN_DATA.md:57-82](), [tapas/utils/beam_runner.py:54-75]()

### Configuration Options

When generating intermediate pre-training data, several configuration options control the behavior:

| Parameter | Description |
|-----------|-------------|
| `mode` | Type of examples to generate (SYNTHETIC, CONTRASTIVE, or ALL) |
| `use_fake_table` | Whether to clear table content in output (useful to reduce size) |
| `add_opposite_table` | Whether to add opposite examples for synthetic statements |
| `drop_without_support_rate` | Rate at which to drop examples without supporting evidence |
| `num_splits` | Number of splits for train/test data partitioning |
| `conversion_config` | Configuration for converting to TensorFlow examples |

Sources: [tapas/utils/intermediate_pretrain_utils.py:204-215](), [tapas/utils/intermediate_pretrain_utils_test.py:83-96]()

## Pre-trained Models

Models trained with intermediate pre-training are available for direct use. These models show improved performance on numerical reasoning tasks compared to baseline models with only masked language model pre-training.

The released models come in two variants:
1. Models with intermediate pre-training only
2. Models with intermediate pre-training plus fine-tuning on specific tasks (TabFact, SQA, etc.)

All models and their expected performance metrics are listed in the main repository README.

Sources: [INTERMEDIATE_PRETRAIN_DATA.md:51-53]()

## Integration with Training Pipeline

Intermediate pre-training integrates with the TAPAS training pipeline through a multi-phase approach:

```mermaid
flowchart TD
    subgraph "Training Pipeline Integration"
        direction TB
        BertPre["BERT Masked LM Pre-training"]
        IntPre["Intermediate Pre-training"]
        FineTune["Task-specific Fine-tuning"]
        
        BertPre --> IntPre
        IntPre --> FineTune
        
        subgraph "Intermediate Pre-training"
            direction LR
            SynData["Synthetic Data Generation"]
            ConData["Counterfactual Data Generation"]
            Train["Binary Classification Training"]
            
            SynData --> Train
            ConData --> Train
        end
        
        subgraph "Fine-tuning Tasks"
            SQA["SQA: Sequential QA"]
            WTQ["WTQ: WikiTableQuestions"]
            WikiSQL["WikiSQL"]
            TabFact["TabFact: Table Verification"]
        end
        
        FineTune --> SQA
        FineTune --> WTQ
        FineTune --> WikiSQL
        FineTune --> TabFact
    end
```

Sources: [INTERMEDIATE_PRETRAIN_DATA.md:3-4](), [tapas/utils/intermediate_pretrain_utils.py:204-273]()

---

# Page: Fine-tuning Process

# Fine-tuning Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tapas/experiments/tapas_classifier_experiment.py](tapas/experiments/tapas_classifier_experiment.py)
- [tapas/utils/create_data.py](tapas/utils/create_data.py)
- [tapas/utils/create_data_test.py](tapas/utils/create_data_test.py)

</details>



This document explains the process of fine-tuning TAPAS models for specific table-based question answering and fact verification tasks. Fine-tuning adapts pre-trained TAPAS models to downstream tasks like SQA, WikiTableQuestions, WikiSQL, and TabFact. For information about pre-training TAPAS models, see [Pre-training Pipeline](#5.1) and [Intermediate Pre-training](#5.2).

## 1. Fine-tuning Overview

Fine-tuning in TAPAS builds upon pre-trained models by adapting them to specific table understanding tasks. The process involves configuring the model architecture, preparing task-specific data, and training with appropriate hyperparameters.

```mermaid
flowchart TD
    PretrainedModel["Pre-trained TAPAS Model"] --> TaskSpecificFineTuning["Task-Specific Fine-tuning"]
    TaskSpecificFineTuning --> |"Cell Selection Tasks"| QA["Question Answering Models\n(SQA, WTQ, WikiSQL)"]
    TaskSpecificFineTuning --> |"Table Verification"| FactVerification["Fact Verification Models\n(TabFact)"]
    TaskSpecificFineTuning --> |"Aggregation Tasks"| Aggregation["Aggregation Models\n(COUNT, SUM, AVG)"]
    
    subgraph "Fine-tuning Process"
        direction LR
        FC["Initialize From Checkpoint"] --> DC["Data Conversion"] --> Train["Training Loop"] --> Eval["Evaluation"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:392-455]()

## 2. Setting Up for Fine-tuning

### 2.1 Required Components

To fine-tune a TAPAS model, you need:

1. A pre-trained model checkpoint
2. Task-specific data in the appropriate format
3. Configuration parameters for the target task
4. Computing resources (preferably with GPU/TPU)

### 2.2 Data Preparation

Before fine-tuning, raw data (tables and questions) must be converted to TF Examples. This process includes:

1. Reading interaction protos from input files
2. Converting them to TensorFlow examples with appropriate features
3. Organizing examples into training, development, and test sets

```mermaid
flowchart LR
    subgraph "Data Preparation Pipeline"
        Raw["Raw Data\n(Tables & Questions)"] --> Interactions["Interaction Protos"]
        Interactions --> TFExamples["TF Examples"]
    end
    
    subgraph "Conversion Process"
        CheckTableID["Check Table ID"] --> AddNumericValues["Add Numeric Values"]
        AddNumericValues --> ToTFExample["Convert to TF Example"]
    end
    
    Raw --> CheckTableID
    ToTFExample --> TFExamples
```

Sources: [tapas/utils/create_data.py:299-339]()

## 3. Configuring the Fine-tuning Process

### 3.1 Basic Configuration Parameters

The `TapasClassifierConfig` contains essential parameters for fine-tuning:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `init_checkpoint` | Path to pre-trained checkpoint | `"gs://tapas_models/bert_medium"` |
| `learning_rate` | Learning rate for fine-tuning | `5e-5` |
| `num_train_steps` | Total number of training steps | `20000` |
| `num_warmup_steps` | Steps for learning rate warmup | `10%` of training steps |
| `max_seq_length` | Maximum sequence length | `512` |
| `positive_weight` | Weight for positive cell examples | `10.0` |
| `max_num_rows/columns` | Maximum table dimensions | `64/32` |

### 3.2 Task-specific Configuration Parameters

Depending on the task, additional parameters may be required:

```mermaid
flowchart TD
    subgraph "Task-Specific Configuration"
        CellSelect["Cell Selection\nParameters"] --> Threshold["cell_classification_threshold\npositive_weight"]
        Aggregation["Aggregation\nParameters"] --> AggLabels["num_aggregation_labels\naggregation_loss_importance"]
        Classification["Classification\nParameters"] --> ClassLabels["num_classification_labels\nclassification_label_weight"]
        WeakSupervision["Weak Supervision\nParameters"] --> AnswerLoss["use_answer_as_supervision\nanswer_loss_importance"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:397-455]()

## 4. Fine-tuning Execution

### 4.1 Core Fine-tuning Function

The TAPAS fine-tuning process is managed by the `tapas_classifier_experiment.py` script, which handles:

1. Model configuration and initialization
2. Data loading and preprocessing
3. Training loop execution
4. Evaluation and checkpointing

```mermaid
flowchart TD
    subgraph "Fine-tuning Execution"
        direction TB
        ParseFlags["Parse Configuration Flags"] --> BuildConfig["Build TapasClassifierConfig"]
        BuildConfig --> ModelFn["Create Model Function"]
        ModelFn --> BuildEstimator["Build TensorFlow Estimator"]
        BuildEstimator --> |"FLAGS.do_train"| TrainModel["Train Model"]
        BuildEstimator --> |"FLAGS.do_eval"| EvalModel["Evaluate Model"]
        BuildEstimator --> |"FLAGS.do_predict"| PredictModel["Generate Predictions"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:392-493]()

### 4.2 Training Loop

The training process uses TensorFlow's Estimator API:

1. An input function is created to feed the training data
2. The estimator's `train` method runs the training loop
3. The model is periodically saved to checkpoints

Example command to start fine-tuning:

```bash
python -m tapas.experiments.tapas_classifier_experiment \
  --do_train \
  --init_checkpoint=gs://tapas_models/tapas_base \
  --model_dir=/tmp/tapas_model \
  --input_file_train=train.tfrecord \
  --learning_rate=5e-5 \
  --num_train_steps=20000 \
  --num_warmup_steps=2000
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:469-493]()

## 5. Task-Specific Fine-tuning

### 5.1 Question Answering Tasks

For table question answering tasks (SQA, WTQ, WikiSQL), the fine-tuning focuses on:

1. Cell selection: Training the model to identify cells that answer a question
2. Aggregation (optional): Training the model to select an aggregation operation

Configuration parameters:

| Parameter | Description | Task Usage |
|-----------|-------------|------------|
| `num_aggregation_labels` | Number of aggregation operations | WTQ, WikiSQL |
| `aggregation_loss_importance` | Weight for aggregation loss | WTQ, WikiSQL |
| `use_answer_as_supervision` | Train with weak supervision from answers | WTQ, WikiSQL |
| `answer_loss_importance` | Weight for answer loss in weak supervision | WTQ, WikiSQL |
| `cell_select_pref` | Preference for cell selection vs. aggregation | WTQ |
| `do_sequence_prediction` | Enable sequence prediction | SQA |

### 5.2 Fact Verification Tasks

For table fact verification (TabFact), fine-tuning focuses on:

1. Cell selection: Identifying relevant cells
2. Classification: Training the model to classify statements as entailed or refuted

Configuration parameters:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `num_classification_labels` | Number of classification classes | `2` (entailed/refuted) |
| `classification_label_weight` | Weights for different classes | `"0:1,1:1"` |

### 5.3 Aggregation Tasks

For tasks requiring numerical reasoning:

```mermaid
flowchart TD
    subgraph "Aggregation Fine-tuning"
        CellSelection["Cell Selection Module"] --> SelectedCells["Selected Cells"]
        SelectedCells --> AggregationOp["Aggregation Operations"]
        AggregationOp --> |"NONE"| Direct["Direct Answer\n(Cell Values)"]
        AggregationOp --> |"COUNT"| Count["COUNT Operation"]
        AggregationOp --> |"SUM"| Sum["SUM Operation"]
        AggregationOp --> |"AVERAGE"| Average["AVERAGE Operation"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:118-156]()

## 6. Fine-tuning with Weak Supervision

TAPAS supports fine-tuning with weak supervision, where only the final answer (not the specific cells) is known:

1. The model predicts both cell selection and aggregation operation
2. The loss is computed based on whether the final aggregate value matches the expected answer
3. Gradient flows back to improve both cell selection and aggregation

```mermaid
flowchart LR
    subgraph "Weak Supervision Process"
        direction TB
        Question["Question"] --> Model["TAPAS Model"]
        Table["Table"] --> Model
        Model --> |"Predict"| CellProbs["Cell Selection\nProbabilities"]
        Model --> |"Predict"| AggOp["Aggregation\nOperation"]
        CellProbs --> |"Apply"| AggOp
        AggOp --> PredValue["Predicted Value"]
        PredValue --> Loss["Answer Loss"]
        GoldValue["Gold Answer\nValue"] --> Loss
        Loss --> |"Backpropagate"| Model
    end
```

Configuration parameters:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `use_answer_as_supervision` | Enable weak supervision | `True` |
| `answer_loss_importance` | Weight for answer loss | `1.0` |
| `huber_loss_delta` | Delta for Huber loss | `25.0` |
| `answer_loss_cutoff` | Maximum loss value | `100.0` |
| `temperature` | Temperature for cell logits | `1.0` |

Sources: [tapas/experiments/tapas_classifier_experiment.py:139-167]()

## 7. Evaluation During and After Fine-tuning

### 7.1 Metrics and Evaluation

TAPAS can be evaluated during and after fine-tuning:

1. Cell selection accuracy: Precision/recall of selected cells
2. Aggregation accuracy: Correctness of predicted aggregation operations
3. Denotation accuracy: Correctness of the final answer

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        direction TB
        LoadCheckpoint["Load Checkpoint"] --> RunModel["Run Model on Eval Data"]
        RunModel --> WritePreds["Write Predictions"]
        WritePreds --> CalcMetrics["Calculate Metrics"]
        CalcMetrics --> |"Cell Selection"| CellMetrics["Cell Selection\nAccuracy"]
        CalcMetrics --> |"Aggregation"| AggMetrics["Aggregation\nAccuracy"]
        CalcMetrics --> |"Final Answer"| DenotMetrics["Denotation\nAccuracy"]
        DenotMetrics --> LogMetrics["Log Metrics"]
    end
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:306-368]()

### 7.2 Checkpointing and Model Selection

The fine-tuning process includes:

1. Periodic saving of model checkpoints
2. Evaluation on dev set with each checkpoint
3. Selection of the best checkpoint based on evaluation metrics

Example command to evaluate a fine-tuned model:

```bash
python -m tapas.experiments.tapas_classifier_experiment \
  --do_eval \
  --init_checkpoint=gs://tapas_models/tapas_base \
  --model_dir=/tmp/tapas_model \
  --input_file_eval=dev.tfrecord
```

Sources: [tapas/experiments/tapas_classifier_experiment.py:508-522]()

## 8. Advanced Fine-tuning Options

### 8.1 Attention Mechanisms

TAPAS offers several attention mechanism options for fine-tuning:

| Option | Description |
|--------|-------------|
| `restrict_attention_mode` | Control how attention is restricted (e.g., same_column_or_row) |
| `restrict_attention_bucket_size` | For sparse attention, restrict attention to buckets of uniform size |
| `restrict_attention_header_size` | Size of header section that attends to everything |
| `restrict_attention_row_heads_ratio` | Proportion of heads focusing on rows vs. columns |

### 8.2 Optimization Parameters

Advanced optimization settings:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `grad_clipping` | Gradient clipping threshold | `10.0` |
| `use_gumbel_for_cells` | Use Gumbel-softmax for cell selection | `False` |
| `use_gumbel_for_agg` | Use Gumbel-softmax for aggregation | `False` |
| `reset_position_index_per_cell` | Restart position indexes at each cell | `False` |
| `disable_position_embeddings` | Turn off position embeddings | `False` |

Sources: [tapas/experiments/tapas_classifier_experiment.py:214-291]()

## 9. Best Practices for Fine-tuning

1. **Checkpoint Selection**: Start from a pre-trained model appropriate for your task size (base/large/etc.)
2. **Hyperparameter Tuning**: 
   - Learning rate: Typically 5e-5 to 1e-5
   - Batch size: As large as memory allows
   - Training steps: Task dependent, typically 10k-50k
3. **Data Processing**: Ensure tables are properly preprocessed with clean numeric values
4. **Regularization**: Use appropriate positive_weight and loss weights to prevent overfitting
5. **Resource Management**: For large tables, consider using sparse attention mechanisms

---

# Page: Specialized Systems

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

# Page: Dense Table Retriever

# Dense Table Retriever

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DENSE_TABLE_RETRIEVER.md](DENSE_TABLE_RETRIEVER.md)
- [tapas/experiments/table_retriever_experiment.py](tapas/experiments/table_retriever_experiment.py)

</details>



The Dense Table Retriever is a system for finding relevant tables from a large corpus given a natural language query. It forms a critical component of the open domain question answering pipeline in TAPAS, enabling the retrieval of tables that are most likely to contain answers to user questions. This page documents the architecture, functionality, and usage of the Dense Table Retriever system.

For information about the MATE attention mechanism, see [MATE: Multi-view Attention](#6.2). For information about the DoT architecture, see [DoT: Double Transformer](#6.3).

## 1. System Overview

The Dense Table Retriever implements a dual-encoder architecture that encodes queries and tables into dense vector representations. By computing the similarity between these representations, the system can efficiently retrieve the most relevant tables for a given query from a large corpus. The retriever serves as the first stage in a two-stage open domain question answering system, where the second stage is a reader model that extracts answers from the retrieved tables.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        query["User Query"]
    end
    
    subgraph "Dense Table Retriever System"
        queryEncoder["Query Encoder"]
        tableEncoder["Table Encoder"]
        similarity["Similarity Computation"]
        retrieval["Top-K Retrieval"]
    end
    
    subgraph "Table Corpus"
        tables["Table Database"]
    end
    
    subgraph "Downstream Components"
        reader["Table Reader Model"]
    end
    
    query --> queryEncoder
    tables --> tableEncoder
    tableEncoder --> similarity
    queryEncoder --> similarity
    similarity --> retrieval
    retrieval --> reader
```

Sources: [DENSE_TABLE_RETRIEVER.md:75-89]()

## 2. Architecture Details

The Dense Table Retriever uses a dual-encoder architecture with shared weights to project questions and tables into a common embedding space. It computes the similarity between these embeddings to rank tables by relevance to the query.

```mermaid
flowchart TD
    subgraph "table_retriever_model"
        subgraph "Query Encoder"
            qInput["Query Input"] --> qBERT["BERT Encoder"]
            qBERT --> qRep["Query Representation"]
            qRep --> qProj["Down Projection"]
        end
        
        subgraph "Table Encoder"
            tInput["Table Input"] --> tBERT["BERT Encoder"]
            tBERT --> tRep["Table Representation"]
            tRep --> tProj["Down Projection"]
        end
        
        qProj --> sim["Similarity Calculation"]
        tProj --> sim
        
        sim --> loss["Contrastive Loss"]
    end
    
    subgraph "Configuration (RetrieverConfig)"
        config["Key Parameters:
        - down_projection_dim
        - init_from_single_encoder
        - max_query_length
        - mask_repeated_tables
        - mask_repeated_questions
        - use_out_of_core_negatives
        - ignore_table_content"]
    end
    
    config -.- table_retriever_model
```

Sources: [tapas/experiments/table_retriever_experiment.py:212-229]()

### 2.1 Key Components

- **Dual Encoder**: Two BERT-based encoders (which can share weights) process questions and tables separately
- **Down Projection**: Optional dimensionality reduction layer that projects the BERT representations to a lower-dimensional space
- **Similarity Computation**: Calculates similarity scores between query and table embeddings using dot product
- **Negative Sampling**: Uses in-batch negatives and optionally hard negatives to improve retrieval performance

Sources: [tapas/experiments/table_retriever_experiment.py:212-229](), [DENSE_TABLE_RETRIEVER.md:5-21]()

### 2.2 Configuration Options

The retriever model can be configured with various parameters:

| Parameter | Description |
|-----------|-------------|
| `down_projection_dim` | Dimension for representation projection (0 for no projection) |
| `init_from_single_encoder` | Whether to initialize both encoders from a single checkpoint |
| `max_query_length` | Maximum length for query sequences |
| `mask_repeated_tables` | Whether to mask tables repeated in a batch |
| `mask_repeated_questions` | Whether to mask questions repeated in a batch |
| `use_out_of_core_negatives` | Whether to use all negatives across TPU cores |
| `ignore_table_content` | Whether to use only table headers (ignoring content) |
| `use_mined_negatives` | Whether to use mined hard negatives |

Sources: [tapas/experiments/table_retriever_experiment.py:84-128]()

## 3. Retrieval Flow

The full retrieval process consists of multiple steps, from training to deploying the model for retrieval tasks:

```mermaid
flowchart TD
    subgraph "Retrieval Pipeline"
        direction TB
        preTrain["1. Pre-train Model"] --> fineTune["2. Fine-tune Model"]
        fineTune --> selectBest["3. Select Best Checkpoint"]
        selectBest --> globalPred["4. Generate Global Predictions"]
        globalPred --> evalMetrics["5. Generate Retrieval Metrics"]
    end
    
    subgraph "table_retriever_experiment.py"
        train["do_train()
        - table_retriever_model.input_fn
        - model_fn_builder"]
        
        predict["do_predict()
        - _predict_and_export_metrics
        - write_predictions"]
        
        eval["do_eval()
        - estimator.evaluate
        - eval_precision_at_k"]
    end
    
    preTrain --> train
    fineTune --> train
    selectBest --> eval
    globalPred --> predict
    evalMetrics --> eval
```

Sources: [DENSE_TABLE_RETRIEVER.md:75-89](), [tapas/experiments/table_retriever_experiment.py:209-317]()

### 3.1 Training Process

1. **Pre-training**: The model is initialized from a BERT checkpoint and pre-trained on a large corpus
2. **Fine-tuning**: The model is fine-tuned on a task-specific dataset (e.g., NQ Tables)
3. **Evaluation**: The model is continuously evaluated during training to select the best checkpoint

Sources: [DENSE_TABLE_RETRIEVER.md:91-153]()

### 3.2 Prediction and Evaluation

Once a model is trained, it can generate embeddings for queries and tables:

1. **Embedding Generation**: The model encodes all tables in the corpus and query examples
2. **Similarity Calculation**: Compute similarity between query and table embeddings
3. **Retrieval Metrics**: Evaluate the model using metrics like Recall@k
4. **Export Results**: Write retrieval results for downstream tasks

Sources: [DENSE_TABLE_RETRIEVER.md:154-206](), [tapas/experiments/table_retriever_experiment.py:151-207]()

## 4. Available Models

The Dense Table Retriever comes with pre-trained and fine-tuned models of different sizes and configurations:

| Size | Type | Hard Negatives | Down Project Dim | Recall@1 | Recall@10 | Recall@50 |
|------|------|---------------|------------------|----------|-----------|-----------|
| LARGE | Pretrained | No | No | - | - | - |
| LARGE | Pretrained | No | 256 | - | - | - |
| LARGE | Finetuned on NQ | No | 256 | 35.9 | 75.9 | 91.4 |
| LARGE | Finetuned on NQ | Yes | 256 | 44.2 | 81.8 | 92.3 |
| MEDIUM | Finetuned on NQ | No | 256 | 37.1 | 74.5 | 88.0 |
| MEDIUM | Finetuned on NQ | Yes | 256 | 44.9 | 79.8 | 91.1 |
| SMALL | Finetuned on NQ | No | 256 | 37.6 | 72.8 | 87.4 |
| SMALL | Finetuned on NQ | Yes | 256 | 41.8 | 77.1 | 89.9 |
| TINY | Finetuned on NQ | No | 256 | 17.3 | 54.1 | 76.3 |
| TINY | Finetuned on NQ | Yes | 256 | 22.2 | 61.3 | 78.9 |

Sources: [DENSE_TABLE_RETRIEVER.md:5-21]()

## 5. Integration with End-to-End QA System

The Dense Table Retriever is part of a two-stage open domain question answering system. It retrieves relevant tables, which are then processed by a reader model to extract the final answers.

```mermaid
flowchart LR
    subgraph "Question Answering Pipeline"
        query["User Query"] --> retriever["Dense Table Retriever"]
        retriever --> topK["Top-K Tables"]
        topK --> reader["Table Reader"]
        reader --> answer["Final Answer"]
    end
    
    subgraph "Implementation Components"
        tableRetrieverExp["table_retriever_experiment.py"]
        createE2E["create_e2e_interactions.py"]
        runTask["run_task_main.py (NQ_RETRIEVAL task)"]
        evalScript["eval_table_retriever.py"]
    end
    
    retriever -.-> tableRetrieverExp
    topK -.-> createE2E
    reader -.-> runTask
    answer -.-> evalScript
```

Sources: [DENSE_TABLE_RETRIEVER.md:207-261]()

### 5.1 Creating Reader Training Data

The top-k tables retrieved by the Dense Table Retriever are used to create training data for the reader model:

1. Create end-to-end interactions using the retrieval results
2. Convert interactions to TF examples for the reader model
3. Fine-tune the reader model on the retrieved tables
4. Evaluate the end-to-end QA system

Sources: [DENSE_TABLE_RETRIEVER.md:211-261]()

## 6. Usage Example

To use the Dense Table Retriever, you typically follow these steps:

1. **Download a pre-trained checkpoint**:
```
retrieval_model_name=tapas_dual_encoder_proj_256_large
gsutil cp "gs://tapas_models/2021_04_27/${retrieval_model_name}.zip" . && unzip "${retrieval_model_name}.zip"
```

2. **Fine-tune on your dataset**:
```
python3 tapas/experiments/table_retriever_experiment.py \
   --do_train \
   --use_tpu \
   --model_dir="${model_dir}" \
   --input_file_train="${data_dir}/tf_examples/train.tfrecord" \
   --bert_config_file="${retrieval_model_name}/bert_config.json" \
   --init_checkpoint="${retrieval_model_name}/model.ckpt" \
   --init_from_single_encoder=false \
   --down_projection_dim=256
```

3. **Generate embeddings for tables and queries**:
```
python3 tapas/experiments/table_retriever_experiment.py \
   --do_predict \
   --model_dir="${model_dir}" \
   --prediction_output_dir="${model_dir}/tables" \
   --input_file_predict="${data_dir}/tf_examples/tables.tfrecord" \
   --bert_config_file="${retrieval_model_name}/bert_config.json" \
   --down_projection_dim=256
```

4. **Evaluate retrieval performance**:
```
python tapas/scripts/eval_table_retriever.py \
 --prediction_files_local=${model_dir}/test/predict_results_${step}.tsv \
 --prediction_files_global=${model_dir}/tables/predict_results_${step}.tsv \
 --retrieval_results_file_path="${model_dir}/test_knn.jsonl"
```

Sources: [DENSE_TABLE_RETRIEVER.md:91-206]()

## 7. Conclusion

The Dense Table Retriever is a powerful system for retrieving relevant tables from a large corpus given a natural language query. It forms an essential component in the TAPAS ecosystem for open domain question answering over tables. By using a dual-encoder architecture with shared weights and optional dimensionality reduction, it provides an efficient way to compute similarity between queries and tables.

The system achieves impressive retrieval performance, particularly when using hard negatives, and enables end-to-end question answering by providing relevant tables to the reader model. The flexibility of the architecture allows for different model sizes and configurations to suit different resource constraints and performance requirements.

---

# Page: MATE: Multi-view Attention

# MATE: Multi-view Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MATE.md](MATE.md)
- [tapas/utils/task_utils.py](tapas/utils/task_utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the MATE (Multi-view Attention for Table Transformer Efficiency) system within TAPAS. MATE is a specialized attention mechanism designed to improve the efficiency of transformer models when processing tabular data. This page covers the core concepts, implementation details, configuration options, and integration with the broader TAPAS architecture. For information about other specialized systems in TAPAS, see [Specialized Systems](#6) or [DoT: Double Transformer](#6.3).

## Core Concepts

MATE is based on a key insight: when processing tabular data, full attention between all tokens may be unnecessary and computationally expensive. Instead, MATE implements a more efficient approach by using specialized attention heads that focus on either row-wise or column-wise relationships.

### Multi-view Attention Mechanism

The fundamental concept of MATE is to separate attention into two distinct "views" of the table:

1. **Column-oriented heads**: Attention heads that only attend to tokens within the same column
2. **Row-oriented heads**: Attention heads that only attend to tokens within the same row

This division allows the model to capture the essential structure of tables while significantly reducing computational complexity.

```mermaid
flowchart LR
    Input["Input Tokens"]
    ColHeads["Column Attention Heads"]
    RowHeads["Row Attention Heads"]
    Output["Output Representations"]
    
    Input --> ColHeads
    Input --> RowHeads
    ColHeads --> Output
    RowHeads --> Output
    
    subgraph "Column-oriented Attention"
        C1["Column 1 Tokens"]
        C2["Column 2 Tokens"]
        C3["Column 3 Tokens"]
        
        C1 <--> C1
        C2 <--> C2
        C3 <--> C3
    end
    
    subgraph "Row-oriented Attention"
        R1["Row 1 Tokens"]
        R2["Row 2 Tokens"]
        R3["Row 3 Tokens"]
        
        R1 <--> R1
        R2 <--> R2
        R3 <--> R3
    end
```

Sources: [MATE.md:6-13]()

## Implementation Approaches

MATE offers multiple implementation approaches with varying trade-offs between accuracy and efficiency:

### 1. Masked Attention

The simplest implementation masks out attention between tokens in different columns and rows. This preserves the original transformer architecture while restricting the attention patterns.

### 2. Headwise Attention

A more refined approach where some heads specialize in row attention and others in column attention, based on a configurable ratio.

### 3. Efficient Implementation

For maximum efficiency, MATE can be implemented in a log-linear fashion by:
- Sorting tokens according to column or row order (depending on head type)
- Bucketing the sorted tokens
- Restricting attention to tokens within the same bucket or adjacent buckets

This approach is inspired by the Reformer architecture and allows MATE to scale efficiently to large tables.

```mermaid
flowchart TB
    subgraph "MATE Efficient Implementation"
        direction TB
        input["Input Sequence"]
        sort["Sort Tokens"]
        bucket["Create Buckets"]
        mask["Apply Attention Mask"]
        attend["Compute Attention"]
        
        input --> sort
        sort --> bucket
        bucket --> mask
        mask --> attend
    end
    
    subgraph "Row Head Processing"
        direction LR
        rowSort["Sort by Row Position"]
        rowBucket["Row-wise Buckets"]
        
        rowSort --> rowBucket
    end
    
    subgraph "Column Head Processing"
        direction LR
        colSort["Sort by Column Position"]
        colBucket["Column-wise Buckets"]
        
        colSort --> colBucket
    end
    
    sort --> rowSort
    sort --> colSort
    rowBucket --> mask
    colBucket --> mask
```

Sources: [MATE.md:10-13]()

## Integration with TAPAS

MATE is integrated into the TAPAS architecture as a specialized attention mechanism within the BERT encoder. It works by modifying how self-attention operates in the transformer layers.

```mermaid
flowchart TB
    subgraph "TAPAS Model"
        direction TB
        input["Input Tokens\n(Table + Question)"]
        embed["Token Embeddings"]
        transLayers["Transformer Layers"]
        output["Contextual Representations"]
        
        input --> embed
        embed --> transLayers
        transLayers --> output
    end
    
    subgraph "Transformer Layer with MATE"
        direction TB
        inProj["Input Projection"]
        mate["MATE Attention"]
        ffn["Feed-Forward Network"]
        outProj["Output Projection"]
        
        inProj --> mate
        mate --> ffn
        ffn --> outProj
    end
    
    transLayers --- inProj
```

Sources: [MATE.md:15-37]()

## Configuration Options

MATE can be configured using several parameters in `tapas_classifier_experiment.py`:

| Parameter | Description | Values |
|-----------|-------------|--------|
| `restrict_attention_mode` | Attention restriction approach | `same_column_or_row`, `headwise_same_column_or_row`, `headwise_efficient` |
| `restrict_attention_bucket_size` | Size of buckets for efficient implementation | Integer (required for `headwise_efficient`) |
| `restrict_attention_header_size` | Size of the first section that will attend to/from everything else | Integer (required for `headwise_efficient`) |
| `restrict_attention_row_heads_ratio` | Proportion of heads focusing on rows vs columns | Float (default: 0.5) |

### Attention Modes

1. **`same_column_or_row`**: Attention from tokens in different columns and rows is masked out.

2. **`headwise_same_column_or_row`**: Row heads mask attention between different rows, and column heads mask attention between different columns. Optional bucket and header parameters can be applied.

3. **`headwise_efficient`**: Similar to `headwise_same_column_or_row` but uses a log-linear implementation by sorting input tokens by column or row order depending on the head type.

Sources: [MATE.md:15-37]()

## Code Structure

MATE is implemented across multiple files in the TAPAS codebase. The main configuration options are exposed through flags in the experiment scripts, while the core implementation is within the model architecture.

```mermaid
classDiagram
    class BERT_Model {
        encoder_layers
        self_attention_mask()
    }
    
    class MATE_Attention {
        restrict_attention_mode
        bucket_size
        header_size
        row_heads_ratio
        compute_attention_mask()
        sort_tokens()
    }
    
    class Attention_Head {
        head_type: "row" or "column"
        compute_attention()
    }
    
    BERT_Model --> MATE_Attention : uses
    MATE_Attention --> Attention_Head : manages
```

Sources: [MATE.md:15-37]()

## Benefits and Performance

MATE offers several key advantages:

1. **Computational Efficiency**: By restricting attention to meaningful row and column patterns, MATE reduces the quadratic complexity of standard self-attention.

2. **Memory Efficiency**: The bucketing and sorting approach in the efficient implementation significantly reduces memory requirements.

3. **Performance Preservation**: Despite the attention restrictions, MATE maintains competitive performance on table understanding tasks by leveraging the inherent structure of tabular data.

## Usage Example

To use MATE in a TAPAS experiment, add the appropriate configuration flags:

```
python tapas/experiments/tapas_classifier_experiment.py \
  --restrict_attention_mode=headwise_efficient \
  --restrict_attention_bucket_size=32 \
  --restrict_attention_header_size=16 \
  --restrict_attention_row_heads_ratio=0.5 \
  [other TAPAS parameters]
```

Sources: [MATE.md:15-37]()

## Research Context

MATE was introduced in the paper ["MATE: Multi-view Attention for Table Transformer Efficiency"](https://arxiv.org/abs/2109.04312) published at EMNLP 2021. The approach draws inspiration from the Reformer architecture (Kitaev et al., 2020) and adapts efficient attention mechanisms specifically for tabular data processing.

Sources: [MATE.md:1-4](), [MATE.md:45-47]()

---

# Page: DoT: Double Transformer

# DoT: Double Transformer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOT.md](DOT.md)
- [notebooks/retrieval_predictions.ipynb](notebooks/retrieval_predictions.ipynb)

</details>



## Purpose and Scope

This document explains the DoT (Double Transformer) architecture, a specialized variant of TAPAS designed for efficient table processing in NLP tasks. DoT achieves computational efficiency while maintaining high accuracy by using a dual-transformer approach that first prunes the input sequence and then processes the reduced token set.

For information about other specialized systems in TAPAS, see [Specialized Systems](#6) or [MATE: Multi-view Attention](#6.2) for a related approach to efficient table processing.

Sources: [DOT.md:1-5]()

## Architecture Overview

DoT introduces a novel architecture consisting of two transformer models working in sequence:

1. **Pruning Transformer**: A smaller model that selects a subset of input tokens
2. **Task-specific Transformer**: A larger model that processes only the selected tokens

This design addresses the quadratic complexity challenge of transformer models when dealing with large tables by reducing the effective sequence length.

```mermaid
flowchart LR
    subgraph "Full Input Sequence (1024 tokens)"
        Input["Table + Query Input"]
    end
    
    subgraph "Pruning Stage"
        PruningTransformer["Pruning Transformer"]
        TokenSelection["Token Selection Layer"]
    end
    
    subgraph "Task Processing Stage"
        TaskTransformer["Task-specific Transformer"]
        TaskOutput["Task Output\n(Answer, Classification, etc.)"]
    end
    
    Input --> PruningTransformer
    PruningTransformer --> TokenSelection
    TokenSelection --> |"Pruned Sequence\n(256 tokens)"| TaskTransformer
    TaskTransformer --> TaskOutput
```

Diagram: DoT Architecture Flow

Sources: [DOT.md:4-6]()

## Key Components

### Pruning Transformer

The pruning transformer's role is to intelligently select the most relevant tokens from the input sequence. It typically:

- Processes the full input sequence (up to 1024 tokens)
- Uses a smaller model size (small or medium BERT variants)
- Outputs token importance scores
- Selects the top-K tokens (typically 256) to pass to the next stage

The pruning is configured through a protocol buffer definition that specifies parameters such as maximum token count and selection methods.

### Task-specific Transformer

The task-specific transformer:

- Processes only the pruned subset of tokens (typically 256)
- Uses a larger model size for better performance
- Is fine-tuned for specific downstream tasks (question answering, fact verification, etc.)
- Produces the final output for the given task

### DoT Variants

DoT comes in different configurations based on the transformer sizes and pruning strategies:

```mermaid
graph TD
    subgraph "DoT Variants"
        HEM-DoT["HEM-1024->DoT(s-256->l)"]
        CC-C-DoT["CC-1024->C-DoT(m-256->l)"]
    end
    
    subgraph "Notation Explanation"
        direction LR
        HEM["HEM: Heuristic Exact Match"]
        CC["CC: Cell Concatenation"]
        S["s: small transformer"]
        M["m: medium transformer"]
        L["l: large transformer"]
        C["C: Column-wise attention"]
        Nums["Numbers: token counts"]
    end
    
    HEM-DoT --> |"Used for"| WikiSQL["WikiSQL & TABFACT tasks"]
    CC-C-DoT --> |"Used for"| WikiTQ["WikiTQ task"]
```

Diagram: DoT Variants and Their Components

Sources: [DOT.md:7-14]()

## Performance and Efficiency

DoT models achieve a balance between accuracy and computational efficiency:

| Dataset  | Model                    | Accuracy   | Best  | NPE/s |
|----------|--------------------------| ---------- | ----- | ------|
| WikiSQL  | HEM-1024->DoT(s-256->l)  | 85.3±0.4   | 85.76 | 1250  |
| TABFACT  | HEM-1024->DoT(s-256->l)  | 81.6±0.3   | 81.74 | 1300  |
| WikiTQ   | CC-1024->C-DoT(m-256->l) | 50.1±0.5   | 50.14 | 950   |

*NPE/s: Number of Processed Examples per second, a measure of computational efficiency*

Sources: [DOT.md:9-14]()

## Training Process

Training a DoT model involves several distinct steps:

```mermaid
flowchart TD
    PretrainPruning["1. Pre-train Pruning Transformer"]
    PretrainTask["2. Pre-train Task-specific Transformer"]
    GenData["3. Generate Reduced-Length Data\n(HEM or CC methods)"]
    CreateConfig["4. Create Pruning Configuration"]
    FineTune["5. Joint Fine-tuning\nof both transformers"]
    
    PretrainPruning --> GenData
    PretrainTask --> GenData
    GenData --> CreateConfig
    CreateConfig --> FineTune
```

Diagram: DoT Training Pipeline

Sources: [DOT.md:15-21]()

### 1. Pre-training

Both transformers are initialized with models pre-trained with:
- Masked Language Modeling
- Intermediate pretraining
- SQA (Sequential Question Answering) fine-tuning

This established foundation enhances the model's understanding of table structures before task-specific training.

Sources: [DOT.md:22-24]()

### 2. Data Generation

Before training, input data is processed to reduce sequence length to 1024 tokens using one of two heuristics:

- **Heuristic Exact Match (HEM)**: Prioritizes cells that exactly match query terms
- **Cell Concatenation (CC)**: Combines cells when appropriate to reduce the input size

This reduced data is then used for both training and evaluation.

Sources: [DOT.md:25-41]()

### 3. Pruning Configuration

A configuration file (following the `table_pruning.proto` format) defines how the pruning transformer should operate:

- Maximum number of tokens to select (typically 256)
- Selection method (e.g., TOP_K)
- Model size and initialization checkpoint
- Other transformer parameters

Example configuration for a small pruning transformer selecting 256 tokens:

```
max_num_tokens: 256
tapas{
  selection: TOKENS
  loss: {
    unsupervised: {regularization:NONE}
    train: {selection_fn: TOP_K}
    eval: {selection_fn: TOP_K}
  }
  reset_position_index_per_cell: true
  bert_config_file: "${TAPAS_S_CHECK_POINT}/bert_config.json"
  bert_init_checkpoint: "${TAPAS_S_CHECK_POINT}/model.ckpt"
}
```

Sources: [DOT.md:42-66]()

### 4. Fine-tuning

The final step is to jointly fine-tune both transformers together on the specific downstream task (WikiSQL, TABFACT, or WTQ). This allows the pruning transformer to learn which tokens are most relevant for the task-specific transformer to process.

The fine-tuning process uses the standard TAPAS `run_task_main.py` script with additional configuration for the pruning transformer.

Sources: [DOT.md:67-80]()

## DoT Integration with TAPAS

The DoT architecture integrates with the core TAPAS model by extending its table processing capabilities:

```mermaid
graph TD
    subgraph "TAPAS Core Components"
        BERTEncoder["BERT Encoder"]
        TableEmbed["Table Embedding Layer"]
        CellSelection["Cell Selection Module"]
        Aggregation["Aggregation Module"]
    end
    
    subgraph "DoT Extension"
        PruningTrans["Pruning Transformer"]
        TokenSelect["Token Selection"]
        TaskTrans["Task Transformer"]
    end
    
    Input["Table + Query Input"] --> PruningTrans
    PruningTrans --> TokenSelect
    TokenSelect --> TaskTrans
    
    TaskTrans --> BERTEncoder
    BERTEncoder --> TableEmbed
    TableEmbed --> CellSelection
    TableEmbed --> Aggregation
    
    CellSelection --> Answer["Final Answer"]
    Aggregation --> Answer
```

Diagram: DoT Integration with TAPAS Core Components

Sources: [DOT.md:1-14]()

## Usage Examples

To use a pre-trained DoT model for inference, you would follow the standard TAPAS prediction workflow but include the table pruning configuration file to enable the double transformer architecture.

For WikiSQL and TABFACT tasks, the recommended model is `HEM-1024->DoT(s-256->l)`, while for WikiTQ, the recommended model is `CC-1024->C-DoT(m-256->l)`. Pre-trained models are available in the TAPAS model repository.

Sources: [DOT.md:9-14]()

## Conclusion

DoT represents an important advancement in making transformer-based table processing more efficient. By using a two-stage approach with pruning, it significantly reduces the computational requirements while maintaining high accuracy across various table understanding tasks.

The double transformer approach addresses the quadratic complexity problem of attention mechanisms when dealing with long sequences, making it particularly valuable for processing large tables with many rows and columns.

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOT.md](DOT.md)
- [notebooks/retrieval_predictions.ipynb](notebooks/retrieval_predictions.ipynb)
- [notebooks/sqa_predictions.ipynb](notebooks/sqa_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb](notebooks/tabfact_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb](notebooks/wtq_predictions.ipynb)

</details>



This page provides practical examples of using the TAPAS framework to solve table understanding tasks. It demonstrates how to use pre-trained TAPAS models for question answering over tables, fact verification, and table retrieval through ready-to-use Jupyter notebooks.

For information about the core architecture of TAPAS, see [Core Architecture](#2). For details on specialized systems built on top of TAPAS, see [Specialized Systems](#6).

## Overview of Example Applications

TAPAS provides several example applications in the form of Jupyter notebooks that demonstrate how to use pre-trained models for different table understanding tasks:

1. **Question Answering Applications**:
   - Sequential Question Answering (SQA)
   - WikiTableQuestions (WTQ)
   - Table Fact Verification (TabFact)

2. **Table Retrieval Applications**:
   - Dense Table Retriever (retrieving relevant tables for a query)
   - End-to-end Question Answering with Table Retrieval

```mermaid
graph TD
    subgraph "Example Application Workflow"
        A["Load Pre-trained Model"] --> B["Prepare Table and Questions"]
        B --> C["Convert to TF Examples"]
        C --> D["Run Prediction"]
        D --> E["Process and Display Results"]
    end
```

Sources: [notebooks/sqa_predictions.ipynb](), [notebooks/wtq_predictions.ipynb](), [notebooks/tabfact_predictions.ipynb]()

## Running Example Notebooks

All example notebooks follow a similar pattern:

1. Install the TAPAS package
2. Download pre-trained model checkpoints
3. Prepare tables and queries
4. Convert to TensorFlow examples
5. Run prediction
6. Process and display results

The examples can be run directly in Google Colab by clicking the "Open in Colab" button at the top of each notebook.

```mermaid
graph LR
    subgraph "Code Entity to Notebook Mapping"
        TapasClassifier["TAPAS Classifier Model"] --> SQA["sqa_predictions.ipynb"]
        TapasClassifier --> WTQ["wtq_predictions.ipynb"]
        TapasClassifier --> TabFact["tabfact_predictions.ipynb"]
        
        TableRetriever["Dense Table Retriever"] --> Retrieval["retrieval_predictions.ipynb"]
        ReaderModel["TAPAS Reader Model"] --> Retrieval
        
        TFExampleUtils["tf_example_utils.py"] --> SQA
        TFExampleUtils --> WTQ
        TFExampleUtils --> TabFact
        TFExampleUtils --> Retrieval
        
        PredictionUtils["prediction_utils.py"] --> SQA
        PredictionUtils --> WTQ
        PredictionUtils --> TabFact
        PredictionUtils --> Retrieval
    end
```

Sources: [notebooks/sqa_predictions.ipynb](), [notebooks/wtq_predictions.ipynb](), [notebooks/tabfact_predictions.ipynb](), [notebooks/retrieval_predictions.ipynb]()

## Question Answering Applications

### Sequential Question Answering (SQA)

The SQA example demonstrates how to use TAPAS for answering sequential questions about a table, where follow-up questions may refer to previous questions and answers.

#### Example Usage

The notebook loads a TAPAS model fine-tuned on the SQA dataset and uses it to answer questions about a Formula 1 race results table:

```
Initial Question: "what were the drivers names?"
Follow-up: "of these, which points did patrick carpentier and bruno junqueira score?"
Follow-up: "who scored higher?"
```

The model selects the relevant cells from the table to answer each question, handling the context from previous questions.

#### Key Components

1. Model loading: Downloads a pre-trained checkpoint from Google Storage
2. Data conversion: Converts tables and questions to the format required by TAPAS
3. Prediction: Runs the model to select cells that answer the question
4. Result visualization: Displays the table with highlighted answers

```python
def predict(table_data, queries):
  table = [list(map(lambda s: s.strip(), row.split("|"))) 
           for row in table_data.split("\n") if row.strip()]
  examples = convert_interactions_to_examples([(table, queries)])
  # ... run prediction ...
  # ... process results ...
  return all_coordinates
```

Sources: [notebooks/sqa_predictions.ipynb:228-306]()

### WikiTableQuestions (WTQ)

The WTQ example shows how to use TAPAS for answering complex questions that may require aggregation operations over table cells.

#### Example Usage

The notebook demonstrates answering questions that require different types of reasoning:

```
Question: "Who are the drivers with 87 laps?"
Question: "Sum of laps for team Walker Racing?"
Question: "Average grid for the drivers with less than 80 laps?"
```

The model can select cells and perform aggregation operations (SUM, AVERAGE, COUNT) to answer these questions.

#### Key Components

The WTQ example uses a more advanced model that includes aggregation capabilities:

```python
def aggregation_to_string(index):
  if index == 0:
    return "NONE"
  if index == 1:
    return "SUM"
  if index == 2:
    return "AVERAGE"
  if index == 3:
    return "COUNT"
  raise ValueError(f"Unknown index: {index}")
```

Sources: [notebooks/wtq_predictions.ipynb:274-283]()

### Table Fact Verification (TabFact)

The TabFact example demonstrates how to use TAPAS for verifying whether statements about a table are supported or refuted by the table content.

#### Example Usage

The notebook shows how to verify statements about a table:

```
Statement: "The most frequently occurring number of events is 4"
Statement: "The most frequently occurring number of events is 3"
```

The model classifies each statement as either SUPPORTS or REFUTES based on the table content.

#### Key Components

The TabFact example uses a classifier that predicts whether a statement is supported by the table:

```python
supported = int(row["pred_cls"])
score = float(row["logits_cls"])
if supported:
  print("> SUPPORTS:", queries[position])
else:
  print("> REFUTES:", queries[position])
```

Sources: [notebooks/tabfact_predictions.ipynb:301-309]()

## Table Retrieval Applications

### Dense Table Retriever

The table retrieval example demonstrates an end-to-end pipeline for retrieving relevant tables for a query and then answering questions using those tables.

```mermaid
flowchart LR
    subgraph "TAPAS Table Retrieval Pipeline"
        Query["Query Input"] --> DualEncoder["Dual Encoder\ntapas_retriever"]
        Tables["Table Corpus"] --> DualEncoder
        DualEncoder --> Embeddings["Query & Table\nEmbeddings"]
        Embeddings --> NearestNeighbors["Nearest Neighbors\nSearch"]
        NearestNeighbors --> RelevantTables["Relevant Tables"]
        RelevantTables --> ReaderModel["Reader Model\ntapas_reader"]
        Query --> ReaderModel
        ReaderModel --> Answer["Final Answer"]
    end
```

Sources: [notebooks/retrieval_predictions.ipynb]()

#### Example Usage

The notebook shows a complete pipeline:

1. First, it encodes a question using the retriever model
2. It finds the most relevant tables in a corpus using similarity search
3. Then it uses the reader model to extract answers from these tables

```python
# Example query processing
def predict():
  # ... prediction code ...
  print("query >", query_text)
  print("            > table id: ", table_id)
  print("            > table prediction score: ", row["logits_cls"])
  # ... display answers ...
```

Sources: [notebooks/retrieval_predictions.ipynb:274-311]()

#### Key Components

1. **Dual Encoder**: Uses embeddings to represent queries and tables in the same space
2. **Nearest Neighbors Search**: Finds tables most similar to the query
3. **Reader Model**: Extracts answers from the retrieved tables

```python
def get_nearest_neighbors(num_neighbors):
  queries_pred = eval_table_retriever_utils.read_queries("results/nq_retrieval/model/queries/predict_results_0.tsv")
  tables = eval_table_retriever_utils.read_tables("results/nq_retrieval/model/tables.tsv", make_tables_unique=False)
  index = eval_table_retriever_utils.build_table_index(tables)
  similarities, neighbors = eval_table_retriever_utils._retrieve(queries_pred, index)
  # ... processing results ...
  return selected_tables
```

Sources: [notebooks/retrieval_predictions.ipynb:231-246]()

## Using DoT with Example Applications

The Double Transformer (DoT) is an efficient variant of TAPAS designed for faster processing of tables. It can be used with the same example applications but offers improved speed.

### DoT Architecture for Table Tasks

DoT uses a two-stage approach:
1. A pruning transformer that selects the most relevant 256 tokens
2. A task-specific transformer that processes these tokens to solve the task

```mermaid
flowchart LR
    subgraph "DoT Architecture"
        Input["Input Table\n(1024 tokens)"] --> PruningTransformer["Pruning Transformer\n(Small/Medium)"]
        PruningTransformer --> Selection["Token Selection\n(256 tokens)"]
        Selection --> TaskTransformer["Task Transformer\n(Large)"]
        TaskTransformer --> Output["Task Output\n(Answer/Classification)"]
    end
```

Sources: [DOT.md]()

### Available DoT Models

DoT can be used for the same tasks as standard TAPAS models with significant speed improvements:

| Task     | Model                    | Speed (NPE/s) |
|----------|--------------------------|---------------|
| WikiSQL  | HEM-1024->DoT(s-256->l)  | 1250          |
| TabFact  | HEM-1024->DoT(s-256->l)  | 1300          |
| WikiTQ   | CC-1024->C-DoT(m-256->l) | 950           |

Sources: [DOT.md:9-14]()

To use DoT with the example applications, you would follow the same workflow but use the DoT checkpoint instead of the standard TAPAS checkpoint.

## Conclusion

The example applications demonstrate the capabilities of TAPAS for various table understanding tasks. The Jupyter notebooks provide a convenient way to get started with these applications, allowing users to quickly see how TAPAS works on real-world examples.

For more detailed information about specific tasks or components, refer to the corresponding wiki pages such as [Task Execution System](#4) and [Training and Optimization](#5).

---

# Page: Question Answering Applications

# Question Answering Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/sqa_predictions.ipynb](notebooks/sqa_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb](notebooks/tabfact_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb](notebooks/wtq_predictions.ipynb)

</details>



## Purpose and Scope

This page documents the practical applications of TAPAS for question answering and fact verification tasks over tabular data. It covers how to use pre-trained TAPAS models to answer questions about tables for various tasks, including Sequential Question Answering (SQA), WikiTable Questions (WTQ), and Table Fact Verification (TabFact). 

For information about the underlying model architecture, see [Core Architecture](#2) and [TAPAS Model Design](#2.1). For details on training your own models, see [Training and Optimization](#5) and [Fine-tuning Process](#5.3).

## Supported Question Answering Tasks

TAPAS supports three main question answering tasks over tables, each requiring different capabilities:

```mermaid
graph TD
    subgraph "TAPAS Model Capabilities"
        CellSelection["Cell Selection"]
        Aggregation["Aggregation Operations"]
        Classification["Classification"]
    end
    
    subgraph "Task Applications"
        SQA["Sequential QA (SQA)"]
        WTQ["WikiTable Questions (WTQ)"]
        TabFact["Table Fact Verification (TabFact)"]
    end
    
    CellSelection --> SQA
    CellSelection --> WTQ
    Aggregation --> WTQ
    Classification --> TabFact
```

Sources:
- [notebooks/sqa_predictions.ipynb](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)

### Sequential Question Answering (SQA)

SQA involves answering a sequence of related questions about a table, where context from previous questions is needed to correctly answer later questions. The model needs to identify the relevant cells in the table.

Example query sequence:
```
Q1: "What were the drivers names?"
Q2: "Of these, which points did Patrick Carpentier and Bruno Junqueira score?"
Q3: "Who scored higher?"
```

### WikiTable Questions (WTQ)

WTQ involves answering standalone questions about tables from Wikipedia. These questions often require numerical reasoning or aggregation operations (counting, summing, averaging).

Example queries:
```
Q1: "Who are the drivers with 87 laps?"
Q2: "Sum of laps for team Walker Racing?"
Q3: "Average grid for the drivers with less than 80 laps?"
```

### Table Fact Verification (TabFact)

TabFact determines whether a statement about a table is supported or refuted by the table content. This is a binary classification task.

Example statements:
```
S1: "The most frequently occurring number of events is 4"
S2: "The most frequently occurring number of events is 3"
```

## Prediction Pipeline Architecture

All question answering applications use a common prediction pipeline with task-specific components:

```mermaid
flowchart LR
    Table["Table Data"] --> Interaction["interaction_pb2.Interaction"]
    Question["Question Text"] --> Interaction
    Interaction --> NumericAnnotation["number_annotation_utils.add_numeric_values()"]
    NumericAnnotation --> TFConversion["tf_example_utils.ToClassifierTensorflowExample.convert()"]
    TFConversion --> TFExample["TF Example"]
    TFExample --> TapasModel["TAPAS Model"]
    TapasModel --> RawPrediction["Raw Prediction"]
    RawPrediction --> Coordinates["answer_coordinates"]
    RawPrediction --> Aggregation["pred_aggr (WTQ)"]
    RawPrediction --> Classification["pred_cls (TabFact)"]
    Coordinates --> CellValues["Cell Values"]
    CellValues --> FinalAnswer["Final Answer"]
    Aggregation --> AggregationOperation["Aggregation Operation"]
    AggregationOperation --> FinalAnswer
    Classification --> FinalAnswer
```

Sources:
- [notebooks/sqa_predictions.ipynb:247-266](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb:248-267](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb:248-267](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)

### Common Processing Components

All three QA tasks share the following key processing components:

1. **Interaction Conversion**: Converting table and question data into `interaction_pb2.Interaction` objects
2. **Numeric Annotation**: Adding numeric interpretations to cells using `number_annotation_utils.add_numeric_values`
3. **TF Example Creation**: Converting to TensorFlow examples using `tf_example_utils.ToClassifierTensorflowExample`
4. **Model Prediction**: Running the TAPAS model using `run_task_main.py`
5. **Result Processing**: Task-specific processing of model predictions

## Task-Specific Implementations

### SQA Implementation

The SQA task focuses on cell selection without aggregation operations:

```mermaid
sequenceDiagram
    participant User
    participant CONV as "convert_interactions_to_examples()"
    participant TAPAS as "tapas_sqa_model"
    participant PROC as "prediction_utils"
    
    User->>CONV: Table + Sequential Questions
    CONV->>TAPAS: TF Examples
    TAPAS->>PROC: parse_coordinates()
    PROC->>User: Cell Values as Answers
```

Sources:
- [notebooks/sqa_predictions.ipynb:276-306](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)

### WTQ Implementation

WTQ extends the basic pipeline with aggregation handling:

```mermaid
sequenceDiagram
    participant User
    participant CONV as "convert_interactions_to_examples()"
    participant TAPAS as "tapas_wtq_model"
    participant PROC as "aggregation_to_string()"
    
    User->>CONV: Table + Question
    CONV->>TAPAS: TF Examples
    TAPAS->>PROC: Cell Coordinates + pred_aggr
    Note over PROC: Convert aggregation index to operation
    PROC->>User: Final Answer (with aggregation if applicable)
```

The WTQ model supports multiple aggregation operations:
- NONE (0): Direct cell selection
- SUM (1): Sum of selected cell values
- AVERAGE (2): Average of selected cell values
- COUNT (3): Count of selected cells

Sources:
- [notebooks/wtq_predictions.ipynb:274-323](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)

### TabFact Implementation

The TabFact pipeline focuses on classification:

```mermaid
sequenceDiagram
    participant User
    participant CONV as "convert_interactions_to_examples()"
    participant TAPAS as "tapas_tabfact_model"
    participant PROC as "Result Processor"
    
    User->>CONV: Table + Statement
    CONV->>TAPAS: TF Examples
    TAPAS->>PROC: pred_cls (0/1)
    PROC->>User: "REFUTES" or "SUPPORTS"
```

The TabFact model outputs a binary classification:
- 0: Statement is refuted by the table
- 1: Statement is supported by the table

Sources:
- [notebooks/tabfact_predictions.ipynb:302-309](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)

## Using Pre-trained Models

TAPAS provides pre-trained models for each question answering task:

| Task    | Model Path                                          | Features                        |
|---------|----------------------------------------------------|---------------------------------|
| SQA     | gs://tapas_models/2020_04_21/tapas_sqa_base.zip    | Cell selection                  |
| WTQ     | gs://tapas_models/2020_08_05/tapas_wtq_wikisql_sqa_masklm_medium_reset.zip | Cell selection + Aggregation |
| TabFact | gs://tapas_models/2020_10_07/tapas_tabfact_inter_masklm_medium_reset.zip | Classification               |

Sources:
- [notebooks/sqa_predictions.ipynb:138](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb:138-139](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb:138-139](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)

### Model Configuration

Setting up the model requires specific configurations:

```python
config = tf_example_utils.ClassifierConversionConfig(
    vocab_file=vocab_file,
    max_seq_length=max_seq_length,
    max_column_id=max_seq_length,
    max_row_id=max_seq_length,
    strip_column_names=False,
    add_aggregation_candidates=False,
)
```

For WTQ and TabFact, additional configuration flags are needed:
- `reset_position_index_per_cell`: Improves numerical reasoning capabilities

Sources:
- [notebooks/sqa_predictions.ipynb:236-244](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb:238-246](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb:238-246](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)

## Practical Example: Step-by-Step Process

Here's how to use TAPAS for question answering in practice:

```mermaid
flowchart TD
    Install["1. Install TAPAS package"] --> Download["2. Download pre-trained model"]
    Download --> ParseTable["3. Parse table data"]
    ParseTable --> CreateQuestions["4. Prepare questions"]
    CreateQuestions --> ConvertData["5. Convert to interactions"]
    ConvertData --> GenerateTF["6. Generate TF examples"]
    GenerateTF --> RunModel["7. Run TAPAS model"]
    RunModel --> ProcessResults["8. Process results"]
    ProcessResults --> DisplayAnswers["9. Display answers"]
```

### Code Walkthrough

1. **Setup and dependencies**
   ```python
   from tapas.utils import tf_example_utils
   from tapas.protos import interaction_pb2
   from tapas.utils import number_annotation_utils
   from tapas.scripts import prediction_utils
   ```

2. **Core interaction conversion function**
   ```python
   def convert_interactions_to_examples(tables_and_queries):
     """Converts tables and queries to TF examples via interaction protos."""
     # Create interaction protobuf
     # Add numeric annotations
     # Convert to TF Examples
   ```

3. **Prediction function**
   ```python
   def predict(table_data, queries):
     """Runs prediction for a table and queries."""
     # Parse table
     # Convert to examples
     # Run model
     # Process results
   ```

Sources:
- [notebooks/sqa_predictions.ipynb:247-306](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb:248-323](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb:248-310](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)

## Example Notebooks

TAPAS provides example notebooks for each question answering task, demonstrating the complete workflow from table input to answer extraction:

1. **SQA Notebook**: [notebooks/sqa_predictions.ipynb](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)
   - Demonstrates sequential question answering
   - Shows how to handle context-dependent questions

2. **WTQ Notebook**: [notebooks/wtq_predictions.ipynb](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)
   - Demonstrates aggregation operations
   - Shows how to interpret aggregation results

3. **TabFact Notebook**: [notebooks/tabfact_predictions.ipynb](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)
   - Demonstrates fact verification
   - Shows how to interpret classification results

## Troubleshooting

Common issues when using TAPAS for question answering:

1. **Table Size Limits**: TAPAS has a maximum sequence length, typically 512 tokens. Large tables may be truncated.

2. **Numeric Handling**: Ensure numbers in tables are properly formatted for accurate numeric reasoning.

3. **Model Selection**: Different tasks require different pre-trained models. Using the wrong model will lead to poor results.

4. **Table Format**: Table data needs to be properly formatted with clear column headers.

Sources:
- [notebooks/sqa_predictions.ipynb:236-244](https://github.com/google-research/tapas/blob/master/notebooks/sqa_predictions.ipynb)
- [notebooks/wtq_predictions.ipynb:248-267](https://github.com/google-research/tapas/blob/master/notebooks/wtq_predictions.ipynb)
- [notebooks/tabfact_predictions.ipynb:248-267](https://github.com/google-research/tapas/blob/master/notebooks/tabfact_predictions.ipynb)

## Conclusion

TAPAS provides a versatile framework for table-based question answering and fact verification. With the appropriate pre-trained model, it can handle a variety of table understanding tasks ranging from simple cell selection to complex aggregation operations and statement verification.

The prediction pipeline is consistent across different tasks, making it easy to adapt TAPAS to different question answering scenarios while leveraging its powerful table understanding capabilities.

---

# Page: Table Retrieval Applications

# Table Retrieval Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DENSE_TABLE_RETRIEVER.md](DENSE_TABLE_RETRIEVER.md)
- [DOT.md](DOT.md)
- [notebooks/retrieval_predictions.ipynb](notebooks/retrieval_predictions.ipynb)
- [tapas/experiments/table_retriever_experiment.py](tapas/experiments/table_retriever_experiment.py)

</details>



This document describes how to use TAPAS for table retrieval applications, specifically the Dense Table Retriever system which enables open-domain question answering over tables. For information about question answering over known tables, see [Question Answering Applications](#7.1).

## 1. Overview

The Dense Table Retriever is a dual encoder architecture that enables efficient semantic search over large collections of tables. It was introduced in the paper "Open Domain Question Answering over Tables via Dense Retrieval" and serves as the first stage in a two-stage pipeline for answering questions using tables from a large corpus.

The system addresses the challenge of finding relevant tables from a corpus containing thousands or millions of tables, making it possible to answer questions without knowing in advance which table contains the answer.

### Key Components

1. **Dual Encoder**: Encodes questions and tables into dense vector representations
2. **Table Corpus**: Collection of tables indexed for retrieval
3. **Retrieval Module**: Finds the most relevant tables using vector similarity
4. **Reader Model**: Processes the retrieved tables to extract answers

### Diagram: Table Retrieval Pipeline

```mermaid
flowchart LR
    NLQ["Natural Language Question"] --> QueryEncoder["Query Encoder"]
    
    subgraph "Table Corpus Processing (Offline)"
        TableDB["Table Database"] --> TableEncoder["Table Encoder"]
        TableEncoder --> TableRepDB["Table Embeddings\nDatabase"]
    end
    
    subgraph "Query Processing (Online)"
        QueryEncoder --> QueryRep["Query Embedding"]
        QueryRep --> RetrievalModule["Retrieval Module\ntable_retriever_experiment.py"]
        TableRepDB --> RetrievalModule
        RetrievalModule --> RetrievedTables["Top-K Tables"]
        RetrievedTables --> ReaderModel["Reader Model\nNQ_RETRIEVAL task"]
        ReaderModel --> Answer["Final Answer"]
    end
```

Sources: [DENSE_TABLE_RETRIEVER.md:76-89](), [tapas/experiments/table_retriever_experiment.py:15-16]()

## 2. Dense Table Retriever Architecture

The retriever uses a dual encoder architecture where both the question and table are encoded independently, allowing for efficient retrieval without having to run expensive cross-attention between the question and each candidate table.

### Diagram: Dual Encoder Architecture

```mermaid
flowchart TD
    subgraph "Question Encoder"
        q_input["Question Input"] --> q_bert["TAPAS Encoder"]
        q_bert --> q_rep["Question Representation"]
        q_rep --> down_proj_q["Down Projection\n(Optional)"]
    end
    
    subgraph "Table Encoder"
        t_input["Table Input"] --> t_bert["TAPAS Encoder"]
        t_bert --> t_rep["Table Representation"]
        t_rep --> down_proj_t["Down Projection\n(Optional)"]
    end
    
    down_proj_q --> sim["Similarity Score\n(Dot Product)"]
    down_proj_t --> sim
```

Sources: [tapas/experiments/table_retriever_experiment.py:84-91](), [DENSE_TABLE_RETRIEVER.md:14-21]()

### Model Variations

The Dense Table Retriever comes in several variations:

1. **Model Size**: TINY, SMALL, MEDIUM, or LARGE
2. **Down Projection**: Whether to project embeddings to a lower dimension (e.g., 256)
3. **Hard Negatives**: Whether the model was trained with hard negative examples

The down projection component is particularly important for efficiency, as it reduces the dimensionality of the embeddings while preserving their semantic similarity properties.

```mermaid
graph TD
    subgraph "RetrieverConfig"
        config["table_retriever_model.RetrieverConfig"] --> params["Key Parameters:"]
        params --> bert_cfg["bert_config"]
        params --> init_ckpt["init_checkpoint"]
        params --> down_proj["down_projection_dim"]
        params --> init_single["init_from_single_encoder"]
        params --> mask_tables["mask_repeated_tables"]
        params --> mask_questions["mask_repeated_questions"]
        params --> ignore_content["ignore_table_content"]
    end
    
    subgraph "Model Variants"
        models["Available Models"] --> model_size["Model Size:\nTINY/SMALL/MEDIUM/LARGE"]
        models --> projection["Down Projection:\n0 or 256 dimensions"]
        models --> negatives["Hard Negatives:\nYes/No"]
    end
```

Sources: [tapas/experiments/table_retriever_experiment.py:212-229](), [DENSE_TABLE_RETRIEVER.md:7-21]()

## 3. Retrieval Process

The retrieval process consists of several stages, from training to deployment.

### Pre-training and Fine-tuning Flow

```mermaid
flowchart LR
    Pretrain["Pre-train Model"] --> FineTune["Fine-tune on NQ Tables"]
    FineTune --> EvalBest["Select Best Checkpoint"]
    EvalBest --> GlobalPred["Generate Global Table Embeddings"]
    GlobalPred --> Retrieve["Retrieval Metrics & KNN"]
    
    subgraph "Fine-tuning"
        CreateData["Create Retrieval Data"] --> TrainDual["Train Dual Encoder"]
        TrainDual --> EvalModel["Evaluate on Dev Set"]
    end
```

Sources: [DENSE_TABLE_RETRIEVER.md:76-89](), [DENSE_TABLE_RETRIEVER.md:91-151]()

### Data Processing Pipeline

The data processing pipeline for table retrieval involves converting natural language questions and tables into TensorFlow examples suitable for the dual encoder model.

```mermaid
flowchart LR
    subgraph "Data Preparation"
        rawData["Raw Tables & Questions"] --> interact["Interactions Proto"]
        interact --> tfExamp["TF Examples\n(create_retrieval_data_main.py)"]
    end
    
    subgraph "Training"
        tfExamp --> modelTrain["table_retriever_experiment.py\ntrain_input_fn"]
        modelTrain --> trainedModel["Trained Dual Encoder"]
    end
    
    subgraph "Inference"
        query["Query"] --> queryEmbed["Query Embedding"]
        tables["Table Corpus"] --> tableEmbed["Table Embeddings"]
        queryEmbed --> vecSim["Vector Similarity Search"]
        tableEmbed --> vecSim
        vecSim --> topK["Top-K Tables"]
    end
```

Sources: [DENSE_TABLE_RETRIEVER.md:100-134](), [notebooks/retrieval_predictions.ipynb:150-152]()

## 4. Using the Table Retriever

This section demonstrates how to use the pre-trained table retriever models for your own applications.

### Available Pre-trained Models

The TAPAS project provides several pre-trained models for table retrieval with varying sizes and configurations. Below are some of the key models:

| Model Size | Fine-tuned on NQ | Hard Negatives | Down Project | Recall@1 | Recall@10 | Recall@50 |
|------------|------------------|----------------|--------------|----------|-----------|-----------|
| LARGE      | Yes              | Yes            | 256          | 44.2     | 81.8      | 92.3      |
| MEDIUM     | Yes              | Yes            | 256          | 44.9     | 79.8      | 91.1      |
| SMALL      | Yes              | Yes            | 256          | 41.8     | 77.1      | 89.9      |
| TINY       | Yes              | Yes            | 256          | 22.2     | 61.3      | 78.9      |

Sources: [DENSE_TABLE_RETRIEVER.md:7-21]()

### Example Application Flow

Here's a step-by-step guide for using the table retriever:

1. **Set up the model directory and load pre-trained checkpoints**
2. **Extract query embeddings using the query encoder**
3. **Find nearest table neighbors using similarity search**
4. **Pass the retrieved tables to the reader model to extract answers**

```mermaid
sequenceDiagram
    participant User
    participant Retriever as "Table Retriever"
    participant Reader as "Reader Model"
    participant Tables as "Table Corpus"
    
    User->>Retriever: Submit Query
    Retriever->>Retriever: Encode Query
    Retriever->>Tables: Vector Similarity Search
    Tables->>Retriever: Return Top-K Tables
    Retriever->>Reader: Pass Query + Top Tables
    Reader->>Reader: Extract Answer
    Reader->>User: Return Answer
```

Sources: [notebooks/retrieval_predictions.ipynb:29-75](), [DENSE_TABLE_RETRIEVER.md:188-206]()

### Integration with NQ Reader

The Dense Table Retriever is designed to work seamlessly with the NQ Reader model to form a complete end-to-end question answering system over tables.

```mermaid
flowchart TD
    query["User Query"] --> retriever["Dense Table Retriever\n(tapas_nq_hn_retriever_*.zip)"]
    tableCorpus["Table Corpus"] --> retriever
    retriever --> topK["Top-K Retrieved Tables"]
    query --> reader["NQ Reader\n(tapas_nq_hn_reader_*.zip)"]
    topK --> reader
    reader --> answer["Final Answer"]
```

Sources: [DENSE_TABLE_RETRIEVER.md:207-246](), [notebooks/retrieval_predictions.ipynb:77-139]()

## 5. Implementation Examples

The following examples demonstrate how to use the Dense Table Retriever in practice.

### Retriever Prediction Example

To generate embeddings for a query and find similar tables:

1. First, create and process the query:

```
extract_queries_data(queries)
get_queries_embeddings()
```

2. Then, retrieve nearest neighbors:

```
selected_tables = get_nearest_neighbors(num_neighbors=num_neighbors)
create_interactions_for_reader(selected_tables=selected_tables)
```

3. Finally, use the reader model to extract answers:

```
predict()
```

Sources: [notebooks/retrieval_predictions.ipynb:150-152](), [DENSE_TABLE_RETRIEVER.md:174-206]()

### Training a Custom Retriever

To train your own table retriever:

1. Fine-tune a pre-trained model:

```
python3 tapas/experiments/table_retriever_experiment.py \
   --do_train \
   --model_dir="${model_dir}" \
   --input_file_train="${data_dir}/tf_examples/train.tfrecord" \
   --bert_config_file="${model_name}/bert_config.json" \
   --init_checkpoint="${model_name}/model.ckpt" \
   --down_projection_dim=256 \
   --learning_rate=1.25e-5 \
   --train_batch_size=256 \
   --max_seq_length=512
```

2. Evaluate the model:

```
python3 tapas/experiments/table_retriever_experiment.py \
   --do_predict \
   --model_dir="${model_dir}" \
   --input_file_eval="${data_dir}/tf_examples/dev.tfrecord" \
   --bert_config_file="${model_name}/bert_config.json" \
   --down_projection_dim=256 \
   --eval_batch_size=32 \
   --max_seq_length=512
```

Sources: [DENSE_TABLE_RETRIEVER.md:117-150]()

## 6. Performance and Best Practices

### Performance Metrics

Table retrievers are typically evaluated using Recall@k metrics, which measure whether the correct table appears in the top k retrieved tables.

| Model              | Recall@1 | Recall@10 | Recall@50 |
|--------------------|----------|-----------|-----------|
| LARGE + HN         | 44.2     | 81.8      | 92.3      |
| MEDIUM + HN        | 44.9     | 79.8      | 91.1      |
| LARGE (no HN)      | 35.9     | 75.9      | 91.4      |
| MEDIUM (no HN)     | 37.1     | 74.5      | 88.0      |

Sources: [DENSE_TABLE_RETRIEVER.md:7-21]()

### Integration with Other TAPAS Components

The table retriever can be integrated with:

1. **DoT (Double Transformer)**: For efficient processing of large tables
2. **Question Answering Models**: To provide end-to-end QA capabilities
3. **Custom Applications**: Through the provided API

```mermaid
flowchart LR
    subgraph "TAPAS Components"
        TR["Dense Table Retriever"] --- DoT["DoT - Double Transformer"]
        TR --- QA["Question Answering Models"]
        TR --- Custom["Custom Applications"]
    end
    
    TR -->|"Retrieves"| Tables["Table Corpus"]
    User["User Query"] -->|"Input"| TR
    TR -->|"Top Tables"| Reader["Reader Model"]
    Reader -->|"Answer"| User
```

Sources: [DOT.md:1-4](), [DENSE_TABLE_RETRIEVER.md:23-28]()

### Best Practices

1. **Using Hard Negatives**: Models trained with hard negatives consistently outperform their counterparts.
2. **Dimensionality Reduction**: Using down projection to 256 dimensions provides a good balance between performance and efficiency.
3. **Model Size Selection**: Consider your compute resources - MEDIUM models often offer the best performance/compute tradeoff.
4. **Table Processing**: Consider using document titles when available as they provide important context.

Sources: [DENSE_TABLE_RETRIEVER.md:7-21](), [DENSE_TABLE_RETRIEVER.md:100-134]()

## 7. Conclusion

The Dense Table Retriever provides an efficient way to search through large collections of tables using semantic understanding rather than just keyword matching. It forms a critical component in open-domain question answering systems that need to first find the relevant tables before extracting answers.

By using the pre-trained models and following the examples provided, you can integrate table retrieval capabilities into your own applications or research projects.

For more information about related TAPAS components, see:
- [Question Answering Applications](#7.1) for using TAPAS with known tables
- [BERT Foundation](#2.2) for understanding the base model architecture
- [Dense Table Retriever](#6.1) for a more technical deep-dive

Sources: [DENSE_TABLE_RETRIEVER.md:3-4](), [DENSE_TABLE_RETRIEVER.md:264-272]()

---

# Page: Setup and Requirements

# Setup and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [tox.ini](tox.ini)

</details>



This document outlines the necessary steps to set up the TAPAS environment and details its hardware and software dependencies. It provides comprehensive instructions for installing the TAPAS codebase, managing dependencies, and understanding hardware requirements for both training and inference scenarios.

For information about using the models after installation, see [Quick Start Guide](#1.1).

## Installation Process

TAPAS requires a few key setup steps before you can start using it for table parsing and question answering tasks.

### Prerequisites

Before installing TAPAS, ensure you have the following prerequisites:

1. **Protobuf Compiler**: TAPAS uses protocol buffers for data serialization and requires the `protoc` compiler.
   - For Ubuntu/Debian: `sudo apt-get install protobuf-compiler`
   - For other operating systems: [Download the latest binary](https://github.com/protocolbuffers/protobuf/releases)

2. **Python Environment**: TAPAS supports Python 3.7+ (as indicated in the tox.ini configuration)

### Installation Steps

1. Clone the repository:
```bash
git clone https://github.com/google-research/tapas
cd tapas
```

2. Install the package:
```bash
pip install -e .
```

3. Verify the installation by running the test suite:
```bash
pip install tox
tox
```

This will run all unit tests to ensure the installation is working correctly.

Sources: [README.md:63-88](), [tox.ini:1-6]()

### Installation Flow Diagram

```mermaid
flowchart TD
    A["Install Prerequisites
    (protoc compiler)"] --> B["Clone Repository
    git clone https://github.com/google-research/tapas"]
    B --> C["Install Package
    pip install -e ."]
    C --> D["Run Tests
    pip install tox
    tox"]
    D --> E["Installation Complete"]
```

Sources: [README.md:63-88]()

## Software Dependencies

TAPAS depends on several Python libraries to function properly. Understanding these dependencies is crucial for troubleshooting and environment management.

### Core Dependencies

The following table lists the core dependencies required by TAPAS:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tensorflow | ~=2.2.0 | Deep learning framework |
| tf-models-official | ~=2.2.0 | Official TensorFlow models |
| pandas | ~=1.0.0 | Data manipulation and analysis |
| scikit-learn | ~=0.22.1 | Machine learning utilities |
| apache-beam | 2.28.0 | Data processing pipeline |
| nltk | ~=3.5 | Natural language processing toolkit |
| tensorflow-probability | 0.10.1 | Probabilistic models |
| beautifulsoup4 | 4.9.3 | HTML parsing |
| html5lib | 1.1 | HTML parsing |
| gensim | ~=3.8.3 | Topic modeling and document similarity |
| lxml | ~=4.6.0 | XML and HTML processing |

### Dependency Structure Diagram

```mermaid
graph TD
    subgraph "TAPAS System"
        M["TAPAS Model"] --> D["Data Processing"]
        M --> P["Prediction"]
        D --> TF["TensorFlow Examples"]
    end

    subgraph "Core Dependencies"
        TensorFlow["tensorflow"] --> M
        TFModels["tf-models-official"] --> M
        Pandas["pandas"] --> D
        Beam["apache-beam"] --> D
        TFP["tensorflow-probability"] --> P
        NLTK["nltk"] --> D
        BS["beautifulsoup4"] --> D
        HTML["html5lib"] --> BS
        Gensim["gensim"] --> D
        LXML["lxml"] --> D
    end
```

Sources: [requirements.txt:1-17]()

## Hardware Requirements

TAPAS is built on BERT architecture, which has substantial computational requirements. Understanding these requirements will help you determine the appropriate hardware configuration for your use case.

### Training Requirements

Training TAPAS models, especially the larger variants, can be resource-intensive:

1. **TPU Recommendation**: Training the large model with 512 sequence length typically requires a TPU
2. **GPU Alternative**: Training on GPUs is possible with adjustments:
   - Reduce `max_seq_length` (affects accuracy)
   - Reduce `train_batch_size` (affects accuracy)
   - Use `gradient_accumulation_steps` to split gradients over multiple batches

### Evaluation Requirements

Evaluation is less resource-intensive:
- Default test batch size (32) should be possible on standard GPUs

### Hardware Configuration Options

```mermaid
flowchart TD
    Start["Hardware Selection"] --> Q1{"Available Hardware?"}
    Q1 -->|"TPU"| TPU["Full Training
    - Large models
    - 512 sequence length
    - Full batch size"]
    Q1 -->|"High-end GPU"| GPU["Modified Training
    - Reduced sequence length
    - Smaller batch size
    - Gradient accumulation"]
    Q1 -->|"Standard GPU"| EVAL["Evaluation Only
    - Use pre-trained models
    - Batch size of 32"]
    
    TPU --> Models["Full-capability Models"]
    GPU --> Models
    EVAL --> Inference["Inference on Pre-trained Models"]
```

Sources: [README.md:432-443]()

## Configuration Parameters

When setting up TAPAS, several configuration parameters can be adjusted to optimize performance and resource utilization.

### Key Configuration Parameters

| Parameter | Description | Default | Impact of Change |
|-----------|-------------|---------|-----------------|
| max_seq_length | Maximum sequence length | 512 | Reducing improves memory usage but decreases accuracy |
| train_batch_size | Batch size for training | Varies by task | Smaller values require less memory but may affect convergence |
| gradient_accumulation_steps | Number of batches to accumulate gradients | 1 | Higher values allow effective larger batch sizes with limited memory |
| reset_position_index_per_cell | Whether to reset position indices at cell boundaries | Recommended: true | Affects model understanding of table structure |

### Training Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Parameters"
        SeqLength["max_seq_length"] -->|"Impacts"| MemoryUsage["Memory Usage"]
        BatchSize["train_batch_size"] -->|"Impacts"| MemoryUsage
        GradAccum["gradient_accumulation_steps"] -->|"Helps with"| LimitedMem["Limited Memory"]
        ResetPos["reset_position_index_per_cell"] -->|"Improves"| TableUnderstanding["Table Understanding"]
    end
    
    subgraph "run_task_main.py Execution Flow"
        Config["Configure Parameters"] --> CreateData["Create TF Examples"]
        CreateData --> TrainModel["Train Model"]
        TrainModel --> Evaluate["Evaluate Model"]
    end
    
    MemoryUsage -->|"Determines"| HardwareReq["Hardware Requirements"]
    TableUnderstanding -->|"Influences"| ModelPerformance["Model Performance"]
```

Sources: [README.md:356-404](), [README.md:432-443]()

## Data and Model Management

When setting up TAPAS, you'll need to manage both pre-trained models and task-specific data.

### Pre-trained Model Options

TAPAS provides several pre-trained model checkpoints that can be downloaded directly. These models vary in size and the tasks they were trained on:

1. **Model Sizes**:
   - TINY, MINI, SMALL, MEDIUM, BASE, LARGE (in increasing order of parameter count)

2. **Pre-training Types**:
   - MASKLM (basic pre-training)
   - Intermediate pre-training
   - Task-specific fine-tuning (SQA, WikiSQL, WTQ, TabFact)

### Fine-tuning Data Requirements

To fine-tune TAPAS on specific tasks, you'll need to download the corresponding datasets:

- SQA: Sequential Question Answering dataset
- WikiSQL: Structured query dataset
- WTQ: WikiTableQuestions dataset
- TabFact: Table fact verification dataset

### Data and Model Flow

```mermaid
graph TD
    subgraph "Pre-trained Models"
        MaskLM["MASKLM Models"] -->|"Base for"| IntermediatePT["Intermediate Pre-trained"]
        IntermediatePT -->|"Base for"| TaskSpecific["Task-specific Models"]
    end
    
    subgraph "Data Preparation"
        RawData["Task Data
        (SQA, WTQ, WikiSQL, TabFact)"] --> DataConversion["Convert to TF Examples
        run_task_main.py --mode=create_data"]
        DataConversion --> ProcessedData["Processed TF Examples"]
    end
    
    subgraph "Training Flow"
        TaskSpecific --> FT["Fine-tuning
        run_task_main.py --mode=train"]
        ProcessedData --> FT
        FT --> TrainedModel["Task-optimized Model"]
    end
```

Sources: [README.md:90-276](), [README.md:289-304]()

## Troubleshooting Common Setup Issues

When setting up TAPAS, you might encounter some common issues. This section provides guidance on resolving them.

### Memory-related Issues

1. **Out of Memory (OOM) errors**:
   - Reduce `max_seq_length` (default: 512)
   - Reduce `train_batch_size`
   - Increase `gradient_accumulation_steps`
   - Use smaller model variants (e.g., BASE instead of LARGE)

2. **Slow Training**:
   - Consider using a TPU for large models
   - For GPUs, ensure you're using CUDA-enabled TensorFlow

### Dependency Conflicts

1. **TensorFlow Version Conflicts**:
   - TAPAS requires TensorFlow ~=2.2.0
   - Use virtual environments to isolate dependencies

2. **Protobuf Compilation Errors**:
   - Ensure `protoc` is correctly installed and in your PATH
   - Version compatibility issues can be resolved by installing the version listed in the error message

Sources: [README.md:432-443](), [requirements.txt:1-17]()

## Running on Different Platforms

TAPAS can be run on various platforms, from local machines to cloud environments.

### Local Setup

For local development and small-scale experiments:
1. Install dependencies as described above
2. Use smaller models (TINY, MINI, SMALL) or reduce sequence length
3. Consider using GPU if available, but CPU is sufficient for inference

### Cloud Environment Setup

For large-scale training and experimentation:

1. **Google Cloud with TPU**:
   - Most efficient for training large models
   - Follow Google Cloud TPU setup instructions
   - Use the provided Dataflow scripts for data preparation

2. **Cloud with GPU**:
   - Suitable for medium-sized models
   - Adjust batch size and sequence length based on GPU memory

### Platform Comparison

```mermaid
graph TD
    subgraph "Platform Options"
        Local["Local Machine"] -->|"Limited by"| LocalRes["CPU/GPU & Memory"]
        Cloud["Cloud Environment"] -->|"Provides"| CloudRes["TPU/GPU Clusters"]
    end
    
    subgraph "Setup Requirements"
        LocalRes -->|"Suitable for"| SmallModels["Small Models/Inference"]
        CloudRes -->|"Enables"| LargeModels["Large Models/Training"]
    end
    
    subgraph "Configuration Impact"
        SmallModels -->|"May require"| ReducedParams["Reduced Parameters
        - Shorter sequences
        - Smaller batch size"]
        LargeModels -->|"Allows"| FullParams["Full Parameters
        - 512 sequence length
        - Large batch size"]
    end
```

Sources: [README.md:432-443](), [README.md:304-318]()