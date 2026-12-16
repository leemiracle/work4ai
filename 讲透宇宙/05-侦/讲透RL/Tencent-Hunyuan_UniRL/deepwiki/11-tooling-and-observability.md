<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent-Hunyuan/UniRL · page 11 Tooling and Observability · fetched 2026-11-13 -->

# Tooling and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [unirl/tools/__init__.py](unirl/tools/__init__.py)
- [unirl/tools/export_hf.py](unirl/tools/export_hf.py)
- [unirl/utils/wandb_logger.py](unirl/utils/wandb_logger.py)

</details>



The UniRL framework provides a robust suite of developer-facing tools for monitoring experiments, profiling performance, and managing the model lifecycle from training to production deployment. This includes high-fidelity logging with Weights & Biases (WandB), a detailed phase-based timing system, and offline tools for merging LoRA adapters into standard Hugging Face formats.

### Observability and Performance Tracking

UniRL uses a specialized logging infrastructure centered around the `UniRLWandBLogger` [unirl/utils/wandb_logger.py:178-190](). This logger is designed to provide parity across different RL algorithms (GRPO, FlowGRPO, NFT) while handling the complexities of multimodal data, such as logging generated images or videos at specific intervals [unirl/utils/wandb_logger.py:189-190]().

To provide deep insight into the RL loop's efficiency, UniRL implements a "Phase Timing" system. The `PhaseTimer` class [unirl/utils/wandb_logger.py:43-62]() tracks wall-clock time for distinct operations within a single training step. The `install_phase_timing` utility [unirl/utils/wandb_logger.py:95-144]() automatically wraps trainer methods—such as `rollout.generate`, `reward.score_and_attach`, and `stack.train_track`—to attribute time to specific phases without requiring manual instrumentation in the trainer code [unirl/utils/wandb_logger.py:85-92]().

**Tooling and Logging Architecture**

The following diagram illustrates how the `BaseTrainer` orchestrates logging and timing entities.

| Entity | Role |
| :--- | :--- |
| `UniRLWandBLogger` | Centralized metric and media sink [unirl/utils/wandb_logger.py:178](). |
| `PhaseTimer` | Accumulates wall-clock time per named phase (e.g., "generate", "reward") [unirl/utils/wandb_logger.py:43](). |
| `install_phase_timing` | Monkey-patches the `BaseTrainer` to enable automatic profiling [unirl/utils/wandb_logger.py:95](). |
| `_STEP_PHASE_SPECS` | Defines the standard methods and phase names to be timed [unirl/utils/wandb_logger.py:85](). |

```mermaid
graph TD
    subgraph "Observability Space"
        Trainer["BaseTrainer"]
        Timer["PhaseTimer"]
        Logger["UniRLWandBLogger"]
    end

    subgraph "Code Entity Space"
        install_phase_timing["install_phase_timing()"]
        log_rollout_step["log_rollout_step()"]
        train_step["train_step()"]
        STEP_PHASE_SPECS["_STEP_PHASE_SPECS"]
    end

    Trainer -- "wraps via" --> install_phase_timing
    install_phase_timing -- "reads" --> STEP_PHASE_SPECS
    train_step -- "triggers" --> Timer
    Timer -- "populates" --> log_rollout_step
    log_rollout_step -- "sends to" --> Logger
```
**Sources:** [unirl/utils/wandb_logger.py:43-178](), [unirl/utils/wandb_logger.py:85-95]()

For details on metric aggregation and media logging, see [Experiment Logging: UniRLWandBLogger and PhaseTimer](#11.1).

### Model Export and Deployment

UniRL checkpoints are saved as raw trainer pickles containing the policy state dict (often with PEFT/LoRA keys), optimizer state, and scheduler state [unirl/tools/export_hf.py:3-9](). To bridge the gap between training and inference, the `export_hf` tool [unirl/tools/export_hf.py:1-34]() provides an offline workflow to:
1.  **Fold LoRA Adapters**: Merges `lora_A` and `lora_B` weights into the base weights using the recorded `lora_alpha` [unirl/tools/export_hf.py:56-60]().
2.  **Restore Upstream Names**: Maps internal PEFT-injected names (e.g., `*.base_layer.weight`) back to standard Hugging Face parameter names [unirl/tools/export_hf.py:85-93]().
3.  **Standard HF Export**: Writes a folder compatible with `save_pretrained`, supporting both `transformers` (for AR models) and `diffusers` (for DiT models) libraries [unirl/tools/export_hf.py:134-164]().

**Model Export Flow**

```mermaid
graph LR
    subgraph "Storage"
        CKPT["checkpoint.pt"]
        BASE["Base Model (HF)"]
    end

    subgraph "Logic: unirl.tools.export_hf"
        Merge["merge_lora_state_dict()"]
        Fold["fold_adapter_into_base()"]
    end

    CKPT -- "policy_state_dict" --> Merge
    BASE -- "state_dict" --> Fold
    Merge -- "if save_mode=full" --> Fold
    Fold -- "outputs" --> HF_DIR["HF save_pretrained folder"]
```
**Sources:** [unirl/tools/export_hf.py:62-125](), [unirl/tools/export_hf.py:148-152]()

### CI/CD and Configuration
UniRL includes a GitHub Actions workflow for publishing the package to PyPI or TestPyPI [ .github/workflows/publish.yml:1-14](). This workflow uses OpenID Connect (OIDC) for Trusted Publishing, eliminating the need for stored secrets [ .github/workflows/publish.yml:48-50]().

The framework also utilizes a Hydra-based configuration system that supports validation of complex RL recipes, ensuring that hyperparameters (like LoRA alpha or sampling parameters) are correctly propagated from the config to the `FSDPBackend` and subsequently recorded in checkpoints [unirl/tools/export_hf.py:150-152]().

For details on the checkpoint lifecycle and the publish workflow, see [Checkpoint Export and Model Publishing](#11.2).

***

### Child Pages
- [Experiment Logging: UniRLWandBLogger and PhaseTimer](#11.1) — Deep dive into `UniRLWandBLogger` methods, the `optimizer_step` axis, and `PhaseTimer` wall-clock attribution.
- [Checkpoint Export and Model Publishing](#11.2) — Covers the `export_hf` tool, LoRA folding logic, and the GitHub Actions `publish` workflow.

---

