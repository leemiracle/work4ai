<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 7 Training · fetched 2026-11-19 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinc/about.py](thinc/about.py)
- [thinc/config.py](thinc/config.py)
- [thinc/initializers.py](thinc/initializers.py)
- [thinc/loss.py](thinc/loss.py)
- [thinc/optimizers.py](thinc/optimizers.py)
- [thinc/tests/conftest.py](thinc/tests/conftest.py)
- [thinc/tests/layers/test_lstm.py](thinc/tests/layers/test_lstm.py)
- [thinc/tests/test_config.py](thinc/tests/test_config.py)
- [thinc/tests/test_initializers.py](thinc/tests/test_initializers.py)
- [thinc/tests/test_loss.py](thinc/tests/test_loss.py)
- [thinc/tests/test_util.py](thinc/tests/test_util.py)

</details>



This page describes the four subsystems used during model training in thinc: **optimizers**, **loss functions**, **weight initializers**, and **learning rate schedules**. These components work together to define how a model's parameters are updated after each forward pass.

This page covers the high-level relationships between these systems. Detailed reference material for each subsystem is covered in sub-pages: [Optimizers](#7.1), [Loss Functions](#7.2), [Weight Initializers](#7.3), and [Learning Rate Schedules](#7.4).

For information about the `Model` class methods involved in training (`begin_update`, `finish_update`, `initialize`), see [The Model Class](#3.1). For how these components are declared in config files, see [Config Files](#5.2).

---

## Overview

The training subsystem in thinc is composed of four cooperating components. None of them is embedded in the `Model` class itself — they are all standalone objects that are passed into or called alongside a model during a training loop.

**Training Loop Data Flow:**

```mermaid
flowchart TD
    I["Initializer\nthinc/initializers.py"] -->|"sets initial param values"| M["Model\nthinc/model.py"]
    M -->|"begin_update(X)"| FWD["forward pass\n→ guesses, backprop_fn"]
    FWD --> LF["Loss\nthinc/loss.py\nget_grad / get_loss"]
    LF -->|"gradient"| BP["backprop_fn(gradient)"]
    BP -->|"accumulates grads in model"| MU["model.finish_update(optimizer)"]
    S["Schedule\nthinc/schedules.py"] -->|"FloatOrSeq"| OPT["Optimizer\nthinc/optimizers.py"]
    MU --> OPT
    OPT -->|"updates weights"| M
```

Sources: [thinc/optimizers.py:1-10](), [thinc/loss.py:27-47](), [thinc/initializers.py:1-20](), [thinc/config.py:1-30]()

---

## Component Roles

| Component | Module | Base Class / Type | Registry Key |
|---|---|---|---|
| Optimizer | `thinc/optimizers.py` | `Optimizer` | `registry.optimizers` |
| Loss | `thinc/loss.py` | `Loss` (generic ABC) | `registry.losses` |
| Initializer | `thinc/initializers.py` | `Callable[[Ops, Shape], FloatsXd]` | `registry.initializers` |
| Schedule | `thinc/schedules.py` | `Generator` / `List[float]` | `registry.schedules` |

All four registries are declared in `thinc/config.py` as attributes of the `registry` class, which extends `confection.registry` [thinc/config.py:8-17]().

---

## Registry Integration

Each training component is registered under a versioned name (e.g., `"Adam.v1"`, `"CategoricalCrossentropy.v3"`) using the `@registry.<sub-registry>` decorator. This allows them to be instantiated from config files without writing Python.

**Relationship between registry sub-registries and concrete types:**

```mermaid
graph TD
    R["registry\nthinc/config.py"]

    R -->|"registry.optimizers"| AO["Adam.v1\nRAdam.v1\nSGD.v1\n→ Optimizer"]
    R -->|"registry.losses"| AL["CategoricalCrossentropy.v1/v2/v3\nSequenceCategoricalCrossentropy.v1/v2/v3\nL2Distance.v1\nCosineDistance.v1\n→ Loss subclass"]
    R -->|"registry.initializers"| AI["glorot_uniform_init.v1\nglorot_normal_init.v1\nhe_uniform_init.v1\nhe_normal_init.v1\nlecun_uniform_init.v1\nlecun_normal_init.v1\nzero_init.v1\nuniform_init.v1\nnormal_init.v1\n→ Callable[[Ops, Shape], FloatsXd]"]
    R -->|"registry.schedules"| AS["warmup_linear.v1\ncompounding.v1\ndecaying.v1\nslanted.v1\ncyclic_triangular.v1\n→ Generator"]
```

Sources: [thinc/config.py:8-17](), [thinc/optimizers.py:31-98](), [thinc/loss.py:171-408](), [thinc/initializers.py:23-109]()

---

## The Standard Training Loop Pattern

The pattern used across thinc examples and tests follows these steps:

1. **Initialize the model** — `model.initialize(X=X, Y=Y)`. Initializers run here, setting parameter values.
2. **Forward pass** — `model.begin_update(X)` returns `(guesses, backprop)`.
3. **Compute gradient** — call a `Loss` object: `gradient, loss = loss_fn(guesses, truths)`.
4. **Backward pass** — `backprop(gradient)` accumulates parameter gradients inside the model.
5. **Optimizer step** — `model.finish_update(optimizer)` calls the optimizer for each parameter.
6. **Step schedules** — `optimizer.step_schedules()` advances any scheduled hyperparameters.

Steps 2–6 repeat each batch. This pattern is illustrated in tests such as [thinc/tests/layers/test_lstm.py:99-125]() and [thinc/tests/test_config.py:143-161]().

---

## Hyperparameter Scheduling

The `Optimizer` class supports scheduled hyperparameters via the `FloatOrSeq` type alias:

```
FloatOrSeq = Union[float, List[float], Generator]
```

Any hyperparameter (e.g. `learn_rate`, `beta1`, `grad_clip`) can be passed as a plain `float`, a pre-computed `List[float]`, or a `Generator` from `registry.schedules`. When a sequence or generator is supplied, the optimizer stores it in `self.schedules` and advances it each call to `step_schedules()`.

See [Optimizers](#7.1) and [Learning Rate Schedules](#7.4) for full details.

Sources: [thinc/optimizers.py:10-10](), [thinc/optimizers.py:142-207]()

---

## Config Example

The following config snippet (from [thinc/tests/test_config.py:76-88]()) shows how an optimizer with a scheduled learning rate is declared:

```toml
[optimizer]
@optimizers = "Adam.v1"
beta1 = 0.9
beta2 = 0.999
use_averages = true

[optimizer.learn_rate]
@schedules = "warmup_linear.v1"
initial_rate = 0.1
warmup_steps = 10000
total_steps = 100000
```

`registry.resolve()` instantiates the schedule generator first, then passes it as the `learn_rate` argument to `Adam.v1`, which wraps it in the `Optimizer.schedules` dict.

Sources: [thinc/tests/test_config.py:76-88](), [thinc/optimizers.py:142-207]()

---

