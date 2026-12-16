<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/InternAgent · extra page Training Loop (Exp_Main) · fetched 2026-11-19 -->

# Training Loop (Exp_Main)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tasks/AutoTSF/exp/exp_main.py](tasks/AutoTSF/exp/exp_main.py)

</details>



## Purpose and Scope

This page documents the `Exp_Main` class, which is the core training loop manager for AutoTSF experiments. This class orchestrates the complete lifecycle of a time series forecasting model: training with early stopping, validation, testing, and prediction generation. It handles device management, data loading, optimization, and checkpoint management.

For information about the high-level experiment orchestration and multi-horizon evaluation, see [Experiment Runner](#5.4.1). For details on launching experiments with different configurations, see [Launching Experiments](#5.4.3). For data loading specifics, see [Data Pipeline](#5.3).

**Sources:** [tasks/AutoTSF/exp/exp_main.py:1-307]()

---

## Class Overview

The `Exp_Main` class is defined in [tasks/AutoTSF/exp/exp_main.py:19-307]() and serves as the central experiment manager. It encapsulates all training, validation, testing, and prediction logic for a single model configuration.

### Constructor and Configuration

The class is initialized with command-line arguments and a pre-instantiated model:

```python
Exp_Main(args, model)
```

Key responsibilities during initialization [tasks/AutoTSF/exp/exp_main.py:20-25]():
- Store experiment configuration (`args`)
- Acquire compute device (GPU/CPU)
- Move model to device
- Enable multi-GPU training via `nn.DataParallel` if configured

### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `_acquire_device()` | Configure GPU/CPU device | `torch.device` |
| `_get_data(flag)` | Load train/val/test/pred data | `(dataset, dataloader)` |
| `_select_optimizer()` | Create Adam optimizer | `torch.optim.Adam` |
| `_select_criterion()` | Create MSE loss function | `nn.MSELoss` |
| `vali(vali_data, vali_loader, criterion)` | Compute validation loss | `float` |
| `train(setting, writer)` | Execute full training loop | `nn.Module` |
| `test(setting, test)` | Evaluate on test set | `[mae, mse]` |
| `predict(setting, load)` | Generate future predictions | `None` (saves to disk) |

**Sources:** [tasks/AutoTSF/exp/exp_main.py:19-307]()

---

## Initialization and Device Management

### Device Acquisition

The `_acquire_device()` method [tasks/AutoTSF/exp/exp_main.py:27-36]() handles GPU/CPU configuration:

```mermaid
graph TB
    Start["_acquire_device()"] --> CheckGPU{"args.use_gpu?"}
    CheckGPU -->|Yes| CheckMulti{"args.use_multi_gpu?"}
    CheckGPU -->|No| UseCPU["device = torch.device('cpu')"]
    CheckMulti -->|Yes| SetMultiGPU["Set CUDA_VISIBLE_DEVICES<br/>with args.devices"]
    CheckMulti -->|No| SetSingleGPU["Set CUDA_VISIBLE_DEVICES<br/>with args.gpu"]
    SetMultiGPU --> CreateDevice["device = torch.device('cuda:{args.gpu}')"]
    SetSingleGPU --> CreateDevice
    CreateDevice --> PrintGPU["Print: 'Use GPU: cuda:{args.gpu}'"]
    UseCPU --> PrintCPU["Print: 'Use CPU'"]
    PrintGPU --> Return["return device"]
    PrintCPU --> Return
```

The method sets the `CUDA_VISIBLE_DEVICES` environment variable to control which GPUs are visible to PyTorch, then creates a `torch.device` object for tensor placement.

**Sources:** [tasks/AutoTSF/exp/exp_main.py:27-36]()

### Data Loading

The `_get_data(flag)` method [tasks/AutoTSF/exp/exp_main.py:38-40]() delegates to the data factory:

- **Input:** `flag` ∈ {"train", "val", "test", "pred"}
- **Output:** Tuple of `(Dataset, DataLoader)`
- **Implementation:** Calls `data_provider(self.args, flag)` from the data factory module

See [Data Factory](#5.3.1) for details on dataset selection and loading logic.

**Sources:** [tasks/AutoTSF/exp/exp_main.py:38-40]()

### Optimizer and Loss Function

The `_select_optimizer()` and `_select_criterion()` methods create standard PyTorch training components [tasks/AutoTSF/exp/exp_main.py:42-48]():

| Component | Type | Configuration |
|-----------|------|---------------|
| Optimizer | `torch.optim.Adam` | Learning rate from `args.learning_rate` |
| Loss Function | `nn.MSELoss()` | Mean Squared Error (reduction='mean') |

The Adam optimizer is used for all experiments with default β parameters (β₁=0.9, β₂=0.999).

**Sources:** [tasks/AutoTSF/exp/exp_main.py:42-48]()

---

## Validation Loop

The `vali(vali_data, vali_loader, criterion)` method [tasks/AutoTSF/exp/exp_main.py:50-84]() computes validation or test loss without updating model parameters.

### Validation Process Flow

```mermaid
graph TB
    Start["vali(vali_data, vali_loader, criterion)"] --> Init["total_loss = []<br/>model.eval()"]
    Init --> NoGrad["torch.no_grad() context"]
    NoGrad --> Loop{"For each batch"}
    Loop -->|Next batch| LoadBatch["Load batch_x, batch_y,<br/>batch_x_mark, batch_y_mark"]
    LoadBatch --> ToDevice["Move tensors to device"]
    ToDevice --> CreateDecInp["Create dec_inp<br/>(zeros + label_len prefix)"]
    CreateDecInp --> CheckAMP{"args.use_amp?"}
    CheckAMP -->|Yes| ForwardAMP["torch.cuda.amp.autocast():<br/>outputs = model(batch_x)"]
    CheckAMP -->|No| ForwardNoAMP["outputs = model(batch_x)"]
    ForwardAMP --> ExtractPred["Extract prediction window:<br/>outputs[:, -pred_len:, f_dim:]"]
    ForwardNoAMP --> ExtractPred
    ExtractPred --> ExtractTrue["Extract ground truth:<br/>batch_y[:, -pred_len:, f_dim:]"]
    ExtractTrue --> ToCPU["pred = outputs.detach().cpu()<br/>true = batch_y.detach().cpu()"]
    ToCPU --> CalcLoss["loss = criterion(pred, true)"]
    CalcLoss --> AppendLoss["total_loss.append(loss)"]
    AppendLoss --> Loop
    Loop -->|Done| Average["total_loss = np.average(total_loss)"]
    Average --> TrainMode["model.train()"]
    TrainMode --> Return["return total_loss"]
```

### Key Implementation Details

1. **Feature Dimension Selection** [tasks/AutoTSF/exp/exp_main.py:72-74]():
   - `f_dim = -1` for multivariate-to-multivariate (`args.features == 'MS'`)
   - `f_dim = 0` for other cases (univariate output)

2. **Decoder Input Construction** [tasks/AutoTSF/exp/exp_main.py:62-63]():
   - Creates zero tensor for prediction horizon: `torch.zeros_like(batch_y[:, -pred_len:, :])`
   - Concatenates with label_len prefix from ground truth
   - Note: This decoder input is prepared but not used by the Decomposition-Linear model

3. **Loss Computation on CPU** [tasks/AutoTSF/exp/exp_main.py:76-79]():
   - Tensors are detached and moved to CPU before loss calculation
   - Prevents gradient accumulation during validation

4. **Model State Restoration** [tasks/AutoTSF/exp/exp_main.py:83]():
   - Always returns model to training mode after validation

**Sources:** [tasks/AutoTSF/exp/exp_main.py:50-84]()

---

## Training Loop

The `train(setting, writer)` method [tasks/AutoTSF/exp/exp_main.py:86-184]() implements the complete training process with early stopping, learning rate scheduling, and TensorBoard logging.

### Training Architecture

```mermaid
graph TB
    Start["train(setting, writer)"] --> LoadData["Load train, val, test data<br/>via _get_data()"]
    LoadData --> CreatePath["Create checkpoint directory:<br/>{args.out_dir}/ckpt"]
    CreatePath --> InitComponents["Initialize:<br/>- EarlyStopping(patience)<br/>- Adam optimizer<br/>- MSELoss criterion<br/>- AMP GradScaler (if use_amp)"]
    InitComponents --> EpochLoop{"For epoch in<br/>range(train_epochs)"}
    
    EpochLoop -->|Next epoch| InitEpoch["iter_count = 0<br/>train_loss = []<br/>model.train()"]
    InitEpoch --> BatchLoop{"For each batch<br/>in train_loader"}
    
    BatchLoop -->|Next batch| ZeroGrad["optimizer.zero_grad()"]
    ZeroGrad --> LoadBatch["Load batch tensors<br/>to device"]
    LoadBatch --> CreateDecInp["Create decoder input<br/>(not used by model)"]
    CreateDecInp --> CheckAMP{"args.use_amp?"}
    
    CheckAMP -->|Yes| AMPForward["torch.cuda.amp.autocast():<br/>outputs = model(batch_x)<br/>loss = criterion(outputs, batch_y)"]
    CheckAMP -->|No| NoAMPForward["outputs = model(batch_x)<br/>loss = criterion(outputs, batch_y)"]
    
    AMPForward --> AppendLoss["train_loss.append(loss.item())"]
    NoAMPForward --> AppendLoss
    
    AppendLoss --> CheckPrint{"(i+1) % 100 == 0?"}
    CheckPrint -->|Yes| PrintProgress["Print loss, speed,<br/>remaining time"]
    CheckPrint -->|No| CheckAMPBackward
    PrintProgress --> CheckAMPBackward{"args.use_amp?"}
    
    CheckAMPBackward -->|Yes| AMPBackward["scaler.scale(loss).backward()<br/>scaler.step(optimizer)<br/>scaler.update()"]
    CheckAMPBackward -->|No| NoAMPBackward["loss.backward()<br/>optimizer.step()"]
    
    AMPBackward --> BatchLoop
    NoAMPBackward --> BatchLoop
    
    BatchLoop -->|Done| AvgLoss["train_loss = np.average(train_loss)"]
    AvgLoss --> ComputeValiLoss["vali_loss = vali(vali_data)<br/>test_loss = vali(test_data)"]
    ComputeValiLoss --> PrintEpoch["Print epoch summary"]
    PrintEpoch --> TBLog["Log to TensorBoard:<br/>- Train Loss<br/>- Validation Loss<br/>- Test Loss"]
    TBLog --> CheckEarlyStopping["early_stopping(vali_loss,<br/>model, path)"]
    
    CheckEarlyStopping --> ShouldStop{"early_stop?"}
    ShouldStop -->|Yes| LoadBest["Load best model checkpoint"]
    ShouldStop -->|No| AdjustLR["adjust_learning_rate()<br/>(see section 5.5.1)"]
    AdjustLR --> EpochLoop
    
    EpochLoop -->|Done| LoadBest
    LoadBest --> ReturnModel["return model"]
```

### Training Process Details

#### Epoch-Level Operations

Each epoch performs the following sequence [tasks/AutoTSF/exp/exp_main.py:107-179]():

1. **Initialize epoch state**: Reset iteration counter and loss accumulator
2. **Set model to training mode**: `self.model.train()`
3. **Batch iteration**: Process all training batches
4. **Compute validation metrics**: Call `vali()` on validation and test sets
5. **Log to TensorBoard**: Record train/val/test losses via `writer.add_scalar()`
6. **Early stopping check**: Evaluate patience and save best model
7. **Learning rate adjustment**: Apply LR schedule (see [Learning Rate Adjustment](#5.5.1))

#### Batch-Level Operations

Within each batch [tasks/AutoTSF/exp/exp_main.py:113-162]():

1. **Zero gradients**: `model_optim.zero_grad()`
2. **Forward pass**: 
   - Extract prediction window: `outputs[:, -pred_len:, f_dim:]`
   - Extract ground truth window: `batch_y[:, -pred_len:, f_dim:]`
3. **Compute loss**: `criterion(outputs, batch_y)`
4. **Backward pass**:
   - With AMP: `scaler.scale(loss).backward()` → `scaler.step()` → `scaler.update()`
   - Without AMP: `loss.backward()` → `optimizer.step()`
5. **Progress logging** (every 100 iterations): Print loss, speed, and estimated time

#### Checkpoint Management

Model checkpoints are saved by the `EarlyStopping` callback [tasks/AutoTSF/exp/exp_main.py:173]():
- **Location**: `{args.out_dir}/ckpt/best_{pred_len}.pth`
- **Trigger**: When validation loss improves
- **Final model**: Best checkpoint is loaded at the end [tasks/AutoTSF/exp/exp_main.py:181-182]()

See [Early Stopping](#5.5.2) for details on the patience mechanism.

**Sources:** [tasks/AutoTSF/exp/exp_main.py:86-184]()

---

## Testing Loop

The `test(setting, test)` method [tasks/AutoTSF/exp/exp_main.py:186-260]() evaluates the trained model on the test set and computes comprehensive metrics.

### Testing Process

```mermaid
graph TB
    Start["test(setting, test)"] --> LoadTestData["test_data, test_loader =<br/>_get_data(flag='test')"]
    LoadTestData --> CheckLoadModel{"test == 1?"}
    CheckLoadModel -->|Yes| LoadModel["Load checkpoint:<br/>best_{pred_len}.pth"]
    CheckLoadModel -->|No| InitCollectors
    LoadModel --> InitCollectors["Initialize:<br/>preds = []<br/>trues = []<br/>inputx = []"]
    InitCollectors --> CreateFolder["Create folder:<br/>./test_results/{setting}/"]
    CreateFolder --> EvalMode["model.eval()"]
    EvalMode --> NoGrad["torch.no_grad() context"]
    NoGrad --> BatchLoop{"For each batch<br/>in test_loader"}
    
    BatchLoop -->|Next batch| Forward["Forward pass:<br/>outputs = model(batch_x)"]
    Forward --> ExtractWindow["Extract prediction window:<br/>outputs[:, -pred_len:, f_dim:]"]
    ExtractWindow --> ToNumpy["Convert to numpy:<br/>outputs.detach().cpu().numpy()<br/>batch_y.detach().cpu().numpy()"]
    ToNumpy --> AppendResults["Append to preds, trues, inputx"]
    AppendResults --> CheckVisualize{"i % 20 == 0?"}
    CheckVisualize -->|Yes| CreateViz["visual(gt, pd,<br/>folder_path/str(i).pdf)"]
    CheckVisualize -->|No| BatchLoop
    CreateViz --> BatchLoop
    
    BatchLoop -->|Done| CheckFLOP{"args.test_flop?"}
    CheckFLOP -->|Yes| TestFLOP["test_params_flop()<br/>exit()"]
    CheckFLOP -->|No| Concatenate["Concatenate all batches:<br/>preds = np.concatenate(preds)<br/>trues = np.concatenate(trues)"]
    
    Concatenate --> CreateResultsFolder["Create folder:<br/>./results/{setting}/"]
    CreateResultsFolder --> ComputeMetrics["metric(preds, trues):<br/>MAE, MSE, RMSE,<br/>MAPE, MSPE, RSE, CORR"]
    ComputeMetrics --> PrintMetrics["Print MSE, MAE"]
    PrintMetrics --> WriteFile["Write to result.txt"]
    WriteFile --> Return["return [mae, mse]"]
```

### Test Output Artifacts

The test method generates several output artifacts:

| Artifact | Location | Content |
|----------|----------|---------|
| Visualization PDFs | `./test_results/{setting}/{i}.pdf` | Ground truth vs prediction plots (every 20 batches) |
| Results directory | `./results/{setting}/` | Container for metric results |
| Result text file | `result.txt` | Appended summary of MSE and MAE |
| Return value | - | List `[mae, mse]` for programmatic access |

### Metrics Computation

The method computes seven evaluation metrics [tasks/AutoTSF/exp/exp_main.py:252]():
- **MAE**: Mean Absolute Error
- **MSE**: Mean Squared Error
- **RMSE**: Root Mean Squared Error
- **MAPE**: Mean Absolute Percentage Error
- **MSPE**: Mean Squared Percentage Error
- **RSE**: Root Relative Squared Error
- **CORR**: Correlation coefficient

See [Metrics Reference](#5.6.1) for detailed metric definitions and formulas.

### Visualization

The `visual()` function [tasks/AutoTSF/exp/exp_main.py:238]() generates comparison plots:
- **Frequency**: Every 20 batches (controlled by `i % 20 == 0`)
- **Input**: Ground truth and prediction time series
- **Output**: PDF file showing both series overlaid
- **Channel**: Visualizes the last channel (`-1`) of the first sample in each batch

See [Visualization](#5.6.3) for details on the plotting function.

**Sources:** [tasks/AutoTSF/exp/exp_main.py:186-260]()

---

## Prediction Generation

The `predict(setting, load)` method [tasks/AutoTSF/exp/exp_main.py:262-306]() generates forecasts for future time periods using a trained model.

### Prediction Workflow

```mermaid
graph TB
    Start["predict(setting, load)"] --> LoadPredData["pred_data, pred_loader =<br/>_get_data(flag='pred')"]
    LoadPredData --> CheckLoad{"load == True?"}
    CheckLoad -->|Yes| LoadCheckpoint["Load checkpoint from:<br/>{args.checkpoints}/{setting}/<br/>best_{pred_len}.pth"]
    CheckLoad -->|No| InitPreds
    LoadCheckpoint --> InitPreds["preds = []"]
    InitPreds --> EvalMode["model.eval()"]
    EvalMode --> NoGrad["torch.no_grad() context"]
    NoGrad --> BatchLoop{"For each batch<br/>in pred_loader"}
    
    BatchLoop -->|Next batch| LoadBatch["Load batch tensors"]
    LoadBatch --> CreateDecInp["Create decoder input:<br/>zeros for pred_len +<br/>label_len prefix"]
    CreateDecInp --> CheckAMP{"args.use_amp?"}
    CheckAMP -->|Yes| ForwardAMP["torch.cuda.amp.autocast():<br/>outputs = model(batch_x)"]
    CheckAMP -->|No| ForwardNoAMP["outputs = model(batch_x)"]
    ForwardAMP --> ToNumpy["pred = outputs.detach().cpu().numpy()"]
    ForwardNoAMP --> ToNumpy
    ToNumpy --> AppendPreds["preds.append(pred)"]
    AppendPreds --> BatchLoop
    
    BatchLoop -->|Done| ConcatPreds["preds = np.concatenate(preds, axis=0)"]
    ConcatPreds --> CheckScale{"pred_data.scale?"}
    CheckScale -->|Yes| InverseTransform["preds = pred_data.inverse_transform(preds)"]
    CheckScale -->|No| CreateFolder
    InverseTransform --> CreateFolder["Create folder:<br/>./results/{setting}/"]
    CreateFolder --> SaveNPY["Save: real_prediction.npy"]
    SaveNPY --> SaveCSV["Save: real_prediction.csv<br/>(with future_dates and column names)"]
    SaveCSV --> Return["return"]
```

### Prediction-Specific Features

#### Decoder Input for Prediction

The prediction task creates a different decoder input structure [tasks/AutoTSF/exp/exp_main.py:281-282]():
```python
dec_inp = torch.zeros([batch_y.shape[0], pred_len, batch_y.shape[2]])
dec_inp = torch.cat([batch_y[:, :label_len, :], dec_inp], dim=1)
```
- Uses zeros for the entire prediction horizon (not just the prediction window)
- Includes label_len prefix from known data
- Note: Still not used by the Decomposition-Linear model

#### Inverse Scaling

When `pred_data.scale` is enabled [tasks/AutoTSF/exp/exp_main.py:295-296]():
- Predictions are transformed back to original scale
- Uses the `inverse_transform()` method from the dataset
- See [Data Standardization](#5.5.3) for details on the StandardScaler

#### Output Format

The method saves predictions in two formats:

1. **NumPy array** (`real_prediction.npy`):
   - Shape: `[num_samples, pred_len, num_features]`
   - Raw prediction arrays for programmatic use

2. **CSV file** (`real_prediction.csv`):
   - Includes `future_dates` column from dataset
   - Contains all feature columns with original names
   - Human-readable format for analysis

**Sources:** [tasks/AutoTSF/exp/exp_main.py:262-306]()

---

## Data Flow Through Exp_Main

This diagram shows how data flows through the `Exp_Main` class during training, validation, and testing:

```mermaid
graph TB
    subgraph "Initialization"
        Args["args (Namespace)"] --> Constructor["Exp_Main.__init__()"]
        Model["model (nn.Module)"] --> Constructor
        Constructor --> Device["_acquire_device()"]
        Device --> DeviceObj["self.device<br/>(torch.device)"]
        Constructor --> MoveModel["model.to(device)"]
    end
    
    subgraph "Data Loading"
        GetData["_get_data(flag)"] --> DataProvider["data_provider(args, flag)<br/>(from data_factory)"]
        DataProvider --> DatasetLoader["(Dataset, DataLoader)"]
        DatasetLoader --> TrainData["train_loader"]
        DatasetLoader --> ValiData["vali_loader"]
        DatasetLoader --> TestData["test_loader"]
        DatasetLoader --> PredData["pred_loader"]
    end
    
    subgraph "Training Components"
        SelectOptim["_select_optimizer()"] --> AdamOptim["torch.optim.Adam<br/>(lr=args.learning_rate)"]
        SelectCrit["_select_criterion()"] --> MSELoss["nn.MSELoss()"]
    end
    
    subgraph "Training Loop"
        TrainData --> TrainBatch["Batch:<br/>(batch_x, batch_y,<br/>batch_x_mark, batch_y_mark)"]
        TrainBatch --> ToDevice["Tensors to device"]
        ToDevice --> ModelForward["outputs = model(batch_x)"]
        ModelForward --> ExtractPred["outputs[:, -pred_len:, f_dim:]"]
        ExtractPred --> ComputeLoss["loss = criterion(outputs, batch_y)"]
        ComputeLoss --> Backward["loss.backward()"]
        Backward --> OptimStep["optimizer.step()"]
        OptimStep --> TrainData
    end
    
    subgraph "Validation Loop"
        ValiData --> ValiBatch["Batch:<br/>(batch_x, batch_y,<br/>batch_x_mark, batch_y_mark)"]
        ValiBatch --> ValiToDevice["Tensors to device"]
        ValiToDevice --> ValiForward["outputs = model(batch_x)<br/>(no_grad context)"]
        ValiForward --> ValiExtract["outputs[:, -pred_len:, f_dim:]"]
        ValiExtract --> ValiToCPU["pred.cpu(), true.cpu()"]
        ValiToCPU --> ValiLoss["loss = criterion(pred, true)"]
        ValiLoss --> AvgValiLoss["np.average(total_loss)"]
    end
    
    subgraph "Early Stopping"
        AvgValiLoss --> EarlyStopping["EarlyStopping(vali_loss,<br/>model, path)"]
        EarlyStopping --> SaveModel["Save best_{pred_len}.pth<br/>if improved"]
        EarlyStopping --> CheckStop{"early_stop?"}
        CheckStop -->|Yes| StopTraining["Exit training loop"]
        CheckStop -->|No| AdjustLR["adjust_learning_rate()"]
        AdjustLR --> TrainData
    end
    
    subgraph "Testing"
        TestData --> TestBatch["Batch:<br/>(batch_x, batch_y,<br/>batch_x_mark, batch_y_mark)"]
        TestBatch --> TestForward["outputs = model(batch_x)<br/>(no_grad context)"]
        TestForward --> TestToNumpy["outputs.cpu().numpy()<br/>batch_y.cpu().numpy()"]
        TestToNumpy --> ConcatResults["np.concatenate(preds, trues)"]
        ConcatResults --> ComputeMetrics["metric(preds, trues):<br/>MAE, MSE, RMSE, etc."]
        ComputeMetrics --> ReturnMetrics["return [mae, mse]"]
    end
    
    subgraph "Prediction"
        PredData --> PredBatch["Batch:<br/>(batch_x, batch_y,<br/>batch_x_mark, batch_y_mark)"]
        PredBatch --> PredForward["outputs = model(batch_x)<br/>(no_grad context)"]
        PredForward --> PredToNumpy["outputs.cpu().numpy()"]
        PredToNumpy --> ConcatPreds["np.concatenate(preds)"]
        ConcatPreds --> InverseScale["pred_data.inverse_transform(preds)"]
        InverseScale --> SavePredictions["Save:<br/>real_prediction.npy<br/>real_prediction.csv"]
    end
    
    StopTraining --> LoadBest["Load best_{pred_len}.pth"]
    LoadBest --> TestData
    LoadBest --> PredData
```

**Sources:** [tasks/AutoTSF/exp/exp_main.py:1-307]()

---

## Training Loop State Machine

This diagram illustrates the state transitions during the training process:

```mermaid
stateDiagram-v2
    [*] --> Initialization: train(setting, writer)
    
    Initialization --> LoadingData: Load train/val/test datasets
    LoadingData --> SetupComponents: Create optimizer, criterion,<br/>early_stopping, scaler
    SetupComponents --> EpochStart: epoch = 0
    
    EpochStart --> TrainingMode: model.train()
    TrainingMode --> BatchLoop: Iterate batches
    
    BatchLoop --> ForwardPass: Process batch
    ForwardPass --> LossComputation: Compute MSE loss
    LossComputation --> BackwardPass: Backpropagation
    BackwardPass --> OptimizerStep: Update weights
    OptimizerStep --> BatchLoop: Next batch
    
    BatchLoop --> EpochEnd: All batches processed
    EpochEnd --> ValidationPhase: Compute vali_loss, test_loss
    ValidationPhase --> LogMetrics: TensorBoard logging
    LogMetrics --> EarlyStoppingCheck: early_stopping(vali_loss)
    
    EarlyStoppingCheck --> SaveCheckpoint: Save if improved
    SaveCheckpoint --> StopCheck: Check early_stop flag
    
    StopCheck --> LearningRateAdjust: Continue (early_stop=False)
    LearningRateAdjust --> EpochStart: epoch += 1
    
    StopCheck --> LoadBestModel: Stop (early_stop=True)
    StopCheck --> MaxEpochsReached: epoch >= train_epochs
    MaxEpochsReached --> LoadBestModel
    
    LoadBestModel --> [*]: Return trained model
```

**Sources:** [tasks/AutoTSF/exp/exp_main.py:86-184]()

---

## Key Design Decisions

### 1. Separation of Validation Logic

The `vali()` method [tasks/AutoTSF/exp/exp_main.py:50-84]() is designed to be reusable for both validation and test data evaluation. This reduces code duplication and ensures consistent evaluation across different data splits.

### 2. CPU-Based Validation Loss

Validation computes loss on CPU [tasks/AutoTSF/exp/exp_main.py:76-79]() rather than GPU. This design choice:
- Prevents gradient accumulation during validation
- Ensures consistent loss computation regardless of GPU availability
- Matches the pattern used in test evaluation

### 3. Decoder Input Construction

Despite creating decoder inputs [tasks/AutoTSF/exp/exp_main.py:62-63](), the Decomposition-Linear model does not use them. The code maintains this structure for:
- Compatibility with encoder-decoder architectures
- Potential future model extensions
- Consistency with standard time series forecasting patterns

### 4. Checkpoint Naming by Prediction Horizon

Checkpoints are named `best_{pred_len}.pth` [tasks/AutoTSF/exp/exp_main.py:181]() to:
- Support multi-horizon experiments in the same output directory
- Enable efficient caching when running multiple prediction lengths
- Avoid checkpoint conflicts during parallel experiments

### 5. Feature Dimension Selection

The feature dimension extraction [tasks/AutoTSF/exp/exp_main.py:72-74]() handles different forecasting scenarios:
- **Multivariate-to-Multivariate** (`features='MS'`): Use all output channels (`f_dim=-1`)
- **Univariate Output**: Use only the first channel (`f_dim=0`)

**Sources:** [tasks/AutoTSF/exp/exp_main.py:1-307]()

---

## Integration with Other Components

The `Exp_Main` class integrates with several other AutoTSF components:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| `data_factory.data_provider()` | `_get_data()` | Load datasets |
| `EarlyStopping` | `train()` | Monitor validation loss and save checkpoints |
| `adjust_learning_rate()` | `train()` | Apply LR scheduling strategy |
| `visual()` | `test()` | Generate prediction plots |
| `metric()` | `test()` | Compute evaluation metrics |
| `test_params_flop()` | `test()` | Measure model complexity (optional) |
| `StandardScaler` | `predict()` | Inverse transform predictions |

For details on these utilities, see:
- [Data Factory](#5.3.1)
- [Early Stopping](#5.5.2)
- [Learning Rate Adjustment](#5.5.1)
- [Visualization](#5.6.3)
- [Metrics Reference](#5.6.1)
- [Data Standardization](#5.5.3)

**Sources:** [tasks/AutoTSF/exp/exp_main.py:1-3]()

---

## Usage Example

The `Exp_Main` class is typically instantiated and used by [experiment.py](#5.4.1):

```python
# Instantiate experiment manager
exp = Exp_Main(args, model)

# Train the model
trained_model = exp.train(setting='ETTh1_96_192', writer=tensorboard_writer)

# Evaluate on test set
mae, mse = exp.test(setting='ETTh1_96_192', test=0)

# Generate future predictions
exp.predict(setting='ETTh1_96_192', load=False)
```

The `setting` parameter typically encodes the dataset, sequence length, and prediction length (e.g., `'ETTh1_96_192'` means ETTh1 dataset with 96-step input and 192-step prediction).

**Sources:** [tasks/AutoTSF/exp/exp_main.py:19-307]()

---

