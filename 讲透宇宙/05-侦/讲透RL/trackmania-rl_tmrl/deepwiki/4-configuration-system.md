<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 4 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [readme/Install.md](readme/Install.md)
- [readme/get_started.md](readme/get_started.md)
- [readme/install_linux.md](readme/install_linux.md)
- [readme/reference_guide.md](readme/reference_guide.md)
- [setup.py](setup.py)
- [tmrl/config/config_constants.py](tmrl/config/config_constants.py)
- [tmrl/config/config_objects.py](tmrl/config/config_objects.py)
- [tmrl/networking.py](tmrl/networking.py)
- [tmrl/tools/init_package/__init__.py](tmrl/tools/init_package/__init__.py)
- [tmrl/tools/init_package/init_pywin32.py](tmrl/tools/init_package/init_pywin32.py)
- [tmrl/tools/init_package/init_tmrl.py](tmrl/tools/init_package/init_tmrl.py)
- [tmrl/tools/record.py](tmrl/tools/record.py)

</details>



The Configuration System in TMRL provides a flexible, modular approach to configuring the entire training pipeline. It uses a two-layer architecture that separates constant definitions from object instantiation, enabling declarative configuration through a single JSON file while supporting conditional instantiation and runtime overrides.

This page covers the configuration architecture, file structure, and how configuration flows to runtime components. For information about specific configuration parameters and their effects, see [config.json Reference](#4.1). For details on network configuration for distributed deployments, see [Network and Distributed Training Configuration](#4.4).

---

## Architecture Overview

The configuration system consists of two primary layers that transform declarative JSON into runtime Python objects:

```mermaid
flowchart TB
    subgraph "Configuration Sources"
        ConfigJSON["config.json<br/>(TmrlData/config/)"]
        CLIArgs["CLI Arguments<br/>--config={...}"]
        EnvVars["Environment Variables<br/>TMRL_FOLDER"]
    end
    
    subgraph "Layer 1: Constants"
        ConfigConstants["config_constants.py<br/>Load & Parse<br/>Define Constants<br/>Set PRAGMA Flags"]
    end
    
    subgraph "Layer 2: Objects"
        ConfigObjects["config_objects.py<br/>Conditional Instantiation<br/>Partial Objects<br/>Model Selection"]
    end
    
    subgraph "Derived Configuration"
        NetworkConfig["Network Constants<br/>SERVER_IP_FOR_WORKER<br/>SERVER_IP_FOR_TRAINER<br/>PORT, PASSWORD, SECURITY"]
        EnvConfig["Environment Constants<br/>IMG_WIDTH, IMG_HEIGHT<br/>REWARD_PATH<br/>RTGYM_INTERFACE"]
        AlgConfig["Algorithm Constants<br/>ALG_NAME, ALG_CONFIG<br/>Learning Rates<br/>Gamma, Polyak"]
        TrainingConfig["Training Constants<br/>MAX_EPOCHS<br/>BATCH_SIZE<br/>MEMORY_SIZE"]
        PragmaFlags["PRAGMA Flags<br/>PRAGMA_LIDAR<br/>PRAGMA_RNN<br/>PRAGMA_PROGRESS<br/>PRAGMA_GAMEPAD"]
    end
    
    subgraph "Partial Objects"
        ENVCLS["ENV_CLS<br/>partial(GenericGymEnv)"]
        MEMORY["MEMORY<br/>partial(MemoryTMLidar)"]
        AGENT["AGENT<br/>partial(SAC_Agent)"]
        POLICY["POLICY<br/>partial(SquashedGaussianMLPActor)"]
        TRAINER["TRAINER<br/>partial(TorchTrainingOffline)"]
    end
    
    subgraph "Runtime Instantiation"
        Server["Server(port=PORT,<br/>password=PASSWORD,<br/>security=SECURITY)"]
        TrainerObj["Trainer(training_cls=TRAINER,<br/>server_ip=SERVER_IP_FOR_TRAINER)"]
        Worker["RolloutWorker(env_cls=ENV_CLS,<br/>actor_module_cls=POLICY)"]
    end
    
    ConfigJSON -->|"json.load()"| ConfigConstants
    CLIArgs -->|"override at runtime"| ConfigJSON
    EnvVars -->|"Path.home() / TMRL_FOLDER"| ConfigConstants
    
    ConfigConstants -->|"parse"| NetworkConfig
    ConfigConstants -->|"parse"| EnvConfig
    ConfigConstants -->|"parse"| AlgConfig
    ConfigConstants -->|"parse"| TrainingConfig
    ConfigConstants -->|"derive"| PragmaFlags
    
    NetworkConfig -->|"import cfg"| ConfigObjects
    EnvConfig -->|"import cfg"| ConfigObjects
    AlgConfig -->|"import cfg"| ConfigObjects
    TrainingConfig -->|"import cfg"| ConfigObjects
    PragmaFlags -->|"conditional logic"| ConfigObjects
    
    ConfigObjects -->|"creates"| ENVCLS
    ConfigObjects -->|"creates"| MEMORY
    ConfigObjects -->|"creates"| AGENT
    ConfigObjects -->|"creates"| POLICY
    ConfigObjects -->|"creates"| TRAINER
    
    NetworkConfig -.->|"kwargs"| Server
    NetworkConfig -.->|"kwargs"| TrainerObj
    NetworkConfig -.->|"kwargs"| Worker
    ENVCLS -.->|"instantiated"| Worker
    POLICY -.->|"instantiated"| Worker
    MEMORY -.->|"instantiated"| TrainerObj
    AGENT -.->|"instantiated"| TrainerObj
    TRAINER -.->|"instantiated"| TrainerObj
```

**Sources:** [tmrl/config/config_constants.py:1-131](), [tmrl/config/config_objects.py:1-191](), [tmrl/networking.py:19-23]()

---

## Configuration Sources

TMRL configuration originates from three sources, listed in order of precedence:

### Primary Source: config.json

The main configuration file located at `~/TmrlData/config/config.json`. This JSON file contains all configuration parameters organized into sections.

**Sources:** [tmrl/config/config_constants.py:30-32](), [setup.py:72-72]()

### Command-Line Overrides

Configuration parameters can be overridden at runtime using the `--config` flag:

```bash
python -m tmrl --trainer --config='{"CUDA_TRAINING": True, "ALG": {"ALGORITHM": "REDQSAC"}}'
```

The override must be in Python dictionary format. This enables hyperparameter sweeps and experimentation without modifying `config.json`.

**Sources:** [readme/reference_guide.md:167-170]()

### Environment Variables

The `TMRL_FOLDER` environment variable can be set to specify an alternative location for the TmrlData folder (default: `~/TmrlData`).

**Sources:** [tmrl/config/config_constants.py:19-19]()

---

## Configuration File Structure

The TmrlData folder is created during installation and contains all configuration and runtime data:

```mermaid
graph TB
    TmrlData["~/TmrlData/"]
    
    Config["config/<br/>config.json"]
    Checkpoints["checkpoints/<br/>training state"]
    Weights["weights/<br/>policy models"]
    Reward["reward/<br/>reward.pkl"]
    Dataset["dataset/<br/>optional replay data"]
    Resources["resources/<br/>default files"]
    
    TmrlData --> Config
    TmrlData --> Checkpoints
    TmrlData --> Weights
    TmrlData --> Reward
    TmrlData --> Dataset
    TmrlData --> Resources
    
    ConfigJSON["config.json<br/>Main configuration"]
    DefaultConfig["config.json<br/>Backup default"]
    CheckpointFile["RUN_NAME_t.tcpt<br/>Trainer checkpoint"]
    WeightFile["RUN_NAME.tmod<br/>Current policy"]
    WeightHistory["RUN_NAME_N.tmod<br/>Policy history"]
    RewardFile["reward.pkl<br/>Track checkpoints"]
    
    Config --> ConfigJSON
    Resources --> DefaultConfig
    Checkpoints --> CheckpointFile
    Weights --> WeightFile
    Weights --> WeightHistory
    Reward --> RewardFile
```

**Sources:** [setup.py:42-57](), [tmrl/config/config_constants.py:24-28](), [readme/Install.md:88-93]()

| Folder | Purpose | Contents |
|--------|---------|----------|
| `config/` | Configuration files | `config.json` - main configuration |
| `checkpoints/` | Training persistence | `{RUN_NAME}_t.tcpt` - trainer state snapshots |
| `weights/` | Policy storage | `{RUN_NAME}.tmod` - current policy<br/>`{RUN_NAME}_N.tmod` - policy history |
| `reward/` | Reward functions | `reward.pkl` - track checkpoint array |
| `dataset/` | Optional data | Custom replay buffer data |
| `resources/` | Default files | Backup config, pre-trained models, OpenPlanet plugins |

**Sources:** [tmrl/config/config_constants.py:94-104]()

---

## Layer 1: Configuration Constants

The first layer (`config_constants.py`) loads `config.json` and defines constants used throughout the codebase.

### Loading and Validation

```mermaid
flowchart LR
    Start["Load config.json"]
    Parse["json.load(f)"]
    VersionCheck["Check __VERSION__"]
    ParseSections["Parse Sections"]
    DerivePaths["Derive Paths"]
    DerivePragmas["Derive PRAGMAs"]
    DeriveDerived["Derive IPs"]
    
    Start --> Parse
    Parse --> VersionCheck
    VersionCheck --> ParseSections
    ParseSections --> DerivePaths
    DerivePaths --> DerivePragmas
    DerivePragmas --> DeriveDerived
```

**Sources:** [tmrl/config/config_constants.py:30-40]()

The module performs version compatibility checking to ensure the `config.json` file is compatible with the installed TMRL version:

```python
# From config_constants.py:34-40
assert "__VERSION__" in TMRL_CONFIG, "config.json is outdated."
CONFIG_VERSION = TMRL_CONFIG["__VERSION__"]
assert version.parse(CONFIG_VERSION) >= version.parse(__compatibility__), \
    f"config.json version ({CONFIG_VERSION}) must be >= {__compatibility__}."
```

**Sources:** [tmrl/config/config_constants.py:34-40]()

### Configuration Domains

Configuration constants are organized into domains:

#### General Settings

| Constant | Source | Description |
|----------|--------|-------------|
| `RUN_NAME` | `config.json["RUN_NAME"]` | Experiment identifier |
| `BUFFERS_MAXLEN` | `config.json["BUFFERS_MAXLEN"]` | Max local buffer length |
| `RW_MAX_SAMPLES_PER_EPISODE` | `config.json["RW_MAX_SAMPLES_PER_EPISODE"]` | Episode truncation limit |
| `CUDA_TRAINING` | `config.json["CUDA_TRAINING"]` | GPU training flag |
| `CUDA_INFERENCE` | `config.json["CUDA_INFERENCE"]` | GPU inference flag |

**Sources:** [tmrl/config/config_constants.py:44-51]()

#### Network Configuration

| Constant | Source | Description |
|----------|--------|-------------|
| `PORT` | `config.json["PORT"]` | Public server port |
| `PASSWORD` | `config.json["PASSWORD"]` | tlspyo authentication |
| `SECURITY` | `"TLS"` if `config.json["TLS"]` else `None` | Security type |
| `LOCALHOST_WORKER` | `config.json["LOCALHOST_WORKER"]` | Worker on localhost flag |
| `LOCALHOST_TRAINER` | `config.json["LOCALHOST_TRAINER"]` | Trainer on localhost flag |
| `SERVER_IP_FOR_WORKER` | Derived from `LOCALHOST_WORKER` | Worker server IP |
| `SERVER_IP_FOR_TRAINER` | Derived from `LOCALHOST_TRAINER` | Trainer server IP |

**Sources:** [tmrl/config/config_constants.py:55-60](), [tmrl/config/config_constants.py:119-127]()

The server IP addresses are derived based on localhost flags:

```python
# From config_constants.py:59-60
SERVER_IP_FOR_WORKER = PUBLIC_IP_SERVER if not LOCALHOST_WORKER else "127.0.0.1"
SERVER_IP_FOR_TRAINER = PUBLIC_IP_SERVER if not LOCALHOST_TRAINER else "127.0.0.1"
```

**Sources:** [tmrl/config/config_constants.py:59-60]()

#### Environment Configuration

| Constant | Source | Description |
|----------|--------|-------------|
| `RTGYM_INTERFACE` | `config.json["ENV"]["RTGYM_INTERFACE"]` | Environment interface name |
| `WINDOW_WIDTH` | `config.json["ENV"]["WINDOW_WIDTH"]` | Game window width |
| `WINDOW_HEIGHT` | `config.json["ENV"]["WINDOW_HEIGHT"]` | Game window height |
| `IMG_WIDTH` | `config.json["ENV"]["IMG_WIDTH"]` | Observation image width |
| `IMG_HEIGHT` | `config.json["ENV"]["IMG_HEIGHT"]` | Observation image height |
| `GRAYSCALE` | `config.json["ENV"]["IMG_GRAYSCALE"]` | Grayscale conversion flag |
| `IMG_HIST_LEN` | `config.json["ENV"]["IMG_HIST_LEN"]` | Observation history length |
| `ACT_BUF_LEN` | `config.json["ENV"]["RTGYM_CONFIG"]["act_buf_len"]` | Action history length |

**Sources:** [tmrl/config/config_constants.py:64-82]()

#### Algorithm Configuration

```python
# From config_constants.py:21
ALG_CONFIG = cfg.TMRL_CONFIG["ALG"]
ALG_NAME = ALG_CONFIG["ALGORITHM"]
```

The `ALG` section of config.json contains all algorithm-specific hyperparameters, loaded as a dictionary.

**Sources:** [tmrl/config/config_objects.py:21-23]()

#### Training Configuration

| Constant | Source | Description |
|----------|--------|-------------|
| `MEMORY_SIZE` | `config.json["MEMORY_SIZE"]` | Replay buffer capacity |
| `BATCH_SIZE` | `config.json["BATCH_SIZE"]` | Training batch size |
| `MAX_EPOCHS` | `config.json["MAX_EPOCHS"]` | Maximum training epochs |

**Sources:** [readme/reference_guide.md:55-56]()

### PRAGMA Flags

PRAGMA flags are boolean constants derived from configuration that control conditional instantiation:

| PRAGMA | Derivation | Effect |
|--------|------------|--------|
| `PRAGMA_LIDAR` | `RTGYM_INTERFACE.endswith("LIDAR")` | Use LIDAR observations instead of images |
| `PRAGMA_PROGRESS` | `RTGYM_INTERFACE.endswith("LIDARPROGRESS")` | Include track progress in observations |
| `PRAGMA_RNN` | Hardcoded to `False` | Use RNN instead of MLP (not yet supported) |
| `PRAGMA_GAMEPAD` | `config.json["VIRTUAL_GAMEPAD"]` | Use vgamepad instead of keyboard |

**Sources:** [tmrl/config/config_constants.py:48-69]()

These flags determine which implementations are selected in Layer 2:

```python
# From config_constants.py:66-69
PRAGMA_LIDAR = RTGYM_INTERFACE.endswith("LIDAR")
PRAGMA_PROGRESS = RTGYM_INTERFACE.endswith("LIDARPROGRESS")
if PRAGMA_PROGRESS:
    PRAGMA_LIDAR = True
```

**Sources:** [tmrl/config/config_constants.py:66-69]()

---

## Layer 2: Configuration Objects

The second layer (`config_objects.py`) uses constants and PRAGMA flags to conditionally instantiate partial objects. This pattern defers full object instantiation until runtime while capturing configuration at import time.

### Partial Object Pattern

```mermaid
flowchart TB
    subgraph "Import Time"
        ImportCfg["import config_constants as cfg"]
        ReadPragmas["Read PRAGMA Flags"]
        ConditionalLogic["Conditional Logic<br/>if PRAGMA_LIDAR:<br/>  elif PRAGMA_RNN:<br/>  else:"]
        CreatePartials["Create Partial Objects<br/>partial(Class, **kwargs)"]
    end
    
    subgraph "Runtime"
        ImportObjs["import config_objects as cfg_obj"]
        InstantiateEnv["env = cfg_obj.ENV_CLS()"]
        InstantiateMem["memory = cfg_obj.MEMORY()"]
        InstantiateAgent["agent = cfg_obj.AGENT(obs_space, act_space)"]
        InstantiatePolicy["policy = cfg_obj.POLICY(obs_space, act_space)"]
    end
    
    ImportCfg --> ReadPragmas
    ReadPragmas --> ConditionalLogic
    ConditionalLogic --> CreatePartials
    
    CreatePartials --> ImportObjs
    ImportObjs --> InstantiateEnv
    ImportObjs --> InstantiateMem
    ImportObjs --> InstantiateAgent
    ImportObjs --> InstantiatePolicy
```

**Sources:** [tmrl/config/config_objects.py:1-191]()

The `functools.partial` function creates callable objects with pre-filled arguments:

```python
# Example from config_objects.py
ENV_CLS = partial(GenericGymEnv, id=cfg.RTGYM_VERSION, gym_kwargs={"config": CONFIG_DICT})
```

When `ENV_CLS()` is called later, it instantiates `GenericGymEnv` with the pre-configured parameters.

**Sources:** [tmrl/config/config_objects.py:153-153]()

### Model Selection Logic

```mermaid
flowchart TD
    Start["Select Model Architecture"]
    
    CheckLidar{"PRAGMA_LIDAR?"}
    CheckRNN{"PRAGMA_RNN?"}
    CheckGrayscale{"GRAYSCALE?"}
    CheckAlg{"ALG_NAME?"}
    
    MLPActor["TRAIN_MODEL = MLPActorCritic<br/>POLICY = SquashedGaussianMLPActor"]
    REDQMLPActor["TRAIN_MODEL = REDQMLPActorCritic<br/>POLICY = SquashedGaussianMLPActor"]
    RNNActor["TRAIN_MODEL = RNNActorCritic<br/>POLICY = SquashedGaussianRNNActor"]
    CNNActor["TRAIN_MODEL = VanillaCNNActorCritic<br/>POLICY = SquashedGaussianVanillaCNNActor"]
    ColorCNNActor["TRAIN_MODEL = VanillaColorCNNActorCritic<br/>POLICY = SquashedGaussianVanillaColorCNNActor"]
    
    Start --> CheckLidar
    CheckLidar -->|True| CheckRNN
    CheckLidar -->|False| CheckGrayscale
    
    CheckRNN -->|True| RNNActor
    CheckRNN -->|False| CheckAlg
    
    CheckAlg -->|SAC| MLPActor
    CheckAlg -->|REDQSAC| REDQMLPActor
    
    CheckGrayscale -->|True| CNNActor
    CheckGrayscale -->|False| ColorCNNActor
```

**Sources:** [tmrl/config/config_objects.py:28-40]()

The actual implementation:

```python
# From config_objects.py:28-40
if cfg.PRAGMA_LIDAR:
    if cfg.PRAGMA_RNN:
        assert ALG_NAME == "SAC", f"{ALG_NAME} is not implemented here."
        TRAIN_MODEL = RNNActorCritic
        POLICY = SquashedGaussianRNNActor
    else:
        TRAIN_MODEL = MLPActorCritic if ALG_NAME == "SAC" else REDQMLPActorCritic
        POLICY = SquashedGaussianMLPActor
else:
    assert not cfg.PRAGMA_RNN, "RNNs not supported yet"
    assert ALG_NAME == "SAC", f"{ALG_NAME} is not implemented here."
    TRAIN_MODEL = VanillaCNNActorCritic if cfg.GRAYSCALE else VanillaColorCNNActorCritic
    POLICY = SquashedGaussianVanillaCNNActor if cfg.GRAYSCALE else SquashedGaussianVanillaColorCNNActor
```

**Sources:** [tmrl/config/config_objects.py:28-40]()

### Environment Interface Selection

```python
# From config_objects.py:42-52
if cfg.PRAGMA_LIDAR:
    if cfg.PRAGMA_PROGRESS:
        INT = partial(TM2020InterfaceLidarProgress, img_hist_len=cfg.IMG_HIST_LEN, gamepad=cfg.PRAGMA_GAMEPAD)
    else:
        INT = partial(TM2020InterfaceLidar, img_hist_len=cfg.IMG_HIST_LEN, gamepad=cfg.PRAGMA_GAMEPAD)
else:
    INT = partial(TM2020Interface,
                  img_hist_len=cfg.IMG_HIST_LEN,
                  gamepad=cfg.PRAGMA_GAMEPAD,
                  grayscale=cfg.GRAYSCALE,
                  resize_to=(cfg.IMG_WIDTH, cfg.IMG_HEIGHT))
```

**Sources:** [tmrl/config/config_objects.py:42-52]()

### Memory Class Selection

```python
# From config_objects.py:82-91
if cfg.PRAGMA_LIDAR:
    if cfg.PRAGMA_RNN:
        assert False, "not implemented"
    else:
        if cfg.PRAGMA_PROGRESS:
            MEM = MemoryTMLidarProgress
        else:
            MEM = MemoryTMLidar
else:
    MEM = MemoryTMFull
```

**Sources:** [tmrl/config/config_objects.py:82-91]()

### Sample Compressor Selection

```python
# From config_objects.py:61-67
if cfg.PRAGMA_LIDAR:
    if cfg.PRAGMA_PROGRESS:
        SAMPLE_COMPRESSOR = get_local_buffer_sample_lidar_progress
    else:
        SAMPLE_COMPRESSOR = get_local_buffer_sample_lidar
else:
    SAMPLE_COMPRESSOR = get_local_buffer_sample_tm20_imgs
```

**Sources:** [tmrl/config/config_objects.py:61-67]()

### Algorithm Agent Selection

```python
# From config_objects.py:104-140
if ALG_NAME == "SAC":
    AGENT = partial(
        SAC_Agent,
        device='cuda' if cfg.CUDA_TRAINING else 'cpu',
        model_cls=TRAIN_MODEL,
        lr_actor=ALG_CONFIG["LR_ACTOR"],
        lr_critic=ALG_CONFIG["LR_CRITIC"],
        # ... more parameters
    )
else:  # REDQSAC
    AGENT = partial(
        REDQ_Agent,
        device='cuda' if cfg.CUDA_TRAINING else 'cpu',
        model_cls=TRAIN_MODEL,
        # ... REDQ-specific parameters
        n=ALG_CONFIG["REDQ_N"],
        m=ALG_CONFIG["REDQ_M"],
        q_updates_per_policy_update=ALG_CONFIG["REDQ_Q_UPDATES_PER_POLICY_UPDATE"]
    )
```

**Sources:** [tmrl/config/config_objects.py:104-140]()

### Created Partial Objects

The following partial objects are exported from `config_objects.py`:

| Object | Type | Purpose |
|--------|------|---------|
| `ENV_CLS` | `partial(GenericGymEnv)` | Environment factory |
| `MEMORY` | `partial(MemoryTM*)` | Replay buffer factory |
| `AGENT` | `partial(SAC_Agent or REDQ_Agent)` | Training agent factory |
| `POLICY` | `partial(SquashedGaussian*Actor)` | Policy network factory |
| `TRAINER` | `partial(TorchTrainingOffline)` | Training loop factory |
| `SAMPLE_COMPRESSOR` | function | Sample compression function |
| `OBS_PREPROCESSOR` | function | Observation preprocessing function |

**Sources:** [tmrl/config/config_objects.py:1-191]()

---

## Configuration Usage in Runtime Components

### Server Component

```python
# From networking.py:106-144
class Server:
    def __init__(self,
                 port=cfg.PORT,
                 password=cfg.PASSWORD,
                 local_port=cfg.LOCAL_PORT_SERVER,
                 header_size=cfg.HEADER_SIZE,
                 security=cfg.SECURITY,
                 keys_dir=cfg.CREDENTIALS_DIRECTORY,
                 max_workers=cfg.NB_WORKERS):
        self.__relay = Relay(port=port,
                             password=password,
                             accepted_groups={
                                 'trainers': {'max_count': 1, 'max_consumables': None},
                                 'workers': {'max_count': max_workers, 'max_consumables': None}},
                             local_com_port=local_port,
                             header_size=header_size,
                             security=security,
                             keys_dir=keys_dir)
```

**Sources:** [tmrl/networking.py:106-144]()

### Trainer Component

```python
# From networking.py:332-389
class Trainer:
    def __init__(self,
                 training_cls=cfg_obj.TRAINER,  # From config_objects
                 server_ip=cfg.SERVER_IP_FOR_TRAINER,  # From config_constants
                 server_port=cfg.PORT,
                 password=cfg.PASSWORD,
                 # ... more cfg parameters
                 checkpoint_path=cfg.CHECKPOINT_PATH):
        self.interface = TrainerInterface(server_ip=server_ip,
                                          server_port=server_port,
                                          password=password,
                                          # ...
                                          )
```

**Sources:** [tmrl/networking.py:332-389]()

### RolloutWorker Component

```python
# From networking.py:434-492
class RolloutWorker:
    def __init__(self,
            env_cls,  # Typically cfg_obj.ENV_CLS
            actor_module_cls,  # Typically cfg_obj.POLICY
            sample_compressor: callable = None,  # Typically cfg_obj.SAMPLE_COMPRESSOR
            device="cpu",
            max_samples_per_episode=np.inf,
            model_path=cfg.MODEL_PATH_WORKER,  # From config_constants
            obs_preprocessor: callable = None,  # Typically cfg_obj.OBS_PREPROCESSOR
            # ...
            server_ip=None,
            server_port=cfg.PORT,
            password=cfg.PASSWORD):
```

**Sources:** [tmrl/networking.py:434-492]()

---

## Configuration Flow Diagram

This diagram shows the complete flow from configuration sources to runtime components:

```mermaid
flowchart TB
    subgraph "Sources"
        ConfigFile["config.json<br/>~/TmrlData/config/"]
        CLI["Command Line<br/>--config={...}"]
        Env["Environment<br/>TMRL_FOLDER"]
    end
    
    subgraph "Layer 1: config_constants.py"
        LoadJSON["json.load(CONFIG_FILE)"]
        VersionCheck["Version Compatibility Check"]
        ParseGeneral["RUN_NAME<br/>BUFFERS_MAXLEN<br/>CUDA_TRAINING<br/>CUDA_INFERENCE"]
        ParseNetwork["PORT, PASSWORD<br/>LOCALHOST_WORKER<br/>LOCALHOST_TRAINER<br/>PUBLIC_IP_SERVER"]
        ParseEnv["RTGYM_INTERFACE<br/>IMG_WIDTH, IMG_HEIGHT<br/>REWARD_PATH"]
        ParseAlg["ALG_CONFIG dict"]
        ParseTrain["MAX_EPOCHS<br/>BATCH_SIZE<br/>MEMORY_SIZE"]
        DerivePragmas["PRAGMA_LIDAR<br/>PRAGMA_RNN<br/>PRAGMA_PROGRESS<br/>PRAGMA_GAMEPAD"]
        DeriveIPs["SERVER_IP_FOR_WORKER<br/>SERVER_IP_FOR_TRAINER"]
        DerivePaths["MODEL_PATH_WORKER<br/>CHECKPOINT_PATH<br/>REWARD_PATH"]
    end
    
    subgraph "Layer 2: config_objects.py"
        ImportConstants["import config_constants as cfg"]
        SelectModel["Model Selection Logic<br/>based on PRAGMAs"]
        SelectInterface["Interface Selection Logic"]
        SelectMemory["Memory Selection Logic"]
        SelectCompressor["Compressor Selection Logic"]
        SelectAgent["Agent Selection Logic<br/>based on ALG_NAME"]
        CreateENVCLS["ENV_CLS = partial(GenericGymEnv)"]
        CreateMEMORY["MEMORY = partial(MemoryTM*)"]
        CreateAGENT["AGENT = partial(SAC_Agent/REDQ_Agent)"]
        CreatePOLICY["POLICY = partial(SquashedGaussian*Actor)"]
        CreateTRAINER["TRAINER = partial(TorchTrainingOffline)"]
    end
    
    subgraph "Runtime: networking.py"
        ImportObjects["import config_objects as cfg_obj"]
        ServerInit["Server(port=cfg.PORT,<br/>password=cfg.PASSWORD)"]
        TrainerInit["Trainer(training_cls=cfg_obj.TRAINER,<br/>server_ip=cfg.SERVER_IP_FOR_TRAINER)"]
        WorkerInit["RolloutWorker(env_cls=cfg_obj.ENV_CLS,<br/>actor_module_cls=cfg_obj.POLICY)"]
    end
    
    subgraph "Execution"
        InstantiateEnv["env = self.env_cls()"]
        InstantiateAgent["agent = training_cls()"]
        InstantiatePolicy["actor = actor_module_cls()"]
    end
    
    ConfigFile --> LoadJSON
    CLI -.->|"override"| LoadJSON
    Env --> DerivePaths
    
    LoadJSON --> VersionCheck
    VersionCheck --> ParseGeneral
    VersionCheck --> ParseNetwork
    VersionCheck --> ParseEnv
    VersionCheck --> ParseAlg
    VersionCheck --> ParseTrain
    
    ParseEnv --> DerivePragmas
    ParseNetwork --> DeriveIPs
    ParseGeneral --> DerivePaths
    
    DerivePragmas --> ImportConstants
    DeriveIPs --> ImportConstants
    ParseNetwork --> ImportConstants
    ParseAlg --> ImportConstants
    
    ImportConstants --> SelectModel
    ImportConstants --> SelectInterface
    ImportConstants --> SelectMemory
    ImportConstants --> SelectCompressor
    ImportConstants --> SelectAgent
    
    SelectModel --> CreatePOLICY
    SelectInterface --> CreateENVCLS
    SelectMemory --> CreateMEMORY
    SelectAgent --> CreateAGENT
    CreatePOLICY --> CreateTRAINER
    CreateMEMORY --> CreateTRAINER
    CreateAGENT --> CreateTRAINER
    
    CreateENVCLS --> ImportObjects
    CreateMEMORY --> ImportObjects
    CreateAGENT --> ImportObjects
    CreatePOLICY --> ImportObjects
    CreateTRAINER --> ImportObjects
    
    ImportObjects --> ServerInit
    ImportObjects --> TrainerInit
    ImportObjects --> WorkerInit
    
    WorkerInit --> InstantiateEnv
    WorkerInit --> InstantiatePolicy
    TrainerInit --> InstantiateAgent
```

**Sources:** [tmrl/config/config_constants.py:1-131](), [tmrl/config/config_objects.py:1-191](), [tmrl/networking.py:19-23](), [tmrl/networking.py:106-144](), [tmrl/networking.py:332-389](), [tmrl/networking.py:434-492]()

---

## Initialization and Installation

### TmrlData Folder Creation

During installation, the `setup.py` script creates the TmrlData folder structure:

```python
# From setup.py:42-76
HOME_FOLDER = Path.home()
TMRL_FOLDER = HOME_FOLDER / "TmrlData"

if not TMRL_FOLDER.exists():
    CHECKPOINTS_FOLDER = TMRL_FOLDER / "checkpoints"
    DATASET_FOLDER = TMRL_FOLDER / "dataset"
    REWARD_FOLDER = TMRL_FOLDER / "reward"
    WEIGHTS_FOLDER = TMRL_FOLDER / "weights"
    CONFIG_FOLDER = TMRL_FOLDER / "config"
    
    # Create folders
    CHECKPOINTS_FOLDER.mkdir(parents=True, exist_ok=True)
    # ... create other folders
    
    # Download resources.zip
    url_retrieve(RESOURCES_URL, RESOURCES_TARGET)
    
    # Extract and copy files
    copy2(RESOURCES_FOLDER / "config.json", CONFIG_FOLDER)
    copy2(RESOURCES_FOLDER / "reward.pkl", REWARD_FOLDER)
    copy2(RESOURCES_FOLDER / "SAC_4_LIDAR_pretrained.tmod", WEIGHTS_FOLDER)
    copy2(RESOURCES_FOLDER / "SAC_4_imgs_pretrained.tmod", WEIGHTS_FOLDER)
```

**Sources:** [setup.py:42-76](), [tmrl/tools/init_package/init_tmrl.py:17-115]()

### Runtime Folder Check

At module import time, `config_constants.py` verifies the folder exists:

```python
# From config_constants.py:19-22
TMRL_FOLDER = Path.home() / "TmrlData"

if not TMRL_FOLDER.exists():
    raise RuntimeError(f"Missing folder: {TMRL_FOLDER}")
```

**Sources:** [tmrl/config/config_constants.py:19-22]()

---

## Runtime Configuration Overrides

The CLI supports runtime overrides using the `--config` flag, enabling experimentation without modifying `config.json`:

```bash
# Override CUDA settings
python -m tmrl --trainer --config='{"CUDA_TRAINING": True}'

# Switch algorithm
python -m tmrl --trainer --config='{"ALG": {"ALGORITHM": "REDQSAC"}}'

# Change network settings
python -m tmrl --worker --config='{"LOCALHOST_WORKER": False, "PUBLIC_IP_SERVER": "192.168.1.100"}'
```

The override syntax requires Python dictionary format (not JSON), so use `True`/`False` instead of `true`/`false`.

**Sources:** [readme/reference_guide.md:167-170]()

---

## Configuration Best Practices

### Experiment Naming

Always set a unique `RUN_NAME` when starting new experiments. This name is used for:
- Checkpoint files: `{RUN_NAME}_t.tcpt`
- Weight files: `{RUN_NAME}.tmod`
- Weight history: `{RUN_NAME}_{N}.tmod`

**Sources:** [tmrl/config/config_constants.py:44-44](), [tmrl/config/config_constants.py:99-102]()

### Distributed Deployment

For distributed setups:
1. Set `LOCALHOST_WORKER: false` on remote workers
2. Set `LOCALHOST_TRAINER: false` on remote trainers
3. Set `PUBLIC_IP_SERVER` to the server's public IP
4. Ensure `PORT` is forwarded on the server machine
5. Use `PASSWORD` for authentication
6. Enable `TLS: true` for public networks

**Sources:** [readme/Install.md:99-105](), [tmrl/config/config_constants.py:55-60]()

### Configuration Backup

The `resources/` folder contains a default `config.json`. If your configuration becomes corrupted, copy this file to `config/config.json` to restore defaults.

**Sources:** [readme/Install.md:107-108]()

---

## Summary

The TMRL configuration system provides:

1. **Declarative Configuration**: Single `config.json` file controls all parameters
2. **Two-Layer Architecture**: Separation of constants (`config_constants.py`) from object creation (`config_objects.py`)
3. **Conditional Instantiation**: PRAGMA flags enable model/interface selection without code changes
4. **Deferred Instantiation**: Partial objects capture configuration at import time, instantiate at runtime
5. **Runtime Overrides**: `--config` flag enables experimentation without file modification
6. **Modular Domains**: Network, Environment, Algorithm, Training configurations are independent
7. **Version Compatibility**: Automatic checking ensures config.json matches TMRL version

This architecture enables the same codebase to support multiple environments (LIDAR vs images), algorithms (SAC vs REDQ-SAC), and deployment patterns (localhost vs distributed) through configuration alone.

**Sources:** [tmrl/config/config_constants.py:1-131](), [tmrl/config/config_objects.py:1-191]()

---

