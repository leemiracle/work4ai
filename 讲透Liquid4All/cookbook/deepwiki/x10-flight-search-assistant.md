<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Flight Search Assistant · fetched 2026-11-26 -->

# Flight Search Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/flight-search-assistant/.envrc](examples/flight-search-assistant/.envrc)
- [examples/flight-search-assistant/.python-version](examples/flight-search-assistant/.python-version)
- [examples/flight-search-assistant/Makefile](examples/flight-search-assistant/Makefile)
- [examples/flight-search-assistant/README.md](examples/flight-search-assistant/README.md)
- [examples/flight-search-assistant/flight_search.py](examples/flight-search-assistant/flight_search.py)
- [examples/flight-search-assistant/media/demo.gif](examples/flight-search-assistant/media/demo.gif)
- [examples/flight-search-assistant/model.py](examples/flight-search-assistant/model.py)
- [examples/flight-search-assistant/postprocessing.py](examples/flight-search-assistant/postprocessing.py)
- [examples/flight-search-assistant/pyproject.toml](examples/flight-search-assistant/pyproject.toml)
- [examples/flight-search-assistant/tools.py](examples/flight-search-assistant/tools.py)
- [examples/flight-search-assistant/uv.lock](examples/flight-search-assistant/uv.lock)
- [examples/invoice-parser/CLAUDE.md](examples/invoice-parser/CLAUDE.md)
- [examples/invoice-parser/Makefile](examples/invoice-parser/Makefile)
- [examples/invoice-parser/PLAN.md](examples/invoice-parser/PLAN.md)
- [examples/invoice-parser/media/diagram.jpg](examples/invoice-parser/media/diagram.jpg)
- [examples/invoice-parser/pyproject.toml](examples/invoice-parser/pyproject.toml)
- [examples/invoice-parser/src/invoice_parser/invoice_file_handler.py](examples/invoice-parser/src/invoice_parser/invoice_file_handler.py)
- [examples/invoice-parser/src/invoice_parser/invoice_processor.py](examples/invoice-parser/src/invoice_parser/invoice_processor.py)
- [examples/invoice-parser/src/invoice_parser/llama_server.py](examples/invoice-parser/src/invoice_parser/llama_server.py)
- [examples/invoice-parser/src/invoice_parser/main.py](examples/invoice-parser/src/invoice_parser/main.py)
- [examples/invoice-parser/uv.lock](examples/invoice-parser/uv.lock)

</details>



## Purpose and Scope

This document describes the Flight Search Assistant, a command-line application that demonstrates multi-step reasoning and tool calling using the `LFM2.5-1.2B-Thinking` model. The assistant processes natural language queries about flights and performs actions like searching for flights and booking tickets through an iterative agentic workflow.

The project showcases the power of small language models (SLMs) in solving logic-heavy tasks that require strong tool-calling skills on edge devices.

Sources: [examples/flight-search-assistant/README.md:1-11](), [examples/flight-search-assistant/flight_search.py:1-50]()

---

## System Overview

The Flight Search Assistant is a minimal Python CLI that operates entirely locally using `llama.cpp` (via `llama-cpp-python`) for inference. It requires no external API calls for its default operation, as it uses a local CSV database of synthetic flight data.

### Key Capabilities

| Capability | Description | Example Query |
|------------|-------------|---------------|
| **Single Tool Call** | Direct invocation of one tool | "What flights are available from New York to Paris on 2026-01-19?" |
| **Sequential Tool Calls** | Multi-step workflow with reasoning | "Book the cheapest flight from Barcelona to Belgrade on 2026-01-31" |
| **Complex Planning** | N-step workflows with constraints | "Book the cheapest flight from Barcelona to a US city on the East Coast that is not NYC on 2026-02-14" |

The assistant uses synthetic data stored in `sample_flights.csv` [examples/flight-search-assistant/tools.py:1-20](). The `search_flights` and `book_flight` functions return results from this local file to illustrate the workflow.

Sources: [examples/flight-search-assistant/README.md:35-48](), [examples/flight-search-assistant/tools.py:1-50](), [examples/flight-search-assistant/flight_search.py:1-40]()

---

## Architecture Diagram

### System and Code Entity Mapping

```mermaid
graph TB
    User["UserQuery"] --> Main["flight_search.py:main()"]
    
    subgraph "InferenceLayer"
        Main --> Load["model.py:load_model()"]
        Load --> LlamaCPP["llama-cpp-python"]
        LlamaCPP --> Model["LFM2.5-1.2B-Thinking-Q8_0.gguf"]
    end

    subgraph "AgentExecutionLoop"
        Main --> Loop["flight_search.py:run_conversation()"]
        Loop --> Extract["postprocessing.py:get_content_and_tool_calls_from_chunks()"]
        Extract --> Parse["postprocessing.py:parse_tool_calls_from_content()"]
        Parse --> Exec["postprocessing.py:execute_tool_calls()"]
    end
    
    subgraph "ToolDataLayer"
        Exec --> Registry["tools.py:tool_registry"]
        Registry --> Search["tools.py:search_flights()"]
        Registry --> Book["tools.py:book_flight()"]
        Search --> DB["sample_flights.csv"]
        Book --> DB
    end
```

Sources: [examples/flight-search-assistant/flight_search.py:1-100](), [examples/flight-search-assistant/postprocessing.py:1-100](), [examples/flight-search-assistant/tools.py:1-100]()

---

## Agentic Loop Workflow

The core of the Flight Search Assistant is an iterative agentic loop implemented in `run_conversation` [examples/flight-search-assistant/flight_search.py:40-90](). This loop allows the model to break down complex queries, gather information through tools, and synthesize final responses.

### Workflow State Machine

```mermaid
stateDiagram-v2
    [*] --> InitModel: "load_model()"
    InitModel --> Generate: "model.create_chat_completion()"
    
    Generate --> ExtractOutput: "get_content_and_tool_calls_from_chunks()"
    
    ExtractOutput --> ParseTools: "parse_tool_calls_from_content()"
    
    ParseTools --> Execute: "Tool calls found"
    ParseTools --> FinalResponse: "No tool calls"
    
    Execute --> tool_registry: "execute_tool_calls()"
    tool_registry --> UpdateContext: "Append results to messages"
    
    UpdateContext --> Generate: "Next Iteration"
    
    FinalResponse --> [*]: "Return conversation history"
```

**Implementation Details:**
- **Context Management:** To save context window space, the system can optionally strip `<think>` blocks from assistant messages before storing them in history using the `--strip-thinking` flag [examples/flight-search-assistant/flight_search.py:50-100]().
- **KV Cache Reset:** The model's KV cache is reset via `model.reset()` between iterations if multiple tool calls are required to avoid overflow [examples/flight-search-assistant/flight_search.py:60-110]().
- **Tool Parsing:** Tool calls are extracted from the model's generated text using regex patterns in `parse_tool_calls_from_content` [examples/flight-search-assistant/postprocessing.py:1-80]().

Sources: [examples/flight-search-assistant/flight_search.py:40-120](), [examples/flight-search-assistant/postprocessing.py:1-80]()

---

## Tool Definitions

The Flight Search Assistant exposes two primary tools defined in `tools.py`.

### Tool: `search_flights`
**Purpose:** Search for flights between two airports in the local CSV database.
- **Input:** `departure`, `destination`, `date`, `max_results` [examples/flight-search-assistant/tools.py:50-100]().
- **Logic:** Converts city names to airport codes using `CITY_TO_AIRPORT` mapping and filters the CSV for matches [examples/flight-search-assistant/tools.py:60-120]().
- **Returns:** A dictionary containing flight details like `flight_number`, `airline`, and `price_usd` [examples/flight-search-assistant/tools.py:100-150]().

### Tool: `book_flight`
**Purpose:** Confirm a booking for a specific flight number and date.
- **Input:** `flight_number`, `date` [examples/flight-search-assistant/tools.py:120-160]().
- **Logic:** Checks for seat availability in the CSV. If available, generates a random `booking_reference` starting with "BK" [examples/flight-search-assistant/tools.py:130-180]().
- **Returns:** Confirmation status and booking reference [examples/flight-search-assistant/tools.py:140-190]().

Sources: [examples/flight-search-assistant/tools.py:50-190]()

---

## Inference Setup

### Model and Environment
The assistant uses the **LFM2.5-1.2B-Thinking-GGUF** model [examples/flight-search-assistant/flight_search.py:1-50](). 
- **Quantization:** The default file is `LFM2.5-1.2B-Thinking-Q8_0.gguf`.
- **System Prompt:** Instructs the model to use JSON-like syntax for tool calls: `{"name": "func", "arguments": {...}}` [examples/flight-search-assistant/flight_search.py:20-60]().

### Dependencies
The project uses `uv` for environment management [examples/flight-search-assistant/pyproject.toml:1-30](). Key dependencies include:
- `llama-cpp-python`: For local GGUF inference.
- `numpy`, `torch`: Required by the inference backend [examples/flight-search-assistant/uv.lock:1-50]().

Sources: [examples/flight-search-assistant/flight_search.py:1-60](), [examples/flight-search-assistant/pyproject.toml:1-30](), [examples/flight-search-assistant/uv.lock:1-50]()

---

## Data Flow: Multi-Step Reasoning

### Sequence Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI as flight_search.py:main()
    participant Model as LFM2.5-1.2B-Thinking
    participant Post as postprocessing.py
    participant Tools as tools.py
    participant CSV as sample_flights.csv

    User->>CLI: "Book cheapest BCN to BEG"
    CLI->>Model: ChatCompletion(Prompt + Query)
    Model-->>CLI: Streaming response with tool call
    CLI->>Post: parse_tool_calls_from_content()
    Post-->>CLI: Extracted tool call dict
    CLI->>Tools: execute_tool_calls()
    Tools->>CSV: Query BCN-BEG flights
    CSV-->>Tools: Flight Data records
    Tools-->>CLI: Tool result JSON
    CLI->>Model: ChatCompletion(Context + Tool Result)
    Model-->>CLI: Streaming response with booking call
    CLI->>Post: parse_tool_calls_from_content()
    Post-->>CLI: Extracted booking call dict
    CLI->>Tools: book_flight()
    Tools-->>CLI: Booking confirmation status
    CLI->>Model: ChatCompletion(Context + Booking Result)
    Model-->>CLI: Final natural language synthesis
    CLI->>User: Final Output
```

Sources: [examples/flight-search-assistant/flight_search.py:40-120](), [examples/flight-search-assistant/postprocessing.py:50-150](), [examples/flight-search-assistant/tools.py:50-180]()

---

## Comparison with Other Agents

| Feature | Flight Search | Meeting Intelligence | LocalCowork |
|---------|---------------|----------------------|-------------|
| **Tool Count** | 2 | 5 | 75 (via 14 MCP servers) |
| **Model** | LFM2.5-1.2B-Thinking | LFM2.5-1.2B-Thinking | Dual-model orchestration |
| **Execution** | Local CLI | Local CLI | Desktop App (Tauri) |
| **Tool Discovery** | Static Registry | Static Registry | Dynamic (MCP) |

Sources: [examples/flight-search-assistant/README.md:1-11](), [examples/flight-search-assistant/tools.py:180-200]()

---

