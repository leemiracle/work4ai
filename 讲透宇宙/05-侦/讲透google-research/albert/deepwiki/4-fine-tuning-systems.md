<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · page 4 Fine-tuning Systems · fetched 2026-11-24 -->

# Fine-tuning Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)
- [fine_tuning_utils.py](fine_tuning_utils.py)

</details>



This document describes the fine-tuning systems in the ALBERT codebase, which enable adapting pre-trained ALBERT models to specific downstream tasks. For information about pre-training ALBERT models, see [Pre-training Pipeline](#3), and for details about the core model architecture, see [ALBERT Model Architecture](#2).

## Overview of Fine-tuning in ALBERT

Fine-tuning is the process of taking a pre-trained ALBERT model and further training it on task-specific datasets to adapt the model for specific natural language understanding tasks. ALBERT supports fine-tuning on several benchmark tasks including GLUE classification tasks, SQuAD question answering, and RACE multiple-choice reading comprehension.

```mermaid
flowchart TD
    subgraph "Fine-tuning Architecture Overview"
        PretrainedModel["Pre-trained ALBERT Model"] --> |"Initialize"| FineTuning["Fine-tuning Process"]
        
        subgraph "Input Processing"
            RawData["Task Data"] --> Tokenizer["Tokenization"]
            Tokenizer --> Features["Task-specific Features"]
            Features --> TFRecords["TFRecord Files"]
        end
        
        subgraph "Training"
            TFRecords --> TPUEstimator["TPUEstimator"]
            OptimConfig["Optimization Config"] --> TPUEstimator
            TPUEstimator --> FineTunedModel["Fine-tuned Model"]
        end
        
        subgraph "Evaluation"
            FineTunedModel --> Metrics["Task-specific Metrics"]
        end
        
        Input[/"Task Input Processing"/] -.-> InputProcessing
        FineTuning --> FineTunedModel
    end
```

Sources: [README.md:149-181](), [fine_tuning_utils.py]()

## Supported Fine-tuning Tasks

ALBERT supports fine-tuning on three main categories of NLP tasks:

| Task Type | Description | Input Format | Output Format | Script |
|-----------|-------------|--------------|---------------|--------|
| GLUE Classification | Sentence-level classification tasks | Single sentence or sentence pairs | Class labels | `run_classifier.py` |
| SQuAD Question Answering | Extractive QA from passages | Question + context passage | Answer span | `run_squad_v1.py` / `run_squad_v2.py` |
| RACE Multiple Choice | Reading comprehension | Passage + question + options | Correct option | `run_race.py` |

Sources: [README.md:150-305]()

## Fine-tuning Utilities

The ALBERT codebase provides utility functions for creating and configuring models for fine-tuning:

```mermaid
flowchart LR
    subgraph "Fine-tuning Utilities (fine_tuning_utils.py)"
        direction TB
        
        subgraph "Model Creation"
            createALBERT["create_albert()"] --> |"If hub_module provided"| fromHub["_create_model_from_hub()"]
            createALBERT --> |"If config provided"| fromScratch["_create_model_from_scratch()"]
            
            fromHub --> HubModule["hub.Module(hub_module)"]
            fromScratch --> AlbertModel["modeling.AlbertModel"]
        end
        
        subgraph "Tokenization"
            createVocab["create_vocab()"] --> |"If hub_module provided"| fromHubToken["FullTokenizer.from_hub_module()"]
            createVocab --> |"If vocab file provided"| fromScratchToken["FullTokenizer.from_scratch()"]
        end
        
        ModelOutput["(pooled_output, sequence_output)"]
        
        fromHub --> ModelOutput
        fromScratch --> ModelOutput
    end
```

Sources: [fine_tuning_utils.py:15-84]()

### Model Creation

The `fine_tuning_utils.py` file provides two key functions for fine-tuning:

1. `create_albert()` - Creates an ALBERT model for fine-tuning, either from a TF-Hub module or from an ALBERT configuration.
2. `create_vocab()` - Creates a tokenizer for the model, either from a TF-Hub module or from vocabulary files.

These utilities abstract away the differences between using pre-trained models from TF-Hub and from checkpoints, providing a unified interface for fine-tuning.

Sources: [fine_tuning_utils.py:60-72](), [fine_tuning_utils.py:74-83]()

## Fine-tuning Workflow

The fine-tuning process follows a common pattern across all supported tasks:

```mermaid
flowchart TD
    subgraph "Fine-tuning Workflow"
        direction LR
        TaskData["Task Data"] --> Preprocess["Preprocess Data"]
        Preprocess --> Tokenize["Tokenize Text"]
        Tokenize --> FeatureConversion["Convert to Features"]
        FeatureConversion --> TFRecords["Create TFRecords"]
        
        PretrainedModel["Pre-trained Model"] --> ModelInit["Initialize Model"]
        
        TFRecords --> TrainLoop["Training Loop"]
        ModelInit --> TrainLoop
        
        TrainLoop --> FineTunedModel["Fine-tuned Model"]
        FineTunedModel --> Evaluate["Evaluate Model"]
        FineTunedModel --> Predict["Run Predictions"]
    end
```

Sources: [README.md:152-181](), [README.md:203-269](), [README.md:278-305]()

### Common Configuration Parameters

All fine-tuning tasks share several common configuration parameters:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `albert_config_file` | Path to ALBERT configuration file | Configuration JSON path |
| `init_checkpoint` | Path to pre-trained checkpoint | Checkpoint path |
| `albert_hub_module_handle` | Alternative to checkpoint: TF-Hub module URL | https://tfhub.dev/google/albert_base/1 |
| `spm_model_file` | SentencePiece model file | "30k-clean.model" |
| `max_seq_length` | Maximum sequence length | 128-512 |
| `do_train` | Whether to run training | True/False |
| `do_eval` | Whether to run evaluation | True/False |
| `do_predict` | Whether to run prediction | True/False |
| `train_batch_size` | Batch size for training | 32-128 |
| `learning_rate` | Learning rate | 1e-5 to 5e-5 |
| `num_train_epochs` / `train_step` | Training duration | 2-3 epochs or steps |
| `warmup_proportion` / `warmup_step` | Learning rate warmup | 0.1 or steps |

Sources: [README.md:159-178](), [README.md:209-233](), [README.md:244-268](), [README.md:283-299]()

## GLUE Tasks Fine-tuning

GLUE (General Language Understanding Evaluation) is a collection of diverse natural language understanding tasks. ALBERT provides fine-tuning capabilities for all GLUE benchmark tasks.

```mermaid
flowchart TD
    subgraph "GLUE Fine-tuning System"
        direction TB
        
        TaskData["GLUE Task Data"] --> ClassifierUtils["classifier_utils.py"]
        ClassifierUtils --> |"convert_examples_to_features()"| Features["Task Features"]
        
        Features --> RunClassifier["run_classifier.py"]
        
        subgraph "Task Types"
            SingleSentence["Single Sentence Tasks:
            - SST-2 (Sentiment)
            - CoLA (Grammaticality)"]
            
            SentencePair["Sentence Pair Tasks:
            - MNLI (Entailment)
            - QQP (Paraphrase)
            - QNLI (QA/NLI)
            - RTE (Entailment)
            - MRPC (Paraphrase)
            - STS-B (Similarity)"]
        end
        
        TaskData --- SingleSentence
        TaskData --- SentencePair
        
        PretrainedModel["Pre-trained ALBERT"] --> RunClassifier
        RunClassifier --> FineTunedModel["Fine-tuned Model"]
    end
```

Sources: [README.md:150-181](), [albert_glue_fine_tuning_tutorial.ipynb]()

### GLUE Fine-tuning Process

The GLUE fine-tuning process is implemented in `run_classifier.py` and follows these steps:

1. Load and preprocess the GLUE task data
2. Create task-specific features using `classifier_utils.py`
3. Initialize an ALBERT model with pre-trained weights
4. Fine-tune the model using a classification head
5. Evaluate on the task's dev or test set

A convenience script `run_glue.sh` is provided with optimal hyperparameters for each GLUE task.

Sources: [README.md:150-181](), [albert_glue_fine_tuning_tutorial.ipynb:278-297]()

## SQuAD Question Answering Fine-tuning

SQuAD (Stanford Question Answering Dataset) is a reading comprehension dataset consisting of questions posed on Wikipedia articles, where the answer is a span from the article text.

```mermaid
flowchart TD
    subgraph "SQuAD Fine-tuning System"
        direction TB
        
        TaskData["SQuAD Dataset"] --> SquadUtils["squad_utils.py"]
        SquadUtils --> |"convert_examples_to_features()"| Features["SQuAD Features"]
        
        Features --> RunSquad["run_squad_v1.py / run_squad_v2.py"]
        
        PretrainedModel["Pre-trained ALBERT"] --> RunSquad
        RunSquad --> FineTunedModel["Fine-tuned QA Model"]
        
        FineTunedModel --> |"predict_json()"| Predictions["Answer Predictions"]
        Predictions --> |"validate_flags_or_throw()"| Evaluation["Calculate F1/EM Scores"]
    end
```

Sources: [README.md:203-269]()

### SQuAD v1.1 vs v2.0

ALBERT supports fine-tuning on both SQuAD v1.1 and v2.0:

| SQuAD Version | Script | Key Difference | Additional Parameters |
|---------------|--------|----------------|------------------------|
| SQuAD v1.1 | `run_squad_v1.py` | All questions are answerable | N/A |
| SQuAD v2.0 | `run_squad_v2.py` | Contains unanswerable questions | `null_score_diff_threshold` |

The fine-tuning process for both versions follows a similar pattern but SQuAD v2.0 includes additional handling for unanswerable questions.

Sources: [README.md:205-240](), [README.md:241-269]()

## RACE Multiple Choice Fine-tuning

RACE (ReAding Comprehension from Examinations) is a large-scale reading comprehension dataset collected from English examinations in China for middle and high school students.

```mermaid
flowchart TD
    subgraph "RACE Fine-tuning System"
        direction TB
        
        TaskData["RACE Dataset"] --> RaceUtils["race_utils.py"]
        RaceUtils --> |"convert_single_example()"| Features["RACE Features"]
        
        Features --> RunRace["run_race.py"]
        
        PretrainedModel["Pre-trained ALBERT"] --> RunRace
        RunRace --> FineTunedModel["Fine-tuned Multiple Choice Model"]
        
        FineTunedModel --> Evaluation["Calculate Accuracy"]
    end
```

Sources: [README.md:276-305]()

### RACE Fine-tuning Process

The RACE fine-tuning process handles multiple-choice reading comprehension and involves:

1. Processing passage, question, and multiple answer choices
2. Creating features with `race_utils.py`
3. Fine-tuning the model using a multiple-choice classification head
4. Evaluating on Middle School and High School test sets separately

The recommended configuration uses a longer sequence length (512) to accommodate the longer passages in RACE.

Sources: [README.md:276-305]()

## Using TF-Hub Modules for Fine-tuning

ALBERT provides the option to use pre-trained models from TensorFlow Hub instead of checkpoints, which simplifies the fine-tuning process:

```mermaid
flowchart LR
    subgraph "TF-Hub Integration"
        direction TB
        
        HubModule["TF-Hub ALBERT Module"] --> |"hub.Module()"| AlbertModule["ALBERT Module"]
        
        AlbertInputs["ALBERT Inputs:
        - input_ids
        - input_mask
        - segment_ids"] --> AlbertModule
        
        AlbertModule --> |"signature='tokens'"| AlbertOutputs["ALBERT Outputs:
        - pooled_output
        - sequence_output"]
        
        AlbertOutputs --> TaskSpecificHead["Task-specific Head"]
    end
```

Sources: [README.md:93-121](), [fine_tuning_utils.py:27-42]()

Using TF-Hub modules requires specifying the module handle (URL) instead of an initialization checkpoint:

```
--albert_hub_module_handle=https://tfhub.dev/google/albert_base/1
```

This approach is demonstrated in the `albert_glue_fine_tuning_tutorial.ipynb` notebook.

Sources: [README.md:185-186](), [albert_glue_fine_tuning_tutorial.ipynb:254-256](), [albert_glue_fine_tuning_tutorial.ipynb:279-285]()

## Fine-tuning Best Practices

Based on the ALBERT documentation and code, here are some best practices for fine-tuning:

1. **Task-specific hyperparameters**: Use the recommended hyperparameters for each task from the shell scripts (`run_glue.sh`)
2. **Sequence length**: Choose appropriate sequence length based on the task (128 for most GLUE tasks, 384 for SQuAD, 512 for RACE)
3. **Batch size**: Use larger batch sizes when possible (32-128 depending on the model size and available memory)
4. **Learning rate**: Typical values range from 1e-5 to 5e-5 depending on the task
5. **Warm-up**: Use learning rate warm-up for more stable training (typically 10% of training steps)
6. **Model size selection**: Balance between model size and performance based on your resource constraints:
   - ALBERT-base for resource-constrained environments
   - ALBERT-large or ALBERT-xlarge for balanced performance
   - ALBERT-xxlarge for highest accuracy

Sources: [README.md:35-46](), [README.md:150-181](), [README.md:203-269](), [README.md:276-305]()

---

