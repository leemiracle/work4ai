<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 4 PEFT and Adapter Management · fetched 2026-11-19 -->

# PEFT and Adapter Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adapters-and-governance.md](docs/adapters-and-governance.md)
- [docs/commands.md](docs/commands.md)
- [docs/data.md](docs/data.md)
- [docs/evaluation.md](docs/evaluation.md)
- [docs/peft-and-efficiency.md](docs/peft-and-efficiency.md)
- [docs/serving-and-export.md](docs/serving-and-export.md)
- [examples/reward_hacking/rewards.py](examples/reward_hacking/rewards.py)
- [src/soup_cli/commands/adapters.py](src/soup_cli/commands/adapters.py)
- [src/soup_cli/monitoring/trace_logger.py](src/soup_cli/monitoring/trace_logger.py)
- [src/soup_cli/utils/adapter_arithmetic.py](src/soup_cli/utils/adapter_arithmetic.py)
- [src/soup_cli/utils/adapter_merge.py](src/soup_cli/utils/adapter_merge.py)
- [src/soup_cli/utils/lisa.py](src/soup_cli/utils/lisa.py)
- [src/soup_cli/utils/mod.py](src/soup_cli/utils/mod.py)
- [src/soup_cli/utils/peft_wiring.py](src/soup_cli/utils/peft_wiring.py)
- [src/soup_cli/utils/reward_hack_control.py](src/soup_cli/utils/reward_hack_control.py)
- [src/soup_cli/utils/reward_hacking.py](src/soup_cli/utils/reward_hacking.py)
- [src/soup_cli/utils/rl_checkpoint.py](src/soup_cli/utils/rl_checkpoint.py)
- [tests/test_code_review_deferred.py](tests/test_code_review_deferred.py)
- [tests/test_issue305_mixed_rank_arithmetic.py](tests/test_issue305_mixed_rank_arithmetic.py)
- [tests/test_v07126.py](tests/test_v07126.py)
- [tests/test_v07134.py](tests/test_v07134.py)

</details>



Soup provides a comprehensive suite for Parameter-Efficient Fine-Tuning (PEFT) and the subsequent management of trained adapters. This subsystem covers a wide range of LoRA variants, sophisticated adapter arithmetic for merging and scaling, and specialized tools for speculative decoding and security validation.

## LoRA Variants and PEFT Wiring

Soup supports an extensive "PEFT Zoo" beyond standard LoRA, enabling high-performance training on constrained hardware. The `peft_wiring.py` utility serves as the central hub for attaching callbacks and applying surgical patches to models before and after adapter attachment [src/soup_cli/utils/peft_wiring.py:1-11]().

### Supported Techniques
*   **LoRA Variants:** Includes DoRA (Weight-Decomposed LoRA), rsLoRA (Rank-Stabilized), VeRA, OLoRA, and PiSSA [docs/peft-and-efficiency.md:5-18]().
*   **Layerwise Importance Sampling (LISA):** Provides full-FT quality at LoRA-like memory footprints by selectively unfreezing layers during training [docs/commands.md:35-35]().
*   **ReLoRA:** Multi-trainer support for ReLoRA callbacks to restart and merge adapters periodically [src/soup_cli/utils/peft_wiring.py:51-76]().
*   **Surgical Patches:** Automated fixes for specific architectures, such as swapping `ClippableLinear` in Gemma models or stripping dropout from 3D-experts in MoE models [src/soup_cli/utils/peft_wiring.py:21-49]().

For implementation details on specific methods, see [LoRA Variants and PEFT Wiring](#4.1).

### PEFT System Overview
The following diagram illustrates how the `peft_wiring.py` hub orchestrates the lifecycle of a model during training.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User soup.yaml"]
    end

    subgraph "Code Entity Space"
        direction TB
        PW["peft_wiring.py"]
        PRE["apply_pre_lora_patches()"]
        POST["apply_post_lora_patches()"]
        LISA["attach_lisa_callback()"]
        RELORA["attach_relora_callback()"]
        
        UserConfig --> PW
        PW --> PRE
        PW --> LISA
        PW --> RELORA
        PW --> POST
        
        PRE --> |"Gemma Clippable Patch"| Model["Base Model"]
        POST --> |"3D MoE Dropout Strip"| Model
    end
```
Sources: [src/soup_cli/utils/peft_wiring.py:21-102](), [docs/commands.md:35-36]()

## Adapter Arithmetic and Merging

The `soup adapters` CLI group provides a "git-like" experience for managing LoRA adapters [src/soup_cli/commands/adapters.py:1-12](). A core feature is **Task Arithmetic**, allowing users to combine adapters using mathematical expressions (e.g., `coder + 0.5*math - toxic`) [src/soup_cli/utils/adapter_arithmetic.py:1-5]().

### Core Capabilities
*   **Same-Rank Arithmetic:** Performs signed, un-normalized element-wise combination of task vectors [src/soup_cli/utils/adapter_arithmetic.py:8-11]().
*   **Mixed-Rank Concatenation:** Merges adapters of different ranks via stacking, with optional SVD truncation to cap the final rank [src/soup_cli/utils/adapter_arithmetic.py:12-16]().
*   **Evolutionary Merging:** Uses CMA-ES to search for optimal merge weights based on evaluation performance [docs/adapters-and-governance.md:36-46]().
*   **Security & Safety:** Includes an `adapter backdoor scanner` and `strict safetensors` validation to prevent pickle-based exploits [docs/adapters-and-governance.md:22-24]().

For details on merge strategies and task-vector algebra, see [Adapter Arithmetic and Merging](#4.2).

### Adapter Management CLI
| Command | Purpose |
| :--- | :--- |
| `soup adapters list` | Scans directories for `adapter_config.json` and lists metadata [src/soup_cli/commands/adapters.py:72-78]() |
| `soup adapters info` | Shows detailed rank, alpha, and target module metadata [src/soup_cli/commands/adapters.py:127-131]() |
| `soup adapters compare` | Side-by-side comparison of two adapter configurations [src/soup_cli/commands/adapters.py:177-182]() |
| `soup merge` | Standard merging of LoRA weights into a base model [docs/commands.md:31-31]() |

Sources: [src/soup_cli/commands/adapters.py:1-200](), [src/soup_cli/utils/adapter_arithmetic.py:1-20]()

## Speculative Decoding and Draft Models

Soup integrates speculative decoding to accelerate inference by pairing a large "target" model with a smaller "draft" model. The system provides tools to distill these draft models directly from the target [docs/serving-and-export.md:26-27]().

### Key Features
*   **Draft Distillation:** The `soup draft distill` pipeline creates student models optimized for the target model's output distribution [docs/serving-and-export.md:26-26]().
*   **Performance Measurement:** `soup draft measure` benchmarks acceptance rates and throughput gains [docs/serving-and-export.md:26-26]().
*   **Auto-Pairing:** The server can automatically pair models with appropriate drafts using the `--auto-spec` flag [docs/commands.md:68-68]().

For details on the distillation pipeline and benchmarking, see [Speculative Decoding and Draft Models](#4.3).

### Speculative Decoding Logic
This diagram maps the CLI flags to the internal distillation and serving entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        DistillCmd["soup draft distill"]
        ServeCmd["soup serve --speculative-decoding"]
    end

    subgraph "Code Entity Space"
        direction TB
        DR["Draft Registry"]
        ST["Student-Teacher Distillation"]
        VLLM["vLLM / SGLang Backend"]
        
        DistillCmd --> ST
        ST --> DR
        ServeCmd --> VLLM
        DR --> VLLM
    end
```
Sources: [docs/commands.md:67-68](), [docs/serving-and-export.md:26-27]()

## Reward Hacking Detection and Mitigation

For RLHF tasks (GRPO, PPO), Soup includes a closed-loop system to detect and mitigate "reward hacking" (where the model exploits the reward function, often resulting in repetitive or abnormally long outputs) [src/soup_cli/utils/reward_hack_control.py:1-10]().

### Mitigation Strategies
*   **Log Only:** Instruments the run with telemetry without altering training [src/soup_cli/utils/reward_hack_control.py:7-7]().
*   **KL Control:** A "bang-bang" controller that adjusts the KL penalty or $\beta$ coefficient dynamically [src/soup_cli/utils/reward_hack_control.py:8-8]().
*   **PID-Lagrangian:** A sophisticated controller with a rollback escalation ladder to revert the model to a "healthy" state if hacking is detected [src/soup_cli/utils/reward_hack_control.py:9-9]().

Sources: [src/soup_cli/utils/reward_hack_control.py:1-27](), [tests/test_v07126.py:1-13]()

---

