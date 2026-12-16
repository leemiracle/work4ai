<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page LocalCowork Desktop Agent · fetched 2026-11-26 -->

# LocalCowork Desktop Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/localcowork/README.md](examples/localcowork/README.md)
- [examples/localcowork/_models/config.yaml](examples/localcowork/_models/config.yaml)
- [examples/localcowork/docs/model-analysis/README.md](examples/localcowork/docs/model-analysis/README.md)
- [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md](examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md)
- [examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md](examples/localcowork/docs/model-analysis/lfm2-24b-a2b-benchmark.md)
- [examples/localcowork/docs/model-analysis/ollama-demo-prompts.md](examples/localcowork/docs/model-analysis/ollama-demo-prompts.md)
- [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md](examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md)
- [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md](examples/localcowork/docs/patterns/prompt-engineering-small-llms.md)
- [examples/localcowork/scripts/benchmark-lfm2-24b.sh](examples/localcowork/scripts/benchmark-lfm2-24b.sh)
- [examples/localcowork/scripts/setup-dev.sh](examples/localcowork/scripts/setup-dev.sh)
- [examples/localcowork/scripts/start-model.sh](examples/localcowork/scripts/start-model.sh)

</details>



## Purpose and Scope

This document provides a comprehensive technical guide to LocalCowork, a Tauri-based desktop AI agent application [examples/localcowork/README.md:1-69]() designed for local-first inference with tool-calling capabilities. LocalCowork integrates 75 tools across 14 Model Context Protocol (MCP) servers [examples/localcowork/README.md:13](), operating entirely on-device with zero cloud APIs [examples/localcowork/README.md:9](). The agent is optimized around the `LFM2-24B-A2B` sparse Mixture-of-Experts (MoE) model [examples/localcowork/README.md:7](), delivering sub-400ms tool-dispatch latency at consumer hardware scale [examples/localcowork/README.md:101]().

Sources: `[examples/localcowork/README.md:1-13](), [examples/localcowork/README.md:62-70]()`

---

## System Architecture Overview

LocalCowork uses a four-tier architecture separating the Tauri React frontend, Rust agent core, local model inference server, and isolated MCP servers [examples/localcowork/README.md:59-70]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserQuery["User Natural Language Request<br/>(e.g. Scan Projects for keys)"]
        PlanPhase["Planner Model<br/>LFM2-24B-A2B"]
        SynthesizePhase["Synthesizer Model<br/>LFM2-24B-A2B"]
    end

    subgraph "CodeEntitySpace"
        Frontend["React Frontend<br/>(src/)"]
        TauriCmd["Tauri IPC Commands<br/>(src-tauri/src/commands/)"]
        ConvMgr["ConversationManager<br/>(src-tauri/src/agent_core/conversation_manager.rs)"]
        ToolRouter["ToolRouter<br/>(src-tauri/src/agent_core/tool_router.rs)"]
        Orchestrator["Orchestrator<br/>(src-tauri/src/agent_core/orchestrator.rs)"]
        PreFilter["ToolPreFilter<br/>(src-tauri/src/agent_core/tool_prefilter.rs)"]
        MCPClient["MCP Client<br/>(src-tauri/src/mcp_client/)"]
        Inference["InferenceClient<br/>(src-tauri/src/inference/client.rs)"]
        LlamaServer["llama-server<br/>(localhost:8080 / 8082)"]
        SecurityServer["Security MCP Server<br/>(mcp-servers/security/)"]
        FilesystemServer["Filesystem MCP Server<br/>(mcp-servers/filesystem/)"]
    end

    UserQuery --> Frontend
    Frontend --> TauriCmd
    TauriCmd --> ConvMgr
    ConvMgr --> ToolRouter
    ConvMgr --> Orchestrator
    ToolRouter --> PreFilter
    PreFilter --> ToolRouter
    ToolRouter --> MCPClient
    Orchestrator --> Inference
    Inference --> LlamaServer
    MCPClient --> SecurityServer
    MCPClient --> FilesystemServer
```

**Diagram: Bridging Natural Language Requests to Rust Code Entities**

Sources: `[examples/localcowork/README.md:59-73](), [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:18-103]()`

---

## Technology Stack & Environment Setup

The desktop application bootstraps through dedicated setup scripts that configure Node.js, Rust `tauri-cli`, Python virtual environments for individual MCP servers, and local GGUF model files [examples/localcowork/scripts/setup-dev.sh:47-150]().

```mermaid
graph TB
    subgraph "SetupEnvironmentCode"
        SetupScript["setup-dev.sh<br/>(scripts/setup-dev.sh)"]
        RootNode["npm install<br/>(package.json)"]
        RustBuild["cargo install tauri-cli<br/>(src-tauri/Cargo.toml)"]
        PyVenv["Python Virtualenv<br/>(.venv/)"]
        ServerVenvs["Per-Server venvs<br/>(mcp-servers/*/ .venv)"]
        StartScript["start-model.sh<br/>(scripts/start-model.sh)"]
        LlamaServer["llama-server<br/>(llama.cpp)"]
    end

    SetupScript --> RootNode
    SetupScript --> RustBuild
    SetupScript --> PyVenv
    SetupScript --> ServerVenvs
    StartScript --> LlamaServer
```

**Diagram: Environment Setup Pipeline**

Sources: `[examples/localcowork/scripts/setup-dev.sh:47-150](), [examples/localcowork/scripts/start-model.sh:143-180]()`

---

## Agent Core & Prompt Engineering Patterns

The agent core (`src-tauri/src/agent_core/`) manages conversation state, tool dispatch, and prompt construction [examples/localcowork/README.md:64-65](). Because small local models lack chain-of-thought internal reasoning traces, LocalCowork applies strict prompt engineering patterns (`docs/patterns/prompt-engineering-small-llms.md`) [examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:10-15]():

```mermaid
graph TB
    subgraph "PromptEngineeringSpace"
        UserMsg["User Message Injection<br/>(Bracketed Context Prefix)"]
        XmlTags["XML Section Tags<br/>(<datetime>, <rules>)"]
        PreComp["Pre-Computed Values<br/>(Literal Dates/Paths)"]
        Compression["Rule Compression<br/>(Max 6 Concise Rules)"]
    end

    subgraph "RustExecutionCode"
        ChatCmd["chat.rs<br/>(build_system_prompt / send_message)"]
        Parser["tool_call_parser.rs<br/>(Bracket Syntax Parsing)"]
        Router["tool_router.rs<br/>(Tool Routing Execution)"]
    end

    UserMsg --> ChatCmd
    XmlTags --> ChatCmd
    PreComp --> ChatCmd
    Compression --> ChatCmd
    ChatCmd --> Router
    Router --> Parser
```

**Diagram: Prompt Engineering Integration with Rust Code Entities**

Sources: `[examples/localcowork/docs/patterns/prompt-engineering-small-llms.md:8-185](), [examples/localcowork/_models/config.yaml:114]()`

---

## MCP Server Ecosystem

LocalCowork integrates 75 tools across 14 MCP servers [examples/localcowork/README.md:13](). Servers are categorized into TypeScript (8 servers) and Python (6 servers) [examples/localcowork/README.md:69](). At startup, the Tauri app auto-discovers these servers [examples/localcowork/README.md:140-141]().

| Server Name | Language | Tool Count | Core Responsibility |
|-------------|----------|------------|---------------------|
| `filesystem` | TypeScript | 9 | File CRUD, recursive search, watch mode [examples/localcowork/README.md:78] |
| `document` | Python | 8 | Text extraction, diffing, PDF/DOCX generation [examples/localcowork/README.md:79] |
| `ocr` | Python | 4 | LFM Vision primary extraction with Tesseract fallback [examples/localcowork/README.md:80] |
| `knowledge` | Python | 5 | SQLite-vec vector database semantic RAG [examples/localcowork/README.md:81] |
| `security` | Python | 6 | Secret scanning, PII detection, file encryption [examples/localcowork/README.md:83] |
| `audit` | TypeScript | 4 | Audit trail reading and compliance report generation [examples/localcowork/README.md:88] |
| `system` | TypeScript | 10 | OS monitoring, sysinfo, active process querying [examples/localcowork/README.md:90] |

Sources: `[examples/localcowork/README.md:74-92](), [examples/localcowork/_models/config.yaml:22-68]()`

---

## Model Benchmarks & Dual-Model Orchestration

Benchmarks evaluate small models on tool selection accuracy and latency on consumer hardware (Apple M4 Max) [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md:18-21]().

| Model | Active Parameters | Single-Step Accuracy | Latency | Multi-Step Chain Success |
|-------|-------------------|----------------------|---------|--------------------------|
| **LFM2-24B-A2B** | **~2.3B (MoE)** | **80%** | **390ms** | **26%** [examples/localcowork/README.md:105] |
| Mistral-Small-24B | 24B (Dense) | 85% | 1,239ms | 66% [examples/localcowork/README.md:107] |
| Gemma 3 27B | 27B (Dense) | 91% | 24,088ms | 48% [examples/localcowork/README.md:106] |
| Qwen3-30B-A3B | ~3B (MoE) | 44% | 5,938ms | 4% [examples/localcowork/README.md:110] |

LocalCowork also implements **Dual-Model Orchestration** (ADR-009) [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:5-103]():
1. **Plan Phase**: `LFM2-24B-A2B` decomposes the prompt into discrete task steps [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:71-75]().
2. **Execute Phase**: `LFM2.5-1.2B-Router-FT-v2` selects exact tools from a pre-filtered set ($K=15$) [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:80-86]().
3. **Synthesize Phase**: `LFM2-24B-A2B` compiles execution outputs into the final response [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:97-101]().

Sources: `[examples/localcowork/README.md:99-115](), [examples/localcowork/docs/model-analysis/tool-calling-benchmark-results.md:63-82](), [examples/localcowork/docs/model-analysis/dual-model-orchestrator-performance.md:57-116]()`

---

