<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/makemore · page 5 Training Process · fetched 2026-11-26 -->

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [makemore.py](makemore.py)

</details>



This document provides a detailed explanation of the training process in the makemore repository. It covers how data is loaded, how models are trained, evaluated, and saved during training. For information about specific model architectures, see [Model Architectures](#3), and for details about text generation after training, see [Text Generation](#6).

## Training Process Overview

The makemore repository implements a flexible training pipeline that works with multiple model architectures. The training process follows a standard machine learning workflow with some specialized components for handling character-level text data.

```mermaid
flowchart TD
    A["names.txt<br>(Input Data)"] --> B["CharDataset"]
    B --> C["InfiniteDataLoader"]
    C --> D["Training Loop"]
    D --> E["Model Forward Pass"]
    E --> F["Loss Calculation"]
    F --> G["Backward Pass"]
    G --> H["Parameter Update"]
    H --> D
    
    D --> I["Periodic Evaluation"]
    I --> J["Model Checkpointing"]
    
    D --> K["Periodic Sampling"]
    
    subgraph "Every 500 Steps"
        I
        J
    end
    
    subgraph "Every 200 Steps"
        K
    end
```

Sources: [makemore.py:667-718]()

## Dataset and Data Loading

### CharDataset

The training process begins with input data that is processed into a `CharDataset`. This dataset handles:

1. Character encoding/decoding
2. Vocabulary creation
3. Padding sequences to uniform length
4. Creating input/target pairs for training

```mermaid
classDiagram
    class CharDataset {
        +words: List[str]
        +chars: List[char]
        +max_word_length: int
        +stoi: Dict[char, int]
        +itos: Dict[int, char]
        +encode(word): Tensor
        +decode(indices): str
        +__getitem__(idx): Tuple[Tensor, Tensor]
        +get_vocab_size(): int
        +get_output_length(): int
        +contains(word): bool
    }
```

The `__getitem__` method of `CharDataset` prepares training examples by:
1. Taking a word from the dataset
2. Converting it to token indices
3. Creating input sequence `x` with a starting token (0) followed by the word
4. Creating target sequence `y` with the word followed by a stop token (0)
5. Setting remaining positions in `y` to -1 to mask the loss

Sources: [makemore.py:506-543](), [makemore.py:545-572]()

### InfiniteDataLoader

A custom `InfiniteDataLoader` class provides an endless stream of randomly sampled batches for training:

```mermaid
flowchart TD
    A["CharDataset"] --> B["RandomSampler<br>(with replacement)"]
    B --> C["DataLoader"]
    C --> D["InfiniteDataLoader.next()"]
    D --> E["Training Batch"]
    E --> D
```

The loader ensures training can continue indefinitely without exhausting the dataset.

Sources: [makemore.py:574-591](), [makemore.py:665]()

## Model Forward Pass and Loss Calculation

Each model implements a `forward` method that:

1. Takes input sequences (`idx`)
2. Optionally takes target sequences (`targets`)
3. Computes logits (unnormalized predictions)
4. If targets are provided, calculates cross-entropy loss

```mermaid
flowchart LR
    A["Input Batch (idx)"] --> B["Model.forward()"]
    C["Target Batch (targets)"] --> B
    B --> D["Logits"]
    B --> E["Loss"]
    
    subgraph "Model Specific Implementation"
        B
    end
```

The loss calculation uses PyTorch's `F.cross_entropy` with `ignore_index=-1` to mask padded positions.

Sources: [makemore.py:136-156](), [makemore.py:246-251](), [makemore.py:320-345](), [makemore.py:376-394](), [makemore.py:414-423]()

## Optimization

The training process uses the AdamW optimizer with the following default parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | 5e-4 | Controls step size during optimization |
| Weight Decay | 0.01 | L2 regularization strength |
| Betas | (0.9, 0.99) | Exponential decay rates for moment estimates |
| Epsilon | 1e-8 | Small constant for numerical stability |

The optimization step follows the standard PyTorch procedure:
1. Zero gradients
2. Backward pass to compute gradients
3. Optimizer step to update weights

Sources: [makemore.py:662](), [makemore.py:682-685]()

## Training Loop

The main training loop iteratively:

1. Samples batches using the `InfiniteDataLoader`
2. Transfers the batch to the target device (CPU/CUDA/MPS)
3. Performs a forward pass through the model to get logits and loss
4. Computes gradients with backpropagation
5. Updates model parameters
6. Logs progress
7. Periodically evaluates on train/test sets
8. Saves improved model checkpoints
9. Samples from the model to demonstrate generation capability

```mermaid
sequenceDiagram
    participant L as "Training Loop"
    participant D as "InfiniteDataLoader"
    participant M as "Model"
    participant O as "Optimizer"
    participant E as "Evaluator"
    participant F as "File System"
    
    loop Until max_steps
        L->>D: batch_loader.next()
        D-->>L: X, Y batch
        L->>M: model(X, Y)
        M-->>L: logits, loss
        L->>M: zero_grad()
        L->>L: loss.backward()
        L->>O: optimizer.step()
        
        alt Every 500 steps
            L->>E: evaluate(model, train_dataset)
            E-->>L: train_loss
            L->>E: evaluate(model, test_dataset)
            E-->>L: test_loss
            
            alt test_loss < best_loss
                L->>F: Save model checkpoint
                L->>L: Update best_loss
            end
        end
        
        alt Every 200 steps
            L->>M: print_samples()
        end
    end
```

Sources: [makemore.py:667-718]()

## Evaluation

The evaluation process:

1. Switches the model to evaluation mode
2. Creates a DataLoader for the dataset
3. Runs batches through the model without gradient computation
4. Collects losses
5. Calculates and returns the mean loss
6. Resets the model to training mode

The evaluation is performed every 500 training steps on both training and test datasets to monitor progress and detect overfitting.

Sources: [makemore.py:487-501](), [makemore.py:697-709]()

## Model Checkpointing

The training process saves model checkpoints based on validation performance:

1. Every 500 steps, the model is evaluated on the test dataset
2. If the test loss is better than the previous best loss, the model is saved
3. Checkpoints are saved to `{work_dir}/model.pt`

This ensures that training preserves the model with the best generalization performance, not just the final model.

```mermaid
flowchart TD
    A["Evaluation on Test Set"] --> B{"Is test_loss < best_loss?"}
    B -->|Yes| C["Save model to {work_dir}/model.pt"]
    C --> D["Update best_loss"]
    B -->|No| E["Continue Training"]
```

Sources: [makemore.py:704-709]()

## Progress Monitoring

The training process provides three forms of progress monitoring:

1. **Regular logging**: Every 10 steps, the current loss and step time are printed
2. **TensorBoard logging**: Train and test losses are recorded to TensorBoard every 500 steps
3. **Sample generation**: Every 200 steps, sample outputs are generated and categorized as:
   - In training set
   - In test set
   - New (not seen before)

This provides both quantitative metrics and qualitative examples to assess model progress.

Sources: [makemore.py:693-694](), [makemore.py:699-703](), [makemore.py:712-713](), [makemore.py:459-485]()

## Command-Line Training Configuration

The training process can be configured through multiple command-line arguments that control:

- Data input/output paths
- Model architecture selection
- Model hyperparameters (layers, heads, embedding dimensions)
- Training parameters (batch size, learning rate, weight decay)
- Device selection (CPU/CUDA/MPS)
- Early stopping via max_steps

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Data Configuration"]
    A --> C["Model Configuration"]
    A --> D["Training Configuration"]
    A --> E["Hardware Configuration"]
    
    B --> B1["--input-file"]
    B --> B2["--work-dir"]
    
    C --> C1["--type (bigram|mlp|rnn|gru|bow|transformer)"]
    C --> C2["--n-layer"]
    C --> C3["--n-head"]
    C --> C4["--n-embd/n-embd2"]
    
    D --> D1["--batch-size"]
    D --> D2["--learning-rate"]
    D --> D3["--weight-decay"]
    D --> D4["--max-steps"]
    
    E --> E1["--device"]
    E --> E2["--num-workers"]
```

Sources: [makemore.py:596-619]()

---

