<!-- source: DeepWiki mcp.deepwiki.com · repo pathak22/noreward-rl · page 5 Training & Usage · fetched 2026-12-07 -->

# Training & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/demo.py](src/demo.py)
- [src/inference.py](src/inference.py)

</details>



This document covers the complete workflow for training curiosity-driven reinforcement learning agents and running them for demonstration and evaluation. It details the execution of the main scripts: `train.py` for training new models, `demo.py` for quick demonstrations of trained models, and `inference.py` for detailed evaluation with logging and recording capabilities.

For information about the underlying training algorithms and model architectures, see [Core Architecture](#3). For environment-specific setup and configuration details, see [Environment System](#4).

## Training and Usage Overview

The system provides three primary modes of operation through dedicated Python scripts. The training pipeline generates checkpointed models that can be loaded for demonstration or detailed evaluation.

### Training and Inference Pipeline

```mermaid
graph TD
    subgraph "Training Pipeline"
        SETUP["Environment Setup<br/>create_env()"]
        TRAIN_SCRIPT["train.py<br/>--default --env-id"]
        A3C_TRAINING["A3C Training Loop<br/>RunnerThread"]
        ICM_TRAINING["ICM Training<br/>StateActionPredictor"]
        CHECKPOINTS["Model Checkpoints<br/>model.ckpt-*"]
    end
    
    subgraph "Inference Pipeline"
        DEMO_SCRIPT["demo.py<br/>--ckpt --env-id"]
        INFERENCE_SCRIPT["inference.py<br/>--record --default"]
        MODEL_RESTORE["Model Restoration<br/>tf.train.import_meta_graph"]
        POLICY_EXEC["Policy Execution<br/>LSTM forward pass"]
        OUTPUT["Output Generation<br/>Videos, logs, metrics"]
    end
    
    subgraph "Model Management"
        PRETRAINED["Pre-trained Models<br/>../models/doom/doom_ICM<br/>../models/mario/mario_ICM"]
        CUSTOM_MODELS["Custom Trained Models<br/>tmp/*/train/model.ckpt-*"]
    end
    
    SETUP --> TRAIN_SCRIPT
    TRAIN_SCRIPT --> A3C_TRAINING
    TRAIN_SCRIPT --> ICM_TRAINING
    A3C_TRAINING --> CHECKPOINTS
    ICM_TRAINING --> CHECKPOINTS
    
    CHECKPOINTS --> DEMO_SCRIPT
    PRETRAINED --> DEMO_SCRIPT
    CHECKPOINTS --> INFERENCE_SCRIPT
    CUSTOM_MODELS --> INFERENCE_SCRIPT
    
    DEMO_SCRIPT --> MODEL_RESTORE
    INFERENCE_SCRIPT --> MODEL_RESTORE
    MODEL_RESTORE --> POLICY_EXEC
    POLICY_EXEC --> OUTPUT
```

Sources: [README.md:45-66](), [src/demo.py:13-91](), [src/inference.py:21-176]()

## Training Workflow

Training new agents involves executing `train.py` with environment-specific configurations. The system supports different environments with varying reward sparsity levels.

### Training Command Structure

```mermaid
graph LR
    subgraph "Training Commands"
        TRAIN_PY["train.py"]
        DEFAULT_FLAG["--default"]
        ENV_ID["--env-id"]
        NO_REWARD["--noReward"]
    end
    
    subgraph "Environment Options"
        DOOM_ENV["doom<br/>doomSparse<br/>doomVerySparse"]
        MARIO_ENV["mario<br/>SuperMarioBros-1-1-v0"]
    end
    
    subgraph "Configuration Files"
        CONSTANTS["constants.py<br/>PREDICTION_BETA<br/>ENTROPY_BETA"]
        ENV_CONFIGS["Environment-specific<br/>hyperparameters"]
    end
    
    TRAIN_PY --> DEFAULT_FLAG
    TRAIN_PY --> ENV_ID
    TRAIN_PY --> NO_REWARD
    ENV_ID --> DOOM_ENV
    ENV_ID --> MARIO_ENV
    CONSTANTS --> ENV_CONFIGS
```

Key training commands:

| Environment | Command | Configuration Requirements |
|-------------|---------|---------------------------|
| Doom | `python train.py --default --env-id doom` | Default constants.py |
| Doom Sparse | `python train.py --default --env-id doomSparse` | Default constants.py |
| Doom Very Sparse | `python train.py --default --env-id doomVerySparse` | Default constants.py |
| Mario | `python train.py --default --env-id mario --noReward` | Modified constants.py with `PREDICTION_BETA = 0.2`, `ENTROPY_BETA = 0.0005` |

Sources: [README.md:52-62]()

## Demonstration Workflow

The `demo.py` script provides quick visualization of trained model performance. It restores saved model weights and executes the policy in the target environment.

### Demo Script Execution Flow

```mermaid
graph TD
    subgraph "demo.py Execution"
        ARGS_PARSE["Argument Parsing<br/>--ckpt --env-id --record"]
        ENV_CREATE["create_env()<br/>Environment initialization"]
        TF_SESSION["TensorFlow Session<br/>tf.ConfigProto"]
        MODEL_LOAD["Model Loading<br/>tf.train.import_meta_graph<br/>saver.restore()"]
        TENSOR_COLLECTION["Tensor Collection<br/>probs, sample, vf<br/>state_out_0, state_out_1"]
    end
    
    subgraph "Episode Loop"
        EPISODE_START["Episode Start<br/>env.reset()"]
        POLICY_RUN["Policy Execution<br/>sess.run([probs, sample, vf])"]
        ACTION_SELECT["Action Selection<br/>random/greedy/sampled"]
        ENV_STEP["Environment Step<br/>env.step(stepAct)"]
        RENDER["Rendering<br/>env.render()"]
        TERMINAL_CHECK["Terminal Check<br/>length >= timestep_limit"]
    end
    
    ARGS_PARSE --> ENV_CREATE
    ENV_CREATE --> TF_SESSION
    TF_SESSION --> MODEL_LOAD
    MODEL_LOAD --> TENSOR_COLLECTION
    TENSOR_COLLECTION --> EPISODE_START
    EPISODE_START --> POLICY_RUN
    POLICY_RUN --> ACTION_SELECT
    ACTION_SELECT --> ENV_STEP
    ENV_STEP --> RENDER
    RENDER --> TERMINAL_CHECK
    TERMINAL_CHECK --> EPISODE_START
```

The demonstration script supports three policy execution modes:

- **Sampled Policy** (default): Uses stochastic action selection from the policy distribution
- **Greedy Policy** (`--greedy`): Selects actions with highest probability 
- **Random Policy** (`--random`): Ignores learned policy and selects random actions

Sources: [src/demo.py:13-91](), [src/demo.py:29-34](), [src/demo.py:54-66]()

## Inference Workflow

The `inference.py` script provides comprehensive evaluation capabilities with detailed logging, recording, and analysis features. Unlike `demo.py`, it reconstructs the full `LSTMPolicy` architecture rather than importing pre-saved tensor collections.

### Inference Script Architecture

```mermaid
graph TD
    subgraph "inference.py Components"
        CHECKPOINT_LOAD["Checkpoint Loading<br/>indir/checkpoint parsing<br/>model.ckpt-* restoration"]
        LSTM_POLICY["LSTMPolicy Reconstruction<br/>policy = LSTMPolicy()<br/>env.observation_space.shape"]
        FAST_SAVER["FastSaver<br/>variables_to_restore filtering"]
        SUMMARY_WRITERS["Summary Writers<br/>tf.summary.FileWriter<br/>action-specific writers"]
    end
    
    subgraph "Recording Capabilities" 
        VIDEO_RECORD["Video Recording<br/>--record flag<br/>outdir specification"]
        SIGNAL_RECORD["Signal Recording<br/>--recordSignal<br/>PIL Image saving"]
        SUMMARY_LOGS["Summary Logging<br/>reward, value, action_prob<br/>TensorBoard format"]
        MARIO_METRICS["Mario Metrics<br/>distance tracking<br/>distances.npy export"]
    end
    
    subgraph "Configuration Options"
        ENV_WRAP["Environment Wrapping<br/>--envWrap"]
        DESIGN_HEAD["Network Head<br/>--designHead<br/>universe/nips/nature/doom"]
        AC_REPEAT["Action Repeat<br/>--acRepeat"]
        NOOP["No-op Injection<br/>--noop"]
    end
    
    CHECKPOINT_LOAD --> LSTM_POLICY
    LSTM_POLICY --> FAST_SAVER
    FAST_SAVER --> SUMMARY_WRITERS
    SUMMARY_WRITERS --> VIDEO_RECORD
    SUMMARY_WRITERS --> SIGNAL_RECORD
    SUMMARY_WRITERS --> SUMMARY_LOGS
    SUMMARY_LOGS --> MARIO_METRICS
    
    ENV_WRAP --> DESIGN_HEAD
    DESIGN_HEAD --> AC_REPEAT
    AC_REPEAT --> NOOP
```

Key inference capabilities:

| Feature | Flag | Description |
|---------|------|-------------|
| Video Recording | `--record` | Saves episode videos to output directory |
| Signal Recording | `--recordSignal` | Saves raw network input frames as JPEG sequences |
| Summary Logging | (default) | Generates TensorBoard-compatible logs with rewards, values, action probabilities |
| Environment Wrapping | `--envWrap` | Applies preprocessing wrappers to environment |
| Network Head Selection | `--designHead` | Chooses CNN architecture: `universe`, `nips`, `nature`, `doom` |

Sources: [src/inference.py:21-176](), [src/inference.py:25-33](), [src/inference.py:35-41](), [src/inference.py:97-101]()

## Command-Line Usage Examples

### Basic Training Commands

```bash
# Train Doom agent with default settings
python train.py --default --env-id doom

# Train Mario agent without external rewards (pure curiosity)
python train.py --default --env-id mario --noReward

# Train on sparse reward Doom environments
python train.py --default --env-id doomSparse
python train.py --default --env-id doomVerySparse
```

### Demonstration Commands

```bash
# Run Doom model demonstration
python demo.py --ckpt ../models/doom/doom_ICM

# Run Mario model demonstration with recording
python demo.py --env-id SuperMarioBros-1-1-v0 --ckpt ../models/mario/mario_ICM --record

# Run with greedy policy
python demo.py --ckpt ../models/doom/doom_ICM --greedy
```

### Inference Commands

```bash
# Basic inference with video recording
python inference.py --default --env-id doom --record

# Inference with signal recording and custom output directory
python inference.py --default --env-id mario --record --recordSignal --out-dir ./results

# Remote desktop inference (requires xvfb)
xvfb-run -s "-screen 0 1400x900x24" python inference.py --default --env-id doom --record
```

### Display Server Requirements

For headless environments or remote desktops, use `xvfb-run` to create a virtual display:

```bash
xvfb-run -s "-screen 0 1400x900x24" bash
```

Sources: [README.md:45-66](), [src/demo.py:94-107](), [src/inference.py:178-210]()

---

