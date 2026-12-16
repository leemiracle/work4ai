<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 9 Autopilot, Recipes, and Model Shrinking · fetched 2026-11-19 -->

# Autopilot, Recipes, and Model Shrinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/backends-and-ops.md](docs/backends-and-ops.md)
- [src/soup_cli/commands/shrink.py](src/soup_cli/commands/shrink.py)
- [src/soup_cli/envs/_common.py](src/soup_cli/envs/_common.py)
- [src/soup_cli/recipes/catalog.py](src/soup_cli/recipes/catalog.py)
- [src/soup_cli/registry/store.py](src/soup_cli/registry/store.py)
- [src/soup_cli/trainer/mlx_routing.py](src/soup_cli/trainer/mlx_routing.py)
- [src/soup_cli/trainer/mlx_sft.py](src/soup_cli/trainer/mlx_sft.py)
- [src/soup_cli/trainer/prm.py](src/soup_cli/trainer/prm.py)
- [src/soup_cli/utils/live_eval.py](src/soup_cli/utils/live_eval.py)
- [src/soup_cli/utils/prm_reward.py](src/soup_cli/utils/prm_reward.py)
- [src/soup_cli/utils/shrink.py](src/soup_cli/utils/shrink.py)
- [tests/test_issue302_vision_pad_token.py](tests/test_issue302_vision_pad_token.py)
- [tests/test_mlx_dispatch.py](tests/test_mlx_dispatch.py)
- [tests/test_recipes.py](tests/test_recipes.py)
- [tests/test_review_fixes_v07133.py](tests/test_review_fixes_v07133.py)
- [tests/test_v07124.py](tests/test_v07124.py)
- [tests/test_v07129.py](tests/test_v07129.py)
- [tests/test_v07130.py](tests/test_v07130.py)

</details>



This section covers the high-level automation and optimization features of Soup. These tools are designed to lower the barrier to entry for fine-tuning through zero-config automation (**Autopilot**), provide a library of battle-tested starting points (**Recipe Catalog**), and reduce the footprint of trained models through surgical layer removal (**Model Shrinking**).

## Autopilot and Recipe Catalog

Autopilot is Soup's zero-config decision engine. It analyzes the available hardware (VRAM, compute capability), the target base model, and the provided dataset to automatically generate an optimized `soup.yaml` configuration [docs/backends-and-ops.md:53-56](). It selects appropriate quantization levels (e.g., 4-bit), LoRA ranks, and batch sizes to ensure the training job fits the user's specific GPU budget [docs/backends-and-ops.md:66-67]().

The **Recipe Catalog** complements this by providing 142+ predefined configurations for popular models like Llama 3.1, Qwen 2.5, and DeepSeek [src/soup_cli/recipes/catalog.py:51-54](). These recipes serve as templates that can be searched, viewed, and initialized via the CLI to jumpstart new projects.

*   **Autopilot Goals**: Supports specialized tuning goals including `chat`, `code`, `reasoning`, `instruct`, and `vision` [docs/backends-and-ops.md:63-64]().
*   **Recipe Management**: Users can search for recipes by task or model size and instantly write them to a local file using `soup recipes use <name>` [tests/test_recipes.py:139-146]().

For details on hardware analysis and the full catalog, see [Autopilot and Recipe Catalog](#9.1).

### Autopilot & Recipe Logic Flow
```mermaid
graph TD
    User["User Input (Goal/Data/Model)"] --> AP["Autopilot Engine"]
    AP --> HW["Hardware Analysis (VRAM/Compute)"]
    AP --> RC["Recipe Catalog Lookup"]
    RC --> Match["Match Model/Task Template"]
    HW --> Scale["Scale Batch/Quantization"]
    Match & Scale --> FinalConfig["soup.yaml"]
    
    subgraph "Code Entities"
        AP_Code["soup_cli.commands.autopilot"]
        Catalog_Code["src/soup_cli/recipes/catalog.py"]
    end
```
**Sources:** [docs/backends-and-ops.md:53-73](), [src/soup_cli/recipes/catalog.py:1-54](), [tests/test_recipes.py:19-66]().

---

## Model Shrinking and Depth Pruning

The `soup shrink` command implements depth-pruning based on the "Unreasonable Ineffectiveness of the Deeper Layers" research (arXiv:2403.17887) [src/soup_cli/utils/shrink.py:1-6](). It identifies and removes contiguous blocks of decoder layers that contribute the least to the model's residual stream, effectively reducing parameter count with minimal impact on performance.

*   **Layer Importance**: Ranks layers using angular distance measurements over a calibration dataset [src/soup_cli/commands/shrink.py:3-6]().
*   **Distill-Heal**: After pruning, the system can optionally "heal" the model by distilling knowledge from the original teacher model into the pruned student [src/soup_cli/utils/shrink.py:85-87]().
*   **Shrink Verdict**: A specialized evaluation gate that compares pre- and post-shrink perplexity. It issues a `SHIP` verdict only if the regression stays within a defined `tolerance` (default 10%) [src/soup_cli/utils/shrink.py:89-94]().

For implementation details and pruning strategies, see [Model Shrinking and Depth Pruning](#9.2).

### Shrink Pipeline Architecture
```mermaid
graph LR
    Model["Base Model"] --> Calib["Calibration Set"]
    Calib --> Rank["compute_layer_importance"]
    Rank --> Prune["prune_model_layers"]
    Prune --> Heal["Distill-Heal (Subprocess)"]
    Heal --> Verdict["decide_shrink (Verdict)"]
    Verdict --> Output["Shrunk Model (SHIP/DON'T SHIP)"]

    subgraph "Code Components"
        RankFunc["src/soup_cli/utils/shrink.py:35"]
        PruneFunc["src/soup_cli/utils/shrink.py:37"]
        VerdictClass["ShrinkVerdict"]
    end
```
**Sources:** [src/soup_cli/commands/shrink.py:1-13](), [src/soup_cli/utils/shrink.py:40-116](), [tests/test_v07129.py:34-50]().

---

## Knowledge Editing

Soup provides surgical methods for updating model facts without full fine-tuning via `soup edit`. This subsystem utilizes advanced techniques like ROME (Rank-One Model Editing) and MEMIT to modify specific factual associations stored within the model's weights.

*   **Sequential Editing**: Managed by a `Sequential Edit Governor` which uses a SQLite backend to track the Frobenius norm of changes, ensuring that cumulative edits do not degrade the model's overall capabilities [Wiki Table of Contents: 9.3]().
*   **Activation Steering**: The `soup steer` interface allows for runtime behavior adjustments by applying steering vectors to the model's activations, providing a non-destructive way to influence model output [Wiki Table of Contents: 9.3]().

For details on factual editing and steering, see [Knowledge Editing](#9.3).

**Sources:** [Wiki Table of Contents: 9.3]().

---

