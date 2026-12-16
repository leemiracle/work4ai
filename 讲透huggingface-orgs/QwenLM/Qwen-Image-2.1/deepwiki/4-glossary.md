<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Image-2.1 · page 4 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompt_rewrite/README.md](prompt_rewrite/README.md)
- [prompt_rewrite/prompts/system_prompt_edit.txt](prompt_rewrite/prompts/system_prompt_edit.txt)
- [prompt_rewrite/prompts/system_prompt_t2i.txt](prompt_rewrite/prompts/system_prompt_t2i.txt)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for repository-specific terms, architectural concepts, failure modes, and operational parameters used across the Qwen-Image-2.1 codebase and its prompt-rewriting subsystem. Each definition outlines the underlying mechanism, role in data flow, and relevant code pointers.

---

## Technical Definitions

### Block-Causal Attention
An attention variant utilized within the single-stream Diffusion Transformer (`DiT`) layers. It balances global context aggregation for text tokens with restricted spatial receptive fields for visual tokens, optimizing multi-modal cross-attention.

Sources: [`README.md:14-18`]()

### Canvas Image
The primary base image or reference plane upon which an image-editing operation or outpainting task is performed. In `prompt_rewrite/`, the canvas aspect ratio is dictated either by the model's generated `wh_ratio` or inherited via `ratio_follow`.

Sources: [`prompt_rewrite/README.md:111-114`]()

### CUDA Graph
A hardware-level execution optimization technique capturing sequences of CUDA kernels into a static graph structure. This eliminates CPU launch overhead during repetitive diffusion denoising steps or vLLM text generation decodes.

Sources: [`README.md:32-33`]()

### Data URI
A uniform resource identifier scheme used to inline image binary data directly into multimodal LLM chat payloads via base64 encoding (`data:image/png;base64,...`), avoiding disk roundtrips during online/offline API serving.

Sources: [`prompt_rewrite/README.md:60-64`]()

### DiT (Diffusion Transformer)
The core visual generation architecture of Qwen-Image-2.1. It relies on 32 Single-Stream DiT layers to process unified text and visual tokens without separate cross-attention modules.

Sources: [`README.md:14-15`]()

### FlagGems
A high-performance operator acceleration library integrated into serving environments to optimize tensor operations across diverse hardware backends.

Sources: [`README.md:34`]()

### Flow Matching
A generative modeling framework used for continuous normalizing flows during diffusion training and inference, replacing traditional noise-prediction objectives with velocity-field regression.

Sources: [`README.md:16-21`]()

### Leakage
A critical failure mode in image editing where the model unintentionally modifies image regions, styles, or subjects that were explicitly excluded from the user's edit instruction.

Sources: [`prompt_rewrite/prompts/system_prompt_edit.txt:32-33`]()

### Outpainting
An image editing operation that extends the canvas outward beyond its original boundaries, requiring the model to generate physically coherent new visual regions.

Sources: [`prompt_rewrite/prompts/system_prompt_edit.txt:49-50`]()

### Parse_ok
A boolean flag (`true` or `false`) within output records indicating whether the LLM prompt-enhancer output successfully parsed as the expected JSON answer contract.

Sources: [`prompt_rewrite/README.md:104-127`]()

### PE / t2i / edit
**PE** refers to the Prompt Enhancer subsystem (`prompt_rewrite/`). It branches into two specific tasks: **`t2i`** (Text-to-Image prompt expansion) and **`edit`** (Image Editing instruction rewriting).

Sources: [`prompt_rewrite/README.md:1-9`]()

### Prefix KV Cache
An optimization technique that caches and reuses Key-Value states for shared prompt prefixes (such as system prompts and multi-image templates) across inference batches to lower time-to-first-token latency.

Sources: [`README.md:18-33`]()

### Presence_penalty
A generation parameter used in transformers pipelines to penalize new tokens based on their presence in the generated text so far, preventing repetitive descriptions during prompt expansion.

Sources: [`prompt_rewrite/README.md:32-55`]()

### Profile
A configuration structure (defined in `pe_core.py`) that encapsulates task-specific parameters, system prompt paths, and schema validators for prompt rewriting.

Sources: [`prompt_rewrite/README.md:30-38`]()

### Ratio_follow
An output field unique to the `edit` task specifying which input image (e.g., `"<image1>"`) dictates the aspect ratio of the output canvas.

Sources: [`prompt_rewrite/README.md:108-115`]()

### RGBA
An image color format consisting of Red, Green, Blue, and Alpha channels. Qwen-Image-2.1 natively generates transparent images using alpha transparency via specialized prompt instructions.

Sources: [`README.md:19-120`]()

### TP (Tensor Parallelism)
A model-parallel strategy that splits individual transformer weight matrices across multiple GPUs (e.g., `--tp 2`) to accommodate large checkpoints within limited VRAM.

Sources: [`prompt_rewrite/README.md:55-56`]()

### Under-editing
A failure mode in image editing where the applied modification is too subtle or faint, causing the final output to be nearly indistinguishable from the unedited source image.

Sources: [`prompt_rewrite/prompts/system_prompt_edit.txt:34-35`]()

### vLLM-Omni
A high-performance serving stack providing step-wise execution, prefix KV caching, CUDA Graph decoding, and FP8 quantization for Qwen-Image-2.1.

Sources: [`README.md:32-33`]()

### Wh_ratio
An output field storing the selected aspect ratio string (e.g., `"16:9"`, `"1:1"`, `"2048x2048"`) used to initialize the generation canvas.

Sources: [`prompt_rewrite/README.md:102-113`]()

---

## System to Code Entity Mapping

The following diagrams bridge the natural language concepts of the prompting and generation pipelines to their concrete code entities.

### Prompt Rewriting Data Flow & Code Entities

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserInput["Raw User Prompt & Images"]
        TaskSelection["Task Selection (t2i / edit)"]
        EnhancedPrompt["Rewritten Descriptive Prompt"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CoreModule["pe_core.py"]
        ProfileObj["Profile Dataclass"]
        InferenceEngine["run_vllm.py / run_transformers.py"]
        JSONOutput["Output Record (positive_prompt, wh_ratio, ratio_follow, parse_ok)"]
    end

    UserInput --> CoreModule
    TaskSelection --> ProfileObj
    CoreModule --> InferenceEngine
    InferenceEngine --> JSONOutput
    JSONOutput --> EnhancedPrompt
```

Sources: [`prompt_rewrite/README.md:26-38`]()

### Diffusion Pipeline Execution Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TextQuery["Text Prompt / RGBA Request"]
        ImageRefs["Reference Images (Up to 10)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DiffusersPipeline["QwenImage21Pipeline"]
        DiTBackbone["32 Single-Stream DiT Layers"]
        FlowMatcher["Flow Matching Scheduler"]
    end

    TextQuery --> DiffusersPipeline
    ImageRefs --> DiffusersPipeline
    DiffusersPipeline --> DiTBackbone
    DiTBackbone --> FlowMatcher
```

Sources: [`README.md:14-20`, `README.md:52-111`]()