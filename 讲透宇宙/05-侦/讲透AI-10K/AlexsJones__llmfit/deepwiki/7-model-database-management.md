<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 7 Model Database Management · fetched 2026-11-19 -->

# Model Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODELS.md](MODELS.md)
- [data/hf_models.json](data/hf_models.json)
- [llmfit-core/data/hf_models.json](llmfit-core/data/hf_models.json)
- [scripts/scrape_hf_models.py](scripts/scrape_hf_models.py)

</details>



This document covers the lifecycle of llmfit's model database, from scraping metadata from HuggingFace to embedding it in the compiled binary. It details the JSON schema, the Python scraping pipeline, compile-time embedding, and runtime access patterns.

For information about how models are evaluated for hardware compatibility, see [Fit Analysis & Scoring](#3.3). For details on the in-memory data structures used at runtime, see [Data Structures](#5.3).

---

## Overview

llmfit ships with a curated database of over 100 LLM models embedded directly in its binary at compile time. The database is maintained through a Python scraping pipeline that queries HuggingFace's API, computes resource estimates, and outputs a JSON file that is embedded using Rust's `include_str!` macro. This architecture ensures llmfit remains a self-contained tool that requires no network access for its core fitting logic.

The model database lifecycle consists of three phases:
1. **Scraping**: Python script `scrape_hf_models.py` queries HuggingFace API and generates `data/hf_models.json` [scripts/scrape_hf_models.py:2-11]().
2. **Compilation**: JSON is embedded in the Rust binary via `include_str!`.
3. **Runtime**: JSON is deserialized into `ModelDatabase` and queried by the fit analysis engine.

Sources: [data/hf_models.json:1-255](), [scripts/scrape_hf_models.py:1-11]()

---

## Database Schema

The model database uses a flat JSON array structure where each entry represents a single LLM model with complete metadata and resource requirements.

### Core Schema

```mermaid
erDiagram
    "LlmModel" {
        string name "HuggingFace repo ID"
        string provider "Friendly org name"
        string parameter_count "Human readable, e.g. 7.6B"
        int parameters_raw "Exact parameter count"
        float min_ram_gb "Minimum RAM for Q4 quant"
        float recommended_ram_gb "Comfortable headroom"
        float min_vram_gb "GPU memory for weights"
        string quantization "Default quant level"
        int context_length "Max sequence length"
        string use_case "Brief description"
        string architecture "Model type identifier"
    }
    
    "MoeFields" {
        bool is_moe "True for MoE models"
        int num_experts "Total expert count"
        int active_experts "Active per token"
        int active_parameters "Active param count"
    }
    
    "LlmModel" ||--o| "MoeFields" : "optional MoE fields"
```

### Example Entry

[data/hf_models.json:1-29]() shows a typical entry for `reve-positions`, highlighting the schema used for discovered models:

```json
{
  "name": "brain-bzh/reve-positions",
  "provider": "brain-bzh",
  "parameter_count": "2K",
  "parameters_raw": 1629,
  "min_ram_gb": 1.0,
  "recommended_ram_gb": 2.0,
  "min_vram_gb": 0.5,
  "quantization": "Q4_K_M",
  "format": "gguf",
  "context_length": 4096,
  "use_case": "General purpose",
  "_discovered": true
}
```

Sources: [data/hf_models.json:1-255]()

---

## Scraping Pipeline

The `scrape_hf_models.py` script orchestrates the database generation process. It targets a curated list of models including Llama 3.3, Qwen 3.5, DeepSeek V4, and Mistral Small [scripts/scrape_hf_models.py:37-191]().

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        "TARGET_MODELS"["TARGET_MODELS<br/>scripts/scrape_hf_models.py:37-191"]
    end
    
    subgraph "HF API Integration"
        "HF_API"["HF_API<br/>scripts/scrape_hf_models.py:23"]
        "auth"["_auth_headers()<br/>scripts/scrape_hf_models.py:29-34"]
    end
    
    subgraph "Processing Logic"
        "scraper"["scrape_hf_models.py"]
        "moe_logic"["MoE Parameter Calculation"]
    end
    
    subgraph "Storage"
        "hf_models_json"["data/hf_models.json"]
    end
    
    "TARGET_MODELS" --> "scraper"
    "HF_API" --> "scraper"
    "auth" --> "scraper"
    "scraper" --> "moe_logic"
    "moe_logic" --> "hf_models_json"
```

The script supports parallel fetching via `--threads` and can discover new trending models beyond the curated `TARGET_MODELS` list using the `--discover` flag [scripts/scrape_hf_models.py:7-12]().

Sources: [scripts/scrape_hf_models.py:1-191](), [data/hf_models.json:1-255]()

---

## Child Pages

For detailed information on specific areas of model management, see the following child pages:

### [Model Catalog Reference](#7.1)
A comprehensive reference of the curated model catalog. Organized by provider (Meta, Mistral, Alibaba/Qwen, Google/Gemma, etc.), it lists parameters, context lengths, and intended use cases as defined in the `MODELS.md` documentation [MODELS.md:1-102]().

### [Updating the Database](#7.2)
Instructions for developers and advanced users on how to refresh the model database. This covers using the `scrape_hf_models.py` script with flags like `--discover` to find trending models [scripts/scrape_hf_models.py:9-11](), and using the `llmfit update` CLI command for runtime synchronization.

Sources: [MODELS.md:1-102](), [scripts/scrape_hf_models.py:1-11]()

---

