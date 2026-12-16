<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 3 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FULL_BENCHMARKS.md](FULL_BENCHMARKS.md)
- [README.md](README.md)
- [chandra/scripts/__init__.py](chandra/scripts/__init__.py)
- [chandra/scripts/app.py](chandra/scripts/app.py)
- [chandra/scripts/cli.py](chandra/scripts/cli.py)
- [chandra/scripts/run_app.py](chandra/scripts/run_app.py)

</details>



## Purpose and Scope

This guide covers all user-facing interfaces and features of the Chandra OCR system. It provides comprehensive documentation for users who want to process documents into structured formats (Markdown, HTML, JSON) while preserving layout information.

This page provides an overview of the available interfaces and their relationships. For detailed documentation of specific interfaces, see:
- Command-line usage: [Command-Line Interface](#3.1)
- Web applications: [Web Application](#3.2)
- Screenshot visualization: [Screenshot Tool](#3.3)
- vLLM server setup: [vLLM Server Launcher](#3.4)
- Working with outputs: [Output Formats](#3.5)

For initial setup and configuration, see [Getting Started](#2). For technical architecture details, see [Architecture](#4).

**Sources:** [README.md:1-187]()

---

## User Interface Overview

Chandra provides several primary entry points for document processing, defined as console scripts in the package configuration.

```mermaid
graph TB
    subgraph "Console Scripts"
        chandra["chandra<br/>(CLI tool)"]
        chandra_app["chandra_app<br/>(Streamlit interface)"]
        chandra_vllm["chandra_vllm<br/>(Server launcher)"]
    end
    
    subgraph "Script Implementations"
        cli_py["chandra/scripts/cli.py<br/>main() function"]
        app_py["chandra/scripts/run_app.py<br/>main() function"]
        vllm_py["chandra/scripts/vllm.py<br/>main() function"]
    end
    
    subgraph "Use Cases"
        batch["Batch Processing<br/>Multiple files/directories"]
        interactive["Interactive UI<br/>Single page testing"]
        server["Production Server<br/>High throughput"]
    end
    
    chandra --> cli_py
    chandra_app --> app_py
    chandra_vllm --> vllm_py
    
    cli_py --> batch
    app_py --> interactive
    vllm_py --> server
    
    batch --> |"Uses"| server
    interactive --> |"Can use"| server
```

**Sources:** [README.md:43-61](), [chandra/scripts/cli.py:183-196](), [chandra/scripts/run_app.py:6-21]()

---

## Inference Method Selection

Users can choose between two inference backends when processing documents via the `chandra` CLI or the `chandra_app` web interface. The `InferenceManager` class in `chandra/model/__init__.py` orchestrates this selection.

| Method | CLI Flag | Default Batch Size | Use Case |
|--------|---------|------------|----------|
| `vllm` (default) | `--method vllm` | 28 pages | Production, high-throughput batch processing. Requires a running vLLM server. |
| `hf` | `--method hf` | 1 page | Local development, single files, or when no server is available. |

### Method Workflow Comparison

```mermaid
flowchart LR
    subgraph "HuggingFace Method (hf)"
        input_hf["BatchInputItem"]
        load_model["InferenceManager(method='hf')"]
        gen_hf["generate_hf()<br/>chandra/model/hf.py"]
        output_hf["BatchOutputItem"]
        
        input_hf --> load_model
        load_model --> gen_hf
        gen_hf --> output_hf
    end
    
    subgraph "vLLM Method (vllm)"
        input_vllm["BatchInputItem"]
        client["InferenceManager(method='vllm')"]
        gen_vllm["generate_vllm()<br/>chandra/model/vllm.py"]
        output_vllm["BatchOutputItem"]
        
        input_vllm --> client
        client --> gen_vllm
        gen_vllm --> output_vllm
    end
    
    vllm_server["vLLM Docker Server<br/>(Launched via chandra_vllm)"]
    vllm_server -.->|"REST API"| gen_vllm
```

**Sources:** [chandra/scripts/cli.py:127-132](), [chandra/scripts/cli.py:197-205](), [chandra/model/__init__.py:8-17](), [README.md:130-144]()

---

## Document Processing Flow

The following diagram shows the complete user workflow from input to output, mapping user actions to specific code entities.

```mermaid
flowchart TD
    subgraph "User Input"
        user_file["Document File<br/>(PDF, PNG, JPG, etc.)"]
        user_config["CLI Options<br/>(page-range, max-tokens)"]
    end
    
    subgraph "Input Processing"
        load_file["load_file()<br/>chandra/input.py"]
        supported_files["get_supported_files()<br/>chandra/scripts/cli.py"]
        batch_input["BatchInputItem<br/>chandra/model/schema.py"]
    end
    
    subgraph "Inference Layer"
        inf_manager["InferenceManager<br/>chandra/model/__init__.py"]
        hf_backend["HFBackend<br/>chandra/model/hf.py"]
        vllm_backend["VLLMBackend<br/>chandra/model/vllm.py"]
    end
    
    subgraph "Output Processing"
        save_merged["save_merged_output()<br/>chandra/scripts/cli.py"]
        parse_layout["parse_layout()<br/>chandra/output.py"]
        batch_output["BatchOutputItem<br/>chandra/model/schema.py"]
    end
    
    subgraph "User Output"
        md_file[".md file"]
        html_file[".html file"]
        json_file["_metadata.json"]
        extracted_imgs["Extracted Images"]
    end
    
    user_file --> supported_files
    supported_files --> load_file
    load_file --> batch_input
    user_config --> inf_manager
    
    batch_input --> inf_manager
    inf_manager --> hf_backend
    inf_manager --> vllm_backend
    
    hf_backend --> batch_output
    vllm_backend --> batch_output
    
    batch_output --> save_merged
    save_merged --> md_file
    save_merged --> html_file
    save_merged --> json_file
    save_merged --> extracted_imgs
```

**Sources:** [chandra/scripts/cli.py:12-40](), [chandra/scripts/cli.py:42-122](), [chandra/input.py:7-20](), [chandra/model/schema.py:9-12]()

---

## Common Usage Patterns

### Basic Document Processing

The most common workflow is processing a single document or directory using the CLI:

```bash
# Single file, with vllm server (default)
chandra input.pdf ./output

# Process all files in a directory with local model
chandra ./documents ./output --method hf

# Specific page range for PDF
chandra report.pdf ./output --page-range "1-5,10"
```

The CLI handles file discovery via `get_supported_files` [chandra/scripts/cli.py:12-40]() and manages the per-page results loop to save final artifacts using `save_merged_output` [chandra/scripts/cli.py:42-122]().

**Sources:** [README.md:129-135](), [chandra/scripts/cli.py:221-255]()

### Interactive Web Interface

For interactive exploration, the `chandra_app` command launches a Streamlit interface:

```bash
chandra_app
```

The app logic in `chandra/scripts/app.py` allows users to:
- Upload files and select specific PDF pages [chandra/scripts/app.py:91-110]().
- Choose between `hf` and `vllm` model modes [chandra/scripts/app.py:77-82]().
- Visualize detected layouts with bounding boxes using `draw_layout` [chandra/scripts/app.py:63]().
- View rendered HTML and raw text results side-by-side [chandra/scripts/app.py:128-151]().

**Sources:** [chandra/scripts/app.py:1-154](), [README.md:154-160]()

### Server Deployment

For high-throughput environments, the `chandra_vllm` command launches a vLLM inference server. This is typically done via Docker to ensure a consistent environment for the underlying vision-language model.

For details, see [vLLM Server Launcher](#3.4).

**Sources:** [README.md:162-168]()

---

## Output Directory Structure

Each file processed by the CLI creates a subdirectory in the target output path containing several files:

| File Type | Path Pattern | Description |
|-----------|--------------|-------------|
| **Markdown** | `<filename>/<filename>.md` | The final OCR text formatted as Markdown [chandra/scripts/cli.py:98-100](). |
| **HTML** | `<filename>/<filename>.html` | The structured OCR output in HTML format [chandra/scripts/cli.py:103-106](). |
| **Metadata** | `<filename>/<filename>_metadata.json` | JSON containing page info, token counts, and bounding boxes [chandra/scripts/cli.py:109-119](). |
| **Images** | `<filename>/<image_name>.png` | Cropped images and diagrams extracted from the document [chandra/scripts/cli.py:89-95](). |

For details on the specific data contained in these files, see [Output Formats](#3.5).

**Sources:** [chandra/scripts/cli.py:51-122](), [README.md:146-152]()

---

## Performance and Parallelism

Chandra is designed for batch efficiency, especially when using the `vllm` method.

- **Batch Size**: The CLI defaults to a batch size of 28 for `vllm` to saturate GPU compute, whereas `hf` defaults to 1 to avoid OOM (Out of Memory) errors on standard consumer hardware [chandra/scripts/cli.py:197-205]().
- **Max Workers**: The `--max-workers` flag controls parallel request handling when communicating with a remote vLLM server [chandra/scripts/cli.py:146-150]().
- **Page Selection**: Use `--page-range` to limit processing to relevant sections of large PDFs, saving time and compute [chandra/scripts/cli.py:134-138]().

**Sources:** [chandra/scripts/cli.py:124-182](), [README.md:137-144]()

---

