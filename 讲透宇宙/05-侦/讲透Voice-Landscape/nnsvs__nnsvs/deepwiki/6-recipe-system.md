<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 6 Recipe System · fetched 2026-12-09 -->

# Recipe System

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
- [nnsvs/version.py](nnsvs/version.py)
- [recipes/_common/clean_checkpoint_state.py](recipes/_common/clean_checkpoint_state.py)
- [recipes/_common/scaler_joblib2npy_voc.py](recipes/_common/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/anasyn.sh](recipes/_common/spsvs/anasyn.sh)
- [recipes/_common/spsvs/extract_static_scaler.py](recipes/_common/spsvs/extract_static_scaler.py)
- [recipes/_common/spsvs/feature_generation.sh](recipes/_common/spsvs/feature_generation.sh)
- [recipes/_common/spsvs/feature_generation2.sh](recipes/_common/spsvs/feature_generation2.sh)
- [recipes/_common/spsvs/multidb_feature_generation.sh](recipes/_common/spsvs/multidb_feature_generation.sh)
- [recipes/_common/spsvs/pack_model.sh](recipes/_common/spsvs/pack_model.sh)
- [recipes/_common/spsvs/prepare_postfilter.sh](recipes/_common/spsvs/prepare_postfilter.sh)
- [recipes/_common/spsvs/prepare_voc_features.sh](recipes/_common/spsvs/prepare_voc_features.sh)
- [recipes/_common/spsvs/run_common_steps_dev.sh](recipes/_common/spsvs/run_common_steps_dev.sh)
- [recipes/_common/spsvs/scaler_joblib2npy_voc.py](recipes/_common/spsvs/scaler_joblib2npy_voc.py)
- [recipes/_common/spsvs/synthesis.sh](recipes/_common/spsvs/synthesis.sh)
- [recipes/_common/spsvs/train_postfilter.sh](recipes/_common/spsvs/train_postfilter.sh)

</details>



The recipe system provides a Kaldi/ESPnet-style reproducible workflow for building complete SVS systems from raw data to packaged models. It implements a stage-based pipeline that orchestrates data preparation, feature extraction, model training, and deployment packaging.

For information about using packed models for synthesis, see [SPSVS Interface](#5.2). For training individual models outside of recipes, see [Training](#4).

## Recipe Structure

### Directory Organization

Recipes are organized in the `recipes/` directory with the following structure:

```
recipes/
├── _common/                    # Shared scripts across recipes
│   ├── spsvs/                 # Standard pipeline scripts
│   │   ├── run_common_steps_dev.sh
│   │   ├── run_common_steps_stable.sh
│   │   ├── feature_generation.sh
│   │   ├── train_timelag.sh
│   │   ├── train_duration.sh
│   │   ├── train_acoustic.sh
│   │   ├── prepare_postfilter.sh
│   │   ├── train_postfilter.sh
│   │   ├── prepare_voc_features.sh
│   │   ├── pack_model.sh
│   │   └── synthesis.sh
│   ├── clean_checkpoint_state.py
│   └── scaler_joblib2npy.py
└── <database_name>/           # Per-database recipes
    ├── run.sh                 # Recipe entrypoint
    ├── config.yaml            # Recipe configuration
    └── conf/                  # Model configurations
        ├── prepare_features/
        ├── train/
        └── train_acoustic/
```

**Sources:** [docs/recipes.rst:15-55](), [recipes/_common/spsvs/run_common_steps_dev.sh:1-75]()

### Key Files

Each recipe contains three essential components:

| File | Purpose | Format |
|------|---------|--------|
| `run.sh` | Main entrypoint script that orchestrates all stages | Bash script |
| `config.yaml` | Recipe-specific settings (sample rate, model names, paths) | YAML |
| `conf/` | Hierarchical Hydra configurations for models and training | YAML directory tree |

The `run.sh` script accepts command-line arguments for stage control:

```bash
./run.sh --stage 0 --stop-stage 99  # Run stages 0-99
./run.sh --stage 4 --stop-stage 4   # Run only stage 4
```

**Sources:** [docs/recipes.rst:20-55](), [docs/recipes.rst:63-100]()

## Stage-by-Stage Workflow

### Workflow Diagram

```mermaid
graph TB
    Stage_neg1["Stage -1: Data Download<br/>(Optional)"]
    Stage0["Stage 0: Data Preparation<br/>run.sh stage 0"]
    Stage1["Stage 1: Feature Generation<br/>feature_generation.sh"]
    Stage2["Stage 2: Train Timelag<br/>train_timelag.sh"]
    Stage3["Stage 3: Train Duration<br/>train_duration.sh"]
    Stage4["Stage 4: Train Acoustic<br/>train_acoustic.sh"]
    Stage6["Stage 6: Synthesis<br/>synthesis.sh"]
    Stage7["Stage 7: Prepare Postfilter<br/>prepare_postfilter.sh"]
    Stage8["Stage 8: Train Postfilter<br/>train_postfilter.sh"]
    Stage9["Stage 9: Prepare Vocoder<br/>prepare_voc_features.sh"]
    Stage10["Stage 10: Train Vocoder<br/>parallel-wavegan-train"]
    Stage99["Stage 99: Pack Models<br/>pack_model.sh"]
    
    DataRaw[("Raw Audio + Scores")]
    Labels[("HTS Labels<br/>data/*/label_*")]
    Features[("Extracted Features<br/>dump/org/, dump/norm/")]
    TLModel[("Timelag Model<br/>exp/timelag_*/")]
    DurModel[("Duration Model<br/>exp/duration_*/")]
    AcModel[("Acoustic Model<br/>exp/acoustic_*/")]
    PFModel[("Postfilter Model<br/>exp/postfilter_*/")]
    VocModel[("Vocoder Model<br/>exp/vocoder_*/")]
    Packed[("Packed Model<br/>packed_models/")]
    
    Stage_neg1 --> DataRaw
    DataRaw --> Stage0
    Stage0 --> Labels
    Labels --> Stage1
    Stage1 --> Features
    
    Features --> Stage2
    Features --> Stage3
    Features --> Stage4
    
    Stage2 --> TLModel
    Stage3 --> DurModel
    Stage4 --> AcModel
    
    TLModel --> Stage6
    DurModel --> Stage6
    AcModel --> Stage6
    
    AcModel --> Stage7
    Stage7 --> Stage8
    Stage8 --> PFModel
    
    AcModel --> Stage9
    Stage9 --> Stage10
    Stage10 --> VocModel
    
    TLModel --> Stage99
    DurModel --> Stage99
    AcModel --> Stage99
    PFModel --> Stage99
    VocModel --> Stage99
    Stage99 --> Packed
    
    Stage6 -.->|"Evaluation"| Stage7
```

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:1-75](), [docs/recipes.rst:101-390]()

### Stage Details

#### Stage -1: Data Download (Optional)

Some databases require manual download after signing agreements. This stage is database-specific.

**Sources:** [docs/recipes.rst:72-77]()

#### Stage 0: Data Preparation

Converts musical scores (MusicXML/UST) to HTS-style full-context labels, segments audio into manageable chunks, and splits data into train/dev/test sets.

**Output directories:**
- `data/timelag/label_phone_score/` - Score labels
- `data/timelag/label_phone_align/` - Aligned labels  
- `data/duration/label_phone_align/` - Duration labels
- `data/acoustic/label_phone_align/` - Acoustic labels
- `data/acoustic/wav/` - Segmented audio
- `data/list/` - Train/dev/test split lists

**Sources:** [docs/recipes.rst:104-117]()

#### Stage 1: Feature Generation

Executes [feature_generation.sh:1-72]() to extract all features needed for training.

**Process flow:**
1. Call `prepare_features.py` for each dataset with Hydra configs
2. Fit scalers on training data (`fit_scaler.py`)
   - Input features: `MinMaxScaler`
   - Output features: `StandardScaler`
3. Apply normalization (`nnsvs-preprocess-normalize`)

**Output structure:**
```
dump/
└── <speaker>/
    ├── org/                          # Unnormalized features
    │   ├── train_no_dev/
    │   │   ├── in_timelag/
    │   │   ├── out_timelag/
    │   │   ├── in_duration/
    │   │   ├── out_duration/
    │   │   ├── in_acoustic/
    │   │   └── out_acoustic/
    │   ├── dev/
    │   └── eval/
    └── norm/                         # Normalized features
        ├── train_no_dev/
        ├── dev/
        ├── eval/
        ├── in_timelag_scaler.joblib
        ├── out_timelag_scaler.joblib
        ├── in_duration_scaler.joblib
        ├── out_duration_scaler.joblib
        ├── in_acoustic_scaler.joblib
        └── out_acoustic_scaler.joblib
```

**Sources:** [recipes/_common/spsvs/feature_generation.sh:1-72](), [docs/recipes.rst:119-182]()

#### Stages 2-4: Model Training

Each training stage follows a similar pattern but trains different models:

| Stage | Model | Script | Default Checkpoint |
|-------|-------|--------|-------------------|
| 2 | Timelag | `train_timelag.sh` | `best_loss.pth` |
| 3 | Duration | `train_duration.sh` | `best_loss.pth` |
| 4 | Acoustic | `train_acoustic.sh` | `latest.pth` |

Training scripts invoke `nnsvs-train` with Hydra configuration overrides:

```bash
xrun python $NNSVS_ROOT/nnsvs/bin/train.py $ext $hydra_opt \
    model=$timelag_model train=$timelag_train data=$timelag_data \
    data.train_no_dev.in_dir=$dump_norm_dir/$train_set/in_timelag \
    data.train_no_dev.out_dir=$dump_norm_dir/$train_set/out_timelag \
    ...
```

**Output per model:**
```
exp/<speaker>/<model_name>/
├── best_loss.pth          # Best validation loss checkpoint
├── latest.pth             # Most recent checkpoint
├── epoch*.pth             # Periodic checkpoints
├── model.yaml             # Model instantiation config
└── config.yaml            # Full training configuration
```

**Sources:** [docs/recipes.rst:184-287](), [recipes/_common/spsvs/run_common_steps_dev.sh:10-23]()

#### Stage 6: Synthesis

Executes [synthesis.sh:1-69]() to generate waveforms using trained models for evaluation.

Tests both:
- `label_phone_score` - Predicted timing (realistic)
- `label_phone_align` - Ground truth timing (upper bound)

**Sources:** [docs/recipes.rst:304-316](), [recipes/_common/spsvs/synthesis.sh:1-69]()

#### Stage 7: Prepare Postfilter Features

Executes [prepare_postfilter.sh:1-65]() to generate input/output features for postfilter training.

**Process:**
1. Extract static-only scaler from acoustic scaler using [extract_static_scaler.py:1-53]()
2. Generate acoustic features using trained acoustic model (`gen_static_features.py`)
3. Apply MLPG if dynamic features were used
4. Normalize features

**Output:**
- `exp/<acoustic_model>/norm/*/in_postfilter/` - Predicted acoustic features
- `exp/<acoustic_model>/norm/in_postfilter_scaler.joblib` - Normalization statistics

**Sources:** [recipes/_common/spsvs/prepare_postfilter.sh:1-65](), [docs/train_postfilters.rst:49-141]()

#### Stage 8: Train Postfilter

Executes [train_postfilter.sh:1-46]() to train GAN-based postfilter models.

Invokes `train_postfilter.py` with generator and discriminator:

```bash
xrun python $NNSVS_ROOT/nnsvs/bin/train_postfilter.py $ext $hydra_opt \
    model=$postfilter_model train=$postfilter_train data=$postfilter_data \
    data.train_no_dev.in_dir=$expdir/$acoustic_model/norm/$train_set/in_postfilter \
    ...
```

**Output:**
```
exp/<speaker>/<postfilter_model>/
├── latest.pth          # Generator checkpoint
├── latest_D.pth        # Discriminator checkpoint
├── best_loss.pth
├── best_loss_D.pth
└── model.yaml
```

**Sources:** [recipes/_common/spsvs/train_postfilter.sh:1-46](), [docs/train_postfilters.rst:143-189]()

#### Stage 9: Prepare Vocoder Features

Executes [prepare_voc_features.sh:1-70]() to extract static features for vocoder training.

**Process:**
1. Call `prepare_voc_features.py` to extract static features from normalized acoustic features
2. Convert joblib scaler to numpy using [scaler_joblib2npy_voc.py:1-118]()

**Output:**
```
dump/<speaker>/norm/*/in_vocoder/
├── <utt_id>-feats.npy     # [mgc, lf0, vuv, bap] static features
└── <utt_id>-wave.npy      # Raw waveform

dump/<speaker>/norm/
├── in_vocoder_scaler_mean.npy
├── in_vocoder_scaler_scale.npy
└── in_vocoder_scaler_var.npy
```

**Sources:** [recipes/_common/spsvs/prepare_voc_features.sh:1-70](), [recipes/_common/scaler_joblib2npy_voc.py:1-118]()

#### Stage 10: Train Vocoder

Trains neural vocoder using ParallelWaveGAN framework:

```bash
xrun parallel-wavegan-train --config conf/train_parallel_wavegan/${vocoder_model}.yaml \
    --train-dumpdir $dump_norm_dir/$train_set/in_vocoder \
    --dev-dumpdir $dump_norm_dir/$dev_set/in_vocoder/ \
    --outdir $expdir/$vocoder_model $extra_args
```

Copies normalization statistics to experiment directory for deployment.

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:45-59]()

#### Stage 99: Pack Models

Executes [pack_model.sh:1-79]() to package all trained models into a single deployable directory.

**Process:**
1. Copy question file (`qst.hed`)
2. Convert all joblib scalers to numpy arrays using [scaler_joblib2npy.py]()
3. Clean checkpoints to remove optimizer states using [clean_checkpoint_state.py:1-40]()
4. Copy model YAML configurations
5. Generate global `config.yaml` with synthesis settings

**Output structure:**
```
packed_models/<exp_name>_<models>/
├── config.yaml                    # Global synthesis config
├── qst.hed                        # Question file
├── timelag_model.pth
├── timelag_model.yaml
├── duration_model.pth
├── duration_model.yaml
├── acoustic_model.pth
├── acoustic_model.yaml
├── postfilter_model.pth           # Optional
├── postfilter_model.yaml          # Optional
├── vocoder_model.pth              # Optional
├── vocoder_model.yaml             # Optional
├── in_timelag_scaler_*.npy
├── out_timelag_scaler_*.npy
├── in_duration_scaler_*.npy
├── out_duration_scaler_*.npy
├── in_acoustic_scaler_*.npy
├── out_acoustic_scaler_*.npy
├── in_vocoder_scaler_*.npy        # Optional
└── out_postfilter_scaler_*.npy    # Optional
```

The packed directory is compatible with the [SPSVS](#5.2) interface for one-shot synthesis.

**Sources:** [recipes/_common/spsvs/pack_model.sh:1-79](), [recipes/_common/spsvs/run_common_steps_dev.sh:77-162](), [docs/recipes.rst:318-390]()

## Common Scripts Architecture

### Script Dependency Graph

```mermaid
graph TB
    subgraph "Recipe Entrypoint"
        RunSh["run.sh"]
        ConfigYaml["config.yaml"]
    end
    
    subgraph "Common Step Scripts"
        RunCommon["run_common_steps_dev.sh<br/>run_common_steps_stable.sh"]
        FeatGen["feature_generation.sh"]
        TrainTL["train_timelag.sh"]
        TrainDur["train_duration.sh"]
        TrainAc["train_acoustic.sh"]
        PrepPF["prepare_postfilter.sh"]
        TrainPF["train_postfilter.sh"]
        PrepVoc["prepare_voc_features.sh"]
        Synth["synthesis.sh"]
        Anasyn["anasyn.sh"]
        PackModel["pack_model.sh"]
    end
    
    subgraph "NNSVS Core Binaries"
        PrepFeats["nnsvs/bin/prepare_features.py"]
        FitScaler["nnsvs/bin/fit_scaler.py"]
        Normalize["nnsvs-preprocess-normalize"]
        Train["nnsvs/bin/train.py"]
        TrainAcoustic["nnsvs/bin/train_acoustic.py"]
        TrainPostfilter["nnsvs/bin/train_postfilter.py"]
        GenStatic["nnsvs/bin/gen_static_features.py"]
        PrepVocFeats["nnsvs/bin/prepare_voc_features.py"]
        SynthBin["nnsvs/bin/synthesis.py"]
    end
    
    subgraph "Utility Scripts"
        ExtractStatic["extract_static_scaler.py"]
        ScalerJ2N["scaler_joblib2npy.py"]
        ScalerVoc["scaler_joblib2npy_voc.py"]
        CleanCkpt["clean_checkpoint_state.py"]
    end
    
    RunSh --> RunCommon
    ConfigYaml --> RunCommon
    
    RunCommon --> FeatGen
    RunCommon --> TrainTL
    RunCommon --> TrainDur
    RunCommon --> TrainAc
    RunCommon --> PrepPF
    RunCommon --> TrainPF
    RunCommon --> PrepVoc
    RunCommon --> Synth
    RunCommon --> Anasyn
    RunCommon --> PackModel
    
    FeatGen --> PrepFeats
    FeatGen --> FitScaler
    FeatGen --> Normalize
    
    TrainTL --> Train
    TrainDur --> Train
    TrainAc --> TrainAcoustic
    
    PrepPF --> ExtractStatic
    PrepPF --> GenStatic
    PrepPF --> Normalize
    
    TrainPF --> TrainPostfilter
    
    PrepVoc --> PrepVocFeats
    PrepVoc --> ScalerVoc
    
    Synth --> SynthBin
    Anasyn --> SynthBin
    
    PackModel --> ScalerJ2N
    PackModel --> CleanCkpt
```

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:1-75](), [recipes/_common/spsvs/feature_generation.sh:1-72](), [recipes/_common/spsvs/pack_model.sh:1-79]()

### Common Script Locations

All shared scripts are located in `recipes/_common/`:

| Script | Purpose | Invokes |
|--------|---------|---------|
| `feature_generation.sh` | Extract and normalize features | `prepare_features.py`, `fit_scaler.py`, `nnsvs-preprocess-normalize` |
| `train_timelag.sh` | Train timelag model | `train.py` |
| `train_duration.sh` | Train duration model | `train.py` |
| `train_acoustic.sh` | Train acoustic model | `train_acoustic.py` |
| `prepare_postfilter.sh` | Generate postfilter features | `gen_static_features.py`, `extract_static_scaler.py` |
| `train_postfilter.sh` | Train GAN postfilter | `train_postfilter.py` |
| `prepare_voc_features.sh` | Extract vocoder features | `prepare_voc_features.py`, `scaler_joblib2npy_voc.py` |
| `synthesis.sh` | Synthesize test waveforms | `synthesis.py` |
| `anasyn.sh` | Analysis-synthesis from features | `anasyn.py` |
| `pack_model.sh` | Package models for deployment | `scaler_joblib2npy.py`, `clean_checkpoint_state.py` |

**Sources:** [recipes/_common/spsvs/feature_generation.sh:1-72](), [recipes/_common/spsvs/pack_model.sh:1-79]()

## Configuration System

### Hierarchical Configuration

Recipes use Hydra for hierarchical configuration management. Configuration precedence (highest to lowest):

1. Command-line overrides
2. Recipe-specific `conf/` YAML files
3. Global NNSVS `nnsvs/bin/conf/` defaults
4. `config.yaml` base settings

### Configuration File Structure

```
<recipe>/
├── config.yaml                     # Base recipe configuration
└── conf/
    ├── prepare_features/
    │   ├── timelag/
    │   │   └── timelag_features.yaml
    │   ├── duration/
    │   │   └── duration_features.yaml
    │   └── acoustic/
    │       ├── acoustic_world.yaml
    │       └── acoustic_melf0.yaml
    ├── train/
    │   ├── timelag/
    │   │   ├── data/
    │   │   │   └── data_config.yaml
    │   │   ├── model/
    │   │   │   ├── timelag_mdn.yaml
    │   │   │   └── timelag_vp.yaml
    │   │   └── train/
    │   │       └── train_config.yaml
    │   └── duration/
    │       └── ... (similar structure)
    └── train_acoustic/
        └── acoustic/
            ├── data/
            ├── model/
            │   ├── acoustic_resf0.yaml
            │   └── acoustic_npss.yaml
            └── train/
```

**Sources:** [docs/recipes.rst:20-55](), [docs/update_guide.rst:36-46]()

### Key Configuration Parameters

#### config.yaml

Essential parameters in the base configuration file:

```yaml
# Sample rate (mandatory)
sample_rate: 48000

# Model names
timelag_model: timelag_mdn
duration_model: duration_mdn
acoustic_model: acoustic_resf0
postfilter_model: postfilter_mgc  # Optional
vocoder_model: usfgan             # Optional

# Feature types
timelag_features: timelag_features
duration_features: duration_features
acoustic_features: acoustic_world_static_deltadelta

# Checkpoint paths
timelag_eval_checkpoint: best_loss.pth
duration_eval_checkpoint: best_loss.pth
acoustic_eval_checkpoint: latest.pth

# Paths
question_path: data/qst.hed
dump_org_dir: dump/org
dump_norm_dir: dump/norm
expdir: exp
```

**Sources:** [docs/update_guide.rst:80-101](), [recipes/_common/spsvs/run_common_steps_dev.sh:77-162]()

#### Model Configuration Override

Models can be specified via command-line:

```bash
./run.sh --stage 2 --stop-stage 2 \
    --timelag-model timelag_vp \
    --timelag-train custom_train \
    --timelag-data custom_data
```

This resolves to Hydra configs:
- `conf/train/timelag/model/timelag_vp.yaml`
- `conf/train/timelag/train/custom_train.yaml`
- `conf/train/timelag/data/custom_data.yaml`

**Sources:** [docs/recipes.rst:86-100](), [docs/recipes.rst:196-202]()

## Model Packaging Details

### Scaler Conversion Process

The packaging stage converts scikit-learn joblib scalers to numpy arrays for deployment:

**Process flow:**
1. Load `.joblib` scaler (StandardScaler or MinMaxScaler)
2. Extract `mean_`, `var_`, `scale_` attributes
3. Save as separate `.npy` files with consistent naming

**Scaler types per component:**

| Component | Input Scaler | Output Scaler |
|-----------|--------------|---------------|
| Timelag | MinMaxScaler | StandardScaler |
| Duration | MinMaxScaler | StandardScaler |
| Acoustic | MinMaxScaler | StandardScaler |
| Postfilter | StandardScaler | StandardScaler |
| Vocoder | StandardScaler | N/A |

**Naming convention:**
- `in_<component>_scaler_min.npy`, `in_<component>_scaler_scale.npy` (MinMaxScaler)
- `out_<component>_scaler_mean.npy`, `out_<component>_scaler_var.npy`, `out_<component>_scaler_scale.npy` (StandardScaler)

**Sources:** [recipes/_common/spsvs/pack_model.sh:13-17](), [recipes/_common/scaler_joblib2npy_voc.py:43-118]()

### Checkpoint Cleaning

[clean_checkpoint_state.py:1-40]() removes unnecessary states from checkpoints to reduce file size:

**Removed keys:**
- `optimizer_state` - Optimizer state (not needed for inference)
- `lr_scheduler_state` - Learning rate scheduler state
- `discriminator` - Discriminator model (for GAN-trained models)

This reduces checkpoint size by ~50-70% for typical models.

**Sources:** [recipes/_common/clean_checkpoint_state.py:1-40]()

### Global Config Generation

The `config.yaml` in the packed model directory contains synthesis-time settings:

```yaml
# Global configs
sample_rate: 48000
frame_period: 5
log_f0_conditioning: true
use_world_codec: true
feature_type: world

# Model-specific synthesis configs
timelag:
    allowed_range: [-20, 20]
    allowed_range_rest: [-40, 40]
    force_clip_input_features: true
duration:
    force_clip_input_features: true
acoustic:
    subphone_features: coarse_coding
    force_clip_input_features: true
    relative_f0: true
```

These settings are read by the [SPSVS](#5.2) interface during synthesis.

**Sources:** [recipes/_common/spsvs/run_common_steps_dev.sh:138-159]()

## Customizing Recipes

### Creating a New Recipe

1. **Copy an existing recipe:**
   ```bash
   cp -r recipes/nit-song070/dev-test recipes/my_database/my_experiment
   ```

2. **Update `config.yaml`:**
   - Set `sample_rate`, `question_path`
   - Configure model names
   - Set dataset paths

3. **Implement Stage 0 data preparation** specific to your database format

4. **Configure models in `conf/`** or use existing configurations

5. **Run the recipe:**
   ```bash
   cd recipes/my_database/my_experiment
   ./run.sh --stage 0 --stop-stage 99
   ```

**Sources:** [docs/recipes.rst:393-400]()

### Common Customizations

#### Feature Extraction Settings

Override acoustic feature settings via command-line or local config:

```bash
./run.sh --stage 1 --stop-stage 1 \
    --acoustic-features acoustic_world_static_only
```

Available feature types:
- `acoustic_world_static_deltadelta` - MGC/F0/BAP with Δ and ΔΔ
- `acoustic_world_static_only` - Static features only
- `acoustic_melf0` - Mel-spectrogram features

**Sources:** [docs/recipes.rst:271-277](), [recipes/_common/spsvs/prepare_voc_features.sh:18-32]()

#### Training Hyperparameters

Control training via Hydra overrides:

```bash
./run.sh --stage 4 --stop-stage 4 \
    --acoustic-model acoustic_npss \
    train.max_train_steps=100000 \
    train.batch_size=8 \
    train.use_amp=true \
    data.batch_max_frames=50000
```

**Sources:** [docs/update_guide.rst:36-46](), [docs/update_guide.rst:109-122]()

#### Hyperparameter Search with Optuna

Enable automatic hyperparameter optimization in `config.yaml`:

```yaml
acoustic_hydra_optuna_sweeper_args: "--multirun hydra/sweeper=optuna"
acoustic_hydra_optuna_sweeper_n_trials: 50
```

Results are logged to MLflow.

**Sources:** [recipes/_common/spsvs/train_postfilter.sh:22-30](), [docs/update_guide.rst:86]()

### Multi-Database Recipes

For training on multiple databases, use the multi-database feature generation script:

[multidb_feature_generation.sh:1-61]() iterates over `dbnames` array and combines features:

```bash
dbnames=("singer1" "singer2" "singer3")
for dbname in ${dbnames}; do
    # Extract features for each database
    ...
done
# Compute shared normalization statistics
```

**Sources:** [recipes/_common/spsvs/multidb_feature_generation.sh:1-61]()

## Recipe Variants

NNSVS provides two main recipe variants:

| Variant | File | Purpose | Stability |
|---------|------|---------|-----------|
| Stable | `run_common_steps_stable.sh` | Production-ready pipeline with tested defaults | High |
| Development | `run_common_steps_dev.sh` | Experimental features (postfilter, vocoder training) | Medium |

Most recipes source one of these variants for their common steps.

**Sources:** [docs/recipes.rst:58](), [recipes/_common/spsvs/run_common_steps_dev.sh:1-4]()

---

