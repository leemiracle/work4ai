<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · extra page SDR-based Losses · fetched 2026-12-09 -->

# SDR-based Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/losses/__init__.py](asteroid/losses/__init__.py)
- [asteroid/losses/mse.py](asteroid/losses/mse.py)
- [asteroid/losses/multi_scale_spectral.py](asteroid/losses/multi_scale_spectral.py)
- [asteroid/losses/pit_wrapper.py](asteroid/losses/pit_wrapper.py)
- [asteroid/losses/sdr.py](asteroid/losses/sdr.py)
- [asteroid/losses/sinkpit_wrapper.py](asteroid/losses/sinkpit_wrapper.py)
- [asteroid/models/demask.py](asteroid/models/demask.py)
- [asteroid/utils/parser_utils.py](asteroid/utils/parser_utils.py)
- [tests/losses/loss_functions_test.py](tests/losses/loss_functions_test.py)
- [tests/losses/pit_wrapper_test.py](tests/losses/pit_wrapper_test.py)
- [tests/losses/sinkpit_wrapper_test.py](tests/losses/sinkpit_wrapper_test.py)

</details>



This page documents the Signal-to-Distortion Ratio (SDR) based loss functions implemented in Asteroid for training audio source separation models. These losses are critical for measuring the quality of separated audio signals and provide differentiable metrics for model optimization. For information about the Permutation Invariant Training (PIT) wrapper that is commonly used with these losses, see [PIT Loss Wrapper](#6.1.1).

## Overview of SDR-based Losses

Asteroid implements three variants of SDR-based losses:

1. **SI-SDR** (Scale-Invariant Signal-to-Distortion Ratio): Measures separation quality while being invariant to scaling of the output signal
2. **SD-SDR** (Scale-Dependent Signal-to-Distortion Ratio): Similar to SI-SDR but considers scaling as part of the distortion
3. **SNR** (Signal-to-Noise Ratio): Classic metric that treats all differences as noise

Each of these metrics is implemented as a negative value (for minimization during training) and is available in three interface variants: pairwise, single-source, and multi-source.

```mermaid
flowchart TD
    SDR["SDR-based Losses"] --> SISDR["SI-SDR (Scale-Invariant)"]
    SDR --> SDSDR["SD-SDR (Scale-Dependent)"]
    SDR --> SNR["SNR (Signal-to-Noise Ratio)"]
    
    subgraph "Interface Variants"
        Pairwise["Pairwise\n(batch, n_src, n_src)"]
        SingleSrc["Single-Source\n(batch)"]
        MultiSrc["Multi-Source\n(batch)"]
    end
    
    SISDR --> Pairwise
    SISDR --> SingleSrc
    SISDR --> MultiSrc
    SDSDR --> Pairwise
    SDSDR --> SingleSrc
    SDSDR --> MultiSrc
    SNR --> Pairwise
    SNR --> SingleSrc
    SNR --> MultiSrc
```

Sources: [asteroid/losses/sdr.py:5-42](), [asteroid/losses/sdr.py:244-253]()

## Mathematical Definition

Each SDR variant computes the ratio between the power of the desired signal and the power of the distortion. The differences lie in how the desired signal is defined:

- **SI-SDR**: Projects the estimate onto the target, making it invariant to scaling
- **SD-SDR**: Compares the estimate directly to the target (scale matters)
- **SNR**: Similar to SD-SDR but with a different formulation of the error term

The losses are typically computed as:

```
SDR = 10 * log10(||desired_signal||²/||error_term||²)
```

Where `desired_signal` and `error_term` differ based on the SDR variant.

Sources: [asteroid/losses/sdr.py:52-81](), [asteroid/losses/sdr.py:138-162](), [asteroid/losses/sdr.py:215-241]()

## Implementation Classes

Asteroid implements three main classes for SDR-based losses:

```mermaid
classDiagram
    class PairwiseNegSDR {
        +sdr_type: str
        +zero_mean: bool
        +take_log: bool
        +EPS: float
        +forward(est_targets, targets): Tensor
    }
    
    class SingleSrcNegSDR {
        +sdr_type: str
        +zero_mean: bool
        +take_log: bool
        +reduction: str
        +EPS: float
        +forward(est_target, target): Tensor
    }
    
    class MultiSrcNegSDR {
        +sdr_type: str
        +zero_mean: bool
        +take_log: bool
        +EPS: float
        +forward(est_targets, targets): Tensor
    }
    
    PairwiseNegSDR --|> _Loss
    SingleSrcNegSDR --|> _Loss
    MultiSrcNegSDR --|> _Loss
```

Sources: [asteroid/losses/sdr.py:5-253]()

### PairwiseNegSDR

This class computes pairwise negative SDR metrics between all combinations of estimated and target sources. It's primarily used with the PITLossWrapper to find the optimal assignment of sources.

**Key features:**
- Input shape: `(batch, nsrc, time)`
- Output shape: `(batch, nsrc, nsrc)`
- Each element `(b, i, j)` is the loss between target source `i` and estimated source `j`

**Parameters:**
- `sdr_type`: One of "snr", "sisdr", or "sdsdr"
- `zero_mean`: Whether to zero-mean the signals before computation (default: `True`)
- `take_log`: Whether to return log10 of the ratio (default: `True`)

Sources: [asteroid/losses/sdr.py:5-81]()

### SingleSrcNegSDR

Used for computing SDR between single pairs of estimated and target sources.

**Key features:**
- Input shape: `(batch, time)`
- Output shape: `(batch)` or scalar if `reduction='mean'`
- Used when only one source is present or with PITLossWrapper in `pw_pt` mode

**Parameters:**
- Same as PairwiseNegSDR, plus
- `reduction`: 'none' or 'mean' (default: 'none')

Sources: [asteroid/losses/sdr.py:84-163]()

### MultiSrcNegSDR

Used when a fixed permutation of sources is already known.

**Key features:**
- Input shape: `(batch, nsrc, time)`
- Output shape: `(batch)`
- Computes the average loss over all sources for each batch item

**Parameters:**
- Same as PairwiseNegSDR

Sources: [asteroid/losses/sdr.py:166-241]()

### Convenience Functions

Asteroid provides pre-configured aliases for all combinations of SDR types and interface variants:

| Function | SDR Type | Interface |
|----------|----------|-----------|
| `pairwise_neg_sisdr` | SI-SDR | Pairwise |
| `pairwise_neg_sdsdr` | SD-SDR | Pairwise |
| `pairwise_neg_snr` | SNR | Pairwise |
| `singlesrc_neg_sisdr` | SI-SDR | Single-Source |
| `singlesrc_neg_sdsdr` | SD-SDR | Single-Source |
| `singlesrc_neg_snr` | SNR | Single-Source |
| `multisrc_neg_sisdr` | SI-SDR | Multi-Source |
| `multisrc_neg_sdsdr` | SD-SDR | Multi-Source |
| `multisrc_neg_snr` | SNR | Multi-Source |

Sources: [asteroid/losses/sdr.py:244-253](), [asteroid/losses/__init__.py:4-8]()

## Usage with Permutation Invariant Training (PIT)

SDR-based losses are typically used with the PIT approach to handle the source assignment problem in source separation. Three different usage patterns are supported:

```mermaid
flowchart LR
    subgraph "Loss Computation Modes"
        PW_MTX["pw_mtx Mode\n(Using pairwise loss)"]
        PW_PT["pw_pt Mode\n(Using singlesrc loss)"]
        PERM_AVG["perm_avg Mode\n(Using multisrc loss)"]
    end
    
    Loss["SDR-based Loss"] --> PW_MTX
    Loss --> PW_PT
    Loss --> PERM_AVG
    
    PW_MTX --> PITWrapper["PITLossWrapper"]
    PW_PT --> PITWrapper
    PERM_AVG --> PITWrapper
    
    PITWrapper --> Assignment["Optimal Assignment"]
    Assignment --> FinalLoss["Training Loss"]
```

### Example Usage

```python
import torch
from asteroid.losses import PITLossWrapper, pairwise_neg_sisdr

# Create some example data
targets = torch.randn(10, 2, 16000)  # 10 batches, 2 sources, 16000 samples
est_targets = torch.randn(10, 2, 16000)

# Using SI-SDR with PITLossWrapper
loss_func = PITLossWrapper(pairwise_neg_sisdr, pit_from='pw_mtx')
loss_value = loss_func(est_targets, targets)

# Alternatively, with source reordering for metrics computation
loss_value, reordered_estimates = loss_func(est_targets, targets, return_est=True)
```

Sources: [asteroid/losses/pit_wrapper.py:7-133](), [tests/losses/loss_functions_test.py:47-82]()

## Implementation Details

### Zero-Mean Normalization

By default, all SDR losses apply zero-mean normalization to both target and estimated signals before computing the metric. This can be disabled by setting `zero_mean=False`.

### Scale Invariance in SI-SDR

For SI-SDR, the scale-invariance is achieved by projecting the estimated signal onto the target signal:

1. Compute the dot product between estimate and target: `dot = sum(est_target * target)`
2. Compute the target energy: `s_target_energy = sum(target^2)`
3. Compute the scaled target: `scaled_target = dot * target / s_target_energy`
4. Compute the error: `e_noise = est_target - scaled_target`
5. Calculate SI-SDR: `10 * log10(sum(scaled_target^2) / sum(e_noise^2))`

The projection ensures that the metric is invariant to scaling of the estimate.

Sources: [asteroid/losses/sdr.py:52-81](), [asteroid/losses/sdr.py:138-162](), [asteroid/losses/sdr.py:215-241]()

## Test Cases and Validation

The Asteroid codebase includes comprehensive tests for the SDR-based losses, ensuring their correctness and consistency. Test cases include:

1. Validation of shape handling
2. Comparison of different interface variants (pairwise, single-source, multi-source)
3. Testing with PITLossWrapper in different modes
4. Correct permutation handling

Sources: [tests/losses/loss_functions_test.py:47-93]()

## Related Pages

- [PIT Loss Wrapper](#6.1.1) - Documenting the permutation invariant training wrapper
- [Metrics Calculation](#6.2) - For post-training evaluation using SDR metrics

---

