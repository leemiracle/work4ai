<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/sop-monitoring-blueprints · page 3 SOP Inference Blueprint (sop-inference-bp) · fetched 2026-11-22 -->

# SOP Inference Blueprint (sop-inference-bp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentic/ds-sop-skills/README.md](agentic/ds-sop-skills/README.md)
- [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh](agentic/ds-sop-skills/deepstream-sop/references/start_server.sh)

</details>



## Purpose and Scope

The SOP Inference Blueprint (`sop-inference-bp`) provides a production-grade, GPU-accelerated microservice for real-time Standard Operating Procedure (SOP) compliance monitoring [agentic/ds-sop-skills/README.md:3-5](). It combines DeepStream video pipelines, Generic Event Boundary Detection (GEBD) via Triton CAPI [agentic/ds-sop-skills/README.md:18](), Vision-Language Model (VLM) reasoning [agentic/ds-sop-skills/README.md:19](), and deterministic state compliance checks [agentic/ds-sop-skills/README.md:20]() into a unified OpenAI-compatible API service [agentic/ds-sop-skills/README.md:15]().

This page serves as a parent overview. Detailed documentation is maintained in the child sections below.

---

### Diagram: End-to-End Inference Data Flow

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 -->|Input Stream| A["FastAPI Service"]
    sub0 -->|Process Orchestration| B["SOPProcessManager"]
    sub0 -->|Video Stream Processor| C["SOPVideoProcessor"]
    sub0 -->|Event Detection Pipeline| D["ds_3d_action_pipeline.py"]
    sub0 -->|VLM Client Interface| E["vllm_inference.py"]
    sub0 -->|Compliance Verifier| F["missing_number_detector.py"]

    A -->|"API Endpoint"| A1["api_server.py"]
    B -->|"State Controller"| B1["SOPProcessManager"]
    C -->|"Video Chunk Handling"| C1["SOPVideoProcessor"]
    D -->|"GEBD / Triton CAPI"| D1["ds_3d_action_pipeline.py"]
    E -->|"VLM Inference Client"| E1["vllm_inference_client.py"]
    F -->|"Step Checker Logic"| F1["missing_number_detector.py"]

    A1 --> B1 --> C1 --> D1 --> E1 --> F1
```
*Sources: [agentic/ds-sop-skills/README.md:11-25]()*

---

## 3.1. API Server and Request Lifecycle

The inference service exposes an OpenAI-compatible `/v1/chat/completions` endpoint supporting Server-Sent Events (SSE) streaming [agentic/ds-sop-skills/README.md:15](). Requests are managed by `SOPProcessManager` and processed per-sensor via `SOPVideoProcessor`, coordinating multi-source video inputs ranging from file paths to RTSP and Basler cameras [agentic/ds-sop-skills/README.md:11]().

For details, see [API Server and Request Lifecycle](#3.1).

*Sources: [agentic/ds-sop-skills/README.md:11-17]*

---

## 3.2. DeepStream Pipeline and Triton Integration

Video frames are processed through a GStreamer pipeline defined in `ds_3d_action_pipeline.py`, utilizing `nvdspreprocess`, custom inference configs, and Triton CAPI for GPU-accelerated Generic Event Boundary Detection (GEBD) models such as DDM [agentic/ds-sop-skills/README.md:18](). Custom C++ post-processing plugins and TensorRT exports optimize clip extraction.

For details, see [DeepStream Pipeline and Triton Integration](#3.2).

*Sources: [agentic/ds-sop-skills/README.md:18]*

---

## 3.3. VLM Inference and Prompting

Extracted video clips are analyzed by Vision-Language Models (Cosmos Reason 1 or 2) [agentic/ds-sop-skills/README.md:19]() using `vllm_inference.py` or `vllm_inference_client.py`. Prompting templates (`vlm_prompts.txt`) and performance parameters (`VLM_FPS`, `VLM_MAX_PIXELS`) control frame sampling and token overhead.

For details, see [VLM Inference and Prompting](#3.3).

*Sources: [agentic/ds-sop-skills/README.md:19]()*

---

## 3.4. SOP Compliance Checking

Detected actions are verified against defined SOP steps parsed from `actions.json` [agentic/ds-sop-skills/README.md:165-171](). The `sop_step_checker.py` and generated `missing_number_detector.py` identify missing, extra, or misordered steps, accounting for skippable and unordered action groups [agentic/ds-sop-skills/README.md:133-138]().

For details, see [SOP Compliance Checking](#3.4).

*Sources: [agentic/ds-sop-skills/README.md:133-174]*

---

## 3.5. Camera, Streaming Output and Messaging

Hardware and streaming integrations include Basler GigE cameras via the `pylonsrc` plugin (`.pfs` config), optional RTSP re-streaming using CPU/GPU `SW_ENCODER` toggles [agentic/ds-sop-skills/README.md:17](), and Kafka messaging publishers utilizing protobuf schemas for event distribution [agentic/ds-sop-skills/README.md:22]().

For details, see [Camera, Streaming Output and Messaging](#3.5).

*Sources: [agentic/ds-sop-skills/README.md:17-22]*

---

## 3.6. Build, Deployment and Configuration

Microservice packaging relies on multi-stage Dockerfiles, environment variables, bind mounts for Pylon SDK binaries, and `start_server.sh` as the container entrypoint script [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh:22-28](). Orchestration is handled via Docker Compose deployment manifests.

For details, see [Build, Deployment and Configuration](#3.6).

### Diagram: Container Initialization Flow

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]

    sub0 -->|Docker Entrypoint| A["Container Startup"]
    sub0 -->|Python Module Launch| B["API Server Module"]

    A -->|"Shell Execution"| A1["start_server.sh"]
    B -->|"Python Execution"| B1["nvds_action_detector.api_server"]

    A1 --> B1
```
*Sources: [agentic/ds-sop-skills/deepstream-sop/references/start_server.sh:22-28]()*

---

## 3.7. Testing, Evaluation and Latency Benchmarking

Evaluation workflows utilize `evals.json` and API endpoint test suites to validate accuracy. Latency profiling measures Time-To-First-Chunk (TTFC), Chunk-To-Chunk (C2C) latency, and physical camera ingestion delays [agentic/ds-sop-skills/README.md:104-108]().

For details, see [Testing, Evaluation and Latency Benchmarking](#3.7).

*Sources: [agentic/ds-sop-skills/README.md:104-108]*

---

