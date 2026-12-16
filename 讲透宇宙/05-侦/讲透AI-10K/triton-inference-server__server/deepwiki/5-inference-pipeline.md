<!-- source: DeepWiki mcp.deepwiki.com · repo triton-inference-server/server · page 5 Inference Pipeline · fetched 2026-11-19 -->

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user_guide/response_cache.md](docs/user_guide/response_cache.md)
- [qa/L0_batcher/batcher_test.py](qa/L0_batcher/batcher_test.py)
- [qa/L0_batcher/test.sh](qa/L0_batcher/test.sh)
- [qa/L0_infer/infer_test.py](qa/L0_infer/infer_test.py)
- [qa/L0_infer/test.sh](qa/L0_infer/test.sh)
- [qa/L0_model_config/test.sh](qa/L0_model_config/test.sh)
- [qa/L0_response_cache/generate_random_data.py](qa/L0_response_cache/generate_random_data.py)
- [qa/L0_response_cache/models/decoupled_cache/config.pbtxt](qa/L0_response_cache/models/decoupled_cache/config.pbtxt)
- [qa/L0_response_cache/models/identity_cache/config.pbtxt](qa/L0_response_cache/models/identity_cache/config.pbtxt)
- [qa/L0_response_cache/test.sh](qa/L0_response_cache/test.sh)
- [qa/L0_sequence_batcher/sequence_batcher_test.py](qa/L0_sequence_batcher/sequence_batcher_test.py)
- [qa/L0_sequence_batcher/test.sh](qa/L0_sequence_batcher/test.sh)
- [qa/L0_trt_shape_tensors/test.sh](qa/L0_trt_shape_tensors/test.sh)
- [qa/L0_trt_shape_tensors/trt_shape_tensor_test.py](qa/L0_trt_shape_tensors/trt_shape_tensor_test.py)
- [qa/common/infer_util.py](qa/common/infer_util.py)
- [qa/common/sequence_util.py](qa/common/sequence_util.py)
- [qa/common/shm_util.py](qa/common/shm_util.py)
- [qa/common/util.sh](qa/common/util.sh)

</details>



## Purpose and Scope

This page provides a deep dive into how inference requests are processed, scheduled, and executed through Triton Inference Server. It covers the complete lifecycle of an inference request from the moment it arrives at a protocol endpoint (HTTP or gRPC) until the response is returned to the client.

This page focuses on the overall architecture and flow of the inference pipeline. For detailed information on specific components, see:
- [Request Processing Flow](#5.1) — Detailed request lifecycle, parsing, and validation.
- [Dynamic Batching](#5.2) — How requests are batched dynamically for throughput optimization.
- [Sequence Batching](#5.3) — Handling stateful sequence models.
- [Response Caching](#5.4) — Caching mechanisms for repeated requests.

Related pages:
- For protocol-specific implementation details, see [HTTP Server and REST API](#3.3) and [gRPC Server](#3.2).
- For backend execution details, see [Backend Architecture](#6.1).
- For memory management patterns, see [Shared Memory Management](#3.4).

---

## High-Level Pipeline Architecture

The inference pipeline in Triton follows a multi-stage architecture that processes requests from protocol endpoints through scheduling, backend execution, and response generation.

```mermaid
graph TB
    subgraph "Protocol Layer"
        HTTP["HTTP Server<br/>evhtp_request_t<br/>[src/http_server.cc]"]
        GRPC["gRPC Server<br/>ModelInferRequest<br/>[qa/common/infer_util.py]"]
    end
    
    subgraph "Request Processing"
        Parse["Request Parsing<br/>Input/Output specs"]
        Validate["Request Validation<br/>Model lookup<br/>Schema validation"]
        IRCreate["TRITONSERVER_InferenceRequest<br/>Creation"]
    end
    
    subgraph "Scheduling Layer"
        Scheduler["Request Scheduler"]
        DynBatch["Dynamic Batcher<br/>preferred_batch_size<br/>max_queue_delay"]
        SeqBatch["Sequence Batcher<br/>Control inputs<br/>Correlation ID"]
        Direct["Direct Execution"]
    end
    
    subgraph "Backend Execution"
        BackendAPI["TRITONBACKEND_ModelInstanceExecute"]
        ModelInst["Model Instance<br/>GPU/CPU placement"]
        Compute["Inference Computation"]
    end
    
    subgraph "Response Generation"
        Allocator["Response Allocator<br/>Memory callbacks"]
        IRResponse["TRITONSERVER_InferenceResponse"]
        Format["Response Formatting<br/>JSON/Binary"]
    end
    
    HTTP --> Parse
    GRPC --> Parse
    Parse --> Validate
    Validate --> IRCreate
    
    IRCreate --> Scheduler
    Scheduler --> DynBatch
    Scheduler --> SeqBatch
    Scheduler --> Direct
    
    DynBatch --> BackendAPI
    SeqBatch --> BackendAPI
    Direct --> BackendAPI
    
    BackendAPI --> ModelInst
    ModelInst --> Compute
    Compute --> Allocator
    
    Allocator --> IRResponse
    IRResponse --> Format
    Format --> HTTP
    Format --> GRPC
```

**Figure 1: Complete Inference Pipeline Architecture**

The pipeline consists of five major stages:

1.  **Protocol Layer**: Receives requests via HTTP or gRPC.
2.  **Request Processing**: Parses and validates incoming requests.
3.  **Scheduling Layer**: Applies batching strategies and queues requests.
4.  **Backend Execution**: Executes inference on the model.
5.  **Response Generation**: Allocates memory and formats responses.

Sources: [qa/common/infer_util.py:95-146](), [qa/L0_infer/infer_test.py:64-148](), [qa/L0_batcher/batcher_test.py:153-183]()

---

## Request Entry and Parsing

Inference requests enter Triton through two primary protocol endpoints: HTTP and gRPC. Each protocol has its own server implementation that handles the protocol-specific details before creating a unified internal representation.

### HTTP Request Handling

The HTTP server uses `evhtp` for handling requests. When an inference request arrives at `/v2/models/{model_name}/infer`, the server routes to the inference handler and parses the JSON payload to extract inputs, outputs, and parameters.

Key functions/classes involved:
*   `HTTPAPIServer::HandleInfer`: Inference-specific handling.
*   `TRITONSERVER_InferenceRequestNew`: C API for creating a new request object.

```mermaid
graph LR
    Client["Client Request<br/>POST /v2/models/model/infer"]
    Handle["HTTPAPIServer::HandleInfer"]
    ParseJSON["Parse JSON Body<br/>inputs, outputs, parameters"]
    ParseBinary["Extract Binary Data<br/>from body"]
    CreateIR["TRITONSERVER_InferenceRequestNew<br/>[tritonserver.h API]"]
    
    Client --> Handle
    Handle --> ParseJSON
    Handle --> ParseBinary
    ParseJSON --> CreateIR
    ParseBinary --> CreateIR
```

**Figure 2: HTTP Request Entry Flow**

Sources: [qa/common/infer_util.py:131-141](), [qa/L0_infer/infer_test.py:87-93]()

### gRPC Request Handling

gRPC requests follow a similar pattern but use protobuf for serialization. Deserialization is handled by the gRPC framework before the server constructs the internal request representation.

Sources: [qa/common/infer_util.py:143-145](), [qa/L0_batcher/batcher_test.py:85-88]()

### Unified Request Representation

Regardless of the protocol, all requests are converted to a `TRITONSERVER_InferenceRequest` object.

| Component | Description |
|-----------|-------------|
| **Input tensors** | Name, datatype, shape, and data buffers. |
| **Output specifications** | Requested outputs and their properties. |
| **Request parameters** | Model version, request ID, correlation ID, priority. |
| **Flags** | `START`, `END` flags for sequences. |

Sources: [qa/common/infer_util.py:113-118](), [qa/L0_sequence_batcher/sequence_batcher_test.py:151-153]()

---

## Scheduling Strategies

After validation, requests are passed to the scheduler. Triton supports three primary scheduling strategies determined by the model configuration (`config.pbtxt`).

```mermaid
graph TB
    InferRequest["TRITONSERVER_InferenceRequest"]
    CheckConfig["Check Model Config"]
    
    HasDynBatch{"dynamic_batching<br/>configured?"}
    HasSeqBatch{"sequence_batching<br/>configured?"}
    
    DynBatcher["Dynamic Batcher<br/>- preferred_batch_size<br/>- max_queue_delay"]
    
    SeqBatcher["Sequence Batcher<br/>- Correlation IDs<br/>- Sequence Slots"]
    
    DirectExec["Direct Execution<br/>- Immediate execution"]
    
    Execute["Backend Execution"]
    
    InferRequest --> CheckConfig
    CheckConfig --> HasDynBatch
    HasDynBatch -->|Yes| DynBatcher
    HasDynBatch -->|No| HasSeqBatch
    HasSeqBatch -->|Yes| SeqBatcher
    HasSeqBatch -->|No| DirectExec
    
    DynBatcher --> Execute
    SeqBatcher --> Execute
    DirectExec --> Execute
```

**Figure 3: Scheduling Strategy Decision Tree**

### Dynamic Batching Overview

Dynamic batching combines multiple independent requests into a single batch to improve GPU utilization.
*   `preferred_batch_size`: Optimal batch sizes the scheduler tries to form.
*   `max_queue_delay_microseconds`: Maximum time to wait to reach a preferred batch size.

For details, see [Dynamic Batching](#5.2).

Sources: [qa/L0_batcher/test.sh:115-125](), [qa/L0_batcher/batcher_test.py:76-77]()

### Sequence Batching Overview

Sequence batching handles stateful models where a series of requests form a logical sequence.
*   **Correlation IDs**: Identifies which requests belong to the same sequence.
*   **Control Inputs**: Signals like `START` and `READY` passed to the backend.

For details, see [Sequence Batching](#5.3).

Sources: [qa/L0_sequence_batcher/test.sh:131-137](), [qa/L0_sequence_batcher/sequence_batcher_test.py:110-120]()

---

## Backend Execution

Once scheduled, requests are dispatched to the backend. The backend implementation (e.g., TensorRT, ONNX Runtime, Python) executes the actual computation.

```mermaid
graph TB
    Batch["Batch of Requests"]
    SelectInst["Select Model Instance"]
    Backend["Backend Interface"]
    Execute["TRITONBACKEND_ModelInstanceExecute"]
    
    subgraph "Backend Implementation"
        PrepInputs["Prepare Input Tensors"]
        RunInference["Run Inference"]
        ExtractOutputs["Extract Output Tensors"]
    end
    
    Batch --> SelectInst
    SelectInst --> Backend
    Backend --> Execute
    Execute --> PrepInputs
    PrepInputs --> RunInference
    RunInference --> ExtractOutputs
```

**Figure 4: Backend Execution Flow**

Sources: [qa/L0_infer/test.sh:110-112](), [qa/L0_infer/infer_test.py:123-147]()

---

## Response Caching

Triton includes a response cache to avoid redundant computations for identical requests.

*   **Hashing**: Requests are hashed based on model, inputs, and parameters.
*   **Lookup**: On a cache hit, the cached response is returned immediately.
*   **Insertion**: On a cache miss, the result is computed and then stored in the cache.

For details, see [Response Caching](#5.4).

Sources: [qa/L0_response_cache/test.sh:31-57](), [qa/L0_response_cache/test.sh:79-82]()

---

## Summary

The Triton Inference Pipeline is designed to maximize hardware utilization while providing a flexible interface for various model types. By decoupling request handling, scheduling, and execution, Triton allows for advanced optimizations like dynamic batching and response caching without requiring changes to the underlying model.

For deep dives into specific pipeline components, see:
- [Request Processing Flow](#5.1)
- [Dynamic Batching](#5.2)
- [Sequence Batching](#5.3)
- [Response Caching](#5.4)

Sources: [qa/common/util.sh:180-205](), [qa/common/infer_util.py:128-146]()

---

