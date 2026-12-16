<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Training Configuration · fetched 2026-11-22 -->

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spo/README.md](spo/README.md)
- [spo/agent_loop/__init__.py](spo/agent_loop/__init__.py)
- [spo/agent_loop/spo_agent_loop.py](spo/agent_loop/spo_agent_loop.py)
- [spo/agent_loop/spo_tool_agent_loop.py](spo/agent_loop/spo_tool_agent_loop.py)
- [spo/config/spo_agent.yaml](spo/config/spo_agent.yaml)
- [spo/config/spo_trainer.yaml](spo/config/spo_trainer.yaml)
- [spo/environment.yml](spo/environment.yml)
- [spo/estimate_offline_values/eval.sh](spo/estimate_offline_values/eval.sh)
- [spo/estimate_offline_values/merge_offline_values.py](spo/estimate_offline_values/merge_offline_values.py)
- [spo/estimate_offline_values/split_dapo_into_subsets.py](spo/estimate_offline_values/split_dapo_into_subsets.py)
- [spo/spo_main_ppo.py](spo/spo_main_ppo.py)

</details>



## Purpose and Scope

This document explains the training configuration specific to the SPO (Single-stream Policy Optimization) recipe. It details the implementation of SPO-specific parameters including batch sizes, generation settings, and value initialization via offline estimates. The SPO recipe extends the base `verl` PPO infrastructure to support code generation tasks and offline value-guided optimization.

**Sources:** [spo/README.md:1-20](), [spo/spo_main_ppo.py:15-18]()

---

## Code Entity Space: SPO Configuration Architecture

The SPO recipe integrates with the `verl` framework by overriding the standard PPO task runner and agent loop.

```mermaid
graph TD
    subgraph "Entry Point"
        Main["spo_main_ppo.py"]
        TaskRunner["TaskRunner (SPO-specific)"]
    end

    subgraph "Configuration Layer"
        ConfigYAML["spo_trainer.yaml"]
        PPOConfig["ppo_trainer.yaml (Base)"]
        AgentYAML["spo_agent.yaml"]
    end

    subgraph "Execution Layer"
        RayTrainer["RayPPOTrainer (SPO-specific)"]
        AgentLoop["SPOAgentLoopManager"]
        Worker["SPOAgentLoopWorker"]
    end

    Main -->|"hydra.main"| ConfigYAML
    ConfigYAML -->|"defaults"| PPOConfig
    Main --> TaskRunner
    TaskRunner -->|"imports Role from"| RayTrainer
    TaskRunner -->|"uses"| AgentLoop
    AgentLoop -->|"spawns"| Worker
    Worker -->|"sampling_params"| StopTokens["stop='</code>'"]
```

**Sources:** [spo/spo_main_ppo.py:37-44](), [spo/spo_main_ppo.py:110-122](), [spo/agent_loop/spo_agent_loop.py:137-155](), [spo/config/spo_trainer.yaml:1-9]()

---

## SPO-Specific Training Parameters

SPO introduces a specific configuration block within the `trainer` namespace to control the algorithm's unique behaviors, such as offline value integration and KL divergence clipping.

### Hydra Configuration Structure
The SPO configuration overrides the default `ppo_trainer.yaml` with specific defaults for the SPO algorithm.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `trainer.spo.enable` | Boolean | `False` | Enables SPO-specific logic in the trainer. |
| `trainer.spo.offline_values` | String | `null` | Path to the merged offline values JSON file. |
| `trainer.spo.offline_N` | Integer | `8` | Number of offline samples to consider per prompt. |
| `trainer.spo.rho.type` | String | `"kl"` | Type of regularization used (default: KL). |
| `trainer.spo.rho.value` | Float | `0.875` | The coefficient value for the rho regularization. |
| `trainer.spo.rho.clip_lower` | Float | `0.875` | Lower bound for rho clipping. |

**Sources:** [spo/config/spo_trainer.yaml:11-20]()

---

## Generation and Batch Settings

SPO modifies the generation phase, particularly for code-related tasks, by injecting specific stop tokens and handling multi-turn interactions through the `SPOToolAgentLoop`.

### Generation Stop Tokens
The `AgentLoopWorkerBase` in the SPO recipe is customized to handle code blocks by terminating generation when a closing code tag is encountered.

```python
# spo/agent_loop/spo_agent_loop.py:79-87
sampling_params = dict(
    temperature=config.temperature,
    top_p=config.top_p,
    repetition_penalty=1.0,
    logprobs=config.calculate_log_probs,
    stop="</code>",  # SPO-SPECIFIC
    include_stop_str_in_output=True,  # SPO-SPECIFIC
)
```

### Batch Size and Token Limits
Training scripts (e.g., `eval.sh`) define the relationship between batch sizes and GPU memory limits.

| Parameter | Implementation | Calculation / Value |
|-----------|----------------|---------------------|
| `train_batch_size` | `eval.sh:45` | `64` (Standard) or `16` (Debug) |
| `ppo_mini_batch_size` | `eval.sh:51` | `16` |
| `max_prompt_length` | `eval.sh:41` | `2048` |
| `max_response_length` | `eval.sh:42` | `RESPONSE_LENGTH` (default 8192) |
| `actor_max_token_len` | `eval.sh:60` | `(prompt + response) * 1` |

**Sources:** [spo/agent_loop/spo_agent_loop.py:79-87](), [spo/estimate_offline_values/eval.sh:41-62]()

---

## Offline Value Estimation Pipeline

SPO relies on a three-phase data flow to initialize the value function and guide Thompson Sampling.

```mermaid
graph LR
    subgraph "Phase 1: Splitting"
        DAPO["DAPO Dataset"]
        Splitter["split_dapo_into_subsets.py"]
        Subsets["subset_N.parquet"]
        DAPO --> Splitter --> Subsets
    end

    subgraph "Phase 2: Estimation"
        EvalScript["eval.sh"]
        MainPPO["spo_main_ppo.py"]
        JSONL["0.jsonl (per subset)"]
        Subsets --> EvalScript --> MainPPO --> JSONL
    end

    subgraph "Phase 3: Merging"
        Merger["merge_offline_values.py"]
        FinalJSON["offline_values.json"]
        JSONL --> Merger --> FinalJSON
    end
    
    FinalJSON -->|"trainer.spo.offline_values"| SPO_Train["SPO Training Loop"]
```

### Key Data Processing Functions
*   **`split_dapo_into_subsets.py`**: Uses `datasets.load_dataset` and `dataset.shard` to break large training files into manageable chunks for parallel processing. [spo/estimate_offline_values/split_dapo_into_subsets.py:43-52]()
*   **`merge_offline_values.py`**: Aggregates JSONL outputs. It uses `concurrent.futures.ThreadPoolExecutor` for fast loading and `random.sample` to cap scores per prompt to the `max_scores_per_prompt` limit (default 8). [spo/estimate_offline_values/merge_offline_values.py:68-104]()

**Sources:** [spo/estimate_offline_values/split_dapo_into_subsets.py:21-52](), [spo/estimate_offline_values/merge_offline_values.py:44-55](), [spo/estimate_offline_values/eval.sh:121-124]()

---

## Tool and Multi-Turn Configuration

SPO supports agentic workflows where the model interacts with tools (e.g., code interpreters). This is configured via `spo_agent.yaml` and implemented in `SPOToolAgentLoop`.

### Multi-Turn Parameters
The `SPOToolAgentLoop` class initializes limits for interactions:
*   `max_user_turns`: Maximum number of user inputs. [spo/agent_loop/spo_tool_agent_loop.py:88]()
*   `max_assistant_turns`: Maximum number of model responses. [spo/agent_loop/spo_tool_agent_loop.py:89]()
*   `max_parallel_calls`: Number of tool calls allowed in one turn. [spo/agent_loop/spo_tool_agent_loop.py:90]()

### Tool Integration
Tools are registered via a YAML configuration (default: `recipe/spo/spo_tool_config.yaml`). The `SPOToolAgentLoop` uses `initialize_tools_from_config` to instantiate tool classes and `initialize_interactions_from_config` for environment interactions.

**Sources:** [spo/agent_loop/spo_tool_agent_loop.py:79-109](), [spo/config/spo_agent.yaml:20-21](), [spo/estimate_offline_values/eval.sh:21]()

---

## Execution Environment

The training environment is strictly defined to ensure compatibility with specific CUDA and `vLLM` versions.

| Requirement | Specification |
|-------------|---------------|
| Python Version | 3.12 |
| CUDA Version | 12.8 |
| vLLM Version | 0.11.0 |
| Flash Attention | 2.7.4.post1 |
| Verl Commit | `d7944c01e63e9eb639c8357648b7958550591158` |

**Sources:** [spo/README.md:26-58](), [spo/environment.yml:22](), [spo/environment.yml:221]()

---

