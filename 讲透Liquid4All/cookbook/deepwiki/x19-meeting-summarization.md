<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Meeting Summarization · fetched 2026-11-26 -->

# Meeting Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/meeting-summarization/.python-version](examples/meeting-summarization/.python-version)
- [examples/meeting-summarization/README.md](examples/meeting-summarization/README.md)
- [examples/meeting-summarization/media/demo.gif](examples/meeting-summarization/media/demo.gif)
- [examples/meeting-summarization/pyproject.toml](examples/meeting-summarization/pyproject.toml)
- [examples/meeting-summarization/summarize.py](examples/meeting-summarization/summarize.py)
- [examples/meeting-summarization/transcripts/example_1.txt](examples/meeting-summarization/transcripts/example_1.txt)
- [examples/meeting-summarization/transcripts/example_2.txt](examples/meeting-summarization/transcripts/example_2.txt)
- [examples/meeting-summarization/transcripts/example_3.txt](examples/meeting-summarization/transcripts/example_3.txt)
- [examples/meeting-summarization/uv.lock](examples/meeting-summarization/uv.lock)

</details>



## Purpose and Scope

This document describes the **Meeting Summarization CLI**, a local command-line tool that transforms meeting transcripts into structured summaries with distinct sections for topics, executive summary, and action items. The tool uses the specialized `LFM2-2.6B-Transcript` model running via `llama.cpp` for 100% local inference without cloud dependencies [examples/meeting-summarization/README.md:1-20]().

This page covers the CLI tool for summarizing existing transcripts. For audio-to-transcript conversion, see [Audio Transcription CLI](). For more complex meeting workflows with tool calling and agent loops, see [Meeting Intelligence Agent]().

Sources: [examples/meeting-summarization/README.md:1-20]()

---

## Architecture Overview

The meeting summarization tool follows a **Single-Model, Single-Step** pattern. It takes a transcript as input, passes it through a specialized language model, and produces structured output in a single inference pass [examples/meeting-summarization/summarize.py:100-165]().

### Data Flow Diagram

The following diagram illustrates the flow from transcript input to the final generated summary, bridging natural language sources to code execution entities in `examples/meeting-summarization/summarize.py` [examples/meeting-summarization/summarize.py:21-97]().

```mermaid
graph TB
    subgraph "Natural Language Inputs"
        LOCAL["Local File<br/>transcript.txt"]
        URL["Remote URL<br/>HTTP/HTTPS"]
    end
    
    subgraph "Model Repositories"
        HF["HuggingFace Hub<br/>LiquidAI/LFM2-2.6B-Transcript-GGUF"]
        LOCAL_MODEL["Local GGUF File"]
    end
    
    subgraph "Code Entity Space: summarize.py"
        LOAD_TRANSCRIPT["load_transcript()<br/>lines 65-97"]
        LOAD_MODEL["load_model()<br/>lines 21-62"]
        MAIN["main()<br/>lines 100-165"]
    end
    
    subgraph "Inference Engine"
        LLAMA["llama_cpp.Llama<br/>n_ctx=16384<br/>n_threads=4"]
        STREAM["create_chat_completion()<br/>stream=True"]
    end
    
    subgraph "Output Space"
        CONSOLE["Rich Console<br/>Token Streaming"]
        SUMMARY["Structured Summary<br/>- TOPICS_DISCUSSED<br/>- EXECUTIVE_SUMMARY<br/>- ACTION_ITEMS"]
    end
    
    LOCAL --> LOAD_TRANSCRIPT
    URL --> LOAD_TRANSCRIPT
    
    HF --> LOAD_MODEL
    LOCAL_MODEL --> LOAD_MODEL
    
    LOAD_TRANSCRIPT --> MAIN
    LOAD_MODEL --> LLAMA
    LLAMA --> MAIN
    
    MAIN --> STREAM
    STREAM --> CONSOLE
    CONSOLE --> SUMMARY
```

**Architectural Characteristics:**
- **Local-First**: No API calls or cloud services required [examples/meeting-summarization/README.md:18-19]().
- **Streaming**: Real-time token generation with immediate feedback [examples/meeting-summarization/summarize.py:144-154]().
- **Deterministic**: Temperature set to 0.0 for consistent outputs [examples/meeting-summarization/summarize.py:142]().
- **Specialized Model**: Fine-tuned specifically for transcript summarization [examples/meeting-summarization/README.md:9]().

Sources: [examples/meeting-summarization/summarize.py:1-198](), [examples/meeting-summarization/README.md:7-21]()

---

## System Components

### Component Map: Code Entity Relationships

This diagram bridges functional abstractions to concrete Python functions and classes in [examples/meeting-summarization/summarize.py]().

```mermaid
graph LR
    subgraph "CLI Entry Point"
        ARGPARSE["ArgumentParser<br/>lines 169-190"]
        ARGS["args<br/>- model<br/>- hf_model_file<br/>- transcript_file"]
    end
    
    subgraph "Core Functions"
        LT["load_transcript(path)<br/>lines 65-97"]
        LM["load_model(model, hf_model_file)<br/>lines 21-62"]
        MAIN_FN["main(model, transcript, hf_model_file)<br/>lines 100-165"]
    end
    
    subgraph "External Dependencies"
        HF_HUB["hf_hub_download()<br/>huggingface_hub"]
        LLAMA_CPP["Llama()<br/>llama_cpp"]
        CONSOLE_CLS["Console()<br/>rich.console"]
        PANEL["Panel()<br/>rich.panel"]
    end
    
    subgraph "Model Instance"
        MODEL_OBJ["Llama Instance<br/>- model_path<br/>- n_ctx: 16384<br/>- n_threads: 4"]
        RESET["reset()<br/>line 121"]
        CHAT["create_chat_completion()<br/>lines 136-145"]
    end
    
    ARGPARSE --> ARGS
    ARGS --> LT
    ARGS --> LM
    ARGS --> MAIN_FN
    
    LT --> MAIN_FN
    LM --> MODEL_OBJ
    MODEL_OBJ --> MAIN_FN
    
    HF_HUB --> LM
    LLAMA_CPP --> MODEL_OBJ
    CONSOLE_CLS --> MAIN_FN
    PANEL --> MAIN_FN
    
    MAIN_FN --> RESET
    RESET --> CHAT
```

Sources: [examples/meeting-summarization/summarize.py:1-198]()

### `load_transcript()` Function

The `load_transcript()` function handles dual-source input, accepting both local file paths and HTTP(S) URLs [examples/meeting-summarization/summarize.py:65-97]():

| Input Type | Detection Method | Implementation | Lines |
|------------|------------------|----------------|-------|
| Remote URL | `path.startswith("http://")` or `path.startswith("https://")` | `urlopen(path)` from `urllib.request` | [82-87]() |
| Local File | Default case | `open(path, "r")` | [89-95]() |

**Error Handling:**
- Raises `FileNotFoundError` if local path doesn't exist [examples/meeting-summarization/summarize.py:90-91]().
- HTTP errors are propagated from `urlopen()` [examples/meeting-summarization/summarize.py:85]().

Sources: [examples/meeting-summarization/summarize.py:65-97]()

### `load_model()` Function

The `load_model()` function supports two loading strategies: downloading from HuggingFace or loading a local file [examples/meeting-summarization/summarize.py:21-62]().

**Key Parameters for `Llama` Instance [examples/meeting-summarization/summarize.py:55-60]():**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `n_ctx` | 16384 | Context window to handle long transcripts |
| `n_threads` | 4 | CPU parallelization for inference |
| `verbose` | False | Suppress llama.cpp debug output |

Sources: [examples/meeting-summarization/summarize.py:21-62]()

---

## Model Specification: LFM2-2.6B-Transcript

The tool uses a specialized variant of the LFM2 model family, fine-tuned specifically for meeting transcript summarization [examples/meeting-summarization/README.md:9]().

| Attribute | Value |
|-----------|-------|
| **Model ID** | `LiquidAI/LFM2-2.6B-Transcript-GGUF` [examples/meeting-summarization/summarize.py:175]() |
| **GGUF File** | `LFM2-2.6B-Transcript-Q4_0.gguf` [examples/meeting-summarization/summarize.py:181]() |
| **Quantization** | Q4_0 (4-bit quantization) |
| **Parameter Count** | 2.6B |
| **Specialization** | Meeting transcript summarization |
| **Format** | GGUF (llama.cpp compatible) |

**Model Selection Rationale:**
- **Size**: Small enough for local inference on consumer hardware [examples/meeting-summarization/README.md:7-11]().
- **Specialization**: Fine-tuned on meeting transcript data [examples/meeting-summarization/README.md:9]().
- **Context Window**: Extended to 16384 tokens to handle long meetings [examples/meeting-summarization/summarize.py:57]().

Sources: [examples/meeting-summarization/README.md:9-10](), [examples/meeting-summarization/summarize.py:175-181]()

---

## Execution Flow

### Main Processing Pipeline

The following sequence diagram describes the lifecycle of a summarization request using `load_transcript`, `load_model`, and `create_chat_completion` [examples/meeting-summarization/summarize.py:65-145]().

```mermaid
sequenceDiagram
    participant CLI as CLI Invocation
    participant LT as load_transcript()
    participant LM as load_model()
    participant Main as main()
    participant Model as Llama Instance
    participant Stream as Token Stream
    participant Console as Rich Console
    
    CLI->>LT: transcript_file path
    LT->>LT: Detect source type
    alt HTTP/HTTPS URL
        LT->>LT: urlopen(path)
    else Local File
        LT->>LT: open(path, "r")
    end
    LT-->>Main: transcript text
    
    CLI->>LM: model, hf_model_file
    LM->>LM: hf_hub_download() if needed
    LM->>Model: Llama(model_path, n_ctx=16384)
    Model-->>Main: model instance
    
    Main->>Console: Display "Processing transcript..."
    Main->>Model: reset() to clear KV cache
    
    Main->>Model: create_chat_completion(messages, stream=True)
    Note over Model: System prompt + transcript
    
    Model->>Stream: Token generator
    
    loop For each token
        Stream->>Console: Print token (no newline)
        Console->>Console: Real-time display
    end
    
    Main->>Console: Print end marker
```

**Key Implementation Details:**
1. **KV Cache Reset**: `model.reset()` ensures clean state before each inference [examples/meeting-summarization/summarize.py:121]().
2. **Streaming Mode**: `stream=True` enables real-time output [examples/meeting-summarization/summarize.py:144]().
3. **Token Accumulation**: Tokens are collected for potential post-processing [examples/meeting-summarization/summarize.py:148-154]().
4. **Temperature**: Set to 0.0 for deterministic, consistent output [examples/meeting-summarization/summarize.py:142]().

Sources: [examples/meeting-summarization/summarize.py:100-165]()

### System Prompt Structure

The system prompt enforces structured output format [examples/meeting-summarization/summarize.py:126-134]():

```python
system_prompt = """
Provide a comprehensive summary of the transcript, broken down as indicated below.

- TOPICS_DISCUSSED: Enumerate the primary discussion points contained within this meeting record
- EXECUTIVE_SUMMARY: Provide a concise overview – two or three sentences – outlining the primary conclusions and resolutions detailed in the transcript.
- ACTION_ITEMS: Identify and enumerate the definitive decisions reached during this meeting. Focus specifically on outcomes and actions agreed upon. A straightforward list will suffice.

Organize the response with distinct headings delineating each requested summary type.
"""
```

Sources: [examples/meeting-summarization/summarize.py:126-134]()

---

## Structured Output Format

### Output Sections

The model generates three distinct sections in response to the system prompt [examples/meeting-summarization/summarize.py:126-134]():

| Section | Content Description |
|---------|---------------------|
| **TOPICS_DISCUSSED** | Bullet list of discussion points and agenda items. |
| **EXECUTIVE_SUMMARY** | 2-3 sentence overview of conclusions and resolutions. |
| **ACTION_ITEMS** | Enumerated decisions and follow-up tasks. |

Sources: [examples/meeting-summarization/summarize.py:126-134]()

### Example Output Structure

The repository provides several example transcripts for testing the summarization output:
- `example_1.txt`: A product roadmap meeting involving AI search and modular architecture discussions [examples/meeting-summarization/transcripts/example_1.txt:1-45]().
- `example_2.txt`: A Quarterly Business Review (QBR) focusing on account performance and sales cycle optimization [examples/meeting-summarization/transcripts/example_2.txt:1-41]().
- `example_3.txt`: An OKR/KPI review meeting covering revenue growth, Salesforce integration, and security vulnerabilities [examples/meeting-summarization/transcripts/example_3.txt:1-69]().

Sources: [examples/meeting-summarization/transcripts/example_1.txt:1-45](), [examples/meeting-summarization/transcripts/example_2.txt:1-41](), [examples/meeting-summarization/transcripts/example_3.txt:1-69]()

---

## Deployment and Usage

### Quick Start with uv

The tool uses inline script metadata for zero-configuration execution [examples/meeting-summarization/summarize.py:3-9]().

```bash
# Run with default example transcript
uv run https://raw.githubusercontent.com/Liquid4All/cookbook/refs/heads/main/examples/meeting-summarization/summarize.py

# Run with local transcript file
uv run summarize.py --transcript-file ./my_transcript.txt
```

### CLI Arguments Reference

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model` | str | `LiquidAI/LFM2-2.6B-Transcript-GGUF` | HuggingFace repo ID or local path [examples/meeting-summarization/summarize.py:175]() |
| `--hf-model-file` | str | `LFM2-2.6B-Transcript-Q4_0.gguf` | GGUF filename within HF repo [examples/meeting-summarization/summarize.py:181]() |
| `--transcript-file` | str | (URL to example_1.txt) | Local path or HTTP(S) URL [examples/meeting-summarization/summarize.py:187]() |

Sources: [examples/meeting-summarization/README.md:22-58](), [examples/meeting-summarization/summarize.py:169-190]()

---

## Performance Considerations

### Model Inference Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `n_ctx` | 16384 | Accommodates long transcripts (45-75 minutes) [examples/meeting-summarization/summarize.py:57]() |
| `n_threads` | 4 | Balances CPU usage with responsiveness [examples/meeting-summarization/summarize.py:58]() |
| `temperature` | 0.0 | Ensures deterministic output [examples/meeting-summarization/summarize.py:142]() |
| `top_p` | 0.9 | Maintains quality while allowing slight diversity [examples/meeting-summarization/summarize.py:143]() |
| `max_tokens` | 2048 | Sufficient for comprehensive summaries [examples/meeting-summarization/summarize.py:141]() |

Sources: [examples/meeting-summarization/summarize.py:55-60](), [examples/meeting-summarization/summarize.py:136-145]()

---

