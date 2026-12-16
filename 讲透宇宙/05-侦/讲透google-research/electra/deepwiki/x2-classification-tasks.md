<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · extra page Classification Tasks · fetched 2026-11-24 -->

# Classification Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/classification/classification_metrics.py](finetune/classification/classification_metrics.py)
- [finetune/classification/classification_tasks.py](finetune/classification/classification_tasks.py)

</details>



This document details how to fine-tune ELECTRA models on text classification tasks, where the goal is to assign a single categorical label to input text. Classification tasks represent one of the three major categories of fine-tuning supported by ELECTRA, alongside [Question Answering](#3.2.2) and [Sequence Tagging](#3.2.3). 

## Overview of Classification in ELECTRA

Classification tasks involve assigning discrete labels to text inputs, such as determining sentiment (positive/negative), identifying textual entailment, or categorizing text by topic. ELECTRA provides a flexible framework for these tasks through its `ClassificationTask` class.

```mermaid
flowchart TD
    A["Raw Text Input"] --> B["Tokenization"]
    B --> C["Feature Creation"]
    C --> D["ELECTRA Model"]
    D --> E["Classification Layer"]
    E --> F["Label Prediction"]
    
    subgraph "ClassificationTask Components"
        B
        C
        E
        F
    end
```

Sources: [finetune/classification/classification_tasks.py:241-294]()

## Classification Task Architecture

The classification functionality in ELECTRA is built on a hierarchical class structure:

```mermaid
classDiagram
    Task <|-- SingleOutputTask
    SingleOutputTask <|-- ClassificationTask
    SingleOutputTask <|-- RegressionTask
    ClassificationTask <|-- MNLI
    ClassificationTask <|-- MRPC
    ClassificationTask <|-- CoLA
    ClassificationTask <|-- SST
    ClassificationTask <|-- QQP
    ClassificationTask <|-- RTE
    ClassificationTask <|-- QNLI
    RegressionTask <|-- STS
    
    class Task {
        <<Abstract>>
        +get_examples()
        +featurize()
        +get_scorer()
    }
    
    class SingleOutputTask {
        <<Abstract>>
        +_tokenizer
        +featurize()
        +_create_examples()
        +_add_features()
    }
    
    class ClassificationTask {
        <<Abstract>>
        +_label_list
        +get_prediction_module()
        +get_feature_specs()
        +get_scorer()
    }
    
    class RegressionTask {
        <<Abstract>>
        +_min_value
        +_max_value
        +get_prediction_module()
    }
```

Sources: [finetune/classification/classification_tasks.py:46-240](), [finetune/classification/classification_tasks.py:241-294](), [finetune/classification/classification_tasks.py:188-238]()

### Base Classification Task Class

The `ClassificationTask` class ([finetune/classification/classification_tasks.py:241-294]()) provides core functionality for text classification:

- Creating labeled examples from raw data
- Converting text into input features for the ELECTRA model
- Generating predictions using the ELECTRA embeddings
- Evaluating classification performance

It inherits from `SingleOutputTask`, which handles general text processing tasks with a single output per input example.

### Key Components of a Classification Task

1. **Label List**: Each classification task defines a list of possible class labels
2. **Example Creation**: Methods to parse data files and create `InputExample` objects
3. **Feature Generation**: Conversion of text to token IDs, attention masks, etc.
4. **Prediction Module**: A dense classification layer on top of ELECTRA's pooled output
5. **Evaluation Metric**: Each task has an associated scorer for evaluation

## Supported Classification Tasks

ELECTRA provides implementations for all classification tasks in the GLUE (General Language Understanding Evaluation) benchmark:

| Task | Name | Description | Labels | Evaluation Metric |
|------|------|-------------|--------|-------------------|
| MNLI | Multi-Genre Natural Language Inference | Determine if a premise entails a hypothesis | contradiction, entailment, neutral | Accuracy |
| MRPC | Microsoft Research Paraphrase Corpus | Identify if two sentences are paraphrases | 0, 1 | Accuracy |
| CoLA | Corpus of Linguistic Acceptability | Judge if a sentence is grammatically acceptable | 0, 1 | Matthews Correlation |
| SST | Stanford Sentiment Treebank | Determine the sentiment of a sentence | 0, 1 | Accuracy |
| QQP | Quora Question Pairs | Determine if two questions are semantically equivalent | 0, 1 | Accuracy |
| RTE | Recognizing Textual Entailment | Determine if a text entails another | entailment, not_entailment | Accuracy |
| QNLI | Question Natural Language Inference | Determine if a text contains the answer to a question | entailment, not_entailment | Accuracy |
| STS-B | Semantic Textual Similarity Benchmark | Determine the similarity between two sentences | Continuous score (0-5) | Pearson/Spearman |

Sources: [finetune/classification/classification_tasks.py:325-439]()

## Classification Workflow

The process of fine-tuning ELECTRA on a classification task follows these steps:

```mermaid
flowchart TD
    A["TSV Data Files"] --> B["read_tsv()"]
    B --> C["_create_examples()"]
    C --> D["InputExample Objects"]
    D --> E["featurize()"]
    E --> F["TFRecord Features"]
    F --> G["ELECTRA Model"]
    G --> H["get_pooled_output()"]
    H --> I["Classification Layer"]
    I --> J["Predictions"]
    J --> K["Evaluation"]
    
    subgraph "Data Loading"
        A
        B
        C
        D
    end
    
    subgraph "Feature Creation"
        E
        F
    end
    
    subgraph "Model Prediction"
        G
        H
        I
        J
    end
    
    subgraph "Scoring"
        K
    end
```

Sources: [finetune/classification/classification_tasks.py:56-177](), [finetune/classification/classification_tasks.py:267-294]()

### 1. Data Loading and Example Creation

Classification tasks read input data from TSV files using the `read_tsv()` function. The task-specific `_create_examples()` method then converts this data into `InputExample` objects:

```python
# Example structure
InputExample(
    eid=unique_id,
    task_name="task_name",
    text_a="First text input",
    text_b="Optional second text input",
    label="label"
)
```

Sources: [finetune/classification/classification_tasks.py:35-43](), [finetune/classification/classification_tasks.py:313-322]()

### 2. Feature Generation

The `featurize()` method ([finetune/classification/classification_tasks.py:65-150]()) converts text examples into numerical features for the model:
- Tokenizes input text
- Truncates sequences to maximum length
- Adds special tokens ([CLS], [SEP])
- Converts tokens to IDs
- Creates attention masks and segment IDs
- Adds task-specific features like label IDs

### 3. Model Prediction

The classification task implements a `get_prediction_module()` method that:
1. Takes the pooled output from ELECTRA (the [CLS] token representation)
2. Applies dropout during training (keep_prob=0.9)
3. Adds a dense classification layer to predict logits for each class
4. Calculates softmax probabilities and cross-entropy loss
5. Returns losses and output dict with predictions

```mermaid
flowchart LR
    A["ELECTRA\nPooled Output"] --> B["Dropout\n(Training Only)"]
    B --> C["Dense Layer\n(logits)"]
    C --> D["Log Softmax"]
    D --> E["Cross-Entropy Loss"]
    
    C --> F["Argmax"]
    F --> G["Class Prediction"]
```

Sources: [finetune/classification/classification_tasks.py:267-290]()

### 4. Evaluation

Classification tasks use different scorers from `classification_metrics.py`:
- `AccuracyScorer`: Most classification tasks use accuracy
- `MCCScorer`: CoLA uses Matthews Correlation Coefficient
- `F1Scorer`: For binary classification with F1 reporting
- `RegressionScorer`: For STS-B and other regression tasks

Sources: [finetune/classification/classification_metrics.py:30-116]()

## How to Define a Custom Classification Task

To create a custom classification task, subclass `ClassificationTask` and implement:

1. `__init__`: Define your task name, tokenizer, and label list
2. `_create_examples`: Parse your specific data format
3. Optional: Override `get_scorer()` if you need a different evaluation metric

Example structure for a custom classification task:

```python
class MyClassificationTask(ClassificationTask):
    def __init__(self, config, tokenizer):
        super(MyClassificationTask, self).__init__(
            config, "my_task", tokenizer, ["label1", "label2"]
        )
    
    def _create_examples(self, lines, split):
        # Convert your data format to InputExample objects
        return self._load_glue(lines, split, text_a_column, text_b_column, 
                               label_column, skip_header)
```

## Integrating with run_finetuning.py

When fine-tuning ELECTRA on a classification task, the process is managed by `run_finetuning.py`, which:

1. Creates the appropriate task object based on the configuration
2. Loads pre-trained ELECTRA weights
3. Builds the fine-tuning graph with the task's prediction module
4. Trains the model, applying task-specific learning rates and strategies
5. Evaluates using the task's scorer
6. Outputs predictions and metrics

Sources: [finetune/classification/classification_tasks.py:241-294]()

## Classification Metrics

ELECTRA provides several metrics for evaluating classification tasks:

```mermaid
classDiagram
    Scorer <|-- SentenceLevelScorer
    SentenceLevelScorer <|-- AccuracyScorer
    SentenceLevelScorer <|-- F1Scorer
    SentenceLevelScorer <|-- MCCScorer
    SentenceLevelScorer <|-- RegressionScorer
    
    class Scorer {
        <<Abstract>>
        +update()
        +get_results()
    }
    
    class SentenceLevelScorer {
        <<Abstract>>
        +_total_loss
        +_true_labels
        +_preds
        +update()
        +get_loss()
    }
    
    class AccuracyScorer {
        +_get_results()
    }
    
    class F1Scorer {
        +_positive_label
        +_get_results()
    }
    
    class MCCScorer {
        +_get_results()
    }
    
    class RegressionScorer {
        +_get_results()
    }
```

Sources: [finetune/classification/classification_metrics.py:30-116]()

Each scorer:
1. Collects predictions and true labels via `update()`
2. Calculates task-specific metrics via `_get_results()`
3. Reports metrics like accuracy, F1, MCC, or correlation coefficients

## Conclusion

ELECTRA's classification framework provides a robust and extensible system for fine-tuning on a wide range of text classification tasks. The modular design makes it easy to implement new tasks while leveraging the strong language representations from the pre-trained ELECTRA model.

For information on other fine-tuning tasks, see [Question Answering](#3.2.2) and [Sequence Tagging](#3.2.3).

---

