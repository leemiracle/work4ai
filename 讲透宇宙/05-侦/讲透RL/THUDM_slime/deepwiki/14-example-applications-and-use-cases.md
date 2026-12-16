<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/slime · page 14 Example Applications and Use Cases · fetched 2026-11-13 -->

# Example Applications and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/strands_sglang/README.md](examples/strands_sglang/README.md)
- [examples/strands_sglang/__init__.py](examples/strands_sglang/__init__.py)
- [examples/strands_sglang/generate_with_strands.py](examples/strands_sglang/generate_with_strands.py)
- [examples/strands_sglang/subprocess_interpreter.py](examples/strands_sglang/subprocess_interpreter.py)

</details>



The `slime` framework is designed to be highly extensible, supporting a wide range of RL post-training workflows beyond simple single-turn text generation. This page provides a high-level overview of the concrete example applications included in the codebase, demonstrating how the system bridges high-performance training with complex, domain-specific data generation.

### System Interaction Overview

The following diagram illustrates how the `slime` infrastructure connects high-level application logic (Natural Language Space) to the underlying execution entities (Code Entity Space).

**Bridging Application Logic to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [A1]["Multi-Turn Search Agent (Search-R1)"]
        [B1]["Math Tool Use (ReTool)"]
        [C1]["Multi-Agent System"]
        [D1]["SWE Coding Agent (coding_agent_rl)"]
        [E1]["OpenAI Agent SDK"]
        [F1]["Fully-Async Math RL"]
        [G1]["Delta Weight Sync"]
    end

    subgraph "CodeEntitySpace"
        direction LR
        [SGL]["SGLangEngine (Rollout Server)"]
        [MGT]["MegatronTrainRayActor (Training)"]
        [AA]["AnthropicAdapter (slime.agent.adapters.AnthropicAdapter)"]
        [OA]["OpenAIAdapter (slime.agent.adapters.OpenAIAdapter)"]
        [ARW]["AsyncRolloutWorker (slime.rollout.fully_async_rollout)"]
        [DWS]["DeltaWeightSync (update_weight_mode=delta)"]
        
        subgraph "CustomLogic"
            [SR1]["search-r1/generate_with_search.py"]
            [RT]["retool/generate_with_retool.py"]
            [MA]["multi_agent/agent_system.py"]
            [CA]["coding_agent_rl/generate.py"]
        end
    end

    [A1] --> [SR1]
    [B1] --> [RT]
    [C1] --> [MA]
    [D1] --> [CA]
    [E1] --> [OA]
    [F1] --> [ARW]
    [G1] --> [DWS]

    [SR1] -.->|"Async HTTP /generate"| [SGL]
    [RT] -.->|"execute_predictions"| [SGL]
    [MA] -.->|"post(url, payload)"| [SGL]
    [CA] -.->|"adapter.app (aiohttp)"| [AA]
    [AA] -.->|"SGLang /generate"| [SGL]
    [OA] -.->|"SGLang /generate"| [SGL]
    [ARW] -.->|"generate_and_rm_group"| [SGL]
    [DWS] -.->|"update_weight_transport=disk"| [SGL]
```
Sources: [examples/README.md:1-21]()

---

## Agentic and Multi-Turn Examples

`slime` supports complex agentic workflows where the model interacts with external tools or environments across multiple turns. These examples often utilize the `slime.agent` SDK to build training trajectories from multi-turn conversation data.

*   **Coding-Agent RL**: A sophisticated end-to-end SWE RL workflow where models drive tools inside fresh sandboxes via the `claude-code` CLI [examples/README.md:7-7](). It uses `AnthropicAdapter` to serve an API that the coding agent interacts with, capturing segments for training.
*   **Fully-Async Rollout**: A high-efficiency pattern where a background `AsyncRolloutWorker` maintains a pool of in-flight generations, overlapping rollout with training to maximize GPU utilization [examples/README.md:9-9]().
*   **Search-R1**: A reproduction of Search-R1 featuring multi-turn conversation and tool-calling with local or Google search backends [examples/README.md:18-18]().
*   **Multi-Agent RL**: Workflows involving multiple interacting agents collaborating to solve problems [examples/README.md:13-13]().
*   **Tau-bench**: Training in an agentic multi-turn tool use environment [examples/README.md:20-20]().
*   **Strands-Agents**: Integration example with the Strands-Agents scaffolding framework [examples/README.md:19-19](), bridging SGLang with tools via `strands-sglang` [examples/strands_sglang/README.md:1-20]().

For details, see [Agentic and Multi-Turn Examples](#14.1).

Sources: [examples/README.md:7-20](), [examples/strands_sglang/README.md:1-20]()

---

## VLM and Multimodal Training Examples

The framework provides native support for Vision-Language Models (VLMs), allowing RL scaling for multimodal reasoning tasks.

**Bridging VLM and Tool Execution Workflows to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [V1]["GEO3K VLM Reasoning"]
        [V2]["ReTool Math Solver"]
    end

    subgraph "CodeEntitySpace"
        [RM]["examples/geo3k_vlm/"]
        [RET]["examples/retool/"]
        [SGL]["SGLangEngine"]
        [TRN]["MegatronTrainRayActor"]
    end

    [V1] --> [RM]
    [V2] --> [RET]
    [RM] -.-> [SGL]
    [RET] -.-> [SGL]
    [RM] -.-> [TRN]
```
Sources: [examples/README.md:10-17]()

*   **GEO3K VLM**: Training VLMs on reasoning tasks using multimodal data (single-turn and multi-turn) [examples/README.md:10-11]().
*   **Multimodal Data Processing**: Native handling of vision inputs through standard processing utilities and multimodal key mapping.

For details, see [VLM and Multimodal Training Examples](#14.2).

Sources: [examples/README.md:10-11]()

---

## Low Precision and Quantization Examples

To optimize for large-scale training and high-throughput inference, `slime` includes examples for reduced precision workflows.

*   **FP8 and INT4 Training**: Launch recipes for training and inference in low precision, including specific hardware optimizations [examples/README.md:12-12]().
*   **Weight Conversion**: Tools for converting HuggingFace checkpoints to `torch_dist` format for distributed training.
*   **Reproducibility**: Guide to bitwise experiment reproduction using deterministic modes [examples/README.md:16-16]().

For details, see [Low Precision and Quantization Examples](#14.3).

Sources: [examples/README.md:12-12](), [examples/README.md:16-16]()

---

## On-Policy Distillation and Rollout Correction

On-Policy Distillation (OPD) and rollout correction techniques ensure the training signal remains accurate even as the model evolves.

**OPD Data and Signal Flow**
```mermaid
graph LR
    subgraph "RolloutPhase"
        [STUDENT_SGL]["SGLangEngine (Student)"] -->|"Generates"| [RESP]["Response"]
    end

    subgraph "DistillationSignal"
        [RESP] -->|"Query"| [TEACHER_MGT]["Megatron (Teacher)"]
        [TEACHER_MGT] -->|"Returns"| [LP]["Teacher Log-Probs"]
    end

    subgraph "TrainingPhase"
        [LP] -->|"Loss Signal"| [MGT_ACTOR]["MegatronTrainRayActor"]
        [MGT_ACTOR] -->|"Weight Sync"| [STUDENT_SGL]
    end
```
Sources: [examples/README.md:14-15]()

*   **On-Policy Distillation**: Supporting teacher-student distillation where the teacher provides log-probabilities for student-generated samples [examples/README.md:14-14]().
*   **Rollout Correction**: Algorithmic methods for correcting train-inference mismatch using Trajectory Importance Sampling (TIS) or Model Importance Sampling (MIS) [examples/README.md:21-21]().
*   **Delta Weight Sync**: An advanced weight synchronization mechanism for non-colocated training and inference, shipping only changed bytes between syncs [examples/README.md:15-15]().

For details, see [On-Policy Distillation and Rollout Correction](#14.4).

Sources: [examples/README.md:14-21]()

---

## Tool Use and Code Execution Examples

`slime` provides specialized execution patterns for models that generate and execute code or call external APIs.

*   **ReTool (Math Tool Use)**: Demonstrates tool-enabled generation where a model uses an interpreter to solve math problems [examples/README.md:17-17]().
*   **Sandbox Lifecycle**: Secure execution environments for agent rollouts and code execution tasks.

For details, see [Tool Use and Code Execution Examples](#14.5).

Sources: [examples/README.md:17-17]()

---

