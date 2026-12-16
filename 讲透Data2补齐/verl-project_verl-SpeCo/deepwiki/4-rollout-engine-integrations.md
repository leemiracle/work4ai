<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-SpeCo · page 4 Rollout Engine Integrations · fetched 2026-11-22 -->

# Rollout Engine Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl_speco/integration/agent_loop_runtime.py](verl_speco/integration/agent_loop_runtime.py)
- [verl_speco/integration/compat.py](verl_speco/integration/compat.py)

</details>



`verl-SpeCo` bridges to external rollout engines to perform speculative decoding while co-training a drafter model. A key design principle of the repository is to keep upstream dependencies like `vLLM` and `SGLang` as import-only, using a "patching philosophy" to inject speculative decoding, hidden state collection, and hot-update logic without modifying the upstream source code [verl_speco/integration/agent_loop_runtime.py:14-23]().

The integration layer ensures that the **Rollout Engine** (running the target model and the draft model) can communicate with the **Drafter Trainer** to receive updated weights and send back drafter samples for the next training iteration [verl_speco/integration/agent_loop_runtime.py:101-107]().

### Integration Architecture

The architecture uses a triangular data flow where the rollout engine is responsible for both generation and data collection. The `SpecoAgentLoopManager` acts as the central coordinator for these runtime patches [verl_speco/integration/agent_loop_runtime.py:40-42]().

| Feature | vLLM Integration | SGLang Integration |
| :--- | :--- | :--- |
| **Supported Algorithms** | EAGLE3, DFLASH, DSPARK | EAGLE3, DFLASH |
| **Patching Mechanism** | `SpecoVLLMColocateWorkerExtension` | `install_upstream_sglang_runtime_bridge` |
| **Weight Updates** | IPC / Shared Memory | HTTP / Loader Sync |
| **Context Management** | `_CURRENT_GLOBAL_STEPS` context | `_sampling_params_with_speco_step` |

Sources: [verl_speco/integration/agent_loop_runtime.py:28-49](), [verl_speco/integration/agent_loop_runtime.py:98-121]()

### Rollout Engine Component Mapping

The following diagram maps the logical rollout engine components to the specific integration entities found in the `verl_speco.integration` namespace.

**Rollout Integration Entities**
```mermaid
graph TD
    subgraph "Rollout Engine (vLLM / SGLang)"
        RE["Rollout Engine Instance"]
        EXT["SpecoVLLMColocateWorkerExtension"]
        REP["SpecoSGLangReplica"]
    end

    subgraph "Context Management"
        ALM["SpecoAgentLoopManager"]
        CGS["_CURRENT_GLOBAL_STEPS"]
        CV["_CURRENT_VALIDATE"]
    end

    RE -->|vLLM Path| EXT
    RE -->|SGLang Path| REP
    EXT --> ALM
    REP --> ALM
    ALM --> CGS
    ALM --> CV

    Sources["Sources: [verl_speco/integration/agent_loop_runtime.py:36-42](), [verl_speco/integration/agent_loop_runtime.py:164-169]()"]
```

### vLLM Runtime Integration

The vLLM integration is the most feature-complete, supporting EAGLE3, DFLASH, and DSPARK. It utilizes a multi-stage patching pipeline to inject the `SpecoVLLMColocateWorkerExtension`. This extension allows the rollout engine to handle IPC-based weight updates and log speculative decoding acceptance metrics. The integration also wraps worker methods like `generate_sequences` to ensure `non_tensor_batch` fields are correctly populated [verl_speco/integration/agent_loop_runtime.py:171-186]().

For details, see [vLLM Runtime Integration](#4.1).

### SGLang Runtime Integration

The SGLang integration uses `install_upstream_sglang_runtime_bridge` to hook into the SGLang runtime lifecycle. It introduces `SpecoSGLangReplica` and a mixin for the HTTP server to facilitate hidden state collection and weight synchronization. It specifically detects SGLang configurations via `_is_sglang_rollout_config` to apply appropriate patches [verl_speco/integration/agent_loop_runtime.py:52-67]().

For details, see [SGLang Runtime Integration](#4.2).

### Agent Loop and Context Synchronization

To maintain the "Co-Training" loop, the `SpecoAgentLoopManager` manages the lifecycle of the rollout. It uses `_speco_context_from_batch` to extract `global_steps` and `validate` flags from the incoming batch metadata, ensuring the rollout engine knows whether to collect drafter features or skip them during validation [verl_speco/integration/agent_loop_runtime.py:151-162]().

**Data Flow: Trainer to Rollout**
```mermaid
graph LR
    subgraph "Drafter Trainer"
        SW["SpecoWorker"]
        DWP["DraftWeightPublishMixin"]
    end

    subgraph "Rollout Runtime Context"
        ALM["SpecoAgentLoopManager"]
        SP["_sampling_params_with_speco_context"]
    end

    SW --> DWP
    DWP -->|"Weight Update"| ALM
    ALM --> SP
    SP -->|"_verl_global_steps"| RolloutEngine["Rollout Engine"]

    Sources["Sources: [verl_speco/integration/agent_loop_runtime.py:98-108](), [verl_speco/integration/agent_loop_runtime.py:151-157]()"]
```

### Supported Versions and Compatibility

Because `verl-SpeCo` relies on specific internal behaviors of `verl`, it includes a compatibility layer in `verl_speco.integration.compat` to verify the environment. It checks for a specific set of `REQUIRED_VERL_API` symbols across modules like `verl.trainer.main_ppo` and `verl.utils.fsdp_utils` [verl_speco/integration/compat.py:40-91]().

*   **verl**: Pinned to version `0.8.0` [verl_speco/integration/compat.py:31]().
*   **Branch**: Targeted at `release/v0.8.0` [verl_speco/integration/compat.py:32]().
*   **Strict Mode**: Can be enforced via `VERL_SPECO_STRICT_VERL` [verl_speco/integration/compat.py:34]().

Sources: [verl_speco/integration/agent_loop_runtime.py:1-208](), [verl_speco/integration/compat.py:1-208]()

---

