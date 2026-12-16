<!-- source: DeepWiki mcp.deepwiki.com · repo MakazhanAlpamys/Soup · page 3 Layer Streaming (VRAM-Efficient Training) · fetched 2026-11-19 -->

# Layer Streaming (VRAM-Efficient Training)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/gate-h100-validation.md](benchmarks/gate-h100-validation.md)
- [benchmarks/probe-v0.73.0-what-bounds-streaming.md](benchmarks/probe-v0.73.0-what-bounds-streaming.md)
- [docs/performance-and-quantization.md](docs/performance-and-quantization.md)
- [docs/training.md](docs/training.md)
- [src/soup_cli/__init__.py](src/soup_cli/__init__.py)
- [src/soup_cli/commands/train.py](src/soup_cli/commands/train.py)
- [src/soup_cli/config/schema.py](src/soup_cli/config/schema.py)
- [src/soup_cli/trainer/sft.py](src/soup_cli/trainer/sft.py)
- [src/soup_cli/trainer/stream_setup.py](src/soup_cli/trainer/stream_setup.py)
- [src/soup_cli/utils/layer_shard.py](src/soup_cli/utils/layer_shard.py)
- [src/soup_cli/utils/layer_stream.py](src/soup_cli/utils/layer_stream.py)
- [src/soup_cli/utils/layer_stream_runtime.py](src/soup_cli/utils/layer_stream_runtime.py)
- [src/soup_cli/utils/liger.py](src/soup_cli/utils/liger.py)
- [tests/test_stream_multi_gpu_guard.py](tests/test_stream_multi_gpu_guard.py)
- [tests/test_v07200.py](tests/test_v07200.py)
- [tests/test_v07202.py](tests/test_v07202.py)

</details>



Layer Streaming is a subsystem in Soup designed to enable the fine-tuning of large language models (LLMs) on consumer-grade hardware with limited VRAM. By decoupling the frozen base model from the trainable adapters, Soup can stream model weights from host RAM (or NVMe disk) into a small, pre-allocated VRAM buffer pool one decoder layer at a time [src/soup_cli/utils/layer_stream.py:12-15]().

This approach bounds peak VRAM consumption by the size of a single decoder layer rather than the entire model, allowing models like Llama-3.1-8B to be fine-tuned on GPUs with as little as 4 GB of VRAM when combined with 4-bit quantization [docs/training.md:7-13]().

## Core Concept: The RAM/Disk Tier Model

The streaming engine operates on a tiered storage model to balance performance and hardware constraints. The system automatically selects the best "source" for model weights based on available system resources [src/soup_cli/utils/layer_stream.py:31-38]().

| Tier | Source | Description |
| :--- | :--- | :--- |
| **RAM** | System Memory | The base model is held in CPU RAM and page-locked for high-speed transfer to the GPU. |
| **Disk** | NVMe/SSD | Weights are memory-mapped from disk shards, used when model size exceeds ~70% of free system RAM. |
| **VRAM** | GPU Memory | A small pool of `stream_buffers` (default 2) holds the active layers during the forward and backward passes. |

### System Data Flow and Entities

The following diagram illustrates how the natural language concept of "streaming" maps to specific code entities and data structures within the `soup_cli` package.

**Layer Streaming Entity Mapping**
```mermaid
graph TD
    subgraph "Host Space (RAM/Disk)"
        A["Checkpoint Shards (.safetensors)"] 
        B["LayerShardIndex"]
    end

    subgraph "Streaming Engine (Code Entities)"
        C["StreamingSetupMixin"]
        D["build_streamed_model"]
        E["LayerBufferPool"]
        F["StreamPrefetcher"]
    end

    subgraph "GPU Space (VRAM)"
        G["Stream Buffers (Pooled VRAM)"]
        H["Trainable LoRA Adapters (Resident)"]
    end

    A -->|"shard_checkpoint()"| B
    B -->|"build_stream_plan()"| C
    C -->|"initializes"| E
    D -->|"wraps layers with"| F
    F -->|"DMA Transfer"| G
    G -->|"Forward/Backward"| H
```
Sources: [src/soup_cli/utils/layer_stream.py:8-16](), [src/soup_cli/utils/layer_stream_runtime.py:1-17]()

## Architecture and Implementation

The implementation relies on a "double-read" mechanism. During a training step, each layer is read once during the forward pass and once during the backward pass [src/soup_cli/utils/layer_stream_runtime.py:6-13](). To maintain performance, a `StreamPrefetcher` asynchronously loads the next required layer into the `LayerBufferPool` while the GPU computes the current layer.

### Key Components
- **`StreamingSetupMixin`**: A mixin applied to trainer wrappers (like `SFTTrainerWrapper`) to inject streaming logic into the training lifecycle [src/soup_cli/trainer/sft.py:165-183]().
- **NF4 Bit-Exactness**: The system supports 4-bit NormalFloat (NF4) quantization, ensuring that streamed weights produce logits identical to a resident model [benchmarks/gate-h100-validation.md:37-41]().
- **PEFT Integration**: Trainable parameters (LoRA) remain resident in VRAM, while the `StreamPrefetcher` manages the underlying frozen base weights [src/soup_cli/utils/layer_stream.py:12-15]().

For a deep dive into the runtime implementation, see [Layer Streaming Architecture](#3.1).

## Planning and VRAM Estimation

Before training begins, Soup performs a "pre-flight" check using the `LayerStreamPlanner`. This component forecasts the peak VRAM and expected throughput without requiring the heavy training stack (torch/transformers) to be loaded [src/soup_cli/utils/layer_stream.py:1-6]().

**VRAM Forecasting Logic**
```mermaid
graph TD
    subgraph "Logic: build_stream_plan()"
        P1["[OPTIMIZER_BYTES_PER_PARAM] * adapter_params"]
        P2["[LOGITS_BYTES_PER_ELEMENT] * (vocab * tokens)"]
        P3["[LayerBufferPool] * max_layer_bytes"]
        P4["[VRAM_CONSTANT_OFFSET]"]
    end

    subgraph "Code: utils/layer_stream.py"
        V1["estimate_stream_peak_vram()"]
        V2["forecast_stream_throughput()"]
    end

    P1 & P2 & P3 & P4 --> V1
    V1 --> V2
```
Sources: [src/soup_cli/utils/layer_stream.py:86-143]()

The planner accounts for:
- **Logits Retention**: Memory consumed by the logits and loss calculation, which can be significant for large-vocabulary models [src/soup_cli/utils/layer_stream.py:86-131]().
- **Optimizer State**: VRAM for adapter gradients and Adam states [src/soup_cli/utils/layer_stream.py:135-139]().

For details on how checkpoints are prepared and VRAM is calculated, see [Checkpoint Sharding and VRAM Estimation](#3.2).

## Validation and Performance

The streaming subsystem has been validated on hardware ranging from 4 GB RTX 3050 Laptops to 8x H100 clusters [benchmarks/gate-h100-validation.md:8-12](). 

Key findings include:
- **Bit-Exactness**: Confirmed forward-pass bit-exactness up to 72B models [benchmarks/gate-h100-validation.md:37-41]().
- **Throughput**: Throughput is typically bound by host-to-device (PCIe) transfer speeds rather than GPU compute [benchmarks/gate-h100-validation.md:53-57]().
- **Correctness**: A critical defect related to `bitsandbytes` buffer aliasing was identified and repaired in v0.73.0, ensuring backward-pass gradient exactness [benchmarks/gate-h100-validation.md:60-70]().

For detailed benchmarks and validation logs, see [H100 Validation and Performance Benchmarks](#3.3).

## Child Pages
- [Layer Streaming Architecture](#3.1)
- [Checkpoint Sharding and VRAM Estimation](#3.2)
- [H100 Validation and Performance Benchmarks](#3.3)

---

