<!-- source: DeepWiki mcp.deepwiki.com · repo nicrusso7/rex-gym · page 5 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rex_gym/agents/scripts/configs.py](rex_gym/agents/scripts/configs.py)
- [rex_gym/cli/entry_point.py](rex_gym/cli/entry_point.py)
- [rex_gym/playground/policy_player.py](rex_gym/playground/policy_player.py)
- [rex_gym/playground/trainer.py](rex_gym/playground/trainer.py)

</details>



This page covers the end-to-end training pipeline: how a CLI invocation becomes a running PPO training session, how per-task configurations are selected, how parallel environments are constructed and wrapped, and how a finished checkpoint is loaded for inference.

- For the `Trainer` class internals, see [Trainer](#5.1).
- For the full set of PPO hyperparameters and per-task configs, see [PPO Configuration](#5.2).
- For checkpoint format and `PolicyPlayer` execution, see [Pre-trained Policies](#5.3).
- For wrapper details, see [Environment Wrappers](#3.9).

---

## Overview

The training system has three main responsibilities:

1. **Configuration resolution** — map an environment ID and signal type to a named config function in `configs.py`.
2. **Batch environment construction** — instantiate *N* parallel gym environments, each wrapped for duration limiting, observation normalization, and action clipping.
3. **PPO execution** — run a TensorFlow PPO graph against the batch environments, periodically writing checkpoints to a log directory.

The inference path (`PolicyPlayer`) is the reverse: load a checkpoint, construct a single rendered environment, and step through it.

**Training System: Module Responsibilities**

```mermaid
flowchart LR
    CLI["rex_gym/cli/entry_point.py\ntrain command"] --> Trainer["rex_gym/playground/trainer.py\nTrainer"]
    Trainer --> configs["rex_gym/agents/scripts/configs.py\nconfigs.&lt;env_id&gt;()"]
    Trainer --> utility["rex_gym/agents/scripts/utility.py\ndefine_batch_env\ndefine_simulation_graph\ndefine_saver"]
    Trainer --> wrappers["rex_gym/agents/tools/wrappers.py\nLimitDuration\nRangeNormalize\nClipAction\nConvertTo32Bit"]
    Trainer --> Loop["rex_gym/agents/tools/loop.py\nLoop"]
    configs --> PPOAlgorithm["rex_gym/agents/ppo/algorithm.py\nPPOAlgorithm"]
    configs --> networks["rex_gym/agents/scripts/networks.py\nForwardGaussianPolicy"]

    CLI2["rex_gym/cli/entry_point.py\npolicy command"] --> PolicyPlayer["rex_gym/playground/policy_player.py\nPolicyPlayer"]
    PolicyPlayer --> SimplePPO["rex_gym/agents/ppo/simple_ppo_agent.py\nSimplePPOPolicy"]
    PolicyPlayer --> ckpt["policies/\nTF Checkpoints"]
```

Sources: [rex_gym/playground/trainer.py:1-16](), [rex_gym/playground/policy_player.py:1-11](), [rex_gym/cli/entry_point.py:1-6]()

---

## CLI to Trainer Handoff

The `train` CLI command in [rex_gym/cli/entry_point.py:34-54]() assembles environment keyword arguments and resolves the signal type, then delegates entirely to `Trainer`.

The important parameters passed from CLI to `Trainer.__init__` are:

| CLI flag | `Trainer` attribute | Effect |
|---|---|---|
| `--env` | `env_id` | Base env name (e.g. `gallop`) |
| `--open-loop` / `--inverse-kinematics` | `signal_type` | Appended to env ID: `gallop_ol` or `gallop_ik` |
| `--log-dir` | `log_dir` | Root directory for timestamped run subdirectory |
| `--playground` | `playground` | Single agent, rendering enabled |
| `--agents-number` | `agents` | Overrides config's `num_agents` |
| `--terrain`, `--mark`, `--arg` | `args` dict | Forwarded to `gym.make()` |

If no signal type is given on the CLI, `flag_mapper.DEFAULT_SIGNAL[env_id]` supplies the default ([rex_gym/playground/trainer.py:25-29]()).

The final environment string — e.g. `gallop_ol` — is used both as the config function name (`configs.gallop_ol()`) and as part of the log directory name.

Sources: [rex_gym/cli/entry_point.py:34-54](), [rex_gym/playground/trainer.py:18-29]()

---

## Config Resolution

`start_training()` calls `getattr(configs, self.env_id)()` to retrieve the config dictionary for the current task ([rex_gym/playground/trainer.py:133]()). The result is wrapped in an `AttrDict` for attribute-style access.

**Config function → Gym environment mapping**

| Config function | Gym env ID | `max_length` | `steps` |
|---|---|---|---|
| `gallop_ik()` | `RexGalloping-v0` | 2000 | 1 M |
| `gallop_ol()` | `RexGalloping-v0` | 2000 | 2 M |
| `walk_ik()` | `RexWalk-v0` | 2000 | 1 M |
| `walk_ol()` | `RexWalk-v0` | 2000 | 2 M |
| `turn_ik()` | `RexTurn-v0` | 1000 | 1 M |
| `turn_ol()` | `RexTurn-v0` | 1000 | 1 M |
| `standup_ol()` | `RexStandup-v0` | 500 | 1 M |
| `go()` | `RexGo-v0` | 1000 | 5 M |
| `poses_ik()` | `RexPoses-v0` | 1000 | 1 M |

All configs share the same `default()` base ([rex_gym/agents/scripts/configs.py:21-49]()), which sets `num_agents=25`, `eval_episodes=25`, and the `ForwardGaussianPolicy` network with Adam optimizers.

Sources: [rex_gym/agents/scripts/configs.py:21-139](), [rex_gym/playground/trainer.py:128-138]()

---

## Training Pipeline

**`start_training()` → `_train()` execution flow**

```mermaid
flowchart TD
    start_training["Trainer.start_training()"] --> setup_logging["utility.set_up_logging()"]
    setup_logging --> mk_logdir["Build timestamped log dir\nos.path.join(log_dir, timestamp-env_id)"]
    mk_logdir --> load_config["configs.&lt;env_id&gt;()\nwrapped in AttrDict"]
    load_config --> save_config["utility.save_config(config, logdir)\nserializes config to disk"]
    save_config --> detect_os["platform.system()\nenable_processes = not Windows"]
    detect_os --> _train["Trainer._train(config, env_processes)"]

    _train --> reset_graph["tf.reset_default_graph()"]
    reset_graph --> patch_config["Patch config:\nconfig.network = partial(define_network)\nconfig.policy_optimizer = tf.train.AdamOptimizer\nconfig.value_optimizer = tf.train.AdamOptimizer"]
    patch_config --> cpu_device["tf.device('/cpu:0')"]
    cpu_device --> batch_env["utility.define_batch_env(\n  _create_environment,\n  num_agents,\n  env_processes\n)"]
    batch_env --> sim_graph["utility.define_simulation_graph(\n  batch_env,\n  PPOAlgorithm,\n  config\n)"]
    sim_graph --> define_loop["Trainer._define_loop(\n  graph, logdir,\n  train_steps, eval_steps\n)"]
    define_loop --> tf_session["tf.Session()"]
    tf_session --> init_vars["utility.initialize_variables(\n  sess, saver, logdir\n)"]
    init_vars --> run_loop["Loop.run(sess, saver, total_steps)\nyields scores per epoch"]
    run_loop --> close["batch_env.close()"]
```

Sources: [rex_gym/playground/trainer.py:89-138]()

---

## Environment Construction and Wrapping

`_create_environment(config)` in [rex_gym/playground/trainer.py:31-53]() creates one environment instance. It is called once per agent by `utility.define_batch_env`.

In playground mode (`--playground`), `render=True` and `debug=True` are injected into the `args` dict before `gym.make()` is called. In normal training, `debug=False`.

Each environment instance is wrapped in the following fixed sequence:

```
gym.make(config.env, **args)
  └─ LimitDuration(env, config.max_length)
       └─ RangeNormalize(env)
            └─ ClipAction(env)
                 └─ ConvertTo32Bit(env)
```

| Wrapper | Purpose |
|---|---|
| `LimitDuration` | Hard-caps episode length to `config.max_length` steps |
| `RangeNormalize` | Normalizes observation and action spaces to `[-1, 1]` |
| `ClipAction` | Clips actions to the normalized action space bounds |
| `ConvertTo32Bit` | Casts all observations and rewards to `float32` |

When `env_processes=True` (all non-Windows platforms), `define_batch_env` further wraps each environment in `ExternalProcess` so each of the *N* agents runs in its own subprocess.

Sources: [rex_gym/playground/trainer.py:31-53](), [rex_gym/playground/trainer.py:109-115]()

---

## Training Loop Structure

`_define_loop` ([rex_gym/playground/trainer.py:55-87]()) configures a `Loop` object with two phases per epoch:

| Phase | Steps per epoch | Checkpoints | `is_training` |
|---|---|---|---|
| `train` | `update_every × max_length` | Never | `True` |
| `eval` | `eval_episodes × max_length` | Every `10 × eval_steps` | `False` |

The total number of steps across all epochs is:

```
total_steps = int(steps / update_every * (update_every + eval_episodes))
```

Logs are written every `train_steps // 2` steps during training and every `eval_steps // 2` steps during evaluation. Episode-related TF variables are excluded from checkpoints (the regex `r'.*_temporary/.*'`) since Python environment state is not serialized.

Sources: [rex_gym/playground/trainer.py:55-87](), [rex_gym/playground/trainer.py:114-119]()

---

## Playground Mode

Passing `--playground true` on the CLI sets `num_agents=1` regardless of config or `--agents-number`, and enables rendering ([rex_gym/playground/trainer.py:111]()). This is useful for visually inspecting training progress without running a full 25-agent batch. It is not intended for producing production-quality checkpoints.

Sources: [rex_gym/playground/trainer.py:110-112](), [rex_gym/cli/entry_point.py:40-41]()

---

## Checkpoint to Policy: Inference Path

After training, checkpoints are written under the timestamped log directory. Pre-trained checkpoints for bundled policies are stored under `policies/` in the repo.

`PolicyPlayer.play()` ([rex_gym/playground/policy_player.py:21-51]()) performs the following steps:

1. Resolve signal type from `flag_mapper.DEFAULT_SIGNAL` if not provided.
2. Build `policy_id` as `"{env_id}_{signal_type}"` and look up the checkpoint path in `flag_mapper.ENV_ID_TO_POLICY`.
3. Call `utility.load_config(policy_dir)` to reconstruct the config from the serialized file on disk.
4. Instantiate the environment directly (single env, `render=True`).
5. Create a `SimplePPOPolicy` in a `tf.Session`, pointing it at the checkpoint file.
6. Loop: call `agent.get_action([observation])`, step the environment, repeat until `done`.

**Inference data flow**

```mermaid
sequenceDiagram
    participant CLI as "CLI (entry_point.py)"
    participant PP as "PolicyPlayer"
    participant FM as "flag_mapper"
    participant Util as "utility"
    participant Agent as "SimplePPOPolicy"
    participant Env as "Gym Env (rendered)"

    CLI->>PP: "play()"
    PP->>FM: "DEFAULT_SIGNAL[env_id]"
    FM-->>PP: "signal_type (e.g. 'ol')"
    PP->>FM: "ENV_ID_TO_POLICY[policy_id]"
    FM-->>PP: "(policy_path, checkpoint_name)"
    PP->>Util: "load_config(policy_dir)"
    Util-->>PP: "config (network, layers)"
    PP->>Agent: "SimplePPOPolicy(sess, env, network, checkpoint)"
    loop "until done"
        Agent->>Env: "action = get_action([obs])"
        Env->>Agent: "obs, reward, done"
    end
```

Sources: [rex_gym/playground/policy_player.py:21-51](), [rex_gym/cli/entry_point.py:25-31]()

---

