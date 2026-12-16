<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page GenRM Remote and Reward APIs · fetched 2026-11-22 -->

# GenRM Remote and Reward APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)
- [retool/README.md](retool/README.md)
- [retool/retool.py](retool/retool.py)
- [retool/retool_dataset_utils.py](retool/retool_dataset_utils.py)
- [retool/retool_sft_preprocess.py](retool/retool_sft_preprocess.py)
- [retool/run_gpt_oss_ppo.sh](retool/run_gpt_oss_ppo.sh)
- [retool/run_qwen2-32b_dapo.sh](retool/run_qwen2-32b_dapo.sh)
- [retool/run_qwen2-32b_ppo.sh](retool/run_qwen2-32b_ppo.sh)

</details>



This page explains the integration of Generative Reward Models (GenRM) and external reward APIs within the `verl-recipe` framework. It details how to leverage remote inference servers (such as vLLM or SGLang) for reward computation, the implementation of custom reward functions for multi-turn tool-use trajectories, and the configuration of these components for Reinforcement Learning (RL) training.

## Overview of Remote Reward Integration

In complex RL tasks, such as strategic tool-use or mathematical reasoning, reward computation often requires more than simple string matching. `verl-recipe` supports offloading these computations to external services or custom Python logic that can interact with sandboxes and remote LLM judges.

The system relies on the `custom_reward_function` configuration to point the trainer to specific logic that processes generated responses, extracts answers, and assigns scores based on ground truth or environment feedback [retool/run_qwen2-32b_ppo.sh:75-76]().

### Data Flow for Remote Rewards

The following diagram illustrates the data flow from the RL trainer to the reward computation logic and back.

**Reward Computation Data Flow**
```mermaid
graph TD
    subgraph "Training Loop Space"
        Trainer["verl.trainer.main_ppo"]
        Rollout["actor_rollout_ref (vLLM/SGLang)"]
    end

    subgraph "Code Entity Space"
        RewardFunc["retool.py: compute_score"]
        Sandbox["CustomSandboxFusionTool"]
        Dataset["CustomRLHFDataset"]
    end

    Trainer -->|Initiate Rollout| Rollout
    Rollout -->|Generated Trajectory| RewardFunc
    RewardFunc -->|Extract Code| Sandbox
    Sandbox -->|Execute| ExecutionResult["Sandbox Execution"]
    ExecutionResult -->|Feedback| RewardFunc
    RewardFunc -->|Final Score| Trainer
```
**Sources:** [retool/retool.py:30-59](), [retool/run_qwen2-32b_ppo.sh:59-76](), [retool/retool.py:83-96]()

## Custom Reward Function Pattern

The core of the generative reward integration is the `compute_score` function. In the `retool` recipe, this function is responsible for parsing mathematical answers and providing strategic incentives for tool usage [retool/retool.py:83-96]().

### Key Components of `compute_score`
1.  **Answer Extraction:** Uses `math_dapo.compute_score` with `strict_box_verify=True` to extract the final answer from the `\boxed{...}` LaTeX environment [retool/retool.py:85]().
2.  **Strategic Incentives:** Implements a reward shaping mechanism where models are encouraged to call tools. If the final answer is incorrect (score < 0), a small positive bias is added based on the number of turns taken, calculated as `(num_turns - 2) / 2 * 0.1` [retool/retool.py:88-91]().
3.  **Metadata Handling:** The function receives `extra_info`, which contains rollout metadata such as `num_turns`, allowing for complex, state-dependent reward logic [retool/retool.py:88]().

**Sources:** [retool/retool.py:83-96](), [retool/run_qwen2-32b_ppo.sh:75-76]()

## Remote API and Sandbox Integration

For recipes like `retool`, the reward is not just based on the final string but on the validity of the intermediate code execution.

### Sandbox Fusion Tool
The `CustomSandboxFusionTool` extends `SandboxFusionTool` to handle Python code execution within a secure environment [retool/retool.py:30-33]().
*   **Pattern Matching:** It uses `re.compile(r"```python(.*?)```", re.DOTALL)` to identify executable blocks in the assistant's response [retool/retool.py:33]().
*   **Automatic Printing:** To ensure the model's intent is captured, the tool automatically wraps the last line of a code block in a `print()` statement if it isn't already there [retool/retool.py:43-50]().
*   **Asynchronous Execution:** Code is sent to a remote execution pool via `self.execution_pool.execute.remote(...)` to maintain high throughput during RL training [retool/retool.py:57]().

### Remote Rollout Engines
`verl-recipe` supports multiple backends for generating the trajectories that GenRMs evaluate:
*   **vLLM:** Configured via `actor_rollout_ref.rollout.name=vllm` [retool/run_qwen2-32b_ppo.sh:92]().
*   **SGLang:** Configured via `actor_rollout_ref.rollout.name=sglang`, often used with specific backends like `triton` for optimized attention [retool/run_gpt_oss_ppo.sh:93-101]().

**Sources:** [retool/retool.py:30-61](), [retool/run_qwen2-32b_ppo.sh:92-94](), [retool/run_gpt_oss_ppo.sh:93-101]()

## Configuration and Deployment

Integrating these APIs requires specific Hydra overrides in the training shell scripts.

| Parameter | Description | Example Value |
| :--- | :--- | :--- |
| `data.custom_cls.path` | Path to the custom dataset class | `recipe/retool/retool.py` |
| `data.custom_cls.name` | Name of the dataset class | `CustomRLHFDataset` |
| `custom_reward_function.path` | Path to the reward logic file | `recipe/retool/retool.py` |
| `custom_reward_function.name` | Function name for scoring | `compute_score` |
| `actor_rollout_ref.rollout.multi_turn.enable` | Enables multi-turn tool interaction | `True` |
| `actor_rollout_ref.rollout.multi_turn.tool_config_path` | Path to YAML defining tool schemas | `recipe/retool/sandbox_fusion_tool_config.yaml` |

**Sources:** [retool/run_qwen2-32b_ppo.sh:73-76](), [retool/run_qwen2-32b_ppo.sh:95-98]()

### System Architecture: Trainer to Remote API

The following diagram bridges the high-level configuration to the specific code entities that manage remote reward and rollout interactions.

**Remote API Integration Architecture**
```mermaid
graph LR
    subgraph "Hydra Config (YAML/SH)"
        C1["custom_reward_function.path"]
        C2["actor_rollout_ref.rollout.name"]
    end

    subgraph "verl Framework"
        Trainer["verl.trainer.main_ppo"]
        RM["RewardManager"]
    end

    subgraph "Recipe Implementation"
        CRF["retool.py: compute_score"]
        DS["retool.py: CustomRLHFDataset"]
    end

    subgraph "Remote Services"
        VLLM["vLLM / SGLang Server"]
        SB["Sandbox / Execution Pool"]
    end

    C1 -.-> CRF
    C2 -.-> VLLM
    Trainer --> RM
    RM --> CRF
    CRF --> SB
    Trainer --> DS
    Trainer --> VLLM
```
**Sources:** [retool/retool.py:62-96](), [retool/run_qwen2-32b_ppo.sh:59-98](), [retool/run_gpt_oss_ppo.sh:59-101]()

---

