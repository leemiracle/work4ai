<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Series Decomposition · fetched 2026-11-19 -->

# Series Decomposition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/experiment.py](tasks/AutoTSF/experiment.py)
- [tasks/AutoTSF/run_0/experiment.py](tasks/AutoTSF/run_0/experiment.py)

</details>



## Purpose and Scope

This page documents the series decomposition mechanism in the AutoTSF model, which separates time series data into seasonal and trend components before forecasting. The decomposition is implemented through two PyTorch modules: `moving_avg` and `series_decomp`, located in [tasks/AutoTSF/experiment.py:16-46](). For information about the linear forecasting layers that process these decomposed components, see [5.2.2](#5.2.2). For the overall model architecture context, see [5.2](#5.2).

**Sources:** [tasks/AutoTSF/experiment.py:16-46]()

---

## Conceptual Overview

Series decomposition is a fundamental preprocessing step in the Decomposition-Linear model. The approach follows classical time series analysis by separating an input sequence into two additive components:

- **Trend Component**: The smoothed, long-term movement captured via moving average
- **Seasonal Component**: The residual variation after removing the trend

The decomposition satisfies the equation:

```
x = seasonal + trend
```

where `seasonal = x - moving_average(x)` and `trend = moving_average(x)`. This separation enables the model to learn distinct forecasting patterns for each component type, which are then recombined to produce the final prediction.

**Sources:** [tasks/AutoTSF/experiment.py:35-46]()

---

## Architecture: Decomposition Modules

The following diagram shows the relationship between the two core decomposition modules and their integration with the Model class:

```mermaid
graph TB
    Input["Input Tensor x<br/>[Batch, Seq_len, Channel]"]
    
    subgraph "series_decomp Module"
        SeriesDecomp["series_decomp<br/>(nn.Module)"]
        MovingAvg["moving_avg<br/>(nn.Module)"]
        
        SeriesDecomp -->|"instantiates with<br/>kernel_size"| MovingAvg
    end
    
    subgraph "Model Class"
        ModelInit["Model.__init__()<br/>kernel_size=25"]
        ModelForward["Model.forward()"]
        DecompInstance["self.decompsition<br/>(series_decomp instance)"]
        
        ModelInit -->|"creates"| DecompInstance
        DecompInstance -->|"used in"| ModelForward
    end
    
    Input --> SeriesDecomp
    SeriesDecomp -->|"calls"| MovingAvg
    MovingAvg -->|"returns"| Trend["moving_mean<br/>(Trend Component)"]
    SeriesDecomp -->|"computes x - moving_mean"| Seasonal["res<br/>(Seasonal Component)"]
    
    Seasonal --> LinearSeasonal["Linear_Seasonal<br/>Forecasting Layers"]
    Trend --> LinearTrend["Linear_Trend<br/>Forecasting Layers"]
    
    LinearSeasonal --> Combine["seasonal_output + trend_output"]
    LinearTrend --> Combine
    
    Combine --> Output["Output Prediction<br/>[Batch, Pred_len, Channel]"]
    
    style SeriesDecomp fill:#f9f9f9
    style MovingAvg fill:#f9f9f9
    style DecompInstance fill:#f0f0f0
```

**Sources:** [tasks/AutoTSF/experiment.py:16-46](), [tasks/AutoTSF/experiment.py:48-88]()

---

## The moving_avg Module

### Class Definition

The `moving_avg` class implements a moving average filter using PyTorch's `AvgPool1d` operation. It is defined at [tasks/AutoTSF/experiment.py:16-32]().

| Property | Value |
|----------|-------|
| Base Class | `nn.Module` |
| Constructor Parameters | `kernel_size` (int), `stride` (int) |
| Primary Method | `forward(x)` |
| Output | Smoothed tensor with same shape as input |

### Implementation Details

**Initialization** [tasks/AutoTSF/experiment.py:20-23]():
- Stores `kernel_size` for padding calculations
- Creates an `AvgPool1d` layer with specified `kernel_size` and `stride`, no padding

**Forward Pass** [tasks/AutoTSF/experiment.py:25-32]():

The forward method implements symmetric padding to handle boundary conditions:

1. **Boundary Padding**: Replicates the first and last time steps to pad both ends
   - Front padding: `(kernel_size - 1) // 2` repetitions of the first timestep
   - End padding: `(kernel_size - 1) // 2` repetitions of the last timestep
   - This ensures the output has the same temporal length as the input

2. **Average Pooling**: Applies 1D average pooling along the time dimension
   - Input is permuted from `[Batch, Time, Channel]` to `[Batch, Channel, Time]` for pooling
   - Output is permuted back to `[Batch, Time, Channel]`

3. **Returns**: Smoothed time series representing the trend component

The padding strategy prevents edge artifacts that would occur with zero-padding or reflection padding, preserving the temporal boundaries of the original series.

**Sources:** [tasks/AutoTSF/experiment.py:16-32]()

---

## The series_decomp Module

### Class Definition

The `series_decomp` class orchestrates the decomposition by computing the moving average and extracting the residual. It is defined at [tasks/AutoTSF/experiment.py:35-46]().

| Property | Value |
|----------|-------|
| Base Class | `nn.Module` |
| Constructor Parameters | `kernel_size` (int) |
| Primary Method | `forward(x)` |
| Output | Tuple of `(seasonal, trend)` tensors |

### Decomposition Flow

```mermaid
graph LR
    X["Input x<br/>[Batch, Seq_len, Channel]"]
    
    MovAvg["moving_avg.forward(x)<br/>AvgPool1d operation"]
    
    Trend["moving_mean<br/>(Trend)"]
    
    Subtract["x - moving_mean<br/>Element-wise subtraction"]
    
    Seasonal["res<br/>(Seasonal)"]
    
    Return["return (res, moving_mean)"]
    
    X --> MovAvg
    MovAvg --> Trend
    X --> Subtract
    Trend --> Subtract
    Subtract --> Seasonal
    Seasonal --> Return
    Trend --> Return
```

**Sources:** [tasks/AutoTSF/experiment.py:35-46]()

### Implementation

**Initialization** [tasks/AutoTSF/experiment.py:39-41]():
- Creates a `moving_avg` instance with the specified `kernel_size` and `stride=1`
- Fixed stride of 1 ensures the output has the same temporal resolution as input

**Forward Pass** [tasks/AutoTSF/experiment.py:43-46]():

```python
def forward(self, x):
    moving_mean = self.moving_avg(x)
    res = x - moving_mean
    return res, moving_mean
```

The method performs two operations:
1. **Trend Extraction**: Computes `moving_mean` by applying the moving average filter
2. **Seasonal Extraction**: Computes the residual `res` by subtracting the trend from the original signal

Returns both components as a tuple `(seasonal, trend)` for downstream processing.

**Sources:** [tasks/AutoTSF/experiment.py:35-46]()

---

## Integration with the Model Class

### Model Initialization

The `Model` class instantiates `series_decomp` during initialization at [tasks/AutoTSF/experiment.py:52-59]():

```python
# Decompsition Kernel Size
kernel_size = 25
self.decompsition = series_decomp(kernel_size)
```

The kernel size of 25 is hardcoded, representing a design choice that balances:
- **Smoothness**: Larger kernels produce smoother trends
- **Responsiveness**: Smaller kernels preserve more local variation
- A kernel size of 25 works well for the default sequence length of 96 timesteps

### Usage in Forward Pass

The decomposition is applied at the beginning of the model's forward pass [tasks/AutoTSF/experiment.py:73-76]():

```python
def forward(self, x):
    # x: [Batch, Input length, Channel]
    seasonal_init, trend_init = self.decompsition(x)
    seasonal_init, trend_init = seasonal_init.permute(0,2,1), trend_init.permute(0,2,1)
```

The process:
1. **Decompose**: Input `x` is split into `seasonal_init` and `trend_init`
2. **Permute**: Components are rearranged from `[Batch, Seq_len, Channel]` to `[Batch, Channel, Seq_len]` to match the expected input format for the linear layers
3. **Separate Processing**: Each component is fed through dedicated linear layers (see [5.2.2](#5.2.2))
4. **Recombination**: The forecasted seasonal and trend outputs are summed to produce the final prediction at [tasks/AutoTSF/experiment.py:87]()

**Sources:** [tasks/AutoTSF/experiment.py:52-88]()

---

## Data Flow Through Decomposition

The following diagram traces how a time series tensor flows through the decomposition pipeline, showing tensor shapes at each step:

```mermaid
graph TB
    Input["Model Input<br/>x: [B, L, C]<br/>B=batch_size<br/>L=seq_len<br/>C=channels"]
    
    Decomp["self.decompsition(x)<br/>series_decomp.forward()"]
    
    MovAvgCall["self.moving_avg(x)<br/>moving_avg.forward()"]
    
    Pad["Padding<br/>front: x[:, 0:1, :].repeat(1, 12, 1)<br/>end: x[:, -1:, :].repeat(1, 12, 1)<br/>padded_x: [B, L+24, C]"]
    
    Pool["AvgPool1d<br/>kernel_size=25, stride=1<br/>output: [B, C, L]"]
    
    Trend["moving_mean: [B, L, C]"]
    
    Seasonal["res = x - moving_mean<br/>res: [B, L, C]"]
    
    Return["Return (seasonal, trend)<br/>seasonal: [B, L, C]<br/>trend: [B, L, C]"]
    
    Permute["Permute to [B, C, L]<br/>seasonal_init: [B, C, L]<br/>trend_init: [B, C, L]"]
    
    LinearLayers["Linear Forecasting<br/>See section 5.2.2"]
    
    Input --> Decomp
    Decomp --> MovAvgCall
    MovAvgCall --> Pad
    Pad --> Pool
    Pool --> Trend
    Decomp --> Seasonal
    Trend --> Seasonal
    Seasonal --> Return
    Trend --> Return
    Return --> Permute
    Permute --> LinearLayers
```

**Note**: For a kernel size of 25, the padding length is `(25-1)//2 = 12` timesteps on each end.

**Sources:** [tasks/AutoTSF/experiment.py:16-76]()

---

## Configuration and Parameters

### Kernel Size Selection

The decomposition kernel size is a critical hyperparameter defined at [tasks/AutoTSF/experiment.py:58]():

```python
kernel_size = 25
```

| Kernel Size | Effect | Use Case |
|-------------|--------|----------|
| Small (e.g., 5-15) | Preserves high-frequency variations | Short-term trends, rapidly changing series |
| Medium (e.g., 25) | Balances smoothness and responsiveness | General-purpose forecasting (default) |
| Large (e.g., 50+) | Heavy smoothing, removes noise | Long-term trend analysis |

The fixed value of 25 is appropriate for the AutoTSF datasets (ETT hourly/minute) with typical sequence lengths of 96-720 timesteps. For custom datasets with different temporal characteristics, this value could be modified.

### Stride Parameter

The `moving_avg` module is always instantiated with `stride=1` at [tasks/AutoTSF/experiment.py:41](). This ensures:
- No temporal downsampling occurs during decomposition
- Output sequences maintain the same length as input sequences
- One-to-one correspondence between input and decomposed timesteps

**Sources:** [tasks/AutoTSF/experiment.py:41](), [tasks/AutoTSF/experiment.py:58]()

---

## Summary Table

| Component | Location | Purpose | Input | Output |
|-----------|----------|---------|-------|--------|
| `moving_avg` | [experiment.py:16-32]() | Compute moving average with boundary padding | `[B, L, C]` | `[B, L, C]` |
| `series_decomp` | [experiment.py:35-46]() | Split series into seasonal and trend | `[B, L, C]` | `([B, L, C], [B, L, C])` |
| `Model.decompsition` | [experiment.py:59]() | Series decomposition instance used in model | - | - |
| Kernel Size | [experiment.py:58]() | Fixed at 25 for all experiments | - | - |

**Sources:** [tasks/AutoTSF/experiment.py:16-88]()

---

