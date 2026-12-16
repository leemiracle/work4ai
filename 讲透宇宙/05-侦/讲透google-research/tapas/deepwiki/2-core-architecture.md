<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tapas · page 2 Core Architecture · fetched 2026-11-24 -->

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

