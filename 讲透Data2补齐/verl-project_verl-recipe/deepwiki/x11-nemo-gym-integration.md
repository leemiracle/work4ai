<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page NeMo Gym Integration · fetched 2026-11-22 -->

# NeMo Gym Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nemo_gym/README.rst](nemo_gym/README.rst)
- [nemo_gym/REQUIRED_VERL.txt](nemo_gym/REQUIRED_VERL.txt)
- [nemo_gym/__init__.py](nemo_gym/__init__.py)
- [nemo_gym/agent_loop.py](nemo_gym/agent_loop.py)
- [nemo_gym/config.env.example](nemo_gym/config.env.example)
- [nemo_gym/configs/math.yaml](nemo_gym/configs/math.yaml)
- [nemo_gym/configs/multienv.yaml](nemo_gym/configs/multienv.yaml)
- [nemo_gym/configs/workplace.yaml](nemo_gym/configs/workplace.yaml)
- [nemo_gym/dataset.py](nemo_gym/dataset.py)
- [nemo_gym/replica.py](nemo_gym/replica.py)
- [nemo_gym/server_patch.py](nemo_gym/server_patch.py)
- [nemo_gym/submit_math.sh](nemo_gym/submit_math.sh)
- [nemo_gym/submit_multienv.sh](nemo_gym/submit_multienv.sh)
- [nemo_gym/submit_workplace.sh](nemo_gym/submit_workplace.sh)

</details>



The NeMo Gym integration allows `verl` to train agentic and multi-modal models using the [NVIDIA NeMo Gym](https://github.com/NVIDIA-NeMo/Gym) framework. This recipe enables offline rollout collection and on-policy training (e.g., DAPO, PPO) across complex environments, including math reasoning and workplace assistant tasks `[nemo_gym/README.rst:1-12]()`.

## Architecture Overview

The integration bridges the `verl` RL training loop with NeMo Gym's environment orchestration. It utilizes a custom `AgentLoopManager` to handle multi-turn interactions and a patched vLLM server to ensure token consistency during the rollout process.

### Code-to-System Mapping
The following diagram illustrates how `verl` components interact with NeMo Gym entities.

**System Component Interaction**
```mermaid
graph TD
    subgraph "verl (Natural Language & Code Space)"
        A["NeMoGymJSONLDataset"] -- "provides agent_ref" --> B["NeMoGymAgentLoopManager"]
        B -- "spawns" --> C["NeMoGymvLLMReplica"]
        C -- "manages" --> D["NeMoGymvLLMHttpServer"]
    end

    subgraph "NeMo Gym (Environment Space)"
        E["RunHelper"] -- "orchestrates" --> F["Agent Server"]
        F -- "interacts with" --> G["Resources Server (Tools/Rewards)"]
        D -- "OpenAI API" --> F
    end

    B -- "initializes" --> E
```
**Sources:** `[nemo_gym/agent_loop.py:63-91]()`, `[nemo_gym/replica.py:19-33]()`, `[nemo_gym/dataset.py:21-78]()`.

## Key Components

### 1. NeMoGymAgentLoopManager
Defined in `[nemo_gym/agent_loop.py:63]()`, this class extends `AgentLoopManager` to coordinate the interaction between the policy model (running in vLLM) and the NeMo Gym environments.

*   **Initialization**: During `create`, it initializes LLM servers, applies critical vLLM patches, and starts the NeMo Gym `RunHelper` `[nemo_gym/agent_loop.py:72-91]()`.
*   **Environment Orchestration**: It uses NeMo Gym's `RunHelper` to manage environment lifecycle and `RolloutCollectionHelper` for gathering trajectories `[nemo_gym/agent_loop.py:166-175]()`.
*   **Configuration**: It resolves environment paths using the `$NEMO_GYM_ROOT` environment variable and processes the `agent_loop_config_path` YAML `[nemo_gym/agent_loop.py:97-126]()`.

### 2. NeMoGymJSONLDataset
The `NeMoGymJSONLDataset` class handles the ingestion of training data containing environment-specific metadata `[nemo_gym/dataset.py:21]()`.

*   **agent_ref**: Each row in the dataset must contain an `agent_ref` field, which NeMo Gym uses to route the prompt to the correct environment server `[nemo_gym/dataset.py:56-75]()`.
*   **Extra Info**: It preserves environment-specific fields (like `tools`) in `extra_env_info` to be passed through to the NeMo Gym request `[nemo_gym/dataset.py:58-68]()`.

### 3. vLLM Server Patching
To ensure stability in agentic workflows, `NeMoGymvLLMHttpServer` applies two specific patches via `[nemo_gym/replica.py:20-27]()`:

*   **Retokenization Drift**: `patch_serving_chat_for_nemo_gym` (in `[nemo_gym/server_patch.py:121]()`) addresses mismatches between chat-templated IDs and raw model IDs. It uses `_replace_prefix_tokens` to ensure the assistant's generation prefix is consistent with the model's expected token sequence `[nemo_gym/server_patch.py:20-43]()`.
*   **Thread Safety**: `patch_hermes_tool_parser_thread_safety` (in `[nemo_gym/server_patch.py:131]()`) caches tokenizer results for the Hermes tool parser to prevent `RuntimeError: Already borrowed` during concurrent vLLM requests `[nemo_gym/server_patch.py:147-173]()`.

## Multi-Environment Training

Multi-environment training is achieved by blending datasets from different tasks. The `agent_ref` field in each data row acts as a router.

**Multi-Environment Data Flow**
```mermaid
sequenceDiagram
    participant D as NeMoGymJSONLDataset
    participant ALM as NeMoGymAgentLoopManager
    participant V as vLLM Server (Patched)
    participant NG as NeMo Gym Environment

    D->>ALM: Row with agent_ref="math_task"
    ALM->>V: Request Generation
    V->>ALM: Tokenized Response
    ALM->>NG: Route to Math Resource Server
    NG->>ALM: Reward & Next State
    
    D->>ALM: Row with agent_ref="workplace_task"
    ALM->>NG: Route to Workplace Assistant
```
**Sources:** `[nemo_gym/README.rst:145-170]()`, `[nemo_gym/dataset.py:56-78]()`.

### Configuration
Training requires a configuration YAML that specifies the `nemo_gym_root` and the list of `config_paths` for all involved environments (e.g., `vllm_model`, `math_with_judge`, `workplace_assistant`) `[nemo_gym/README.rst:151-160]()`.

Example `nemo_gym` config block:
```yaml
nemo_gym:
  nemo_gym_root: $NEMO_GYM_ROOT
  config_paths:
    - $NEMO_GYM_ROOT/responses_api_models/vllm_model/configs/vllm_model_for_training.yaml
    - $NEMO_GYM_ROOT/resources_servers/math_with_judge/configs/math_with_judge.yaml
```
**Sources:** `[nemo_gym/configs/math.yaml:1-6]()`.

## Usage and Launching

Training is typically launched via Slurm scripts that set up a Ray cluster and install the necessary `nemo-gym` dependencies inside the container.

### Slurm Submission
The submission scripts (e.g., `submit_math.sh`, `submit_workplace.sh`) perform the following:
1.  **Environment Setup**: Export `VERL_ROOT` and `NEMO_GYM_ROOT` `[nemo_gym/submit_math.sh:17-22]()`.
2.  **Ray Cluster**: Start a Ray head and worker nodes `[nemo_gym/submit_math.sh:40-59]()`.
3.  **Dependency Injection**: Install `nemo-gym` on the head node at runtime `[nemo_gym/submit_math.sh:75-79]()`.
4.  **Trainer Invocation**: Run `verl.trainer.main_ppo` with the custom dataset and agent loop manager `[nemo_gym/submit_math.sh:99-105]()`.

### Primary CLI Arguments
To enable the integration, the following overrides are required in the training command:
*   `+data.custom_cls.path=recipe/nemo_gym/dataset.py`
*   `+data.custom_cls.name=NeMoGymJSONLDataset`
*   `+actor_rollout_ref.rollout.agent.agent_loop_manager_class=recipe.nemo_gym.agent_loop.NeMoGymAgentLoopManager`
*   `+actor_rollout_ref.rollout.agent.agent_loop_config_path=/path/to/configs/task.yaml`

**Sources:** `[nemo_gym/README.rst:136-144]()`, `[nemo_gym/submit_math.sh:104-105]()`.

---

