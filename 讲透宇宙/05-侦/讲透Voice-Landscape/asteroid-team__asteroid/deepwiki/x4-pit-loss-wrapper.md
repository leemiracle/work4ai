<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · extra page PIT Loss Wrapper · fetched 2026-12-09 -->

# PIT Loss Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/losses/__init__.py](asteroid/losses/__init__.py)
- [asteroid/losses/mse.py](asteroid/losses/mse.py)
- [asteroid/losses/pit_wrapper.py](asteroid/losses/pit_wrapper.py)
- [asteroid/losses/sdr.py](asteroid/losses/sdr.py)
- [asteroid/losses/sinkpit_wrapper.py](asteroid/losses/sinkpit_wrapper.py)
- [asteroid/utils/parser_utils.py](asteroid/utils/parser_utils.py)
- [tests/losses/pit_wrapper_test.py](tests/losses/pit_wrapper_test.py)
- [tests/losses/sinkpit_wrapper_test.py](tests/losses/sinkpit_wrapper_test.py)

</details>



## Purpose and Overview

The `PITLossWrapper` is a crucial component in Asteroid that implements Permutation Invariant Training (PIT) for audio source separation. It solves the "permutation problem" where the order of separated sources doesn't naturally correspond to the order of reference sources, making straightforward loss calculation ineffective.

For alternative approaches, see other loss wrappers like `MixITLossWrapper` and `SinkPITLossWrapper` in [Loss Functions](#6.1).

## The Permutation Problem

In source separation, a fundamental challenge arises from the ambiguity in the ordering of separated sources:

### Diagram: The Permutation Problem in Source Separation

```mermaid
graph TD
    M["Mixed Audio"] --> Model["Separation Model"]
    Model --> E1["Estimated Source 1"]
    Model --> E2["Estimated Source 2"]
    
    T1["Target Source 1"] -.- L1["?"]
    E1 -.- L1
    T2["Target Source 2"] -.- L2["?"]
    E2 -.- L2
    
    subgraph "Permutation Ambiguity"
        P1["Permutation 1:"]
        P1A["Target 1 → Est 1"]
        P1B["Target 2 → Est 2"]
        
        P2["Permutation 2:"]
        P2A["Target 1 → Est 2"]
        P2B["Target 2 → Est 1"]
    end
```

If we calculate losses using a fixed assignment between estimated and target sources, the model could receive incorrect gradients even when its separation is correct but in a different order. PIT solves this by finding the optimal assignment that minimizes the loss.

Sources: [asteroid/losses/pit_wrapper.py:7-63]()

## How PITLossWrapper Works

The `PITLossWrapper` computes losses for all possible permutations of source assignments and selects the one with the minimum loss:

### Diagram: PITLossWrapper Operation Flow

```mermaid
flowchart TD
    E["est_targets\n(batch, n_src, ...)"] --> PIT["PITLossWrapper"]
    T["targets\n(batch, n_src, ...)"] --> PIT
    
    PIT --> Mode{"pit_from mode?"}
    
    Mode -->|"pw_mtx"| M1["Calculate pairwise loss matrix\ndirectly from loss_func"]
    Mode -->|"pw_pt"| M2["Build pairwise loss matrix\nfrom single-pair loss_func"]
    Mode -->|"perm_avg"| M3["Evaluate all permutations\ndirectly with loss_func"]
    
    M1 --> Algo{"n_src ≤ 3 or\nperm_reduce?"}
    M2 --> Algo
    
    Algo -->|"Yes"| A1["Factorial Method\n(try all permutations)"]
    Algo -->|"No"| A2["Hungarian Algorithm\n(efficient assignment)"]
    
    A1 --> Result["min_loss, batch_indices"]
    A2 --> Result
    M3 --> Result
    
    Result --> Return["Return Loss\n(+ reordered sources if requested)"]
```

Sources: [asteroid/losses/pit_wrapper.py:75-132]()

## Implementation Modes

The wrapper supports three different approaches to computing permutation-invariant losses:

1. **`pw_mtx` (Pairwise Matrix)**: The loss function returns a matrix of shape `(batch, n_src, n_src)` containing losses between all combinations of estimates and targets.

2. **`pw_pt` (Pairwise Point)**: The loss function computes loss for a single estimate-target pair. The wrapper builds the full matrix by calling it for all combinations.

3. **`perm_avg` (Permutation Average)**: The loss function directly computes the average loss for a complete permutation of sources.

Sources: [asteroid/losses/pit_wrapper.py:7-41](), [asteroid/losses/pit_wrapper.py:98-117]()

## Finding the Best Permutation

Two algorithms are used to find the optimal permutation, selected automatically based on the number of sources:

1. **Factorial Method** (`find_best_perm_factorial`): Evaluates all possible permutations. Used for small source counts (≤3) or with custom reduction.

2. **Hungarian Algorithm** (`find_best_perm_hungarian`): An efficient combinatorial optimization algorithm for the assignment problem. Used for larger source counts.

Sources: [asteroid/losses/pit_wrapper.py:197-318]()

## Usage Examples

### Basic Usage

```python
from asteroid.losses import PITLossWrapper, pairwise_neg_sisdr

# Create example data
sources = torch.randn(10, 3, 16000)  # Batch of 10, 3 sources, 16000 samples
est_sources = torch.randn(10, 3, 16000)  # Model estimates

# Create PIT wrapper with SI-SDR loss
loss_func = PITLossWrapper(pairwise_neg_sisdr, pit_from='pw_mtx')

# Compute loss
loss_val = loss_func(est_sources, sources)
```

### With Source Reordering

```python
# Get both loss and reordered sources
loss_val, reordered = loss_func(est_sources, sources, return_est=True)

# Reordered sources match target order for metrics
metrics = compute_metrics(reordered, sources)
```

### Custom Permutation Reduction

```python
def custom_reduce(perm_losses, src):
    # Weight by source energy
    weighted = perm_losses * src.norm(dim=-1, keepdim=True)
    return torch.mean(weighted, dim=-1)

# Create PIT wrapper with custom reduction
loss_func = PITLossWrapper(
    pairwise_neg_sisdr, 
    pit_from='pw_mtx',
    perm_reduce=custom_reduce
)

# Pass additional arguments to the reduce function
loss_val = loss_func(est_sources, sources, reduce_kwargs={'src': sources})
```

Sources: [asteroid/losses/pit_wrapper.py:44-61]()

## Compatible Loss Functions

Asteroid provides several loss functions designed to work with the `PITLossWrapper`:

| Loss Function | Description | Compatible Mode |
|---------------|-------------|----------------|
| `pairwise_neg_sisdr` | Scale-invariant SDR | `pw_mtx` |
| `pairwise_neg_sdsdr` | Scale-dependent SDR | `pw_mtx` |
| `pairwise_neg_snr` | Signal-to-noise ratio | `pw_mtx` |
| `pairwise_mse` | Mean squared error | `pw_mtx` |
| `singlesrc_neg_sisdr` | SI-SDR for single source | `pw_pt` |
| `multisrc_neg_sisdr` | SI-SDR for multiple sources | `perm_avg` |

Sources: [asteroid/losses/sdr.py:5-253](), [asteroid/losses/mse.py:4-71]()

## PITReorder for Evaluation

For evaluation purposes, Asteroid provides a `PITReorder` class that only performs source reordering without computing loss gradients:

```python
from asteroid.losses import PITReorder, pairwise_neg_sisdr

# Create reorderer
reorderer = PITReorder(pairwise_neg_sisdr, pit_from='pw_mtx')

# Get reordered sources to match reference order
reordered = reorderer(est_sources, sources)

# Calculate metrics using reordered sources
metrics = compute_metrics(reordered, sources)
```

Sources: [asteroid/losses/pit_wrapper.py:321-333]()

## Technical Implementation Details

- The wrapper handles batch processing, allowing efficient training on multiple examples simultaneously.
- For larger source counts (>3), the Hungarian algorithm is used for efficiency unless a custom permutation reduction function is provided.
- When using custom reduction functions, additional arguments can be passed via the `reduce_kwargs` parameter.
- The implementation supports PyTorch's autograd for end-to-end training.

Sources: [asteroid/losses/pit_wrapper.py:197-227]()

## Integration with Asteroid Training Framework

The `PITLossWrapper` integrates seamlessly with Asteroid's training system:

```python
from asteroid.engine import System
from asteroid.losses import PITLossWrapper, pairwise_neg_sisdr

# Set up training system with PIT loss
system = System(
    model=separation_model,
    optimizer=optimizer,
    loss_func=PITLossWrapper(pairwise_neg_sisdr),
    train_loader=train_loader,
    val_loader=val_loader
)

# Train with PyTorch Lightning
trainer.fit(system)
```

The `PITLossWrapper` is a fundamental component for effective training of source separation models, ensuring that the model learns to separate sources correctly regardless of their order in the output.

---

