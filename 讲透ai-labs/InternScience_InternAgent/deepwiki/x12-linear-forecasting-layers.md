<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Linear Forecasting Layers · fetched 2026-11-19 -->

# Linear Forecasting Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/experiment.py](tasks/AutoTSF/experiment.py)
- [tasks/AutoTSF/run_0/experiment.py](tasks/AutoTSF/run_0/experiment.py)

</details>



This page documents the linear forecasting layers that transform decomposed seasonal and trend components from input sequence length to prediction sequence length in the AutoTSF Decomposition-Linear model. These layers implement the final forecasting transformation after series decomposition (see [Series Decomposition](#5.2.1)).

The implementation supports two operational modes: **individual** (channel-independent linear layers) and **shared** (single linear layer for all channels), controlled by the `--individual` configuration flag.

---

## Overview

The linear forecasting layers are implemented in the `Model` class and serve as the core forecasting mechanism. After the `series_decomp` module separates input data into seasonal and trend components, these linear layers independently project each component from the input sequence length (`seq_len`) to the prediction sequence length (`pred_len`).

```mermaid
graph TB
    Input["Input Data<br/>[Batch, seq_len, Channel]"]
    Decomp["series_decomp<br/>Decomposition"]
    Seasonal["Seasonal Component<br/>[Batch, Channel, seq_len]"]
    Trend["Trend Component<br/>[Batch, Channel, seq_len]"]
    
    LinearSeasonal["Linear_Seasonal<br/>seq_len → pred_len"]
    LinearTrend["Linear_Trend<br/>seq_len → pred_len"]
    
    SeasonalOut["Seasonal Output<br/>[Batch, Channel, pred_len]"]
    TrendOut["Trend Output<br/>[Batch, Channel, pred_len]"]
    
    Sum["Element-wise Addition"]
    Output["Final Output<br/>[Batch, pred_len, Channel]"]
    
    Input --> Decomp
    Decomp --> Seasonal
    Decomp --> Trend
    
    Seasonal --> LinearSeasonal
    Trend --> LinearTrend
    
    LinearSeasonal --> SeasonalOut
    LinearTrend --> TrendOut
    
    SeasonalOut --> Sum
    TrendOut --> Sum
    Sum --> Output
```

**Sources:** [tasks/AutoTSF/experiment.py:48-88]()

---

## Architecture Modes

The implementation provides two distinct architectural patterns based on the `individual` configuration parameter.

### Mode Comparison

| Aspect | Individual Mode | Shared Mode |
|--------|----------------|-------------|
| Configuration Flag | `--individual` (action='store_true') | Default (no flag) |
| Layer Structure | `nn.ModuleList()` with `channels` separate layers | Single `nn.Linear()` layer |
| Parameters per Component | `channels × seq_len × pred_len` | `seq_len × pred_len` |
| Channel Processing | Each channel has dedicated weights | All channels share weights |
| Use Case | Heterogeneous multivariate series | Homogeneous multivariate series |

**Sources:** [tasks/AutoTSF/experiment.py:60-72](), [tasks/AutoTSF/experiment.py:122]()

---

## Individual Linear Layers Mode

In individual mode, the model creates separate linear transformation layers for each channel (variable) in the multivariate time series. This enables the model to learn channel-specific forecasting patterns.

### Initialization

When `configs.individual == True`, the model initializes two `nn.ModuleList()` containers, each holding `channels` separate linear layers:

```mermaid
graph TB
    subgraph "Individual Mode Initialization"
        Config["configs.individual = True<br/>configs.enc_in = channels"]
        
        InitSeasonal["self.Linear_Seasonal<br/>= nn.ModuleList()"]
        InitTrend["self.Linear_Trend<br/>= nn.ModuleList()"]
        
        Loop["for i in range(channels)"]
        
        AppendS["append<br/>nn.Linear(seq_len, pred_len)"]
        AppendT["append<br/>nn.Linear(seq_len, pred_len)"]
        
        SeasonalList["Linear_Seasonal[0..channels-1]<br/>Each: nn.Linear(seq_len, pred_len)"]
        TrendList["Linear_Trend[0..channels-1]<br/>Each: nn.Linear(seq_len, pred_len)"]
    end
    
    Config --> InitSeasonal
    Config --> InitTrend
    InitSeasonal --> Loop
    InitTrend --> Loop
    Loop --> AppendS
    Loop --> AppendT
    AppendS --> SeasonalList
    AppendT --> TrendList
```

**Implementation:**
- [tasks/AutoTSF/experiment.py:63-69]() creates `nn.ModuleList()` containers and populates them with individual `nn.Linear(seq_len, pred_len)` layers for each channel.

**Sources:** [tasks/AutoTSF/experiment.py:63-69]()

### Forward Pass

During the forward pass, the model iterates through each channel and applies its dedicated linear layer:

```mermaid
graph LR
    subgraph "Individual Forward Pass"
        Input["seasonal_init<br/>[Batch, Channel, seq_len]"]
        
        OutputInit["seasonal_output<br/>= zeros([Batch, Channel, pred_len])"]
        
        Loop["for i in range(channels)"]
        
        Extract["seasonal_init[:, i, :]<br/>[Batch, seq_len]"]
        
        Apply["Linear_Seasonal[i]<br/>channel-specific layer"]
        
        Result["[Batch, pred_len]"]
        
        Assign["seasonal_output[:, i, :] = result"]
        
        Final["seasonal_output<br/>[Batch, Channel, pred_len]"]
    end
    
    Input --> OutputInit
    OutputInit --> Loop
    Loop --> Extract
    Extract --> Apply
    Apply --> Result
    Result --> Assign
    Assign --> Final
```

**Implementation:**
- [tasks/AutoTSF/experiment.py:78-82]() initializes output tensors and iterates through channels, applying `Linear_Seasonal[i]` and `Linear_Trend[i]` to each channel's data independently.

**Parameter Count:**
- Total seasonal parameters: `channels × seq_len × pred_len + channels × pred_len` (weights + biases)
- Total trend parameters: `channels × seq_len × pred_len + channels × pred_len`
- **Total:** `2 × channels × (seq_len × pred_len + pred_len)`

**Example:**
For `channels=7`, `seq_len=96`, `pred_len=96`:
- Seasonal: `7 × (96 × 96 + 96) = 65,184 parameters`
- Trend: `7 × (96 × 96 + 96) = 65,184 parameters`
- **Total: 130,368 parameters**

**Sources:** [tasks/AutoTSF/experiment.py:77-82]()

---

## Shared Linear Layers Mode

In shared mode, a single linear transformation layer is applied to all channels simultaneously. This reduces parameter count and enforces shared temporal patterns across channels.

### Initialization

When `configs.individual == False` (default), the model initializes single linear layers:

```mermaid
graph TB
    subgraph "Shared Mode Initialization"
        Config["configs.individual = False"]
        
        InitS["self.Linear_Seasonal<br/>= nn.Linear(seq_len, pred_len)"]
        InitT["self.Linear_Trend<br/>= nn.Linear(seq_len, pred_len)"]
        
        SingleS["Single Linear_Seasonal Layer<br/>Weights: [pred_len, seq_len]<br/>Bias: [pred_len]"]
        SingleT["Single Linear_Trend Layer<br/>Weights: [pred_len, seq_len]<br/>Bias: [pred_len]"]
    end
    
    Config --> InitS
    Config --> InitT
    InitS --> SingleS
    InitT --> SingleT
```

**Implementation:**
- [tasks/AutoTSF/experiment.py:71-72]() creates single `nn.Linear(seq_len, pred_len)` layers for seasonal and trend components.

**Sources:** [tasks/AutoTSF/experiment.py:71-72]()

### Forward Pass

The shared linear layer is applied to all channels in parallel using batch matrix multiplication:

```mermaid
graph LR
    subgraph "Shared Forward Pass"
        Input["seasonal_init<br/>[Batch, Channel, seq_len]"]
        
        Layer["Linear_Seasonal<br/>nn.Linear(seq_len, pred_len)"]
        
        MatMul["Batch Matrix Multiply<br/>Same weights for all channels"]
        
        Output["seasonal_output<br/>[Batch, Channel, pred_len]"]
    end
    
    Input --> Layer
    Layer --> MatMul
    MatMul --> Output
```

**Implementation:**
- [tasks/AutoTSF/experiment.py:84-85]() applies the single linear layer directly to the entire tensor, broadcasting across all channels.

**Parameter Count:**
- Total seasonal parameters: `seq_len × pred_len + pred_len`
- Total trend parameters: `seq_len × pred_len + pred_len`
- **Total:** `2 × (seq_len × pred_len + pred_len)`

**Example:**
For `seq_len=96`, `pred_len=96`:
- Seasonal: `96 × 96 + 96 = 9,312 parameters`
- Trend: `96 × 96 + 96 = 9,312 parameters`
- **Total: 18,624 parameters**

**Parameter Reduction:** 7× fewer parameters compared to individual mode (for 7 channels)

**Sources:** [tasks/AutoTSF/experiment.py:84-85]()

---

## Complete Forward Pass

The complete forward pass combines both seasonal and trend predictions:

```mermaid
graph TB
    Input["x: [Batch, seq_len, Channel]"]
    
    Decomp["self.decompsition(x)<br/>series_decomp"]
    
    SeasonalInit["seasonal_init<br/>[Batch, seq_len, Channel]"]
    TrendInit["trend_init<br/>[Batch, seq_len, Channel]"]
    
    Permute1["permute(0,2,1)"]
    Permute2["permute(0,2,1)"]
    
    SeasonalPerm["seasonal_init<br/>[Batch, Channel, seq_len]"]
    TrendPerm["trend_init<br/>[Batch, Channel, seq_len]"]
    
    Branch{individual?}
    
    IndivLoop["Loop over channels<br/>Apply Linear_Seasonal[i]<br/>Apply Linear_Trend[i]"]
    SharedApply["Apply Linear_Seasonal<br/>Apply Linear_Trend"]
    
    SeasonalOut["seasonal_output<br/>[Batch, Channel, pred_len]"]
    TrendOut["trend_output<br/>[Batch, Channel, pred_len]"]
    
    Add["x = seasonal_output<br/>+ trend_output"]
    
    PermuteOut["permute(0,2,1)"]
    
    Output["return x<br/>[Batch, pred_len, Channel]"]
    
    Input --> Decomp
    Decomp --> SeasonalInit
    Decomp --> TrendInit
    SeasonalInit --> Permute1
    TrendInit --> Permute2
    Permute1 --> SeasonalPerm
    Permute2 --> TrendPerm
    SeasonalPerm --> Branch
    TrendPerm --> Branch
    Branch -->|True| IndivLoop
    Branch -->|False| SharedApply
    IndivLoop --> SeasonalOut
    IndivLoop --> TrendOut
    SharedApply --> SeasonalOut
    SharedApply --> TrendOut
    SeasonalOut --> Add
    TrendOut --> Add
    Add --> PermuteOut
    PermuteOut --> Output
```

**Key Steps:**
1. **Decomposition:** [tasks/AutoTSF/experiment.py:75]() calls `series_decomp` to separate seasonal and trend components
2. **Permutation:** [tasks/AutoTSF/experiment.py:76]() reshapes from `[Batch, seq_len, Channel]` to `[Batch, Channel, seq_len]` for linear layer compatibility
3. **Branching:** [tasks/AutoTSF/experiment.py:77-85]() applies individual or shared linear layers based on configuration
4. **Summation:** [tasks/AutoTSF/experiment.py:87]() combines seasonal and trend predictions
5. **Output Permutation:** [tasks/AutoTSF/experiment.py:88]() reshapes back to `[Batch, pred_len, Channel]`

**Sources:** [tasks/AutoTSF/experiment.py:73-88]()

---

## Configuration Parameters

The linear layers are configured through command-line arguments and the configuration object:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--individual` | action='store_true' | False | Enable individual linear layers for each channel |
| `--enc_in` | int | 7 | Number of channels (encoder input size) |
| `--seq_len` | int | 96 | Input sequence length |
| `--pred_len` | int | 96 | Prediction sequence length |

**Configuration Access:**
- [tasks/AutoTSF/experiment.py:54]() reads `configs.seq_len`
- [tasks/AutoTSF/experiment.py:55]() reads `configs.pred_len`
- [tasks/AutoTSF/experiment.py:60]() reads `configs.individual`
- [tasks/AutoTSF/experiment.py:61]() reads `configs.enc_in` (number of channels)

**Command-Line Example:**
```bash
# Individual mode with 7 channels
python experiment.py --individual --enc_in 7 --seq_len 96 --pred_len 96

# Shared mode (default)
python experiment.py --enc_in 7 --seq_len 96 --pred_len 96
```

**Sources:** [tasks/AutoTSF/experiment.py:52-61](), [tasks/AutoTSF/experiment.py:122](), [tasks/AutoTSF/experiment.py:125]()

---

## Mode Selection Trade-offs

### Individual Mode Advantages
- **Channel-specific patterns:** Each variable learns its own temporal transformation
- **Heterogeneous data:** Suitable when channels represent fundamentally different quantities (e.g., temperature, pressure, humidity)
- **Higher capacity:** More parameters enable learning complex channel-specific behaviors

### Individual Mode Disadvantages
- **Parameter explosion:** Linear scaling with number of channels (`O(channels)`)
- **Overfitting risk:** More parameters increase risk on small datasets
- **Training time:** Longer due to sequential channel processing in forward pass

### Shared Mode Advantages
- **Parameter efficiency:** Fixed parameters regardless of channel count
- **Regularization:** Implicit regularization through weight sharing
- **Faster inference:** Parallel processing via batch matrix multiplication
- **Better generalization:** Enforces consistent temporal patterns across channels

### Shared Mode Disadvantages
- **Limited flexibility:** Cannot capture channel-specific temporal patterns
- **Homogeneity assumption:** Assumes all channels share similar dynamics

### Empirical Guidance
The AutoTSF implementation defaults to **shared mode** (`individual=False`), suggesting that:
- For ETT datasets (electricity transformer temperature), shared patterns across sensors are effective
- The channel-independence methodology (see [Channel-Independent Architecture](#5.1.2)) operates at the architectural level rather than requiring per-channel linear layers

**Sources:** [tasks/AutoTSF/experiment.py:122](), [tasks/AutoTSF/experiment.py:63-85]()

---

## Tensor Shape Transformations

The following table tracks tensor shapes through the linear layer processing pipeline:

| Stage | Tensor Name | Shape | Code Location |
|-------|-------------|-------|---------------|
| Input to Model | `x` | `[Batch, seq_len, Channel]` | [experiment.py:73]() |
| After Decomposition | `seasonal_init, trend_init` | `[Batch, seq_len, Channel]` | [experiment.py:75]() |
| After First Permute | `seasonal_init, trend_init` | `[Batch, Channel, seq_len]` | [experiment.py:76]() |
| After Linear (Individual) | `seasonal_output[:,i,:]` | `[Batch, pred_len]` | [experiment.py:81-82]() |
| After Linear (Shared) | `seasonal_output` | `[Batch, Channel, pred_len]` | [experiment.py:84-85]() |
| After Summation | `x` | `[Batch, Channel, pred_len]` | [experiment.py:87]() |
| Final Output | `return value` | `[Batch, pred_len, Channel]` | [experiment.py:88]() |

**Sources:** [tasks/AutoTSF/experiment.py:73-88]()

---

## Integration with Experiment Workflow

The linear layers are instantiated within the multi-horizon evaluation loop:

```mermaid
graph TB
    ArgParse["Argument Parsing<br/>experiment.py:164"]
    
    PredLoop["for pred_len in [96, 192, 336, 720]<br/>experiment.py:181"]
    
    UpdateConfig["args.pred_len = pred_len<br/>experiment.py:182"]
    
    CreateModel["model = Model(args)<br/>experiment.py:183"]
    
    ModelInit["Model.__init__(configs)<br/>Creates Linear layers<br/>experiment.py:52-72"]
    
    CreateExp["exp = Exp_Main(args, model)<br/>experiment.py:201"]
    
    Train["exp.train(setting, writer)<br/>experiment.py:203"]
    
    Test["exp.test(setting)<br/>experiment.py:205"]
    
    ArgParse --> PredLoop
    PredLoop --> UpdateConfig
    UpdateConfig --> CreateModel
    CreateModel --> ModelInit
    ModelInit --> CreateExp
    CreateExp --> Train
    Train --> Test
    Test -->|Next Horizon| PredLoop
```

**Key Points:**
- The `Model` class (including linear layers) is recreated for each prediction horizon
- Layer dimensions adapt to the current `pred_len` value
- The `individual` configuration remains constant across horizons

**Sources:** [tasks/AutoTSF/experiment.py:181-201]()

---

