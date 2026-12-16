<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Experiment Runner · fetched 2026-11-19 -->

# Experiment Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/experiment.py](tasks/AutoTSF/experiment.py)
- [tasks/AutoTSF/run_0/experiment.py](tasks/AutoTSF/run_0/experiment.py)

</details>



## Purpose and Scope

This page documents the `experiment.py` script, which serves as the primary entry point for executing AutoTSF time series forecasting experiments. The script orchestrates the complete experimental workflow, including argument parsing, multi-horizon evaluation loops, training and testing coordination, and aggregated results generation.

For information about the underlying training loop mechanics, see [Training Loop (Exp_Main)](#5.4.2). For details on launching experiments via shell scripts, see [Launching Experiments](#5.4.3). For a comprehensive reference of all configuration parameters, see [Configuration Parameters](#5.4.4).

---

## Script Overview

The `experiment.py` script serves three primary functions:

1. **Model Definition**: Contains the `Model`, `moving_avg`, and `series_decomp` classes that define the Decomposition-Linear architecture
2. **Argument Parsing**: Defines and validates all configuration parameters for experiments
3. **Experiment Orchestration**: Manages the multi-horizon evaluation loop and aggregates results

The script is located at [tasks/AutoTSF/experiment.py]() and can be executed directly from the command line with required arguments.

### File Structure

```mermaid
graph TB
    File["experiment.py"]
    
    subgraph "Class Definitions"
        MovingAvg["moving_avg<br/>(lines 16-32)"]
        SeriesDecomp["series_decomp<br/>(lines 35-46)"]
        Model["Model<br/>(lines 48-88)"]
    end
    
    subgraph "Main Execution Block"
        SeedInit["Random Seed<br/>Initialization<br/>(lines 92-95)"]
        ArgParser["ArgumentParser<br/>Configuration<br/>(lines 97-164)"]
        GPU["GPU Device<br/>Setup<br/>(lines 169-178)"]
        MultiHorizon["Multi-Horizon<br/>Loop<br/>(lines 180-209)"]
        Output["Result<br/>Aggregation<br/>(lines 210-223)"]
        Error["Exception<br/>Handling<br/>(lines 225-228)"]
    end
    
    File --> MovingAvg
    File --> SeriesDecomp
    File --> Model
    File --> SeedInit
    SeedInit --> ArgParser
    ArgParser --> GPU
    GPU --> MultiHorizon
    MultiHorizon --> Output
    Output --> Error
```

**Sources:** [tasks/AutoTSF/experiment.py:1-228]()

---

## Argument Parsing System

The script uses Python's `argparse` module to define approximately 40 configuration parameters organized into functional categories.

### Argument Categories

| Category | Parameters | Key Arguments |
|----------|-----------|---------------|
| **Basic Config** | Training mode | `--is_training`, `--train_only`, `--out_dir` |
| **Data Loader** | Dataset specification | `--data`, `--root_path`, `--data_path`, `--features`, `--target`, `--freq` |
| **Forecasting Task** | Sequence lengths | `--seq_len`, `--label_len`, `--pred_len` |
| **Model Architecture** | Model components | `--individual`, `--enc_in`, `--dec_in`, `--c_out` |
| **Optimization** | Training hyperparameters | `--learning_rate`, `--batch_size`, `--train_epochs`, `--patience` |
| **GPU Configuration** | Hardware settings | `--use_gpu`, `--gpu`, `--use_multi_gpu`, `--devices` |

### Parser Initialization

The argument parser is created with a descriptive name at [tasks/AutoTSF/experiment.py:97]():

```python
parser = argparse.ArgumentParser(description='Autoformer & Transformer family for Time Series Forecasting')
```

### Required vs. Optional Arguments

The script defines two required arguments:
- `--is_training`: Training status flag (default: 1)
- `--data`: Dataset type specification (e.g., 'ETTm1', 'ETTh1')

All other parameters have default values and can be overridden as needed.

**Sources:** [tasks/AutoTSF/experiment.py:97-164]()

---

## Multi-Horizon Evaluation Loop

The core execution logic implements a multi-horizon evaluation strategy that trains and tests the model across multiple prediction horizons within a single run.

### Prediction Horizon Selection

The script automatically selects prediction horizons based on the dataset at [tasks/AutoTSF/experiment.py:180]():

```python
pred_lens = [96, 192, 336, 720] if args.data_path != 'illness.csv' else [24, 36, 48, 60]
```

This conditional logic ensures that appropriate horizons are used for different dataset characteristics:
- **Standard datasets** (ETTh, ETTm, etc.): 96, 192, 336, 720 time steps
- **Illness dataset**: 24, 36, 48, 60 time steps (shorter due to dataset properties)

### Loop Execution Flow

```mermaid
graph TB
    Start["Parse Arguments<br/>args = parser.parse_args()"]
    
    Init["Initialize Storage<br/>mse = []<br/>mae = []"]
    
    SelectHorizons["Select Prediction Horizons<br/>pred_lens = [96, 192, 336, 720]<br/>or [24, 36, 48, 60]"]
    
    LoopStart{"For each pred_len<br/>in pred_lens"}
    
    UpdateArgs["Update args.pred_len<br/>args.pred_len = pred_len"]
    
    CreateModel["Instantiate Model<br/>model = Model(args)"]
    
    CreateSetting["Generate Setting String<br/>{data}_ft{features}_sl{seq_len}_..."]
    
    CreateExp["Create Experiment<br/>exp = Exp_Main(args, model)"]
    
    Train["Train Model<br/>exp.train(setting, writer)"]
    
    Test["Test Model<br/>single_mae, single_mse = exp.test(setting)"]
    
    Append["Append Results<br/>mae.append(single_mae)<br/>mse.append(single_mse)"]
    
    ClearCache["Clear GPU Cache<br/>torch.cuda.empty_cache()"]
    
    LoopEnd{"More horizons?"}
    
    Aggregate["Aggregate Results<br/>mean_mae = sum(mae) / len(mae)<br/>mean_mse = sum(mse) / len(mse)"]
    
    SaveJSON["Save final_info.json<br/>{data: {means: {mae, mse}}}"]
    
    End["End"]
    
    Start --> Init
    Init --> SelectHorizons
    SelectHorizons --> LoopStart
    LoopStart -->|Yes| UpdateArgs
    UpdateArgs --> CreateModel
    CreateModel --> CreateSetting
    CreateSetting --> CreateExp
    CreateExp --> Train
    Train --> Test
    Test --> Append
    Append --> ClearCache
    ClearCache --> LoopEnd
    LoopEnd -->|Yes| LoopStart
    LoopEnd -->|No| Aggregate
    Aggregate --> SaveJSON
    SaveJSON --> End
```

**Sources:** [tasks/AutoTSF/experiment.py:180-209]()

---

## Experiment Orchestration

### Setting String Generation

Each experiment run generates a unique setting string that encodes all relevant configuration parameters. This string is used for checkpoint naming and logging at [tasks/AutoTSF/experiment.py:185-199]():

The setting string format:
```
{data}_ft{features}_sl{seq_len}_ll{label_len}_pl{pred_len}_dm{d_model}_nh{n_heads}_el{e_layers}_dl{d_layers}_df{d_ff}_fc{factor}_eb{embed}_dt{distil}_{des}
```

### Exp_Main Integration

The script instantiates the `Exp_Main` class from [exp/exp_main.py]() at [tasks/AutoTSF/experiment.py:201]():

```python
exp = Exp(args, model)  # set experiments
```

The `Exp_Main` class receives:
- `args`: The full argument namespace containing all configuration
- `model`: An instantiated `Model` object configured with current prediction horizon

### Training and Testing Sequence

```mermaid
graph LR
    ExpCreate["exp = Exp_Main(args, model)"]
    
    TrainCall["exp.train(setting, writer)"]
    
    TestCall["exp.test(setting)"]
    
    Results["single_mae, single_mse"]
    
    ExpCreate --> TrainCall
    TrainCall --> TestCall
    TestCall --> Results
```

The training phase at [tasks/AutoTSF/experiment.py:203]() receives the TensorBoard writer for logging, while the testing phase at [tasks/AutoTSF/experiment.py:205]() returns evaluation metrics.

**Sources:** [tasks/AutoTSF/experiment.py:185-209]()

---

## TensorBoard Logging

The script initializes a TensorBoard `SummaryWriter` for tracking training progress at [tasks/AutoTSF/experiment.py:166-168]():

```python
log_dir = os.path.join(args.out_dir, 'logs')
pathlib.Path(log_dir).mkdir(parents=True, exist_ok=True)
writer = SummaryWriter(log_dir)
```

The writer is passed to the training method at [tasks/AutoTSF/experiment.py:203](), enabling real-time visualization of metrics during training.

**Log Directory Structure:**
```
{out_dir}/
  └── logs/
      ├── events.out.tfevents.*
      └── [TensorBoard event files]
```

**Sources:** [tasks/AutoTSF/experiment.py:166-168](), [tasks/AutoTSF/experiment.py:203]()

---

## GPU Configuration

The script supports both single-GPU and multi-GPU execution with automatic device detection.

### Device Selection Logic

At [tasks/AutoTSF/experiment.py:169](), the script determines GPU availability:

```python
args.use_gpu = True if torch.cuda.is_available() and args.use_gpu else False
```

### Multi-GPU Setup

When multi-GPU mode is enabled, the script parses device IDs at [tasks/AutoTSF/experiment.py:171-178]():

```mermaid
graph TB
    Check{"args.use_gpu &&<br/>args.use_multi_gpu"}
    
    Parse["Parse Device String<br/>args.devices.replace(' ', '')<br/>device_ids = args.devices.split(',')"]
    
    Convert["Convert to Integers<br/>args.device_ids = [int(id_) for id_ in device_ids]"]
    
    SetPrimary["Set Primary GPU<br/>args.gpu = args.device_ids[0]"]
    
    SingleGPU["Use Single GPU<br/>args.gpu (from CLI or default)"]
    
    Check -->|Yes| Parse
    Parse --> Convert
    Convert --> SetPrimary
    Check -->|No| SingleGPU
```

**Example Configuration:**
- `--devices '0,1,2,3'` → Uses GPUs 0, 1, 2, and 3
- Primary GPU: Device 0 (first in list)

**Sources:** [tasks/AutoTSF/experiment.py:169-178]()

---

## Output Generation

### Result Aggregation

After completing all prediction horizons, the script calculates mean metrics at [tasks/AutoTSF/experiment.py:210-211]():

```python
mean_mae = sum(mae) / len(mae)
mean_mse = sum(mse) / len(mse)
```

### JSON Output Format

The aggregated results are saved to `final_info.json` at [tasks/AutoTSF/experiment.py:212-223]():

```json
{
  "ETTh1": {
    "means": {
      "mae": 0.123,
      "mse": 0.456
    }
  }
}
```

The JSON structure is created at [tasks/AutoTSF/experiment.py:212-219]():

```python
final_infos = {
    args.data: {
        "means": {
            "mae": mean_mae,
            "mse": mean_mse,
        }
    }
}
```

### Output Directory Structure

```mermaid
graph TB
    OutDir["{out_dir}/"]
    
    Logs["logs/<br/>(TensorBoard events)"]
    FinalInfo["final_info.json<br/>(Aggregated metrics)"]
    Traceback["traceback.log<br/>(Error logs if exception)"]
    
    Checkpoints["checkpoints/<br/>(Created by Exp_Main)"]
    Results["results/<br/>(Created by Exp_Main)"]
    
    OutDir --> Logs
    OutDir --> FinalInfo
    OutDir --> Traceback
    OutDir --> Checkpoints
    OutDir --> Results
```

**Sources:** [tasks/AutoTSF/experiment.py:210-223](), [tasks/AutoTSF/experiment.py:220]()

---

## Error Handling and Logging

The entire execution is wrapped in a try-except block at [tasks/AutoTSF/experiment.py:165-228]() to capture and log any errors that occur during execution.

### Exception Handling Strategy

```mermaid
graph TB
    Try["try:<br/>Main execution logic"]
    
    Normal["Normal execution<br/>Save final_info.json"]
    
    Except["except Exception as e:"]
    
    Print["Print error message<br/>to console"]
    
    WriteTrace["Write full traceback<br/>to traceback.log"]
    
    Reraise["Raise exception<br/>for caller handling"]
    
    Try --> Normal
    Try -.->|Exception| Except
    Except --> Print
    Print --> WriteTrace
    WriteTrace --> Reraise
```

### Traceback Logging

At [tasks/AutoTSF/experiment.py:227](), detailed error information is saved:

```python
traceback.print_exc(file=open(os.path.join(args.out_dir, "traceback.log"), "w"))
```

This creates a `traceback.log` file in the output directory containing:
- Full exception stack trace
- Line numbers where errors occurred
- Variable values at time of failure

**Sources:** [tasks/AutoTSF/experiment.py:225-228]()

---

## Random Seed Initialization

The script enforces reproducibility by setting random seeds for all relevant libraries at [tasks/AutoTSF/experiment.py:92-95]():

```python
fix_seed = 2021
random.seed(fix_seed)
torch.manual_seed(fix_seed)
np.random.seed(fix_seed)
```

This ensures:
- Consistent data shuffling across runs
- Reproducible weight initialization
- Deterministic training behavior (when combined with appropriate CUDA settings)

**Sources:** [tasks/AutoTSF/experiment.py:92-95]()

---

## Integration with InternAgent

While `experiment.py` can be executed standalone, it is typically invoked by InternAgent's orchestration layer through either:

1. **Full Pipeline**: Via `run_pipeline.sh`, which executes the complete research cycle
2. **Direct Execution**: Via `run_skip-idea.sh`, which bypasses idea generation phases

The script receives configuration through:
- Command-line arguments passed by the launcher
- The `--out_dir` parameter specifying where to save all outputs
- Dataset paths from InternAgent's configuration

**Sources:** [tasks/AutoTSF/experiment.py:98]() (out_dir parameter)

---

## Summary

The `experiment.py` script implements a complete experimental framework with the following key features:

| Feature | Implementation | Location |
|---------|---------------|----------|
| **Multi-Horizon Evaluation** | Loop over 4 prediction lengths | Lines 180-209 |
| **Argument Parsing** | 40+ configurable parameters | Lines 97-164 |
| **GPU Support** | Single and multi-GPU modes | Lines 169-178 |
| **Result Aggregation** | Mean MAE/MSE across horizons | Lines 210-211 |
| **TensorBoard Logging** | Training visualization | Lines 166-168 |
| **Error Handling** | Comprehensive exception logging | Lines 225-228 |
| **Reproducibility** | Fixed random seeds | Lines 92-95 |

The script serves as the primary interface between InternAgent's orchestration layer and the AutoTSF experimental implementation, handling all configuration management, execution sequencing, and output generation.

**Sources:** [tasks/AutoTSF/experiment.py:1-228]()

---

