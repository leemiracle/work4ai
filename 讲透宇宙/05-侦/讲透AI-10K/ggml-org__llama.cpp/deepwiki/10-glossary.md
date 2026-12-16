<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml.h](ggml/include/ggml.h)
- [ggml/src/ggml-backend.cpp](ggml/src/ggml-backend.cpp)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-moe-cache.cpp](src/llama-moe-cache.cpp)
- [src/llama-moe-cache.h](src/llama-moe-cache.h)
- [tools/mtmd/models/granite-speech.cpp](tools/mtmd/models/granite-speech.cpp)
- [tools/mtmd/models/llava.cpp](tools/mtmd/models/llava.cpp)
- [tools/mtmd/mtmd-impl.h](tools/mtmd/mtmd-impl.h)
- [tools/mtmd/mtmd-model.cpp](tools/mtmd/mtmd-model.cpp)
- [tools/mtmd/mtmd-subcontext.cpp](tools/mtmd/mtmd-subcontext.cpp)
- [tools/mtmd/mtmd.cpp](tools/mtmd/mtmd.cpp)

</details>



## Purpose and scope

This page defines codebase terms and domain concepts that can be grounded in the provided source excerpts. It connects concepts such as GGUF, GGML, attention masks, KV caching, MoE caching, and multimodal projectors to named implementation entities. Topics for which the excerpts provide no relevant definitions or implementation details are called out explicitly rather than inferred. [ggml/include/ggml.h:43-53](), [src/llama-graph.h:26-57](), [tools/mtmd/mtmd-impl.h:32-53]()

Sources: [ggml/include/ggml.h:43-53](), [src/llama-graph.h:26-57](), [tools/mtmd/mtmd-impl.h:32-53]()

---

## Core Library Entities

### GGUF — model-file container and metadata source

The provided excerpts show GGUF being used to read model metadata and tensor descriptions. In `mtmd_model_loader`, `gguf_init_from_file` creates a GGUF context; the loader then reads the tensor count, names, offsets, types, and metadata such as the file’s name, description, version, and alignment. This excerpt establishes how the multimodal model loader consumes GGUF, but does not establish the full binary layout or a canonical format version. [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-model.cpp:102-115]()

For multimodal projector models, `mtmd_model_loader::load_hparams` reads projector-related keys and modality-specific model parameters. The key strings, including `clip.projector_type` and `clip.vision.projector_type`, are declared in `mtmd-impl.h`. [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-impl.h:32-53]()

| Term | Meaning in the provided implementation |
|---|---|
| `gguf_init_from_file` | Initializes a GGUF context from a filename. [tools/mtmd/mtmd-model.cpp:54-66]() |
| `gguf_get_n_tensors` | Returns the tensor count used by the loader’s metadata/tensor inspection. [tools/mtmd/mtmd-model.cpp:68-69]() |
| `gguf_get_tensor_name`, `gguf_get_tensor_offset`, `gguf_get_tensor_type` | Supply tensor name, offset, and type to the loader. [tools/mtmd/mtmd-model.cpp:102-112]() |
| `gguf_get_version`, `gguf_get_alignment` | Supply version and alignment values logged by the loader. [tools/mtmd/mtmd-model.cpp:70-81]() |
| `KEY_PROJ_TYPE` | GGUF metadata key string `clip.projector_type`. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_VISION_PROJ_TYPE` | Modality-specific key string `clip.vision.projector_type`. [tools/mtmd/mtmd-impl.h:52-53]() |

Sources: [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-model.cpp:102-115](), [tools/mtmd/mtmd-impl.h:32-53]()

### GGML

GGML is the tensor and computation substrate referenced throughout the provided implementation. Its public header defines limits and shared constants, including four maximum tensor dimensions, quantization-format version constants, RoPE type constants, and helper macros for inspecting tensor dimensions and strides. [ggml/include/ggml.h:43-53](), [ggml/include/ggml.h:76-94](), [ggml/include/ggml.h:117-153]()

A GGML tensor also appears as a unit of backend storage and graph computation. The backend allocation implementation plans buffer sizes for tensors, allocates them using a backend buffer type, and initializes tensor views where needed. [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158]()

| Term | Meaning in the provided implementation |
|---|---|
| `GGML_MAX_DIMS` | Maximum number of tensor dimensions; set to 4. [ggml/include/ggml.h:49-53]() |
| `GGML_QNT_VERSION` | Quantization-format version constant. [ggml/include/ggml.h:43-48]() |
| `ggml_tensor` | Tensor type used by the graph and backend APIs. [src/llama-graph.h:16-18](), [ggml/src/ggml-backend.cpp:57-71]() |
| `ggml_cgraph` | Computation-graph type referenced by graph inputs and the MoE cache callback interface. [src/llama-graph.h:16-18](), [src/llama-moe-cache.h:56-61]() |
| `ggml_backend_buffer_type_t` | Backend storage-type handle used to allocate buffers for tensors. [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:172-192]() |

Sources: [ggml/include/ggml.h:43-53](), [ggml/include/ggml.h:76-94](), [ggml/include/ggml.h:117-153](), [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89]()

### Graph inputs, batches, and attention masks

A `llama_ubatch` is the unit of input used by graph-input and attention-mask code in the provided excerpts. `llm_graph_input_embd::set_input` transfers token IDs, embeddings, embedding-row indices, or mixed token/embedding inputs into GGML backend tensors. It also supports a mixed path that records token IDs and their batch slots separately from embedding rows. [src/llama-graph.h:134-153](), [src/llama-graph.cpp:134-184]()

The graph-input abstraction exposes `set_input` and `can_reuse`; its default reuse implementation returns false unless a subclass implements a compatibility check. [src/llama-graph.h:108-130]()

Attention masks are graph inputs. `build_attn_inp_kq_mask` sizes the mask from the KV context and microbatch, and uses F16 when Flash Attention is enabled and F32 otherwise. If fused KV rows are active, `build_attn_inp_attn_mask` additionally creates an I32 `attn_inp_kv_rows` tensor and an F16 KQ mask organized into slices. [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129]()

| Term | Meaning in the provided implementation |
|---|---|
| `llama_ubatch` | Microbatch whose token count, sequence count, and input data shape graph inputs and masks. [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-80]() |
| `llm_graph_input_i` | Abstract graph-input interface with `set_input` and optional reuse checking. [src/llama-graph.h:108-130]() |
| `llm_graph_input_embd` | Graph input for tokens, embeddings, mixed inputs, and embedding rows. [src/llama-graph.h:134-153]() |
| `attn_inp_kq_mask` | Named attention-mask input tensor. [src/llama-graph.cpp:41-48]() |
| `attn_inp_kv_rows` | I32 input tensor identifying KV rows when fused KV-row handling is used. [src/llama-graph.cpp:112-127]() |

Sources: [src/llama-graph.h:108-153](), [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()

---

## Quantization Formats and Sampling Terms

### Quantization formats

The provided excerpt establishes `GGML_QNT_VERSION` as the version constant associated with quantization-format changes, but does not enumerate the available quantization formats or define their layouts. The GGUF loader obtains a tensor’s `ggml_type` through `gguf_get_tensor_type`, and the GGML API declares the quantization version constants. [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:102-112]()

| Term | Definition supported by the provided excerpts |
|---|---|
| `GGML_QNT_VERSION` | Quantization-format version constant; the header says to bump it when quantization formats change. [ggml/include/ggml.h:43-48]() |
| `GGML_QNT_VERSION_FACTOR` | Quantization-version factor constant, documented in the header as not to be changed. [ggml/include/ggml.h:43-48]() |
| `ggml_type` | Tensor type reported for each GGUF tensor by the multimodal loader. [tools/mtmd/mtmd-model.cpp:102-112]() |

Specific format names such as `Q4_0`, `Q8_0`, K-quants, and FP8/FP4 cannot be defined from the supplied excerpts. [ggml/include/ggml.h:43-48]()

Sources: [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:102-112]()

### Sampling terms

The provided excerpts do not include the sampler implementation or GGUF sampling metadata keys. `src/llama-graph.cpp` includes a sampler header, but that include alone does not establish sampling algorithms, parameter semantics, or runtime behavior. [src/llama-graph.cpp:1-10]()

| Term | Scope of the available evidence |
|---|---|
| Sampling | A sampler-related header is included by graph implementation code; the supplied excerpt does not define its behavior. [src/llama-graph.cpp:1-10]() |
| Top-k, top-p, min-p, temperature, repeat penalty, Mirostat, XTC | Their implementation and metadata definitions are not present in the supplied excerpts. |

Sources: [src/llama-graph.cpp:1-10]()

---

## Tokenizer Types

The supplied excerpts do not include vocabulary or tokenizer implementation files. Consequently, SPM, BPE, WPM, and UGM can only be identified here as tokenizer abbreviations from the page scope; their expansion and implementation behavior are not established by the supplied source content.

Sources: [ggml/include/ggml.h:1-195]()

---

## Model Architecture Abbreviations (Architecture Codes)

The supplied excerpts do not include the architecture enum, architecture-name registry, or model-class mapping. The excerpts do show graph-level architecture-related concepts: `llm_graph_type` distinguishes default, encoder, decoder, and decoder-MTP graph types, while graph construction code handles modality-specific graph inputs. [src/llama-graph.h:41-47]()

| Code symbol | Meaning shown in the excerpt |
|---|---|
| `LLM_GRAPH_TYPE_DEFAULT` | Default graph type. [src/llama-graph.h:41-47]() |
| `LLM_GRAPH_TYPE_ENCODER` | Encoder graph type. [src/llama-graph.h:41-47]() |
| `LLM_GRAPH_TYPE_DECODER` | Decoder graph type. [src/llama-graph.h:41-47]() |
| `LLM_GRAPH_TYPE_DECODER_MTP` | Decoder graph type associated with MTP. [src/llama-graph.h:41-47]() |

Architecture abbreviations such as LLaMA, Qwen, Mamba, and RWKV are not mapped to model classes in the supplied excerpts. [src/llama-graph.h:41-47]()

Sources: [src/llama-graph.h:41-47]()

---

## Specialized Terms and Features

### KV cache and memory variants

The graph implementation uses KV-cache and memory-context types to construct inference inputs. Its included implementation families include regular KV cache, ISWA, DSA, DSV4, MSA, recurrent memory, and hybrid memory. The excerpt establishes these named types and their use as graph dependencies; it does not expand all acronyms or describe every cache’s storage algorithm. [src/llama-graph.cpp:10-18](), [src/llama-graph.h:28-40]()

The attention-mask builder obtains the KV extent from `llama_kv_cache_context::get_n_kv()`. When fused KV rows are enabled, it also uses `get_n_kv_rows()` and `llama_kv_cache::get_n_kv_slices()` to size row and mask inputs. [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129]()

| Name in the source | Glossary note |
|---|---|
| `llama_kv_cache_context` | Context interface used to obtain KV counts for graph mask sizing. [src/llama-graph.cpp:32-48]() |
| `llama_kv_cache_iswa_context` | ISWA-named KV-cache context type. [src/llama-graph.h:30-40]() |
| `llama_kv_cache_dsa_context` | DSA-named KV-cache context type. [src/llama-graph.h:30-35]() |
| `llama_kv_cache_msa_context` | MSA-named KV-cache context type. [src/llama-graph.h:30-35]() |
| `llama_kv_cache_dsv4_context` | DSV4-named KV-cache context type. [src/llama-graph.h:30-35]() |
| `llama_memory_recurrent_context` | Recurrent-memory context type. [src/llama-graph.h:36-40]() |
| `llama_memory_hybrid_context` | Hybrid-memory context type. [src/llama-graph.h:36-40]() |

Sources: [src/llama-graph.cpp:10-18](), [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.h:28-40]()

### MoE cache

MoE means mixture of experts in the names and comments used by the provided cache implementation. `llama_moe_cache` keeps recently and repeatedly used experts from host-resident MoE layers in a device buffer. Its lookup identifies cached expert slots and CPU-computed misses; its build path combines cached and host-resident experts for a layer. [src/llama-moe-cache.h:22-35](), [src/llama-moe-cache.h:45-61]()

The cache’s LRU policy tracks expert use with CRF (combined recency and frequency), decayed with a half-life of 128 tokens. Experts are grouped into frequency classes; candidate victims are selected from LRU lists while excluding experts selected by the current plan. [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:111-175]()

| Term | Meaning in the cache implementation |
|---|---|
| `llama_moe_cache_layer` | Layer index and expert tensors passed to the cache. [src/llama-moe-cache.h:12-20]() |
| `llama_moe_cache_lookup` | Lookup result containing device cache slots and optional CPU-miss IDs. [src/llama-moe-cache.h:22-27]() |
| `build_lookup` | Finds selected experts in the cache for a layer. [src/llama-moe-cache.h:45-50]() |
| `build_experts` | Builds expert tensors from cached and host experts. [src/llama-moe-cache.h:51-54]() |
| CRF | Combined recency and frequency score, decayed over time. [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:121-130]() |
| `cpu_share` | Constructor parameter described as the share of misses computed on CPU instead of uploaded. [src/llama-moe-cache.h:37-40]() |

Sources: [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:111-175]()

### Flash Attention

Flash Attention is represented in graph construction by `llm_fused_op::LLM_FUSED_OP_FLASH_ATTN` and `LLM_FUSED_OP_FLASH_ATTN_KV_ROWS`. The KQ attention mask uses F16 when the `flash_attn` graph parameter is enabled; otherwise, the ordinary mask path uses F32. The supplied excerpts establish these graph-level names and mask-type behavior, not the details of a backend kernel implementation. [src/llama-graph.h:49-57](), [src/llama-graph.cpp:32-48]()

Sources: [src/llama-graph.h:49-57](), [src/llama-graph.cpp:32-48]()

### Speculative decoding and MTP

The graph type `LLM_GRAPH_TYPE_DECODER_MTP` identifies a decoder graph variant associated with MTP. The provided excerpts do not show draft-model selection, token verification, acceptance logic, or a speculative decoding generation loop, so those behaviors are not specified here. [src/llama-graph.h:41-47]()

Sources: [src/llama-graph.h:41-47]()

### ISWA

`ISWA` appears in the names of KV-cache and hybrid-memory implementation types, including `llama_kv_cache_iswa_context` and `llama_memory_hybrid_iswa_context`. The supplied excerpts do not define the acronym’s expansion or specify its algorithm. [src/llama-graph.cpp:10-18](), [src/llama-graph.h:28-40]()

Sources: [src/llama-graph.cpp:10-18](), [src/llama-graph.h:28-40]()

### MCP

The supplied excerpts do not include MCP protocol definitions, server integration, or tool-routing code. MCP is therefore not assigned a code-specific meaning in this page.

Sources: [tools/mtmd/mtmd.cpp:1-11]()

### Multimodal projector types

A projector type identifies the multimodal projection path selected from GGUF metadata. `mtmd_model_loader::load_hparams` first tries the general projector key, then uses a modality-specific key when the general key is absent. It converts the resulting string with `projector_type_from_string`, rejects unknown values, and handles the legacy `PROJECTOR_TYPE_QWEN25O` value by mapping it to a vision or audio-specific type based on modality. [tools/mtmd/mtmd-model.cpp:117-163]()

The Llava graph demonstrates one concrete projector path. For a model with `has_llava_projector`, it gathers patch embeddings and, for `PROJECTOR_TYPE_MLP`, applies linear layers and GELU; the `PROJECTOR_TYPE_MLP_NORM` path adds normalization stages. The graph is also used by Granite and GLM according to its source comment. [tools/mtmd/models/llava.cpp:3-5](), [tools/mtmd/models/llava.cpp:150-187]()

| Projector term | Evidence in the provided excerpts |
|---|---|
| `PROJECTOR_TYPE_UNKNOWN` | Used to reject an unrecognized projector string. [tools/mtmd/mtmd-model.cpp:151-155]() |
| `PROJECTOR_TYPE_QWEN25O` | Legacy value remapped by modality to `PROJECTOR_TYPE_QWEN25VL` or `PROJECTOR_TYPE_QWEN2A`. [tools/mtmd/mtmd-model.cpp:157-162]() |
| `PROJECTOR_TYPE_MLP` | Llava projector path with linear layers and GELU. [tools/mtmd/models/llava.cpp:150-172]() |
| `PROJECTOR_TYPE_MLP_NORM` | Llava projector path with normalization and linear layers. [tools/mtmd/models/llava.cpp:173-187]() |

Sources: [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/models/llava.cpp:3-5](), [tools/mtmd/models/llava.cpp:150-187]()

---

## Backend Acronyms and Hardware Terms

The backend API uses backend, device, registration, buffer-type, and scheduler abstractions. `ggml_backend_buft_alloc_buffer_n` calls a backend-provided allocation function when available, otherwise it uses the default allocator, which plans and allocates one or more buffers. [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158](), [ggml/src/ggml-backend.cpp:172-178]()

The multimodal backend setup demonstrates device selection and scheduling: it initializes a CPU backend, optionally initializes a selected device backend, obtains default buffer types, and constructs a `ggml_backend_sched`. [tools/mtmd/mtmd-subcontext.cpp:55-64](), [tools/mtmd/mtmd-subcontext.cpp:66-105]()

| Term | Meaning supported by the excerpts |
|---|---|
| Backend | Execution/storage implementation represented by `ggml_backend_t`. [tools/mtmd/mtmd-subcontext.cpp:66-102]() |
| Device | Backend device selected by device type or passed explicitly. [tools/mtmd/mtmd-subcontext.cpp:55-64]() |
| Backend registration (`reg`) | Registration interface used to look up backend functions by name. [tools/mtmd/mtmd-subcontext.cpp:23-33](), [tools/mtmd/mtmd-subcontext.cpp:35-53]() |
| Buffer type (`buft`) | Backend buffer allocation/type interface. [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:172-192]() |
| Scheduler | `ggml_backend_sched` created with backend and buffer-type arrays. [tools/mtmd/mtmd-subcontext.cpp:90-105]() |
| CPU | A backend device type explicitly initialized by the multimodal backend setup. [tools/mtmd/mtmd-subcontext.cpp:66-80]() |
| GPU / IGPU | Device types considered when selecting a GPU device. [tools/mtmd/mtmd-subcontext.cpp:55-64]() |

The supplied excerpts do not establish implementation details for CUDA, Metal, Vulkan, SYCL, HIP, BLAS, or other backend acronyms. [tools/mtmd/mtmd-subcontext.cpp:55-105]()

Sources: [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158](), [tools/mtmd/mtmd-subcontext.cpp:55-105]()

---

## Diagrams Bridging Natural Language Concepts to Code Entities

### GGUF metadata to multimodal projector selection

Title: GGUF Metadata to `mtmd_model::proj_type`
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Multimodal model file"]
        B["Projector type metadata"]
        C["Vision or audio model parameters"]
        D["Selected projector graph"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["mtmd_model_loader"]
        F["gguf_init_from_file"]
        G["KEY_PROJ_TYPE"]
        H["KEY_VISION_PROJ_TYPE"]
        I["projector_type_from_string"]
        J["mtmd_model::proj_type"]
        K["mtmd_graph_llava::build"]
        L["PROJECTOR_TYPE_MLP"]
    end

    A --> E
    E --> F
    F --> G
    G --> I
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> D
    C --> H
```
Sources: [tools/mtmd/mtmd-model.cpp:32-66](), [tools/mtmd/mtmd-model.cpp:117-163](), [tools/mtmd/mtmd-impl.h:32-53](), [tools/mtmd/models/llava.cpp:150-187]()

### MoE expert reuse from host memory to device cache

Title: MoE Expert Cache Lookup and Construction
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Selected experts for a batch"]
        B["Cache hit"]
        C["Cache miss"]
        D["Expert tensors for the layer"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["llama_moe_cache::build_lookup"]
        F["llama_moe_cache_lookup::slots"]
        G["llama_moe_cache_lookup::cpu_ids"]
        H["llama_moe_cache::build_experts"]
        I["moe_cache_lru::plan"]
        J["moe_cache_lru::victim"]
        K["llama_moe_cache::copy"]
    end

    A --> E
    E --> F
    E --> G
    F --> H
    G --> H
    I --> J
    J --> K
    K --> F
    H --> D
```
Sources: [src/llama-moe-cache.h:22-61](), [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:143-175]()

### Inference inputs and attention mask construction

Title: `llama_ubatch` to GGML Graph Input Tensors
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Microbatch tokens and embeddings"]
        B["Attention over cached key/value rows"]
        C["Graph input tensors"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["llama_ubatch"]
        E["llm_graph_input_embd::set_input"]
        F["ggml_backend_tensor_set"]
        G["llama_kv_cache_context::get_n_kv"]
        H["build_attn_inp_kq_mask"]
        I["attn_inp_kq_mask"]
        J["build_attn_inp_attn_mask"]
        K["attn_inp_kv_rows"]
    end

    A --> D
    D --> E
    E --> F
    F --> C
    B --> G
    G --> H
    H --> I
    B --> J
    J --> K
    J --> I
```
Sources: [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()

Sources: [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()

---

## Summary Table for Relevant GGUF and GGML Constants

The provided GGML header defines file-related and quantization-version constants. The multimodal loader logs GGUF version and alignment values and reads tensor metadata, but the supplied excerpts do not provide a complete list of general GGUF metadata keys. [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:68-81](), [tools/mtmd/mtmd-model.cpp:102-112]()

| Symbol or key | Purpose indicated by the provided source |
|---|---|
| `GGML_FILE_MAGIC` | GGML file magic constant. [ggml/include/ggml.h:43-44]() |
| `GGML_FILE_VERSION` | GGML file version constant. [ggml/include/ggml.h:43-44]() |
| `GGML_QNT_VERSION` | Quantization-format version constant. [ggml/include/ggml.h:46-47]() |
| `GGML_QNT_VERSION_FACTOR` | Quantization-version factor constant. [ggml/include/ggml.h:46-47]() |
| `KEY_NAME` | Multimodal GGUF metadata key `general.name`. [tools/mtmd/mtmd-impl.h:32-39]() |
| `KEY_DESCRIPTION` | Multimodal GGUF metadata key `general.description`. [tools/mtmd/mtmd-impl.h:32-39]() |
| `KEY_PROJ_TYPE` | Projector metadata key `clip.projector_type`. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_HAS_VISION_ENC` | Metadata key indicating a vision encoder. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_HAS_AUDIO_ENC` | Metadata key indicating an audio encoder. [tools/mtmd/mtmd-impl.h:32-40]() |
| `KEY_HAS_GEN_AUDIO_ENC` | Metadata key indicating an audio-generation encoder. [tools/mtmd/mtmd-impl.h:32-40]() |

Sources: [ggml/include/ggml.h:43-48](), [tools/mtmd/mtmd-model.cpp:68-81](), [tools/mtmd/mtmd-model.cpp:102-112](), [tools/mtmd/mtmd-impl.h:32-40]()

---

## References and Sources

- GGML constants and tensor dimension/stride helpers: [ggml/include/ggml.h:43-53](), [ggml/include/ggml.h:76-94](), [ggml/include/ggml.h:117-153]()
- Backend buffer allocation: [ggml/src/ggml-backend.cpp:32-46](), [ggml/src/ggml-backend.cpp:57-89](), [ggml/src/ggml-backend.cpp:91-158](), [ggml/src/ggml-backend.cpp:172-192]()
- Graph types, inputs, and fused operations: [src/llama-graph.h:41-57](), [src/llama-graph.h:108-153]()
- Batch data transfer and attention-mask construction: [src/llama-graph.cpp:32-48](), [src/llama-graph.cpp:70-129](), [src/llama-graph.cpp:134-184]()
- MoE cache types and LRU policy: [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28](), [src/llama-moe-cache.cpp:111-175]()
- GGUF multimodal model loading and projector metadata: [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-model.cpp:102-163](), [tools/mtmd/mtmd-impl.h:32-53]()
- Llava projector graph: [tools/mtmd/models/llava.cpp:3-5](), [tools/mtmd/models/llava.cpp:150-187]()
- Multimodal backend selection and scheduler initialization: [tools/mtmd/mtmd-subcontext.cpp:55-105]()

Sources: [ggml/include/ggml.h:43-53](), [ggml/src/ggml-backend.cpp:32-46](), [src/llama-graph.h:41-57](), [src/llama-graph.cpp:32-48](), [src/llama-moe-cache.h:12-61](), [src/llama-moe-cache.cpp:21-28](), [tools/mtmd/mtmd-model.cpp:32-81](), [tools/mtmd/mtmd-impl.h:32-53](), [tools/mtmd/models/llava.cpp:150-187](), [tools/mtmd/mtmd-subcontext.cpp:55-105]()