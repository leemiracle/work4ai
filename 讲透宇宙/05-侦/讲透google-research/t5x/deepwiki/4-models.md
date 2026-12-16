<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 4 Models · fetched 2026-11-24 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/models.md](docs/models.md)
- [docs/usage/decoding.md](docs/usage/decoding.md)
- [docs/usage/eval.md](docs/usage/eval.md)
- [docs/usage/finetune.md](docs/usage/finetune.md)
- [docs/usage/gin.md](docs/usage/gin.md)
- [docs/usage/infer-files.md](docs/usage/infer-files.md)
- [docs/usage/infer-seqio.md](docs/usage/infer-seqio.md)
- [docs/usage/metrics.md](docs/usage/metrics.md)
- [docs/usage/partitioning.md](docs/usage/partitioning.md)
- [docs/usage/pretrain.md](docs/usage/pretrain.md)
- [t5x/decoding.py](t5x/decoding.py)
- [t5x/decoding_test.py](t5x/decoding_test.py)
- [t5x/models.py](t5x/models.py)
- [t5x/models_test.py](t5x/models_test.py)

</details>



This document provides an overview of the model architecture system in T5X, explaining the types of models available, their interfaces, and how they interact with other components of the framework. For information about specific model configurations and pre-trained models, see the models documentation that lists available checkpoints.

## Model Architecture Overview

T5X models are built around a flexible architecture that provides abstractions for Transformer-based sequence models. The framework supports both encoder-decoder models (like T5) and decoder-only language models, with a common interface for training, evaluation, and inference.

```mermaid
classDiagram
    class BaseModel {
        <<abstract>>
        +loss_fn()
        +eval_fn()
        +predict_batch()
        +predict_batch_with_aux()
        +score_batch()
        +get_initial_variables()
    }
    
    class BaseTransformerModel {
        <<abstract>>
        +_compute_logits()
        +_compute_metrics()
    }
    
    class EncoderDecoderModel {
        +module
        +predict_batch_with_aux()
        +score_batch()
        +get_initial_variables()
    }
    
    class DecoderOnlyModel {
        +module
        +predict_batch_with_aux()
        +score_batch()
        +get_initial_variables()
    }
    
    BaseModel <|-- BaseTransformerModel
    BaseTransformerModel <|-- EncoderDecoderModel
    BaseTransformerModel <|-- DecoderOnlyModel
```

Sources: [t5x/models.py:113-233](). [t5x/models.py:236-357](). [t5x/models.py:364-812](). [t5x/models.py:815-1003]().

## Core Model Classes

### BaseModel

`BaseModel` is the abstract base class that defines the interface that all T5X models must implement. It provides methods for:

- Computing loss and metrics on input batches
- Making predictions
- Scoring sequences (computing log-probabilities)
- Getting initial variables (model weights)

Each model is initialized with an `optimizer_def` that defines how parameter updates are computed during training.

Key methods:
- `loss_fn`: Computes loss and metrics on a batch
- `eval_fn`: Evaluates the model on a batch (similar to `loss_fn` but with dropout disabled)
- `predict_batch`: Generates predictions for a batch of inputs
- `predict_batch_with_aux`: Generates predictions with auxiliary outputs (e.g., scores)
- `score_batch`: Computes log-likelihood scores for sequences
- `get_initial_variables`: Creates initial model variables

Sources: [t5x/models.py:113-233]().

### BaseTransformerModel

`BaseTransformerModel` extends `BaseModel` with common functionality for Transformer-based models. It adds methods for computing logits (model outputs before softmax) and computing metrics. 

This class provides a standard implementation of `loss_fn` that uses a cross-entropy loss with optional label smoothing and z-loss (for numerical stability). Implementations must provide a `_compute_logits` method.

Additional key methods:
- `_compute_logits`: Abstract method that computes logits from inputs
- `_compute_metrics`: Computes metrics from logits and targets

Sources: [t5x/models.py:236-357]().

### EncoderDecoderModel

`EncoderDecoderModel` implements a standard encoder-decoder Transformer architecture like the one used in T5. It processes input sequences with an encoder and generates output sequences with a decoder.

This class handles:
- Initializing the model with appropriate vocabularies
- Computing logits for both training and inference
- Computing sequence scores for evaluation
- Managing the decoding process (beam search or sampling)

Key functionality includes:
- Support for beam search and other decoding methods
- Prompt-based generation (through `prompt_with_targets`)
- Handling of encoder-decoder attention caching for faster inference

Sources: [t5x/models.py:364-812]().

### DecoderOnlyModel

`DecoderOnlyModel` implements a decoder-only architecture similar to traditional language models or the "Prefix LM" architecture from the T5 paper. It processes a single sequence of tokens where some tokens may be treated as "inputs" (bidirectional attention) and others as "targets" (causal attention).

This class handles:
- Computing causal or bidirectional attention patterns
- Managing the auto-regressive decoding process
- Computing sequence log-probabilities for tasks like language modeling

The decoder-only architecture is useful for:
- Traditional language modeling tasks
- Prefix language modeling (where context is processed bidirectionally)
- Applications where the distinction between "encoder" and "decoder" isn't needed

Sources: [t5x/models.py:815-1003]().

## Decoding Process

T5X models support various decoding strategies, including beam search and temperature sampling. The decoding process converts token IDs into logits (scores for each vocabulary item) and then samples or searches for the most likely sequence.

```mermaid
flowchart TD
    subgraph Dec["Decoding Process"]
        direction LR
        Inputs["Input Tokens"] --> TokensToLogits["Tokens To Logits <br> Function"]
        TokensToLogits --> DecodeFn["Decode Function <br> (beam_search/temperature_sample)"]
        DecodeFn --> Outputs["Output Sequences"]
        
        subgraph Cache["Decoding Cache"]
            KVCache["Key-Value Cache"]
            PositionIdx["Position Index"]
        end
        
        TokensToLogits <-->|"update"| Cache
        DecodeFn -->|"manages"| Cache
    end
```

The decoding process involves:

1. **Tokens to Logits Conversion**: A function that takes the current token IDs and cache, and returns the next-token logits
2. **Decoding Strategy**: Algorithms like beam search or temperature sampling that determine which tokens to generate
3. **Cache Management**: Maintaining a cache of key-value pairs from previous attention computations for efficiency

### Decoding Strategies

T5X provides two main decoding strategies:

1. **Beam Search**: Maintains multiple "beams" (partial sequences) and expands the most promising ones at each step
2. **Temperature Sampling**: Samples from the probability distribution, with parameters like temperature, top-k, and top-p filtering

The decoding strategy is configured through the `decode_fn` parameter of the model, and additional parameters can be passed through `decoder_params`.

Sources: [t5x/decoding.py:15-135](). [t5x/decoding.py:723-1157](). [t5x/models.py:373-383]().

## Model Interaction with Other Components

Models in T5X interact with several other components of the system, particularly the training system and the data pipeline.

```mermaid
flowchart TD
    subgraph ModelSystem["Model System"]
        direction TB
        BaseModel["BaseModel"]
        ModelParams["Model Parameters"]
        DecodingFn["Decoding Functions"]
    end
    
    subgraph Training["Training System"]
        direction TB
        Trainer["Trainer"]
        Optimizer["Optimizer"]
        TrainState["Train State"]
        Partitioner["Partitioner"]
    end
    
    subgraph Data["Data Pipeline"]
        direction TB
        FeatureConverter["Feature Converter"]
        TaskMixture["Tasks/Mixtures"]
        Batch["Batched Examples"]
    end
    
    TaskMixture -->|"processed by"| FeatureConverter
    FeatureConverter -->|"creates"| Batch
    Batch -->|"input to"| Trainer
    
    Trainer -->|"calls"| BaseModel
    BaseModel -->|"uses"| ModelParams
    BaseModel -->|"uses"| DecodingFn
    
    Trainer -->|"updates"| TrainState
    TrainState -->|"contains"| ModelParams
    TrainState -->|"contains"| Optimizer
    
    Partitioner -->|"partitions"| ModelParams
```

### Feature Converters

Each model type defines a `FEATURE_CONVERTER_CLS` that specifies how input examples should be preprocessed before being fed to the model. For example:

- `EncoderDecoderModel` uses `seqio.EncDecFeatureConverter`
- `DecoderOnlyModel` uses `seqio.DecoderFeatureConverter`

The feature converter handles tasks like adding the appropriate special tokens, padding, and formatting the inputs and targets as expected by the model.

Sources: [t5x/models.py:367](). [t5x/models.py:829]().

### Training Loop Integration

Models provide the `loss_fn` method which is called by the trainer during training. This method:

1. Computes logits for the current batch
2. Calculates loss using cross-entropy with optional label smoothing and z-loss
3. Computes metrics like accuracy and token counts
4. Returns the loss and metrics for optimization and logging

During evaluation and inference, the trainer calls `eval_fn`, `predict_batch`, or `predict_batch_with_aux` depending on the operation being performed.

Sources: [t5x/models.py:288-337](). [t5x/models.py:154-175]().

## Using Models in T5X

### Model Configuration

Models are typically configured using Gin files. The configuration specifies the model architecture, vocabulary, optimizer, and other parameters. For example:

```gin
# Configure an EncoderDecoderModel
models.EncoderDecoderModel:
  module = @network.Transformer()
  input_vocabulary = @seqio.SentencePieceVocabulary()
  output_vocabulary = @seqio.SentencePieceVocabulary()
  optimizer_def = @optimizers.AdamW()
  decode_fn = @decoding.beam_search
```

### Instantiating Models

Models can be instantiated programmatically by providing the required parameters:

```python
model = models.EncoderDecoderModel(
    module=network.Transformer(...),
    input_vocabulary=vocab,
    output_vocabulary=vocab,
    optimizer_def=optimizers.AdamW(...),
    decode_fn=decoding.beam_search
)
```

### Customizing Decoding

The decoding behavior can be customized by providing a different `decode_fn` or by passing parameters through `decoder_params`:

```python
# Use temperature sampling instead of beam search
model = models.EncoderDecoderModel(
    ...,
    decode_fn=decoding.temperature_sample
)

# Configure decoding parameters
predictions = model.predict_batch_with_aux(
    params=params,
    batch=batch,
    decoder_params={
        'temperature': 0.8,
        'topk': 40,
    }
)
```

Sources: [t5x/models.py:583-644](). [t5x/decoding.py:115-344]().

## Model Evaluation and Scoring

Models provide methods for evaluating and scoring sequences:

- `eval_fn`: Computes loss and metrics on a batch (used for evaluation during training)
- `score_batch`: Computes log-likelihood scores for sequences (useful for tasks like perplexity calculation)

Scoring is done by computing the cross-entropy loss without teacher forcing and then summing the per-token scores to get a sequence-level score.

Sources: [t5x/models.py:154-175](). [t5x/models.py:760-812](). [t5x/models.py:948-1003]().

## Model Integration with Partitioning

Large models can be partitioned across multiple devices using T5X's partitioning system. Models interact with this system through:

1. Providing logical axis annotations for model parameters
2. Using the partitioner for parameter initialization and computation
3. Supporting efficient partitioned decoding

The partitioning system enables training and inference with models that are too large to fit on a single accelerator.

Sources: [docs/usage/partitioning.md:1-101]().

## Summary

T5X provides a flexible model architecture system that can represent various Transformer-based architectures. The core classes are:

- `BaseModel`: The abstract interface for all models
- `BaseTransformerModel`: Common functionality for Transformer models
- `EncoderDecoderModel`: Implementation of encoder-decoder models like T5
- `DecoderOnlyModel`: Implementation of decoder-only language models

Models integrate with the rest of the T5X system through well-defined interfaces for training, evaluation, and inference, making it easy to experiment with different architectures and decoding strategies.

---

