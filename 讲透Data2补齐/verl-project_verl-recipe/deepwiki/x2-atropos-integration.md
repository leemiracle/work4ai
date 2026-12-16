<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Atropos Integration · fetched 2026-11-22 -->

# Atropos Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atropos/README.md](atropos/README.md)
- [atropos/__init__.py](atropos/__init__.py)
- [atropos/atropos_client.py](atropos/atropos_client.py)
- [atropos/atropos_data.py](atropos/atropos_data.py)
- [atropos/atropos_ray_trainer.py](atropos/atropos_ray_trainer.py)
- [atropos/config/atropos_trainer.yaml](atropos/config/atropos_trainer.yaml)
- [atropos/generate_proxy.py](atropos/generate_proxy.py)
- [atropos/main_atropos.py](atropos/main_atropos.py)
- [atropos/run_atropos.sh](atropos/run_atropos.sh)
- [atropos/tests/__init__.py](atropos/tests/__init__.py)
- [atropos/tests/test_atropos_client.py](atropos/tests/test_atropos_client.py)
- [atropos/tests/test_atropos_data.py](atropos/tests/test_atropos_data.py)
- [atropos/tests/test_generate_proxy.py](atropos/tests/test_generate_proxy.py)

</details>



The Atropos integration allows the `verl` framework to train models using the **Atropos** reinforcement learning environment ecosystem. In this architecture, rollout generation and reward scoring are decoupled from the core training loop and managed by external Atropos environments. The `verl` trainer acts as a consumer that polls pre-scored batches via a Trajectory API and performs updates using Group Relative Policy Optimization (GRPO).

### Overview and Scope

The Atropos integration provides an environment-agnostic design where any Atropos-compatible environment (e.g., MATH, GSM8K, Tool-Calling) can be used without modifying the trainer code [atropos/README.md:3-5](). The system utilizes a proxy mechanism to bridge the communication between Atropos environments (which expect OpenAI-compatible or legacy Atropos API formats) and `verl`'s internal vLLM rollout engines [atropos/generate_proxy.py:1-6]().

---

### System Architecture

The integration consists of four primary components working in a coordinated loop:
1.  **Atropos Trajectory API**: A buffer that stores `ScoredData` pushed by the environment [atropos/README.md:13-14]().
2.  **verl Trainer (`RayAtroposTrainer`)**: A specialized GRPO trainer that polls the API and executes FSDP-based updates [atropos/atropos_ray_trainer.py:32-39]().
3.  **Generate Proxy**: A CPU-only service that translates requests and manages the "drain" state during training transitions [atropos/generate_proxy.py:8-15]().
4.  **Atropos Environment**: The logic that defines the task, interacts with the proxy for rollouts, and scores responses [atropos/README.md:23-24]().

#### Data Flow and Component Interaction

The following diagram illustrates the interaction between the Natural Language Space (Environment/User tasks) and the Code Entity Space.

**Diagram: Atropos Integration Data Flow**
```mermaid
sequenceDiagram
    participant Env as "Atropos Environment (e.g. gsm8k_server.py)"
    participant Proxy as "generate_proxy.py (FastAPI)"
    participant Trainer as "RayAtroposTrainer (verl)"
    participant API as "Atropos Trajectory API (run-api)"
    participant vLLM as "verl vLLM Replicas"

    Note over Env, vLLM: Generation Phase
    Env->>Proxy: POST /v1/chat/completions
    Proxy->>vLLM: Forward to internal vLLM address
    vLLM-->>Proxy: Return Tokens + Logprobs
    Proxy-->>Env: Return Translated Response
    Env->>Env: Score Trajectory
    Env->>API: Push ScoredData

    Note over Trainer, API: Training Phase
    Trainer->>API: poll_batch() via AtroposClient
    API-->>Trainer: Return ScoredData list
    Trainer->>Proxy: POST /pause (Drain in-flight)
    Trainer->>vLLM: sleep_replicas()
    Trainer->>Trainer: FSDP Actor Update (GRPO)
    Trainer->>vLLM: wake_replicas() & update_weights()
    Trainer->>Proxy: POST /resume
```
**Sources:** [atropos/README.md:9-26](), [atropos/generate_proxy.py:8-15](), [atropos/atropos_ray_trainer.py:140-180](), [atropos/atropos_client.py:76-93]()

---

### Implementation Details

#### 1. Generate Proxy (`generate_proxy.py`)
The proxy acts as an intermediary to handle three request formats: legacy Atropos `/generate`, OpenAI `/v1/completions`, and OpenAI `/v1/chat/completions` [atropos/generate_proxy.py:1-6](). 

Key features include:
*   **Drain Support**: The trainer calls `/pause` before sleeping vLLM replicas to prevent CUDA errors from freed GPU memory during active generation [atropos/generate_proxy.py:8-10]().
*   **Round-Robin Backend**: In multi-GPU setups, the proxy distributes requests across all internal vLLM server addresses [atropos/generate_proxy.py:14-15]().
*   **Lifespan Management**: Uses `asynccontextmanager` to manage `httpx.AsyncClient` and `asyncio.Event` for pausing [atropos/generate_proxy.py:54-61]().

**Sources:** [atropos/generate_proxy.py:8-21](), [atropos/generate_proxy.py:46-52]()

#### 2. Atropos Data Conversion (`atropos_data.py`)
The `scored_data_to_dataproto` function converts the raw dictionary format from the Atropos API into `verl.DataProto` objects required by the trainer [atropos/atropos_data.py:28-33]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Padding** | Prompts are left-padded; responses are right-padded [atropos/atropos_data.py:71-75](). |
| **Masking** | `-100` is used for prompt tokens in the mask to identify response start [atropos/atropos_data.py:20-25](). |
| **UIDs** | All sequences in a GRPO group share the same `group_uid` for advantage calculation [atropos/atropos_data.py:51-52](). |
| **Advantages** | Supports optional per-token advantages provided by the environment [atropos/atropos_data.py:101-108](). |

**Sources:** [atropos/atropos_data.py:1-9](), [atropos/atropos_data.py:83-94]()

#### 3. Training Loop (`RayAtroposTrainer`)
The `RayAtroposTrainer` subclasses `RayPPOTrainer` and overrides the `fit()` method to replace the internal rollout generation with API polling [atropos/atropos_ray_trainer.py:32-39]().

**Diagram: RayAtroposTrainer Fit Logic**
```mermaid
graph TD
    subgraph "fit() Loop [atropos_ray_trainer.py]"
        A["poll_batch() from Atropos API"] --> B["scored_data_to_dataproto()"]
        B --> C["proxy.pause() & sleep_replicas()"]
        C --> D["Compute LogProbs (Actor Forward)"]
        D --> E["compute_advantage() (GRPO)"]
        E --> F["actor.update() (FSDP)"]
        F --> G["wake_replicas() & update_weights()"]
        G --> H["proxy.resume()"]
        H --> A
    end
    
    subgraph "Data Entities"
        B1["ScoredData (Dict)"]
        B2["DataProto (Tensors)"]
    end
    
    B1 -.-> B
    B -.-> B2
```
**Sources:** [atropos/atropos_ray_trainer.py:140-190](), [atropos/atropos_ray_trainer.py:200-220]()

---

### Configuration and Launch

Training is orchestrated via `run_atropos.sh`, which manages the lifecycle of the API, the trainer, the proxy, and the environment [atropos/run_atropos.sh:6-11]().

#### Key Configuration Parameters
Parameters are managed via Hydra, extending the base `ppo_trainer` [atropos/config/atropos_trainer.yaml:17-19]().

*   `atropos.api_url`: Connection string for the trajectory API [atropos/config/atropos_trainer.yaml:23]().
*   `trainer.total_training_steps`: Required because there is no static dataset to infer step count [atropos/config/atropos_trainer.yaml:40]().
*   `algorithm.adv_estimator`: Set to `grpo` by default [atropos/config/atropos_trainer.yaml:31]().
*   `reward_model.enable`: Set to `false` as rewards are external [atropos/config/atropos_trainer.yaml:35]().

#### Environment Variables
The launch script uses several environment variables to control the training session:
*   `ATROPOS_ENV`: The Atropos environment module (e.g., `gsm8k_server`) [atropos/run_atropos.sh:30]().
*   `READY_FILE`: A temporary file used to communicate internal vLLM addresses from the trainer to the proxy [atropos/run_atropos.sh:39]().
*   `GROUP_SIZE`: The number of responses per prompt for GRPO [atropos/run_atropos.sh:36]().

**Sources:** [atropos/run_atropos.sh:25-52](), [atropos/main_atropos.py:16-19](), [atropos/atropos_ray_trainer.py:114-130]()

---

