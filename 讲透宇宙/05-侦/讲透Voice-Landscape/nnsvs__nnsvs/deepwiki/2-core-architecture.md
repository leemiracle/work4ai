<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 2 Core Architecture · fetched 2026-12-09 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [docs/how_to_choose_model.rst](docs/how_to_choose_model.rst)
- [docs/index.rst](docs/index.rst)
- [docs/modules/gen.rst](docs/modules/gen.rst)
- [docs/modules/io.rst](docs/modules/io.rst)
- [docs/modules/svs.rst](docs/modules/svs.rst)
- [docs/overview.rst](docs/overview.rst)
- [docs/recipes.rst](docs/recipes.rst)
- [docs/tips.rst](docs/tips.rst)
- [docs/train_postfilters.rst](docs/train_postfilters.rst)
- [docs/train_usfgan.rst](docs/train_usfgan.rst)
- [docs/train_vocoders.rst](docs/train_vocoders.rst)
- [docs/update_guide.rst](docs/update_guide.rst)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [nnsvs/version.py](nnsvs/version.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



This page describes the overall architecture of NNSVS, including the core components, the singing voice synthesis (SVS) pipeline, and how models are structured and executed. For detailed information about specific model types, see the child pages: [BaseModel System](#2.1), [Model Types Overview](#2.2), [Timelag and Duration Models](#2.3), [Acoustic Models](#2.4), [Post-filters](#2.5), and [Vocoders](#2.6). For the data processing pipeline, see [Data Pipeline](#3). For training procedures, see [Training](#4).

## System Overview

NNSVS is organized into several layers: user interfaces (CLI tools, recipes, API servers), the core library, and external dependencies. The core library provides model architectures, training infrastructure, generation/synthesis functions, and feature extraction utilities.

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Entry Points<br/>nnsvs.bin.train<br/>nnsvs.bin.synthesis<br/>nnsvs.bin.generate"]
        Recipes["Recipe Scripts<br/>run.sh workflows<br/>config.yaml"]
    end
    
    subgraph "Core Library - nnsvs"
        Base["nnsvs.base<br/>BaseModel<br/>PredictionType"]
        Models["nnsvs.model<br/>FFN, LSTMRNN, Conv1dResnet<br/>MDN, VariancePredictor, etc."]
        Acoustic["nnsvs.acoustic_models<br/>Multi-stream models<br/>Diffusion models"]
        Train["nnsvs.train_util<br/>setup(), train_step()<br/>save_checkpoint()"]
        Gen["nnsvs.gen<br/>predict_timelag()<br/>predict_duration()<br/>predict_acoustic()"]
    end
    
    subgraph "Pipeline Models"
        TL["Timelag Model<br/>Note onset adjustment"]
        Dur["Duration Model<br/>Phoneme durations"]
        Aco["Acoustic Model<br/>Spectral features"]
        PF["Post-filter<br/>Optional enhancement"]
        Voc["Vocoder<br/>Waveform generation"]
    end
    
    CLI --> Train
    CLI --> Gen
    Recipes --> CLI
    
    Base --> Models
    Base --> Acoustic
    Models --> TL
    Models --> Dur
    Acoustic --> Aco
    Acoustic --> PF
    
    Train --> Models
    Gen --> TL
    Gen --> Dur
    Gen --> Aco
    Gen --> PF
    Gen --> Voc
    
    style Base fill:#f9f9f9
    style Train fill:#f9f9f9
    style Gen fill:#f9f9f9
```

**Sources:** [nnsvs/base.py:1-158](), [nnsvs/model.py:1-1700](), [nnsvs/train_util.py:1-1800](), [nnsvs/gen.py:1-1000](), [nnsvs/bin/train.py:1-343](), [nnsvs/bin/synthesis.py:1-207]()

## The SVS Pipeline

NNSVS implements a sequential pipeline where each model processes the output of the previous stage. Musical scores (represented as HTS-style labels) are progressively transformed into synthesized singing voice.

```mermaid
graph LR
    Input["HTS Labels<br/>Musical Score"] --> Timelag["predict_timelag()<br/>nnsvs.gen:52-206"]
    Timelag --> Duration["predict_duration()<br/>nnsvs.gen:210-321"]
    Duration --> PostDur["postprocess_duration()<br/>nnsvs.gen:324-416"]
    PostDur --> Acoustic["predict_acoustic()<br/>nnsvs.gen:510-640"]
    Acoustic --> PostAcoustic["postprocess_acoustic()<br/>nnsvs.gen:644-850"]
    PostAcoustic --> Waveform["predict_waveform()<br/>nnsvs.gen:900-1050"]
    Waveform --> Output["Synthesized Audio<br/>WAV file"]
    
    style Timelag fill:#f9f9f9
    style Duration fill:#f9f9f9
    style Acoustic fill:#f9f9f9
    style Waveform fill:#f9f9f9
```

**Pipeline Functions:**

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `predict_timelag()` | Adjust note onsets | HTS labels | Time-lag per note (frames) |
| `predict_duration()` | Predict phoneme lengths | HTS labels | Duration per phoneme (frames) |
| `postprocess_duration()` | Normalize durations | Durations + time-lag | Duration-modified labels |
| `predict_acoustic()` | Generate acoustic features | Duration-modified labels | MGC/F0/VUV/BAP features |
| `postprocess_acoustic()` | Apply post-filter, MLPG | Predicted features | Multi-stream features |
| `predict_waveform()` | Synthesize waveform | Acoustic features | Audio samples |

**Sources:** [nnsvs/gen.py:52-206](), [nnsvs/gen.py:210-321](), [nnsvs/gen.py:324-416](), [nnsvs/gen.py:510-640](), [nnsvs/gen.py:644-850](), [nnsvs/bin/synthesis.py:100-198]()

## Model Architecture Foundation

All models in NNSVS inherit from `BaseModel` and specify their prediction behavior through the `PredictionType` enum. This design enables a unified interface for diverse model architectures.

```mermaid
graph TB
    BaseModel["BaseModel<br/>nnsvs.base:74-158"]
    PredictionType["PredictionType Enum<br/>nnsvs.base:6-72"]
    
    BaseModel --> forward["forward(x, lengths, y)<br/>Required method"]
    BaseModel --> inference["inference(x, lengths)<br/>Optional override"]
    BaseModel --> prediction_type["prediction_type()<br/>Returns PredictionType"]
    BaseModel --> preprocess_target["preprocess_target(y)<br/>For shallow AR"]
    
    PredictionType --> DET["DETERMINISTIC<br/>Direct prediction"]
    PredictionType --> PROB["PROBABILISTIC<br/>MDN-based"]
    PredictionType --> MULTI["MULTISTREAM_HYBRID<br/>Multi-stream models"]
    PredictionType --> DIFF["DIFFUSION<br/>Diffusion models"]
    
    Implementations["Model Implementations"]
    FFN["FFN<br/>nnsvs.model:287-341"]
    LSTMRNN["LSTMRNN<br/>nnsvs.model:344-400"]
    Conv1dResnet["Conv1dResnet<br/>nnsvs.model:56-201"]
    MDN["MDN/MDNv2<br/>nnsvs.model:541-701"]
    VariancePredictor["VariancePredictor<br/>nnsvs.model:926-1073"]
    
    BaseModel --> Implementations
    Implementations --> FFN
    Implementations --> LSTMRNN
    Implementations --> Conv1dResnet
    Implementations --> MDN
    Implementations --> VariancePredictor
    
    style BaseModel fill:#f9f9f9
    style PredictionType fill:#f9f9f9
```

**Key Methods:**

- `forward(x, lengths, y)`: Training-time forward pass, returns raw outputs
- `inference(x, lengths)`: Inference-time processing, may return deterministic predictions from probabilistic models
- `prediction_type()`: Returns one of `PredictionType.{DETERMINISTIC, PROBABILISTIC, MULTISTREAM_HYBRID, DIFFUSION}`
- `preprocess_target(y)`: Optional preprocessing for shallow autoregressive models

**Sources:** [nnsvs/base.py:6-72](), [nnsvs/base.py:74-158](), [nnsvs/model.py:287-341](), [nnsvs/model.py:344-400](), [nnsvs/model.py:56-201]()

## Training Infrastructure

Training is orchestrated through `setup()` and `train_step()` functions in `nnsvs.train_util`. Loss computation adapts to the model's `prediction_type()`.

```mermaid
graph TB
    Setup["setup(config, device, collate_fn)<br/>nnsvs.train_util:656-785"]
    
    Setup --> Model["Instantiate Model<br/>hydra.utils.instantiate()"]
    Setup --> Optimizer["Create Optimizer<br/>torch.optim.Adam"]
    Setup --> Scheduler["Create LR Scheduler<br/>torch.optim.lr_scheduler"]
    Setup --> DataLoaders["Create DataLoaders<br/>get_data_loaders()"]
    Setup --> Scalers["Load Scalers<br/>joblib.load()"]
    
    TrainStep["train_step(model, optimizer, ...)<br/>nnsvs.bin.train:46-135"]
    
    TrainStep --> Forward["model(in_feats, lengths)"]
    Forward --> CheckType{"prediction_type()"}
    
    CheckType -->|PROBABILISTIC| MDNLoss["mdn_loss(pi, sigma, mu, target)<br/>nnsvs.mdn:78-154"]
    CheckType -->|DETERMINISTIC| MSELoss["MSELoss or L1Loss<br/>torch.nn"]
    CheckType -->|MULTISTREAM_HYBRID| StreamLoss["Stream-wise loss<br/>Weighted sum"]
    
    MDNLoss --> Backward["loss.backward()"]
    MSELoss --> Backward
    StreamLoss --> Backward
    Backward --> OptStep["optimizer.step()"]
    
    style Setup fill:#f9f9f9
    style TrainStep fill:#f9f9f9
```

**Training Flow:**

1. **Setup Phase** ([nnsvs/train_util.py:656-785]()): Initialize models, optimizers, data loaders, scalers
2. **Training Loop** ([nnsvs/bin/train.py:138-260]()): Iterate over epochs and batches
3. **Train Step** ([nnsvs/bin/train.py:46-135]()): Forward pass, compute loss based on `prediction_type()`, backward pass
4. **Loss Computation**:
   - **Deterministic**: MSE or L1 loss between predictions and targets
   - **Probabilistic**: Negative log-likelihood via `mdn_loss()` ([nnsvs/mdn.py:78-154]())
   - **Multi-stream**: Weighted sum of per-stream losses
5. **Checkpoint Saving** ([nnsvs/train_util.py:559-605]()): Save best model and periodic checkpoints

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:46-135](), [nnsvs/bin/train.py:138-260](), [nnsvs/mdn.py:78-154](), [nnsvs/train_util.py:559-605]()

## Data Flow Through the System

Features flow from raw data through normalization, model processing, and denormalization. The system uses joblib scalers for training and converts them to numpy arrays for deployment.

```mermaid
graph LR
    subgraph "Feature Extraction"
        Raw["Raw Data<br/>WAV + HTS Labels"]
        Extract["data_source.py<br/>Feature extraction"]
        Features["Numpy Arrays<br/>*.npy files"]
    end
    
    subgraph "Normalization"
        Features --> FitScaler["fit_scaler.py<br/>Compute statistics"]
        FitScaler --> Joblib["*.joblib<br/>Scaler objects"]
        Joblib --> Normalize["Transform features<br/>MinMaxScaler/StandardScaler"]
    end
    
    subgraph "Training"
        Normalize --> DataLoader["Dataset + DataLoader<br/>nnsvs.train_util:222-283"]
        DataLoader --> Model["Model forward()"]
        Model --> Loss["Loss computation"]
    end
    
    subgraph "Inference"
        InLabels["Input Labels"] --> InNorm["Normalize input<br/>scaler.transform()"]
        InNorm --> InfModel["Model inference()"]
        InfModel --> OutDenorm["Denormalize output<br/>scaler.inverse_transform()"]
        OutDenorm --> MLPG["Optional MLPG<br/>multi_stream_mlpg()"]
        MLPG --> Output["Acoustic Features"]
    end
    
    style DataLoader fill:#f9f9f9
    style Model fill:#f9f9f9
    style InfModel fill:#f9f9f9
```

**Scaler Types:**

| Model Type | Input Scaler | Output Scaler |
|------------|--------------|---------------|
| Timelag | `MinMaxScaler` | `StandardScaler` |
| Duration | `MinMaxScaler` | `StandardScaler` |
| Acoustic | `MinMaxScaler` | `StandardScaler` |

**Post-processing:**

- **MLPG (Maximum Likelihood Parameter Generation)**: Applied when models predict dynamic features (delta/delta-delta). Converts `(static, delta, delta-delta)` → `static` using `multi_stream_mlpg()` ([nnsvs/multistream.py:166-224]())
- **Denormalization**: Inverse transform using stored statistics from training data
- **Stream Splitting**: For multi-stream models, features are split into separate streams (e.g., MGC, F0, VUV, BAP) using `split_streams()` ([nnsvs/multistream.py:70-91]())

**Sources:** [nnsvs/train_util.py:222-283](), [nnsvs/multistream.py:166-224](), [nnsvs/multistream.py:70-91](), [nnsvs/gen.py:510-640]()

## Configuration System

NNSVS uses Hydra for hierarchical YAML-based configuration. Each model has separate configs for the model architecture, training parameters, and data parameters.

```mermaid
graph TB
    ConfigRoot["config.yaml<br/>Recipe-level config"]
    
    subgraph "Model Configs"
        ModelYAML["model.yaml<br/>Architecture definition"]
        ModelYAML --> Target["_target_: nnsvs.model.FFN"]
        ModelYAML --> Params["in_dim: 300<br/>hidden_dim: 256<br/>out_dim: 200"]
    end
    
    subgraph "Training Configs"
        TrainYAML["train.yaml<br/>Training parameters"]
        TrainYAML --> Epochs["nepochs: 100"]
        TrainYAML --> Optim["optimizer:<br/>  name: Adam<br/>  params:<br/>    lr: 0.001"]
    end
    
    subgraph "Data Configs"
        DataYAML["data.yaml<br/>Data parameters"]
        DataYAML --> Paths["in_dir: dump/.../in_*<br/>out_dir: dump/.../out_*"]
        DataYAML --> Batch["batch_size: 8<br/>batch_max_frames: 5000"]
    end
    
    ConfigRoot --> ModelYAML
    ConfigRoot --> TrainYAML
    ConfigRoot --> DataYAML
    
    Instantiate["hydra.utils.instantiate(config.model.netG)"]
    ModelYAML --> Instantiate
    Instantiate --> ModelInstance["Model Instance<br/>e.g., FFN(300, 256, 200)"]
    
    style ConfigRoot fill:#f9f9f9
    style Instantiate fill:#f9f9f9
```

**Configuration Hierarchy:**

- `config.yaml`: Top-level recipe configuration
- `conf/train/{timelag,duration,acoustic}/model/*.yaml`: Model architecture definitions
- `conf/train/{timelag,duration,acoustic}/train/*.yaml`: Training hyperparameters
- `conf/train/{timelag,duration,acoustic}/data/*.yaml`: Data loading parameters

**Dynamic Instantiation:**

Models are instantiated dynamically using Hydra's `instantiate()` function with the `_target_` specification:

```yaml
_target_: nnsvs.model.VariancePredictor
in_dim: 300
out_dim: 1
hidden_dim: 256
num_layers: 5
use_mdn: true
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:263-342](), [docs/recipes.rst:1-400]()

## Model Execution Modes

Models operate differently during training and inference. The distinction is critical for probabilistic and multi-stream models.

```mermaid
graph TB
    subgraph "Training Mode"
        TrainInput["Input: (x, lengths, y)"]
        TrainForward["model.forward(x, lengths, y)"]
        TrainInput --> TrainForward
        
        TrainForward --> TrainCheck{"prediction_type()"}
        TrainCheck -->|DETERMINISTIC| TrainDet["Output: predictions"]
        TrainCheck -->|PROBABILISTIC| TrainProb["Output: (pi, sigma, mu)"]
        TrainCheck -->|MULTISTREAM_HYBRID| TrainMulti["Output: (stream1, stream2, ...)"]
        
        TrainDet --> TrainLoss["Compute MSE/L1 Loss"]
        TrainProb --> TrainLoss2["Compute MDN Loss"]
        TrainMulti --> TrainLoss3["Compute Stream-wise Loss"]
    end
    
    subgraph "Inference Mode"
        InfInput["Input: (x, lengths)"]
        InfInference["model.inference(x, lengths)"]
        InfInput --> InfInference
        
        InfInference --> InfCheck{"prediction_type()"}
        InfCheck -->|DETERMINISTIC| InfDet["Output: predictions"]
        InfCheck -->|PROBABILISTIC| InfProb["mdn_get_most_probable_sigma_and_mu()<br/>Output: (mu, sigma)"]
        InfCheck -->|MULTISTREAM_HYBRID| InfMulti["Output: concatenated features"]
        
        InfDet --> Denorm["Denormalize"]
        InfProb --> Denorm
        InfMulti --> Denorm
        Denorm --> MLPG["Optional MLPG"]
    end
    
    style TrainForward fill:#f9f9f9
    style InfInference fill:#f9f9f9
```

**Mode Differences:**

| Aspect | Training | Inference |
|--------|----------|-----------|
| Method | `forward(x, lengths, y)` | `inference(x, lengths)` |
| Target | Required (`y`) | Not used |
| Probabilistic Output | `(log_pi, log_sigma, mu)` | `(mu, sigma)` from most probable Gaussian |
| Multi-stream Output | Separate streams | Concatenated features |
| Gradient | Enabled | Disabled (`@torch.no_grad()`) |

**Inference Methods:**

- **Deterministic**: Returns predictions directly ([nnsvs/model.py:183-200]())
- **Probabilistic**: Extracts most probable parameters via `mdn_get_most_probable_sigma_and_mu()` ([nnsvs/mdn.py:167-212]())
- **Multi-stream**: Returns concatenated features after stream-specific processing

**Sources:** [nnsvs/base.py:81-109](), [nnsvs/model.py:183-200](), [nnsvs/mdn.py:167-212](), [nnsvs/gen.py:146-200]()

---

