<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 6 Model Integration · fetched 2026-11-28 -->

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/config/recipe_llm_semantic.yaml](data_juicer/config/recipe_llm_semantic.yaml)
- [data_juicer/ops/filter/__init__.py](data_juicer/ops/filter/__init__.py)
- [data_juicer/ops/filter/llm_analysis_filter.py](data_juicer/ops/filter/llm_analysis_filter.py)
- [data_juicer/ops/filter/llm_condition_filter.py](data_juicer/ops/filter/llm_condition_filter.py)
- [data_juicer/ops/mapper/__init__.py](data_juicer/ops/mapper/__init__.py)
- [data_juicer/ops/mapper/generate_qa_from_examples_mapper.py](data_juicer/ops/mapper/generate_qa_from_examples_mapper.py)
- [data_juicer/ops/mapper/generate_qa_from_text_mapper.py](data_juicer/ops/mapper/generate_qa_from_text_mapper.py)
- [data_juicer/ops/mapper/image_tagging_vlm_mapper.py](data_juicer/ops/mapper/image_tagging_vlm_mapper.py)
- [data_juicer/ops/mapper/llm_extract_mapper.py](data_juicer/ops/mapper/llm_extract_mapper.py)
- [data_juicer/ops/mapper/optimize_prompt_mapper.py](data_juicer/ops/mapper/optimize_prompt_mapper.py)
- [data_juicer/ops/mapper/optimize_qa_mapper.py](data_juicer/ops/mapper/optimize_qa_mapper.py)
- [data_juicer/utils/constant.py](data_juicer/utils/constant.py)
- [data_juicer/utils/llm_semantic_ops.py](data_juicer/utils/llm_semantic_ops.py)
- [data_juicer/utils/mm_utils.py](data_juicer/utils/mm_utils.py)
- [data_juicer/utils/model_utils.py](data_juicer/utils/model_utils.py)
- [docs/Operators.md](docs/Operators.md)
- [docs/op_doc_enhance_workflow/utils/model.py](docs/op_doc_enhance_workflow/utils/model.py)

</details>



This page documents Data-Juicer's comprehensive model integration system, which enables operators to leverage AI models across multiple backends (API, vLLM, HuggingFace, specialized models) for data processing tasks. The system provides unified interfaces for model lifecycle management, caching, and resource allocation.

For details on the two-phase model lifecycle implementation, see [Model Management System](#6.1). For backend-specific configurations, see [Supported Model Backends](#6.2). For operator implementations that use models, see [LLM-Powered Operators](#6.3) and [Multimodal Data Processing](#6.4).

## System Architecture

Data-Juicer's model integration abstracts the complexity of working with diverse model backends through a unified API. The architecture separates model preparation (configuration and registration) from model retrieval (loading and inference), enabling efficient distributed execution and serialization.

### Model Integration Architecture

```mermaid
graph TB
    subgraph "Operator Layer"
        OP["Operator __init__"]
        PROC["Operator process/compute_stats"]
    end
    
    subgraph "Model Lifecycle API"
        PREP["prepare_model()"]
        GET["get_model()"]
        MODELKEY["model_key (str identifier)"]
    end
    
    subgraph "Backend Preparation Functions"
        PREP_API["prepare_api_model()"]
        PREP_VLLM["prepare_vllm_model()"]
        PREP_HF["prepare_huggingface_model()"]
        PREP_FT["prepare_fasttext_model()"]
        PREP_KENLM["prepare_kenlm_model()"]
        PREP_DIFFUSION["prepare_diffusion_model()"]
        PREP_CUSTOM["prepare_*_model() specialized"]
    end
    
    subgraph "Model Registry & Cache"
        MODELZOO["MODEL_ZOO dict"]
        CACHE["Cache Check & Load"]
    end
    
    subgraph "Model Backends"
        API["ChatAPIModel/EmbeddingAPIModel/ResponsesAPIModel"]
        VLLM["vllm.LLM"]
        HF["transformers.AutoModel*"]
        SPECIALIZED["fasttext, kenlm, nltk, etc."]
    end
    
    subgraph "Model Download & Storage"
        CHECK["check_model()"]
        DJMC["DATA_JUICER_MODELS_CACHE"]
        DJEMH["DATA_JUICER_EXTERNAL_MODELS_HOME"]
        DOWNLOAD["wget from MODEL_LINKS/BACKUP_MODEL_LINKS"]
    end
    
    OP -->|"1. During init"| PREP
    PREP --> PREP_API
    PREP --> PREP_VLLM
    PREP --> PREP_HF
    PREP --> PREP_FT
    PREP --> PREP_KENLM
    PREP --> PREP_DIFFUSION
    PREP --> PREP_CUSTOM
    
    PREP_API -.->|"returns"| MODELKEY
    PREP_VLLM -.->|"returns"| MODELKEY
    PREP_HF -.->|"returns"| MODELKEY
    PREP_FT -.->|"returns"| MODELKEY
    
    MODELKEY -.->|"stored in operator"| OP
    
    PROC -->|"2. During processing"| GET
    GET -->|"uses model_key + rank + device"| CACHE
    CACHE -->|"if cached"| MODELZOO
    CACHE -->|"if not cached"| PREP_API
    CACHE -->|"if not cached"| PREP_VLLM
    CACHE -->|"if not cached"| PREP_HF
    CACHE -->|"if not cached"| PREP_FT
    
    PREP_API --> API
    PREP_VLLM --> VLLM
    PREP_HF --> HF
    PREP_FT --> SPECIALIZED
    PREP_KENLM --> SPECIALIZED
    
    API -.->|"cached in"| MODELZOO
    VLLM -.->|"cached in"| MODELZOO
    HF -.->|"cached in"| MODELZOO
    SPECIALIZED -.->|"cached in"| MODELZOO
    
    CHECK -->|"verifies local existence"| DJMC
    CHECK -->|"or checks"| DJEMH
    CHECK -->|"or downloads"| DOWNLOAD
    DOWNLOAD --> DJMC
```

**Sources:** [data_juicer/utils/model_utils.py:1-1023]()

### Two-Phase Model Lifecycle

The two-phase approach enables serialization for distributed execution:

**Phase 1: Preparation (`prepare_model`)** - Called during operator `__init__`:
- Returns a string `model_key` identifier.
- No actual model loading occurs at this stage.
- Operator can be serialized and sent to workers (Ray mode).

**Phase 2: Retrieval (`get_model`)** - Called during `process` or `compute_stats`:
- Uses `model_key`, `rank`, and `device` to load the model.
- Implements per-rank caching in `MODEL_ZOO` [data_juicer/utils/model_utils.py:55]().
- Returns actual model instance and optional processor.

```mermaid
sequenceDiagram
    participant OP as Operator.__init__
    participant PREP as prepare_model
    participant GET as get_model
    participant CACHE as MODEL_ZOO
    participant BACKEND as Backend Loader
    
    Note over OP: Initialization Phase
    OP->>PREP: prepare_model(model_type, model_name, **params)
    PREP-->>OP: model_key (string)
    Note over OP: Operator can now be serialized
    
    Note over OP: Processing Phase (rank 0)
    OP->>GET: get_model(model_key, rank=0, device)
    GET->>CACHE: Check MODEL_ZOO[model_key-0-device]
    alt Model not cached
        CACHE-->>GET: None
        GET->>BACKEND: Load model using model_key
        BACKEND-->>GET: (model, processor)
        GET->>CACHE: Store in MODEL_ZOO[model_key-0-device]
    else Model cached
        CACHE-->>GET: (model, processor)
    end
    GET-->>OP: (model, processor)
    
    Note over OP: Processing Phase (rank 1)
    OP->>GET: get_model(model_key, rank=1, device)
    GET->>CACHE: Check MODEL_ZOO[model_key-1-device]
    CACHE-->>GET: None (different rank)
    GET->>BACKEND: Load model
    BACKEND-->>GET: (model, processor)
    GET->>CACHE: Store in MODEL_ZOO[model_key-1-device]
    GET-->>OP: (model, processor)
```

**Sources:** [data_juicer/utils/model_utils.py:755-844](), [data_juicer/utils/model_utils.py:341-420]()

## Model Backend Support

Data-Juicer supports four categories of model backends, each with specific preparation functions:

### Backend Categories

| Backend Type | Preparation Function | Primary Use Cases | Key Features |
|--------------|---------------------|-------------------|--------------|
| **API Models** | `prepare_api_model()` | External LLM services | HTTP-based, no local resources, streaming support |
| **vLLM Models** | `prepare_vllm_model()` | High-throughput LLM inference | PagedAttention, tensor parallelism, batched generation |
| **HuggingFace** | `prepare_huggingface_model()` | Standard transformers/diffusers | AutoModel* classes, pipeline support, wide compatibility |
| **Specialized** | Multiple `prepare_*_model()` | Domain-specific tasks | FastText, KenLM, NLTK, RAM, etc. |

### API Model Backend

The API backend provides unified interfaces for OpenAI-compatible endpoints:

```mermaid
graph TB
    subgraph "API Model Classes"
        CHAT["ChatAPIModel"]
        EMBED["EmbeddingAPIModel"]
        RESP["ResponsesAPIModel"]
    end
    
    subgraph "Configuration"
        MODEL["model parameter"]
        ENDPOINT["endpoint (/chat/completions, /embeddings, /responses)"]
        RESPONSE_PATH["response_path (dot notation)"]
        CLIENT_PARAMS["OpenAI client params (base_url, api_key, etc.)"]
    end
    
    subgraph "OpenAI Client"
        CLIENT["openai.OpenAI client"]
        POST["client.post()"]
    end
    
    subgraph "External Services"
        OPENAI["OpenAI (ChatGPT, GPT-4o)"]
        CLAUDE["Anthropic (Claude)"]
        QWEN["Alibaba (Qwen)"]
        CUSTOM["Custom API servers"]
    end
    
    MODEL --> CHAT
    MODEL --> EMBED
    MODEL --> RESP
    ENDPOINT --> CHAT
    ENDPOINT --> EMBED
    ENDPOINT --> RESP
    RESPONSE_PATH --> CHAT
    RESPONSE_PATH --> EMBED
    RESPONSE_PATH --> RESP
    CLIENT_PARAMS --> CLIENT
    
    CHAT --> CLIENT
    EMBED --> CLIENT
    RESP --> CLIENT
    
    CLIENT --> POST
    POST --> OPENAI
    POST --> CLAUDE
    POST --> QWEN
    POST --> CUSTOM
```

Key implementation details:
- `ChatAPIModel.__call__(messages, **kwargs)` - For chat completion endpoints [data_juicer/utils/model_utils.py:220-252]().
- `EmbeddingAPIModel.__call__(input, **kwargs)` - For embedding endpoints [data_juicer/utils/model_utils.py:255-283]().
- `ResponsesAPIModel.__call__(input, **kwargs)` - For OpenAI Responses API [data_juicer/utils/model_utils.py:286-339]().
- `filter_arguments()` - Filters valid arguments for OpenAI client initialization [data_juicer/utils/model_utils.py:167-172]().

**Sources:** [data_juicer/utils/model_utils.py:181-339]()

### vLLM Backend

vLLM provides high-throughput inference with advanced optimizations:

```mermaid
graph LR
    subgraph "vLLM Configuration"
        MODELPATH["model path/name"]
        TP["tensor_parallel_size"]
        MAXLEN["max_model_len"]
        MAXSEQ["max_num_seqs"]
    end
    
    subgraph "vLLM Model"
        LLM["vllm.LLM instance"]
        CHAT["model.chat()"]
        GENERATE["model.generate()"]
    end
    
    subgraph "Sampling"
        SAMPLING["vllm.SamplingParams"]
        TEMP["temperature"]
        TOPP["top_p"]
        MAXTOK["max_tokens"]
    end
    
    subgraph "Constraints"
        NUMPROC["num_proc=1 in non-Ray mode"]
        RAYOK["Can parallelize in Ray mode"]
    end
    
    MODELPATH --> LLM
    TP --> LLM
    MAXLEN --> LLM
    MAXSEQ --> LLM
    
    LLM --> CHAT
    LLM --> GENERATE
    
    TEMP --> SAMPLING
    TOPP --> SAMPLING
    MAXTOK --> SAMPLING
    SAMPLING --> CHAT
    SAMPLING --> GENERATE
    
    NUMPROC -.->|"restricts"| LLM
    RAYOK -.->|"enables"| LLM
```

vLLM constraints:
- **Non-Ray mode**: Requires `num_proc=1` due to initialization limitations [data_juicer/ops/mapper/optimize_qa_mapper.py:110-112]().
- **Ray mode**: Supports parallel execution with actor-based model instances.
- **Tensor parallelism**: Enabled via `tensor_parallel_size` parameter [data_juicer/utils/model_utils.py:864]().

**Sources:** [data_juicer/utils/model_utils.py:845-927]()

### HuggingFace Backend

Provides access to the vast HuggingFace model ecosystem, including transformers and diffusers [data_juicer/utils/model_utils.py:577-627]().

```mermaid
graph TB
    subgraph "Model Loading"
        AUTOCONFIG["transformers.AutoConfig"]
        AUTOMODEL["transformers.AutoModel*"]
        AUTOPROCESSOR["transformers.AutoProcessor"]
    end
    
    subgraph "Model Types"
        CAUSAL["AutoModelForCausalLM"]
        SEQ2SEQ["AutoModelForSeq2SeqLM"]
        VISION["AutoModelForImageClassification"]
        MULTIMODAL["Various multimodal models"]
    end
    
    subgraph "Optional Pipeline"
        PIPELINE["transformers.pipeline()"]
        TASKS["task: text-generation, image-to-text, etc."]
    end
    
    subgraph "Configuration"
        MODELPATH["pretrained_model_name_or_path"]
        DEVICE["device / device_map"]
        DTYPE["torch_dtype"]
        TRUSTCODE["trust_remote_code"]
    end
    
    MODELPATH --> AUTOCONFIG
    AUTOCONFIG -->|"determines class"| AUTOMODEL
    AUTOMODEL --> CAUSAL
    AUTOMODEL --> SEQ2SEQ
    AUTOMODEL --> VISION
    AUTOMODEL --> MULTIMODAL
    
    MODELPATH --> AUTOPROCESSOR
    
    CAUSAL -->|"optional"| PIPELINE
    SEQ2SEQ -->|"optional"| PIPELINE
    VISION -->|"optional"| PIPELINE
    TASKS --> PIPELINE
    
    DEVICE --> AUTOMODEL
    DTYPE --> AUTOMODEL
    TRUSTCODE --> AUTOCONFIG
    TRUSTCODE --> AUTOPROCESSOR
```

**Sources:** [data_juicer/utils/model_utils.py:577-627]()

### Specialized Model Backends

Domain-specific models with custom preparation functions:

| Model Type | Function | Purpose | Model Files |
|------------|----------|---------|-------------|
| **FastText** | `prepare_fasttext_model()` | Language identification | `lid.176.bin` [data_juicer/utils/model_utils.py:61]() |
| **KenLM** | `prepare_kenlm_model()` | Language modeling, perplexity | `*.arpa.bin` [data_juicer/utils/model_utils.py:64]() |
| **RAM** | `prepare_ram_model()` | Image recognition/tagging | `ram_plus_swin_large_14m.pth` [data_juicer/utils/model_utils.py:68]() |
| **Diffusion** | `prepare_diffusion_model()` | Image generation/modification | Various SD models [data_juicer/utils/model_utils.py:633]() |
| **DWPose** | `prepare_dwpose_model()` | Pose estimation | `yolox_l.onnx` [data_juicer/utils/model_utils.py:82]() |
| **FastSAM** | `prepare_fastsam_model()` | Segmentation | `FastSAM-s.pt` [data_juicer/utils/model_utils.py:71]() |

**Sources:** [data_juicer/utils/model_utils.py:422-702]()

## Model Caching and Download

### Cache Hierarchy

```mermaid
graph TB
    subgraph "Model Resolution Order"
        CHECK["check_model(model_name)"]
    end
    
    subgraph "1. Local File System"
        LOCALPATH["Direct path (os.path.exists)"]
    end
    
    subgraph "2. External Model Home"
        DJEMH["DATA_JUICER_EXTERNAL_MODELS_HOME"]
        DJEMHPATH["Path: {DJEMH}/{model_name}"]
    end
    
    subgraph "3. Data Juicer Cache"
        DJMC["DATA_JUICER_MODELS_CACHE"]
        DJMCPATH["Path: ~/.data_juicer/models/{model_name}"]
    end
    
    subgraph "4. Download"
        PRIMARY["MODEL_LINKS"]
        BACKUP["BACKUP_MODEL_LINKS"]
        WGET["wget.download()"]
    end
    
    CHECK -->|"1st: Check"| LOCALPATH
    LOCALPATH -.->|"exists"| RETURN["Return path"]
    LOCALPATH -.->|"not exists"| DJEMH
    
    DJEMH -->|"2nd: Check"| DJEMHPATH
    DJEMHPATH -.->|"exists"| RETURN
    DJEMHPATH -.->|"not exists"| DJMC
    
    DJMC -->|"3rd: Check"| DJMCPATH
    DJMCPATH -.->|"exists"| RETURN
    DJMCPATH -.->|"not exists"| PRIMARY
    
    PRIMARY -->|"4th: Download"| WGET
    WGET -->|"success"| DJMCPATH
    WGET -->|"failure"| BACKUP
    BACKUP -->|"retry"| WGET
    BACKUP -->|"failure"| ERROR["Raise RuntimeError"]
```

Cache environment variables:
- `DATA_JUICER_MODELS_CACHE`: Primary cache directory [data_juicer/utils/cache_utils.py:29]().
- `DATA_JUICER_EXTERNAL_MODELS_HOME`: Colon-separated list of additional search paths [data_juicer/utils/cache_utils.py:28]().

**Sources:** [data_juicer/utils/model_utils.py:93-159]()

### Download Configuration

Model download uses a two-tier URL system:

```python
# Primary source
MODEL_LINKS = "https://dail-wlcb.oss-cn-wulanchabu.aliyuncs.com/data_juicer/models/"

# Backup sources (pattern matching)
BACKUP_MODEL_LINKS = {
    "lid.176.bin": "https://dl.fbaipublicfiles.com/fasttext/supervised-models/",
    "*.sp.model": "https://huggingface.co/edugp/kenlm/resolve/main/wikipedia/",
    # ...
}
```

**Sources:** [data_juicer/utils/model_utils.py:58-89]()

## LLM Operator Integration Patterns

LLM-powered operators follow standardized patterns for model integration. These operators are tagged with `🔗API`, `🌊vLLM`, or `🧩HF` in the operator schemas [docs/Operators.md:69-71]().

### Standard LLM Operator Structure

```mermaid
graph TB
    subgraph "Operator Initialization"
        INIT["__init__(api_or_hf_model, is_hf_model, enable_vllm, ...)"]
        PREP["prepare_model()"]
        STOREKEY["self.model_key = model_key"]
        SAMPLINGPARAMS["update_sampling_params()"]
    end
    
    subgraph "Processing Method"
        PROCESS["process_single(sample, rank) / process_batched(samples, rank)"]
        GETMODEL["get_model(model_key, rank, use_cuda)"]
        BUILDINPUT["Build input (format prompt)"]
        MESSAGES["Construct messages (system, user)"]
        INFERENCE["Model inference"]
        PARSEOUT["Parse output (regex/JSON)"]
        RETRY["Retry logic (try_num)"]
    end
    
    subgraph "Model Invocation Patterns"
        VLLMCALL["vLLM: model.chat(messages, sampling_params)"]
        HFCALL["HF: model(messages, return_full_text=False, **sampling_params)"]
        APICALL["API: model(messages, **sampling_params)"]
    end
    
    INIT --> PREP
    PREP --> STOREKEY
    INIT --> SAMPLINGPARAMS
    
    PROCESS --> GETMODEL
    GETMODEL -->|"returns (model, processor)"| BUILDINPUT
    BUILDINPUT --> MESSAGES
    MESSAGES --> INFERENCE
    
    INFERENCE --> VLLMCALL
    INFERENCE --> HFCALL
    INFERENCE --> APICALL
    
    VLLMCALL --> PARSEOUT
    HFCALL --> PARSEOUT
    APICALL --> PARSEOUT
    
    PARSEOUT -->|"failure"| RETRY
    RETRY -->|"try_num > 0"| MESSAGES
    RETRY -->|"try_num = 0"| RETURN["Return original/empty"]
    PARSEOUT -->|"success"| UPDATE["Update sample"]
```

**Sources:** [data_juicer/ops/mapper/optimize_qa_mapper.py:99-169](), [data_juicer/ops/mapper/generate_qa_from_text_mapper.py:86-131](), [data_juicer/ops/filter/llm_analysis_filter.py:139-167](), [data_juicer/ops/mapper/optimize_prompt_mapper.py:134-160]()

### Example: Optimize QA Mapper

The `OptimizeQAMapper` [data_juicer/ops/mapper/optimize_qa_mapper.py:24-25]() refines QA pairs using an LLM. It demonstrates the typical LLM operator flow:

```mermaid
sequenceDiagram
    participant CONFIG as Config/User
    participant INIT as OptimizeQAMapper.__init__
    participant PREP as prepare_model
    participant PROC as process_single
    participant GET as get_model
    participant LLM as LLM Backend (vLLM/HF/API)
    
    CONFIG->>INIT: api_or_hf_model, is_hf_model, enable_vllm, ...
    INIT->>INIT: Set system_prompt, input_template, qa_pair_template, output_pattern
    INIT->>INIT: Update sampling_params
    INIT->>PREP: prepare_model(model_type, pretrained_model_name_or_path, ...)
    PREP-->>INIT: model_key
    
    Note over PROC: Processing Phase
    PROC->>GET: get_model(self.model_key, rank, self.use_cuda())
    GET-->>PROC: model_instance
    
    PROC->>PROC: build_input(sample)
    PROC->>PROC: Construct messages (system_prompt, input_prompt)
    
    loop try_num times
        PROC->>LLM: model_instance.chat() or model_instance()
        LLM-->>PROC: raw_output
        PROC->>PROC: parse_output(raw_output)
        alt Parsed Q&A are valid
            break
        else Parsing failed
            PROC->>PROC: Log warning, continue retry
        end
    end
    
    PROC->>PROC: Update sample with optimized Q&A
```

**Sources:** [data_juicer/ops/mapper/optimize_qa_mapper.py:24-180]()

## Multimodal Model Integration

Multimodal operators integrate vision, audio, and language models. They handle special tokens and lazy loading of multimodal data.

### Multimodal Data Flow

```mermaid
graph TB
    subgraph "Input Processing"
        SAMPLE["Sample with text + MM paths"]
        LOADMM["load_data_with_context()"]
        CONTEXT["Fields.context cache"]
    end
    
    subgraph "Modality Handlers"
        LOADIMG["load_image(path_or_bytes)"]
        LOADAUD["load_audio(path, sampling_rate)"]
        LOADVID["load_video(path, mode)"]
    end
    
    subgraph "Model Processing"
        PROCESSOR["processor (tokenizer/feature extractor)"]
        INPUTS["Format inputs with special tokens"]
        MODEL["model.generate() or model()"]
    end
    
    subgraph "Output Generation"
        DECODE["processor.decode()"]
        PARSE["Parse and clean output"]
        METADATA["Store in Fields.meta or sample"]
    end
    
    SAMPLE --> LOADMM
    LOADMM --> CONTEXT
    LOADMM --> LOADIMG
    LOADMM --> LOADAUD
    LOADMM --> LOADVID
    
    LOADIMG --> PROCESSOR
    LOADAUD --> PROCESSOR
    LOADVID --> PROCESSOR
    
    PROCESSOR --> INPUTS
    INPUTS --> MODEL
    MODEL --> DECODE
    DECODE --> PARSE
    PARSE --> METADATA
```

**Sources:** [data_juicer/utils/mm_utils.py:145-181]()

### Special Tokens for Multimodal Content

Data-Juicer uses special tokens to represent multimodal content in text [data_juicer/utils/mm_utils.py:24-30]():

```python
# Default tokens (configurable via environment variables)
class SpecialTokens:
    image: str = "<__dj__image>"
    audio: str = "<__dj__audio>"
    video: str = "<__dj__video>"
    eoc: str = "<|__dj__eoc|>"  # End of chunk
```

These tokens are defined in `SpecialTokens` [data_juicer/utils/mm_utils.py:61-71]() and can be customized via environment variables prefixed with `_DJ_SPECIAL_TOKEN_` [data_juicer/utils/mm_utils.py:37-48](). The `DEFAULT_PREFIX` [data_juicer/utils/constant.py:13]() is used to construct these tokens.

**Sources:** [data_juicer/utils/mm_utils.py:59-71](), [data_juicer/utils/constant.py:11-13]()

## Summary

Data-Juicer's model integration system provides:

1.  **Unified API**: Single interface (`prepare_model`/`get_model`) for diverse backends.
2.  **Serialization Support**: Two-phase lifecycle enables distributed execution.
3.  **Efficient Caching**: Per-rank model caching with `MODEL_ZOO` [data_juicer/utils/model_utils.py:55]().
4.  **Flexible Backends**: API, vLLM, HuggingFace, and specialized model support.
5.  **Resource Management**: Intelligent GPU allocation and memory optimization.
6.  **Download Infrastructure**: Multi-tier cache hierarchy with automatic downloads.

For details, see [Model Management System](#6.1), [Supported Model Backends](#6.2), [LLM-Powered Operators](#6.3), and [Multimodal Data Processing](#6.4).

---

