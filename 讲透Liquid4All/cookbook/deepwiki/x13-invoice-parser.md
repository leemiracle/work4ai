<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Invoice Parser · fetched 2026-11-26 -->

# Invoice Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/car-maker-identification/README.md](examples/car-maker-identification/README.md)
- [examples/flight-search-assistant/README.md](examples/flight-search-assistant/README.md)
- [examples/invoice-parser/CLAUDE.md](examples/invoice-parser/CLAUDE.md)
- [examples/invoice-parser/Makefile](examples/invoice-parser/Makefile)
- [examples/invoice-parser/PLAN.md](examples/invoice-parser/PLAN.md)
- [examples/invoice-parser/README.md](examples/invoice-parser/README.md)
- [examples/invoice-parser/invoices/castlewater1.png](examples/invoice-parser/invoices/castlewater1.png)
- [examples/invoice-parser/media/diagram.jpg](examples/invoice-parser/media/diagram.jpg)
- [examples/invoice-parser/pyproject.toml](examples/invoice-parser/pyproject.toml)
- [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py](examples/invoice-parser/src/invoice_parser/invoice_file_handler.py)
- [examples/invoice-parser/src/invoice_parser/invoice_processor.py](examples/invoice-parser/src/invoice_parser/invoice_processor.py)
- [examples/invoice-parser/src/invoice_parser/llama_server.py](examples/invoice-parser/src/invoice_parser/llama_server.py)
- [examples/invoice-parser/src/invoice_parser/main.py](examples/invoice-parser/src/invoice_parser/main.py)
- [examples/invoice-parser/src/invoice_parser/table_printer.py](examples/invoice-parser/src/invoice_parser/table_printer.py)
- [examples/invoice-parser/uv.lock](examples/invoice-parser/uv.lock)
- [examples/leap-slogan-example-ios/README.md](examples/leap-slogan-example-ios/README.md)

</details>



The Invoice Parser is a command-line tool that extracts structured payment information from invoice images using local Vision-Language Model (VLM) inference (`LFM2.5-VL-1.6B`). It demonstrates a practical local-first AI application with no cloud costs, network latency, or data privacy concerns.

Sources: [examples/invoice-parser/README.md:1-36](), [examples/invoice-parser/src/invoice_parser/main.py:1-6]()

## Overview

The Invoice Parser processes invoice images (`.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.tiff`, `.webp`) to extract:
- **Utility type** (electricity, water, gas, etc.)
- **Amount** (numeric value)
- **Currency** (USD, EUR, GBP, AUD, etc.)

Results can be displayed in the console as a formatted table or appended to a CSV file for expense tracking. The tool operates in two modes:
- **Watch mode**: Continuously monitors a directory and automatically processes new invoice images as they arrive.
- **Process mode**: One-shot processing of specific files or directories.

Sources: [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:18-28](), [examples/invoice-parser/src/invoice_parser/main.py:60-66](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:13-17]()

## System Architecture

The following diagram maps the high-level logic to the specific Python classes and functions responsible for execution.

### Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "CLI Entry Point [main.py]"
        CLI["cli()"]
        WATCH["watch()"]
        PROCESS["process()"]
    end
    
    subgraph "Inference Backend [llama_server.py]"
        START_SERVER["start_llama_server()"]
        WAIT_SERVER["wait_for_server()"]
        STOP_SERVER["stop_server()"]
        LLAMA_BIN["llama-server"]
    end
    
    subgraph "Data Extraction [invoice_processor.py]"
        PROC_CLASS["InvoiceProcessor"]
        IMG2TXT["image2text()"]
        SCHEMA["InvoiceData"]
    end
    
    subgraph "File Orchestration [invoice_file_handler.py]"
        HANDLER["InvoiceFileHandler"]
        PROC_INV["process_invoice()"]
        CSV_APP["append_to_csv()"]
    end
    
    CLI --> WATCH
    CLI --> PROCESS
    
    WATCH --> START_SERVER
    WATCH --> HANDLER
    
    PROCESS --> START_SERVER
    PROCESS --> PROC_INV
    
    HANDLER --> PROC_INV
    PROC_INV --> PROC_CLASS
    PROC_CLASS --> IMG2TXT
    
    IMG2TXT --> LLAMA_BIN
    LLAMA_BIN --> SCHEMA
    
    PROC_INV --> CSV_APP
    START_SERVER --> LLAMA_BIN
```
Sources: [examples/invoice-parser/src/invoice_parser/main.py:60-212](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:19-28](), [examples/invoice-parser/src/invoice_parser/llama_server.py:13-37](), [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:31-54]()

## Core Components

### CLI Subcommands
The application uses `click` to manage two operational modes. Both commands manage the lifecycle of a local `llama-server` instance.

| Command | Purpose | Key Parameters |
|---------|---------|----------------|
| `watch` | Continuous directory monitoring using `watchdog`. | `--dir`, `--image-model`, `--process-existing` |
| `process` | One-shot processing of files or folders. | `paths` (positional), `--image-model`, `--output` |

Sources: [examples/invoice-parser/src/invoice_parser/main.py:69-139](), [examples/invoice-parser/src/invoice_parser/main.py:140-212]()

### InvoiceProcessor and Data Model
The `InvoiceProcessor` handles communication with the inference backend using an OpenAI-compatible client (`OpenAI`) configured with a local `base_url`.

```mermaid
graph LR
    subgraph "InvoiceProcessor.image2text() Workflow"
        B64["base64.b64encode()"]
        MIME["mimetypes.guess_type()"]
        CLIENT["OpenAI.chat.completions.create()"]
        VALIDATE["InvoiceData.model_validate_json()"]
    end
    
    B64 --> CLIENT
    MIME --> CLIENT
    CLIENT --> VALIDATE
```

The `InvoiceData` Pydantic model defines the extraction schema:
- `utility`: `str` (e.g., "electricity") [examples/invoice-parser/src/invoice_parser/invoice_processor.py:14]()
- `amount`: `float` [examples/invoice-parser/src/invoice_parser/invoice_processor.py:15]()
- `currency`: `str` [examples/invoice-parser/src/invoice_parser/invoice_processor.py:16]()

Sources: [examples/invoice-parser/src/invoice_parser/invoice_processor.py:13-17](), [examples/invoice-parser/src/invoice_parser/invoice_processor.py:39-89]()

### Inference Backend Management
The tool manages `llama-server` as a subprocess to ensure the model is only active when needed.

- **Start**: `start_llama_server` executes the `llama-server` command with the specified HuggingFace model ID [examples/invoice-parser/src/invoice_parser/llama_server.py:13-37]().
- **Health Check**: `wait_for_server` polls the `/health` endpoint until the server is ready [examples/invoice-parser/src/invoice_parser/llama_server.py:40-61]().
- **Cleanup**: `stop_server` sends a termination signal to the process [examples/invoice-parser/src/invoice_parser/llama_server.py:64-76]().

Sources: [examples/invoice-parser/src/invoice_parser/llama_server.py:1-76]()

## Data Flow: Watch Mode

Watch mode utilizes the `watchdog` library to trigger processing on file system events.

```mermaid
sequenceDiagram
    participant OS as "FileSystem"
    participant OBS as "Observer"
    participant HND as "InvoiceFileHandler"
    participant PRC as "InvoiceProcessor"
    participant LLM as "llama-server"
    
    OS->>OBS: "File Created (.png)"
    OBS->>HND: "on_created(event)"
    HND->>PRC: "process(image_path)"
    PRC->>LLM: "POST /v1/chat/completions"
    LLM-->>PRC: "JSON Response"
    PRC-->>HND: "InvoiceData Object"
    HND->>OS: "Append to bills.csv"
```

**Key Implementation Details:**
- **Filtering**: `InvoiceFileHandler` checks if the file extension is in `IMAGE_EXTENSIONS` [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:98-102]().
- **Deduplication**: Uses a `processed_files` set to avoid re-processing the same file within a session [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:86-106]().
- **Persistence**: `append_to_csv` ensures the directory exists and writes headers if the file is new [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:57-78]().

Sources: [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py:80-118](), [examples/invoice-parser/src/invoice_parser/main.py:118-125]()

## Data Flow: Process Mode

Process mode is designed for batch processing existing data.

1. **Path Collection**: `collect_image_paths` recursively scans directories and validates individual file paths [examples/invoice-parser/src/invoice_parser/main.py:41-57]().
2. **Sequential Processing**: Iterates through the collected list, calling `process_invoice` for each item [examples/invoice-parser/src/invoice_parser/main.py:196-204]().
3. **Output**: Results are stored in a list and printed as a formatted table via `print_results_table` [examples/invoice-parser/src/invoice_parser/main.py:207]().

Sources: [examples/invoice-parser/src/invoice_parser/main.py:140-212]()

## Extraction Logic

The extraction relies on a specific prompt combined with the `json_schema` response format.

**The Prompt:**
> "What is the amount to pay in the invoice? Please provide the amount, currency and type of bill in a concise format. Present as a JSON object. utility: Type of utility (e.g., electricity, water, gas). amount: Amount shown on the bill. Only provide the numeric value. currency: Currency of the amount (e.g., USD, EUR)." [examples/invoice-parser/src/invoice_parser/invoice_processor.py:55-62]()

**The Request Configuration:**
- **Temperature**: `0.0` for deterministic extraction [examples/invoice-parser/src/invoice_parser/invoice_processor.py:73]().
- **Response Format**: Uses `json_schema` with the schema derived from the Pydantic model `InvoiceData` [examples/invoice-parser/src/invoice_parser/invoice_processor.py:74-80]().

Sources: [examples/invoice-parser/src/invoice_parser/invoice_processor.py:47-81]()

## Development and Tooling

- **Task Runner**: A `Makefile` provides shortcuts for `run` (watch mode) and `process` (one-shot mode) [examples/invoice-parser/Makefile:1-10]().
- **Dependency Management**: The project uses `uv` for fast, reproducible environments [examples/invoice-parser/pyproject.toml:1-16]().
- **Linting**: Configured with `ruff` for code quality and formatting [examples/invoice-parser/pyproject.toml:22-50]().

Sources: [examples/invoice-parser/Makefile:1-14](), [examples/invoice-parser/pyproject.toml:1-50]()

---

