<!-- source: DeepWiki mcp.deepwiki.com · repo Kismuz/btgym · extra page Guided Policy Search (GuidedAAC) · fetched 2026-12-07 -->

# Guided Policy Search (GuidedAAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [btgym/algorithms/math_utils.py](btgym/algorithms/math_utils.py)
- [btgym/algorithms/nn/ae.py](btgym/algorithms/nn/ae.py)
- [btgym/algorithms/nn/layers.py](btgym/algorithms/nn/layers.py)
- [btgym/algorithms/nn/losses.py](btgym/algorithms/nn/losses.py)
- [btgym/research/b_vae_a3c.py](btgym/research/b_vae_a3c.py)
- [btgym/research/gps/aac.py](btgym/research/gps/aac.py)
- [btgym/research/gps/policy.py](btgym/research/gps/policy.py)

</details>



## Purpose and Scope

This page covers the `GuidedAAC` family of algorithms in `btgym/research/gps/`, which extend the base actor-critic framework with an expert imitation (guided policy search) loss term. It also documents `GuidedPolicy_0_0`, the associated policy class, and `bVAENA3C` / `bVAENPolicy` from `btgym/research/b_vae_a3c.py`, which integrate a beta-variational autoencoder into the same architectural family.

For the base `BaseAAC` framework that `GuidedAAC` extends, see page [5.1](#5.1). For the `AacStackedRL2Policy` that `GuidedPolicy_0_0` wraps, see page [5.2](#5.2). For the `OUpAAC` extension used in model-based pair trading, see page [7.1.3](#7.1.3).

---

## Class Hierarchy

**Class hierarchy diagram: GuidedAAC and related classes**

```mermaid
classDiagram
    class BaseAAC {
        +_make_base_loss()
        +_make_loss()
    }
    class GuidedAAC {
        +expert_loss
        +aac_lambda
        +guided_lambda
        +guided_decay_steps
        +guided_lambda_decayed
        +train_guided_lambda
        +_make_loss()
    }
    class VerboseGuidedAAC {
        +runner_config: VerboseSynchroRunner
        +aux_render_modes
    }
    class AacStackedRL2Policy {
        +get_initial_features()
        +on_state_in
        +on_logits
    }
    class GuidedPolicy_0_0 {
        +expert_actions
        +conv_2d_layer_config
        +lstm_layers: (256, 256)
        +lstm_2_init_period: 50
        +linear_layer_ref: noisy_linear
    }
    class bVAENPolicy {
        +encoder_class_ref
        +encode_internal_state
        +on_vae_d_kl_ext
        +on_state_decoded_ext
        +get_initial_features()
    }
    class bVAENA3C {
        +ae_loss
        +ae_alpha
        +ae_beta
    }

    BaseAAC <|-- GuidedAAC
    GuidedAAC <|-- VerboseGuidedAAC
    AacStackedRL2Policy <|-- GuidedPolicy_0_0
    AacStackedRL2Policy <|-- bVAENPolicy
    BaseAAC <|-- bVAENA3C
```

Sources: [btgym/research/gps/aac.py:1-151](), [btgym/research/gps/policy.py:1-35](), [btgym/research/b_vae_a3c.py:1-549]()

---

## GuidedAAC

### Overview

`GuidedAAC` ([btgym/research/gps/aac.py:8-124]()) augments the standard A3C actor-critic loss with an expert imitation term. The combined loss is:

```
L_total = aac_lambda * L_a3c + train_guided_lambda * L_im
```

The approach is loosely inspired by guided policy search (Levine & Abbeel), where a per-episode oracle estimates a distribution over advised actions conditioned on external (price) observations, and the agent is trained to match it.

The expert does **not** supply full state-action trajectories. It provides an "advised" categorical distribution over actions derived from external state observations only.

### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `expert_loss` | callable | `guided_aac_loss_def_0_3` | Returns `(loss_tensor, summaries)` for the imitation term |
| `aac_lambda` | float | `1.0` | Weight on the base A3C loss |
| `guided_lambda` | float | `1.0` | Initial weight on the imitation loss |
| `guided_decay_steps` | int or None | `None` | Steps over which `guided_lambda` is annealed to zero; if `None`, no annealing |
| `runner_config` | dict | `BaseSynchroRunner` | Runner class and kwargs |
| `aux_render_modes` | tuple or None | `None` | Auxiliary render modes for the runner |
| `name` | str | `'GuidedA3C'` | TF name scope |

Sources: [btgym/research/gps/aac.py:35-82]()

### Loss Construction

The `_make_loss` method ([btgym/research/gps/aac.py:84-124]()) overrides the base class to:

1. Call `_make_base_loss()` to compute the standard AAC loss.
2. Build a decayed version of `guided_lambda` (see below).
3. Zero the guided lambda during test episodes to prevent leakage.
4. Call `self.expert_loss(pi_actions, expert_actions, ...)` to compute `L_im`.
5. Return `aac_lambda * L_a3c + guided_loss`.

The expert actions are fed from `self.local_network.expert_actions`, which is wired to the `'expert'` key of the policy's `on_state_in` dictionary in `GuidedPolicy_0_0`.

**Loss computation flow diagram**

```mermaid
flowchart TD
    A["_make_base_loss()"] --> B["aac_loss"]
    C["guided_lambda (init)"] --> D["polynomial_decay\n(power=1, to 0.0)"]
    D --> E["guided_lambda_decayed"]
    E --> F["* cast(train_phase, float32)"]
    F --> G["train_guided_lambda\n(0 during test)"]
    G --> H["expert_loss(\n  pi_actions=on_logits,\n  expert_actions=expert_actions\n)"]
    H --> I["guided_loss"]
    B --> J["aac_lambda * aac_loss + guided_loss"]
    I --> J
    J --> K["total loss"]
```

Sources: [btgym/research/gps/aac.py:84-124]()

### Lambda Annealing

When `guided_decay_steps` is set, `guided_lambda` is linearly annealed to zero using `tf.train.polynomial_decay` with `power=1`:

```
guided_lambda_decayed = polynomial_decay(
    guided_lambda,
    global_step + 1,
    guided_decay_steps,
    end_learning_rate=0.0,
    power=1,
    cycle=False
)
```

This is applied to `global_step`, so annealing is shared across all workers in a distributed setup. If `guided_decay_steps=None`, `guided_lambda_decayed` equals the initial `guided_lambda` constant for the entire run.

The final `train_guided_lambda` is then:

```
train_guided_lambda = guided_lambda_decayed * cast(local_network.train_phase, float32)
```

This ensures the guided loss is exactly zero during test-mode rollouts, preventing the expert signal from leaking into evaluation.

Sources: [btgym/research/gps/aac.py:95-115]()

### Imitation Loss Variants

Three loss callables are defined in `btgym/research/gps/loss.py` and imported in `aac.py`:

| Symbol | Notes |
|---|---|
| `guided_aac_loss_def_0_0` | First variant |
| `guided_aac_loss_def_0_1` | Second variant |
| `guided_aac_loss_def_0_3` | Default in `GuidedAAC.__init__` |

All three accept `(pi_actions, expert_actions, name, verbose, guided_lambda)` and return `(loss_tensor, summaries)`.

Sources: [btgym/research/gps/aac.py:4]()

---

## VerboseGuidedAAC

`VerboseGuidedAAC` ([btgym/research/gps/aac.py:127-150]()) is a thin wrapper around `GuidedAAC` that replaces the default `BaseSynchroRunner` with `VerboseSynchroRunner` and enables additional auxiliary render modes:

```
aux_render_modes = ('action_prob', 'value_fn', 'lstm_1_h', 'lstm_2_h')
```

It does not alter the loss function or network architecture. Use this class when extended TensorBoard visualizations of LSTM activations and action distributions are desired during development.

Sources: [btgym/research/gps/aac.py:127-150]()

---

## GuidedPolicy_0_0

`GuidedPolicy_0_0` ([btgym/research/gps/policy.py:6-34]()) is a configuration wrapper around `AacStackedRL2Policy` with fixed architectural defaults suited for the guided learning setup.

### Architecture Defaults

| Parameter | Value |
|---|---|
| `conv_2d_layer_config` | `((32,(3,1),(2,1)), (32,(3,1),(2,1)), (64,(3,1),(2,1)), (64,(3,1),(2,1)))` |
| `lstm_class_ref` | `tf.contrib.rnn.LayerNormBasicLSTMCell` |
| `lstm_layers` | `(256, 256)` |
| `lstm_2_init_period` | `50` |
| `linear_layer_ref` | `noisy_linear` |

The 1D-shaped convolution filters (`(3,1)` filter, `(2,1)` stride) are appropriate for time-series signals with a single spatial dimension.

### Expert Actions Binding

The critical line in `__init__` is:

```python
self.expert_actions = self.on_state_in['expert']
```

[btgym/research/gps/policy.py:33]()

This binds the `expert_actions` attribute to the `'expert'` key of the on-policy observation placeholder dictionary. `GuidedAAC._make_loss` reads `self.local_network.expert_actions` when constructing the imitation loss, so the environment must populate the `'expert'` key in its observation space for this policy to function correctly.

Sources: [btgym/research/gps/policy.py:1-35]()

---

## bVAENA3C and bVAENPolicy

These classes ([btgym/research/b_vae_a3c.py]()) form an independent research variant that adds a beta-VAE reconstruction objective to the standard AAC training loop. They are placed in `btgym/research/` and are not part of the `gps/` sub-package, but share the same design lineage.

### bVAENPolicy

`bVAENPolicy` ([btgym/research/b_vae_a3c.py:14-497]()) replaces the convolutional encoder of `AacStackedRL2Policy` with `beta_var_conv2d_autoencoder`. The network output includes:

| Attribute | Description |
|---|---|
| `on_state_decoded_ext` | Reconstructed external state from decoder |
| `on_vae_d_kl_ext` | Per-sample KL divergence from encoder |
| `on_state_decoded_int` | Reconstructed internal state (if `encode_internal_state=True`) |
| `on_vae_d_kl_int` | KL divergence for internal encoder |

The policy duplicates all encoder paths for `on_policy`, `off_policy`, and `rp` (reward prediction) streams, sharing weights via `reuse=True`.

#### RL² Context Management

`get_initial_features` ([btgym/research/b_vae_a3c.py:442-497]()) inherits from `AacStackedRL2Policy` the RL²-style selective LSTM reset:

- **LSTM-1** resets at every episode boundary.
- **LSTM-2** resets when: a new trial starts, it is a test episode, `lstm_2_init_period` episodes have elapsed since last reset, or no previous context exists.
- Otherwise, LSTM-2 carries its context forward across episodes within the same trial, enabling fast adaptation.

The episode metadata fields `trial_num` and `type` in the observation's `'metadata'` key drive this logic.

Sources: [btgym/research/b_vae_a3c.py:442-497]()

### bVAENA3C

`bVAENA3C` ([btgym/research/b_vae_a3c.py:500-548]()) wraps `BaseAAC` and appends a `beta_vae_loss_def` reconstruction term after the parent's `__init__` completes.

**Architecture flow diagram: bVAENA3C loss composition**

```mermaid
flowchart TD
    A["BaseAAC.__init__()"] --> B["self.loss (standard AAC loss)"]
    B --> C["+ on_vae_loss_ext\nbeta_vae_loss_def(\n  targets=on_state_in['external'],\n  logits=on_state_decoded_ext,\n  d_kl=on_vae_d_kl_ext\n)"]
    C --> D{"encode_internal_state?"}
    D -- "Yes" --> E["+ on_vae_loss_int\nbeta_vae_loss_def(\n  targets=on_state_in['internal'],\n  logits=on_state_decoded_int,\n  d_kl=on_vae_d_kl_int\n)"]
    D -- "No" --> F["final self.loss"]
    E --> F
    F --> G["tf.clip_by_global_norm(gradients, 40.0)"]
    G --> H["optimizer.apply_gradients()"]
    H --> I["self.train_op (overridden)"]
```

Sources: [btgym/research/b_vae_a3c.py:500-548]()

#### Constructor Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `ae_loss` | callable | `beta_vae_loss_def` | VAE loss function |
| `ae_alpha` | float | `1.0` | Reconstruction loss weight |
| `ae_beta` | float | `1.0` | KL divergence loss weight |

After appending the VAE loss, `bVAENA3C` recomputes gradients with `tf.clip_by_global_norm(..., 40.0)` and rebuilds `self.train_op` and `self.model_summary_op` to include the new terms.

Sources: [btgym/research/b_vae_a3c.py:500-548]()

---

## Component Interaction Summary

**System wiring diagram: GuidedAAC training setup**

```mermaid
flowchart LR
    subgraph "Environment"
        ENV["BTgymEnv\n(obs includes 'expert' key)"]
    end
    subgraph "Runner"
        R["BaseSynchroRunner\nor VerboseSynchroRunner"]
    end
    subgraph "Policy: GuidedPolicy_0_0"
        P1["on_state_in['external']"]
        P2["on_state_in['expert']\n= expert_actions"]
        P3["on_logits"]
    end
    subgraph "GuidedAAC._make_loss"
        L1["_make_base_loss()\n-> aac_loss"]
        L2["expert_loss(\n  pi_actions=on_logits,\n  expert_actions=expert_actions,\n  guided_lambda=train_guided_lambda\n)"]
        L3["aac_lambda*aac_loss + guided_loss"]
    end
    ENV -->|"rollout"| R
    R -->|"on_policy batch"| P1
    R -->|"expert obs"| P2
    P3 --> L2
    P2 --> L2
    L1 --> L3
    L2 --> L3
```

Sources: [btgym/research/gps/aac.py:84-124](), [btgym/research/gps/policy.py:33](), [btgym/algorithms/runner/synchro.py]()

---

## Summary Table

| Class | File | Base Class | Key Addition |
|---|---|---|---|
| `GuidedAAC` | `btgym/research/gps/aac.py` | `BaseAAC` | Expert imitation loss with annealed `guided_lambda` |
| `VerboseGuidedAAC` | `btgym/research/gps/aac.py` | `GuidedAAC` | `VerboseSynchroRunner`, extra summaries |
| `GuidedPolicy_0_0` | `btgym/research/gps/policy.py` | `AacStackedRL2Policy` | Binds `expert_actions` to `on_state_in['expert']` |
| `bVAENPolicy` | `btgym/research/b_vae_a3c.py` | `AacStackedRL2Policy` | `beta_var_conv2d_autoencoder` encoder + VAE outputs |
| `bVAENA3C` | `btgym/research/b_vae_a3c.py` | `BaseAAC` | Adds `beta_vae_loss_def` reconstruction term |

---

