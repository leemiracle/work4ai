<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 11 Dynamo Rollout Backend · fetched 2026-11-22 -->

# Dynamo Rollout Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dynamo/README.md](dynamo/README.md)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/config/dynamo_trainer.yaml](dynamo/config/dynamo_trainer.yaml)
- [dynamo/dynamo_agent_loop.py](dynamo/dynamo_agent_loop.py)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)
- [dynamo/main_dynamo.py](dynamo/main_dynamo.py)
- [dynamo/register.py](dynamo/register.py)

</details>



The Dynamo Rollout Backend is a high-performance, community-contributed integration for NVIDIA Dynamo within the `verl` framework. It provides a first-class asynchronous rollout backend alongside `vllm`, `sglang`, and `trtllm`, specifically optimized for disaggregated frontend/worker topologies and KV-cache-aware routing.

## Overview

Dynamo operates as a logical rollout endpoint through a master `dynamo.frontend`. Unlike the standard `vllm` backend which relies on `verl`'s `GlobalRequestLoadBalancer`, Dynamo manages its own internal request routing via a specialized KV router. This architecture is designed to significantly improve prefix-cache hit rates during RL rollout steps.

### System Architecture

The integration utilizes a single Ray actor per node, the `DynamoHttpServer`, which manages the Dynamo stack as subprocesses. Notably, this actor does not reserve its own GPUs; instead, it forwards `CUDA_VISIBLE_DEVICES` to `dynamo.vllm` shards, which share GPUs with the colocated trainer workers via CUDA-IPC.

**Dynamo Component Interaction**
```mermaid
graph TD
    subgraph "verl Trainer Node"
        [Trainer_Rank_N] -- "HTTP chat/completions" --> [ServerAdapter]
        [Trainer_Rank_N] -- "Control RPC (ZMQ)" --> [DynamoHttpServer]
    end

    subgraph "Dynamo Stack (Subprocesses)"
        [ServerAdapter] -- "HTTP" --> [Dynamo_Frontend]
        [Dynamo_Frontend] -- "KV-aware Routing" --> [Dynamo_vLLM_Workers]
        [DynamoHttpServer] -- "Watchdog/Lifecycle" --> [Dynamo_Frontend]
        [DynamoHttpServer] -- "Watchdog/Lifecycle" --> [Dynamo_vLLM_Workers]
        [Service_Discovery] -- "etcd/NATS" --> [Dynamo_Frontend]
        [Service_Discovery] -- "etcd/NATS" --> [Dynamo_vLLM_Workers]
    end

    [Dynamo_vLLM_Workers] -- "CUDA IPC / ZMQ Weights" --> [Trainer_Rank_N]
```
Sources: `[dynamo/README.md:24-39]()`, `[dynamo/dynamo_async_server.py:31-31]()`

### Key Components

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `DynamoHttpServer` | `[dynamo/dynamo_async_server.py:31-31]()` | Ray actor (1 per node) that spawns and monitors the Dynamo stack. |
| `ServerAdapter` | `[dynamo/dynamo_rollout.py:53-53]()` | Per-rank client facilitating generation and weight sync control. |
| `DynamoLLMServerManager` | `[dynamo/dynamo_agent_loop.py:107-107]()` | Manages the shared worker pool and bypasses standard load balancing. |
| `DynamoThunderAgentReplica` | `[dynamo/dynamo_thunderagent.py:114-114]()` | Extension providing program-aware routing and session management. |
| `_ROLLOUT_REGISTRY` | `[dynamo/register.py:7-18]()` | Entry point for registering "dynamo" as a valid rollout backend. |

Sources: `[dynamo/README.md:47-57]()`, `[dynamo/register.py:1-39]()`

## Architecture and Components
The Dynamo backend utilizes a hybrid engine mode where `verl`'s `AgentLoop` execution model is maintained while the rollout server is replaced by a Dynamo deployment. Communication is split between HTTP for generation requests and ZMQ for control operations (e.g., `update_weights`, `sleep`, `wake`).

For details, see [Architecture and Components](#11.1).

## ThunderAgent and KV-Aware Routing
ThunderAgent is a specialized extension that introduces program-aware scheduling. It uses a `program_scope` context manager to bind multiple turns of an agent loop to a single Dynamo session. This enables the KV-aware router to optimize cache locality across turns, resulting in significant performance gains (up to 2.40x speedup at high concurrency).

**Request Routing Flow**
```mermaid
sequenceDiagram
    participant AL as DynamoAgentLoopWorker
    participant DM as DynamoServerManager
    participant DF as Dynamo_Frontend
    participant KV as KV_Aware_Router
    participant W as Dynamo_vLLM_Worker

    AL->>DM: program_scope(session_id)
    DM->>DF: generate(prompt_ids, session_id)
    DF->>KV: Route by Session/Prefix
    KV->>W: Assign to Worker with KV-Cache
    W-->>AL: TokenOutput
```
Sources: `[dynamo/dynamo_agent_loop.py:59-104]()`, `[dynamo/dynamo_thunderagent.py:158-166]()`

For details, see [ThunderAgent and KV-Aware Routing](#11.2).

## Configuration and Deployment
Configuration is handled via Hydra, primarily through `dynamo_trainer.yaml`. Users enable the backend by setting `actor_rollout_ref.rollout.name=dynamo`. Advanced settings like `router_mode`, `kv_offload_backend` (Mooncake/FlexKV), and `frontend_http_port` are defined under `engine_kwargs.dynamo`.

For details, see [Configuration and Deployment](#11.3).

## Performance Benchmarks
The Dynamo backend is designed for high-concurrency RL training. Internal benchmarks demonstrate a throughput increase as concurrency grows, leveraging disaggregated KV-cache management.

| Metric | vLLM (Native) | Dynamo (KV-Aware) | Speedup |
| :--- | :--- | :--- | :--- |
| Throughput (Concurrency 512) | 1.0x | 2.40x | 2.40x |

Sources: `[dynamo/README.md:11-14]()`, `[dynamo/assets/thunderagent_speedup.png:1-1]()`

---

