<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 6 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/gridworld.jpg](docs/images/gridworld.jpg)
- [docs/images/pong.png](docs/images/pong.png)
- [examples/atari/README.md](examples/atari/README.md)
- [examples/atari/atari_ppo.yaml](examples/atari/atari_ppo.yaml)
- [examples/atari/train_ppo.py](examples/atari/train_ppo.py)
- [examples/nlp/README.md](examples/nlp/README.md)
- [examples/nlp/ds_config.json](examples/nlp/ds_config.json)
- [examples/nlp/eval_ds_config.json](examples/nlp/eval_ds_config.json)
- [examples/nlp/nlp_ppo.yaml](examples/nlp/nlp_ppo.yaml)
- [examples/nlp/nlp_ppo_ds.yaml](examples/nlp/nlp_ppo_ds.yaml)
- [examples/nlp/train_ppo.py](examples/nlp/train_ppo.py)
- [openrl/configs/config.py](openrl/configs/config.py)
- [openrl/envs/wrappers/monitor.py](openrl/envs/wrappers/monitor.py)

</details>



## Purpose and Scope

The OpenRL Configuration System provides a centralized mechanism for configuring all aspects of the reinforcement learning training pipeline. It allows users to customize environment settings, neural network architectures, algorithm hyperparameters, logging behavior, and more. This system enables reproducible experiments and flexible configuration through both command-line arguments and structured YAML files.

## Configuration System Architecture

The configuration system is built on top of Python's `ArgumentParser` with extensions for YAML file support. It follows a hierarchical approach where command-line arguments can override values specified in YAML files, which in turn override default values.

### Configuration Flow

```mermaid
graph TD
    A["create_config_parser()"] --> B["ArgumentParser"]
    B --> C["Command Line Args"]
    B --> D["YAML Config File"]
    E["User Code"] --> F["Parse Arguments\ncfg_parser.parse_args()"]
    F --> G["Configuration Object (cfg)"]
    G --> H["Environment Creation\nmake(..., cfg=cfg)"]
    G --> I["Network Creation\nNet(..., cfg=cfg)"]
    G --> J["Agent Creation\nAgent(...)"]
    G --> K["Training Parameters"]
```

Sources:
- [openrl/configs/config.py:24-1263]()
- [examples/nlp/train_ppo.py:13-20]()
- [examples/atari/train_ppo.py:45-46]()

## Configuration Parser

The core component of the configuration system is the `create_config_parser()` function in `openrl/configs/config.py`, which creates a comprehensive `ArgumentParser` with all available configuration options.

```mermaid
graph TD
    A["create_config_parser()"] --> B["ArgumentParser"]
    B --> C["Add Basic Settings\nseed, experiment_name"]
    B --> D["Environment Settings\nenv_name, num_agents"]
    B --> E["Network Settings\nhidden_size, layer_N"]
    B --> F["Algorithm Settings\nlr, gamma, clip_param"]
    B --> G["Evaluation Settings\nuse_eval, eval_interval"]
    B --> H["Advanced Settings\nself_play, distributed_type"]
    I["Initialization"] --> J["cfg_parser = create_config_parser()"]
    J --> K["cfg = cfg_parser.parse_args()"]
    K --> L["Use cfg in code"]
```

Sources:
- [openrl/configs/config.py:24-33]()
- [openrl/configs/config.py:31-32]() - YAML config support

The configuration options are organized into logical categories:

| Category | Examples | Description |
|----------|----------|-------------|
| Basic Settings | `seed`, `experiment_name` | Core experiment control parameters |
| Environment Settings | `env_name`, `num_agents` | Environment configuration |
| Network Architecture | `hidden_size`, `layer_N`, `activation_id` | Neural network structure |
| Algorithm Settings | `lr`, `gamma`, `clip_param` | Algorithm hyperparameters |
| Evaluation Settings | `use_eval`, `eval_interval` | Evaluation behavior |
| Advanced Settings | `self_play`, `distributed_type` | Special features |

Sources:
- [openrl/configs/config.py:32-425]() - Basic and environment settings
- [openrl/configs/config.py:460-637]() - Network architecture settings
- [openrl/configs/config.py:638-782]() - Algorithm settings
- [openrl/configs/config.py:822-862]() - Evaluation settings

## YAML Configuration Files

OpenRL supports configuration through YAML files, which provide a structured and readable format for defining complex configurations.

### Example: Atari PPO Configuration

```yaml
seed: 0
lr: 2.5e-4
critic_lr: 2.5e-4
episode_length: 128
gamma: 0.99
ppo_epoch: 3
gain: 0.01
use_linear_lr_decay: true
use_share_model: true
entropy_coef: 0.01
hidden_size: 512
num_mini_batch: 8
clip_param: 0.2
value_loss_coef: 0.5
max_grad_norm: 10
```

Sources:
- [examples/atari/atari_ppo.yaml:1-17]()

### Example: NLP Task Configuration

```yaml
seed: 0
lr: 1e-7
critic_lr: 1e-7
model_path: rajkumarrrk/gpt2-fine-tuned-on-daily-dialog
env:
  args: {
    'tokenizer_path': 'gpt2',
    'data_path': 'daily_dialog',
  }
vec_info_class:
  id: "NLPVecInfo"
reward_class: 
  id: "NLPReward"
  args: {
    "ref_model": "rajkumarrrk/gpt2-fine-tuned-on-daily-dialog",
    "intent_model": "rajkumarrrk/roberta-daily-dialog-intent-classifier",
  }
```

Sources:
- [examples/nlp/nlp_ppo.yaml:1-28]()

## Using Configurations in Code

The configuration is used throughout OpenRL to initialize components and control training:

```mermaid
graph TD
    A["Program Entry Point"] --> B["Configuration Loading"]
    B -->|"create_config_parser()"| C["Parse Arguments"]
    C -->|"cfg = cfg_parser.parse_args()"| D["Configuration Object"]
    D --> E["Environment Creation\nmake('env_name', cfg=cfg)"]
    D --> F["Network Creation\nNet(env, cfg=cfg)"]
    D --> G["Agent Creation\nAgent(net, ...)"]
    G --> H["Training Loop\nagent.train(total_time_steps=cfg.num_env_steps)"]
    D --> I{"Use Configuration Values"}
    I --> J["Algorithm parameters\n(lr, gamma, etc.)"]
    I --> K["Network parameters\n(hidden_size, etc.)"]
    I --> L["Training parameters\n(episode_length, etc.)"]
```

Sources:
- [examples/nlp/train_ppo.py:13-38]()
- [examples/atari/train_ppo.py:45-64]()

Example code showing configuration usage:

```python
# Create configuration parser
cfg_parser = create_config_parser()

# Parse configuration from YAML file
cfg = cfg_parser.parse_args(["--config", "atari_ppo.yaml"])

# Use configuration to create environment
env = make("ALE/Pong-v5", env_num=16, cfg=cfg, asynchronous=True)

# Create neural network with configuration
net = Net(env, cfg=cfg, device="cuda")

# Create and train agent
agent = Agent(net, use_wandb=True)
agent.train(total_time_steps=5000000)
```

Sources:
- [examples/atari/train_ppo.py:45-64]()

## Key Configuration Categories

### Basic Configuration

Core parameters for experiment control:

```python
parser.add_argument("--seed", type=int, default=0, help="Random seed.")
parser.add_argument("--experiment_name", type=str, default="", 
                   help="an identifier to distinguish different experiment.")
parser.add_argument("--run_dir", type=str, default=None, 
                   help="root dir to save curves, logs and models.")
```

Sources:
- [openrl/configs/config.py:32-344]()

### Environment Configuration

Parameters for customizing environments:

```python
parser.add_argument("--env_name", type=str, default="StarCraft2", 
                   help="specify the name of environment")
parser.add_argument("--scenario_name", type=str, default="default", 
                   help="specify the name of scenario")
parser.add_argument("--num_agents", type=int, default=1, help="number of players")
parser.add_argument("--n_rollout_threads", type=int, default=32, 
                   help="Number of parallel envs for training rollout")
```

Sources:
- [openrl/configs/config.py:423-442]()
- [examples/nlp/nlp_ppo.yaml:15-20]() - Environment arguments example

### Network Architecture Configuration

Parameters controlling neural network design:

```python
parser.add_argument("--hidden_size", type=int, default=64, 
                   help="Dimension of hidden layers for actor/critic networks")
parser.add_argument("--layer_N", type=int, default=1, 
                   help="Number of layers for actor/critic networks")
parser.add_argument("--activation_id", type=int, default=1, 
                   help="choose 0 to use tanh, 1 to use relu, 2 to use leaky relu, 3 to use selu")
parser.add_argument("--use_recurrent_policy", type=bool, default=False, 
                   help="use a recurrent policy")
```

Sources:
- [openrl/configs/config.py:460-637]()
- [examples/atari/atari_ppo.yaml:11-13]() - Network configuration example

### Algorithm Configuration

Algorithm-specific parameters:

```python
parser.add_argument("--algorithm_name", type=str, default="ppo", 
                   help="The algorithm name.")
parser.add_argument("--lr", type=float, default=5e-4, 
                   help="learning rate (default: 5e-4)")
parser.add_argument("--gamma", type=float, default=0.99, 
                   help="discount factor for rewards (default: 0.99)")
parser.add_argument("--clip_param", type=float, default=0.2, 
                   help="ppo clip parameter (default: 0.2)")
parser.add_argument("--ppo_epoch", type=int, default=10, 
                   help="number of ppo epochs (default: 15)")
```

Sources:
- [openrl/configs/config.py:638-782]()
- [examples/atari/atari_ppo.yaml:2-15]() - Algorithm parameters

### Evaluation and Logging

Parameters for evaluation and logging:

```python
parser.add_argument("--use_eval", action="store_true", default=False, 
                   help="start evaluation alongside with training")
parser.add_argument("--eval_interval", type=int, default=25, 
                   help="time duration between contiunous twice evaluation progress.")
parser.add_argument("--log_interval", type=int, default=5, 
                   help="time duration between contiunous twice log printing.")
parser.add_argument("--wandb_entity", type=str, default=None, 
                   help="entity for collecting training data.")
```

Sources:
- [openrl/configs/config.py:822-862]()
- [examples/atari/atari_ppo.yaml:17-25]() - Logging configuration

## Advanced Configuration Features

### Deep Learning Framework Integration

OpenRL supports integration with advanced deep learning frameworks like DeepSpeed:

```python
# Parse configuration with DeepSpeed support
cfg_parser = create_config_parser()
try:
    import deepspeed
    cfg_parser = deepspeed.add_config_arguments(cfg_parser)
except:
    print("choose not to use deepspeed in the nlp task")
cfg = cfg_parser.parse_args()
```

YAML configuration for DeepSpeed:

```yaml
use_deepspeed: true
use_fp16: false
use_offload: false
deepspeed_config: ds_config.json
```

Sources:
- [examples/nlp/train_ppo.py:13-20]() - DeepSpeed configuration parsing
- [examples/nlp/nlp_ppo_ds.yaml:15-18]() - DeepSpeed YAML configuration
- [examples/nlp/ds_config.json:1-9]() - DeepSpeed configuration file

### Self-Play Configuration

Configuration options for self-play training:

```python
parser.add_argument("--self_play", action="store_true", default=False, 
                   help="whether to use selfplay")
parser.add_argument("--selfplay_algo", type=str, default="WeightExistEnemy", 
                   help="choose selfplay algorithm")
parser.add_argument("--max_enemy_num", type=int, default=-1, 
                   help="upper bound of enemy model's number exclusive of existing enemies")
```

Sources:
- [openrl/configs/config.py:163-204]() - Self-play configuration

### Distributed Training Configuration

Parameters for distributed training:

```python
parser.add_argument("--distributed_type", type=str, default="sync", 
                   help="distributed type to use actors.", choices=["sync", "async"])
parser.add_argument("--program_type", type=str, default="local", 
                   help="running type of current program.", 
                   choices=["local", "whole", "actor", "learner", "server", 
                           "server_learner", "local_evaluator", "remote_evaluator"])
parser.add_argument("--actor_num", type=int, default=1, help="number of actors")
```

Sources:
- [openrl/configs/config.py:239-307]() - Distributed training configuration

## Command Line Usage

### Basic Command Line Usage

Running with default configuration:

```bash
python train_ppo.py
```

Specifying parameters directly via command line:

```bash
python train_ppo.py --seed 42 --lr 0.0003 --hidden_size 256
```

Using a configuration file:

```bash
python train_ppo.py --config atari_ppo.yaml
```

Overriding configuration file values:

```bash
python train_ppo.py --config atari_ppo.yaml --seed 42 --lr 0.0003
```

Sources:
- [examples/atari/README.md:22-26]()
- [examples/nlp/README.md:3-7]()

### DeepSpeed Usage

For NLP tasks with DeepSpeed:

```bash
deepspeed train_ppo.py --config nlp_ppo_ds.yaml
```

Sources:
- [examples/nlp/README.md:9-13]()

## Best Practices

1. **Create Environment-Specific Configurations**: Create separate YAML files for different environments or tasks

2. **Parameter Hierarchies**: Use a base YAML for common parameters and override specific values with command-line arguments

3. **Documentation**: Add comments to YAML files to document important parameter choices

4. **Version Control**: Store configuration files in version control alongside code

5. **Experiment Tracking**: Use the `experiment_name` parameter to distinguish different runs and `wandb_entity` for tracking experiments

6. **Debug Configuration**: To debug configuration issues, print out the parsed configuration object

---

