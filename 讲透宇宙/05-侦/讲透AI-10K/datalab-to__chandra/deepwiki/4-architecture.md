<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 4 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/model/__init__.py](chandra/model/__init__.py)

</details>



Chandra is a document OCR system built on a three-layer architecture: user interfaces, core processing pipeline, and pluggable inference backends. The system uses the Strategy pattern to abstract between local (HuggingFace) and remote (vLLM) inference, with a unified output processing layer that transforms raw model output into multiple structured formats (HTML, Markdown, JSON, images).

**Key Architectural Components:**

| Component | Module | Role |
|-----------|--------|------|
| vLLM Backend | `chandra/model/vllm.py` | High-performance remote inference with retry logic |
| Output Processing | `chandra/output.py` | Transforms raw HTML into multiple structured formats |
| Settings | `chandra/settings.py` | Centralized configuration management |
| HuggingFace Backend | `chandra/model/hf.py` | Local PyTorch inference |
| InferenceManager | `chandra/model/__init__.py` | Central orchestrator and backend abstraction |

This page covers the high-level architecture and design patterns. For details on specific subsystems, see:
- [System Overview](#4.1) — Overall system architecture, component relationships, and design patterns.
- [Processing Pipeline](#4.2) — Detailed data flow from input files through inference to output generation.
- [Data Schemas](#4.3) — Documentation of `BatchInputItem`, `BatchOutputItem`, and `GenerationResult` schemas.

## Three-Layer Architecture

Chandra follows a three-layer architecture that separates user interfaces, processing logic, and inference backends:

**Layer 1: User Interfaces**

```mermaid
graph TB
    CLI["chandra CLI<br/>chandra/scripts/cli.py<br/>main()"]
    WebApp["chandra_app<br/>chandra/scripts/run_app.py<br/>Streamlit interface"]
    Screenshot["chandra_screenshot<br/>chandra/scripts/screenshot_app.py<br/>Visualization tool"]
    VLLM["chandra_vllm<br/>chandra/scripts/vllm.py<br/>Server launcher"]
    
    CLI --> CorePipeline["Core Processing Layer"]
    WebApp --> CorePipeline
    Screenshot --> CorePipeline
    VLLM -.-> VLLMServer["Launches vLLM<br/>Docker container"]
```

All entry points are defined as console scripts and share the same core pipeline.

**Layer 2: Core Processing Pipeline**

```mermaid
graph LR
    Input["input.py<br/>load_file()"]
    Manager["InferenceManager<br/>model/__init__.py<br/>generate()"]
    Output["output.py<br/>parse_markdown()<br/>parse_html()<br/>parse_chunks()<br/>extract_images()"]
    
    Input --> Manager
    Manager --> Output
```

The core pipeline consists of three stages: input loading (`chandra/input.py`), inference orchestration (`chandra/model/__init__.py`), and output transformation (`chandra/output.py`).

**Layer 3: Inference Backends**

```mermaid
graph TB
    Manager["InferenceManager"]
    
    HF["HuggingFace Backend<br/>chandra/model/hf.py<br/>load_model()<br/>generate_hf()"]
    VLLM["vLLM Backend<br/>chandra/model/vllm.py<br/>generate_vllm()"]
    
    Manager -->|"method='hf'"| HF
    Manager -->|"method='vllm'<br/>(default)"| VLLM
    
    HF --> LocalModel["Qwen2-VL Model<br/>Local PyTorch"]
    VLLM --> RemoteAPI["OpenAI Client<br/>HTTP API"]
```

The `InferenceManager` implements the Strategy pattern to abstract between two inference backends. The vLLM backend is the default due to higher throughput (batch_size=28 vs 1) and optimized resource usage.

**Sources:** [chandra/model/__init__.py:10-18](), [README.md:130-145]()

## Core Design Patterns

### Strategy Pattern for Inference Backend Selection

The `InferenceManager` class [chandra/model/__init__.py:10-18]() implements the Strategy pattern to enable runtime selection between local and remote inference without changing client code:

```python
# From chandra/model/__init__.py:10-18
class InferenceManager:
    def __init__(self, method: str = "vllm"):
        assert method in ("vllm", "hf"), "method must be 'vllm' or 'hf'"
        self.method = method

        if method == "hf":
            self.model = load_model()
        else:
            self.model = None
```

This design avoids loading heavy PyTorch models when using the vLLM backend, reducing memory overhead in production deployments. For more details on backend orchestration, see [Inference Manager](#5.1).

### Pipeline Pattern with Independent Stages

The system follows a three-stage pipeline where each stage operates independently:

| Stage | Module | Input | Output | Responsibility |
|-------|--------|-------|--------|----------------|
| **Input** | `chandra.input` | File paths | `List[BatchInputItem]` | Load PDFs/images, convert to PIL Images |
| **Inference** | `chandra.model` | `List[BatchInputItem]` | `List[GenerationResult]` | Generate raw HTML from images |
| **Output** | `chandra.output` | `GenerationResult` | `BatchOutputItem` | Parse HTML, extract layout blocks and Markdown |

For a step-by-step walkthrough of the data flow, see [Processing Pipeline](#4.2).

**Sources:** [chandra/model/__init__.py:20-65]()

## Data Flow Through the System

The following diagram shows the complete data transformation pipeline with actual code entities used at each stage:

**Data Flow Diagram**

```mermaid
flowchart TB
    subgraph "Input Stage"
        Files["File Paths<br/>str or Path"]
        LoadFile["load_file()<br/>chandra/input.py"]
        BatchItems["List[BatchInputItem]<br/>chandra/model/schema.py"]
    end
    
    subgraph "Inference Stage"
        Manager["InferenceManager.generate()<br/>chandra/model/__init__.py"]
        Decision{"method<br/>attribute"}
        
        HFPath["generate_hf()<br/>chandra/model/hf.py"]
        VLLMPath["generate_vllm()<br/>chandra/model/vllm.py"]
        
        Results["List[GenerationResult]<br/>chandra/model/schema.py"]
    end
    
    subgraph "Output Stage"
        ParseHTML["parse_html()<br/>chandra/output.py"]
        ParseMD["parse_markdown()<br/>chandra/output.py"]
        
        OutputItems["List[BatchOutputItem]<br/>chandra/model/schema.py"]
    end
    
    Files --> LoadFile
    LoadFile --> BatchItems
    
    BatchItems --> Manager
    Manager --> Decision
    
    Decision -->|"'hf'"| HFPath
    Decision -->|"'vllm'"| VLLMPath
    
    HFPath --> Results
    VLLMPath --> Results
    
    Results --> ParseHTML
    Results --> ParseMD
    
    ParseHTML --> OutputItems
    ParseMD --> OutputItems
```

**Sources:** [chandra/model/__init__.py:20-65](), [chandra/model/schema.py:1-48]()

## Configuration and Deployment

Chandra uses a centralized configuration system based on Pydantic's `BaseSettings` for type-safe environment variable loading. This allows the system to scale from local development to production vLLM clusters without code changes.

**Deployment Modes:**
1. **Local Development**: Uses the HuggingFace backend (`method='hf'`) for local PyTorch inference.
2. **Production vLLM**: Uses a remote vLLM server (`method='vllm'`) for high-throughput batch processing.
3. **Hosted API**: Connects to the [Datalab Hosted API](https://www.datalab.to/) for managed infrastructure.

For detailed configuration options, see [Settings System](#7.1).

**Sources:** [chandra/settings.py:1-45](), [README.md:38-42]()

---

