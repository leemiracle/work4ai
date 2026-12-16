<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 22 Diffusion and Multimodal Generation (multimodal_gen) · fetched 2026-11-19 -->

# Diffusion and Multimodal Generation (multimodal_gen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/sglang-diffusion/api/cli.mdx](docs/docs/sglang-diffusion/api/cli.mdx)
- [python/sglang/multimodal_gen/benchmarks/bench_serving.py](python/sglang/multimodal_gen/benchmarks/bench_serving.py)
- [python/sglang/multimodal_gen/configs/sample/qwenimage21.py](python/sglang/multimodal_gen/configs/sample/qwenimage21.py)
- [python/sglang/multimodal_gen/runtime/entrypoints/control_requests.py](python/sglang/multimodal_gen/runtime/entrypoints/control_requests.py)
- [python/sglang/multimodal_gen/runtime/entrypoints/diffusion_generator.py](python/sglang/multimodal_gen/runtime/entrypoints/diffusion_generator.py)
- [python/sglang/multimodal_gen/runtime/entrypoints/http_server.py](python/sglang/multimodal_gen/runtime/entrypoints/http_server.py)
- [python/sglang/multimodal_gen/runtime/entrypoints/utils.py](python/sglang/multimodal_gen/runtime/entrypoints/utils.py)
- [python/sglang/multimodal_gen/runtime/managers/gpu_worker.py](python/sglang/multimodal_gen/runtime/managers/gpu_worker.py)
- [python/sglang/multimodal_gen/runtime/managers/progress_reporter.py](python/sglang/multimodal_gen/runtime/managers/progress_reporter.py)
- [python/sglang/multimodal_gen/runtime/managers/scheduler.py](python/sglang/multimodal_gen/runtime/managers/scheduler.py)
- [python/sglang/multimodal_gen/runtime/pipelines_core/executors/pipeline_executor.py](python/sglang/multimodal_gen/runtime/pipelines_core/executors/pipeline_executor.py)
- [python/sglang/multimodal_gen/runtime/pipelines_core/stages/denoising.py](python/sglang/multimodal_gen/runtime/pipelines_core/stages/denoising.py)
- [python/sglang/multimodal_gen/runtime/scheduler_client.py](python/sglang/multimodal_gen/runtime/scheduler_client.py)
- [python/sglang/multimodal_gen/runtime/server_args/server_args.py](python/sglang/multimodal_gen/runtime/server_args/server_args.py)
- [python/sglang/multimodal_gen/runtime/server_warmup.py](python/sglang/multimodal_gen/runtime/server_warmup.py)
- [python/sglang/multimodal_gen/runtime/utils/device_errors.py](python/sglang/multimodal_gen/runtime/utils/device_errors.py)
- [python/sglang/multimodal_gen/runtime/utils/profiler.py](python/sglang/multimodal_gen/runtime/utils/profiler.py)
- [python/sglang/multimodal_gen/runtime/warmup_request_builder.py](python/sglang/multimodal_gen/runtime/warmup_request_builder.py)
- [python/sglang/multimodal_gen/test/unit/test_cfg_parallel_warmup.py](python/sglang/multimodal_gen/test/unit/test_cfg_parallel_warmup.py)
- [python/sglang/multimodal_gen/test/unit/test_diffusion_bcg_padding.py](python/sglang/multimodal_gen/test/unit/test_diffusion_bcg_padding.py)
- [python/sglang/multimodal_gen/test/unit/test_diffusion_generator_errors.py](python/sglang/multimodal_gen/test/unit/test_diffusion_generator_errors.py)
- [python/sglang/multimodal_gen/test/unit/test_dp_routing.py](python/sglang/multimodal_gen/test/unit/test_dp_routing.py)
- [python/sglang/multimodal_gen/test/unit/test_health_warmup_gate.py](python/sglang/multimodal_gen/test/unit/test_health_warmup_gate.py)
- [python/sglang/multimodal_gen/test/unit/test_output_saving.py](python/sglang/multimodal_gen/test/unit/test_output_saving.py)
- [python/sglang/multimodal_gen/test/unit/test_scheduler_client.py](python/sglang/multimodal_gen/test/unit/test_scheduler_client.py)
- [python/sglang/multimodal_gen/test/unit/test_server_args.py](python/sglang/multimodal_gen/test/unit/test_server_args.py)
- [python/sglang/multimodal_gen/test/unit/test_video_encode_preset.py](python/sglang/multimodal_gen/test/unit/test_video_encode_preset.py)

</details>



## Purpose and Scope

SGLang’s `multimodal_gen` package provides a high-throughput serving and generation runtime for diffusion pipelines, focusing on DiT (Diffusion Transformer) models for image and video synthesis. This parent page outlines the high-level architecture, request execution flow, pipeline configurations, and major components of the diffusion framework. Detailed descriptions of runtime execution, model architectures, API specifications, loading pipelines, and testing suites live in the child pages. One-off generation tasks and persistent HTTP serving coordinate through entry points like `http_server.py` and scheduler clients [python/sglang/multimodal_gen/runtime/entrypoints/http_server.py:14-50](), [python/sglang/multimodal_gen/runtime/entrypoints/diffusion_generator.py:102-135]().

Sources: [python/sglang/multimodal_gen/runtime/entrypoints/http_server.py:14-50](), [python/sglang/multimodal_gen/runtime/entrypoints/diffusion_generator.py:102-135]()

## System Architecture Overview

Generation requests enter through OpenAI-compatible HTTP endpoints (`http_server.py`), are translated into configuration classes like `ServerArgs` [python/sglang/multimodal_gen/runtime/server_args/server_args.py:5-20](), and are scheduled by the `Scheduler` [python/sglang/multimodal_gen/runtime/managers/scheduler.py:126-136](). The scheduler delegates model execution to `GPUWorker` [python/sglang/multimodal_gen/runtime/managers/gpu_worker.py:78-88](), which builds components and runs iterative generation loops via core pipelines and stages [python/sglang/multimodal_gen/runtime/pipelines_core/stages/denoising.py:4-15]().

### Diagram: Natural Language Space to Code Entity Space (Request & Execution Path)

This diagram bridges natural language serving concepts to exact code entities within `multimodal_gen`.

```mermaid
flowchart LR
    CLI[""FastAPIHTTPServer""] --> API[""http_server.py""]
    API --> GEN[""DiffGenerator""]
    GEN --> REQ[""ServerArgs""]
    REQ --> SCHED[""Scheduler""]
    SCHED --> WORKER[""GPUWorker""]
    WORKER --> STAGE[""DenoisingStage""]
```
Sources: [python/sglang/multimodal_gen/runtime/entrypoints/http_server.py:14-30](), [python/sglang/multimodal_gen/runtime/entrypoints/diffusion_generator.py:102-135](), [python/sglang/multimodal_gen/runtime/server_args/server_args.py:5-20](), [python/sglang/multimodal_gen/runtime/managers/scheduler.py:126-136](), [python/sglang/multimodal_gen/runtime/managers/gpu_worker.py:78-88](), [python/sglang/multimodal_gen/runtime/pipelines_core/stages/denoising.py:4-15]()

### Diagram: Natural Language Space to Code Entity Space (Configuration & Loading)

This diagram associates user configuration parameters with configuration classes and runtime server arguments.

```mermaid
flowchart LR
    CFG[""ServerArgs""] --> BATCH[""Req""]
    BATCH --> SCHED[""Scheduler""]
    SCHED --> WORKER[""GPUWorker""]
    WORKER --> PIPE[""ComposedPipelineBase""]
```
Sources: [python/sglang/multimodal_gen/runtime/server_args/server_args.py:5-20](), [python/sglang/multimodal_gen/runtime/pipelines_core/schedule_batch.py](), [python/sglang/multimodal_gen/runtime/managers/scheduler.py:126-136](), [python/sglang/multimodal_gen/runtime/managers/gpu_worker.py:78-88](), [python/sglang/multimodal_gen/runtime/pipelines_core/__init__.py]()

---

## 22.1 Diffusion Runtime Architecture

The diffusion runtime coordinates asynchronous requests through `Scheduler` [python/sglang/multimodal_gen/runtime/managers/scheduler.py:126-136]() and executes pipelines using GPU workers (`GPUWorker`) [python/sglang/multimodal_gen/runtime/managers/gpu_worker.py:78-88](). Workers instantiate modular pipelines and drive multi-step diffusion via pipeline stages [python/sglang/multimodal_gen/runtime/pipelines_core/stages/denoising.py:4-15](). Component residency and layerwise offload managers handle memory efficiency across constrained device pools.

For complete details on the worker lifecycle, pipeline composition, memory managers, and platform support, see [Diffusion Runtime Architecture](#22.1).

Sources: [python/sglang/multimodal_gen/runtime/managers/scheduler.py:126-136](), [python/sglang/multimodal_gen/runtime/managers/gpu_worker.py:78-88](), [python/sglang/multimodal_gen/runtime/pipelines_core/stages/denoising.py:4-15]()

---

## 22.2 Supported Diffusion Models and DiT Architectures

SGLang supports a wide variety of state-of-the-art diffusion models—including Flux, WanVideo, Qwen-Image, HunyuanVideo, Z-Image, LTX-2, MoVA, Cosmos3, and MiniMax-H3. Each model family defines tailored pipeline configurations, architecture settings, and dedicated loading rules.

For detailed breakdowns of supported model families, their DiT implementations, layer structures, and attention backends, see [Supported Diffusion Models and DiT Architectures](#22.2).

Sources: [python/sglang/multimodal_gen/runtime/pipelines_core/__init__.py]()

---

## 22.3 Diffusion API, Loading, and LoRA Support

The serving layer provides OpenAI-compatible REST endpoints under `/v1/images` and `/v1/videos` [python/sglang/multimodal_gen/runtime/entrypoints/http_server.py:14-50]() and CLI tools [docs/docs/sglang-diffusion/api/cli.mdx:45-65](). Model configurations, FSDP integration, component loading, quantization options, and LoRA adapter merging are managed via `ServerArgs` and dedicated loaders.

For comprehensive documentation on API request/response structures, weight loading pipelines, quantization schemes, and LoRA support, see [Diffusion API, Loading, and LoRA Support](#22.3).

Sources: [python/sglang/multimodal_gen/runtime/entrypoints/http_server.py:14-50](), [docs/docs/sglang-diffusion/api/cli.mdx:45-65]()

---

## 22.4 Diffusion Testing, Baselines, and CI

The test infrastructure under `multimodal_gen/test/` covers server arguments validation [python/sglang/multimodal_gen/test/unit/test_server_args.py:112-140](), configuration checks [python/sglang/multimodal_gen/test/unit/test_cfg_parallel_warmup.py:1-15](), and BCG padding validations [python/sglang/multimodal_gen/test/unit/test_diffusion_bcg_padding.py:1-40](). Automated workflows verify correctness, performance consistency, and baseline generation matching.

For details on testcase configurations, performance baselines, and CI verification workflows, see [Diffusion Testing, Baselines, and CI](#22.4).

Sources: [python/sglang/multimodal_gen/test/unit/test_server_args.py:112-140](), [python/sglang/multimodal_gen/test/unit/test_cfg_parallel_warmup.py:1-15](), [python/sglang/multimodal_gen/test/unit/test_diffusion_bcg_padding.py:1-40]()

---

