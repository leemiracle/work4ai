<!-- source: DeepWiki mcp.deepwiki.com · repo flairNLP/flair · page 4 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/__init__.py](flair/models/__init__.py)
- [flair/models/multitask_model.py](flair/models/multitask_model.py)
- [flair/nn/__init__.py](flair/nn/__init__.py)
- [flair/nn/decoder.py](flair/nn/decoder.py)
- [flair/trainers/plugins/functional/deepncm_trainer_plugin.py](flair/trainers/plugins/functional/deepncm_trainer_plugin.py)
- [tests/models/test_deepncm_classifier.py](tests/models/test_deepncm_classifier.py)

</details>



## Introduction

This page provides an overview of the advanced capabilities in the Flair NLP library that extend beyond basic text classification and sequence labeling. These features enable more sophisticated natural language processing tasks, including multitask learning, zero-shot classification, prototype-based learning approaches, and more.

For specific details on individual advanced features, see the dedicated pages on [Zero-Shot Learning](#4.1), [Language Model Training](#4.2), [Transformer Integration](#4.3), and [Multitask Learning](#4.4).

## Multitask Learning Architecture

Flair supports multitask learning through the `MultitaskModel` class, which allows multiple NLP tasks to be trained simultaneously with shared parameters across models.

```mermaid
classDiagram
    class MultitaskModel {
        <<Classifier>>
        -tasks: Dict[str, Classifier]
        -loss_factors: Dict[str, float]
        -use_all_tasks: bool
        +forward_loss()
        +predict()
        +evaluate()
        +split_batch_to_task_ids()
    }

    class Classifier {
        <<abstract>>
        +forward_loss()
        +predict()
        +evaluate()
    }

    MultitaskModel o-- "n" Classifier: Contains

    class TextClassifier {
        <<Classifier>>
    }

    class SequenceTagger {
        <<Classifier>>
    }

    class RelationExtractor {
        <<Classifier>>
    }

    Classifier <|-- TextClassifier
    Classifier <|-- SequenceTagger
    Classifier <|-- RelationExtractor
```

The `MultitaskModel` acts as a container for multiple task-specific models that can be trained jointly while sharing components like embeddings. Key features include:

- Task identification via `multitask_id` labels in sentences
- Weighted loss functions across tasks
- Flexible parameter sharing by passing the same embedding objects to different models

Sources: [flair/models/multitask_model.py:18-302]()

## Prototype-Based Decoders

Flair implements several prototype-based decoders that enable more efficient and interpretable classification by comparing embeddings to learned prototypes rather than using traditional linear layers.

### PrototypicalDecoder

The `PrototypicalDecoder` implements classification through learned prototype vectors:

```mermaid
flowchart TD
    subgraph "PrototypicalDecoder"
        A["Input Embeddings"] --> B["Optional Metric Space Decoder"]
        B --> C["Distance Calculation"]
        D["Prototype Vectors"] --> C
        E["Optional Prototype Radii"] --> C
        C --> F["Negative Distance as Score"]
        F --> G["Output Scores"]
    end
```

Features include:
- Multiple distance functions: Euclidean, cosine, hyperbolic, etc.
- Optional prototype radius for flexible decision boundaries
- Different learning modes for prototypes and embeddings

Sources: [flair/nn/decoder.py:21-123]()

### DeepNCM Decoder

The `DeepNCMDecoder` (Deep Nearest Class Mean) implements a prototype-based classification approach where each class is represented by a learned prototype in the embedding space:

```mermaid
flowchart TD
    subgraph "DeepNCMDecoder"
        A["Input Document"] --> B["Embeddings"]
        B --> C["Optional Encoder"]
        C --> D["Distance to Class Prototypes"]
        E["Class Prototypes"] --> D
        D --> F["Negative Distance as Score"]
        G["True Labels"] --> H["Prototype Updates"]
        C --> H
        H --> E
    end
```

Key features:
- Different prototype update methods:
  - Online: Incrementally updates prototypes with each batch
  - Condensation: Resets class counts each epoch for balanced updates
  - Decay: Uses exponential moving average for prototype updates
- Optional encoder network before prototype comparison
- Can be used with any document-level task

Sources: [flair/nn/decoder.py:126-343](), [tests/models/test_deepncm_classifier.py:15-232](), [flair/trainers/plugins/functional/deepncm_trainer_plugin.py:10-42]()

### LabelVerbalizerDecoder

The `LabelVerbalizerDecoder` enables direct comparison between document embeddings and label embeddings:

```mermaid
flowchart TD
    subgraph "LabelVerbalizerDecoder"
        A["Input Document"] --> B["Document Embeddings"]
        C["Label Names"] --> D["Label Embedding Model"]
        D --> E["Label Embeddings"]
        B --> F["Similarity Calculation"]
        E --> F
        F --> G["Output Scores"]
    end
```

This decoder:
- Verbalizes labels (e.g., "B-PER" becomes "begin person")
- Embeds labels using the same embedding model
- Calculates similarity scores between inputs and label embeddings
- Is particularly useful for zero-shot approaches

Sources: [flair/nn/decoder.py:345-437]()

## Integration with Training System

Advanced decoders in Flair integrate with the training system through specialized plugins like `DeepNCMPlugin`:

```mermaid
sequenceDiagram
    participant Model as DeepNCMClassifier
    participant Trainer as ModelTrainer
    participant Plugin as DeepNCMPlugin
    participant Decoder as DeepNCMDecoder

    Note over Model,Decoder: Setup Phase
    Trainer->>Plugin: attach_to(trainer)
    
    Note over Model,Decoder: Training Loop
    Trainer->>Model: forward_loss(batch)
    Model->>Decoder: forward(embeddings, labels)
    Decoder-->>Model: class scores
    
    Trainer->>Plugin: after_training_batch()
    Plugin->>Decoder: update_prototypes()
    
    Trainer->>Plugin: after_training_epoch()
    Plugin->>Decoder: reset counts (if condensation)
```

The plugin system enables specialized behavior needed by advanced models without modifying the core training loop. For DeepNCM specifically, the plugin:
- Updates prototypes after each batch
- Resets class counts after each epoch when using the condensation update method
- Works with both single-task and multitask scenarios

Sources: [flair/trainers/plugins/functional/deepncm_trainer_plugin.py:10-42]()

## Code Structure Relationship

This diagram shows how the advanced features in Flair relate to the core components:

```mermaid
classDiagram
    class Classifier {
        <<abstract>>
        +forward_loss()
        +predict()
        +evaluate()
    }

    class MultitaskModel {
        -tasks: Dict[str, Classifier]
        -loss_factors: Dict[str, float]
        +forward_loss()
        +predict()
    }

    class TextClassifier {
        -embeddings
        -decoder
        +forward_loss()
        +predict()
    }

    class Decoder {
        <<abstract>>
        +forward()
    }

    class DeepNCMDecoder {
        -encoder
        -class_prototypes
        -class_counts
        +update_prototypes()
        +get_prototype()
        +get_closest_prototypes()
    }

    class PrototypicalDecoder {
        -prototype_vectors
        -prototype_radii
        -distance
        +forward()
    }

    class LabelVerbalizerDecoder {
        -label_embedding
        -verbalized_labels
        +forward()
        +verbalize_labels()
    }

    class TrainerPlugin {
        <<abstract>>
        +hook()
    }

    class DeepNCMPlugin {
        +after_training_epoch()
        +after_training_batch()
    }

    Classifier <|-- MultitaskModel
    Classifier <|-- TextClassifier
    TextClassifier --> Decoder
    Decoder <|-- DeepNCMDecoder
    Decoder <|-- PrototypicalDecoder
    Decoder <|-- LabelVerbalizerDecoder
    TrainerPlugin <|-- DeepNCMPlugin
    DeepNCMPlugin --> DeepNCMDecoder: Updates
```

Sources: [flair/nn/__init__.py:1-14](), [flair/models/__init__.py:1-41]()

## Example: Creating a Multitask Model

The following example shows how to create a multitask model that performs both NER and sentiment analysis:

```python
# Create individual models
ner_model = SequenceTagger(
    embeddings=embeddings,
    tag_dictionary=ner_dictionary,
    tag_type="ner"
)

sentiment_model = TextClassifier(
    embeddings=embeddings,  # same embeddings object = parameter sharing
    label_dictionary=sentiment_dictionary,
    label_type="sentiment"
)

# Combine into multitask model
multitask_model = MultitaskModel(
    models=[ner_model, sentiment_model],
    task_ids=["ner", "sentiment"],
    loss_factors=[1.0, 0.5],  # weight NER task more heavily
    use_all_tasks=True  # train each sentence on all applicable tasks
)
```

To train this model, each sentence needs a `multitask_id` label indicating which task(s) it belongs to.

Sources: [flair/models/multitask_model.py:18-70]()

## Example: Creating a DeepNCM Classifier

```python
# Create the DeepNCM decoder
deepncm_decoder = DeepNCMDecoder(
    label_dictionary=label_dict,
    embeddings_size=embeddings.embedding_length,
    use_encoder=True,
    encoding_dim=128, 
    mean_update_method="online"
)

# Create the model with the decoder
classifier = TextClassifier(
    embeddings=embeddings,
    label_dictionary=label_dict,
    label_type="class",
    decoder=deepncm_decoder
)

# Train with the DeepNCM plugin
trainer = ModelTrainer(classifier, corpus)
trainer.train(
    "output/path",
    plugins=[DeepNCMPlugin()],
    learning_rate=1e-4,
    mini_batch_size=32
)
```

The `DeepNCMPlugin` ensures that the prototypes are updated properly during training.

Sources: [tests/models/test_deepncm_classifier.py:40-65](), [tests/models/test_deepncm_classifier.py:156-165]()

## Summary

The advanced features in Flair enable sophisticated NLP capabilities beyond standard classification and tagging:

| Feature | Description | Key Classes |
|---------|-------------|-------------|
| Multitask Learning | Train multiple tasks with shared parameters | `MultitaskModel` |
| Prototype-Based Classification | Use distance to prototypes instead of linear layers | `PrototypicalDecoder`, `DeepNCMDecoder` |
| Label Verbalization | Compare embeddings directly to verbalized labels | `LabelVerbalizerDecoder` |
| Trainer Plugins | Extend training loop with specialized behavior | `DeepNCMPlugin`, other plugins |

These advanced features can be combined in various ways to create sophisticated NLP systems tailored to specific use cases and requirements.

---

