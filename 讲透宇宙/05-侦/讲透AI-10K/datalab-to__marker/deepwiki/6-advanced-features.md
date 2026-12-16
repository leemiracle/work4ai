<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 6 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/processors/llm/llm_complex.py](marker/processors/llm/llm_complex.py)
- [marker/processors/llm/llm_form.py](marker/processors/llm/llm_form.py)
- [marker/processors/llm/llm_handwriting.py](marker/processors/llm/llm_handwriting.py)
- [marker/processors/llm/llm_image_description.py](marker/processors/llm/llm_image_description.py)
- [marker/processors/llm/llm_table.py](marker/processors/llm/llm_table.py)
- [marker/processors/llm/llm_table_merge.py](marker/processors/llm/llm_table_merge.py)
- [marker/services/__init__.py](marker/services/__init__.py)
- [marker/services/claude.py](marker/services/claude.py)
- [marker/services/gemini.py](marker/services/gemini.py)
- [marker/services/ollama.py](marker/services/ollama.py)
- [marker/services/openai.py](marker/services/openai.py)

</details>



This page provides an overview of Marker's advanced capabilities that extend beyond basic document processing. The primary advanced feature is LLM integration for enhanced accuracy, along with specialized extraction modes, debugging tools, and benchmarking utilities.

**Related Pages:**
- [LLM Integration and Hybrid Mode](#6.1) — Overview of LLM integration architecture, the `--use_llm` flag, and the `BaseLLMProcessor` hierarchy.
- [LLM Processors](#6.2) — Detailed documentation of all LLM-enhanced processors for tables, forms, equations, and images.
- [LLM Service Providers](#6.3) — Documentation of the LLM service abstraction for Gemini, OpenAI, Claude, Ollama, and Azure.
- [Structured Data Extraction](#6.4) — Guide to using `ExtractionConverter` for schema-based data extraction and `TableConverter`.
- [Debugging and Diagnostics](#6.5) — Documentation of debugging features, the `--debug` flag, and `DebugProcessor`.
- [Benchmarking and Evaluation](#6.6) — Guide to the benchmarking system, TEDS scoring, and the `benchmarks/` directory.

## Overview of Advanced Features

Marker provides several advanced features that enhance document processing beyond the core pipeline:

| Feature Category | Description | Key Components |
|------------------|-------------|----------------|
| **LLM Integration** | AI-powered content enhancement and correction | `BaseLLMProcessor`, `BaseService`, specialized LLM processors |
| **Structured Extraction** | Schema-based data extraction from documents | `ExtractionConverter`, `TableConverter` |
| **Debugging Tools** | Visual diagnostics and troubleshooting | `DebugProcessor`, `--debug` flag |
| **Benchmarking** | Performance evaluation and quality metrics | `benchmarks/` scripts, TEDS scoring |

### Advanced Features Architecture

```mermaid
graph TB
    subgraph "Core Pipeline"
        CorePipeline["PdfConverter<br/>Default Processing"]
    end
    
    subgraph "LLM Enhancement"
        LLMFlag["use_llm: true"]
        LLMService["BaseService<br/>Gemini/OpenAI/Claude/Ollama"]
        LLMProcessors["LLM Processors<br/>LLMTableProcessor/LLMFormProcessor"]
    end
    
    subgraph "Specialized Modes"
        TableOnly["TableConverter<br/>Table-focused extraction"]
    end
    
    subgraph "Diagnostics"
        Debug["DebugProcessor<br/>--debug flag"]
        Benchmark["Benchmarking<br/>benchmarks/ directory"]
    end
    
    CorePipeline --> LLMFlag
    LLMFlag --> LLMService
    LLMService --> LLMProcessors
    
    CorePipeline --> TableOnly
    CorePipeline --> Debug
    CorePipeline --> Benchmark
```

**Sources:** [marker/converters/pdf.py:59-111](), [marker/processors/llm/__init__.py:37-207]()

## LLM Integration

Marker's LLM integration provides AI-powered enhancement of document processing through multiple service providers and specialized processors. The LLM system operates as an optional layer enabled with the `use_llm` configuration flag [marker/converters/pdf.py:71-74]().

### LLM System Components

**LLM Services and Processor Hierarchy**

```mermaid
graph TB
    subgraph "Service Layer"
        BaseService["BaseService<br/>retry_wait_time, max_retries"]
        GoogleGemini["GoogleGeminiService<br/>default_llm_service"]
        OpenAI["OpenAIService<br/>chat.completions.parse"]
        Claude["ClaudeService<br/>messages.parse"]
        Ollama["OllamaService<br/>/api/generate"]
    end
    
    subgraph "Processor Base Classes"
        BaseLLMProcessor["BaseLLMProcessor<br/>max_concurrency: 3"]
        BaseLLMSimple["BaseLLMSimpleBlockProcessor<br/>single block processing"]
        BaseLLMComplex["BaseLLMComplexBlockProcessor<br/>complex logic, ThreadPoolExecutor"]
    end
    
    subgraph "Specialized Processors"
        LLMTable["LLMTableProcessor<br/>table HTML correction"]
        LLMTableMerge["LLMTableMergeProcessor<br/>cross-page merging"]
        LLMForm["LLMFormProcessor<br/>form restructuring"]
        LLMImage["LLMImageDescriptionProcessor<br/>image captions"]
        LLMComplex["LLMComplexRegionProcessor<br/>markdown conversion"]
    end
    
    BaseService --> GoogleGemini
    BaseService --> OpenAI
    BaseService --> Claude
    BaseService --> Ollama
    
    BaseLLMProcessor --> BaseLLMSimple
    BaseLLMProcessor --> BaseLLMComplex
    
    BaseLLMComplex --> LLMTable
    BaseLLMComplex --> LLMTableMerge
    BaseLLMSimple --> LLMForm
    BaseLLMSimple --> LLMImage
    BaseLLMSimple --> LLMComplex
```

**Sources:** [marker/processors/llm/__init__.py:37-180](), [marker/converters/pdf.py:82-112](), [marker/services/__init__.py:12-20](), [marker/services/gemini.py:134-142](), [marker/services/openai.py:18-24](), [marker/services/claude.py:17-21](), [marker/services/ollama.py:15-20]()

### Enabling LLM Processing

LLM processing is enabled through the `PdfConverter` configuration. By default, it uses `GoogleGeminiService` [marker/converters/pdf.py:112]().

| Configuration | Type | Default | Description |
|---------------|------|---------|-------------|
| `use_llm` | `bool` | `False` | Enable LLM enhancement processors [marker/converters/pdf.py:71-74]() |
| `llm_service` | `str` | `None` | Override default LLM service class name [marker/converters/pdf.py:119]() |
| `default_llm_service` | `BaseService` | `GoogleGeminiService` | Default service class used if `use_llm` is true [marker/converters/pdf.py:112]() |

**LLM Integration in PdfConverter**

```mermaid
graph TD
    Init["PdfConverter.__init__()"] --> CheckLLM{"use_llm or<br/>llm_service param?"}
    CheckLLM -->|No| NoLLM["llm_service = None"]
    CheckLLM -->|Yes| SelectService{"llm_service<br/>param provided?"}
    
    SelectService -->|Yes| CustomService["strings_to_classes()<br/>resolve_dependencies()"]
    SelectService -->|No| DefaultService["default_llm_service<br/>= GoogleGeminiService"]
    
    CustomService --> InjectService["artifact_dict['llm_service']<br/>= llm_service"]
    DefaultService --> InjectService
    
    InjectService --> InitProcessors["initialize_processors()<br/>Pass llm_service to processors"]
    NoLLM --> InitProcessors
    
    InitProcessors --> ProcessorCheck["BaseLLMProcessor checks<br/>self.use_llm flag"]
```

**Sources:** [marker/converters/pdf.py:153-161](), [marker/processors/llm/__init__.py:60-67]()

### Available LLM Processors

Marker includes a suite of processors designed to fix specific structural issues using LLM vision capabilities:

- **Tables**: `LLMTableProcessor` uses HTML-based prompts to correct values and headers [marker/processors/llm/llm_table.py:43-88](). `LLMTableMergeProcessor` handles tables spanning multiple pages [marker/processors/llm/llm_table_merge.py:51-117]().
- **Forms**: `LLMFormProcessor` converts complex forms into standardized label-value tables [marker/processors/llm/llm_form.py:14-63]().
- **Handwriting**: `LLMHandwritingProcessor` performs OCR on handwritten regions [marker/processors/llm/llm_handwriting.py:13-34]().
- **Visuals**: `LLMImageDescriptionProcessor` generates textual captions for figures and pictures [marker/processors/llm/llm_image_description.py:18-41]().
- **Complex Regions**: `LLMComplexRegionProcessor` uses Markdown-based prompts to parse non-standard layouts [marker/processors/llm/llm_complex.py:14-52]().
- **Math**: `LLMEquationProcessor` and `LLMMathBlockProcessor` handle specialized mathematical content [marker/converters/pdf.py:103-105]().

For details, see [LLM Processors](#6.2).

## Structured Data Extraction

Marker provides specialized converters for extracting structured data:

| Component | Purpose |
|-----------|---------|
| `TableConverter` | A specialized version of `PdfConverter` that focuses exclusively on extracting `Table`, `Form`, and `TableOfContents` blocks. |
| `ExtractionConverter` | Orchestrates schema-based data extraction using LLMs and Pydantic models. |

For details, see [Structured Data Extraction](#6.4).

## Debugging and Diagnostics

Marker includes robust debugging tools to visualize the document layout and internal block structure.

- **`DebugProcessor`**: This processor is part of the default pipeline [marker/converters/pdf.py:110]() and handles the generation of debug artifacts when the `--debug` flag is active.
- **Output Formats**: Debug mode produces high-resolution layout images and JSON representations of the internal `Document` state, including normalized bounding boxes (0-1000 range) for LLM context [marker/processors/llm/__init__.py:82-105]().

For details, see [Debugging and Diagnostics](#6.5).

## Benchmarking and Evaluation

The system includes comprehensive benchmarking utilities to measure both performance and quality.

- **TEDS Scoring**: Used specifically for table extraction accuracy evaluation.
- **Throughput**: Measures pages-per-second (PPS) across different hardware configurations (CUDA vs. CPU/MPS).
- **LLM-based Scoring**: Uses models to compare generated markdown against ground truth for semantic similarity.

For details, see [Benchmarking and Evaluation](#6.6).

**Sources:** [marker/converters/pdf.py:82-111](), [marker/processors/llm/__init__.py:37-207](), [marker/services/__init__.py:12-55]()

---

