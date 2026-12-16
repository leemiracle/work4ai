<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · page 5 Algorithms · fetched 2026-12-07 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [btgym/algorithms/__init__.py](btgym/algorithms/__init__.py)
- [btgym/algorithms/aac.py](btgym/algorithms/aac.py)
- [btgym/algorithms/memory.py](btgym/algorithms/memory.py)
- [btgym/algorithms/worker.py](btgym/algorithms/worker.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the `btgym.algorithms` package: its module structure, the `BaseAAC` trainer framework, the algorithm variants built on top of it (`A3C`, `PPO`, `Unreal`), and how the distributed training architecture connects everything at runtime.

For detailed documentation of individual subsystems referenced here, see:
- [BaseAAC Framework](#5.1)
- [Policy Networks](#5.2)
- [Runners and Experience Collection](#5.3)
- [Rollouts and Replay Memory](#5.4)
- [Distributed Training: Launcher and Worker](#5.5)
- [Neural Network Building Blocks](#5.6)

---

## Package Structure

The `btgym.algorithms` package is the RL training layer of BTgym. It operates entirely outside the Backtrader process and communicates with environments only through the standard Gym interface (`reset`, `step`, `close`).

**Package root exports** ([btgym/algorithms/__init__.py:1-26]()):

| Exported symbol | Source module | Role |
|---|---|---|
| `BaseAAC` | `aac.py` | Core trainer base class |
| `A3C` | `aac.py` | A3C algorithm subclass |
| `PPO` | `aac.py` | PPO algorithm subclass |
| `Unreal` | `aac.py` | UNREAL algorithm subclass |
| `Launcher` | `launcher/base.py` | Distributed cluster orchestrator |
| `Worker` | `worker.py` | Per-process training process |
| `RunnerThread` | `runner/threadrunner.py` | Async experience collection thread |
| `BaseAacPolicy` | `policy/` | Base policy network |
| `StackedLstmPolicy` | `policy/` | Stacked LSTM policy network |
| `AacStackedRL2Policy` | `policy/` | RL² meta-learning policy |
| `Aac1dPolicy` | `policy/` | 1D convolution policy |

The package also contains `rollout.py` (rollout and frame storage), `memory.py` (replay buffer), `nn/` (TF building blocks), `math_utils.py`, and `utils.py`.

Sources: [btgym/algorithms/__init__.py:1-26]()

---

## Algorithm Variants

Three concrete algorithm classes are derived from `BaseAAC`. They share all infrastructure (runner, memory, optimizer, summaries) and differ only in their loss function configuration and a small number of flags.

**Algorithm comparison:**

| Class | Loss function | Key flags | Auxiliary tasks |
|---|---|---|---|
| `A3C` | `aac_loss_def` | defaults | None by default |
| `PPO` | `ppo_loss_def` | `_use_target_policy=True`, `pi_prime_update_period` | None by default |
| `Unreal` | `aac_loss_def` | `use_off_policy_aac`, `use_value_replay`, `use_reward_prediction`, `use_pixel_control` | VR, RP, PC |

All three are instantiated identically; the only difference is what `BaseAAC.__init__` receives for `on_policy_loss`, `off_policy_loss`, and auxiliary task flags.

Sources: [btgym/algorithms/aac.py:38-111](), [btgym/algorithms/__init__.py:21]()

---

## BaseAAC Framework

`BaseAAC` is the single class that wires together all training concerns: TF graph construction, loss composition, runner management, and the per-step `process()` loop.

### Responsibilities

**Diagram: BaseAAC internal structure**

```mermaid
flowchart TD
    BAAC["BaseAAC"]
    BAAC --> GRAPH["TF Graph Construction"]
    BAAC --> LOSS["Loss Composition"]
    BAAC --> TRAIN["Train Op"]
    BAAC --> RUNNERS["Runner Management"]
    BAAC --> PROCESS["process() loop"]

    GRAPH --> GLOBAL["global network\n(parameter server)"]
    GRAPH --> LOCAL["local network\n(worker)"]
    GRAPH --> TARGET["local_network_prime\n(PPO target)"]

    LOSS --> ONPOL["on_policy_loss\naac_loss_def / ppo_loss_def"]
    LOSS --> OFFPOL["off_policy_loss\naac_loss_def"]
    LOSS --> AUX["aux losses:\nvr_loss, rp_loss, pc_loss"]

    RUNNERS --> RT["RunnerThread\n(per env instance)"]
    RT --> ENV["BTgymEnv instances"]

    PROCESS --> ROLLOUT["get rollout\nfrom data_getter"]
    PROCESS --> MEMORY["Memory\n(replay buffer)"]
    PROCESS --> SYNC["sync weights\nfrom global"]
    PROCESS --> APPLY["apply_gradients\nto global"]
```

Sources: [btgym/algorithms/aac.py:38-489]()

### Constructor Parameters (Key Groups)

**Diagram: BaseAAC constructor parameter groups**

```mermaid
graph LR
    INIT["BaseAAC.__init__()"]

    INIT --> ENV_PARAMS["Environment\nenv, test_mode"]
    INIT --> POLICY_PARAMS["Policy\npolicy_config\npolicy_class, policy_kwargs"]
    INIT --> LOSS_PARAMS["Losses\non_policy_loss\noff_policy_loss\nvr_loss, rp_loss, pc_loss"]
    INIT --> OPT_PARAMS["Optimizer\nopt_learn_rate\nopt_max_env_steps\nopt_decay_steps\nopt_end_learn_rate"]
    INIT --> ROLLOUT_PARAMS["Rollout\nrollout_length\ntime_flat\nmodel_gamma\nmodel_gae_lambda\nmodel_beta"]
    INIT --> AUX_PARAMS["Auxiliary Tasks\nuse_off_policy_aac\nuse_value_replay\nuse_reward_prediction\nuse_pixel_control\nreplay_memory_size"]
    INIT --> CYCLE_PARAMS["Train/Test Cycle\nepisode_train_test_cycle"]
    INIT --> DIST_PARAMS["Distributed\ntask\ncluster_spec\nrandom_seed"]
```

Sources: [btgym/algorithms/aac.py:55-111]()

### Loss Composition

The total loss is built incrementally in `_make_base_loss()`. Each component is conditionally included based on its flag:

```
loss = on_policy_loss(...)

if use_off_policy_aac:
    loss += off_aac_lambda * off_policy_loss(...)

if use_pixel_control:
    loss += pc_lambda * pc_loss(...)

if use_value_replay:
    loss += vr_lambda * vr_loss(...)

if use_reward_prediction:
    loss += rp_lambda * rp_loss(...)
```

Loss weight parameters (`off_aac_lambda`, `rp_lambda`, `pc_lambda`, `vr_lambda`) each accept either a scalar or a `[high, low]` pair for log-uniform sampling at construction time.

Sources: [btgym/algorithms/aac.py:496-600]()

### Training Op

`_make_train_op()` creates an `AdamOptimizer`, clips gradients by global norm (clip value 40.0), and applies them to the **global** (parameter server) network. It also defines the sync op that copies global weights to the local network before each update.

[btgym/algorithms/aac.py:602-656]()

---

## Replay Memory

`Memory` in `memory.py` is a deque-backed experience store used for off-policy auxiliary tasks.

**Sampling modes:**

| Method | Behavior |
|---|---|
| `sample_uniform(sequence_size)` | Uniform random start position; stops at terminal |
| `sample_priority(size, exact_size, skewness)` | Rebalanced replay: with probability `1/skewness`, samples a sequence ending in a non-zero-reward frame |

The `use_priority_sampling` constructor flag routes `sample_priority` to the real implementation or a no-op `_sample_dummy`.

Sources: [btgym/algorithms/memory.py:1-270]()

---

## Distributed Training Architecture

The full training system spans multiple OS processes. `Launcher` (see [Distributed Training: Launcher and Worker](#5.5)) builds a `cluster_spec` and spawns one `Worker` per entry. Each `Worker` is a `multiprocessing.Process`.

**Diagram: Distributed training process topology**

```mermaid
flowchart TD
    LAUNCHER["Launcher\nlauncher/base.py"]
    LAUNCHER -->|"spawns"| PS["Worker\njob_name=ps\n(parameter server)"]
    LAUNCHER -->|"spawns"| W0["Worker\ntask=0\n(chief)"]
    LAUNCHER -->|"spawns"| W1["Worker\ntask=1"]
    LAUNCHER -->|"spawns"| WN["Worker\ntask=N"]

    PS -->|"tf.Server"| PSSERVER["tf parameter server\n/job:ps"]

    W0 -->|"tf.Server"| TFSERVER0["tf worker server\n/job:worker/task:0"]
    W0 -->|"instantiates"| TRAINER0["BaseAAC / A3C / PPO / Unreal\ntask=0"]
    W0 -->|"opens"| ENV0["BTgymEnv list\nport_list"]
    TRAINER0 -->|"spawns"| RUNNER0["RunnerThread\nper env"]
    RUNNER0 -->|"step/reset"| ENV0

    W1 -->|"tf.Server"| TFSERVER1["tf worker server\n/job:worker/task:1"]
    W1 -->|"instantiates"| TRAINER1["BaseAAC / A3C / PPO / Unreal\ntask=1"]
    W1 -->|"opens"| ENV1["BTgymEnv list"]
    TRAINER1 -->|"spawns"| RUNNER1["RunnerThread\nper env"]
    RUNNER1 -->|"step/reset"| ENV1

    TRAINER0 -->|"async gradient push"| PSSERVER
    TRAINER1 -->|"async gradient push"| PSSERVER
    TRAINER0 -->|"sync pull"| PSSERVER
    TRAINER1 -->|"sync pull"| PSSERVER
```

Sources: [btgym/algorithms/worker.py:48-404](), [btgym/algorithms/aac.py:372-482]()

### Worker Lifecycle

Within `Worker.run()`:

1. `tf.train.ClusterSpec` is created from the shared `cluster_spec` dict.
2. A `tf.train.Server` starts for this job/task.
3. `BTgymEnv` instances are created from `env_config`, one per port in `port_list`.
4. The trainer (`BaseAAC` subclass) is instantiated — this builds the TF graph.
5. A `tf.train.SessionManager` manages session initialization and recovery.
6. If `initial_ckpt_dir` is set, `FastSaver._restore_model_params()` loads pre-trained weights.
7. `trainer.start(sess, summary_writer)` starts runner threads.
8. The main loop calls `trainer.process(sess)` until `global_step >= max_env_steps`.
9. The chief worker (`task == 0`) saves checkpoints every `save_secs` seconds via `FastSaver`.

`FastSaver` subclasses `tf.train.Saver` with `write_meta_graph=False` to avoid the freeze caused by meta-graph serialization on every save.

Sources: [btgym/algorithms/worker.py:184-404]()

---

## Data Flow: Environment to Gradient Update

**Diagram: Per-step data flow inside a single Worker**

```mermaid
sequenceDiagram
    participant RT as "RunnerThread\n(runner/)"
    participant ENV as "BTgymEnv"
    participant DG as "data_getter\n(rollout queue)"
    participant MEM as "Memory\n(memory.py)"
    participant BAAC as "BaseAAC.process()"
    participant TF as "TF Session\n(global network)"

    RT->>ENV: "step(action)"
    ENV-->>RT: "obs, reward, done, info"
    RT->>DG: "put Rollout on queue"
    BAAC->>DG: "get_data() -> Rollout"
    BAAC->>MEM: "add_rollout(rollout)"
    BAAC->>TF: "sync local <- global"
    BAAC->>TF: "run train_op with rollout"
    TF-->>BAAC: "gradients applied to global"
    BAAC->>MEM: "sample_uniform() for off-policy"
    BAAC->>TF: "run aux task losses"
```

Sources: [btgym/algorithms/aac.py:38-730](), [btgym/algorithms/memory.py:97-165](), [btgym/algorithms/worker.py:370-399]()

---

## Configuration Pattern

All three public classes follow the same configuration pattern used throughout BTgym: a `class_config_dict` with keys `class_ref` and `kwargs`.

```python
# Typical trainer_config passed to Launcher / Worker:
trainer_config = {
    'class_ref': A3C,   # or PPO, Unreal, BaseAAC
    'kwargs': {
        'rollout_length': 20,
        'episode_train_test_cycle': (1, 0),
        'model_gamma': 0.99,
        'opt_learn_rate': 1e-4,
        'use_off_policy_aac': False,
    }
}
```

The same pattern applies to `policy_config` (pointing to e.g. `StackedLstmPolicy`) and `env_config` (pointing to `BTgymEnv`).

Sources: [btgym/algorithms/worker.py:56-110](), [btgym/algorithms/aac.py:237-244]()

---

## Summary of Class Responsibilities

| Class | File | Responsibility |
|---|---|---|
| `BaseAAC` | `aac.py` | TF graph build, loss composition, train/process loop |
| `A3C` | `aac.py` | `BaseAAC` with `aac_loss_def` |
| `PPO` | `aac.py` | `BaseAAC` with `ppo_loss_def`, target policy |
| `Unreal` | `aac.py` | `BaseAAC` with auxiliary tasks enabled |
| `Worker` | `worker.py` | OS process: env setup, session management, checkpoint I/O |
| `FastSaver` | `worker.py` | `tf.train.Saver` without meta-graph writes |
| `Memory` | `memory.py` | Replay buffer with rebalanced priority sampling |
| `Launcher` | `launcher/base.py` | Cluster config, process spawning |
| `RunnerThread` | `runner/threadrunner.py` | Async rollout collection thread |
| `BaseAacPolicy` | `policy/` | Policy network (logits + value head) |
| `StackedLstmPolicy` | `policy/` | Multi-modal stacked LSTM policy |

---

