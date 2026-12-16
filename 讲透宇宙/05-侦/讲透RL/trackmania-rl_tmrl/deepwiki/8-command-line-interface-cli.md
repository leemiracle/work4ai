<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 8 Command-Line Interface (CLI) · fetched 2026-12-07 -->

# Command-Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/source/Makefile](docs/source/Makefile)
- [docs/source/_static/.gitignore](docs/source/_static/.gitignore)
- [docs/source/_templates/.gitignore](docs/source/_templates/.gitignore)
- [docs/source/cli.rst](docs/source/cli.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [tmrl/__init__.py](tmrl/__init__.py)
- [tmrl/__main__.py](tmrl/__main__.py)
- [tmrl/tools/check_environment.py](tmrl/tools/check_environment.py)

</details>



## Purpose and Scope

This document describes the command-line interface for running TMRL components from the terminal using `python -m tmrl`. The CLI provides commands for launching distributed training infrastructure (Server, Trainer, Workers), testing trained models, debugging environments, and recording custom reward functions.

For detailed information about distributed training components, see [Distributed Training Architecture](#5). For configuration file structure, see [Configuration System](#4). For custom pipeline development using TMRL as a library, see [Library Tutorial: Building Custom Pipelines](#9).

## CLI Entry Point Architecture

The CLI is implemented in [tmrl/__main__.py]() and processes arguments through Python's `ArgumentParser` to route execution to the appropriate component.

```mermaid
graph TB
    Entry["python -m tmrl"]
    Parser["ArgumentParser<br/>[__main__.py:73-86]()"]
    Main["main(args)<br/>[__main__.py:16-70]()"]
    
    subgraph "Training Infrastructure"
        ServerFlag["--server"]
        TrainerFlag["--trainer"]
        WorkerFlag["--worker"]
        ExpertFlag["--expert"]
        
        ServerComp["Server()<br/>tlspyo.Relay<br/>[__main__.py:18]()"]
        TrainerComp["Trainer()<br/>training_cls=TRAINER<br/>[__main__.py:45-51]()"]
        WorkerComp["RolloutWorker()<br/>env_cls, actor_module_cls<br/>[__main__.py:26-35]()"]
    end
    
    subgraph "Testing & Debugging"
        TestFlag["--test"]
        BenchFlag["--benchmark"]
        CheckFlag["--check-environment"]
        RecordFlag["--record-reward"]
        
        TestAction["rw.run_episodes(10000)<br/>[__main__.py:43]()"]
        BenchAction["rw.run_env_benchmark(1000)<br/>[__main__.py:41]()"]
        CheckAction["check_env_tm20lidar()<br/>check_env_tm20full()<br/>[__main__.py:62-65]()"]
        RecordAction["record_reward_dist()<br/>[__main__.py:60]()"]
    end
    
    subgraph "Configuration"
        ConfigFlag["--config<br/>JSON dict"]
        WandbFlag["--wandb"]
        
        ConfigMod["config_modifiers<br/>[__main__.py:23-25]()"]
        WandbRun["trainer.run_with_wandb()<br/>[__main__.py:54-56]()"]
    end
    
    Entry --> Parser
    Parser --> Main
    
    Main --> ServerFlag
    Main --> TrainerFlag
    Main --> WorkerFlag
    Main --> ExpertFlag
    Main --> TestFlag
    Main --> BenchFlag
    Main --> CheckFlag
    Main --> RecordFlag
    
    ServerFlag --> ServerComp
    TrainerFlag --> TrainerComp
    WorkerFlag --> WorkerComp
    ExpertFlag --> WorkerComp
    TestFlag --> WorkerComp
    BenchFlag --> WorkerComp
    
    WorkerFlag --> TestAction
    TestFlag --> TestAction
    BenchFlag --> BenchAction
    CheckFlag --> CheckAction
    RecordFlag --> RecordAction
    
    ConfigFlag -.->|modifies| WorkerComp
    WandbFlag -.->|enables| WandbRun
    TrainerFlag --> WandbRun
```

**Sources:** [tmrl/__main__.py:1-89]()

## Command Categories

The CLI commands are organized into three categories:

| Category | Commands | Purpose |
|----------|----------|---------|
| **Training Infrastructure** | `--server`, `--trainer`, `--worker`, `--expert` | Launch distributed training components |
| **Testing & Debugging** | `--test`, `--benchmark`, `--check-environment`, `--record-reward` | Test models, verify setup, record demonstrations |
| **Configuration** | `--config`, `--wandb`, `--use-keyboard` | Override configuration, enable logging |

## Training Infrastructure Commands

### `--server`

Launches the central Server component that coordinates communication between Trainers and RolloutWorkers.

**Implementation:**
```python
# __main__.py:17-20
if args.server:
    serv = Server()
    while True:
        time.sleep(1.0)
```

**What it does:**
- Instantiates `Server` class from [tmrl/networking.py]()
- Creates a `tlspyo.Relay` instance listening on port `cfg.PORT` (default: 55555)
- Enters infinite loop to keep server running
- Aggregates samples from workers and forwards to trainers
- Broadcasts updated model weights from trainers to workers

**Configuration sources:**
- `cfg.SERVER_IP` - IP address to bind to
- `cfg.PORT` - Port number
- `cfg.PASSWORD` - Authentication password
- `cfg.SECURITY` - TLS security settings

**Usage:**
```bash
python -m tmrl --server
```

**Sources:** [tmrl/__main__.py:17-20]()

### `--trainer`

Launches the Trainer component that performs gradient-based optimization on collected samples.

**Implementation:**
```python
# __main__.py:44-58
elif args.trainer:
    trainer = Trainer(training_cls=cfg_obj.TRAINER,
                      server_ip=cfg.SERVER_IP_FOR_TRAINER,
                      model_path=cfg.MODEL_PATH_TRAINER,
                      checkpoint_path=cfg.CHECKPOINT_PATH,
                      dump_run_instance_fn=cfg_obj.DUMP_RUN_INSTANCE_FN,
                      load_run_instance_fn=cfg_obj.LOAD_RUN_INSTANCE_FN,
                      updater_fn=cfg_obj.UPDATER_FN)
    logging.info(f"--- NOW RUNNING {cfg_obj.ALG_NAME} on TrackMania ---")
    if args.wandb:
        trainer.run_with_wandb(entity=cfg.WANDB_ENTITY,
                               project=cfg.WANDB_PROJECT,
                               run_id=cfg.WANDB_RUN_ID)
    else:
        trainer.run()
```

**What it does:**
- Instantiates `Trainer` class from [tmrl/networking.py]()
- Connects to Server at `cfg.SERVER_IP_FOR_TRAINER`
- Loads `cfg_obj.TRAINER` (typically `TrainingOffline` partial object)
- Manages checkpoint saving/loading at `cfg.CHECKPOINT_PATH`
- Retrieves aggregated sample buffers from Server
- Performs training iterations using configured algorithm (SAC/REDQ)
- Broadcasts updated model weights back to workers via Server
- Optionally logs metrics to Weights & Biases if `--wandb` flag is present

**Configuration sources:**
- `cfg_obj.TRAINER` - Training algorithm class (e.g., `TrainingOffline`)
- `cfg.SERVER_IP_FOR_TRAINER` - Server address
- `cfg.MODEL_PATH_TRAINER` - Path to save trained models
- `cfg.CHECKPOINT_PATH` - Path for training checkpoints
- `cfg.WANDB_*` - Weights & Biases configuration

**Usage:**
```bash
# Standard training
python -m tmrl --trainer

# With Weights & Biases logging
python -m tmrl --trainer --wandb
```

**Sources:** [tmrl/__main__.py:44-58]()

### `--worker`

Launches a RolloutWorker that collects experience samples by interacting with the environment.

**Implementation:**
```python
# __main__.py:21-37
elif args.worker or args.test or args.benchmark or args.expert:
    config = cfg_obj.CONFIG_DICT
    config_modifiers = args.config
    for k, v in config_modifiers.items():
        config[k] = v
    rw = RolloutWorker(env_cls=partial(GenericGymEnv, id=cfg.RTGYM_VERSION, gym_kwargs={"config": config}),
                       actor_module_cls=cfg_obj.POLICY,
                       sample_compressor=cfg_obj.SAMPLE_COMPRESSOR,
                       device='cuda' if cfg.CUDA_INFERENCE else 'cpu',
                       server_ip=cfg.SERVER_IP_FOR_WORKER,
                       max_samples_per_episode=cfg.RW_MAX_SAMPLES_PER_EPISODE,
                       model_path=cfg.MODEL_PATH_WORKER,
                       obs_preprocessor=cfg_obj.OBS_PREPROCESSOR,
                       crc_debug=cfg.CRC_DEBUG,
                       standalone=args.test)
    if args.worker:
        rw.run()
```

**What it does:**
- Instantiates `RolloutWorker` class from [tmrl/networking.py]()
- Creates environment instance using `GenericGymEnv` wrapper
- Loads actor policy from `cfg_obj.POLICY` (e.g., `ActorModule`)
- Connects to Server at `cfg.SERVER_IP_FOR_WORKER`
- Runs episodes by:
  1. Collecting observations from environment
  2. Computing actions via actor policy
  3. Storing transitions in local buffer
  4. Compressing samples using `cfg_obj.SAMPLE_COMPRESSOR`
  5. Periodically sending buffer to Server
  6. Downloading updated weights from Server
- Runs indefinitely until manually stopped

**Configuration sources:**
- `cfg.RTGYM_VERSION` - Environment ID
- `cfg_obj.POLICY` - Actor module class
- `cfg_obj.SAMPLE_COMPRESSOR` - Compression strategy
- `cfg.SERVER_IP_FOR_WORKER` - Server address
- `cfg.RW_MAX_SAMPLES_PER_EPISODE` - Buffer size limit

**Usage:**
```bash
python -m tmrl --worker
```

**Sources:** [tmrl/__main__.py:21-37]()

### `--expert`

Launches a RolloutWorker in "expert mode" where it collects samples without updating its policy weights.

**Implementation:**
```python
# __main__.py:38-39
elif args.expert:
    rw.run(expert=True)
```

**What it does:**
- Creates RolloutWorker identical to `--worker`
- Calls `rw.run(expert=True)` which disables weight updates
- Useful for collecting demonstrations from a fixed policy
- Samples are still sent to Server for training purposes

**Use cases:**
- Collecting expert demonstrations from a trained policy
- Running multiple fixed policies for evaluation
- Bootstrapping training with high-quality samples

**Usage:**
```bash
python -m tmrl --expert
```

**Sources:** [tmrl/__main__.py:38-39]()

## Testing and Debugging Commands

### `--test`

Runs policy inference without training, useful for testing trained models or evaluating performance.

**Implementation:**
```python
# __main__.py:35, 42-43
rw = RolloutWorker(..., standalone=args.test)
...
else:  # args.test
    rw.run_episodes(10000)
```

**What it does:**
- Creates RolloutWorker with `standalone=True`, disabling Server connection
- Runs 10,000 episodes using the local policy
- Loads weights from `cfg.MODEL_PATH_WORKER`
- Does not send samples to Server or update weights
- Useful for deploying and evaluating trained models

**Configuration sources:**
- `cfg.MODEL_PATH_WORKER` - Path to trained model weights

**Usage:**
```bash
python -m tmrl --test
```

**Sources:** [tmrl/__main__.py:35-43]()

### `--benchmark`

Runs environment benchmark to measure throughput and performance.

**Implementation:**
```python
# __main__.py:40-41
elif args.benchmark:
    rw.run_env_benchmark(nb_steps=1000, test=False)
```

**What it does:**
- Creates RolloutWorker instance
- Executes 1000 environment steps
- Measures and logs timing statistics
- Tests environment interaction speed
- Requires `"benchmark": true` in `config.json`

**Usage:**
```bash
python -m tmrl --benchmark
```

**Sources:** [tmrl/__main__.py:40-41]()

### `--check-environment`

Verifies that the TrackMania environment is properly configured and functioning.

**Implementation:**
```python
# __main__.py:61-65
elif args.check_env:
    if cfg.PRAGMA_LIDAR:
        check_env_tm20lidar()
    else:
        check_env_tm20full()
```

**What it does:**
- Checks configuration flag `cfg.PRAGMA_LIDAR` to determine observation type
- For LIDAR mode: calls `check_env_tm20lidar()` from [tmrl/tools/check_environment.py:14-31]()
  - Creates LIDAR interface
  - Displays LIDAR visualization
  - Logs rewards and episode terminations
- For full image mode: calls `check_env_tm20full()` from [tmrl/tools/check_environment.py:52-71]()
  - Creates full screenshot interface
  - Displays image observations in OpenCV window
  - Logs observation details and rewards
- Runs indefinitely to verify continuous operation

**Usage:**
```bash
python -m tmrl --check-environment
```

**Sources:** [tmrl/__main__.py:61-65](), [tmrl/tools/check_environment.py:14-71]()

### `--record-reward`

Records a custom reward function by driving through a TrackMania track.

**Implementation:**
```python
# __main__.py:59-60
elif args.record_reward:
    record_reward_dist(path_reward=cfg.REWARD_PATH, use_keyboard=args.use_keyboard)
```

**What it does:**
- Calls `record_reward_dist()` from [tmrl/tools/record.py]()
- Captures car position at 10Hz while driving
- Saves checkpoint array to `cfg.REWARD_PATH` (default: `TmrlData/reward/reward.pkl`)
- Creates array of 3D coordinates spaced ~0.1m apart
- Used for distance-based reward calculation during training
- Optional `--use-keyboard` flag enables keyboard control instead of gamepad

**Workflow:**
1. Load track in TrackMania
2. Run command
3. Drive through track at reasonable speed
4. Checkpoints are automatically recorded
5. Press configured key to save and exit

**Usage:**
```bash
# With gamepad
python -m tmrl --record-reward

# With keyboard
python -m tmrl --record-reward --use-keyboard
```

**Sources:** [tmrl/__main__.py:59-60]()

## Configuration and Logging Options

### `--config` / `-d`

Provides runtime overrides for configuration parameters without modifying `config.json`.

**Implementation:**
```python
# __main__.py:22-25, 85
config = cfg_obj.CONFIG_DICT
config_modifiers = args.config
for k, v in config_modifiers.items():
    config[k] = v

# Argument definition
parser.add_argument('-d', '--config', type=json.loads, default={}, 
                    help='dictionary containing configuration options (modifiers) for the rtgym environment')
```

**What it does:**
- Accepts JSON dictionary string
- Merges into `CONFIG_DICT` from `config_objects.py`
- Overrides parameters before environment creation
- Applied only to Worker/Test commands (not Server/Trainer)
- Useful for hyperparameter sweeps and experimentation

**Configuration flow:**
```mermaid
graph LR
    ConfigJSON["config.json<br/>Disk file"]
    ConfigConst["cfg_obj.CONFIG_DICT<br/>Loaded at import"]
    CLIOverride["--config={...}<br/>Command line"]
    FinalConfig["Final config<br/>Passed to GenericGymEnv"]
    
    ConfigJSON -->|"parsed by config_objects.py"| ConfigConst
    ConfigConst -->|"base configuration"| FinalConfig
    CLIOverride -->|"runtime override"| FinalConfig
    FinalConfig -->|"gym_kwargs"| EnvInstance["GenericGymEnv(config=...)"]
```

**Example usage:**
```bash
# Override action history length
python -m tmrl --worker --config='{"act_buf_len": 8}'

# Override multiple parameters
python -m tmrl --test --config='{"window_width": 1920, "window_height": 1080}'

# Override image dimensions
python -m tmrl --worker --config='{"img_width": 128, "img_height": 128}'
```

**Overridable parameters include:**
- Environment interface settings (`rtgym_interface`)
- Image dimensions (`img_width`, `img_height`, `img_grayscale`)
- Action/observation buffers (`act_buf_len`, `img_hist_len`)
- Timing parameters (`time_step_duration`, `start_obs_capture`)
- Reward configuration (`reward_config`)

**Sources:** [tmrl/__main__.py:22-25](), [tmrl/__main__.py:85]()

### `--wandb`

Enables Weights & Biases logging for training runs (used with `--trainer` only).

**Implementation:**
```python
# __main__.py:53-58, 84
if args.wandb:
    trainer.run_with_wandb(entity=cfg.WANDB_ENTITY,
                           project=cfg.WANDB_PROJECT,
                           run_id=cfg.WANDB_RUN_ID)
else:
    trainer.run()

# Argument definition
parser.add_argument('--wandb', dest='wandb', action='store_true',
                    help='(use with --trainer) if you want to log results on Weights and Biases, use this option')
```

**What it does:**
- Calls `trainer.run_with_wandb()` instead of `trainer.run()`
- Logs training metrics to Weights & Biases dashboard
- Uses credentials from `config.json`: `WANDB_ENTITY`, `WANDB_PROJECT`, `WANDB_RUN_ID`
- Tracks losses, rewards, episode lengths, and algorithm-specific metrics
- Enables remote monitoring of training progress

**Configuration sources:**
- `cfg.WANDB_ENTITY` - W&B team/user name
- `cfg.WANDB_PROJECT` - Project name
- `cfg.WANDB_RUN_ID` - Unique run identifier (can be None for auto-generation)

**Usage:**
```bash
python -m tmrl --trainer --wandb
```

**Sources:** [tmrl/__main__.py:53-58](), [tmrl/__main__.py:84]()

### `--use-keyboard`

Modifier flag for `--record-reward` to use keyboard instead of gamepad.

**Implementation:**
```python
# __main__.py:60, 82
record_reward_dist(path_reward=cfg.REWARD_PATH, use_keyboard=args.use_keyboard)

# Argument definition
parser.add_argument('--use-keyboard', dest='use_keyboard', action='store_true',
                    help='modifier for --record-reward')
```

**What it does:**
- Passes `use_keyboard=True` to `record_reward_dist()`
- Changes input method from vgamepad to keyboard
- Only affects `--record-reward` command
- Useful on systems without gamepad support

**Usage:**
```bash
python -m tmrl --record-reward --use-keyboard
```

**Sources:** [tmrl/__main__.py:60](), [tmrl/__main__.py:82]()

### `--install`

Checks TMRL installation and displays TmrlData folder path.

**Implementation:**
```python
# __main__.py:66-68, 74
elif args.install:
    logging.info(f"TMRL folder: {cfg.TMRL_FOLDER}")

# Argument definition
parser.add_argument('--install', action='store_true', help='checks TMRL installation')
```

**What it does:**
- Displays path to TmrlData folder
- Verifies package imports successfully
- Basic installation check

**Usage:**
```bash
python -m tmrl --install
```

**Sources:** [tmrl/__main__.py:66-68](), [tmrl/__main__.py:74]()

## CLI Data Flow

```mermaid
flowchart TB
    subgraph "Entry Point"
        CLI["python -m tmrl<br/>+ command flags"]
        MainPy["__main__.py<br/>main() function"]
    end
    
    subgraph "Configuration Loading"
        ConfigConstants["config_constants.py<br/>cfg.* constants"]
        ConfigObjects["config_objects.py<br/>cfg_obj.* partial objects"]
        ConfigJSON["config.json<br/>TmrlData/config/"]
        ConfigOverride["--config={...}<br/>CLI argument"]
    end
    
    subgraph "Component Instantiation"
        ServerInst["Server()<br/>if --server"]
        TrainerInst["Trainer(training_cls=cfg_obj.TRAINER)<br/>if --trainer"]
        WorkerInst["RolloutWorker(env_cls, actor_module_cls)<br/>if --worker/--test/--benchmark"]
    end
    
    subgraph "Execution Modes"
        ServerLoop["while True: sleep(1.0)<br/>[__main__.py:19-20]()"]
        TrainerRun["trainer.run() or<br/>trainer.run_with_wandb()<br/>[__main__.py:54-58]()"]
        WorkerRun["rw.run()<br/>[__main__.py:37]()"]
        ExpertRun["rw.run(expert=True)<br/>[__main__.py:39]()"]
        TestRun["rw.run_episodes(10000)<br/>[__main__.py:43]()"]
        BenchRun["rw.run_env_benchmark(1000)<br/>[__main__.py:41]()"]
    end
    
    subgraph "Utility Functions"
        CheckEnv["check_env_tm20lidar() or<br/>check_env_tm20full()"]
        RecordReward["record_reward_dist()"]
    end
    
    CLI --> MainPy
    
    ConfigJSON --> ConfigConstants
    ConfigConstants --> ConfigObjects
    ConfigObjects --> MainPy
    ConfigOverride -.->|"overrides"| MainPy
    
    MainPy -->|"args.server"| ServerInst
    MainPy -->|"args.trainer"| TrainerInst
    MainPy -->|"args.worker/test/etc"| WorkerInst
    
    ServerInst --> ServerLoop
    TrainerInst --> TrainerRun
    WorkerInst --> WorkerRun
    WorkerInst --> ExpertRun
    WorkerInst --> TestRun
    WorkerInst --> BenchRun
    
    MainPy -->|"args.check_env"| CheckEnv
    MainPy -->|"args.record_reward"| RecordReward
```

**Sources:** [tmrl/__main__.py:1-89]()

## Typical Usage Patterns

### Single-Machine Training

All components run on one machine (uses localhost):

```bash
# Terminal 1
python -m tmrl --server

# Terminal 2
python -m tmrl --trainer --wandb

# Terminal 3
python -m tmrl --worker
```

### Multi-Machine Distributed Training

Components distributed across machines (requires network configuration):

```bash
# Machine 1 (Server)
python -m tmrl --server

# Machine 2 (Trainer with GPU)
python -m tmrl --trainer --wandb

# Machine 3 (Worker 1)
python -m tmrl --worker

# Machine 4 (Worker 2)
python -m tmrl --worker

# Machine N (Worker N)
python -m tmrl --worker
```

Configuration requirements:
- Set `SERVER_IP` in `config.json` to Server machine's IP
- Ensure `PORT` (default 55555) is accessible
- Set `PASSWORD` for authentication
- Configure `SERVER_IP_FOR_WORKER` and `SERVER_IP_FOR_TRAINER`

### Development Workflow

Typical sequence when working with TrackMania:

```bash
# 1. Verify installation
python -m tmrl --install

# 2. Check environment setup
python -m tmrl --check-environment

# 3. Record custom reward for new track
python -m tmrl --record-reward

# 4. Test pre-trained model
python -m tmrl --test

# 5. Start training
python -m tmrl --server       # Terminal 1
python -m tmrl --trainer      # Terminal 2
python -m tmrl --worker       # Terminal 3
```

### Experimentation with Configuration Overrides

Testing different hyperparameters without editing `config.json`:

```bash
# Test different image resolutions
python -m tmrl --worker --config='{"img_width": 64, "img_height": 64}'
python -m tmrl --worker --config='{"img_width": 128, "img_height": 128}'

# Test different action buffer lengths
python -m tmrl --worker --config='{"act_buf_len": 4}'
python -m tmrl --worker --config='{"act_buf_len": 8}'

# Test different timing configurations
python -m tmrl --worker --config='{"time_step_duration": 0.05}'
```

**Sources:** [tmrl/__main__.py:22-25]()

## Summary Table

| Command | Primary Use | Server Connection | Trains Policy | Updates Weights |
|---------|-------------|-------------------|---------------|-----------------|
| `--server` | Central hub | Hosts server | No | No |
| `--trainer` | Training | Connects to server | Yes | Broadcasts |
| `--worker` | Data collection | Connects to server | No | Downloads |
| `--expert` | Fixed policy collection | Connects to server | No | No |
| `--test` | Evaluation | Standalone | No | No |
| `--benchmark` | Performance testing | Standalone | No | No |
| `--check-environment` | Setup verification | Standalone | No | No |
| `--record-reward` | Reward recording | Standalone | No | No |

**Sources:** [tmrl/__main__.py:16-70]()

---

