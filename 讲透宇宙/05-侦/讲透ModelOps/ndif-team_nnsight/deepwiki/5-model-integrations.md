<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnsight · page 5 Model Integrations · fetched 2026-11-28 -->

# Model Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/developing/backends.md](docs/developing/backends.md)
- [docs/models/diffusion-model.md](docs/models/diffusion-model.md)
- [docs/models/index.md](docs/models/index.md)
- [docs/models/language-model.md](docs/models/language-model.md)
- [docs/models/nnsight-base.md](docs/models/nnsight-base.md)
- [docs/models/vision-language-model.md](docs/models/vision-language-model.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [src/nnsight/modeling/huggingface.py](src/nnsight/modeling/huggingface.py)
- [src/nnsight/modeling/mixins/remotable.py](src/nnsight/modeling/mixins/remotable.py)

</details>



## Purpose and Scope

This page provides an overview of the concrete model wrappers shipped with NNsight, including HuggingFace transformers, diffusion pipelines, vLLM runtimes, and tensor-parallel distributed configurations. NNsight wraps native model architectures to harmonize input preprocessing, batching, and device placement while exposing a unified tracing and intervention interface.

For deep technical details, implementation specifics, and advanced usage patterns, consult the respective child pages linked below.

---

## 5.1. TransformersModel and LanguageModel

`TransformersModel` is the primary wrapper for any HuggingFace `transformers` model [docs/models/index.md:20](). It leverages `transformers.pipeline` under the hood to manage task inference, preprocessors (tokenizers, image processors, feature extractors, and processors), chat templates, padding, and batch collation [src/nnsight/modeling/transformers.py:8-18](). It supports a variety of inference tasks, PEFT/LoRA adapter injection (`peft=<repo_id>`), opaque or chunked inputs, and streaming [docs/models/transformers-model.md:68-85]().

`LanguageModel` and `VisionLanguageModel` are maintained as thin, deprecated aliases that pin `task="text-generation"` and `task="image-text-to-text"` respectively, emitting an `NNsightDeprecationWarning` upon construction [docs/models/language-model.md:11-13](), [docs/models/vision-language-model.md:11-13]().

### TransformersModel Architecture Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Dataset"]
        TaskInference["Task Inference (text-generation, etc.)"]
    end

    subgraph "Code Entity Space"
        TM["TransformersModel (src/nnsight/modeling/transformers.py)"]
        Pipe["transformers.pipeline"]
        Enc["Preprocessors (Tokenizer / Processor)"]
        HF["HuggingFaceModel (src/nnsight/modeling/huggingface.py)"]
    end

    UserPrompt --> TM
    TM --> TaskInference
    TaskInference --> Pipe
    Pipe --> Enc
    Enc --> HF
```

Sources: [src/nnsight/modeling/transformers.py:8-21](), [docs/models/index.md:20](), [docs/models/language-model.md:11-14](), [docs/models/vision-language-model.md:11-14]()

For details, see [TransformersModel and LanguageModel](#5.1).

---

## 5.2. Diffusion Models

`DiffusionModel` adapts `diffusers` pipelines (such as Stable Diffusion, Flux, DiT, and SDXL) for NNsight tracing [docs/models/diffusion-model.md:11-13](). It coordinates complex iterative denoising loops, classifier-free guidance batch layouts, and multi-component sub-modules (UNet, text encoders, VAE) through specialized pipeline modules (`_PipelineModule` and `DiffusionBatcher`) [src/nnsight/modeling/diffusion.py:1-50](). It automatically infers pipeline architectures and constructs lazy meta pipelines on initialization [docs/models/diffusion-model.md:29-31]().

Sources: [src/nnsight/modeling/diffusion.py:1-50](), [docs/models/diffusion-model.md:11-13](), [docs/models/diffusion-model.md:29-31]()

For details, see [Diffusion Models](#5.2).

---

## 5.3. Lazy Loading, Meta Tensors, and Quantization

NNsight supports lightweight model initialization via `dispatch=False`, which builds the model architecture on the `meta` device using `MetaMixin` and `MetaDevice` torch function modes without allocating real memory for weights [docs/models/diffusion-model.md:31-32](). Real weights can be loaded on demand via `model.dispatch()` [docs/models/diffusion-model.md:122]().

Quantization formats (such as 4-bit `nf4`, `int8`, and `fp8` via bitsandbytes or transformers) are integrated directly into the `dtype` parameter [docs/models/quantization.md:13-17](). The quantization subsystem resolves load arguments (`resolve_load_kwargs`) to map names to quantizer configs while keeping computation dtypes and activation structures consistent [src/nnsight/modeling/quantization.py:70-80](), [tests/test_quantization.py:98-107]().

### Lazy Loading and Quantization Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        LoadRequest["User Initialization (dispatch=False, dtype='nf4')"]
        Sizing["Checkpoint Sizing & Footprint Estimates"]
    end

    subgraph "Code Entity Space"
        Meta["MetaMixin (src/nnsight/modeling/mixins/meta.py)"]
        Quant["quantization.py / resolve_load_kwargs (src/nnsight/modeling/quantization.py)"]
        bnb["BitsAndBytesConfig / FineGrainedFP8Config"]
        Dispatch["TransformersModel.dispatch()"]
    end

    LoadRequest --> Meta
    LoadRequest --> Quant
    Quant --> bnb
    Meta --> Sizing
    Dispatch -->|"Load Real Weights"| RealModel["Dispatched torch.nn.Module"]
```

Sources: [src/nnsight/modeling/quantization.py:70-80](), [src/nnsight/modeling/mixins/remotable.py:10-38](), [tests/test_quantization.py:98-107](), [docs/models/quantization.md:13-17](), [docs/models/diffusion-model.md:31-32](), [docs/models/diffusion-model.md:122]()

For details, see [Lazy Loading, Meta Tensors, and Quantization](#5.3).

---

## 5.4. Tensor Parallelism and Fragments

For models exceeding the memory capacity of a single GPU, NNsight provides a tensor parallelism subsystem (`modeling/tp`) compatible with `transformers` distributed configurations (`DistributedConfig(tp_size=N)`) [docs/models/index.md:34-35](). This subsystem manages sharding plans and tensor parallel envoys.

To ensure that user interventions operate on un-sharded, complete tensors rather than fragmented slices, `Fragments` automatically performs gather and split operations around sharded layers [src/nnsight/modeling/tp/fragments.py:1-40](). A CPU gloo test harness validates distributed behavior across multiple local processes [tests/test_quantization.py:10-11]().

Sources: [src/nnsight/modeling/tp/fragments.py:1-40](), [docs/models/index.md:34-35](), [tests/test_quantization.py:10-11]()

For details, see [Tensor Parallelism and Fragments](#5.4).

---

