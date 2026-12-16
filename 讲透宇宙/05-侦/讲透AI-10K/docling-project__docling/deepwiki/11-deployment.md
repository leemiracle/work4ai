<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 11 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/.agents/skills/docling/SKILL.md](docling/.agents/skills/docling/SKILL.md)
- [docling/.agents/skills/docling/references/python-sdk.md](docling/.agents/skills/docling/references/python-sdk.md)
- [docling/cli/models.py](docling/cli/models.py)
- [docling/cli/tools.py](docling/cli/tools.py)
- [docling/pipeline/native_pdf_pipeline.py](docling/pipeline/native_pdf_pipeline.py)
- [docling/utils/model_downloader.py](docling/utils/model_downloader.py)
- [docs/getting_started/installation.md](docs/getting_started/installation.md)
- [docs/getting_started/quickstart.md](docs/getting_started/quickstart.md)
- [docs/usage/advanced_options.md](docs/usage/advanced_options.md)
- [tests/test_cli_tools.py](tests/test_cli_tools.py)

</details>



## Purpose and Scope

This page provides a technical overview of deploying Docling in production environments. It focuses on the high-level orchestration of models, environment configuration, and deployment patterns. Docling is designed to be flexible, supporting everything from local CPU-based processing to GPU-accelerated containerized clusters.

For detailed technical specifications on sub-topics, refer to the following child pages:

- **[Model Artifacts Management](#11.1)**: Detailed guide on pre-fetching model weights, HuggingFace Hub integration, and managing the `artifacts_path` for air-gapped or restricted environments.
- **[Production Considerations](#11.2)**: In-depth coverage of performance tuning, resource allocation, concurrency limits, and scaling strategies using distributed processing.

---

## Deployment Architecture Overview

### System Entity Mapping

This diagram bridges the high-level deployment concepts in natural language to the corresponding specific code entities and configuration settings in the Docling codebase:

```mermaid
graph TB
    subgraph "Application_Layer"
        DC["DocumentConverter<br/>docling/document_converter.py"]
        PO["PipelineOptions<br/>docling/datamodel/pipeline_options.py"]
        SET["settings (AppSettings)<br/>docling/datamodel/settings.py"]
    end
    
    subgraph "Model_Provisioning"
        DM["download_models()<br/>docling/utils/model_downloader.py"]
        DHF["download_hf_model()<br/>docling/models/utils/hf_model_download.py"]
        CACHE["Local model artifacts cache<br/>settings.cache_dir / 'models'"]
    end
    
    subgraph "Model_Implementations"
        LAYOUT["LayoutObjectDetectionModel<br/>docling/models/stages/layout/layout_model.py"]
        TABLE_V2["TableStructureModel<br/>docling/models/stages/table_structure/table_structure_model.py"]
        OCR["RapidOcrModel<br/>docling/models/stages/ocr/rapid_ocr_model.py"]
        CODE_FORMULA["CodeFormulaModel<br/>docling/models/stages/code_formula/code_formula_model.py"]
    end
    
    subgraph "Runtime_Configuration"
        BATCH["BatchConcurrencySettings<br/>docling/datamodel/settings.py"]
        INF["InferenceSettings<br/>docling/datamodel/settings.py"]
    end
    
    DC --> PO
    DC --> SET
    
    PO --> LAYOUT
    PO --> TABLE_V2
    PO --> OCR
    
    LAYOUT --> DM
    TABLE_V2 --> DM
    OCR --> DM
    CODE_FORMULA --> DM
    
    DM --> DHF
    DHF --> CACHE
    
    SET --> BATCH
    SET --> INF
```

- The `DocumentConverter` class [docling/document_converter.py:65-71]() orchestrates document processing by selecting pipelines and models based on `PipelineOptions` configured from `settings` [docling/datamodel/settings.py:61-74]().
- Models like layout detection, `TableStructureModel`, and `RapidOcrModel` declare their artifact dependencies and are fetched via `download_models()` [docling/utils/model_downloader.py:149-185]().
- Model artifacts are cached locally, defaulting under the `settings.cache_dir / "models"` directory.
- Runtime concurrency and inference settings are managed globally through `BatchConcurrencySettings` and `InferenceSettings` in the `settings` singleton.

Sources: [docling/document_converter.py:65-150](), [docling/datamodel/settings.py:61-74](), [docling/utils/model_downloader.py:149-185]()

---

## Model Management Overview

Docling depends on several families of ML models for key functions — layout analysis, OCR, table parsing, enrichment, and vision-language understanding. Managing these efficiently is critical for production readiness.

### Model Download and Caching Lifecycle

```mermaid
graph LR
    CLI["docling models download CLI<br/>docling/cli/models.py"]
    DM_FUNC["download_models() API<br/>docling/utils/model_downloader.py"]
    HF_DL["download_hf_model() utility<br/>docling/models/utils/hf_model_download.py"]
    CACHE["Local artifacts cache<br/>settings.artifacts_path or settings.cache_dir"]
    
    CLI --> DM_FUNC
    DM_FUNC --> HF_DL
    HF_DL --> CACHE
```

- The `download_models()` utility provides a comprehensive way to prefetch various model artifact sets, including layout detection, table structure recognition, OCR engines (`RapidOcrModel`, `EasyOcrModel`, `NemotronOcrModel`), enrichment models, and Vision-Language Models (VLMs) [docling/utils/model_downloader.py:149-185]().
- Artifacts are locally cached, with a default location under `settings.cache_dir / "models"`. This location can be overridden by specifying `artifacts_path` or setting the `DOCLING_ARTIFACTS_PATH` environment variable [docs/usage/advanced_options.md:70-97]().
- The Docling CLI exposes `docling models download` via `docling/cli/models.py` to simplify downloading model sets with optional flags for customization, language selections, and forced updates [docling/cli/models.py:126-195]().

Sources: [docling/utils/model_downloader.py:149-185](), [docling/cli/models.py:126-195](), [docs/usage/advanced_options.md:70-97]()

---

## Dependency Management and Packaging

Docling provides two main installation packaging options allowing deployment teams to tailor dependency footprints to their needs:

| Package          | Description                                                     | Relevant Code References                                         |
|------------------|-----------------------------------------------------------------|-----------------------------------------------------------------|
| `docling`        | Full-featured package; all optional extras included by default. | Requires `typer` and `rich` for CLI [docling/cli/models.py:12-29]() |
| `docling-slim`   | Minimal base package; requires explicit extras for features.    | Requires explicit `ocr`, `vlm`, `cli` extras to enable models   |

The extras tags control optional dependencies such as OCR toolkits (`easyocr`, `rapidocr`, `tesserocr`, `ocrmac`), vision-language models (`vlm`), audio processing (`asr`), and CLI command support, enabling customized deployments that keep resource usage minimal [docs/getting_started/installation.md:77-87]().

Sources: [docling/cli/models.py:12-29](), [docs/getting_started/installation.md:77-87]()

---

## Environment and Runtime Configuration

### Centralized Configuration via `settings`

Docling uses a singleton `settings` instance of `AppSettings` to aggregate runtime configuration, populated from environment variables prefixed by `DOCLING_`. Key configurable parameters include:

| Setting               | Env Variable                         | Default                                | Description                                                       |
|-----------------------|------------------------------------|--------------------------------------|-------------------------------------------------------------------|
| `artifacts_path`       | `DOCLING_ARTIFACTS_PATH`            | `None`                               | Overrides default model cache directory for artifact storage [docling/datamodel/settings.py:71]() |
| `cache_dir`            | `DOCLING_CACHE_DIR`                  | `~/.cache/docling`                   | Base directory for caching models and other pipeline artifacts [docling/datamodel/settings.py:70]() |
| `compile_torch_models` | `DOCLING_INFERENCE_COMPILE_TORCH_MODELS` | `False`                       | Enable PyTorch JIT compilation acceleration for supported models [docling/datamodel/settings.py:58]() |

Temporary configuration overrides at runtime are supported via the `settings.scoped()` context manager [docling/datamodel/settings.py]() for diagnostics or performance experiments.

### Concurrency and Resource Allocation

Batch processing and concurrency are controlled via `BatchConcurrencySettings` in `settings.perf` [docling/datamodel/settings.py]() with parameters controlling document-level batches, page-level batching, and micro-batches for model inference. For CPU-bound usage, it is recommended to set `OMP_NUM_THREADS=1` in the environment to avoid thread oversubscription during model inference.

Sources: [docling/datamodel/settings.py](), [docs/usage/advanced_options.md:70-97]()

---

## Summary

Deploying Docling in production involves coordinated management across model provisioning, environment configuration, and runtime execution:

1. **Model Management**: Use the `download_models()` API or `docling models download` CLI to prefetch and cache required model artifacts [docling/utils/model_downloader.py:149-185](), [docling/cli/models.py:126-195](). This ensures predictable startup times and supports offline or restricted environments through configurable artifact paths [docs/usage/advanced_options.md:70-97]().

2. **Configuration**: Tune concurrency, batch sizes, and hardware acceleration options via the `settings` singleton [docling/datamodel/settings.py](), driven by environment variables and optionally overridden in scoped contexts at runtime.

3. **Pipeline and Resource Control**: Align batch concurrency and stage settings with available hardware resources, leveraging threading controls and profiling (covered in [Production Considerations](#11.2)).

For comprehensive details on these deployment aspects, refer to the child pages:

- **[Model Artifacts Management](#11.1)**
- **[Production Considerations](#11.2)**

---

# Child Pages

## 11.1 Model Artifacts Management

Covers:

- Downloading and caching HuggingFace model weights.
- Using `artifacts_path` to configure local storage of models.
- Managing updates and offline deployment workflows.

## 11.2 Production Considerations

Covers:

- Optimizing performance and profiling pipeline stages.
- Configuring batch sizes, concurrency, and resource budgets.
- Managing timeouts and error handling for robust production use.
- Employing Jobkit for horizontally scaling workload distribution.

---

Sources:  
[docling/utils/model_downloader.py:149-185](),  
[docling/cli/models.py:126-195](),  
[docling/datamodel/settings.py](),  
[docling/document_converter.py:65-150](),  
[docs/getting_started/installation.md:77-87](),  
[docs/usage/advanced_options.md:70-97]()

---

