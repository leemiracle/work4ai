<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Configuration Parameters · fetched 2026-11-19 -->

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/experiment.py](tasks/AutoTSF/experiment.py)
- [tasks/AutoTSF/launcher.sh](tasks/AutoTSF/launcher.sh)
- [tasks/AutoTSF/run_0/experiment.py](tasks/AutoTSF/run_0/experiment.py)

</details>



## Purpose and Scope

This page provides a comprehensive reference for all command-line arguments and configuration options used to control AutoTSF experiments. These parameters are defined in the argument parser in [tasks/AutoTSF/experiment.py:97-163]() and control all aspects of the experimental pipeline including data loading, model architecture, training optimization, and GPU usage.

For information about how to launch experiments using these parameters, see [Launching Experiments](#5.4.3). For details on the experiment runner that processes these parameters, see [Experiment Runner](#5.4.1).

---

## Parameter Flow Architecture

The following diagram shows how configuration parameters flow from the command line through the system components:

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>(launcher.sh or manual)"]
    
    ArgParser["argparse.ArgumentParser<br/>experiment.py:97-163"]
    
    Args["args Namespace Object"]
    
    subgraph "Parameter Validation"
        GPUCheck["GPU Availability Check<br/>experiment.py:169"]
        MultiGPU["Multi-GPU Device Setup<br/>experiment.py:171-175"]
        PredLenLoop["Prediction Length Loop<br/>experiment.py:180-184"]
    end
    
    subgraph "Target Components"
        ModelInit["Model.__init__(configs)<br/>experiment.py:52-72"]
        ExpMain["Exp_Main(args, model)<br/>exp_main.py"]
        DataFactory["data_provider(args)<br/>data_factory.py"]
        Setting["setting string generation<br/>experiment.py:185-199"]
    end
    
    CLI --> ArgParser
    ArgParser --> Args
    Args --> GPUCheck
    GPUCheck --> MultiGPU
    MultiGPU --> PredLenLoop
    
    PredLenLoop --> ModelInit
    Args --> ModelInit
    
    Args --> ExpMain
    ModelInit --> ExpMain
    
    Args --> DataFactory
    Args --> Setting
    
    style Args fill:#f9f9f9
    style ModelInit fill:#e1f5ff
    style ExpMain fill:#e1ffe1
    style DataFactory fill:#fff4e1
```

**Sources:** [tasks/AutoTSF/experiment.py:97-199]()

---

## Parameter Categories Overview

Parameters are organized into seven functional categories:

```mermaid
graph LR
    subgraph "Configuration Categories"
        Basic["Basic Configuration<br/>--out_dir, --is_training"]
        Data["Data Loader<br/>--data, --root_path, --features"]
        Task["Forecasting Task<br/>--seq_len, --pred_len"]
        Arch["Model Architecture<br/>--individual, --enc_in, --d_model"]
        Opt["Optimization<br/>--learning_rate, --batch_size"]
        GPU["GPU Configuration<br/>--use_gpu, --devices"]
    end
    
    Basic -.->|"Controls"| ExpFlow["Experiment Workflow"]
    Data -.->|"Configures"| DataPipeline["Data Pipeline"]
    Task -.->|"Defines"| Problem["Problem Specification"]
    Arch -.->|"Configures"| Model["Model Instance"]
    Opt -.->|"Controls"| Training["Training Loop"]
    GPU -.->|"Manages"| Hardware["Hardware Resources"]
```

**Sources:** [tasks/AutoTSF/experiment.py:97-163]()

---

## Basic Configuration Parameters

These parameters control high-level experiment behavior and output management.

| Parameter | Type | Default | Required | Description |
|-----------|------|---------|----------|-------------|
| `--out_dir` | str | `"run_0"` | No | Output directory for logs, checkpoints, and results |
| `--is_training` | int | `1` | Yes | Training mode flag: 1=train, 0=test only |
| `--train_only` | bool | `False` | No | If True, train on full dataset without validation/testing |

**Usage Example:**
```bash
python experiment.py \
  --out_dir "experiment_001" \
  --is_training 1 \
  --train_only False
```

**Sources:** [tasks/AutoTSF/experiment.py:98-102]()

---

## Data Loader Parameters

These parameters configure dataset selection, file paths, and data processing behavior.

| Parameter | Type | Default | Required | Description |
|-----------|------|---------|----------|-------------|
| `--data` | str | `'ETTm1'` | Yes | Dataset type identifier (e.g., 'ETTh1', 'ETTm1', 'custom') |
| `--root_path` | str | `'./data/ETT/'` | No | Root directory containing data files |
| `--data_path` | str | `'ETTh1.csv'` | No | Specific data file name |
| `--features` | str | `'M'` | No | Forecasting task type: 'M' (multivariate→multivariate), 'S' (univariate→univariate), 'MS' (multivariate→univariate) |
| `--target` | str | `'OT'` | No | Target feature column name for 'S' or 'MS' tasks |
| `--freq` | str | `'h'` | No | Time frequency for feature encoding: 's' (secondly), 't' (minutely), 'h' (hourly), 'd' (daily), 'b' (business days), 'w' (weekly), 'm' (monthly), or detailed like '15min'/'3h' |
| `--checkpoints` | str | `'./checkpoints/'` | No | Directory for saving model checkpoints |

**Data Parameter Flow:**

```mermaid
graph TB
    DataParams["Data Parameters<br/>--data, --root_path,<br/>--data_path, --features"]
    
    DataFactory["data_factory.data_provider()<br/>data_factory.py"]
    
    DatasetSelect{Dataset Type Selection}
    
    ETTHour["Dataset_ETT_hour<br/>data_loader.py"]
    ETTMin["Dataset_ETT_minute<br/>data_loader.py"]
    Custom["Dataset_Custom<br/>data_loader.py"]
    Pred["Dataset_Pred<br/>data_loader.py"]
    
    DataLoader["torch.utils.data.DataLoader<br/>with StandardScaler"]
    
    DataParams --> DataFactory
    DataFactory --> DatasetSelect
    
    DatasetSelect -->|"'ETTh1', 'ETTh2'"| ETTHour
    DatasetSelect -->|"'ETTm1', 'ETTm2'"| ETTMin
    DatasetSelect -->|"'custom'"| Custom
    DatasetSelect -->|"others"| Pred
    
    ETTHour --> DataLoader
    ETTMin --> DataLoader
    Custom --> DataLoader
    Pred --> DataLoader
    
    style DataFactory fill:#fff4e1
    style DataLoader fill:#e1ffe1
```

**Sources:** [tasks/AutoTSF/experiment.py:105-113](), [tasks/AutoTSF/data_provider/data_factory.py]()

---

## Forecasting Task Parameters

These parameters define the temporal dimensions of the forecasting problem.

| Parameter | Type | Default | Required | Description |
|-----------|------|---------|----------|-------------|
| `--seq_len` | int | `96` | No | Input sequence length (lookback window) |
| `--label_len` | int | `48` | No | Start token length (used in some architectures, not DLinear) |
| `--pred_len` | int | `96` | No | Prediction sequence length (forecast horizon) |

**Temporal Dimension Usage:**

```mermaid
graph LR
    SeqLen["--seq_len<br/>(Input Length)"]
    LabelLen["--label_len<br/>(Start Token)"]
    PredLen["--pred_len<br/>(Output Length)"]
    
    subgraph "Model Components"
        Decomp["series_decomp<br/>Input: [B, seq_len, C]"]
        Linear["Linear Layers<br/>seq_len → pred_len"]
        Output["Model Output<br/>[B, pred_len, C]"]
    end
    
    SeqLen -->|"Defines input dim"| Decomp
    Decomp --> Linear
    PredLen -->|"Defines output dim"| Linear
    Linear --> Output
    
    LabelLen -.->|"Not used in DLinear"| Note["Legacy parameter from<br/>Transformer models"]
    
    style Linear fill:#e1f5ff
    style Output fill:#e1ffe1
```

**Multi-Horizon Evaluation:**

The `experiment.py` script automatically evaluates multiple prediction lengths in sequence [experiment.py:180-184]():
- For most datasets: `[96, 192, 336, 720]`
- For illness.csv: `[24, 36, 48, 60]`

**Sources:** [tasks/AutoTSF/experiment.py:116-118](), [tasks/AutoTSF/experiment.py:180-184]()

---

## Model Architecture Parameters

### DLinear-Specific Parameters

| Parameter | Type | Default | Required | Description |
|-----------|------|---------|----------|-------------|
| `--individual` | flag | `False` | No | If set, uses separate linear layer for each channel; otherwise uses shared layer |

The `--individual` flag controls the channel-independence strategy:

```mermaid
graph TB
    IndividualFlag{--individual flag}
    
    subgraph "individual=True"
        ModuleList["nn.ModuleList()<br/>Separate layers per channel"]
        PerChannel["For each channel i:<br/>Linear_Seasonal[i]<br/>Linear_Trend[i]"]
    end
    
    subgraph "individual=False"
        SharedLinear["Single nn.Linear<br/>Shared across channels"]
        BroadcastOp["Broadcast operation<br/>All channels use same weights"]
    end
    
    IndividualFlag -->|"True"| ModuleList
    ModuleList --> PerChannel
    
    IndividualFlag -->|"False"| SharedLinear
    SharedLinear --> BroadcastOp
    
    PerChannel --> ParamCount1["Parameters:<br/>2 × channels × seq_len × pred_len"]
    BroadcastOp --> ParamCount2["Parameters:<br/>2 × seq_len × pred_len"]
    
    style ModuleList fill:#e1f5ff
    style SharedLinear fill:#e1ffe1
```

**Sources:** [tasks/AutoTSF/experiment.py:122](), [tasks/AutoTSF/experiment.py:63-72]()

### Transformer-Related Parameters (Legacy)

These parameters are retained for compatibility with Transformer-based models but are not actively used by the DLinear model:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--embed_type` | int | `0` | Embedding type: 0=default, 1=value+temporal+positional, 2=value+temporal, 3=value+positional, 4=value only |
| `--enc_in` | int | `7` | Encoder input size (number of channels/variates) |
| `--dec_in` | int | `7` | Decoder input size |
| `--c_out` | int | `7` | Output size (number of channels) |
| `--d_model` | int | `512` | Model dimension |
| `--n_heads` | int | `8` | Number of attention heads |
| `--e_layers` | int | `2` | Number of encoder layers |
| `--d_layers` | int | `1` | Number of decoder layers |
| `--d_ff` | int | `2048` | Feedforward network dimension |
| `--moving_avg` | int | `25` | Moving average window size (used in decomposition) |
| `--factor` | int | `1` | Attention factor |
| `--distil` | flag | `True` | Whether to use distilling in encoder (default True, use `--distil` to disable) |
| `--dropout` | float | `0.05` | Dropout rate |
| `--embed` | str | `'timeF'` | Time features encoding: 'timeF', 'fixed', 'learned' |
| `--activation` | str | `'gelu'` | Activation function |
| `--output_attention` | flag | `False` | Whether to output attention weights |
| `--do_predict` | flag | `False` | Whether to predict unseen future data |

**Note:** The `--enc_in` parameter is used by DLinear to specify the number of channels when `--individual` is True [experiment.py:125]().

**Sources:** [tasks/AutoTSF/experiment.py:124-143]()

---

## Optimization Parameters

These parameters control the training process, convergence behavior, and regularization.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--num_workers` | int | `10` | Number of worker processes for data loading |
| `--itr` | int | `2` | Number of experiment iterations (independent runs) |
| `--train_epochs` | int | `10` | Maximum number of training epochs |
| `--batch_size` | int | `32` | Training batch size |
| `--patience` | int | `3` | Early stopping patience (epochs without improvement) |
| `--learning_rate` | float | `0.0001` | Initial optimizer learning rate |
| `--des` | str | `'test'` | Experiment description (used in checkpoint naming) |
| `--loss` | str | `'mse'` | Loss function ('mse' for mean squared error) |
| `--lradj` | str | `'type1'` | Learning rate adjustment strategy |
| `--use_amp` | flag | `False` | Use automatic mixed precision training |

**Training Parameter Impact:**

```mermaid
graph TB
    subgraph "Optimization Parameters"
        LR["--learning_rate"]
        Epochs["--train_epochs"]
        Patience["--patience"]
        BatchSize["--batch_size"]
        LRAdj["--lradj"]
    end
    
    subgraph "Training Loop Components"
        Optimizer["Adam Optimizer<br/>exp_main.py"]
        EarlyStop["EarlyStopping<br/>tools.py"]
        LRScheduler["adjust_learning_rate()<br/>tools.py"]
        DataLoader["DataLoader batching"]
    end
    
    subgraph "Training Outcomes"
        Convergence["Convergence Speed"]
        Generalization["Generalization"]
        MemoryUsage["Memory Usage"]
    end
    
    LR --> Optimizer
    Epochs --> EarlyStop
    Patience --> EarlyStop
    BatchSize --> DataLoader
    LRAdj --> LRScheduler
    
    Optimizer --> Convergence
    EarlyStop --> Generalization
    DataLoader --> MemoryUsage
    LRScheduler --> Convergence
    
    style EarlyStop fill:#ffe1e1
    style LRScheduler fill:#e1f5ff
```

**Sources:** [tasks/AutoTSF/experiment.py:146-156]()

---

## GPU Configuration Parameters

These parameters manage hardware acceleration and multi-GPU training.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_gpu` | bool | `True` | Enable GPU acceleration (auto-detects CUDA availability) |
| `--gpu` | int | `0` | GPU device ID for single-GPU training |
| `--use_multi_gpu` | flag | `False` | Enable multi-GPU distributed training |
| `--devices` | str | `'0,1,2,3'` | Comma-separated GPU device IDs for multi-GPU |
| `--test_flop` | flag | `False` | Test FLOP count (see utils/tools.py for usage) |

**GPU Configuration Logic:**

```mermaid
graph TB
    CUDACheck{torch.cuda.is_available()}
    UseGPUFlag{--use_gpu}
    
    MultiGPUFlag{--use_multi_gpu}
    
    subgraph "Single GPU Mode"
        SingleDevice["Set device to<br/>torch.device('cuda:gpu')"]
        SingleGPU["args.gpu = device_id"]
    end
    
    subgraph "Multi-GPU Mode"
        ParseDevices["Parse --devices string<br/>'0,1,2,3' → [0,1,2,3]"]
        DeviceIDs["args.device_ids = [0,1,2,3]"]
        PrimaryGPU["args.gpu = device_ids[0]"]
        DataParallel["Use DataParallel or<br/>DistributedDataParallel"]
    end
    
    subgraph "CPU Mode"
        CPUDevice["Set device to<br/>torch.device('cpu')"]
    end
    
    CUDACheck -->|"True"| UseGPUFlag
    CUDACheck -->|"False"| CPUDevice
    
    UseGPUFlag -->|"True"| MultiGPUFlag
    UseGPUFlag -->|"False"| CPUDevice
    
    MultiGPUFlag -->|"True"| ParseDevices
    ParseDevices --> DeviceIDs
    DeviceIDs --> PrimaryGPU
    PrimaryGPU --> DataParallel
    
    MultiGPUFlag -->|"False"| SingleDevice
    SingleDevice --> SingleGPU
    
    style DataParallel fill:#e1ffe1
    style CPUDevice fill:#ffe1e1
```

**Device Setup Code:**

The GPU configuration logic is implemented in [experiment.py:169-175]():

```python
args.use_gpu = True if torch.cuda.is_available() and args.use_gpu else False

if args.use_gpu and args.use_multi_gpu:
    args.dvices = args.devices.replace(' ', '')
    device_ids = args.devices.split(',')
    args.device_ids = [int(id_) for id_ in device_ids]
    args.gpu = args.device_ids[0]
```

**Sources:** [tasks/AutoTSF/experiment.py:158-162](), [tasks/AutoTSF/experiment.py:169-175]()

---

## Parameter Usage in launcher.sh

The [tasks/AutoTSF/launcher.sh:1-24]() script demonstrates typical parameter usage:

```bash
seq_len=336
model_name=DLinear
out_dir=$1

python -u experiment.py \
  --out_dir ${out_dir} \
  --is_training 1 \
  --root_path {data_path} \
  --data_path ETTh1.csv \
  --data ETTh1 \
  --features M \
  --seq_len $seq_len \
  --enc_in 7 \
  --des 'Exp' \
  --itr 1 \
  --batch_size 32 \
  --learning_rate 0.005
```

**Key Observations:**
- `out_dir` is passed as a shell script argument
- `seq_len` is set as a shell variable for easy modification
- Only essential parameters are specified; others use defaults
- `{data_path}` is a placeholder for InternAgent's data path injection

**Sources:** [tasks/AutoTSF/launcher.sh:1-24]()

---

## Parameter Validation and Processing

After parsing, parameters undergo validation and transformation:

```mermaid
graph TB
    ParsedArgs["Parsed args Namespace"]
    
    subgraph "Validation Steps"
        Step1["1. GPU Availability Check<br/>experiment.py:169"]
        Step2["2. Multi-GPU Device Parsing<br/>experiment.py:171-175"]
        Step3["3. Output Directory Creation<br/>experiment.py:166-167"]
        Step4["4. TensorBoard Writer Init<br/>experiment.py:168"]
    end
    
    subgraph "Parameter Transformation"
        PredLenOverride["5. Prediction Length Override<br/>experiment.py:180-184"]
        SettingGen["6. Setting String Generation<br/>experiment.py:185-199"]
    end
    
    subgraph "Component Initialization"
        ModelCreate["Model(args)<br/>experiment.py:183"]
        ExpCreate["Exp_Main(args, model)<br/>experiment.py:201"]
    end
    
    ParsedArgs --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> PredLenOverride
    PredLenOverride --> SettingGen
    SettingGen --> ModelCreate
    ModelCreate --> ExpCreate
    
    style PredLenOverride fill:#fff4e1
    style SettingGen fill:#e1f5ff
```

**Setting String Format:**

The setting string is generated from parameters to create unique checkpoint identifiers [experiment.py:185-199]():

```
{data}_ft{features}_sl{seq_len}_ll{label_len}_pl{pred_len}_dm{d_model}_
nh{n_heads}_el{e_layers}_dl{d_layers}_df{d_ff}_fc{factor}_eb{embed}_
dt{distil}_{des}
```

Example: `ETTh1_ftM_sl336_ll48_pl96_dm512_nh8_el2_dl1_df2048_fc1_ebtimeF_dtTrue_Exp`

**Sources:** [tasks/AutoTSF/experiment.py:165-199]()

---

## Complete Parameter Reference Table

The following table provides a quick reference for all parameters:

| Category | Parameter | Type | Default | Required | Used By |
|----------|-----------|------|---------|----------|---------|
| **Basic** | `--out_dir` | str | `"run_0"` | No | Output management |
| | `--is_training` | int | `1` | Yes | Exp_Main |
| | `--train_only` | bool | `False` | No | Exp_Main |
| **Data** | `--data` | str | `'ETTm1'` | Yes | data_factory |
| | `--root_path` | str | `'./data/ETT/'` | No | Dataset classes |
| | `--data_path` | str | `'ETTh1.csv'` | No | Dataset classes |
| | `--features` | str | `'M'` | No | Dataset classes |
| | `--target` | str | `'OT'` | No | Dataset classes |
| | `--freq` | str | `'h'` | No | TimeFeature |
| | `--checkpoints` | str | `'./checkpoints/'` | No | Exp_Main |
| **Task** | `--seq_len` | int | `96` | No | Model, Dataset |
| | `--label_len` | int | `48` | No | Setting string |
| | `--pred_len` | int | `96` | No | Model, Dataset |
| **Model** | `--individual` | flag | `False` | No | Model |
| | `--enc_in` | int | `7` | No | Model (channels) |
| | `--dec_in` | int | `7` | No | Legacy |
| | `--c_out` | int | `7` | No | Legacy |
| | `--d_model` | int | `512` | No | Setting string |
| | `--n_heads` | int | `8` | No | Setting string |
| | `--e_layers` | int | `2` | No | Setting string |
| | `--d_layers` | int | `1` | No | Setting string |
| | `--d_ff` | int | `2048` | No | Setting string |
| | `--moving_avg` | int | `25` | No | Legacy |
| | `--factor` | int | `1` | No | Setting string |
| | `--distil` | flag | `True` | No | Setting string |
| | `--dropout` | float | `0.05` | No | Legacy |
| | `--embed` | str | `'timeF'` | No | Setting string |
| | `--activation` | str | `'gelu'` | No | Legacy |
| | `--embed_type` | int | `0` | No | Legacy |
| | `--output_attention` | flag | `False` | No | Legacy |
| | `--do_predict` | flag | `False` | No | Legacy |
| **Optimization** | `--num_workers` | int | `10` | No | DataLoader |
| | `--itr` | int | `2` | No | Experiment loop |
| | `--train_epochs` | int | `10` | No | Exp_Main |
| | `--batch_size` | int | `32` | No | DataLoader |
| | `--patience` | int | `3` | No | EarlyStopping |
| | `--learning_rate` | float | `0.0001` | No | Optimizer |
| | `--des` | str | `'test'` | No | Setting string |
| | `--loss` | str | `'mse'` | No | Exp_Main |
| | `--lradj` | str | `'type1'` | No | adjust_learning_rate |
| | `--use_amp` | flag | `False` | No | Exp_Main |
| **GPU** | `--use_gpu` | bool | `True` | No | Device setup |
| | `--gpu` | int | `0` | No | Device ID |
| | `--use_multi_gpu` | flag | `False` | No | DataParallel |
| | `--devices` | str | `'0,1,2,3'` | No | Multi-GPU IDs |
| | `--test_flop` | flag | `False` | No | Profiling |

**Sources:** [tasks/AutoTSF/experiment.py:97-163]()

---

## Common Configuration Patterns

### Pattern 1: Quick Single-Dataset Experiment

```bash
python experiment.py \
  --out_dir "quick_test" \
  --is_training 1 \
  --data ETTh1 \
  --data_path ETTh1.csv \
  --root_path ./data/ETT/ \
  --seq_len 336 \
  --batch_size 32 \
  --train_epochs 10
```

### Pattern 2: Channel-Independent Architecture

```bash
python experiment.py \
  --out_dir "channel_independent" \
  --is_training 1 \
  --data ETTm1 \
  --individual \
  --enc_in 7 \
  --seq_len 336 \
  --learning_rate 0.005
```

### Pattern 3: Multi-GPU Training

```bash
python experiment.py \
  --out_dir "multi_gpu_run" \
  --is_training 1 \
  --use_multi_gpu \
  --devices "0,1,2,3" \
  --batch_size 128 \
  --data ETTh1
```

### Pattern 4: Long-Horizon Forecasting

```bash
python experiment.py \
  --out_dir "long_horizon" \
  --is_training 1 \
  --seq_len 720 \
  --pred_len 720 \
  --data ETTh1
```

**Sources:** [tasks/AutoTSF/experiment.py](), [tasks/AutoTSF/launcher.sh]()

---

