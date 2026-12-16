<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/allennlp · page 4 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [allennlp/models/archival.py](allennlp/models/archival.py)
- [allennlp/models/simple_tagger.py](allennlp/models/simple_tagger.py)
- [tests/models/archival_test.py](tests/models/archival_test.py)
- [tests/models/simple_tagger_test.py](tests/models/simple_tagger_test.py)

</details>



This document provides an overview of the model architecture system in AllenNLP. Models in AllenNLP represent the neural network architectures used for various NLP tasks, defining the computations that convert input data into predictions. For information about training these models, see [Training System](#3).

## Model Architecture Overview

Models in AllenNLP follow a consistent architecture pattern that enables flexibility, configurability, and reusability. Each model inherits from a common base class and integrates with other components like data processing and vocabulary management.

```mermaid
graph TD
    subgraph "Model Architecture"
        Model["Model Base Class"]
        Registry["Registrable System"]
        SpecificModels["Specific Model Implementations"]
        Archival["Model Archival System"]
        
        Model --> Registry
        Registry --> SpecificModels
        Model --> Archival
    end
    
    subgraph "External Components"
        TextFieldEmbedder["TextFieldEmbedder"]
        Seq2SeqEncoder["Seq2SeqEncoder"]
        Vocabulary["Vocabulary"]
        Metrics["Metrics"]
    end
    
    SpecificModels --> TextFieldEmbedder
    SpecificModels --> Seq2SeqEncoder
    SpecificModels --> Vocabulary
    SpecificModels --> Metrics
```

Sources: [allennlp/models/model.py](), [allennlp/models/simple_tagger.py:18-107]()

## Model Base Class

All models in AllenNLP inherit from the `Model` base class, which extends PyTorch's `nn.Module`. This base class provides the common interface and functionality for all model implementations.

### Key Methods in Model Base Class

```mermaid
classDiagram
    class Model {
        +__init__(vocab)
        +forward() Dict
        +get_metrics(reset) Dict
        +forward_on_instance(instance) Dict
        +forward_on_instances(instances) List[Dict]
        +get_regularization_penalty() Tensor
        +make_output_human_readable(output_dict) Dict
        +load(config, weights_file) Model
    }
```

The base Model class provides these key methods:
- `forward()`: Processes inputs to produce outputs and loss
- `make_output_human_readable()`: Converts model outputs to readable format
- `get_metrics()`: Returns evaluation metrics
- `forward_on_instance(s)`: Convenience methods for prediction
- `load()`: Static method to load a saved model

Sources: [allennlp/models/model.py](), [allennlp/models/simple_tagger.py:109-204]()

## Model Registry System

AllenNLP uses a registry pattern to enable instantiation of models from configuration files. Models register themselves with a name that can be referenced in configuration.

```mermaid
flowchart LR
    A["JSON Configuration"] --> B["Params Object"]
    B --> C["Model Type"]
    C --> D["Registry"]
    D --> E["Model Class"]
    E --> F["Model Instance"]
    
    subgraph "Model Registry Example"
        direction TB
        G["@Model.register('simple_tagger')"]
        H["class SimpleTagger(Model)"]
        G --> H
    end
```

Models are registered using `@Model.register("name")` decorator, allowing them to be instantiated via configuration.

Sources: [allennlp/models/simple_tagger.py:18-19]()

## Model Types

AllenNLP includes implementations for various NLP tasks. Here's a sampling of model types:

| Model Type | Purpose | Example Classes |
|------------|---------|-----------------|
| Sequence Taggers | Token-level classification | `SimpleTagger` |
| Text Classifiers | Document classification | `BasicClassifier` |
| Encoder-Decoders | Seq2seq generation | `SimpleSeq2Seq` |
| Language Models | Text generation | `LanguageModel` |
| Reading Comprehension | Question answering | `BidirectionalAttentionFlow` |
| Semantic Parsing | Text-to-code translation | `SemanticParser` |

Each model is specialized for specific NLP tasks but follows the common interface defined by the base Model class.

Sources: [allennlp/models/simple_tagger.py:18-220]()

## Anatomy of a Model Implementation

Let's examine the structure of a typical AllenNLP model implementation using `SimpleTagger` as an example:

```mermaid
flowchart TD
    A["Input: tokens, tags"] --> B["Text Embedding"]
    B --> C["Sequence Encoding"]
    C --> D["Tag Projection"]
    D --> E["Loss Calculation"]
    E --> F["Output: logits, probabilities, loss"]
    
    G["make_output_human_readable"] --> H["Convert indices to readable tags"]
    
    I["get_metrics"] --> J["Return accuracy and F1 metrics"]
```

Key components of a model implementation:
1. `__init__`: Sets up internal modules like embedders and encoders
2. `forward`: Processes inputs, computes outputs and loss
3. `make_output_human_readable`: Converts numerical outputs to human-readable form
4. `get_metrics`: Reports evaluation metrics

Sources: [allennlp/models/simple_tagger.py:55-219]()

## Model Archival System

AllenNLP provides a robust system for saving and loading trained models, enabling model sharing and deployment.

```mermaid
flowchart LR
    A["Trained Model"] --> B["archive_model()"]
    B --> C["model.tar.gz"]
    C --> D["load_archive()"]
    D --> E["Archive Object"]
    E --> F["Model"]
    E --> G["Config"]
    E --> H["Dataset Reader"]
    
    subgraph "Archive Contents"
        I["weights.th"]
        J["config.json"]
        K["vocabulary/"]
        L["meta.json"]
    end
```

The archival system creates `.tar.gz` files containing everything needed to reproduce a model:
- Model weights 
- Configuration
- Vocabulary
- Metadata

Sources: [allennlp/models/archival.py:28-338]()

### Archiving a Model

The `archive_model` function creates a tarball containing the model's weights, configuration, and vocabulary:

```python
archive_path = archive_model(
    serialization_dir="training_output",
    weights="best.th",  # Optional, defaults to best.th
    archive_path=None,  # Optional, defaults to model.tar.gz in serialization_dir
    include_in_archive=None  # Optional, additional files to include
)
```

Sources: [allennlp/models/archival.py:112-181]()

### Loading an Archived Model

The `load_archive` function loads a model from an archive:

```python
archive = load_archive(
    archive_file="model.tar.gz",
    cuda_device=-1,  # CPU, or GPU number
    overrides="",    # Optional JSON overrides
    weights_file=None  # Optional alternate weights file
)
model = archive.model
```

Sources: [allennlp/models/archival.py:184-256]()

## Creating Custom Models

To create a custom model in AllenNLP:

1. Inherit from `Model`
2. Register with `@Model.register("name")`
3. Implement required methods:
   - `__init__`
   - `forward`
   - `make_output_human_readable`
   - `get_metrics`

At minimum, your model needs to:
- Accept input tensors
- Produce outputs with predicted values
- Calculate loss if applicable
- Track relevant metrics

Custom models can be referenced in config files and work with the training/evaluation infrastructure.

Sources: [allennlp/models/simple_tagger.py:18-220](), [allennlp/models/model.py]()

## Predictors and Model Usage

Once a model is trained and archived, it can be used for predictions via Predictor classes. Predictors handle:

1. Converting raw input (text) to model-ready instances
2. Running the model on these instances
3. Converting model outputs to human-readable predictions

For more information on predictors, see [Predictors and Interpretation](#4.2).

Sources: [allennlp/models/simple_tagger.py:219-220]()

## Integration with Training

Models integrate with the training system through:
- The `forward` method, which computes loss
- The `get_metrics` method, which reports performance
- The archival system, which saves model checkpoints

The trainer calls the model's `forward` method with batches of data, computes gradients from the loss, and updates parameters.

For details on the training process, see [Training System](#3).

Sources: [tests/models/simple_tagger_test.py:15-72]()

---

