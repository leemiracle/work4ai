<!-- source: DeepWiki mcp.deepwiki.com · repo Ronchy2000/Multi-agent-RL · page 3 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/main/main_evaluate.py](MATD3_Continous/main/main_evaluate.py)
- [MATD3_Continous/main/main_parameters.py](MATD3_Continous/main/main_parameters.py)
- [MATD3_Continous/main/main_train.py](MATD3_Continous/main/main_train.py)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page describes the common training and evaluation patterns shared across all four MARL algorithm implementations: MADDPG, MATD3, HAPPO, and MAPPO. It covers the entry-point scripts, parameter configuration, the `get_env` / `RUNNER` abstractions, model saving, and reward logging conventions that are consistent across modules.

For details specific to a single algorithm's architecture, see pages [2.1](#2.1) (MADDPG), [2.2](#2.2) (MATD3), [2.3](#2.3) (HAPPO), and [2.4](#2.4) (MAPPO). For model checkpoint file formats and loading logic, see [6.3](#6.3). For environment internals, see [5.2](#5.2).

---

## Common Workflow

Every MARL module in this repository follows the same high-level training and evaluation workflow. The steps below apply whether you are running MADDPG, MATD3, HAPPO, or MAPPO.

**Training workflow:**

1. Edit `main_parameters.py` to configure hyperparameters.
2. Run `main_train.py`, which calls `get_env()`, constructs the agent, wraps both in a `RUNNER`, and calls `runner.train()`.
3. At the end of training, the script calls `agent.save_model(timestamp=True)` and optionally writes a training log.

**Evaluation workflow:**

1. Set `load_timestamp` in `main_evaluate.py` to the directory name of the saved checkpoint.
2. Run `main_evaluate.py`, which calls `agent.load_model()` and then `runner.evaluate()`.

---

**Training Pipeline — Code Entities**

```mermaid
flowchart TD
    A["main_parameters.py\nmain_parameters()"] --> B["main_train.py\nget_env()"]
    B --> C["env + dim_info + action_bound"]
    C --> D["Agent constructor\n(MATD3 / MADDPG / HAPPO / MAPPO)"]
    D --> E["RUNNER(agent, env, args, device, mode='train')"]
    E --> F["runner.train()"]
    F --> G["agent.save_model(timestamp=True)"]
    F --> H["TrainingLogger.save_training_log()"]
```

Sources: [MATD3_Continous/main/main_train.py:1-114](), [MADDPG_Continous/README_EN.md:152-184]()

---

## Entry Points Per Algorithm

Each algorithm module has three primary entry-point scripts at its root (or in its `main/` subdirectory):

| Script | MADDPG path | MATD3 path | Purpose |
|---|---|---|---|
| `main_parameters.py` | `MADDPG_Continous/main_parameters.py` | `MATD3_Continous/main/main_parameters.py` | Hyperparameter configuration |
| `main_train.py` | `MADDPG_Continous/main_train.py` | `MATD3_Continous/main/main_train.py` | Training entry point |
| `main_evaluate.py` | `MADDPG_Continous/main_evaluate.py` | `MATD3_Continous/main/main_evaluate.py` | Evaluation / rendering |

MADDPG also provides `main_evaluate_save_render2gif.py` for GIF output. See [3.3](#3.3) for rendering details.

Sources: [MADDPG_Continous/README_EN.md:39-66](), [MATD3_Continous/readme_en.md:32-65]()

---

## Parameter Configuration

All algorithms use Python's `argparse` module via a `main_parameters()` function. Parameters are returned as a parsed `args` namespace that is passed to both the agent constructor and the `RUNNER`.

The table below shows key parameters as defined in MATD3's `main_parameters.py`. MADDPG uses the same parameter names with slightly different defaults.

| Parameter | MATD3 default | MADDPG default | Description |
|---|---|---|---|
| `--env_name` | `simple_tag_v3` | `simple_tag_v3` | PettingZoo environment name |
| `--episode_num` | `1500` | `5000` | Total training episodes |
| `--episode_length` | `100` | `50` | Max steps per episode |
| `--batch_size` | `128` | `128` | Replay buffer sample size |
| `--actor_lr` | `0.00001` | `0.01` | Actor network learning rate |
| `--critic_lr` | `0.0001` | `0.01` | Critic network learning rate |
| `--tau` | `0.01` | — | Soft update coefficient |
| `--buffer_capacity` | `1000000` | — | Experience replay capacity |
| `--random_steps` | `200` | — | Initial random exploration steps |
| `--learn_interval` | `10` | — | Steps between update calls |
| `--seed` | `None` | `None` | Random seed; `None` = non-deterministic |
| `--render_mode` | `"None"` | `"None"` | `None` / `human` / `rgb_array` |

`setup_seed()` is called when `args.seed` is not `None`. It sets seeds for `torch`, `numpy`, `random`, and `os.environ['PYTHONHASHSEED']`, and enables `torch.backends.cudnn.deterministic`.

Sources: [MATD3_Continous/main/main_parameters.py:1-67]()

---

## Environment Initialization via `get_env()`

Both `main_train.py` and `main_evaluate.py` in every algorithm module call a local `get_env()` function. This function creates the PettingZoo parallel environment and extracts two dictionaries that drive agent construction:

- `dim_info`: maps each `agent_id` to `[obs_dim, act_dim]`
- `action_bound`: maps each `agent_id` to `[low, high]` action bounds

**`get_env()` — Data Flow**

```mermaid
flowchart LR
    P["env_name\nepisode_length\nrender_mode\nseed"] --> GE["get_env()"]
    GE --> ENV["parallel_env instance\n(PettingZoo MPE)"]
    GE --> DI["dim_info dict\n{agent_id: [obs_dim, act_dim]}"]
    GE --> AB["action_bound dict\n{agent_id: [low, high]}"]
    ENV --> RESET["env.reset(seed=seed)"]
    ENV --> OBS["observation_space(agent_id).shape[0]"]
    ENV --> ACT["action_space(agent_id).shape[0]"]
```

Supported `env_name` values: `simple_tag_v3`, `simple_adversary_v3`, `simple_spread_v3`, `simple_tag_env` (custom).

Sources: [MATD3_Continous/main/main_train.py:25-55](), [MATD3_Continous/main/main_evaluate.py:19-47]()

---

## The `RUNNER` Class

Each algorithm implements a `RUNNER` class (MATD3: `agents/MATD3_runner.py`; MADDPG: `utils/runner.py`) that encapsulates both the training loop and evaluation loop. The `mode` argument at construction time selects the behavior.

```
runner = RUNNER(agent, env, args, device, mode='train')
runner.train()    # or runner.evaluate()
```

**`RUNNER` Internal Responsibilities**

| Responsibility | Training mode | Evaluate mode |
|---|---|---|
| Episode loop | Runs for `args.episode_num` episodes | Runs for `args.evaluate_episode_num` episodes |
| Action selection | Calls agent with exploration noise | Calls agent deterministically |
| Replay buffer | Pushes transitions via `agent.add_experience()` | Not used |
| Learning | Calls `agent.learn()` every `learn_interval` steps after `random_steps` | Not called |
| Reward tracking | Accumulates per-agent episode rewards | Accumulates per-agent episode rewards |
| CSV / metric write | Writes rewards to CSV (MATD3) or `.pkl` (MADDPG) | Prints episode rewards |
| Rendering | `render_mode="None"` | `render_mode="human"` or `"rgb_array"` |

Sources: [MATD3_Continous/main/main_train.py:82-113](), [MATD3_Continous/main/main_evaluate.py:51-84](), [MADDPG_Continous/README_EN.md:152-184]()

---

## Model Saving and Loading

After `runner.train()` completes, `main_train.py` calls `agent.save_model(timestamp=True)`. This writes `.pth` files to a timestamped subdirectory under the module's `models/` folder.

**MATD3 checkpoint layout:**
```
./main/models/matd3_models/
└── {timestamp}_agent_0_actor.pth
    {timestamp}_agent_0_critic_1.pth
    {timestamp}_agent_0_critic_2.pth
    ...
```

**MADDPG checkpoint layout:**
```
./models/maddpg_models/
└── {timestamp}_agent_0_actor.pth
    {timestamp}_agent_0_critic.pth
    ...
```

To load a checkpoint for evaluation, set the `load_timestamp` variable in `main_evaluate.py` to the exact timestamp string used during saving, then call `agent.load_model()` before constructing the `RUNNER`.

[MATD3_Continous/main/main_evaluate.py:56-79]() shows the pattern:

```python
load_timestamp = "2025-09-21_19-46"   # match the saved directory name
model_timestamp = None if load_timestamp == '' else load_timestamp
agent = MATD3(..., _model_timestamp=model_timestamp)
agent.load_model()
```

For the full model persistence specification including HAPPO's heterogeneous format, see [6.3](#6.3).

Sources: [MATD3_Continous/main/main_evaluate.py:55-83](), [MATD3_Continous/readme_en.md:215-225](), [MADDPG_Continous/README_EN.md:198-226]()

---

## Reward Logging and Visualization

Reward data is persisted in different formats depending on the algorithm:

| Algorithm | Format | Location |
|---|---|---|
| MATD3 | CSV (`rewards_{timestamp}.csv`) | `plot/matd3_data/` |
| MADDPG | Pickle (`.pkl`, PyTorch tensors) | `plot/data/` |
| HAPPO/MAPPO | CSV (learning curve) | `data/` |

The MATD3 CSV approach allows incremental writes during training, so partial progress is always available.

After training, `plot/plot_rewards.py` reads the stored data and renders a reward convergence curve. The MATD3 `TrainingLogger` (in `utils/logger.py`) additionally writes a `training_log.json` containing metadata such as device, start/end time, training duration, and serialized hyperparameters.

**Metric Flow — MATD3**

```mermaid
flowchart LR
    RL["runner.train()\nepisode reward accumulation"] --> CSV["plot/matd3_data/\nrewards_{timestamp}.csv"]
    RL --> LOG["TrainingLogger\nsave_training_log()"]
    LOG --> JSON["logs/log_td3_main/\ntraining_log.json"]
    CSV --> PLOT["plot/plot_rewards.py\nlearning curve figure"]
```

Sources: [MATD3_Continous/readme_en.md:228-234](), [MATD3_Continous/main/main_train.py:107-113](), [MADDPG_Continous/README_EN.md:209-226]()

---

## Training Log (`TrainingLogger`)

MATD3 uses the `TrainingLogger` class from `utils/logger.py`. It is instantiated after training completes and records:

- Training start and end timestamps
- Total duration
- Compute device
- All `args` hyperparameters

```python
logger = TrainingLogger(module_name="log_td3_main")
logger.save_training_log(args, device, start_time_str, end_time_str, training_duration, runner)
```

The output is written to `logs/log_td3_main/training_log.json`.

Sources: [MATD3_Continous/main/main_train.py:107-109](), [MATD3_Continous/readme_en.md:228-234]()

---

## Seed and Reproducibility

`setup_seed(seed)` in `main_parameters.py` provides deterministic runs when a fixed integer seed is passed. When `args.seed` is `None`, no seed is set and runs are non-deterministic.

The seed is also forwarded to `env.reset(seed=seed)` inside `get_env()`, so the environment's initial state is also controlled.

Sources: [MATD3_Continous/main/main_parameters.py:7-27](), [MATD3_Continous/main/main_train.py:73-80]()

---

## Sub-pages

For deeper detail on specific aspects of training and evaluation:

- **[3.1 Training Pipeline](#3.1)** — training loop internals, `main_parameters.py` in depth, periodic model saving
- **[3.2 Evaluation and Metrics](#3.2)** — evaluate scripts, CSV reward tracking, learning curve plotting
- **[3.3 Visualization and Rendering](#3.3)** — GIF generation from evaluation episodes, `render_mode` configuration

---

