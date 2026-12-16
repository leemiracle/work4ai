<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 6 Integration Guide · fetched 2026-11-25 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [env.example](env.example)
- [examples/README.md](examples/README.md)
- [examples/utils.py](examples/utils.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides a practical guide for integrating `pipecat-flows` into applications. It covers environment setup, pipeline integration, and transport configuration.

## 6.1 Environment Setup

Setting up a Pipecat Flows project requires managing dependencies for the core framework, specific LLM providers, and media transport services.

### Dependency Management
The project uses `uv` for dependency management [README.md:21-39](). Core dependencies include `pipecat-ai`, `loguru`, and `docstring_parser` [pyproject.toml:21-25](). Development and example-specific dependencies (like specific LLM provider SDKs) are managed via dependency groups [pyproject.toml:31-47]().

### Service Configuration
Applications typically require API keys for three categories of services:
1.  **LLM Providers**: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, or AWS credentials (for Bedrock) [env.example:8-19]().
2.  **Audio Services**: `DEEPGRAM_API_KEY` (STT) and `CARTESIA_API_KEY` (TTS) [env.example:4-6]().
3.  **Transport**: `DAILY_API_KEY` for WebRTC-based communication [env.example:1-2]().

For details, see [Environment Setup](#6.1).

**Sources:** [pyproject.toml:21-47](), [README.md:21-39](), [env.example:1-19]()

---

## 6.2 Pipeline Integration

Integration centers on connecting the `FlowManager` to a Pipecat `PipelineTask`. The `FlowManager` orchestrates how the LLM interacts with the conversation state defined in `NodeConfig` objects.

### Integration Components
The `FlowManager` requires several Pipecat entities during initialization:
*   **PipelineTask**: The running task managing the frame flow.
*   **LLM Service**: An instance of a provider service like `OpenAILLMService`, `AnthropicLLMService`, or `GoogleLLMService` [examples/utils.py:58-84]().
*   **Context Aggregator**: An `LLMContextAggregatorPair` that manages the shared conversation history.

### Connection to Code Entities
The following diagram bridges the high-level flow concepts to the specific Pipecat classes used in the pipeline.

**Pipeline Entity Mapping**

```mermaid
graph TD
    subgraph "Pipecat Core"
        TASK["PipelineTask"]
        PIPE["Pipeline"]
    end

    subgraph "Flows Integration"
        FM["FlowManager"]
        NODE["NodeConfig"]
        FUNC["FlowsFunctionSchema"]
    end

    subgraph "Context Management"
        AGG["LLMContextAggregatorPair"]
        CTX["LLMContext"]
    end

    FM -- "manages" --> TASK
    FM -- "updates" --> AGG
    AGG -- "wraps" --> CTX
    TASK -- "executes" --> PIPE
    FM -- "loads" --> NODE
    NODE -- "contains" --> FUNC
```

**Sources:** [examples/utils.py:58-120](), [pyproject.toml:21-25]()

### Initialization Pattern
The conversation is typically started within a transport event handler, such as `on_client_connected`, by calling `flow_manager.initialize()` with an initial `NodeConfig`. This sets the starting point for the state machine.

For details, see [Pipeline Integration](#6.2).

---

## 6.3 Transport Configuration

Pipecat Flows supports multiple transport layers, including Daily, Twilio, and standard WebRTC.

### Transport Parameters
Configuration involves setting audio parameters and integrating a Voice Activity Detector (VAD). For voice applications, `SileroVADAnalyzer` is commonly used to detect user speech and trigger LLM processing.

### Transport Logic Flow
This diagram shows how the transport layer interacts with the `FlowManager` and the physical user.

**Transport Interaction Diagram**

```mermaid
graph LR
    subgraph "User Space"
        USER["User Audio"]
    end

    subgraph "Transport Layer"
        TRANS["BaseTransport"]
        VAD["SileroVADAnalyzer"]
    end

    subgraph "Flow Control"
        FM["FlowManager"]
        ACTION["ActionManager"]
    end

    USER <--> TRANS
    TRANS -- "voice activity" --> VAD
    VAD -- "triggers" --> FM
    FM -- "executes actions" --> ACTION
    ACTION -- "sends frames" --> TRANS
```

**Sources:** [examples/README.md:96-129](), [env.example:1-2]()

### Advanced Scenarios
For complex integrations like "Warm Transfers," the `FlowManager` provides access to the underlying transport to perform operations like updating participant permissions or muting remote users [examples/README.md:28-29](). The framework also supports runtime LLM switching via `LLMSwitcher` [examples/README.md:24-24]().

For details, see [Transport Configuration](#6.3).

**Sources:** [examples/README.md:24-29](), [examples/utils.py:17-50]()

---

