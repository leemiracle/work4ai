<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 7 Scripts and Smoke Tests · fetched 2026-11-22 -->

# Scripts and Smoke Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/client_fake_backend_smoke.py](scripts/client_fake_backend_smoke.py)
- [scripts/client_qwen_dpo_smoke.py](scripts/client_qwen_dpo_smoke.py)
- [scripts/client_qwen_grpo_smoke.py](scripts/client_qwen_grpo_smoke.py)
- [scripts/client_qwen_ppo_smoke.py](scripts/client_qwen_ppo_smoke.py)
- [scripts/client_scenarios.py](scripts/client_scenarios.py)
- [scripts/server_smoke.py](scripts/server_smoke.py)

</details>



The `scripts/` directory contains the end-to-end testing infrastructure for the `verl-mint` project. It implements a **two-tier smoke testing pattern**:
1.  **Server-Side Smoke Launchers**: These scripts initialize a local FastAPI application instance with specific backend configurations (e.g., Fake, Qwen, or veRL) and run them in a background thread.
2.  **Client-Side Smoke Scenarios**: These scripts use the `mint.ServiceClient` SDK to execute training and inference workloads against the running server, verifying the entire network and service stack.

### Two-Tier Testing Architecture

The interaction between the server and client scripts allows for verifying complex RL workflows (like GRPO or PPO) without needing a full production cluster.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Server Launcher** | Spins up `uvicorn` with a `MintService` | `scripts/server_smoke.py` [scripts/server_smoke.py:37-49]() |
| **Client Scenario** | Executes SDK calls (create client, forward, optim, save) | `scripts/client_scenarios.py` [scripts/client_scenarios.py:80-120]() |
| **CLI Wrapper** | Simple entry point for specific model/backend combos | `scripts/client_qwen_grpo_smoke.py` [scripts/client_qwen_grpo_smoke.py:8-23]() |

#### Smoke Test Sequence Diagram
This diagram illustrates how a typical smoke test bridges the "Natural Language Space" (the test intent) to the "Code Entity Space" (the actual functions and classes invoked).

```mermaid
sequenceDiagram
    participant CLI as "smoke_qwen_sft.py"
    participant ST as "ServerThread (server_smoke.py)"
    participant MS as "MintService (verl_mint.service)"
    participant CS as "client_scenarios.py"
    participant SDK as "ServiceClient (mint.sdk)"

    CLI->>ST: Start with qwen_app()
    ST->>MS: Initialize LocalStorageRepo
    CLI->>CS: run_qwen_sft_smoke(url)
    CS->>SDK: create_lora_training_client()
    SDK->>MS: POST /v1/training/create
    CS->>SDK: forward_backward(tiny_sft_datum)
    SDK->>MS: POST /v1/training/forward_backward
    MS-->>CS: Return TrainOpResult
```
Sources: [scripts/server_smoke.py:37-49](), [scripts/server_smoke.py:180-200](), [scripts/client_scenarios.py:121-165](), [scripts/client_scenarios.py:9-10]()

---

### Server-Side Smoke Scripts

The server-side infrastructure is centered around `server_smoke.py`, which provides the `ServerThread` class for managing `uvicorn` instances programmatically. It includes factory functions to create different application flavors:
*   `fake_app`: Uses `FakeTrainingBackend` and `FakeInferenceBackend` for fast contract validation [scripts/server_smoke.py:157-177]().
*   `qwen_app`: Initializes `QwenSFTTrainingBackend` and `QwenTextInferenceBackend` for local single-GPU testing [scripts/server_smoke.py:180-200]().
*   `verl_app` & `verl_ppo_app`: Sets up the veRL-based backends for distributed RL testing.

For details on server lifecycle management and backend factory functions, see [Server-Side Smoke Scripts](#7.1).

### Client-Side Smoke Scripts and Scenarios

The client-side logic is decoupled from the server to ensure the `mint` SDK remains a clean, standalone dependency. `client_scenarios.py` defines the core test logic for different training regimes:
*   `run_fake_contract_smoke`: Verifies the basic lifecycle: model creation -> forward/backward -> optimizer step -> save/load state [scripts/client_scenarios.py:80-120]().
*   `run_qwen_grpo_smoke`: Tests the Group Relative Policy Optimization (GRPO) flow, including multi-sample reward processing [scripts/client_scenarios.py:167-202]().
*   `run_qwen_sft_smoke`: Validates Supervised Fine-Tuning with LoRA and sampling handoffs [scripts/client_scenarios.py:121-165]().

The directory also contains thin CLI wrappers like `client_qwen_ppo_smoke.py` which provide a standard interface for external callers [scripts/client_qwen_ppo_smoke.py:8-23]().

For details on SDK usage patterns and data building helpers, see [Client-Side Smoke Scripts and Scenarios](#7.2).

---

### Data Building and Contracts

Smoke tests utilize helper functions to construct the complex `types.Datum` objects required by the API. This ensures that the JSON payloads sent by the client correctly match the expected `schemas.py` on the server.

| Helper Function | Purpose | Key Fields |
| :--- | :--- | :--- |
| `tiny_sft_datum` | Minimal SFT input | `target_tokens`, `loss_mask` [scripts/client_scenarios.py:21-29]() |
| `_rl_datum` | PPO/GRPO experience | `reward`, `advantages`, `old_logprobs` [scripts/client_scenarios.py:31-56]() |
| `_dpo_datum` | Preference pair input | `pair_id`, `role`, `reference_logprobs` [scripts/client_scenarios.py:59-77]() |

#### Model Input to Token Mapping
This diagram shows how natural language concepts (tokens/inputs) are mapped to code entities used in the smoke scripts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["'The prompt text'"]
        Target["'The expected output'"]
    end

    subgraph "Code Entity Space"
        MI["types.ModelInput"]
        ETC["types.EncodedTextChunk"]
        TD["types.TensorData"]
        DT["types.Datum"]
    end

    Prompt --> ETC
    ETC --> MI
    Target --> TD
    MI --> DT
    TD --> DT
```
Sources: [scripts/client_scenarios.py:13-19](), [scripts/client_scenarios.py:21-29]()

### Related Pages
- [Server-Side Smoke Scripts](#7.1) — Detailed documentation of `server_smoke.py` and backend factories.
- [Client-Side Smoke Scripts and Scenarios](#7.2) — Detailed documentation of `client_scenarios.py` and the MinT SDK surface.

---

