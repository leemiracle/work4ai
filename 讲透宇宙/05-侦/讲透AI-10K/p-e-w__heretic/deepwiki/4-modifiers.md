<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 4 Modifiers · fetched 2026-11-19 -->

# Modifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.nohumor.toml](config.nohumor.toml)
- [config.noslop.toml](config.noslop.toml)
- [config.nosyco.toml](config.nosyco.toml)
- [src/heretic/modifier.py](src/heretic/modifier.py)
- [src/heretic/modifiers/abliteration.py](src/heretic/modifiers/abliteration.py)
- [src/heretic/plugin.py](src/heretic/plugin.py)
- [tests/gemma-4e/SHA256SUMS.ci3](tests/gemma-4e/SHA256SUMS.ci3)
- [tests/test_plugin.py](tests/test_plugin.py)

</details>



This page provides an overview of the Modifier plugin interface and the built-in modifier plugins available in Heretic. Modifiers are responsible for altering model weights or injecting adapters to steer model behavior during optimization.

For a comprehensive guide on implementing custom modifiers, see [Writing a Custom Modifier](#4.3).

---

## The Modifier Plugin Interface

The core abstraction for all modifier plugins is the `Modifier` abstract base class, defined in `src/heretic/modifier.py:35-35`. Every modifier subclass interacts with the Optuna optimization loop and the model through three primary lifecycle hooks:

* `suggest_parameters(ctx, trial)`: Samples trial-specific hyperparameters using Optuna's `Trial` API and returns a serializable parameters object [src/heretic/modifier.py:69-74]().
* `modify_model(ctx, parameters)`: Applies the modifications (such as orthogonal projection or low-rank adapters) to the model [src/heretic/modifier.py:77-81]().
* `reset_model(ctx)`: Reverts any weight modifications or unloads adapters to restore the base model before the next trial [src/heretic/modifier.py:84-88]().

Title: "Modifier Execution Lifecycle mapping to Code Entities"
```mermaid
graph TD
    UserIntent["Behavioral Modification Goal"] --> Load["load_and_init_modifiers() src/heretic/modifier.py:108-110"]
    Load --> Init["Modifier.init(ctx) src/heretic/modifier.py:183-183"]
    
    subgraph OptimizationLoop ["Optuna Optimization Study"]
        Init --> Suggest["Modifier.suggest_parameters(ctx, trial) src/heretic/modifier.py:69-74"]
        Suggest --> Modify["Modifier.modify_model(ctx, parameters) src/heretic/modifier.py:77-81"]
        Modify --> Score["Evaluator.get_score()"]
        Score --> Reset["Modifier.reset_model(ctx) src/heretic/modifier.py:84-88"]
        Reset --> Suggest
    end
```
Sources: `src/heretic/modifier.py:35-185`

---

## Built-in Modifiers

Heretic ships with two primary built-in modifiers designed for different steering paradigms: Arbitrary-Rank Ablation (ARA) and classic Abliteration.

### ARA (Arbitrary-Rank Ablation)

`ARA` is Heretic's default and most advanced optimization-based modifier. It computes directional residuals across good and bad prompt datasets, constructs low-rank approximations via L-BFGS optimization, and injects trainable LoRA weights into targeted model layers.

For full details on its configuration knobs and mathematical mechanics, see [ARA (Arbitrary-Rank Ablation)](#4.1).

Sources: `config.noslop.toml:156-167`, `config.nohumor.toml:64-72`, `config.nosyco.toml:132-147`

### Abliteration Modifier

The `Abliteration` class [src/heretic/modifiers/abliteration.py:137-137]() implements classic directional ablation and its advanced variants (Projected Abliteration and Magnitude-Preserving Orthogonal Ablation). It computes refusal directions per layer by subtracting residual means of good prompts from bad prompts [src/heretic/modifiers/abliteration.py:177-191](), optionally enforcing row normalization and winsorization clamps.

Title: "Modifier Inheritance and Specialization Space"
```mermaid
graph TD
    Plugin["Plugin src/heretic/plugin.py"] --> BaseModifier["Modifier src/heretic/modifier.py:35"]
    BaseModifier --> ARA["ARA Modifier"]
    BaseModifier --> Ablit["Abliteration src/heretic/modifiers/abliteration.py:137"]
    
    Ablit --> Settings["Settings src/heretic/modifiers/abliteration.py:78"]
    Ablit --> Params["Parameters src/heretic/modifiers/abliteration.py:36"]
    Ablit --> Norm["RowNormalization src/heretic/modifiers/abliteration.py:71"]
```
Sources: `src/heretic/modifier.py:35-100`, `src/heretic/modifiers/abliteration.py:71-138`

For full details on direction indices, weight distribution kernels, and orthogonalization modes, see [Abliteration Modifier](#4.2).

---

## Writing a Custom Modifier

To create a custom modifier, developers must subclass `Modifier` [src/heretic/modifier.py:35-35](), implement the `Serializable` protocol for trial parameters, and define `suggest_parameters`, `modify_model`, and `reset_model`.

For a step-by-step walkthrough on building, registering, and configuring a custom plugin via filesystem path or import path, see [Writing a Custom Modifier](#4.3).

Sources: `src/heretic/modifier.py:23-90`, `src/heretic/plugin.py:66-156`

---

