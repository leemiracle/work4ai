<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · extra page Meta-Learning (AMLDG) · fetched 2026-12-07 -->

# Meta-Learning (AMLDG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/launcher/base.py](btgym/algorithms/launcher/base.py)
- [btgym/algorithms/policy/base.py](btgym/algorithms/policy/base.py)
- [btgym/algorithms/policy/meta.py](btgym/algorithms/policy/meta.py)
- [btgym/algorithms/runner/base.py](btgym/algorithms/runner/base.py)
- [btgym/algorithms/runner/synchro.py](btgym/algorithms/runner/synchro.py)
- [btgym/algorithms/runner/threadrunner.py](btgym/algorithms/runner/threadrunner.py)
- [btgym/datafeed/casual.py](btgym/datafeed/casual.py)
- [btgym/datafeed/test_casual_data.py](btgym/datafeed/test_casual_data.py)
- [btgym/research/casual/__init__.py](btgym/research/casual/__init__.py)
- [btgym/research/casual/aac.py](btgym/research/casual/aac.py)
- [btgym/research/encoder_test/aac.py](btgym/research/encoder_test/aac.py)
- [btgym/research/encoder_test/networks.py](btgym/research/encoder_test/networks.py)
- [btgym/research/mldg/aac.py](btgym/research/mldg/aac.py)
- [examples/multi_discrete_setup_intro.ipynb](examples/multi_discrete_setup_intro.ipynb)
- [examples/portfolio_setup_BETA.ipynb](examples/portfolio_setup_BETA.ipynb)

</details>



## Purpose and Scope

This page documents the **AMLDG** (Asynchronous Meta-Learning for Domain Generalization) algorithm implemented in `btgym/research/mldg/aac.py`. It covers the `SubAAC` and `AMLDG` classes, how they coordinate two environment streams to perform meta-train/meta-test gradient updates, the `trial_source_target_cycle` sampling logic, and the `MetaSubPolicy` component for cross-worker hyperparameter adaptation.

AMLDG is implemented on top of `GuidedAAC`. For documentation of `GuidedAAC` and its guided loss, see [7.2.1](#7.2.1). For the base `BaseAAC` framework, see [5.1](#5.1). For the `BaseSynchroRunner` that collects rollouts, see [5.3](#5.3).

---

## Conceptual Overview

AMLDG is an asynchronous adaptation of the MLDG algorithm (Da Li et al., "Learning to Generalize: Meta-Learning for Domain Generalization"). The goal is to learn a policy that quickly adapts to new market domains (trials) after a single episode of exposure — one-shot adaptation.

The key idea: for each meta-step, the algorithm:

1. Collects a **meta-train rollout** from a source (training) episode using the current local policy `pi`.
2. Adapts `pi` into a "fast-adapted" policy `pi_prime` using a single gradient descent step on the meta-train loss.
3. Collects a **meta-test rollout** from a test episode using the adapted `pi_prime`.
4. Computes a **meta-gradient** as the average of gradients from both streams, and sends it to the global parameter server.

This encourages the policy to reach a parameter initialization point that is rapidly adaptable.

**Papers referenced in the implementation:**

- Da Li et al., "Learning to Generalize: Meta-Learning for Domain Generalization" — https://arxiv.org/abs/1710.03463
- Maruan Al-Shedivat et al., "Continuous Adaptation via Meta-Learning in Nonstationary and Competitive Environments" — https://arxiv.org/abs/1710.03641

Sources: [btgym/research/mldg/aac.py:107-126]()

---

## Component Architecture

**AMLDG class hierarchy and composition:**

```mermaid
classDiagram
    class "GuidedAAC" {
        +process(sess)
        +get_data()
        +process_data()
        +process_summary()
        +local_network
        +network
        +loss
        +sync_pi
    }
    class "SubAAC" {
        +num_source_trials
        +num_target_trials
        +num_episodes_per_trial
        +current_trial_mode
        +current_source_trial
        +current_target_trial
        +current_episode
        +get_sample_config(mode)
        +process() [no-op]
    }
    class "AMLDG" {
        +train_aac SubAAC
        +test_aac SubAAC
        +fast_opt GradientDescentOptimizer
        +optimizer AdamOptimizer
        +train_op
        +meta_train_op
        +grads
        +_make_train_op()
        +process(sess)
        +start(sess, summary_writer)
        +assert_trial_type()
        +assert_same_trial()
        +assert_episode_type()
    }
    class "AMLDG_2" {
        [FAILED - do not use]
    }
    GuidedAAC <|-- SubAAC
    AMLDG *-- "train_aac" SubAAC
    AMLDG *-- "test_aac" SubAAC
    AMLDG <|-- AMLDG_2
```

Sources: [btgym/research/mldg/aac.py:12-648]()

---

## SubAAC: Lower-Level Trainer

`SubAAC` extends `GuidedAAC` and is instantiated twice within `AMLDG` — once for the meta-train stream and once for the meta-test stream. Its `process()` method is intentionally a no-op; the outer `AMLDG` controls training logic.

[btgym/research/mldg/aac.py:12-104]()

### Trial Sampling State Machine

`SubAAC.get_sample_config(mode)` manages a stateful counter to cycle between **source** (training domain) and **target** (test domain) trials.

| Parameter | Meaning |
|---|---|
| `trial_source_target_cycle` | Tuple `(num_source, num_target)` — how many of each trial type to run before switching |
| `num_episodes_per_trial` | Episodes sampled from each trial before requesting a new one (default: 1 = one-shot) |
| `mode=1` | Master runner — updates counters, decides trial type |
| `mode=0` | Slave runner — always requests a new trial (`new_trial=1`) |

**Sampling state transitions (mode=1):**

```mermaid
stateDiagram-v2
    [*] --> "source_mode"
    "source_mode" --> "target_mode" : "current_source_trial >= num_source_trials"
    "target_mode" --> "source_mode" : "current_target_trial >= num_target_trials"
    "source_mode" --> "source_mode" : "increment current_source_trial"
    "target_mode" --> "target_mode" : "increment current_target_trial"
```

The resulting `sample_config` dict is compatible with `btgym.datafeed.base.EnvResetConfig` and contains:

```python
{
    'episode_config': {'get_new': True, 'sample_type': int(not mode), ...},
    'trial_config':   {'get_new': new_trial, 'sample_type': current_trial_mode, ...}
}
```

Sources: [btgym/research/mldg/aac.py:45-104]()

---

## AMLDG: Meta-Trainer

### Constructor

`AMLDG.__init__()` requires exactly **two** environment instances in `env`:

```
env[0]   → train_aac  (master runner, mode=1, samples source episodes)
env[-1]  → test_aac   (slave runner,  mode=0, samples test  episodes)
```

Both `SubAAC` instances share global step and episode counters, routed through `train_aac`:

[btgym/research/mldg/aac.py:126-247]()

| AMLDG Parameter | Role |
|---|---|
| `opt_learn_rate` | Meta-optimizer (Adam) learning rate — decays over training |
| `fast_opt_learn_rate` | Fast inner-adaptation optimizer (SGD) learning rate — constant |
| `trial_source_target_cycle` | Passed to both `SubAAC` instances |
| `num_episodes_per_trial` | One-shot by default (`1`) |
| `aac_lambda` | Loss weight for AAC component |
| `guided_lambda` | Loss weight for guided imitation component |

---

### Gradient Flow: `_make_train_op()`

This method wires three policy network references and constructs all training operations.

**Policy network roles:**

| Variable | Network | Description |
|---|---|---|
| `pi` | `train_aac.local_network` | Local meta-train policy |
| `pi_prime` | `test_aac.local_network` | Local meta-test / adapted policy |
| `pi_global` | `train_aac.network` | Global parameter server policy |

**Sync operations defined:**

| Operation | Direction | When Used |
|---|---|---|
| `test_aac.sync_pi` | `pi_global → pi_prime` | Initialization and after each rollout |
| `train_aac.sync_pi` | `pi_global → pi` | After meta-gradient applied |
| `train_aac.sync_pi_local` | `pi_prime → pi` | (defined, used internally) |

**Training operations:**

```mermaid
flowchart TD
    subgraph "inner adaptation"
        A["train_data loss\n(pi.grads)"] -->|"apply via fast_opt SGD"| B["pi_prime parameters"]
    end
    subgraph "meta-optimisation"
        C["pi.grads"] --> E["meta_grads = mean(pi.grads, pi_prime.grads)"]
        D["pi_prime.grads\n(from test_data loss)"] --> E
        E -->|"apply via optimizer Adam"| F["pi_global parameters"]
    end
    B -->|"collect test rollout"| D
```

Sources: [btgym/research/mldg/aac.py:249-349]()

**Fast adaptation optimizer:**

```python
self.fast_opt = tf.train.GradientDescentOptimizer(self.fast_opt_learn_rate)
self.train_op = self.fast_opt.apply_gradients(train_grads_and_vars)  # pi.grads -> pi_prime
```

**Meta-optimisation optimizer:**

```python
self.learn_rate_decayed = tf.train.polynomial_decay(self.opt_learn_rate, ...)
self.optimizer = tf.train.AdamOptimizer(self.learn_rate_decayed, epsilon=1e-5)
self.meta_train_op = self.optimizer.apply_gradients(meta_grads_and_vars)  # meta_grads -> pi_global
```

Both gradient sets are clipped with `tf.clip_by_global_norm(..., 40.0)`.

Sources: [btgym/research/mldg/aac.py:281-347]()

---

### `process(sess)`: Main Training Loop

A single call to `process()` runs one complete meta-test episode. The loop structure:

```mermaid
sequenceDiagram
    participant "AMLDG.process()"
    participant "train_aac"
    participant "test_aac"
    participant "pi_global"

    "AMLDG.process()" ->> "pi_global": "sync_pi: pi_global → pi"
    "AMLDG.process()" ->> "pi_global": "sync_pi: pi_global → pi_prime"
    "AMLDG.process()" ->> "train_aac": "get_sample_config(mode=1) [trial counters updated]"
    "AMLDG.process()" ->> "test_aac":  "get_sample_config(mode=0)"
    "AMLDG.process()" ->> "train_aac": "get_data(train_data_config, force_new_episode=True)"
    "AMLDG.process()" ->> "train_aac": "process_data → feed_dict"

    loop "until meta-test episode terminal"
        "AMLDG.process()" ->> "AMLDG.process()": "sess.run(train_op): pi.grads → pi_prime"
        "AMLDG.process()" ->> "test_aac":  "get_data(test_data_config)"

        alt "is_target == False (source trial)"
            "AMLDG.process()" ->> "test_aac": "process_data → feed_dict update"
            "AMLDG.process()" ->> "pi_global": "sess.run(meta_train_op): meta_grads → pi_global"
            "AMLDG.process()" ->> "pi_global": "sync_pi: pi_global → pi"
        else "is_target == True (target trial)"
            "AMLDG.process()" ->> "AMLDG.process()": "no meta-gradient update (evaluation only)"
        end

        "AMLDG.process()" ->> "AMLDG.process()": "sync_pi: pi → pi_prime"
        "AMLDG.process()" ->> "train_aac": "get_data(train_data_config) [same trial]"
    end
```

**Key data consistency enforcement:** after collecting the initial rollouts, the master trial config has `get_new` set to `0` to prevent the master runner from drifting to a new trial mid-episode:

```python
train_data_config['trial_config']['get_new'] = 0
```

Sources: [btgym/research/mldg/aac.py:463-638]()

---

### Data Integrity Assertions

`AMLDG` performs three runtime assertions on episode metadata to detect data sampling logic faults and prevent information leakage:

| Method | Check |
|---|---|
| `assert_trial_type(data, type)` | Verifies `metadata['trial_type']` matches expected domain |
| `assert_same_trial(train_data, test_data)` | Verifies both streams have same `trial_num` checksum |
| `assert_episode_type(data, type)` | Verifies `metadata['type']` matches expected episode type |

Failures issue logged warnings rather than raising exceptions, allowing training to continue while flagging likely bugs.

Sources: [btgym/research/mldg/aac.py:401-461]()

---

### Episode Type Contract

The two data streams must satisfy this episode type contract at all times during `process()`:

| Stream | Runner Mode | Trial type | Episode type |
|---|---|---|---|
| `train_aac` (meta-train) | master (`mode=1`) | source or target | `type=0` (train episode) |
| `test_aac` (meta-test) | slave (`mode=0`) | same as train_aac | `type=1` (test episode) |

This is enforced by the `sample_type` field in the episode config:

```python
episode_config = dict(
    get_new=True,
    sample_type=int(not mode),  # mode=1 → sample_type=0 (train), mode=0 → sample_type=1 (test)
    ...
)
```

Sources: [btgym/research/mldg/aac.py:88-104]()

---

## MetaSubPolicy

`MetaSubPolicy` in `btgym/algorithms/policy/meta.py` is a separate, independent component for **cross-worker hyperparameter adaptation**. It is not part of the AMLDG gradient flow.

[btgym/algorithms/policy/meta.py:7-128]()

### Purpose

`MetaSubPolicy` is hosted inside a behavioral policy instance and maintains a running statistic (e.g., episode reward) averaged across all workers. It then uses a small network to decide whether to take another training step.

### Interface

| Method | Description |
|---|---|
| `__init__(task, num_host_policies, learn_rate)` | Allocates TF variables for cluster-wide averages |
| `update(input_stat)` | Incremental update of running average for this worker's slot |
| `act()` | Sample from Bernoulli distribution — returns bool "take another step?" |
| `reset()` | Resets cluster average slot to zero |

**Internal TF variables:**

- `cluster_averages_slot`: shape `[2, num_host_policies]` — row 0 is iteration count, row 1 is running average
- `next_step_prob`: output of a two-layer dense network applied over cluster averages
- `distribution`: `tf.distributions.Bernoulli(probs=reduce_max(next_step_prob))`

**Integration via `CasualMetaPolicy`:**

`CasualMetaPolicy` extends `CasualConvPolicy_0_0` and attaches a `MetaSubPolicy` instance, adding it to the `var_list` so it is checkpointed with the policy:

```python
class CasualMetaPolicy(CasualConvPolicy_0_0):
    def __init__(self, task=None, cluster_spec=None, **kwargs):
        super().__init__(**kwargs)
        if task is not None and cluster_spec is not None:
            self.meta = MetaSubPolicy(
                task=task,
                num_host_policies=len(cluster_spec['worker']),
                learn_rate=1e-3
            )
            self.var_list += self.meta.var_list
```

Sources: [btgym/algorithms/policy/meta.py:7-148]()

---

## Configuration Summary

The following table summarizes the complete constructor parameters for `AMLDG`:

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `list` | required | Pair of BTgym environments: `[train_env, test_env]` |
| `task` | `int` | required | Worker task index |
| `aac_class_ref` | `class` | `SubAAC` | Sub-trainer class to instantiate |
| `opt_learn_rate` | `float` | `1e-4` | Meta-optimizer (Adam) learning rate |
| `fast_opt_learn_rate` | `float` | `1e-3` | Fast inner adaptation (SGD) learning rate |
| `opt_end_learn_rate` | `float` | `None` | Final LR after decay; defaults to `opt_learn_rate` |
| `opt_decay_steps` | `int` | `None` | LR decay horizon; defaults to `opt_max_env_steps` |
| `opt_max_env_steps` | `int` | `10**7` | Total training steps |
| `aac_lambda` | `float` | `1.0` | Weight on AAC loss component |
| `guided_lambda` | `float` | `1.0` | Weight on guided imitation loss component |
| `rollout_length` | `int` | `20` | Steps per rollout |
| `trial_source_target_cycle` | `tuple` | `(1, 0)` | `(num_source, num_target)` trial cycle |
| `num_episodes_per_trial` | `int` | `1` | Episodes before requesting new trial |

Sources: [btgym/research/mldg/aac.py:126-178]()

---

## Relationship to Other Components

```mermaid
flowchart LR
    subgraph "btgym/research/mldg/aac.py"
        subAAC["SubAAC\n(extends GuidedAAC)"]
        AMLDG["AMLDG\n(wrapper)"]
        AMLDG2["AMLDG_2\n[FAILED]"]
    end
    subgraph "btgym/research/gps/aac.py"
        GuidedAAC["GuidedAAC"]
    end
    subgraph "btgym/algorithms"
        BaseAAC["BaseAAC"]
        BaseSynchroRunner["BaseSynchroRunner"]
    end
    subgraph "btgym/algorithms/policy/meta.py"
        MetaSubPolicy["MetaSubPolicy"]
        CasualMetaPolicy["CasualMetaPolicy"]
    end
    subgraph "btgym/datafeed/casual.py"
        BTgymCasualDataDomain["BTgymCasualDataDomain"]
    end

    BaseAAC --> GuidedAAC
    GuidedAAC --> subAAC
    AMLDG -- "contains two" --> subAAC
    AMLDG -- "extends" --> AMLDG2
    BaseSynchroRunner -- "used by" --> subAAC
    MetaSubPolicy -- "composed into" --> CasualMetaPolicy
    BTgymCasualDataDomain -- "provides trial sampling for" --> AMLDG
```

Sources: [btgym/research/mldg/aac.py:1-10](), [btgym/algorithms/policy/meta.py:131-148]()