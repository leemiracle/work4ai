<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 8 vLLM Integration · fetched 2026-11-13 -->

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/vllm_integration.md](docs/source/vllm_integration.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_vllm_client_server.py](tests/test_vllm_client_server.py)
- [tests/testing_utils.py](tests/testing_utils.py)
- [trl/_compat.py](trl/_compat.py)
- [trl/generation/vllm_client.py](trl/generation/vllm_client.py)
- [trl/generation/vllm_generation.py](trl/generation/vllm_generation.py)
- [trl/import_utils.py](trl/import_utils.py)
- [trl/scripts/vllm_serve.py](trl/scripts/vllm_serve.py)

</details>



## Purpose and Scope

The vLLM integration provides accelerated generation for online reinforcement learning methods in TRL. By leveraging vLLM's PagedAttention and optimized inference kernels, it enables significant speedups over standard transformers generation during training. This integration is critical for making online methods like GRPO and RLOO practical at scale.

**Supported vLLM Versions**: `0.22.0` to `0.32.x` [pyproject.toml:90-91](), [trl/import_utils.py:101-115]()

**Supported Trainers**:
- `GRPOTrainer` [docs/source/vllm_integration.md:9-14]()
- `RLOOTrainer` [docs/source/vllm_integration.md:9-14]()
- `OnlineDPOTrainer` (`trl.experimental.online_dpo`) [docs/source/vllm_integration.md:9-14]()

Sources: [docs/source/vllm_integration.md:1-16](), [pyproject.toml:90-94](), [trl/import_utils.py:101-115]()

## Architecture Overview

vLLM can operate in two distinct modes during training, each with different resource allocation strategies: server mode and colocate mode. The core orchestration is handled by `VLLMGeneration` [trl/generation/vllm_generation.py:111](), which delegates to `VLLMClient` [trl/generation/vllm_client.py:27]() when running in server mode or manages the in-process vLLM engine directly in colocate mode.

Diagram: vLLM Integration Architecture & Code Entities
```mermaid
graph TB
    subgraph "Natural Language Space"
        ServerMode[""Server Mode (Separate Process)""`
        ColocateMode[""Colocate Mode (Shared GPU Memory)""`
        Trainer[""RL Training Loop""]
    end

    subgraph "Code Entity Space"
        VLLMGen["VLLMGeneration<br/>trl/generation/vllm_generation.py:111"]
        VLLMClient["VLLMClient<br/>trl/generation/vllm_client.py:27"]
        ServerScript["vllm_serve.py<br/>trl/scripts/vllm_serve.py:27"]
        WeightSync["WeightSyncWorkerExtension<br/>(vLLM Worker)"]
    end

    Trainer -->|"use_vllm=True"| VLLMGen
    VLLMGen -->|"mode='server'"| VLLMClient
    VLLMGen -->|"mode='colocate'"| ServerScript
    VLLMClient -->|"HTTP + NCCL"| ServerScript
    ServerScript --> WeightSync
```
Sources: [docs/source/vllm_integration.md:16-158](), [trl/generation/vllm_generation.py:111-161](), [trl/generation/vllm_client.py:27-64]()

### Mode Comparison

| Aspect | Server Mode | Colocate Mode |
|--------|-------------|---------------|
| **Process** | Separate vLLM process [docs/source/vllm_integration.md:19-22]() | Same process as trainer [trl/generation/vllm_generation.py:127-131]() |
| **GPUs** | Dedicated GPUs (separate from training) [docs/source/vllm_integration.md:19-22]() | Shared GPUs with training [trl/generation/vllm_generation.py:127-131]() |
| **Communication** | HTTP + NCCL [docs/source/vllm_integration.md:131-135]() | Direct in-process calls [trl/generation/vllm_generation.py:127-131]() |
| **Memory** | Independent allocation | Shared allocation (via `gpu_memory_utilization`) [trl/scripts/vllm_serve.py:111-118]() |
| **Setup** | Requires `trl vllm-serve` or `vllm serve` [docs/source/vllm_integration.md:29-36]() | Automatic initialization |
| **Use Case** | Multi-node, dedicated inference GPUs [docs/source/vllm_integration.md:19-22]() | Single node, resource-constrained |
| **Sleep Mode** | Not applicable | Optional weight offloading |

Sources: [docs/source/vllm_integration.md:17-155](), [trl/generation/vllm_generation.py:121-128](), [trl/scripts/vllm_serve.py:111-118]()

## vLLM Server Mode and Weight Synchronization

In server mode, vLLM runs as an independent FastAPI service. The trainer communicates with it over HTTP for generation requests (such as `/v1/completions` or `/inference/v1/generate`) and streams updated model weights into it using NCCL weight synchronization after each optimizer step. 

For comprehensive details on FastAPI endpoints, the `WeightSyncWorkerExtension` worker extension, dual-channel communication, and data parallelism restrictions, see [vLLM Server Mode and Weight Synchronization](#8.1).

Sources: [docs/source/vllm_integration.md:117-122](), [trl/generation/vllm_client.py:45-54](), [trl/scripts/vllm_serve.py:27-150]()

## vLLM Colocate Mode and Memory Management

Colocate mode embeds the vLLM engine inside the training process, sharing the same physical GPUs. This avoids network overhead and separate process management but requires careful balancing of GPU memory between training activations and vLLM's KV cache. It also supports sleep mode offloading to free VRAM during backward passes.

For detailed explanations of shared memory configuration, `vllm_gpu_memory_utilization` tuning, tensor parallelism, and trade-offs, see [vLLM Colocate Mode and Memory Management](#8.2).

Sources: [trl/generation/vllm_generation.py:127-161](), [docs/source/vllm_integration.md:202-230]()

## Async GRPO and Decoupled Generation

To maximize hardware utilization, TRL provides asynchronous rollout and training workflows via `AsyncGRPOTrainer` and `AsyncRolloutWorker`. This decouples generation from backpropagation, allowing vLLM inference to run continuously while the trainer processes optimizer steps.

For full documentation on rollout queues, token-budget dynamic batching, tree packing, staleness filtering, and asynchronous NCCL weight transfer, see [Async GRPO and Decoupled Generation](#8.3).

Sources: [docs/source/vllm_integration.md:3-15](), [trl/generation/vllm_generation.py:111-161]()

## Importance Sampling Correction

When generating completions using vLLM during online reinforcement learning, discrepancies can arise between the logits computed by vLLM and those computed by the training model due to kernel optimizations or quantization. TRL incorporates Importance Sampling (IS) correction to adjust for this divergence and ensure numerical stability. Logprobs returned by vLLM are parsed and aligned with policy logprobs using helpers like `parse_logprobs` and `parse_generate_logprobs`.

Sources: [trl/generation/vllm_client.py:99-159](), [trl/generation/vllm_generation.py:70-100]()

## Troubleshooting

### NCCL Errors: "Same Device Used for Multiple Ranks"
**Error**: `RuntimeError: Attempting to use the same CUDA device (UUID: ...) for multiple distinct roles/ranks`
**Cause**: Server and trainer processes are sharing the same GPU ID.
**Solution**: Ensure separate GPUs are assigned via `CUDA_VISIBLE_DEVICES` for the server and trainer [docs/source/vllm_integration.md:29-36]().

Sources: [docs/source/vllm_integration.md:19-24](), [trl/scripts/vllm_serve.py:82-92]()

### OOM in Colocate Mode
**Error**: `torch.cuda.OutOfMemoryError` during generation.
**Cause**: `gpu_memory_utilization` is set too high, leaving insufficient memory for training activations [trl/scripts/vllm_serve.py:111-118]().
**Solution**: Lower the utilization ratio or enable sleep mode [trl/generation/vllm_generation.py:154-161]().

Sources: [trl/generation/vllm_generation.py:154-161](), [trl/scripts/vllm_serve.py:111-118]()

### Compatibility Patches
TRL applies internal compatibility shims, such as `_patch_vllm_logging` [trl/_compat.py:82-88](), to configure vLLM logging levels and manage version constraints.

Sources: [trl/_compat.py:82-88]()

---

