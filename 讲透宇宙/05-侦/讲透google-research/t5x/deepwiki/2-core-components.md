<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/t5x · page 2 Core Components · fetched 2026-11-24 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5x/decoding.py](t5x/decoding.py)
- [t5x/decoding_test.py](t5x/decoding_test.py)
- [t5x/metrics.py](t5x/metrics.py)
- [t5x/metrics_test.py](t5x/metrics_test.py)
- [t5x/models.py](t5x/models.py)
- [t5x/models_test.py](t5x/models_test.py)
- [t5x/trainer.py](t5x/trainer.py)
- [t5x/trainer_test.py](t5x/trainer_test.py)

</details>



This page provides an overview of T5X's core architectural components and how they interact. This document focuses on the fundamental building blocks of the T5X framework - models, training, decoding, and metrics - that form the backbone of the system.

For detailed information about the training system, see [Training System](#3). For more on models, see [Models](#4).

## System Architecture Overview

```mermaid
graph TD
    subgraph "T5X Core Architecture"
        Models["Model System"]
        Training["Training System"]
        Decoding["Decoding System"] 
        Metrics["Metrics System"]
    end

    Models -->|uses| Decoding
    Models -->|produces| Metrics
    Training -->|manages| Models
    Training -->|collects| Metrics
    Decoding -->|generates| Metrics
```

The T5X framework is built around four primary component systems:

1. **Model System**: Defines model architectures, loss computation, and prediction interfaces
2. **Training System**: Orchestrates model training, evaluation, and checkpointing
3. **Decoding System**: Implements text generation algorithms like beam search
4. **Metrics System**: Collects and processes metrics during training and evaluation

## Model System

The model system provides the foundation for building and working with neural network models in T5X. It defines interfaces for model initialization, loss computation, and text generation.

### Model Class Hierarchy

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
        -_compute_logits()
        +loss_fn()
        +_compute_metrics()
    }
    
    class EncoderDecoderModel {
        +get_initial_variables()
        +_compute_logits()
        +_compute_logits_from_slice()
        +predict_batch_with_aux()
        +score_batch()
    }
    
    class DecoderOnlyModel {
        +get_initial_variables()
        +_compute_logits()
        +_compute_logits_from_slice()
        +predict_batch_with_aux()
        +score_batch()
    }
    
    BaseModel <|-- BaseTransformerModel
    BaseTransformerModel <|-- EncoderDecoderModel
    BaseTransformerModel <|-- DecoderOnlyModel
```

Sources: [t5x/models.py:113-233](), [t5x/models.py:236-356](), [t5x/models.py:364-812](), [t5x/models.py:815-1011]()

### BaseModel

`BaseModel` is an abstract base class that defines the core interface for all models in T5X. It provides methods for:

- Computing loss and metrics (`loss_fn`)
- Running evaluation (`eval_fn`)
- Generating predictions (`predict_batch` and `predict_batch_with_aux`)
- Scoring sequences (`score_batch`)
- Initializing model variables (`get_initial_variables`)

Each model subclass must implement these methods to provide the specific behavior for their architecture.

Sources: [t5x/models.py:113-233]()

### BaseTransformerModel

`BaseTransformerModel` extends `BaseModel` to provide functionality common to transformer-based models. It handles loss calculation using cross-entropy and manages various transformer-specific features. It requires subclasses to implement:

- `_compute_logits`: Compute model logits from input batch
- `predict_batch_with_aux`: Generate predictions 
- `score_batch`: Score input-output pairs
- `get_initial_variables`: Initialize model parameters

Sources: [t5x/models.py:236-356]()

### EncoderDecoderModel and DecoderOnlyModel

T5X provides two concrete model implementations:

1. `EncoderDecoderModel`: A T5-style encoder-decoder architecture with separate encoder and decoder components. Suited for sequence-to-sequence tasks.

2. `DecoderOnlyModel`: A decoder-only architecture (similar to GPT models) that can optionally support bidirectional attention in the input prefix (referred to as "Prefix LM" in the literature).

Both classes implement the abstract methods from their parent classes and provide model-specific decoding logic.

Sources: [t5x/models.py:364-812](), [t5x/models.py:815-1011]()

## Training System

The training system orchestrates model training, evaluation, and metric collection.

### Trainer and MetricsManager

```mermaid
classDiagram
    class BaseTrainer {
        <<abstract>>
        -_train_state
        -_model
        -_partitioner
        -_base_rng
        +train()
        +eval()
        +compile_train()
        +compile_eval()
        +_partitioned_train_step*
        +_partitioned_eval_step*
    }
    
    class MetricsManager {
        -_writer
        -_name
        -_duration_timer
        +write_scalar()
        +write_scalars()
        +write_metrics_summary()
        +start_duration_timer()
        +flush()
    }
    
    BaseTrainer --> MetricsManager : uses
    BaseTrainer --> "1" train_state_lib.TrainState : manages
    BaseTrainer --> "1" models.BaseModel : trains
```

Sources: [t5x/trainer.py:450-701](), [t5x/trainer.py:290-444]()

The training system revolves around the `BaseTrainer` abstract class, which defines the interface for training a model. The trainer:

1. Manages model state through a `TrainState` object
2. Coordinates training and evaluation steps 
3. Collects and reports metrics
4. Handles device partitioning for distributed training

A companion class, `MetricsManager`, handles the collection, processing, and reporting of metrics during training and evaluation. It:

1. Records scalar values and metrics
2. Measures timing for performance tracking
3. Writes metrics summaries to storage (e.g., TensorBoard)

Sources: [t5x/trainer.py:290-444](), [t5x/trainer.py:450-701]()

### Training Flow

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Trainer as BaseTrainer
    participant Model as BaseModel
    participant MetricsManager
    
    Main->>Trainer: train(batch_iter, num_steps)
    activate Trainer
    
    loop For each step
        Trainer->>Trainer: Start timer
        Trainer->>+Model: loss_fn(params, batch)
        Model-->>-Trainer: loss, metrics
        Trainer->>Trainer: Update train_state
        Trainer->>Trainer: Merge metrics
    end
    
    Trainer->>MetricsManager: write_metrics_summary()
    activate MetricsManager
    MetricsManager->>MetricsManager: Calculate timing
    MetricsManager->>MetricsManager: Process metrics
    MetricsManager-->>Trainer: Metric values
    deactivate MetricsManager
    
    Trainer-->>Main: Metric values
    deactivate Trainer
```

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:382-436]()

The training flow begins with the `train` method on `BaseTrainer`, which:

1. Gets the current train state
2. Iterates over batches from a data iterator
3. For each batch, calls `_partitioned_train_step` to:
   - Compute model loss and gradients
   - Update model parameters
   - Collect metrics
4. Updates the train state with new parameters
5. Returns collected metrics

Helper functions `accumulate_grads_microbatched` and `apply_grads` support gradient accumulation and parameter updates, enabling features like gradient accumulation for large batches.

Sources: [t5x/trainer.py:537-579](), [t5x/trainer.py:704-896]()

## Decoding System

The decoding system provides mechanisms for generating text from models, supporting methods like beam search and temperature sampling.

### Decoding Architecture

```mermaid
graph TD
    subgraph "Decoding Components"
        DS["DecodingState"]
        TTL["TokensIdsToLogitsCallable"]
        DFC["DecodeFnCallable"]
        BS["beam_search()"]
        TS["temperature_sample()"]
    end
    
    Models["EncoderDecoderModel/\nDecoderOnlyModel"] --> |creates| TTL
    Models --> |passes to| DFC
    DFC --> |implements| BS
    DFC --> |implements| TS
    BS --> |updates| DS
    TS --> |updates| DS
    DS --> |passed to| TTL
    TTL --> |receives| DS
    TTL --> |returns| Logits["Logits + Updated Cache"]
```

Sources: [t5x/decoding.py:42-66](), [t5x/decoding.py:54-71](), [t5x/decoding.py:73-110](), [t5x/models.py:583-758]()

The decoding system is built around several key interfaces and classes:

1. `DecodingState`: A dataclass holding the current state of decoding, including:
   - Current position in the sequence
   - Generated tokens so far
   - Current token
   - Attention cache

2. `TokensIdsToLogitsCallable`: A function type that takes a `DecodingState` and returns logits and an updated cache.

3. `DecodeFnCallable`: A function type for decoding algorithms that generate multiple tokens given an initial state.

The two primary implementations of `DecodeFnCallable` are:
- `beam_search`: Uses beam search to find high-probability sequences
- `temperature_sample`: Uses sampling with temperature to generate diverse outputs

Sources: [t5x/decoding.py:42-66](), [t5x/decoding.py:54-71](), [t5x/decoding.py:73-110](), [t5x/decoding.py:115-344]()

### Decoding Process Flow

```mermaid
sequenceDiagram
    participant Model as EncoderDecoderModel
    participant Decoder as decode_fn
    participant TTL as tokens_to_logits
    
    Model->>Model: predict_batch_with_aux()
    activate Model
    
    Model->>Model: encode inputs
    Model->>Model: initialize cache
    Model->>+Decoder: decode_fn(inputs, cache, tokens_to_logits)
    
    loop Until complete or max length
        Decoder->>+TTL: tokens_to_logits(decoding_state)
        TTL->>TTL: compute logits from model
        TTL-->>-Decoder: logits, updated_cache
        Decoder->>Decoder: Apply decoding strategy
        Decoder->>Decoder: Update sequences
    end
    
    Decoder-->>-Model: decoded_sequences, scores
    Model-->>Model: Process results
    deactivate Model
```

Sources: [t5x/models.py:583-758](), [t5x/decoding.py:115-344]()

The decoding process typically follows these steps:

1. The model's `predict_batch_with_aux` method is called with input tokens
2. The model encodes the inputs and prepares the initial decoding state
3. The model creates a `tokens_to_logits` function that uses the model to generate logits
4. A decoding function (e.g., `beam_search` or `temperature_sample`) is called with:
   - Input tokens
   - Initial cache
   - The `tokens_to_logits` function
5. The decoding function iteratively:
   - Calls `tokens_to_logits` to get next token probabilities
   - Updates the generated sequences using its strategy
   - Continues until an end condition is met (max length or EOS token)
6. The model processes the results and returns the decoded sequences

Sources: [t5x/models.py:583-758](), [t5x/decoding.py:115-344]()

## Metrics System

The metrics system collects, processes, and reports metrics during training and evaluation.

### Metric Classes

```mermaid
classDiagram
    class Metric {
        <<interface>>
        +from_model_output()
        +merge()
        +compute()
    }
    
    class Sum {
        +total
        +from_model_output()
        +merge()
        +compute()
    }
    
    class Step {
        +steps
        +replace_steps()
        +compute()
    }
    
    class AveragePerStep {
        +total
        +steps
        +from_model_output()
        +merge()
        +compute()
    }
    
    class Time {
        +duration
        +replace_duration()
        +merge()
        +compute()
    }
    
    class StepsPerTime {
        +steps
        +duration
        +from_model_output()
        +merge()
        +compute()
    }
    
    Metric <|-- Sum
    Metric <|-- Step
    Step <|-- AveragePerStep
    Metric <|-- Time
    Step <|-- StepsPerTime
    Time <|-- StepsPerTime
```

Sources: [t5x/metrics.py:52-66](), [t5x/metrics.py:84-102](), [t5x/metrics.py:106-141](), [t5x/metrics.py:145-179](), [t5x/metrics.py:182-216](), [t5x/metrics.py:219-246]()

T5X provides several custom metric classes built on CLU metrics:

1. `Sum`: Computes the sum of values
2. `Step`: Abstract class for metrics that track steps
3. `AveragePerStep`: Calculates value per step (total / steps)
4. `Time`: Tracks timing information
5. `StepsPerTime`: Calculates steps per time unit (for throughput)

These metric classes follow a common interface:
- `from_model_output`: Create a metric from model outputs
- `merge`: Combine metrics from multiple steps
- `compute`: Calculate the final metric value

The metrics system also provides utilities to:
- Set durations for time-based metrics
- Set step counts for step-based metrics
- Convert between metric formats

Sources: [t5x/metrics.py:52-246](), [t5x/metrics.py:292-313]()

### Metrics Integration

```mermaid
graph TD
    subgraph "Metrics Collection Flow"
        Model["BaseModel"]
        Trainer["BaseTrainer"]
        MM["MetricsManager"]
        Consumer["TensorBoard/Logging"]
    end
    
    Model -->|"loss_fn() computes metrics"| Metrics["Metrics Map"]
    Trainer -->|"collects during training"| Metrics
    Metrics -->|"write_metrics_summary()"| MM
    MM -->|"processes and writes"| Consumer
```

Sources: [t5x/models.py:287-356](), [t5x/trainer.py:382-436](), [t5x/trainer.py:537-579]()

Metrics are integrated throughout the T5X system:

1. Models compute metrics during `loss_fn` and other methods
2. The trainer collects metrics during training and evaluation steps
3. `MetricsManager` processes metrics and writes them to TensorBoard or logs
4. Common metrics include:
   - Loss and accuracy values
   - Training speed (steps per second)
   - Parameter statistics (gradients, weights)

The metrics flow typically involves:
1. Model methods returning metrics along with primary outputs
2. Trainer accumulating metrics across steps
3. At the end of training/evaluation, metrics being processed and reported

Sources: [t5x/models.py:287-356](), [t5x/trainer.py:382-436](), [t5x/trainer.py:537-579]()

## Component Interactions

The core components work together to form a cohesive system:

1. **Model Components**:
   - Define the neural network architecture
   - Implement loss computation and prediction logic
   - Use the decoding system for text generation

2. **Trainer Components**:
   - Manage model state and optimization
   - Coordinate training and evaluation steps
   - Collect and report metrics

3. **Decoding Components**:
   - Implement text generation algorithms
   - Interface with models to obtain next-token probabilities
   - Support different decoding strategies

4. **Metrics Components**:
   - Collect performance and quality metrics
   - Process and aggregate metrics across steps
   - Report metrics for monitoring and analysis

Together, these components provide a flexible and efficient framework for training and using transformer models for natural language processing tasks.

---

