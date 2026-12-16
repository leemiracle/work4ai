<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 5 Inference System · fetched 2026-11-19 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chandra/model/__init__.py](chandra/model/__init__.py)

</details>



## Purpose and Scope

The Inference System provides a unified abstraction layer for running OCR inference on document images using vision-language models. It orchestrates the entire inference pipeline from receiving batch input items through model execution to producing structured output in multiple formats. The system supports two inference backends: local HuggingFace models and remote vLLM servers.

This page covers the overall inference architecture and the `InferenceManager` orchestration layer. For detailed information about specific components:
- Backend implementations: see [HuggingFace Backend](#5.2) and [vLLM Backend](#5.3)
- Input/output data structures: see [Data Schemas](#4.3)
- Prompt construction: see [Prompts System](#6.3)

**Sources:** [chandra/model/__init__.py:1-66]()

---

## System Architecture

The inference system uses a dual-backend architecture where the `InferenceManager` class abstracts over two distinct inference methods. This design allows the same client code to work with either local HuggingFace models or remote vLLM servers.

### Component Relationship

The following diagram illustrates how the `InferenceManager` bridges high-level application code with low-level model execution backends.

```mermaid
graph TB
    subgraph "Application_Space"
        CLI["chandra.scripts.cli"]
        WebApp["chandra.app.screenshot_app"]
    end
    
    subgraph "Orchestration_Space"
        IM["InferenceManager [chandra/model/__init__.py]"]
    end
    
    subgraph "Backend_Space"
        HFB["generate_hf [chandra/model/hf.py]"]
        VLB["generate_vllm [chandra/model/vllm.py]"]
    end
    
    subgraph "Execution_Space"
        LModel["Qwen2VL Model [transformers]"]
        VServer["vLLM OpenAI Server"]
    end
    
    CLI --> IM
    WebApp --> IM
    
    IM -- "self.method == 'hf'" --> HFB
    IM -- "self.method == 'vllm'" --> VLB
    
    HFB --> LModel
    VLB --> VServer
```

**Diagram: Inference System Component Architecture**

The architecture separates concerns into three layers:

1. **Orchestration Layer**: `InferenceManager` [chandra/model/__init__.py:10]() provides method selection and output transformation.
2. **Backend Layer**: Two implementations (`generate_hf` [chandra/model/hf.py]() and `generate_vllm` [chandra/model/vllm.py]()) handle model execution.
3. **Output Processing**: Unified parsing layer transforms raw model output into multiple formats via `parse_markdown`, `parse_html`, and `parse_chunks` [chandra/model/__init__.py:52-61]().

**Sources:** [chandra/model/__init__.py:1-66]()

---

## InferenceManager Class

The `InferenceManager` class is the primary entry point for running inference. It is initialized with a method selection and provides a single `generate()` method that handles backend routing, execution, and output transformation.

### Initialization

```python
manager = InferenceManager(method="vllm")  # or "hf"
```

The constructor performs method validation and model loading:

| Parameter | Type | Values | Description |
|-----------|------|--------|-------------|
| `method` | `str` | `"vllm"`, `"hf"` | Selects inference backend [chandra/model/__init__.py:12-13]() |

When `method="hf"`, the constructor calls `load_model()` [chandra/model/__init__.py:16]() to load the HuggingFace model into memory. When `method="vllm"`, no local model is loaded since inference is performed via API calls [chandra/model/__init__.py:18]().

**Sources:** [chandra/model/__init__.py:10-18]()

### Generation Method

The `generate()` method accepts a batch of `BatchInputItem` [chandra/model/schema.py]() objects and returns a batch of `BatchOutputItem` [chandra/model/schema.py]() objects:

```python
def generate(
    self, 
    batch: List[BatchInputItem], 
    max_output_tokens=None, 
    **kwargs
) -> List[BatchOutputItem]
```

**Input Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `batch` | `List[BatchInputItem]` | Required | Input images with prompts |
| `max_output_tokens` | `int` | `None` | Maximum tokens to generate |
| `include_images` | `bool` | `None` | Include extracted images in output [chandra/model/__init__.py:24-25]() |
| `include_headers_footers` | `bool` | `None` | Include page headers/footers [chandra/model/__init__.py:26-29]() |
| `bbox_scale` | `float` | `settings.BBOX_SCALE` | Coordinate scaling factor [chandra/model/__init__.py:30]() |
| `vllm_api_base` | `str` | `settings.VLLM_API_BASE` | vLLM server URL [chandra/model/__init__.py:31]() |

**Sources:** [chandra/model/__init__.py:20-48]()

---

## Inference Pipeline

The generation pipeline progresses through backend-specific execution followed by unified output transformation:

```mermaid
flowchart TD
    Input["List[BatchInputItem]"]
    
    subgraph "Routing_Logic [chandra/model/__init__.py]"
        MSelect{"self.method"}
        HFCall["generate_hf()"]
        VLLMCall["generate_vllm()"]
    end
    
    subgraph "Post_Processing [chandra/output.py]"
        PChunks["parse_chunks()"]
        PMD["parse_markdown()"]
        PHTML["parse_html()"]
        ExImg["extract_images()"]
    end
    
    Output["List[BatchOutputItem]"]
    
    Input --> MSelect
    MSelect -- "hf" --> HFCall
    MSelect -- "vllm" --> VLLMCall
    
    HFCall --> PChunks
    VLLMCall --> PChunks
    
    PChunks --> PMD
    PChunks --> PHTML
    PChunks --> ExImg
    
    PMD --> Output
    PHTML --> Output
    ExImg --> Output
```

**Diagram: Inference Execution Flow**

The pipeline consists of two main phases:

### Phase 1: Backend Execution

The method selection determines which backend function is called [chandra/model/__init__.py:33-48]():

- **vLLM path**: Calls `generate_vllm()` [chandra/model/vllm.py]() with batch, configuration parameters, and API base URL.
- **HuggingFace path**: Calls `generate_hf()` [chandra/model/hf.py]() with batch, loaded model reference, and configuration.

Both backends return a list of `GenerationResult` objects containing raw text output, token counts, and any errors.

### Phase 2: Output Transformation

For each result-input pair, the manager performs parallel parsing [chandra/model/__init__.py:50-64]():

1. **Layout extraction**: `parse_chunks()` [chandra/model/__init__.py:52]() extracts bounding box information for layout blocks.
2. **Markdown conversion**: `parse_markdown()` [chandra/model/__init__.py:55]() converts raw output to clean Markdown.
3. **HTML cleaning**: `parse_html()` [chandra/model/__init__.py:56]() processes and validates HTML structure.
4. **Image extraction**: `extract_images()` [chandra/model/__init__.py:61]() extracts base64-encoded images from layout chunks.

All outputs are packaged into a `BatchOutputItem` [chandra/model/__init__.py:54]() along with metadata (page dimensions, token count, errors).

**Sources:** [chandra/model/__init__.py:20-65]()

---

## Backend Selection Criteria

The choice between HuggingFace and vLLM backends depends on deployment requirements:

| Factor | HuggingFace (`method="hf"`) | vLLM (`method="vllm"`) |
|--------|----------------------------|----------------------|
| **Deployment** | Local, single machine | Remote server, distributed |
| **Batch Size** | 1 (sequential processing) | Large batches (parallel) |
| **GPU Memory** | Requires full model in VRAM | Shared across requests |
| **Setup** | Simple, no server needed | Requires vLLM server setup |
| **Use Case** | Development, testing | Production, batch processing |

The vLLM backend is the default [chandra/model/__init__.py:11]() and recommended method for production use due to its superior throughput. The HuggingFace backend is suitable for local development.

**Sources:** [chandra/model/__init__.py:11-18]()

---

## Configuration Parameters

The inference system accepts several configuration parameters that control behavior across both backends:

### Parameter Processing

The `generate()` method separates configuration parameters into three categories [chandra/model/__init__.py:23-31]():

1. **Output kwargs**: Parameters like `include_images` and `include_headers_footers` are extracted and passed to output parsers [chandra/model/__init__.py:23-29]().
2. **Backend kwargs**: Parameters like `bbox_scale` and `vllm_api_base` are passed to backend generation functions [chandra/model/__init__.py:30-31]().
3. **General kwargs**: Remaining `**kwargs` are passed through to the respective generation backends [chandra/model/__init__.py:39, 47]().

**Sources:** [chandra/model/__init__.py:20-48]()

---

## Error Handling

The inference system implements a multi-layer error handling strategy:

### Backend-Level Errors

Both backends return `GenerationResult` objects that include an `error` field. When inference fails, the error message is captured within the result object.

### Manager-Level Propagation

The `InferenceManager` propagates errors from backends to output items [chandra/model/__init__.py:62]():

```python
BatchOutputItem(
    ...,
    error=result.error
)
```

This ensures that errors are preserved through the entire pipeline and can be inspected by client code without crashing the batch process.

**Sources:** [chandra/model/__init__.py:50-64]()

---

## Integration Points

The inference system integrates with other Chandra components through well-defined interfaces:

- **Input Integration**: Accepts `BatchInputItem` objects created by the input processing layer.
- **Output Integration**: Produces `BatchOutputItem` objects containing Markdown, HTML, chunks, and images.
- **Settings Integration**: Reads default configuration (e.g., `BBOX_SCALE`, `VLLM_API_BASE`) from `chandra.settings.settings` [chandra/model/__init__.py:7, 30-31]().

**Sources:** [chandra/model/__init__.py:1-8]()

---

## Summary

The Inference System provides a clean abstraction over two distinct inference backends through the `InferenceManager` class. Key architectural decisions include:

1. **Unified Interface**: Single `generate()` method works with both backends.
2. **Automatic Output Transformation**: Raw output is automatically parsed into multiple structured formats.
3. **Flexible Configuration**: Parameters can be passed directly or loaded from settings.
4. **Error Propagation**: Errors from backends are preserved in output items.

For implementation details of specific components, see:
- [Inference Manager](#5.1) - Detailed manager implementation.
- [HuggingFace Backend](#5.2) - Local model inference.
- [vLLM Backend](#5.3) - Remote server inference.
- [Model Utilities](#5.4) - Supporting utility functions.

**Sources:** [chandra/model/__init__.py:1-66]()

---

