<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/model/__init__.py](chandra/model/__init__.py)
- [chandra/model/schema.py](chandra/model/schema.py)
- [chandra/model/util.py](chandra/model/util.py)
- [chandra/output.py](chandra/output.py)
- [chandra/prompts.py](chandra/prompts.py)
- [chandra/scripts/vllm.py](chandra/scripts/vllm.py)
- [chandra/settings.py](chandra/settings.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Chandra OCR system. It serves as a reference for onboarding engineers to understand the mapping between conceptual terminology and the underlying implementation.

## Core Concepts & Terminology

### Inference Methods
Chandra supports two primary modes of execution for the Vision Language Model (VLM).

*   **HF (HuggingFace):** Local inference mode using the `transformers` library. This mode loads the model weights directly into local GPU/CPU memory. It is orchestrated via `generate_hf` [chandra/model/hf.py:3-3]().
*   **vLLM:** Remote or optimized local inference using a high-throughput serving engine. This mode communicates with a server via an OpenAI-compatible API. It is orchestrated via `generate_vllm` [chandra/model/vllm.py:5-5]().

### Bounding Box (BBox) Scaling
The model predicts spatial coordinates for layout blocks.
*   **Normalized BBox:** The model outputs coordinates in a normalized range (typically 0-1000) regardless of the input image's actual resolution [chandra/prompts.py:73-73]().
*   **BBOX_SCALE:** A configuration setting (default: 1000) used to define the upper bound of this normalization [chandra/settings.py:16-16]().
*   **Denormalization:** The process of converting these 0-1000 coordinates back into actual pixel values based on the source image dimensions [chandra/output.py:203-227]().

### Layout Blocks
A structured representation of a document region. Each block is represented as a `LayoutBlock` dataclass [chandra/output.py:193-197]().
*   **Labels:** Semantic identifiers for blocks, such as `Equation-Block`, `Table`, or `Section-Header` [chandra/prompts.py:76-94]().
*   **Chunks:** The intermediate list of dictionaries containing the label, content, and bbox for every detected element on a page [chandra/model/schema.py:25-25]().

### Visual Preprocessing
*   **LANCZOS Resampling:** The high-quality interpolation method used when resizing images to fit model constraints [chandra/model/util.py:12-12]().
*   **Grid Scaling:** An algorithm in `scale_to_fit` that adjusts image dimensions to multiples of a `grid_size` (28 pixels) while maintaining aspect ratio and staying within pixel limits [chandra/model/util.py:6-65]().

**Sources:** [chandra/model/hf.py](), [chandra/model/vllm.py](), [chandra/settings.py](), [chandra/output.py](), [chandra/prompts.py](), [chandra/model/util.py]()

---

## Technical Component Mapping

The following diagram illustrates the relationship between high-level concepts and specific code entities.

### Conceptual to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["OCR Process"]
        B["Inference Request"]
        C["Layout Analysis"]
        D["Output Formatting"]
    end

    subgraph "Code Entity Space"
        A --> E["InferenceManager.generate()"]
        E --> F["BatchInputItem"]
        F --> G["generate_vllm() / generate_hf()"]
        G --> H["GenerationResult"]
        H --> I["parse_chunks()"]
        I --> J["LayoutBlock"]
        J --> K["parse_markdown() / parse_html()"]
        K --> L["BatchOutputItem"]
    end

    style E font-weight:bold
    style G font-weight:bold
    style L font-weight:bold
```
**Sources:** [chandra/model/__init__.py:10-65](), [chandra/model/schema.py:15-31](), [chandra/output.py:193-197]()

---

## Data Flow & Processing

### Inference Orchestration
The `InferenceManager` acts as the central router. It accepts a list of `BatchInputItem` and produces a list of `BatchOutputItem`.

```mermaid
graph LR
    subgraph "Input"
        Input["BatchInputItem (PIL Image + Prompt)"]
    end

    subgraph "Inference Logic (InferenceManager)"
        direction TB
        Route{"Method?"}
        HF["generate_hf"]
        VLLM["generate_vllm"]
        Route -- "hf" --> HF
        Route -- "vllm" --> VLLM
    end

    subgraph "Post-Processing"
        Raw["GenerationResult.raw"]
        PChunks["parse_chunks"]
        PHtml["parse_html"]
        PMd["parse_markdown"]
        ImgExt["extract_images"]
    end

    Input --> Route
    HF --> Raw
    VLLM --> Raw
    Raw --> PChunks
    PChunks --> PHtml
    PHtml --> PMd
    PChunks --> ImgExt
    PMd --> Output["BatchOutputItem"]
```
**Sources:** [chandra/model/__init__.py:10-65](), [chandra/model/schema.py:8-31](), [chandra/output.py:44-97](), [chandra/output.py:167-189]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **BatchInputItem** | Dataclass containing the image and prompt for a single page. | [chandra/model/schema.py:15-19]() |
| **BatchOutputItem** | The final result containing Markdown, HTML, and extracted image assets. | [chandra/model/schema.py:22-31]() |
| **detect_repeat_token** | Logic to identify if the model has entered an infinite loop of repeating text. | [chandra/model/util.py:68-101]() |
| **Markdownify** | A custom subclass of `MarkdownConverter` used to handle LaTeX math and tables. | [chandra/output.py:100-165]() |
| **OCR_LAYOUT_PROMPT** | The system prompt that instructs the model to include `data-bbox` and `data-label`. | [chandra/prompts.py:72-97]() |
| **scale_to_fit** | Function that resizes images to fit within the VLM's context window (max 3072x2048). | [chandra/model/util.py:6-65]() |
| **VLLM_API_BASE** | Environment variable defining the URL of the remote inference server. | [chandra/settings.py:20-20]() |
| **BASELINE_VRAM_GB** | Constant (80GB) used to scale vLLM batching parameters based on available hardware. | [chandra/scripts/vllm.py:11-13]() |

**Sources:** [chandra/model/schema.py](), [chandra/model/util.py](), [chandra/output.py](), [chandra/prompts.py](), [chandra/settings.py](), [chandra/scripts/vllm.py]()