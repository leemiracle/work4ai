<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tapas · page 4 Task Execution System · fetched 2026-11-24 -->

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

