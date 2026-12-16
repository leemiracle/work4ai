<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · extra page Sequence Tagging · fetched 2026-11-24 -->

# Sequence Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune/feature_spec.py](finetune/feature_spec.py)

</details>



This page documents how to fine-tune ELECTRA models on sequence tagging tasks, where each token in a text sequence is assigned a label. Examples of sequence tagging tasks include part-of-speech tagging, named entity recognition, and text chunking. For information about other fine-tuning tasks, see [Classification Tasks](#3.2.1) and [Question Answering](#3.2.2).

## Overview

Sequence tagging is implemented as one of the three main task types in the ELECTRA fine-tuning framework, alongside classification and question answering tasks. The framework provides a specialized `TaggingTask` class that handles:

1. Processing raw sequence tagging data
2. Creating model features for tagging tasks
3. Fine-tuning pre-trained ELECTRA models
4. Evaluating model performance using task-specific metrics

```mermaid
flowchart TD
    A["Raw Sequence<br/>Tagging Data"] --> B["TaggingTask<br/>Processor"]
    B --> C["TF Features<br/>(Tokens + Tags)"]
    D["Pre-trained<br/>ELECTRA Model"] --> E["Fine-tuning<br/>Process"]
    C --> E
    E --> F["Tagged<br/>Output Sequences"]
    F --> G["Evaluation<br/>(F1 Score)"]
```

Sources: [README.md:142-146]()

## Supported Tasks

ELECTRA officially supports the CoNLL-2000 text chunking task as a sequence tagging example. Chunking involves dividing text into syntactically related non-overlapping groups of words (like noun phrases, verb phrases, etc.).

| Task | Description | Dataset | Metric |
|------|-------------|---------|--------|
| Chunking | Identify syntactic constituent chunks | CoNLL-2000 | F1 Score |

As shown in the repository's benchmark results, ELECTRA models perform exceptionally well on chunking:

| Model | Chunking F1 Score |
|-------|-------------------|
| ELECTRA-Large | 97.2 |
| ELECTRA-Base | 97.1 |
| ELECTRA-Small | 96.5 |

Sources: [README.md:156-162]()

## Implementation Architecture

The sequence tagging implementation follows a class hierarchy that integrates with the overall fine-tuning framework. The `TaggingTask` class inherits from the base `Task` class and provides specialized methods for sequence tagging operations.

```mermaid
classDiagram
    Task <|-- TaggingTask
    TaggingTask <|-- ChunkingTask
    Task: +__init__(config, tokenizer)
    Task: +get_examples(split)
    Task: +get_scorer()
    Task: +create_model()
    Task: +evaluate()
    TaggingTask: +get_tag_id(tag)
    TaggingTask: +create_model()
    TaggingTask: +create_predictions()
    ChunkingTask: +name = "chunk"
    ChunkingTask: +data_dir = ".../finetuning_data/chunk"
    ChunkingTask: +get_examples(split)
```

Sources: [README.md:148-150]()

## Input Data Format

Sequence tagging tasks in ELECTRA use a standard format where each line contains a token and its tag, with empty lines separating sequences. For example, in the CoNLL-2000 chunking task:

```
He PRP B-NP
reckons VBZ B-VP
the DT B-NP
current JJ I-NP
account NN I-NP
deficit NN I-NP

Forecasts NNS B-NP
...
```

The system processes this format into TensorFlow features that include:

1. Standard BERT/ELECTRA inputs: `input_ids`, `input_mask`, `segment_ids`
2. Sequence tagging specific features: `label_ids` for the tags of each token

```mermaid
flowchart TD
    A["Raw Text<br/>with Tags"] --> B["TaggingTask<br/>Processor"]
    B --> C["Tokenizer"]
    C --> D["WordPiece<br/>Tokens"]
    B --> E["Tag<br/>Processor"]
    D & E --> F["Feature<br/>Generator"]
    F --> G["TF Features"]
    
    subgraph "Features"
        H["input_ids"]
        I["input_mask"]
        J["segment_ids"]
        K["label_ids"]
    end
    
    G --> H & I & J & K
```

Sources: [finetune/feature_spec.py:28-35]()

## Fine-tuning Process

To fine-tune an ELECTRA model on sequence tagging tasks, use the `run_finetuning.py` script with appropriate parameters:

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["chunk"]}'
```

The script follows these steps:

1. Loads the pre-trained ELECTRA model
2. Creates a `TaggingTask` instance for the specified task
3. Processes the training data into features
4. Fine-tunes the model using the tagging objective
5. Evaluates the model on the dev set

```mermaid
flowchart LR
    A["run_finetuning.py"] --> B["Load ELECTRA<br/>Model"]
    A --> C["Create<br/>TaggingTask"]
    C --> D["Process<br/>Training Data"]
    B & D --> E["Fine-tune<br/>Model"]
    E --> F["Save<br/>Checkpoint"]
    F --> G["Evaluate<br/>on Dev Set"]
```

Sources: [README.md:142-146]()

## Model Architecture for Sequence Tagging

The sequence tagging model built on top of ELECTRA uses a simple but effective approach:

1. The pre-trained ELECTRA encoder processes the input sequence
2. A linear layer is applied to the token representations to predict tag logits
3. Softmax is applied to get tag probabilities for each token position
4. CRF (Conditional Random Field) may optionally be used to model tag transitions

```mermaid
flowchart TD
    A["Input Tokens"] --> B["ELECTRA<br/>Encoder"]
    B --> C["Token<br/>Representations"]
    C --> D["Linear<br/>Classification Layer"]
    D --> E["Tag Logits"]
    E --> F["Tag<br/>Probabilities"]
    F --> G["Predicted Tags"]
```

## Data Preparation

To prepare data for the chunking task:

1. Download the CoNLL-2000 text chunking dataset from the [official source](https://www.clips.uantwerpen.be/conll2000/chunking/)
2. Place the files in the appropriate directory structure:
   ```
   $DATA_DIR/finetuning_data/chunk/train.txt
   $DATA_DIR/finetuning_data/chunk/dev.txt
   ```

Sources: [README.md:142-144]()

## Adding Custom Sequence Tagging Tasks

To implement a custom sequence tagging task:

1. Create a new class that extends `TaggingTask`
2. Implement required methods for processing data and evaluating results
3. Register it in `finetune.task_builder.py`

Example implementation structure:

```python
class MyCustomTaggingTask(TaggingTask):
    def __init__(self, config, tokenizer):
        super(MyCustomTaggingTask, self).__init__(config, tokenizer)
        self.name = "my_custom_task"
        self.data_dir = os.path.join(config.data_dir, "finetuning_data", "my_custom_task")
        # Define your tag set
        self.tags = ["O", "B-TAG1", "I-TAG1", "B-TAG2", "I-TAG2", ...]
        
    def get_examples(self, split):
        # Implement data reading logic
        
    def get_scorer(self):
        # Implement evaluation metric
```

```mermaid
flowchart TD
    A["Implement Custom<br/>TaggingTask Class"] --> B["Define Tag Set<br/>and Data Format"]
    B --> C["Implement<br/>get_examples()"]
    C --> D["Implement<br/>get_scorer()"]
    D --> E["Register Task in<br/>task_builder.py"]
    E --> F["Use with<br/>run_finetuning.py"]
```

Sources: [README.md:148-150]()

## Performance Optimization

For optimal performance when fine-tuning ELECTRA on sequence tagging tasks:

1. Use appropriate sequence length - set `max_seq_length` based on your task's typical sequence length
2. Adjust learning rate - sequence tagging often works well with learning rates between 1e-4 and 5e-5
3. Consider task-specific hyperparameters like dropout rate and batch size

You can specify these in the `hparams` argument:

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["chunk"], "learning_rate": 2e-5, "max_seq_length": 128, "train_batch_size": 32}'
```

Sources: [README.md:99-107]()

---

