<!-- source: DeepWiki mcp.deepwiki.com · repo fastai/fastai · extra page Optimizers and Schedulers · fetched 2026-11-19 -->

# Optimizers and Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fastai/callback/schedule.py](fastai/callback/schedule.py)
- [fastai/optimizer.py](fastai/optimizer.py)
- [nbs/12_optimizer.ipynb](nbs/12_optimizer.ipynb)
- [nbs/14_callback.schedule.ipynb](nbs/14_callback.schedule.ipynb)

</details>



## Purpose and Scope
This document covers the technical architecture of fastai's optimizer subsystem, parameter group management, step callbacks, hyperparameter scheduling, and the Learning Rate Finder. It details how `Optimizer`, `OptimWrapper`, and `_BaseOptimizer` manage model parameters and state, how step functions are composed modularly, and how `ParamScheduler` and `LRFinder` coordinate training dynamics.

---

## 1. Optimizer Architecture: `Optimizer` and `OptimWrapper`

fastai decouples optimization logic from parameter management using a refactored architecture built around `_BaseOptimizer`, `Optimizer`, and `OptimWrapper`. 

`_BaseOptimizer` provides shared utility methods for parameter group manipulation, freezing, unfreezing, and hyperparameter setting (`[fastai/optimizer.py:17-76]()`).

`Optimizer` is fastai's native optimizer implementation (`[fastai/optimizer.py:87-132]()`). Instead of hardcoding specific algorithms like SGD or Adam into an optimizer class, `Optimizer` takes an iterable of parameter lists (`params`) and a sequence of step callbacks (`cbs`). During each optimization step, it iterates over all parameters with gradients, executes each step callback in `cbs` sequentially, and updates the local parameter state dictionary (`self.state`).

`OptimWrapper` wraps standard PyTorch optimizers (`torch.optim.Optimizer`) to expose the same interface (`_BaseOptimizer` API) for freezing, unfreezing, and hyperparameter manipulation within fastai's `Learner` training loop.

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
        _BaseOptimizer["_BaseOptimizer"]
        Optimizer["Optimizer"]
        OptimWrapper["OptimWrapper"]
        sgd_step["sgd_step"]
        adam_step["adam_step"]
        weight_decay["weight_decay"]
    end

    _BaseOptimizer -->|"inherits"| Optimizer
    _BaseOptimizer -->|"inherits"| OptimWrapper
    Optimizer -->|"executes cbs"| sgd_step
    Optimizer -->|"executes cbs"| adam_step
    Optimizer -->|"executes cbs"| weight_decay
```

*Sources: [fastai/optimizer.py:17-132]()*

---

## 2. Parameter Groups and Freezing Strategies

Parameter management in fastai relies on dividing model parameters into distinct parameter groups (`param_lists`) coupled with dictionaries of hyperparameters (`hypers`). 

The `_BaseOptimizer` class implements properties and methods to manipulate these groups:
- `param_groups`: A property getter and setter that exposes a list of dictionaries matching PyTorch's parameter group format (`[fastai/optimizer.py:67-75]()`).
- `all_params(n, with_grad)`: Generates tuples of `(param, param_group, state, hyper)` across specified extended slices `n` of parameter lists (`[fastai/optimizer.py:19-24]()`).
- `freeze_to(n)`: Freezes parameter groups up index `n` by setting `requires_grad=False`, and unfreezes subsequent groups (`[fastai/optimizer.py:34-41]()`).
- `freeze()`: Asserts multiple parameter groups exist and freezes all groups except the final one (`[fastai/optimizer.py:43-45]()`).
- `unfreeze()`: Calls `freeze_to(0)` to enable gradients across all parameter groups (`[fastai/optimizer.py:65]()*).
- `set_hyper(k, v)`: Sets hyperparameter `k` to value `v` across all parameter groups, supporting slices and geometric progression utilities like `even_mults` (`[fastai/optimizer.py:53-63]()*).

```mermaid
graph TD
    subgraph ParameterManagement["Parameter Group Management Entities"]
        _BaseOptimizer["_BaseOptimizer"]
        all_params["all_params"]
        freeze_to["freeze_to"]
        set_hyper["set_hyper"]
    end

    _BaseOptimizer -->|"defines"| all_params
    _BaseOptimizer -->|"defines"| freeze_to
    _BaseOptimizer -->|"defines"| set_hyper
```

*Sources: [fastai/optimizer.py:17-76]()*

---

## 3. Hyperparameter Schedulers and Callbacks

Hyperparameter scheduling in fastai is managed by `ParamScheduler`, a `Callback` subclass that updates optimizer hyperparameters at each training batch based on progress percentage (`pct_train`) (`[fastai/callback/schedule.py:90-111]()`).

### Annealing Functions and Decorators
Base annealing functions (`sched_lin`, `sched_cos`, `sched_no`, `sched_exp`) compute interpolation values given `(start, end, pos)` (`[fastai/callback/schedule.py:48-51]()*). These are wrapped by factory functions (`SchedLin`, `SchedCos`, `SchedNo`, `SchedExp`) returning an `_Annealer` callable instance (`[fastai/callback/schedule.py:20-29, 53-56]()`).

Polynomial scheduling is provided by `SchedPoly` (`[fastai/callback/schedule.py:64-67]()*). Multiple schedulers can be concatenated over training phases using `combine_scheds` (`[fastai/callback/schedule.py:70-81]()*), or constructed via `combined_cos` (`[fastai/callback/schedule.py:84-86]()*).

### High-Level Fitting Policies
`Learner` methods such as `fit_one_cycle` and `fit_flat_cos` instantiate a `ParamScheduler` with predefined cosine-annealing schedules for learning rate, momentum, and other hyperparameters (`[fastai/callback/schedule.py:113-123, 137-145]()`).

```mermaid
graph TD
    subgraph SchedulerCodeSpace["Scheduler Code Entity Space"]
        ParamScheduler["ParamScheduler"]
        combine_scheds["combine_scheds"]
        SchedCos["SchedCos"]
        _Annealer["_Annealer"]
        fit_one_cycle["fit_one_cycle"]
    end

    fit_one_cycle -->|"instantiates"| ParamScheduler
    ParamScheduler -->|"queries"| SchedCos
    SchedCos -->|"creates"| _Annealer
    fit_one_cycle -->|"composes with"| combine_scheds
```

*Sources: [fastai/callback/schedule.py:20-123]()*

---

## 4. Learning Rate Finder (`LRFinder`)

The Learning Rate Finder explores the loss landscape by exponentially increasing the learning rate from a starting value to a maximum value over a single training run, recording loss values at each batch.

The subsystem consists of:
- `LRFinder`: A `Callback` that intercepts training events, overrides the learning rate via `ParamScheduler`-like updates, records losses, and aborts training when loss diverges (`[nbs/14_callback.schedule.ipynb]()`).
- Suggestion heuristic functions (`valley`, `minimum`, `steep`, `slide`) grouped under `SuggestionMethod` (`[fastai/callback/schedule.py:9-10]()`) analyze the recorded loss-vs-learning-rate curve to recommend optimal learning rates.

```mermaid
graph TD
    subgraph LRFinderCodeSpace["LRFinder Code Entity Space"]
        LRFinder["LRFinder"]
        valley["valley"]
        minimum["minimum"]
        steep["steep"]
        SuggestionMethod["SuggestionMethod"]
    end

    LRFinder -->|"uses suggestion"| SuggestionMethod
    SuggestionMethod --> valley
    SuggestionMethod --> minimum
    SuggestionMethod --> steep
```

*Sources: [fastai/callback/schedule.py:9-10, nbs/14_callback.schedule.ipynb]()*

---

