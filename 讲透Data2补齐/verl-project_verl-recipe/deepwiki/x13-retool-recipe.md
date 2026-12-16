<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page ReTool Recipe · fetched 2026-11-22 -->

# ReTool Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/daytona_sandbox_tool.py](retool/daytona_sandbox_tool.py)
- [retool/daytona_tool_config.yaml](retool/daytona_tool_config.yaml)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)
- [retool/run_qwen2_7b_sft_npu.sh](retool/run_qwen2_7b_sft_npu.sh)

</details>



ReTool (Reinforcement Learning for Strategic Tool Use) is a two-phase workflow designed to enable LLMs to master strategic tool use, particularly for complex reasoning tasks like mathematics. The recipe transitions a model from a supervised "cold start" using high-quality code-enhanced trajectories to an autonomous RL phase where the model interacts with a sandbox environment to optimize its own reasoning and tool-calling strategies [retool/README.md:15-26]().

## Workflow Overview

The ReTool recipe implements a "think-execute-feedback" cycle. During RL, the model dynamically inserts code blocks, sends them to a sandbox for execution, and receives results or errors to guide subsequent reasoning steps [retool/README.md:25-26]().

| Phase | Purpose | Dataset | Key Script |
| :--- | :--- | :--- | :--- |
| **SFT Cold Start** | Master basic tool calling and result analysis. | `JoeYing/ReTool-SFT` | `retool/run_qwen2_7b_sft_npu.sh` |
| **RL Optimization** | Optimize tool-use strategy via environment feedback. | `BytedTsinghua-SIA/DAPO-Math-17k` | `retool/run_qwen2-32b_dapo.sh` |

**Sources:** [retool/README.md:9-26](), [retool/run_qwen2_7b_sft_npu.sh:1-10](), [retool/run_qwen2-32b_dapo.sh:1-12]()

---

## Data Preparation and SFT

The SFT phase utilizes a specialized dataset containing multi-turn tool calling messages. The preprocessing script `retool_sft_preprocess.py` converts raw data into a standard format compatible with the `verl` SFT trainer.

### SFT Preprocessing Logic
The script `retool/retool_sft_preprocess.py` extracts specific tags to structure the conversation:
*   `extract_code_message`: Identifies `<code>` tags to generate `tool_calls` for the `code_interpreter` [retool/retool_sft_preprocess.py:29-56]().
*   `extract_answer_message`: Identifies `<answer>` tags for final assistant responses [retool/retool_sft_preprocess.py:58-72]().
*   `extract_interpreter_message`: Identifies `<interpreter>` tags to represent the environment's `tool` role output [retool/retool_sft_preprocess.py:74-88]().

### NPU Training Configuration
The recipe provides specific scripts for Ascend NPU hardware, utilizing `torchrun` with FSDP and Ulysses sequence parallelism [retool/run_qwen2_7b_sft_npu.sh:15-34]().

**Sources:** [retool/retool_sft_preprocess.py:1-136](), [retool/run_qwen2_7b_sft_npu.sh:1-34]()

---

## Sandbox and Tool Integration

ReTool supports two primary sandbox backends for executing Python code: **SandboxFusion** (local/distributed execution) and **Daytona** (isolated containerized sandboxes).

### Code Execution Data Flow
The following diagram illustrates how the `CustomSandboxFusionTool` and `CustomDaytonaSandboxTool` interface between the model's natural language output and the code execution environment.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        A["Assistant Message"] -- "Regex: code_pattern" --> B["Python Code Block"]
    end

    subgraph "Code Entity Space (Execution Infrastructure)"
        B -- "parameters['code']" --> C["_normalize_code()"]
        C -- "append print()" --> D["execute()"]
        
        subgraph "Backend: Daytona"
            D -- "AsyncDaytona.create()" --> E["Daytona Sandbox"]
            E -- "sandbox.run_code()" --> F["Execution Result"]
        end

        subgraph "Backend: SandboxFusion"
            D -- "execution_pool.execute.remote()" --> G["verl.tools.sandbox_fusion_tools"]
            G --> F
        end
    end

    F -- "ToolResponse" --> H["LLM Context (Next Turn)"]
```
**Sources:** [retool/retool.py:30-60](), [retool/daytona_sandbox_tool.py:76-90](), [retool/daytona_sandbox_tool.py:170-185]()

### Sandbox Configurations
*   **Daytona:** Configured via `daytona_tool_config.yaml`, supporting rate limits, auto-stop intervals, and snapshots [retool/daytona_tool_config.yaml:1-13]().
*   **Normalization:** Both tools use `_normalize_code` or similar logic to ensure the final line of a script is wrapped in a `print()` statement if it isn't already, ensuring the model can "see" the result [retool/retool.py:42-50](), [retool/daytona_sandbox_tool.py:82-90]().

---

## Reinforcement Learning Phase

The RL phase supports both PPO and GRPO (DAPO variant). It leverages the `CustomRLHFDataset` and a specialized `compute_score` function to handle multi-turn tool trajectories.

### Reward Function Logic
The `compute_score` function in `retool/retool.py` implements a hybrid reward:
1.  **Accuracy Reward:** Uses `math_dapo.compute_score` to verify the `\boxed{...}` answer against the ground truth [retool/retool.py:83-86]().
2.  **Strategic Tool-Use Incentive:** If the final answer is incorrect (score < 0), the model receives a small penalty reduction (bonus) based on the number of turns, encouraging it to explore longer, tool-assisted reasoning paths [retool/retool.py:88-91]().

### Distributed Training Architecture
The RL scripts (e.g., `run_qwen2-32b_ppo.sh`) utilize verl's distributed components:
*   **Actor/Rollout:** vLLM or SGLang in `async` mode for generation [retool/run_qwen2-32b_ppo.sh:92-94](), [retool/run_gpt_oss_ppo.sh:93-94]().
*   **Multi-turn Rollout:** Enabled via `actor_rollout_ref.rollout.multi_turn.enable=True`, with a specified `tool_config_path` [retool/run_qwen2-32b_ppo.sh:95-98]().
*   **Parallelism:** Combines Tensor Model Parallelism (`infer_tp`) for rollout and Ulysses Sequence Parallelism (`train_sp`) for training [retool/run_qwen2-32b_ppo.sh:50-51]().

**RL System Entity Mapping**
```mermaid
graph LR
    subgraph "Trainer Logic (verl.trainer.main_ppo)"
        T["main_ppo"] --> D["CustomRLHFDataset"]
        T --> R["compute_score"]
    end

    subgraph "Rollout Infrastructure"
        D -- "agent_name: tool_agent" --> V["vLLM Rollout"]
        V -- "multi_turn: True" --> S["Sandbox Tool"]
        S -- "tool_config_path" --> C["daytona_tool_config.yaml"]
    end

    subgraph "Algorithm Configuration"
        T -- "adv_estimator: grpo" --> G["GRPO Advantage"]
        T -- "adv_estimator: gae" --> P["PPO/Critic"]
    end
```
**Sources:** [retool/retool.py:62-96](), [retool/run_qwen2-32b_ppo.sh:59-123](), [retool/run_qwen2-32b_dapo.sh:52-107]()

---

