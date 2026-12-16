# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SOUL.md](SOUL.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [src/tools/search/exa.ts](src/tools/search/exa.ts)
- [src/tools/search/tavily.ts](src/tools/search/tavily.ts)
- [src/tools/types.ts](src/tools/types.ts)

</details>



## Purpose and Scope

Dexter is an autonomous financial research agent that thinks, plans, and learns as it works. Built with **TypeScript** and the **Bun** runtime, it is designed to decompose complex financial queries into structured research plans, execute those plans using real-time market data, and iteratively refine results through self-reflection.

Unlike standard search-and-retrieval systems, Dexter operates as a "researcher who thinks," applying value-investing principles inspired by Warren Buffett and Charlie Munger. It leverages a sophisticated tool ecosystem to pull SEC filings, run DCF valuations, and perform web searches, ensuring all answers are data-backed and rigorously validated.

The system is designed for high observability, logging every internal reasoning step and tool interaction to a local scratchpad for transparency and debugging.

**Sources:** [package.json:1-9](), [README.md:1-32](), [SOUL.md:1-12]()

## System Architecture

Dexter is organized into a modular architecture where multiple user interfaces (CLI, WhatsApp, and Evaluation Runner) interact with a central **Agent Core**. This core manages the lifecycle of a research task, from initial planning to final answer generation, while delegating data acquisition to a specialized tool layer.

### System Component Map

The diagram below maps the relationship between the user-facing interfaces and the underlying code entities.

```mermaid
graph TB
    subgraph "User Interfaces (Code Entity Space)"
        CLI["CLI Entry<br/>src/index.tsx"]
        WhatsApp["WhatsApp Gateway<br/>src/gateway/index.ts"]
        Eval["Eval Runner<br/>src/evals/run.ts"]
    end
    
    subgraph "Agent Core (src/agent/)"
        Agent["Agent Class<br/>agent.ts"]
        Prompts["Prompt Logic<br/>prompts.ts"]
        Executor["AgentToolExecutor<br/>tool-executor.ts"]
        Scratchpad["Scratchpad Class<br/>scratchpad.ts"]
    end
    
    subgraph "LLM Layer (src/model/)"
        LlmRouter["LLM Router<br/>llm.ts"]
        Providers["Provider Registry<br/>src/providers.ts"]
    end
    
    subgraph "Tool Ecosystem (src/tools/)"
        Registry["Tool Registry<br/>registry.ts"]
        SearchTools["Web Search<br/>search/exa.ts"]
        FinTools["Financial Data<br/>financial_datasets/"]
        Browser["Browser Tool<br/>browser/"]
    end
    
    CLI --> Agent
    WhatsApp --> Agent
    Eval --> Agent
    
    Agent --> Prompts
    Agent --> LlmRouter
    Agent --> Executor
    Agent --> Scratchpad
    
    LlmRouter --> Providers
    Executor --> Registry
    Registry --> SearchTools
    Registry --> FinTools
    Registry --> Browser
```

**Sources:** [package.json:6-14](), [src/tools/search/exa.ts:25-43](), [src/tools/search/tavily.ts:17-35]()

## Core Components

The system's intelligence is distributed across several key components that handle reasoning, tool execution, and state management.

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **Agent Orchestrator** | `Agent` | Coordinates the iterative loop, handles message history, and emits `AgentEvent` objects. |
| **Tool Executor** | `AgentToolExecutor` | Manages concurrent tool execution, handles tool approvals, and formats results for the LLM. |
| **Context Tracker** | `Scratchpad` | Records every reasoning step and tool result to `.dexter/scratchpad/` for debugging. |
| **LLM Interface** | `getChatModel()` | Provides a unified interface for OpenAI, Anthropic, Google, xAI, and local Ollama models. |
| **Search Providers** | `exaSearch` / `tavilySearch` | Interfaces with Exa and Tavily APIs to provide the agent with live web information. |

**Sources:** [src/tools/search/exa.ts:25-43](), [src/tools/search/tavily.ts:17-35](), [README.md:138-160]()

## Query Execution Flow

The following diagram bridges the **Natural Language Space** (the user's query) to the **Code Entity Space** (the functions and classes that process it).

```mermaid
sequenceDiagram
    participant User
    participant CLI as "src/index.tsx"
    participant Agent as "Agent.run()"
    participant Prompts as "src/agent/prompts.ts"
    participant LLM as "src/model/llm.ts"
    participant Executor as "AgentToolExecutor"
    
    User->>CLI: Enters financial query
    CLI->>Agent: Calls run(query)
    
    Agent->>Prompts: buildSystemPrompt()
    Note over Prompts: Injects SOUL.md & RULES.md
    
    loop Iterative Reasoning
        Agent->>LLM: callLlmWithMessages()
        LLM-->>Agent: Returns ToolCalls or Final Answer
        
        alt Has ToolCalls
            Agent->>Executor: executeAll(tool_calls)
            Executor->>Executor: Executes tools (e.g., get_income_statements)
            Executor-->>Agent: Returns formatted ToolMessages
        else Has Final Answer
            Agent-->>CLI: Yields DoneEvent
        end
    end
    
    CLI-->>User: Renders Markdown response
```

### Execution Characteristics
- **Autonomous Planning**: The agent uses the system prompt to decompose the user's intent into discrete steps.
- **Concurrent Tooling**: `AgentToolExecutor` can run multiple data requests in parallel to reduce latency.
- **Self-Correction**: If a tool returns an error or insufficient data, the agent can re-plan and try a different approach in the next iteration.
- **Observability**: Every action is logged to a JSONL scratchpad file in `.dexter/scratchpad/`, allowing developers to inspect the "thinking" process, raw tool results, and LLM summaries.

**Sources:** [README.md:32-45](), [README.md:138-160](), [src/tools/types.ts:6-12]()

## Technology Stack

Dexter is built on a modern, high-performance stack optimized for terminal-based AI agents.

| Technology | Purpose |
|------------|---------|
| **Bun** | Runtime, package manager, and test runner. |
| **TypeScript** | Primary language for the entire codebase. |
| **LangChain** | Integration with LLM providers and standardized message schemas (e.g., `DynamicStructuredTool`). |
| **pi-tui** | Framework for building the interactive Terminal User Interface. |
| **Playwright** | Powers the `browser` tool for web navigation and content extraction. |
| **Better-SQLite3** | Local database for long-term memory and session persistence. |
| **Exa / Tavily** | External APIs used for web search and information retrieval. |

**Sources:** [package.json:20-45](), [README.md:48-72](), [src/tools/search/exa.ts:1-5](), [src/tools/search/tavily.ts:1-5]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [env.example](env.example)
- [package.json](package.json)
- [src/tools/search/exa.ts](src/tools/search/exa.ts)
- [src/tools/search/tavily.ts](src/tools/search/tavily.ts)
- [src/tools/types.ts](src/tools/types.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



This page provides the initial setup process for Dexter. Child sections cover detailed steps for installation, configuration, and running the agent in different modes.

**Related Sections:**
- [Installation](#2.1) — Bun runtime, dependency installation, and project setup.
- [Configuration](#2.2) — API keys, LLM providers, and environment configuration.
- [Running Dexter](#2.3) — CLI usage, model selection, and interactive agent execution.
- [Running Evaluations](#2.4) — Evaluation framework for benchmarking agent performance.
- [WhatsApp Gateway](#2.5) — Messaging interface setup and configuration.

For architecture details, see [System Overview](#3.1). For development, see [Development Guide](#10).

---

## Prerequisites

| Requirement | Version/Source | Required |
|-------------|----------------|----------|
| **Bun Runtime** | v1.0+ | Yes |
| **OpenAI API Key** | platform.openai.com | Conditional* |
| **Financial Datasets API Key** | financialdatasets.ai | Yes |
| **Exa API Key** | exa.ai | Optional |
| **Tavily API Key** | tavily.com | Optional |
| **Anthropic API Key** | anthropic.com | Optional |
| **Google API Key** | Google GenAI | Optional |

*At least one LLM provider API key is required, unless using Ollama for local models.

**Bun Installation:**

```bash
# macOS/Linux
curl -fsSL https://bun.com/install | bash

# Windows
powershell -c "irm bun.sh/install.ps1|iex"

# Verify installation
bun --version
```

Sources: [package.json:50-50](), [env.example:1-25](), [README.md:55-72]()

---

## Installation Steps

**Installation Flow Diagram**

```mermaid
graph LR
    ["CloneRepo"] -- "git clone" --> ["InstallDeps"]
    ["InstallDeps"] -- "bun install" --> ["PostInstall"]
    ["PostInstall"] -- "playwright install" --> ["SetupEnv"]
    ["SetupEnv"] -- "cp env.example .env" --> ["ConfigKeys"]
    ["ConfigKeys"] -- "Add API keys" --> ["ReadyState"]
    ["ReadyState"] -- "bun start" --> ["CLI_Entry"]
```

**Commands:**

1.  **Clone repository:**
    ```bash
    git clone https://github.com/virattt/dexter.git
    cd dexter
    ```

2.  **Install dependencies:**
    ```bash
    bun install
    ```
    This command installs all dependencies from [package.json:20-45]() and runs the `postinstall` script [package.json:18-18]() to install Playwright's Chromium browser for the browser tool.

3.  **Configure environment:**
    ```bash
    cp env.example .env
    # Edit .env with your API keys
    ```

4.  **Verify setup:**
    ```bash
    bun start
    ```
    The CLI entry point is defined in [package.json:8-8]() as `src/index.tsx`.

Sources: [package.json:10-19](), [README.md:74-108]()

---

## Configuration

Dexter configuration is managed primarily through environment variables and a persistent `.env` file.

**Configuration Management Bridge**

```mermaid
graph TB
    ["env.example"] -- "Manual Copy" --> [".env_File"]
    [".env_File"] -- "dotenv.config()" --> ["process.env"]
    ["process.env"] -- "checkApiKeyExists" --> ["src/utils/env.ts"]
    ["src/utils/env.ts"] -- "saveApiKeyToEnv" --> [".env_File"]
    ["TUI_Component"] -- "User Input" --> ["saveApiKeyForProvider"]
    ["saveApiKeyForProvider"] -- "calls" --> ["saveApiKeyToEnv"]
```

### Environment Variables

The [env.example:1-35]() file provides a template for `.env`:

| Category | Variables | Purpose |
|----------|-----------|---------|
| **LLM Providers** | `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `XAI_API_KEY`, `OPENROUTER_API_KEY`, `DEEPSEEK_API_KEY`, `MOONSHOT_API_KEY` | Authentication for cloud LLM services [env.example:2-8]() |
| **Local LLM** | `OLLAMA_BASE_URL` | URL for local Ollama instance [env.example:11-11]() |
| **Financial Data** | `FINANCIAL_DATASETS_API_KEY` | Required for institutional-grade market data [env.example:19-19]() |
| **Web Search** | `EXASEARCH_API_KEY`, `TAVILY_API_KEY`, `PERPLEXITY_API_KEY`, `LANGSEARCH_API_KEY` | Search providers [env.example:22-25]() |
| **Observability** | `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`, `LANGSMITH_TRACING` | LangSmith experiment tracking [env.example:31-34]() |

### Key Management Utilities

The system provides robust utilities in `src/utils/env.ts` for managing these keys:
- `checkApiKeyExists(apiKeyName)`: Checks both `process.env` and the `.env` file directly [src/utils/env.ts:22-47]().
- `saveApiKeyToEnv(apiKeyName, apiKeyValue)`: Appends or updates keys in the `.env` file and reloads the environment [src/utils/env.ts:49-95]().
- `SEARCH_PROVIDERS`: A registry mapping search provider IDs to their display names and environment variable names [src/utils/env.ts:105-110]().

Sources: [env.example:1-35](), [src/utils/env.ts:1-126]()

---

## Running Dexter

Start the CLI in interactive mode using scripts defined in [package.json:10-12]():

```bash
# Production mode
bun start  # runs: bun run src/index.tsx

# Development mode (auto-restart on file changes)
bun dev    # runs: bun --watch run src/index.tsx
```

**CLI Execution Bridge**

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as src/index.tsx
    participant EV as src/utils/env.ts
    participant T as Tools (e.g. exaSearch)

    U->>CLI: bun start
    CLI->>EV: checkApiKeyExistsForProvider()
    EV-->>CLI: boolean
    Note over CLI: If keys missing, prompt via TUI
    U->>CLI: Enter Financial Query
    CLI->>T: invoke(query)
    T->>EV: process.env.EXASEARCH_API_KEY
    T-->>CLI: ToolResult
    CLI-->>U: Formatted Answer
```

### Debugging with Scratchpads
Dexter logs all agent activities (thinking, tool calls, results) to JSONL files in `.dexter/scratchpad/` [README.md:138-160](). These files allow developers to inspect exactly how the agent processed a query.

Sources: [package.json:10-12](), [README.md:110-120](), [README.md:138-160](), [src/tools/search/exa.ts:25-43]()

---

## Running Evaluations

The evaluation framework benchmarks Dexter's accuracy using an LLM-as-judge approach.

**Commands:**

```bash
# Run the evaluation suite
bun run src/evals/run.ts

# Run on a random sample of 10 questions
bun run src/evals/run.ts --sample 10
```

The system uses `langsmith` [package.json:25-25]() for experiment tracking if configured in `.env` [env.example:30-35]().

Sources: [package.json:16-17](), [README.md:122-136](), [env.example:30-35]()

---

## WhatsApp Gateway

Dexter can be accessed via WhatsApp by linking a phone to the gateway.

**Setup Commands:**

```bash
# Link WhatsApp account (scan QR code)
bun run gateway:login

# Start gateway service
bun run gateway
```

The gateway implementation relies on `@whiskeysockets/baileys` [package.json:30-30]() for the WhatsApp protocol and `qrcode-terminal` [package.json:42-42]() for the login interface.

Sources: [package.json:13-14](), [README.md:162-178]()

---

## Quick Start Summary

1.  **Install Bun**: `curl -fsSL https://bun.com/install | bash`
2.  **Setup Project**: `git clone ... && bun install`
3.  **Keys**: `cp env.example .env` and add `OPENAI_API_KEY` + `FINANCIAL_DATASETS_API_KEY`.
4.  **Run**: `bun start`

**Next Steps:**
- [Configuration](#2.2) — Detailed API key and provider setup.
- [Running Dexter](#2.3) — Full CLI interaction guide.
- [Running Evaluations](#2.4) — Testing and benchmarking.
- [Architecture](#3) — Understanding how Dexter works internally.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [src/tools/search/exa.ts](src/tools/search/exa.ts)
- [src/tools/search/tavily.ts](src/tools/search/tavily.ts)
- [src/tools/types.ts](src/tools/types.ts)

</details>



This page explains how to install Dexter's dependencies and set up the project for local development or deployment using the Bun runtime. It covers prerequisite tools, dependency installation, and initial project setup.

For API key configuration and model provider setup, see [Configuration](2.2). For running the application after installation, see [Running Dexter](2.3).

---

## Purpose and Scope

This document covers the installation of Dexter's runtime environment, dependency packages, and initial project structure setup. It focuses on the technical implementation of the installation process using `bun` and the resulting directory structure.

**Sources:** [package.json:1-19](), [README.md:74-85]()

---

## Prerequisites

Dexter requires specific runtime and API dependencies before installation can proceed.

### Required Tools

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Bun** | v1.0 or higher | JavaScript runtime, package manager, and test runner [package.json:50](), [README.md:50-50]() |

### Required API Keys

| Service | Required For |
|---------|--------------|
| **OpenAI API Key** | Default LLM provider [README.md:51-51]() |
| **Financial Datasets API Key** | Institutional-grade market data [README.md:52-52]() |

### Optional API Keys

| Service | Required For |
|---------|--------------|
| **Anthropic API Key** | Claude models with prompt caching support [README.md:94-94]() |
| **Google API Key** | Gemini models [README.md:95-95]() |
| **Exa API Key** | Neural web search (Preferred) [README.md:53-53](), [src/tools/search/exa.ts:13-13]() |
| **Tavily API Key** | Web search fallback [README.md:107-107](), [src/tools/search/tavily.ts:12-12]() |

**Sources:** [package.json:20-45](), [README.md:48-54]()

---

## Installing Bun Runtime

Bun is the required JavaScript runtime and package manager for Dexter.

### macOS and Linux
```bash
curl -fsSL https://bun.com/install | bash
```

### Windows
```powershell
powershell -c "irm bun.sh/install.ps1|iex"
```

### Verification
```bash
bun --version
```

**Sources:** [README.md:55-72]()

---

## Installation Steps

The following diagram illustrates the relationship between installation commands and the resulting code entities/files.

### Installation Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "User_Actions"
        A["git clone"]
        B["bun install"]
        C["cp env.example .env"]
    end

    subgraph "Code_Entity_Space"
        PKG["package.json"]
        LOCK["bun.lock"]
        MODS["node_modules/"]
        ENV[".env"]
        PW["playwright_chromium"]
    end

    A --> PKG
    B --> LOCK
    B --> MODS
    B --> PW
    C --> ENV

    subgraph "Post-Install_Logic"
        POST["postinstall_script"]
    end

    B -- "triggers" --> POST
    POST -- "installs" --> PW
```

**Sources:** [package.json:1-19](), [bun.lock:1-48](), [README.md:74-108]()

### Step 1: Clone Repository
```bash
git clone https://github.com/virattt/dexter.git
cd dexter
```

### Step 2: Install Dependencies
```bash
bun install
```
This command triggers the `postinstall` script defined in `package.json`, which installs the Playwright Chromium browser required for the `browser` tool [package.json:18-18]().

### Step 3: Set Up Environment Variables
```bash
cp env.example .env
```
Edit `.env` to add your keys. The application uses `dotenv` to load these variables into the environment [package.json:35-35]().

---

## Dependency Architecture

Dexter uses a modern TypeScript stack managed by Bun.

### Dependency Groups

| Category | Package | Purpose |
|----------|---------|---------|
| **Agent Core** | `@langchain/core` | LLM orchestration and tool interfaces [package.json:22-22]() |
| **LLM Layer** | `@langchain/openai`, `@langchain/anthropic`, `@langchain/google-genai`, `@langchain/ollama` | Provider-specific integrations [package.json:21-26]() |
| **Terminal UI** | `@mariozechner/pi-tui` | Terminal User Interface framework [package.json:28-28]() |
| **Database** | `better-sqlite3` | Local storage for memory and history [package.json:32-32]() |
| **Automation** | `playwright` | Browser automation for web scraping [package.json:41-41]() |
| **Validation** | `zod` | Schema validation for tool inputs and LLM outputs [package.json:44-44]() |

**Sources:** [package.json:20-45]()

### Tool Integration Map

```mermaid
graph LR
    subgraph "Dexter_Agent"
        CORE["@langchain/core"]
    end

    subgraph "Search_Providers"
        EXA["@langchain/exa"]
        TAV["@langchain/tavily"]
    end

    subgraph "Financial_Data"
        AXIOS["axios"]
    end

    subgraph "Local_Intelligence"
        OLL["@langchain/ollama"]
        SQL["better-sqlite3"]
    end

    CORE --> EXA
    CORE --> TAV
    CORE --> OLL
    CORE --> AXIOS
    CORE --> SQL
```

**Sources:** [package.json:21-32](), [src/tools/search/exa.ts:25-43](), [src/tools/search/tavily.ts:17-35]()

---

## Package Scripts

Dexter provides several scripts for development and operation via `bun run`.

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `bun run src/index.tsx` | Launches the interactive TUI [package.json:11-11]() |
| `dev` | `bun --watch run src/index.tsx` | Runs with hot-reloading for development [package.json:12-12]() |
| `gateway` | `tsx src/gateway/index.ts run` | Starts the WhatsApp gateway [package.json:13-13]() |
| `gateway:login` | `tsx src/gateway/index.ts login` | Links WhatsApp account via QR code [package.json:14-14]() |
| `test` | `bun test` | Executes the test suite [package.json:16-16]() |
| `typecheck` | `tsc --noEmit` | Validates TypeScript types [package.json:15-15]() |

**Sources:** [package.json:10-19]()

---

## Verification

After installation, verify the environment is correctly configured.

### 1. Verify Runtime
Run the following to ensure the TUI launches:
```bash
bun start
```
[package.json:11-11](), [README.md:112-115]()

### 2. Check Browser Installation
Ensure Playwright has installed the necessary binaries. If the browser tool fails, manually run the install command:
```bash
bun x playwright install chromium
```
[package.json:18-18]()

### 3. Local LLM (Ollama)
If using Ollama, ensure the service is running locally (usually at `http://127.0.0.1:11434`). Dexter uses the `@langchain/ollama` package for these interactions [package.json:25-25](), [README.md:102-103]().

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [env.example](env.example)
- [src/controllers/model-selection.ts](src/controllers/model-selection.ts)
- [src/utils/env.ts](src/utils/env.ts)
- [src/utils/ollama.ts](src/utils/ollama.ts)

</details>



This page covers Dexter's configuration system, including environment variable setup, API key management, provider registration, and persistent settings. For running Dexter after configuration, see [Running Dexter](2.3). For evaluation configuration, see [Running Evaluations](2.4).

---

## Overview

Dexter's configuration system manages credentials, provider settings, and model preferences across three layers:

1.  **Environment variables** (`.env`) - API keys and external service credentials [src/utils/env.ts:5-6]().
2.  **Provider registry** (`src/utils/model.ts`) - Metadata for LLM providers and routing [src/utils/model.ts:25-88]().
3.  **Persistent settings** (`.dexter/settings.json`) - User preferences like default model [src/utils/config.ts:5]().

The system supports multiple LLM providers (OpenAI, Anthropic, Google, xAI, Ollama, etc.), data services (Financial Datasets), search APIs (Exa, Perplexity, Tavily, LangSearch), and observability tools (LangSmith).

**Sources:** [src/utils/env.ts:1-10](), [src/utils/config.ts:1-31](), [src/utils/model.ts:25-88]()

---

## Environment Variables

Environment variables store API keys and service URLs. Dexter loads these from a `.env` file in the project root using the `dotenv` package [src/utils/env.ts:5-6]().

### LLM Provider API Keys

Each LLM provider requires a specific API key environment variable defined in the provider registry:

| Provider | Environment Variable | Required | Notes |
| :--- | :--- | :--- | :--- |
| OpenAI | `OPENAI_API_KEY` | Yes (default) | Primary provider for `gpt-*` models [env.example:2]() |
| Anthropic | `ANTHROPIC_API_KEY` | Optional | For `claude-*` models [env.example:3]() |
| Google | `GOOGLE_API_KEY` | Optional | For `gemini-*` models [env.example:4]() |
| xAI | `XAI_API_KEY` | Optional | For `grok-*` models [env.example:5]() |
| OpenRouter | `OPENROUTER_API_KEY` | Optional | Multi-provider access [env.example:6]() |
| Moonshot | `MOONSHOT_API_KEY` | Optional | For `kimi-*` models [env.example:7]() |
| DeepSeek | `DEEPSEEK_API_KEY` | Optional | For `deepseek-*` models [env.example:8]() |

**Sources:** [env.example:1-8](), [src/utils/env.ts:8-10]()

### Local Model Configuration

For local inference with Ollama, Dexter interacts with the local API (defaulting to `http://127.0.0.1:11434`) to fetch available models [src/utils/ollama.ts:18-36](). It also supports Ollama Cloud models via a dedicated endpoint [src/utils/ollama.ts:41-57]().

```bash
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_CLOUD_API_KEY=your-ollama-cloud-api-key
```

The `ModelSelectionController` handles these providers by calling `getOllamaModels()` and `getOllamaCloudModels()` to populate selection lists [src/controllers/model-selection.ts:104-118]().

**Sources:** [env.example:10-12](), [src/utils/ollama.ts:18-57](), [src/controllers/model-selection.ts:104-118]()

### Data Service API Keys

Financial research requires institutional data sources:

```bash
FINANCIAL_DATASETS_API_KEY=your-financial-datasets-api-key
```

The Financial Datasets API provides stock prices, fundamentals, SEC filings, and analyst estimates [env.example:19]().

**Sources:** [env.example:19]()

### Web Search API Keys

Web search tools use a preferred provider chain (Exa → Perplexity → Tavily → LangSearch) [env.example:21-25](). These are managed via the `SEARCH_PROVIDERS` record [src/utils/env.ts:105-110]():

```bash
EXASEARCH_API_KEY=your-exa-api-key
PERPLEXITY_API_KEY=your-perplexity-api-key
TAVILY_API_KEY=your-tavily-api-key
LANGSEARCH_API_KEY=your-langsearch-api-key
```

Additionally, Sentiment research via X/Twitter can be enabled:
```bash
X_BEARER_TOKEN=your-X-bearer-token
```

**Sources:** [env.example:21-28](), [src/utils/env.ts:105-110]()

### Observability Configuration

LangSmith integration for evaluation tracking and tracing [env.example:30-34]():

```bash
LANGSMITH_API_KEY=your-langsmith-api-key
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_PROJECT=dexter
LANGSMITH_TRACING=false
```

**Sources:** [env.example:30-35]()

---

## Provider System Architecture

The provider system abstracts LLM vendors behind a unified interface, enabling model-agnostic agent code.

### Provider Registry

All provider metadata is centralized in the `PROVIDERS` array. Each definition includes routing prefixes and API key mapping [src/utils/env.ts:8-10]().

**Provider Routing Diagram:**

```mermaid
graph TB
    ModelName["Model Name<br/>(e.g., 'gpt-4o')"]
    ResolveProvider["resolveProvider(modelName)"]
    ProviderDef["ProviderDef<br/>{id, displayName, apiKeyEnvVar}"]
    ModelFactory["MODEL_FACTORIES"]
    ChatModel["BaseChatModel Instance"]
    
    ModelName --> ResolveProvider
    ResolveProvider --> |"Matches prefix"| ProviderDef
    ProviderDef --> ModelFactory
    ModelFactory --> |"Creates provider-specific instance"| ChatModel
    
    PROVIDERS["PROVIDERS Registry<br/>src/utils/model.ts"]
    PROVIDERS --> ResolveProvider
    
    EnvVar["Environment Variable<br/>(e.g. OPENAI_API_KEY)"]
    EnvVar --> |"getApiKeyNameForProvider"| EnvUtils["src/utils/env.ts"]
```

The `getApiKeyNameForProvider()` function [src/utils/env.ts:8-10]() retrieves the correct environment variable name for a given provider ID.

**Sources:** [src/utils/env.ts:8-14](), [src/utils/model.ts:25-88]()

### Search Provider Selection

Dexter allows users to select their preferred web search provider. The `SEARCH_PROVIDERS` constant maps internal IDs to display names and environment variables [src/utils/env.ts:105-110]().

| Search Provider | Key | Display Name |
| :--- | :--- | :--- |
| Exa | `exa` | Exa [src/utils/env.ts:106]() |
| Perplexity | `perplexity` | Perplexity [src/utils/env.ts:107]() |
| Tavily | `tavily` | Tavily [src/utils/env.ts:108]() |
| LangSearch | `langsearch` | LangSearch [src/utils/env.ts:109]() |

**Sources:** [src/utils/env.ts:105-110]()

---

## Persistent Settings

User preferences are stored in `.dexter/settings.json` and managed by the config utility [src/utils/config.ts:5]().

### Settings File Structure

```json
{
  "provider": "openai",
  "modelId": "gpt-4o",
  "webSearchPreferredProvider": "exa",
  "memory": {
    "enabled": true,
    "embeddingProvider": "openai"
  }
}
```

- `provider`: Selected provider ID (e.g., "anthropic") [src/utils/config.ts:22]().
- `modelId`: Full model name (e.g., "gpt-4o") [src/utils/config.ts:23]().
- `webSearchPreferredProvider`: User-selected search tool [src/utils/config.ts:25]().
- `memory`: Configuration for the persistent memory system [src/utils/config.ts:26-31]().

**Sources:** [src/utils/config.ts:21-33]()

### Configuration Loading & Migration

The `loadConfig()` function [src/utils/config.ts:35-54]() reads settings from disk and performs automatic model upgrades for deprecated IDs [src/utils/config.ts:44-49](). Legacy configs storing model names directly are converted to provider IDs via `migrateModelToProvider()` [src/utils/config.ts:73-91]().

**Sources:** [src/utils/config.ts:35-91]()

---

## API Key Management

The `env` module provides utilities for validating and persisting API keys directly to the `.env` file [src/utils/env.ts:49-101]().

### API Key Validation

```mermaid
graph TB
    Check["checkApiKeyExistsForProvider(providerId)"]
    GetKeyName["getApiKeyNameForProvider(providerId)<br/>src/utils/env.ts:8-10"]
    CheckExists["checkApiKeyExists(apiKeyName)<br/>src/utils/env.ts:22-47"]
    
    CheckEnv["Check process.env"]
    CheckFile["Parse .env file directly"]
    
    Valid["API Key Valid"]
    Invalid["API Key Missing/Placeholder"]
    
    Check --> GetKeyName
    GetKeyName --> CheckExists
    CheckExists --> CheckEnv
    CheckExists --> CheckFile
    
    CheckEnv --> |"Value exists and not 'your-'"| Valid
    CheckFile --> |"Value exists and not 'your-'"| Valid
    CheckEnv --> |"Missing"| Invalid
    CheckFile --> |"Missing"| Invalid
```

The `checkApiKeyExists()` function [src/utils/env.ts:22-47]() ensures that a key is present and is not a placeholder value (e.g., starting with `your-`). It checks both the current process environment and the `.env` file on disk [src/utils/env.ts:23-30]().

**Sources:** [src/utils/env.ts:8-47]()

### API Key Persistence

The `saveApiKeyToEnv()` function [src/utils/env.ts:49-95]() handles updating the `.env` file while preserving existing comments and formatting. It uses `dotenv`'s `config({ override: true })` to reload variables into the current process immediately after saving [src/utils/env.ts:89]().

**Configuration Flow Diagram:**

```mermaid
sequenceDiagram
    participant UI as "ModelSelection UI"
    participant Ctrl as "ModelSelectionController"
    participant Env as "src/utils/env.ts"
    participant DotEnv as ".env File"
    
    UI->>Ctrl: handleApiKeySubmit(apiKey)
    Ctrl->>Env: saveApiKeyForProvider(providerId, apiKey)
    Env->>Env: saveApiKeyToEnv(apiKeyName, apiKeyValue)
    Env->>DotEnv: Read existing lines
    Env->>DotEnv: Update or Append key=value
    Env->>Env: Reload process.env (config override)
    Ctrl->>Ctrl: completeModelSwitch(provider, model)
```

The `ModelSelectionController` orchestrates this flow, transitioning through states like `api_key_confirm` and `api_key_input` if a provider is selected without a valid key [src/controllers/model-selection.ts:175-227]().

**Sources:** [src/utils/env.ts:49-101](), [src/controllers/model-selection.ts:175-227]()

---

# Page: Running Dexter

# Running Dexter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/components/chat-log.ts](src/components/chat-log.ts)
- [src/components/custom-editor.ts](src/components/custom-editor.ts)
- [src/controllers/input-history.ts](src/controllers/input-history.ts)
- [src/index.tsx](src/index.tsx)
- [src/theme.ts](src/theme.ts)

</details>



This page explains how to start and interact with the Dexter CLI application. It covers execution modes, the startup sequence, and the interactive terminal interface managed by the CLI controllers and UI components.

## Starting Dexter

Dexter is built with the Bun runtime and provides several execution modes through npm scripts.

### Standard Mode

Run Dexter in standard interactive mode:

```bash
bun start
```

This executes the `src/index.tsx` entry point using the Bun runtime. Standard mode is suitable for normal usage where code changes are not expected during the session.

### Development Mode

Run Dexter with automatic reloading on file changes:

```bash
bun dev
```

This executes the entry point with the `bun --watch` flag, which monitors the codebase for changes and automatically restarts the application upon saving files.

### Gateway Mode

For messaging-based interaction via WhatsApp, Dexter provides gateway scripts:

```bash
# To run the gateway
bun run gateway

# To login/authenticate with WhatsApp
bun run gateway:login
```

**Sources:** [src/index.tsx:1-9](), [src/cli.ts:185-186]()

## CLI Entry Point

The application entry point initializes the environment and launches the main TUI loop.

```mermaid
flowchart TB
    Shebang["#!/usr/bin/env bun<br/>(src/index.tsx:1)"]
    DotEnv["config() from dotenv<br/>(src/index.tsx:6)"]
    RunCli["await runCli()<br/>(src/cli.ts:185)"]
    
    Shebang --> DotEnv
    DotEnv --> RunCli
```

**Execution Sequence:**

1.  **Shebang Interpretation**: The `#!/usr/bin/env bun` directive allows direct script execution via the Bun runtime [src/index.tsx:1]().
2.  **Environment Loading**: The `config()` function from `dotenv` loads API keys from the `.env` file into the process environment [src/index.tsx:6]().
3.  **CLI Invocation**: The `runCli()` function is called from `src/cli.ts` to initialize the `TUI` and its controllers [src/index.tsx:8]().

**Sources:** [src/index.tsx:1-9]()

## CLI Application Architecture

The `runCli` function in `src/cli.ts` orchestrates the terminal UI using the `@mariozechner/pi-tui` library. It bridges the "Natural Language Space" (user queries) to the "Code Entity Space" (Agent events and UI components).

```mermaid
graph TD
    subgraph "Controller Layer (src/controllers/index.ts)"
        ARC["AgentRunnerController"]
        MSC["ModelSelectionController"]
        IHC["InputHistoryController"]
    end

    subgraph "UI Component Space (src/components/)"
        CL["ChatLogComponent"]
        TE["ToolEventComponent"]
        BS["BrowserSessionComponent"]
        APC["ApprovalPromptComponent"]
        CE["CustomEditor"]
    end

    subgraph "Natural Language & Logic Space"
        UserQuery["'What is NVDA's current P/E ratio?'"]
        Thinking["'Agent is thinking...'"]
        ToolCall["'Calling get_financials...'"]
        History["'Navigation of previous queries'"]
    end

    UserQuery --> CE
    CE --> ARC
    ARC -- "AgentEvent ('thinking')" --> CL
    ARC -- "AgentEvent ('tool_start')" --> CL
    CL -- "creates" --> TE
    CL -- "creates" --> BS
    Thinking -.-> CL
    ToolCall -.-> TE
    ARC -- "AgentEvent ('tool_approval')" --> APC
    IHC -- "manages" --> History
    History -- "populates" --> CE
```

**Sources:** [src/cli.ts:185-212](), [src/components/chat-log.ts:137-149](), [src/components/custom-editor.ts:3-10]()

## Interactive Workflow

The CLI provides a terminal-based interface for financial research, driven by an incremental event rendering system.

### Query Execution & Rendering

When a user submits a query, it is processed by the `AgentRunnerController`. As the agent executes, it emits events that are handled by the `renderEvent` function [src/cli.ts:116-120]().

| Event Type | UI Response | Implementation |
| :--- | :--- | :--- |
| `thinking` | Displays truncated thought text | [src/cli.ts:123-131]() |
| `tool_start` | Creates a `ToolEventComponent` or `BrowserSessionComponent` | [src/cli.ts:133-156]() |
| `tool_approval` | Prompts user for permission via `ApprovalDecision` | [src/cli.ts:158-161]() |
| `tool_end` | Summarizes result and stops the spinner | [src/cli.ts:141-146]() |
| `context_cleared` | Notifies user of context window management | [src/cli.ts:171-173]() |
| `microcompact` | Shows token savings from prompt micro-compaction | [src/cli.ts:174-176]() |

### Input History & Slash Commands

The `CustomEditor` extends the standard TUI editor to support multi-line history and slash commands.
- **History Truncation**: Large queries are truncated in the history view (e.g., "pasted content [+10 lines]") but restored to full text when selected [src/components/custom-editor.ts:19-30]().
- **Slash Commands**: Typing `/` activates `slashActive` mode, triggering suggestions for commands like `/model` or `/clear` [src/components/custom-editor.ts:81-90]().

**Sources:** [src/cli.ts:43-49](), [src/components/custom-editor.ts:3-91](), [src/controllers/input-history.ts:5-34]()

## Component Deep Dive: ChatLogComponent

The `ChatLogComponent` manages the visual lifecycle of tool executions and agent responses. It maintains a mapping of tool calls to their UI representations [src/components/chat-log.ts:139]().

```mermaid
sequenceDiagram
    participant ARC as AgentRunnerController
    participant CL as ChatLogComponent
    participant BS as BrowserSessionComponent
    
    ARC->>CL: startTool(id, "browser", args)
    Note over CL: [src/components/chat-log.ts:206]
    CL->>BS: new BrowserSessionComponent()
    BS->>BS: setActive() (Starts Pulsing Indicator)
    
    ARC->>CL: renderEvent(tool_end)
    CL->>BS: setComplete(summary, duration)
    Note over BS: [src/components/chat-log.ts:90]
    BS->>BS: clearDetail() (Stops Spinner)
```

**Key Behaviors:**
- **Browser Session Tracking**: If multiple `browser` tool calls occur in sequence, they are grouped under a single `BrowserSessionComponent` [src/components/chat-log.ts:206-213]().
- **Subagent Grouping**: When the agent spawns subagents, they are grouped visually using `SubagentGroupComponent` [src/components/chat-log.ts:193-204]().
- **Tool Summarization**: The `summarizeToolResult` function parses JSON outputs to show high-level summaries like "Received 5 items" or "Called 2 data sources" [src/cli.ts:62-89]().

**Sources:** [src/components/chat-log.ts:64-135](), [src/components/chat-log.ts:137-216](), [src/cli.ts:62-89]()

## Terminal User Interface (TUI)

The interface uses a theme system to provide semantic coloring and consistent styling.

### UI Components
- **`ChatLogComponent`**: The main container for the conversation history [src/components/chat-log.ts:137]().
- **`WorkingIndicatorComponent`**: Displays a global indicator when the agent is active [src/cli.ts:33]().
- **`ModelSelectionController`**: Manages the interactive model and provider selection overlay [src/cli.ts:199-207]().
- **`HintBarComponent`**: Shows keyboard shortcuts at the bottom of the screen [src/cli.ts:31]().

### Theming
The CLI uses `theme` utilities defined in `src/theme.ts` for terminal styling:
- **`theme.primary`**: Used for headers and approved decisions [src/theme.ts:23](), [src/components/chat-log.ts:117]().
- **`theme.muted`**: Used for secondary information like durations and step details [src/theme.ts:28](), [src/components/chat-log.ts:86, 92]().
- **`theme.error`**: Used for displaying tool or system errors [src/theme.ts:26](), [src/components/chat-log.ts:99]().

**Sources:** [src/cli.ts:185-212](), [src/components/chat-log.ts:4, 86-127](), [src/theme.ts:4-37]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/dataset/finance_agent.csv](src/evals/dataset/finance_agent.csv)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)

</details>



## Purpose and Scope

This document explains how to execute Dexter's evaluation framework from the command line and interpret the results displayed in the terminal UI. The evaluation suite is designed to measure the performance of the Dexter agent against a curated dataset of financial research questions, utilizing an LLM-as-judge approach to score accuracy.

**Sources:** [src/evals/run.ts:1-7](), [AGENTS.md:34-35]()

---

## Command-Line Interface

### Basic Commands

The evaluation runner is invoked using Bun. It processes the dataset located at `src/evals/dataset/finance_agent.csv` [src/evals/run.ts:220-221]().

```bash
# Run evaluations on all questions in the dataset
bun run src/evals/run.ts

# Run on a random sample of N questions
bun run src/evals/run.ts --sample 10
```

**Sources:** [src/evals/run.ts:4-7](), [AGENTS.md:34-35]()

### Command-Line Arguments

| Argument | Format | Description |
|----------|--------|-------------|
| `--sample` | `--sample N` | Run evaluations on a random subset of N questions instead of the full dataset. |

When the `--sample` flag is used, the runner shuffles the parsed examples using `shuffleArray` [src/evals/run.ts:130-137]() and slices the array to the requested size [src/evals/run.ts:226-228]().

**Sources:** [src/evals/run.ts:130-137](), [src/evals/run.ts:226-228]()

---

## Evaluation Execution Flow

### High-Level Process

The evaluation system bridges the gap between raw natural language financial queries and the code entities that process them.

```mermaid
sequenceDiagram
    participant CLI as "src/evals/run.ts (Main)"
    participant Runner as "createEvaluationRunner"
    participant Agent as "Agent (src/agent/agent.ts)"
    participant Judge as "correctnessEvaluator"
    participant UI as "EvalApp (Ink UI)"
    participant LS as "LangSmith Client"
    
    CLI->>Runner: "createEvaluationRunner(sampleSize?)"
    CLI->>UI: "Render EvalApp component"
    
    Runner->>Runner: "parseCSV(finance_agent.csv)"
    Runner->>LS: "Initialize Dataset/Client"
    Runner->>UI: "Yield 'init' event"
    
    loop For each Example
        Runner->>UI: "Yield 'question_start'"
        
        Runner->>Agent: "target({ question })"
        Agent->>Agent: "Agent.create({ model: 'gpt-5.5' })"
        Agent-->>Runner: "Return { answer }"
        
        Runner->>Judge: "Invoke LLM-as-Judge"
        Judge->>Judge: "Compare Actual vs Expected"
        Judge-->>Runner: "Return { score, comment }"
        
        Runner->>LS: "client.createRun() (Log to LangSmith)"
        Runner->>UI: "Yield 'question_end'"
    end
    
    Runner->>UI: "Yield 'complete'"
```

**Diagram: Evaluation execution flow and component interaction**

**Sources:** [src/evals/run.ts:143-154](), [src/evals/run.ts:217-218](), [AGENTS.md:21-21]()

### Code Entry Point

The script `src/evals/run.ts` initializes the environment and UI:
1. **Argument Parsing**: Extracts the sample size from `process.argv` [src/evals/run.ts:338-342]().
2. **Runner Creation**: Calls `createEvaluationRunner(sampleSize)` which returns an `AsyncGenerator` yielding `EvalProgressEvent` objects [src/evals/run.ts:217-218]().
3. **UI Rendering**: Uses the `@mariozechner/pi-tui` library to render the `EvalApp` component [src/evals/run.ts:10-10](), passing the generator to it [src/evals/run.ts:347-350]().

**Sources:** [src/evals/run.ts:337-355]()

### Target Function (Agent Wrapper)

The `target` function acts as the bridge to the core agent logic. It instantiates an `Agent` with specific parameters for the evaluation run, defaulting to `gpt-5.5` [src/evals/run.ts:144-144]():

```typescript
async function target(inputs: { question: string }): Promise<{ answer: string }> {
  const agent = await Agent.create({ model: 'gpt-5.5', maxIterations: 10 });
  let answer = '';
  
  for await (const event of agent.run(inputs.question)) {
    if (event.type === 'done') {
      answer = event.answer;
    }
  }
  
  return { answer };
}
```

**Sources:** [src/evals/run.ts:143-154]()

---

## LLM-as-Judge Scoring

The evaluation uses `gpt-5.5` via `ChatOpenAI` to judge the correctness of the agent's output against a reference answer [src/evals/run.ts:165-170]().

### Evaluator Implementation

The `correctnessEvaluator` uses structured output via Zod to ensure consistent scoring [src/evals/run.ts:160-163]():

*   **Score**: `1` if correct (contains key info), `0` if incorrect [src/evals/run.ts:161-161]().
*   **Comment**: A brief explanation of the judgment [src/evals/run.ts:162-162]().

The judge is instructed to accept minor differences in wording or formatting as long as the core facts match the `Expected Answer` [src/evals/run.ts:183-195]().

**Sources:** [src/evals/run.ts:160-211]()

---

## Terminal UI Components

The evaluation interface is a reactive terminal application built with components exported from `src/evals/components/index.ts` [src/evals/run.ts:19-19]().

### Component Hierarchy

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Q["Question (finance_agent.csv)"]
        A["Answer (Agent Response)"]
    end

    subgraph "Code_Entity_Space"
        EA["EvalApp (src/evals/run.ts)"]
        EP["EvalProgress"]
        ECQ["EvalCurrentQuestion"]
        ES["EvalStats"]
        ERR["EvalRecentResults"]
    end

    Q --> ECQ
    EA --> EP
    EA --> ECQ
    EA --> ES
    EA --> ERR
    A --> ERR
```

**Diagram: UI Component mapping and data flow**

**Sources:** [src/evals/run.ts:19-19](), [AGENTS.md:21-21]()

### Key UI Features
*   **EvalProgress**: Renders a progress bar showing completion percentage.
*   **EvalStats**: Displays real-time counts of correct vs. incorrect answers and elapsed time.
*   **EvalRecentResults**: Shows a rolling list of the most recent evaluation outcomes.

**Sources:** [src/evals/run.ts:19-19]()

---

## LangSmith Integration

The system integrates with LangSmith for persistent experiment tracking and deep inspection of agent traces [src/evals/run.ts:11-11]().

### Dataset and Experiment Management
1. **Dataset Initialization**: The runner checks for an existing dataset named `dexter-finance-eval` and creates it if missing [src/evals/run.ts:235-271]().
2. **Experiment Creation**: Each run is grouped under a unique `experimentName` formatted as `dexter-eval-[timestamp]` [src/evals/run.ts:274-274]().
3. **Run Logging**: For every question, the runner logs a run to LangSmith containing the question, agent output, reference answer, and the evaluator's score/comment [src/evals/run.ts:299-315]().

**Sources:** [src/evals/run.ts:11-12](), [src/evals/run.ts:235-315]()

---

## Troubleshooting

### Evaluator Failures
If the LLM-as-judge fails (e.g., due to rate limits or schema mismatch), the `correctnessEvaluator` catches the error and returns a score of `0` with the error message in the comment field to allow the rest of the suite to continue [src/evals/run.ts:204-210]().

### CSV Parsing
The `parseCSV` and `parseRow` functions are custom-built to handle complex financial data in the CSV, specifically multi-line quoted fields common in detailed financial answers [src/evals/run.ts:34-124]().

**Sources:** [src/evals/run.ts:34-124](), [src/evals/run.ts:204-210](), [src/evals/dataset/finance_agent.csv:1-16]()

---

# Page: WhatsApp Gateway

# WhatsApp Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gateway/access-control.ts](src/gateway/access-control.ts)
- [src/gateway/channels/whatsapp/README.md](src/gateway/channels/whatsapp/README.md)
- [src/gateway/channels/whatsapp/inbound.ts](src/gateway/channels/whatsapp/inbound.ts)
- [src/gateway/channels/whatsapp/index.ts](src/gateway/channels/whatsapp/index.ts)
- [src/gateway/channels/whatsapp/outbound.ts](src/gateway/channels/whatsapp/outbound.ts)
- [src/gateway/config.ts](src/gateway/config.ts)
- [src/gateway/index.ts](src/gateway/index.ts)
- [src/gateway/sessions/store.ts](src/gateway/sessions/store.ts)

</details>



The WhatsApp Gateway enables messaging-based interaction with Dexter through WhatsApp. This allows you to query Dexter's financial research capabilities directly from your WhatsApp client, receiving responses as messages. The gateway runs as a persistent service that monitors your WhatsApp account for incoming messages, processes them through the Dexter agent, and sends replies.

This document covers installation, configuration, and usage of the WhatsApp Gateway.

## Overview

The WhatsApp Gateway consists of three main components:

1.  **Authentication System**: Manages WhatsApp Web protocol authentication via QR code pairing using the `@whiskeysockets/baileys` library [src/gateway/channels/whatsapp/login.ts:1-50](), [src/gateway/channels/whatsapp/README.md:25-35]().
2.  **Access Control**: Enforces security policies to control who can interact with Dexter based on `allowFrom` lists, `dmPolicy`, and `groupPolicy` [src/gateway/access-control.ts:95-225]().
3.  **Message Processing**: Routes messages to the agent core, handles typing indicators, and streams responses back [src/gateway/channels/whatsapp/outbound.ts:93-118](), [src/gateway/channels/whatsapp/inbound.ts:157-250]().

The gateway uses the Baileys WhatsApp Web protocol library to connect to WhatsApp without requiring the official WhatsApp Business API [src/gateway/index.ts:15-31]().

**Sources:** [src/gateway/index.ts:1-140](), [src/gateway/channels/whatsapp/README.md:1-235](), [src/gateway/access-control.ts:95-111]()

## Installation and First-Time Setup

### Prerequisites

*   Bun runtime installed.
*   WhatsApp installed on your phone [src/gateway/channels/whatsapp/README.md:20]().
*   Financial Datasets API key and LLM API keys configured in `.env`.

### Initial Login

Before running the gateway, you must authenticate with WhatsApp using a QR code:

```bash
bun run gateway:login
```

This command:
1.  Generates a QR code in your terminal [src/gateway/channels/whatsapp/README.md:32]().
2.  Waits for you to scan it with WhatsApp (**Settings > Linked Devices > Link a Device**) [src/gateway/channels/whatsapp/README.md:34-35]().
3.  Saves authentication credentials to `.dexter/credentials/whatsapp/default/` [src/gateway/channels/whatsapp/README.md:47]().
4.  Prompts for setup mode (Self-chat vs. Bot phone) to configure `gateway.json` via `promptSetupMode` [src/gateway/index.ts:35-93]().

### Setup Modes

During `gateway:login`, you are prompted to choose a mode via `promptSetupMode` [src/gateway/index.ts:35-49]():

| Mode | Behavior | Configuration Impact |
| :--- | :--- | :--- |
| **Self-chat** | Message yourself to talk to Dexter [src/gateway/index.ts:43](). | Adds your linked phone to `allowFrom` [src/gateway/index.ts:54](). |
| **Bot phone** | Dedicated number; others message it [src/gateway/index.ts:44](). | Sets `dmPolicy: "allowlist"` and collects allowed numbers [src/gateway/index.ts:83-84](). |

**Sources:** [src/gateway/index.ts:35-93](), [src/gateway/channels/whatsapp/README.md:23-48]()

## Configuration

The gateway is configured via `.dexter/gateway.json`. This file is managed by `loadGatewayConfig` and `saveGatewayConfig` [src/gateway/config.ts:139-186]().

### Configuration Schema

| Setting | Description |
| :--- | :--- |
| `channels.whatsapp.enabled` | Enable/disable the WhatsApp channel [src/gateway/config.ts:62](). |
| `channels.whatsapp.allowFrom` | Global list of phone numbers allowed to message Dexter [src/gateway/config.ts:64](). |
| `accounts.<id>.dmPolicy` | DM access policy: `pairing`, `allowlist`, `open`, or `disabled` [src/gateway/config.ts:8](). |
| `accounts.<id>.groupPolicy` | Group access: `"open"`, `"allowlist"`, or `"disabled"` [src/gateway/config.ts:9](). |
| `gateway.logLevel` | Log verbosity: `silent`, `error`, `info`, `debug` [src/gateway/config.ts:52](). |

### Access Control Logic

The `checkInboundAccessControl` function in `src/gateway/access-control.ts` implements the security logic:
*   **Self-Chat Mode**: Strictly limits interaction to the user's own number. It blocks group messages entirely in this mode [src/gateway/access-control.ts:135-142]().
*   **DM Policies**: Supports `pairing` (requires a code), `allowlist` (explicit numbers), `open` (anyone), or `disabled` [src/gateway/access-control.ts:203-225]().
*   **Group Policies**: Requires `groupPolicy` to be `open` or `allowlist`. Dexter only responds if @-mentioned [src/gateway/channels/whatsapp/README.md:139](), [src/gateway/access-control.ts:167-177]().

**Sources:** [src/gateway/config.ts:1-133](), [src/gateway/access-control.ts:95-225](), [src/gateway/channels/whatsapp/README.md:81-135]()

## Operational Flow

The diagrams below illustrate the system flow from message receipt to response.

### Code-to-Entity Mapping: Message Inbound

```mermaid
sequenceDiagram
    participant User as "WhatsApp User"
    participant WASock as "WaSocket (src/gateway/channels/whatsapp/session.ts)"
    participant Inbound as "monitorWebInbox (src/gateway/channels/whatsapp/inbound.ts)"
    participant AC as "checkInboundAccessControl (src/gateway/access-control.ts)"
    participant Gateway as "startGateway (src/gateway/gateway.ts)"
    participant Outbound as "sendMessageWhatsApp (src/gateway/channels/whatsapp/outbound.ts)"

    User->>WASock: Sends Message
    WASock->>Inbound: onMessagesUpsert()
    Inbound->>AC: checkInboundAccessControl()
    AC-->>Inbound: allowed: true
    Inbound->>Gateway: Trigger onMessage callback
    Gateway->>Gateway: Agent.run() execution
    Gateway->>Outbound: Call sendMessageWhatsApp()
    Outbound->>WASock: sock.sendMessage()
    WASock->>User: Reply delivered
```

### Process Lifecycle and Data Flow

```mermaid
graph TD
    subgraph "CLI Layer [src/gateway/index.ts]"
        Login["run('login')"]
        Run["run('run')"]
    end

    subgraph "Config & State"
        GCFG["loadGatewayConfig() [src/gateway/config.ts]"]
        Store["loadSessionStore() [src/gateway/sessions/store.ts]"]
        File[".dexter/gateway.json"]
    end

    subgraph "WhatsApp Core"
        Srv["startGateway() [src/gateway/gateway.ts]"]
        Mon["monitorWebInbox() [src/gateway/channels/whatsapp/inbound.ts]"]
        Out["sendMessageWhatsApp() [src/gateway/channels/whatsapp/outbound.ts]"]
    end

    Login --> Auth["loginWhatsApp()"]
    Auth --> Prompt["promptSetupMode()"]
    Prompt --> File
    
    Run --> GCFG
    GCFG --> Srv
    Srv --> Mon
    Mon --> Store
    Srv --> Out
```

**Sources:** [src/gateway/index.ts:95-135](), [src/gateway/channels/whatsapp/inbound.ts:106-155](), [src/gateway/channels/whatsapp/outbound.ts:93-112](), [src/gateway/config.ts:139-177](), [src/gateway/sessions/store.ts:22-31]()

### Outbound Messaging

The `sendMessageWhatsApp` function handles sending responses. It calls `assertOutboundAllowed` to ensure the recipient is in the `allowFrom` list before transmitting, providing a fail-safe against accidental message leakage [src/gateway/channels/whatsapp/outbound.ts:57-91](). It also supports `sendComposing` to show the "typing..." indicator in WhatsApp while Dexter is thinking [src/gateway/channels/whatsapp/outbound.ts:114-118]().

## Troubleshooting

| Issue | Solution |
| :--- | :--- |
| **Disconnected status** | Check internet connection or perform a **Full Reset** [src/gateway/channels/whatsapp/README.md:195-197](). |
| **Messages ignored** | Verify the sender number is in `allowFrom` in `gateway.json` [src/gateway/channels/whatsapp/README.md:199-201](). |
| **LID Resolution Fail** | Check `gateway-debug.log`. The system attempts to resolve WhatsApp Internal IDs (LIDs) to phone numbers for reliable replies [src/gateway/channels/whatsapp/inbound.ts:182-192](). |

### Full Reset Procedure
If you encounter persistent encryption or connection errors:
1.  Stop the gateway process (Ctrl+C).
2.  Log out of the "Dexter" device in your phone's WhatsApp **Linked Devices** [src/gateway/channels/whatsapp/README.md:212-215]().
3.  Delete local data: `rm -rf .dexter/credentials/whatsapp/default .dexter/gateway.json .dexter/gateway-debug.log` [src/gateway/channels/whatsapp/README.md:219-221]().
4.  Re-run `bun run gateway:login` [src/gateway/channels/whatsapp/README.md:226]().

**Sources:** [src/gateway/channels/whatsapp/README.md:193-235](), [src/gateway/channels/whatsapp/outbound.ts:57-91](), [src/gateway/channels/whatsapp/inbound.ts:182-192]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/types.ts](src/agent/types.ts)

</details>



This document provides a comprehensive overview of Dexter's system architecture, design patterns, and component interactions. It explains how the autonomous financial research agent is structured to support iterative reasoning, tool execution, and multi-interface interaction.

For detailed information on specific subsystems, see:
- High-level component interaction: [System Overview](#3.1)
- Agent execution mechanics: [Agent Execution Flow](#3.2)
- Prompt construction: [Prompt System](#3.3)
- State tracking: [Scratchpad & Memory](#3.4)
- Tool invocation: [Tool Execution Architecture](#3.5)
- Context window management: [Context Management System](#3.6)
- Tool organization: [Tool System Architecture](#3.7)
- Multi-step workflows: [Skills System](#3.8)
- Model integration: [LLM Integration Architecture](#3.9)
- Real-time feedback: [Event System & Observability](#3.10)

## System Layers

Dexter implements a layered architecture that separates concerns between user interaction, agent logic, LLM abstraction, tool execution, and external services. The system is designed around the `Agent` class as the central orchestrator.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Agent Loop" with the specific code entities that implement it.

**Diagram: Agent Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        Thinking["Thinking/Reasoning"]
        Action["Taking Action"]
        Observation["Observing Results"]
        Memory["Long-term Memory"]
    end

    subgraph "Code Entity Space"
        AgentClass["agent.ts<br/>Agent.run()"]
        PromptBuilder["prompts.ts<br/>buildSystemPrompt()"]
        ToolExec["tool-executor.ts<br/>AgentToolExecutor"]
        Scratch["scratchpad.ts<br/>Scratchpad"]
        MemMgr["memory/index.ts<br/>MemoryManager"]
    end

    UserQuery --> AgentClass
    Thinking --> PromptBuilder
    Action --> ToolExec
    Observation --> Scratch
    Memory --> MemMgr

    AgentClass -- "orchestrates" --> ToolExec
    AgentClass -- "manages" --> Scratch
    ToolExec -- "updates" --> Scratch
```
**Sources:** [src/agent/agent.ts:40-123](), [src/agent/tool-executor.ts:17-45](), [src/agent/scratchpad.ts:66-101]()

## Core Components

### Agent Class
The `Agent` class ([src/agent/agent.ts:40-233]()) is the core orchestrator. It manages the lifecycle of a request, from initial prompt construction to the iterative loop of tool calls and reasoning. It handles configuration for models, max iterations, and memory integration.

| Component | Code Identifier | Responsibility |
|-----------|-----------------|----------------|
| **Orchestrator** | `Agent` | Manages the main `while` loop, state transitions, and context overflow retries. |
| **Executor** | `AgentToolExecutor` | Handles concurrent and serial tool execution with approval gates. |
| **State** | `RunContext` | Holds mutable state (tokens, iteration count, scratchpad) for a single execution run. |
| **History** | `InMemoryChatHistory` | Manages multi-turn conversation context for prompt injection. |

**Sources:** [src/agent/agent.ts:52-75](), [src/agent/run-context.ts:1-20](), [src/utils/in-memory-chat-history.ts:1-35]()

### The Agent Iteration Loop
Dexter uses an iterative execution pattern. In each turn, the agent analyzes the current context, decides on tool calls, and processes observations. The loop includes micro-compaction and reasoning stripping to maintain context efficiency.

**Diagram: System Component Interaction**
```mermaid
graph LR
    subgraph "Input"
        CLI["CLI / WhatsApp"]
        History["InMemoryChatHistory"]
    end

    subgraph "Agent Core"
        Agent["Agent.run()"]
        Scratchpad["Scratchpad"]
        Micro["microcompact.ts"]
    end

    subgraph "LLM Layer"
        LLM["llm.ts<br/>callLlmWithMessages"]
        Model["Providers (OpenAI/Anthropic)"]
    end

    subgraph "Tools"
        Registry["Tool Registry"]
        Executor["AgentToolExecutor"]
    end

    CLI --> Agent
    History --> Agent
    Agent --> Micro
    Micro --> LLM
    LLM --> Model
    Model --> Agent
    Agent -- "if tool_calls" --> Executor
    Executor --> Registry
    Executor -- "record" --> Scratchpad
    Scratchpad -- "context" --> Agent
```
**Sources:** [src/agent/agent.ts:149-233](), [src/agent/microcompact.ts:1-15](), [src/agent/tool-executor.ts:17-45]()

## Context and Memory Management

Dexter manages large amounts of financial data by employing a multi-tiered context strategy:

1.  **Micro-compaction**: A per-turn lightweight trimming of old `ToolMessage` content to keep the immediate context window lean ([src/agent/microcompact.ts:1-15]()).
2.  **Full Compaction**: When token limits are approached, an LLM is used to summarize the entire history into a structured summary to prevent context overflow ([src/agent/compact.ts:1-14]()).
3.  **Long-term Memory**: Persistent storage using `MemoryManager` to load session context and past facts from the filesystem ([src/agent/agent.ts:103-110]()).

**Sources:** [src/agent/agent.ts:153-157](), [src/agent/compact.ts:14-15](), [src/utils/tokens.ts:8-10]()

## Tool Execution Architecture

The `AgentToolExecutor` ([src/agent/agent.ts:62-70]()) is responsible for invoking tools. It uses a `concurrencyMap` derived from the tool registry ([src/agent/agent.ts:91-91]()) to distinguish between:
- **Concurrent Tools**: Read-only tools that can run in parallel.
- **Sensitive Tools**: Tools requiring explicit user approval ([src/agent/types.ts:55-59]()).
- **Interactive Tools**: Tools like `ask_user_question` which are restricted to CLI channels ([src/agent/agent.ts:29-30]()).

**Sources:** [src/agent/agent.ts:62-70](), [src/agent/types.ts:30-36](), [src/agent/scratchpad.ts:131-175]()

## Event System

The system is entirely event-driven. The `Agent.run()` method is an `AsyncGenerator` that yields `AgentEvent` objects ([src/agent/agent.ts:128-128]()). This allows the UI to stream states like "thinking", tool starts, and progress updates in real-time.

| Event Type | Code Interface | Description |
|------------|-----------------|-------------|
| `thinking` | `ThinkingEvent` | Emitted when the LLM is generating reasoning ([src/agent/types.ts:94-97]()). |
| `tool_start` | `ToolStartEvent` | Emitted when a tool begins execution ([src/agent/types.ts:102-108]()). |
| `microcompact`| `MicrocompactEvent` | Emitted when per-turn context trimming occurs ([src/agent/types.ts:227-233]()). |
| `stream_progress` | `StreamProgressEvent` | Emitted during LLM streaming to indicate character arrival ([src/agent/types.ts:216-220]()). |
| `done` | `DoneEvent` | Final event containing the answer and usage stats ([src/agent/types.ts:238-248]()). |

**Sources:** [src/agent/agent.ts:156-157](), [src/agent/types.ts:88-250]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/tools/registry.ts](src/tools/registry.ts)
- [src/utils/model.ts](src/utils/model.ts)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of Dexter, mapping its major subsystems and their interactions. It explains how the codebase is organized into layers—user interfaces, agent core, LLM integration, tools, and support systems—and how these layers communicate to perform autonomous financial research.

Dexter is designed as an iterative agent that decomposes complex financial queries into structured research steps, executes tools to gather real-time data, and refines its results through self-reflection.

---

## Architectural Layers

Dexter is organized into five primary architectural layers, each with distinct responsibilities:

| Layer | Purpose | Key Entry Points |
|-------|---------|------------------|
| **User Interfaces** | External interaction points for users | `src/index.tsx`, `src/gateway/index.ts`, `src/evals/run.ts` |
| **Agent Core** | Orchestration and reasoning loop | [src/agent/agent.ts:40-75](), [src/agent/prompts.ts:112-120]() |
| **LLM Integration** | Model abstraction and provider routing | [src/model/llm.ts:153-161](), [src/providers.ts:21-91]() |
| **Tool Ecosystem** | Data acquisition and external actions | [src/tools/registry.ts:47-161](), `src/tools/finance/` |
| **Support Systems** | State management, memory, and persistence | [src/memory/index.ts](), [src/utils/in-memory-chat-history.ts:1-10]() |

**Sources**: [src/agent/agent.ts:1-20](), [src/providers.ts:1-20](), [src/model/llm.ts:1-16]()

---

## System Architecture Diagram

This diagram maps Dexter's layered architecture to concrete code entities. The `Agent` class serves as the central orchestrator.

```mermaid
graph TB
    subgraph "User Interfaces Layer"
        CLI["CLI Application<br/>src/index.tsx"]
        Gateway["WhatsApp Gateway<br/>src/gateway/index.ts"]
        Evals["Evaluation Suite<br/>src/evals/run.ts"]
    end
    
    subgraph "Agent Core Layer"
        Agent["Agent<br/>src/agent/agent.ts<br/>Agent.create(), Agent.run()"]
        Prompts["Prompt System<br/>src/agent/prompts.ts<br/>buildSystemPrompt()"]
        ToolExecutor["Tool Executor<br/>src/agent/tool-executor.ts<br/>AgentToolExecutor"]
        RunContext["RunContext<br/>src/agent/run-context.ts"]
    end
    
    subgraph "LLM Integration Layer"
        LLMRouter["LLM Router<br/>src/model/llm.ts<br/>getChatModel(), callLlmWithMessages()"]
        Providers["Provider Registry<br/>src/providers.ts<br/>PROVIDERS, resolveProvider()"]
        ModelFactories["Model Factories<br/>src/model/llm.ts<br/>MODEL_FACTORIES"]
    end
    
    subgraph "Tool Ecosystem Layer"
        Registry["Tool Registry<br/>src/tools/registry.ts<br/>getToolRegistry()"]
        FinTools["Financial Tools<br/>src/tools/finance/"]
        WebTools["Web Tools<br/>src/tools/search/"]
        Skills["Skills System<br/>src/skills/index.ts"]
    end
    
    subgraph "Support Systems Layer"
        ChatHistory["Chat History<br/>src/utils/in-memory-chat-history.ts"]
        Memory["Memory Manager<br/>src/memory/index.ts"]
    end
    
    CLI --> Agent
    Gateway --> Agent
    Evals --> Agent
    
    Agent --> Prompts
    Agent --> ToolExecutor
    Agent --> LLMRouter
    Agent --> RunContext
    
    ToolExecutor --> Registry
    Registry --> FinTools
    Registry --> WebTools
    Registry --> Skills
    
    LLMRouter --> ModelFactories
    ModelFactories --> Providers
    
    Agent --> Memory
    Agent --> ChatHistory
```

**Architecture Description**: The `Agent` ([src/agent/agent.ts:40]()) coordinates between LLM calls via `callLlmWithMessages` and tool execution via `AgentToolExecutor` ([src/agent/agent.ts:62-70]()). Interfaces like the CLI or WhatsApp Gateway consume the `Agent.run()` async generator to stream events back to the user. The `LLM Integration Layer` utilizes a factory pattern via `MODEL_FACTORIES` ([src/model/llm.ts:68]()) to instantiate specific provider clients.

**Sources**: [src/agent/agent.ts:40-123](), [src/model/llm.ts:153-161](), [src/tools/registry.ts:47-161](), [src/model/llm.ts:68-144]()

---

## Core Component Relationships

The following diagram bridges the "Natural Language Space" (user intent) to the "Code Entity Space" (system implementation).

```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["User Query"]
        SysPrompt["System Instructions"]
        Soul["SOUL.md / RULES.md"]
    end
    
    subgraph "Agent Execution Space"
        AgentClass["class Agent<br/>src/agent/agent.ts"]
        BuildPrompt["buildSystemPrompt()<br/>src/agent/prompts.ts"]
        RunLoop["Agent.run() loop<br/>maxIterations: 10"]
        Microcompact["microcompactMessages()<br/>src/agent/microcompact.ts"]
    end
    
    subgraph "Tool & Action Space"
        Executor["AgentToolExecutor<br/>src/agent/tool-executor.ts"]
        Registry["getToolRegistry()<br/>src/tools/registry.ts"]
        GetFin["get_financials<br/>src/tools/finance/get-financials.ts"]
        MemSearch["memory_search<br/>src/tools/memory/index.ts"]
        Subagent["spawn_subagent<br/>src/tools/subagent/spawn-subagent.ts"]
    end
    
    subgraph "LLM Provider Space"
        CallLLM["callLlmWithMessages()<br/>src/model/llm.ts"]
        ModelFact["MODEL_FACTORIES<br/>src/model/llm.ts"]
        ProvDef["ProviderDef<br/>src/providers.ts"]
    end
    
    Query --> AgentClass
    Soul --> BuildPrompt
    SysPrompt --> BuildPrompt
    BuildPrompt --> AgentClass
    
    AgentClass --> RunLoop
    RunLoop --> Microcompact
    RunLoop --> CallLLM
    RunLoop --> Executor
    
    Executor --> Registry
    Registry --> GetFin
    Registry --> MemSearch
    Registry --> Subagent
    
    CallLLM --> ModelFact
    ModelFact --> ProvDef
```

**Component Relationships**: `Agent.run()` ([src/agent/agent.ts:128]()) manages the iterative cycle. In each turn, it constructs a prompt using `buildSystemPrompt` ([src/agent/agent.ts:112-120]()), calls the LLM, and if tool calls are detected via `hasToolCalls` ([src/agent/agent.ts:6]()), delegates to `AgentToolExecutor`. Before each LLM call, `microcompactMessages` ([src/agent/agent.ts:153]()) is invoked to optimize the context window.

**Sources**: [src/agent/agent.ts:128-150](), [src/model/llm.ts:68-144](), [src/tools/registry.ts:47-83](), [src/providers.ts:21-91]()

---

## Module Structure and Entry Points

### Agent Core Modules

**Agent Orchestrator** ([src/agent/agent.ts]())
- **`Agent.create(config)`**: Factory method that initializes tools, loads `SOUL.md` and `RULES.md`, and sets up memory context ([src/agent/agent.ts:77-123]()).
- **`Agent.run(query)`**: The main execution loop. It handles `microcompactMessages` ([src/agent/agent.ts:153-157]()), strips old reasoning to save tokens via `stripOldThinking` ([src/agent/agent.ts:160]()), and manages the state machine of "thinking" vs "acting".

**Prompt System** ([src/agent/prompts.ts]())
- **`buildSystemPrompt()`**: Composes the primary instructions for the agent, including current date, channel-specific behavior, available skills, and memory context ([src/agent/agent.ts:112-120]()).
- **`loadSoulDocument()` / `loadRulesDocument()`**: Injects user-defined personality and research constraints from the filesystem ([src/agent/agent.ts:98-99]()).

**Tool Executor** ([src/agent/tool-executor.ts]())
- **`AgentToolExecutor`**: Manages the concurrent execution of "safe" tools (e.g., financial data lookups) and sequential execution of "unsafe" tools ([src/agent/agent.ts:62-70]()).

### LLM Integration Modules

**LLM Router** ([src/model/llm.ts]())
- **`getChatModel(modelName)`**: Resolves the correct provider based on name prefixes using `resolveProvider` and instantiates the client via `MODEL_FACTORIES` ([src/model/llm.ts:153-161]()).
- **`MODEL_FACTORIES`**: Registry of functions that instantiate specific provider clients like `ChatAnthropic`, `ChatGoogleGenerativeAI`, or `ChatOpenAI` (used for xAI, Moonshot, DeepSeek, and OpenRouter) ([src/model/llm.ts:68-144]()).

**Provider Registry** ([src/providers.ts]())
- **`PROVIDERS`**: The single source of truth for provider metadata, including `modelPrefix`, `apiKeyEnvVar`, `fastModel` variant, and `contextWindow` size ([src/providers.ts:21-91]()).

### Tool Ecosystem Modules

**Tool Registry** ([src/tools/registry.ts]())
- **`getToolRegistry(model)`**: Centralized list of all tools available to the agent. This includes specialized financial tools (`get_financials`, `read_filings`), system tools (`spawn_subagent`), and utility tools (`web_fetch`, `browser`) ([src/tools/registry.ts:47-161]()).

---

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant CLI["CLI / Gateway"]
    participant Agent["Agent.ts"]
    participant LLM["LLM Router"]
    participant ToolExec["Tool Executor"]
    participant Memory["Memory Manager"]
    
    User->>CLI: "What is AAPL's P/E ratio?"
    CLI->>Agent: Agent.run(query)
    
    Agent->>Memory: loadSessionContext()
    Memory-->>Agent: User preferences/past facts
    
    Agent->>Agent: buildSystemPrompt()
    
    loop Max 10 Iterations
        Agent->>Agent: microcompactMessages()
        Agent->>LLM: streamLlmWithMessages(messages)
        LLM-->>Agent: AIMessage (tool_call: get_financials)
        
        Agent->>ToolExec: executeAll(tool_calls)
        ToolExec-->>Agent: Tool results (JSON)
        
        Agent->>Agent: Update messages array
    end
    
    Agent-->>CLI: DoneEvent (final answer)
    CLI->>User: "AAPL's P/E ratio is 31.2..."
```

**Data Flow Description**: The agent begins by loading context from the `MemoryManager` ([src/agent/agent.ts:104-110]()). During each iteration, it performs `microcompactMessages` to trim old tool results ([src/agent/agent.ts:153-157]()) before calling the LLM via `streamLlmWithMessages` ([src/agent/agent.ts:168]()). If the LLM requests a tool, the `AgentToolExecutor` processes it, handling both concurrent and sequential tools ([src/agent/agent.ts:62-70]()).

**Sources**: [src/agent/agent.ts:128-175](), [src/tools/registry.ts:47-60](), [src/model/llm.ts:153-161]()

---

## Technology Stack

| Component | Technology | Role |
|-----------|------------|------|
| **Runtime** | Bun | Fast JS runtime & package manager |
| **Framework** | LangChain | LLM and Tool abstractions ([src/agent/agent.ts:1-5]()) |
| **LLMs** | Multi-Provider | OpenAI, Anthropic, Google, xAI, DeepSeek, Ollama ([src/providers.ts:21-91]()) |
| **Persistence** | SQLite / Markdown | Memory and scratchpad storage ([src/agent/agent.ts:104-110]()) |
| **UI** | pi-tui | Terminal user interface for CLI |

**Sources**: [src/providers.ts:21-91](), [src/agent/agent.ts:1-10](), [src/model/llm.ts:1-10]()

---

# Page: Agent Execution Flow

# Agent Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/tool-executor.ts](src/agent/tool-executor.ts)
- [src/controllers/agent-runner.ts](src/controllers/agent-runner.ts)
- [src/tools/subagent/types.ts](src/tools/subagent/types.ts)

</details>



## Purpose and Scope

This document provides a detailed walkthrough of the agent's execution flow, from receiving a user query to delivering a final answer. It covers the iterative loop, tool execution coordination, context management (including microcompaction and full compaction), and event streaming architecture.

For information about the `Agent` class API, see [Agent API](). For details on prompt construction, see [Prompt System](). For scratchpad internals, see [Scratchpad & Memory](). For tool execution mechanics, see [Tool Execution Architecture]().

## Execution Overview

The agent execution flow is implemented as an asynchronous generator in the `Agent.run` method [src/agent/agent.ts:128-128](). It yields events for real-time UI updates while managing a complex state machine that alternates between LLM reasoning and tool execution.

The execution flow consists of five key stages:

| Stage | Component | Purpose |
|-------|-----------|---------|
| **Initialization** | `Agent.create()` | Load SOUL, Rules, and Memory context to build the `systemPrompt` [src/agent/agent.ts:77-123]() |
| **Pre-Turn Optimization** | `microcompactMessages()` | Perform lightweight trimming of old tool results before the LLM call [src/agent/agent.ts:153-157]() |
| **Iteration Loop** | `Agent.run()` | Call LLM with streaming, handle context overflows, and decide next action [src/agent/agent.ts:149-251]() |
| **Tool Execution** | `AgentToolExecutor` | Execute tool calls (concurrently where safe), handle approvals, and record to scratchpad [src/agent/tool-executor.ts:69-84]() |
| **Context Management** | `compactContext()` | Threshold-based full LLM summarization of the conversation history [src/agent/agent.ts:214-221]() |

Sources: [src/agent/agent.ts:77-251](), [src/agent/tool-executor.ts:43-84]()

## Main Execution Flow

```mermaid
sequenceDiagram
    participant User as "AgentRunnerController"
    participant Agent as "Agent.run()"
    participant MC as "microcompactMessages()"
    participant Model as "streamLlmWithMessages()"
    participant ToolExecutor as "AgentToolExecutor"
    participant Compact as "compactContext()"
    
    User->>Agent: "run(query, inMemoryHistory)"
    
    loop "Iteration (maxIterations)"
        Agent->>MC: "microcompactMessages(messages)"
        MC-->>Agent: "MicrocompactResult (cleared, tokensSaved)"
        
        Agent->>Model: "streamLlmWithMessages(messages)"
        Model-->>Agent: "AsyncGenerator<AIMessageChunk>"
        
        alt "Has tool calls"
            Agent->>ToolExecutor: "executeAll(response, ctx)"
            loop "For each tool call"
                ToolExecutor->>Agent: "yield ToolEvent (start/progress/end)"
            end
            
            alt "Tokens > AutoCompactThreshold"
                Agent->>Compact: "compactContext(params)"
                Compact-->>Agent: "Summarized Message"
            end
        else "No tool calls"
            Agent->>User: "yield {type: 'done', answer}"
            Note over Agent, User: "Loop terminates"
        end
    end
```

**Execution Flow Diagram**: Illustrates the agent's iterative loop from query initialization through microcompaction, tool execution, and potential full context compaction.

Sources: [src/agent/agent.ts:128-251](), [src/controllers/agent-runner.ts:180-186](), [src/agent/tool-executor.ts:69-84]()

## Initialization Phase

The execution begins with `Agent.create()`, which assembles the agent's personality and knowledge base.

```mermaid
graph TB
    create["Agent.create(config)"]
    loadSoul["loadSoulDocument()"]
    loadRules["loadRulesDocument()"]
    loadMem["MemoryManager.loadSessionContext()"]
    buildPrompt["buildSystemPrompt()"]
    
    create --> loadSoul
    create --> loadRules
    create --> loadMem
    loadSoul --> buildPrompt
    loadRules --> buildPrompt
    loadMem --> buildPrompt
    buildPrompt --> agentInstance["New Agent Instance"]
    
    subgraph "System Prompt Components"
        direction TB
        soul["SOUL.md"]
        rules["RULES.md"]
        mem["User Context"]
        tools["Tool Descriptions"]
    end
    
    buildPrompt -.-> soul
    buildPrompt -.-> rules
    buildPrompt -.-> mem
    buildPrompt -.-> tools
```

**Initialization Flow**: Shows the setup phase where `SOUL.md`, `RULES.md`, and memory context are integrated into the `systemPrompt`.

The initial message array in `run()` consists of the `systemPrompt`, any `historyMessages` from `InMemoryChatHistory`, and the new `HumanMessage` [src/agent/agent.ts:140-145]().

Sources: [src/agent/agent.ts:77-123](), [src/agent/run-context.ts:13-17]()

## Iteration Loop & Context Optimization

Dexter employs a multi-layered context management strategy to handle long-running financial research tasks.

### 1. Microcompaction (Per-Turn)
Before every LLM call, the agent runs `microcompactMessages`. This lightweight process identifies "compactable" tool results and replaces their content with a marker if they exceed count or token thresholds [src/agent/agent.ts:153-157]().

### 2. Reasoning Stripping
To maintain continuity without bloating context, the agent strips old "thinking" tags from `AIMessage` objects, keeping only the last 2 turns of reasoning [src/agent/agent.ts:160-160]().

### 3. Full Compaction (Threshold-Based)
If the total context exceeds the `getAutoCompactThreshold()`, the agent triggers a full compaction [src/agent/agent.ts:214-218]().
- **Mechanism**: Calls a fast LLM to summarize all tool results and analysis progress [src/agent/agent.ts:214-214]().
- **Result**: Replaces intermediate turns with a single summary message to keep the window manageable.

### 4. Context Overflow Handling
If the LLM returns a context overflow error (detected via `isContextOverflowError`), the agent attempts to recover by performing an immediate full compaction or clearing the oldest turns [src/agent/agent.ts:182-205](). It tracks `overflowRetries` (max 2) to prevent infinite loops [src/agent/agent.ts:25-25]().

Sources: [src/agent/agent.ts:153-218](), [src/agent/agent.ts:25-26]()

## Tool Execution & Budgeting

Tool execution is handled by the `AgentToolExecutor`, which manages concurrency and data safety.

### Batching and Concurrency
The executor partitions tool calls into batches [src/agent/tool-executor.ts:73-73]().
- **Concurrent Batch**: Consecutive tools marked as safe for parallel execution (e.g., read-only financial data tools) are run using the `all` utility [src/agent/tool-executor.ts:116-122]().
- **Serial Batch**: Tools requiring sequential execution or user approval (e.g., `write_file`) [src/agent/tool-executor.ts:78-82]().

### Approval and User Input
Tools like `write_file` or `edit_file` trigger an approval flow [src/agent/tool-executor.ts:28-28]().
- **Request**: Calls `requestToolApproval` provided by the controller [src/agent/tool-executor.ts:138-138]().
- **Denial**: If denied, a `tool_denied` event is yielded, and the tool is skipped [src/agent/tool-executor.ts:140-143]().

### Result Storage and Scratchpad
Every tool result is recorded in the `RunContext` scratchpad [src/agent/tool-executor.ts:191-192](). Large results are automatically persisted to disk if they exceed size caps, with a reference stored in the message instead of the full content [src/agent/agent.ts:9-10]().

```mermaid
graph TB
    subgraph "AgentToolExecutor.executeAll"
        partition["partitionToolCalls()"]
        batchExec{"Is Batch Concurrent?"}
        
        subgraph "Parallel Execution"
            all["all(generators, maxConcurrency)"]
        end
        
        subgraph "Serial Execution"
            approval{"Requires Approval?"}
            request["requestToolApproval()"]
            invoke["tool.invoke()"]
        end
        
        partition --> batchExec
        batchExec -->|Yes| all
        batchExec -->|No| approval
        approval -->|Yes| request
        approval -->|No| invoke
        request -->|Approved| invoke
    end
    
    subgraph "Post-Execution"
        record["scratchpad.recordToolCall()"]
        store["scratchpad.addToolResult()"]
        
        invoke --> record
        record --> store
    end
```

**Tool Execution Logic**: Details how the system decides between parallel and serial execution and how it records results to the `RunContext` [src/agent/run-context.ts:16-16]().

Sources: [src/agent/tool-executor.ts:69-200](), [src/agent/agent.ts:9-10]()

## Final Answer and Completion

The loop terminates when the LLM returns a response without tool calls or when `maxIterations` (default 10) is reached [src/agent/agent.ts:24-24](), [src/agent/agent.ts:230-230]().

1. **Memory Flush**: Before finishing, the agent checks `shouldRunMemoryFlush()` and may run `runMemoryFlush()` to persist learned information [src/agent/agent.ts:236-239]().
2. **Done Event**: The agent yields a `DoneEvent` containing the final answer, total iterations, and performance metrics [src/agent/agent.ts:241-250]().
3. **Queue Drain**: The `AgentRunnerController` checks the `MessageQueue` for any asynchronous messages that arrived during execution. If the queue is not empty, it automatically triggers a new query turn with the collected messages [src/controllers/agent-runner.ts:189-193]().

Sources: [src/agent/agent.ts:230-251](), [src/controllers/agent-runner.ts:189-193]()

---

# Page: Prompt System

# Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SOUL.md](SOUL.md)
- [src/agent/prompts.ts](src/agent/prompts.ts)

</details>



The Prompt System implements a multi-stage prompting architecture that guides the agent through its ReAct-style execution loop. It dynamically constructs system prompts based on model capabilities, manages iterative "thinking" turns with micro-compaction, and assembles context for final answer generation.

This document covers prompt generation and structure. For details on how prompts are used during agent execution, see [Agent Execution Flow](3.2). For information on context management and token budgets, see [Context Management System](3.6).

## Three-Stage Prompt Architecture

The prompt system operates in three distinct phases during agent execution, each with different context requirements and objectives:

### Prompt Flow Diagram

```mermaid
graph TB
    subgraph "Phase 1: Initialization"
        ["buildSystemPrompt()"] --> Phase1Prompt["Initial Context"]
        ["User Query + History"] --> Phase1Prompt
    end
    
    subgraph "Phase 2: Iterative Execution"
        direction TB
        LLMCall["LLM Inference"]
        ToolExecution["Tool Execution"]
        Microcompact["microcompactMessages()"]
        StripThinking["stripOldThinking()"]
        NextIteration["Next LLM Call"]
    end
    
    subgraph "Phase 3: Completion"
        Answer["Final Answer Generation"]
    end
    
    Phase1Prompt --> LLMCall
    
    LLMCall --> ToolExecution
    ToolExecution --> Microcompact
    Microcompact --> StripThinking
    StripThinking --> NextIteration
    NextIteration --> LLMCall
    
    LLMCall -- "No Tool Calls" --> Answer
```

**Sources:** [src/agent/agent.ts:105-175](), [src/agent/prompts.ts:206-253]()

## System Prompt

The system prompt is generated once per agent instance and defines the agent's role, available tools, behavior guidelines, and response formatting rules.

### System Prompt Components

| Component | Function | Purpose |
|-----------|----------|---------|
| **Identity** | `getCurrentDate()` | Establishes "Dexter" identity and temporal context [src/agent/prompts.ts:19-27]() |
| **SOUL.md** | `loadSoulDocument()` | Injects core personality and philosophical guidelines (Buffett/Munger influence) [src/agent/prompts.ts:32-48](), [SOUL.md:1-84]() |
| **Tools** | `buildCompactToolDescriptions()` | Lists available tools with usage guidelines [src/agent/prompts.ts:1-1]() |
| **Skills** | `buildSkillsSection()` | Injects specialized multi-step workflow metadata [src/agent/prompts.ts:67-86]() |
| **Memory** | `buildMemorySection()` | Instructions for `memory_search` and user context [src/agent/prompts.ts:88-119]() |
| **Rules** | `loadRulesDocument()` | User-defined research rules from `.dexter/RULES.md` [src/agent/prompts.ts:54-61]() |
| **Channel** | `getChannelProfile()` | Formats output for specific surfaces (CLI, WhatsApp) [src/agent/prompts.ts:6-6]() |

### System Prompt Generation

```mermaid
graph LR
    subgraph "Prompt Construction [src/agent/prompts.ts]"
        BP["buildSystemPrompt()"]
        SS["buildSkillsSection()"]
        MS["buildMemorySection()"]
    end

    subgraph "External Files"
        SOUL["SOUL.md"]
        RULES["RULES.md"]
    end

    subgraph "Code Entities"
        TR["buildCompactToolDescriptions()"]
        CP["getChannelProfile()"]
    end

    SOUL -- "loadSoulDocument()" --> BP
    RULES -- "loadRulesDocument()" --> BP
    SS --> BP
    MS --> BP
    TR --> BP
    CP --> BP
    
    BP --> SM["SystemMessage"]
```

**Sources:** [src/agent/prompts.ts:206-253](), [src/agent/agent.ts:90-98]()

The system prompt is built in `buildSystemPrompt()` [src/agent/prompts.ts:206-253]() and includes:

1. **Dynamic Date**: Formatted via `getCurrentDate()` [src/agent/prompts.ts:19-27]().
2. **Channel-Specific Formatting**: Injects profiles like `CLI` or `WhatsApp` to control verbosity and table rendering [src/agent/prompts.ts:223-231]().
3. **Skill Usage Policy**: Mandates that relevant skills must be invoked immediately as the first action [src/agent/prompts.ts:80-85]().
4. **Memory Integration**: Directs the agent to check `memory_search` before giving personalized financial advice to recall user goals and risk tolerance [src/agent/prompts.ts:105-108]().

## Iteration Prompts (The Agent Loop)

Unlike static prompting systems, Dexter manages the prompt state iteratively. Each turn in the loop modifies the message array to maintain reasoning continuity while preventing context bloat.

### Micro-compaction and Reasoning Trimming

To keep the context window efficient during long research tasks:
1. **Micro-compaction**: `microcompactMessages()` is called every turn to strip large `ToolMessage` content if the context grows too large [src/agent/agent.ts:130-134]().
2. **Reasoning Stripping**: `stripOldThinking()` removes the `<thought>` blocks from older `AIMessage` entities, keeping only the last 2 rounds for immediate continuity [src/agent/agent.ts:137]().

**Sources:** [src/agent/agent.ts:126-137]()

### Tool Usage Status

The agent tracks its own progress through the `Scratchpad`. If tools approach limits, warnings are injected into the flow via `formatToolUsageForPrompt()` [src/agent/agent.ts:210-213]().

## Specialized Tool & Skill Prompts

The system prompt includes detailed documentation for complex tools to ensure the LLM understands high-stakes workflows.

### Browser & Web Fetch Guidance
The prompt system explicitly distinguishes between `web_fetch` (for reading) and `browser` (for interacting).
- **web_fetch**: "DEFAULT tool for reading web pages... faster and simpler than browser" [src/agent/prompts.ts:241-245]().
- **browser**: "Use browser only for interactive tasks requiring JavaScript" [src/agent/prompts.ts:241-245]().

### Skill Workflows (SKILL.md)
Skills like `dcf-valuation` inject structured Markdown workflows into the system prompt. This provides a "Workflow Checklist" that the agent is instructed to follow for specialized financial tasks [src/agent/prompts.ts:67-86]().

**Sources:** [src/agent/prompts.ts:67-86](), [src/skills/index.js:1-5]()

## Context Management in Prompts

When the prompt exceeds the model's limits, the system triggers `compactContext()`.

### Context Compaction Prompt
When full compaction is required, a specialized prompt is used to summarize the conversation history.
1. **Target**: Summarize tool results and findings.
2. **Preservation**: Ensure specific tickers, prices, and dates are kept.
3. **Replacement**: The summarized text replaces the bulky original message history [src/agent/agent.ts:201-207]().

**Sources:** [src/agent/agent.ts:201-207]()

## Prompt Helper Functions

| Function | Description | Source |
|----------|-------------|--------|
| `buildGroupSection` | Adds WhatsApp group context (members, group name) | [src/agent/prompts.ts:180-203]() |
| `buildMemorySection` | Injects user-specific knowledge and memory search rules | [src/agent/prompts.ts:88-119]() |
| `loadSoulDocument` | Loads `SOUL.md` to define agent personality | [src/agent/prompts.ts:32-48]() |
| `getCurrentDate` | Returns formatted date for temporal grounding | [src/agent/prompts.ts:19-27]() |

**Sources:** [src/agent/prompts.ts:1-253]()

---

# Page: Scratchpad & Memory

# Scratchpad & Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/scratchpad.ts](src/agent/scratchpad.ts)
- [src/memory/chunker.ts](src/memory/chunker.ts)
- [src/memory/database.ts](src/memory/database.ts)
- [src/memory/embeddings.ts](src/memory/embeddings.ts)
- [src/memory/flush.ts](src/memory/flush.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/memory/indexer.ts](src/memory/indexer.ts)
- [src/memory/search.ts](src/memory/search.ts)
- [src/memory/store.ts](src/memory/store.ts)
- [src/memory/types.ts](src/memory/types.ts)
- [src/tools/memory/memory-search.ts](src/tools/memory/memory-search.ts)
- [src/utils/index.ts](src/utils/index.ts)

</details>



The Scratchpad is the agent's working memory system that serves as the single source of truth for all work performed during a query execution. It provides append-only JSONL persistence, tool usage tracking with soft limits, and manages execution state across iterations.

The Long-Term Memory system provides persistent context across sessions, using a hybrid search (vector + keyword) over `MEMORY.md`, daily logs, and past conversation transcripts.

---

## Core Architecture: Scratchpad

The `Scratchpad` class acts as a persistent journal of agent work, recording every tool call, thinking step, and result. It maintains both in-memory state for fast access and disk-based JSONL logs for debugging and observability [src/agent/scratchpad.ts:56-65]().

**Scratchpad Integration in Agent Execution**

```mermaid
graph TB
    Query["User Query"]
    Agent["Agent class<br/>(src/agent/agent.ts)"]
    Scratchpad["Scratchpad Instance<br/>(src/agent/scratchpad.ts)"]
    JSONL[".dexter/scratchpad/<br/>timestamp_hash.jsonl"]
    
    IterLoop["Iteration Loop"]
    ToolExec["AgentToolExecutor<br/>(src/agent/executor.ts)"]
    
    FinalAnswer["Final Answer Generation"]
    
    Query --> Agent
    Agent --> Scratchpad
    Scratchpad --> JSONL
    
    Agent --> IterLoop
    IterLoop --> ToolExec
    ToolExec --> Scratchpad
    
    Scratchpad -->|"getToolUsageStatus()"| IterLoop
    
    IterLoop -->|"Done with tools"| FinalAnswer
    
    Scratchpad -.->|"append-only writes"| JSONL
```

**Sources:** [src/agent/scratchpad.ts:66-101](), [src/agent/scratchpad.ts:108-120](), [src/agent/index.ts:1-3]()

---

## JSONL Persistence Format

The Scratchpad persists all work to disk in `.dexter/scratchpad/` using JSONL (JSON Lines) format. Files are named with a timestamp and a 12-character MD5 hash of the query: `YYYY-MM-DD-HHMMSS_hash.jsonl` [src/agent/scratchpad.ts:87-97]().

**Entry Types** [src/agent/scratchpad.ts:15-24]()

| Entry Type | Purpose | Key Fields |
|------------|---------|------------|
| `init` | Query initialization | `content` (query text) |
| `thinking` | Agent reasoning | `content` (thought text) |
| `tool_result` | Tool execution result | `toolName`, `args`, `result` |

The `result` field is parsed as an object when possible for cleaner JSONL output via `parseResultSafely` [src/agent/scratchpad.ts:108-119]().

**Sources:** [src/agent/scratchpad.ts:15-24](), [src/agent/scratchpad.ts:87-101](), [src/agent/scratchpad.ts:108-120]()

---

## Tool Tracking and Usage Limits

The `Scratchpad` implements a soft limit system to guide the LLM and prevent retry loops [src/agent/scratchpad.ts:62-65]().

**Tool Limit Configuration** [src/agent/scratchpad.ts:29-34]()
- `maxCallsPerTool`: Default is 3 [src/agent/scratchpad.ts:51]().
- `similarityThreshold`: Default is 0.7 [src/agent/scratchpad.ts:52]().

**Limit Check Flow** [src/agent/scratchpad.ts:131-175]()
1. **Call Count:** If `currentCount >= maxCalls`, it returns a warning suggesting the agent try a different tool or acknowledge data gaps [src/agent/scratchpad.ts:136-143]().
2. **Query Similarity:** `findSimilarQuery` uses word-based similarity to detect if the agent is repeating the same search [src/agent/scratchpad.ts:147-163]().
3. **Approaching Limit:** Warns when only 1 call remains [src/agent/scratchpad.ts:166-171]().

**Sources:** [src/agent/scratchpad.ts:29-34](), [src/agent/scratchpad.ts:50-53](), [src/agent/scratchpad.ts:131-175]()

---

## Long-Term Memory System

The `MemoryManager` handles persistent storage and retrieval across agent sessions [src/memory/index.ts:55-72](). It manages several types of data:
- `MEMORY.md`: Durable long-term facts [src/memory/store.ts:8]().
- Daily logs: Date-stamped markdown files [src/memory/store.ts:9]().
- Session Transcripts: Past conversation history indexed from `chat_history.json` [src/memory/indexer.ts:9]().

### Hybrid Search Architecture

Memory retrieval uses a weighted hybrid search combining vector (semantic) and keyword (FTS5) results via `hybridSearch` [src/memory/search.ts:31-62]().

**Memory Search Data Flow**

```mermaid
graph TD
    Query["User Query"]
    Embed["embedSingleQuery()<br/>(src/memory/embeddings.ts)"]
    DB["MemoryDatabase (SQLite)<br/>(src/memory/database.ts)"]
    
    Vector["searchVector()<br/>Cosine Similarity"]
    Keyword["searchKeyword()<br/>SQLite FTS5"]
    
    Merge["Weighted Merge<br/>(vectorWeight: 0.7, textWeight: 0.3)"]
    Decay["applyTemporalDecay()<br/>(src/memory/temporal-decay.ts)"]
    MMR["applyMMRToHybridResults()<br/>(src/memory/mmr.ts)"]
    
    Results["MemorySearchResult[]"]
    
    Query --> Embed
    Embed --> Vector
    Query --> Keyword
    
    Vector --> Merge
    Keyword --> Merge
    
    Merge --> Decay
    Decay --> MMR
    MMR --> Results
    
    Results -.->|"Used by"| Tool["memory_search tool<br/>(src/tools/memory/memory-search.ts)"]
```

**Sources:** [src/memory/search.ts:31-62](), [src/memory/search.ts:128-144](), [src/memory/index.ts:18-33](), [src/tools/memory/memory-search.ts:26-46]()

### Memory Components

| Class | Responsibility |
|-------|----------------|
| `MemoryManager` | Singleton orchestrator for initialization, sync, and search [src/memory/index.ts:55-130](). |
| `MemoryStore` | Filesystem operations for markdown files and chat history [src/memory/store.ts:19-32](). |
| `MemoryDatabase` | SQLite-backed storage for chunks, embeddings, and FTS5 index [src/memory/database.ts:116-126](). |
| `MemoryIndexer` | Watches files and syncs content into the database using `chunkMemoryText` [src/memory/indexer.ts:11-59](). |

**Sources:** [src/memory/index.ts:55-130](), [src/memory/store.ts:19-32](), [src/memory/database.ts:116-126](), [src/memory/indexer.ts:11-59]()

---

## Memory Flush & Compaction

To maintain relevant context without exceeding LLM limits, Dexter performs "Memory Flushes" during context compaction.

1. **Flush Trigger:** `shouldRunMemoryFlush` checks if estimated tokens exceed a threshold [src/memory/flush.ts:27-37]().
2. **Summarization:** `runMemoryFlush` uses an LLM to extract durable facts, financial goals, and risk tolerance from current tool results [src/memory/flush.ts:39-60]().
3. **Persistence:** Extracted facts are appended to the daily memory log via `appendDailyMemory` [src/memory/index.ts:178-182]().

**Sources:** [src/memory/flush.ts:7-25](), [src/memory/flush.ts:27-37](), [src/memory/flush.ts:39-70](), [src/memory/index.ts:178-182]()

---

## Chat History Management

Multi-turn conversations are managed by two history classes:

- **`InMemoryChatHistory`**: Stores current session turns. It manages token limits and provides basic history retrieval [src/utils/index.ts:8]().
- **`LongTermChatHistory`**: Persists conversation data to `chat_history.json` for later indexing by the memory system [src/utils/index.ts:12]().

**Sources:** [src/utils/index.ts:8-13](), [src/memory/indexer.ts:152-157](), [src/memory/store.ts:26-28]()

---

# Page: Tool Execution Architecture

# Tool Execution Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/compact.ts](src/agent/compact.ts)
- [src/agent/microcompact.ts](src/agent/microcompact.ts)
- [src/agent/run-context.ts](src/agent/run-context.ts)
- [src/agent/tool-executor.ts](src/agent/tool-executor.ts)
- [src/controllers/agent-runner.ts](src/controllers/agent-runner.ts)
- [src/tools/subagent/types.ts](src/tools/subagent/types.ts)
- [src/utils/tool-result-budget.ts](src/utils/tool-result-budget.ts)
- [src/utils/tool-result-storage.ts](src/utils/tool-result-storage.ts)

</details>



## Purpose and Scope

This page details how tools are invoked, approved, and how their results are processed and stored within Dexter's agent execution loop. It covers the implementation of the `AgentToolExecutor`, concurrency management, safety gates for sensitive operations, and result persistence strategies for large data.

For the high-level tool system architecture including routers and specialized tools, see [Tool System Architecture](3.7). For specific tool implementations, see [Tools & Skills](5).

---

## Tool Discovery and Registration

The agent discovers available tools at initialization through the **Tool Registry** system, which conditionally includes tools based on environment configuration and model capabilities.

### Registry Structure

The `Agent` class initializes its toolset during the static `Agent.create` method [[src/agent/agent.ts:77-77]()]. It retrieves tools via `getTools(model)` [[src/agent/agent.ts:79-79]()] and maps them into a `toolMap` for quick lookup by name [[src/agent/agent.ts:61-61]()].

- **CLI-Only Tools**: Tools like `ask_user_question` are filtered out if the agent is running on non-CLI channels (e.g., WhatsApp) [[src/agent/agent.ts:29-29](), [src/agent/agent.ts:85-88]()].
- **Concurrency Mapping**: A `concurrencyMap` is generated to identify which tools can be safely executed in parallel (typically read-only financial data tools) [[src/agent/agent.ts:91-91]()].

### Tool Registry Flow

```mermaid
graph TD
    AgentCreate["Agent.create()"] --> GetTools["getTools(model)"]
    GetTools --> Registry["Registry.ts"]
    Registry --> ToolList["StructuredToolInterface[]"]
    
    AgentCreate --> FilterCLI{"isCli?"}
    FilterCLI -->|"No"| DropCLI["Filter out ask_user_question"]
    FilterCLI -->|"Yes"| KeepAll["Keep all tools"]
    
    AgentCreate --> Concurrency["getToolConcurrencyMap(model)"]
    
    KeepAll --> ExecutorInit["new AgentToolExecutor()"]
    DropCLI --> ExecutorInit
    Concurrency --> ExecutorInit
```

**Sources:** [src/agent/agent.ts:77-91](), [src/tools/registry.ts:42-178]()

---

## Tool Execution Architecture

The `AgentToolExecutor` is the core class responsible for managing tool lifecycles, handling approvals, and managing concurrency [[src/agent/tool-executor.ts:43-43]()].

### Batching and Concurrency

The executor partitions `tool_calls` from an `AIMessage` into `ToolCallBatch` objects based on their concurrency safety [[src/agent/tool-executor.ts:69-73]()].

- **Concurrent Batches**: Consecutive tools marked as `concurrencySafe` in the `concurrencyMap` are batched and executed in parallel using `executeBatchConcurrently` [[src/agent/tool-executor.ts:76-77](), [src/agent/tool-executor.ts:116-122]()]. This uses the `all` utility to manage parallel promises up to `maxConcurrency` (default 10) [[src/agent/tool-executor.ts:29-29](), [src/agent/tool-executor.ts:121-121]()].
- **Serial Execution**: Non-concurrent tools or batches containing single calls are executed serially via `executeSingleWithId` [[src/agent/tool-executor.ts:79-81]()].
- **Skill Deduplication**: The partitioner skips `skill` tool calls if the `Scratchpad` indicates the skill has already been executed in the current context [[src/agent/tool-executor.ts:95-98]()].

### Approval Workflow

Certain sensitive tools require explicit user approval before execution to prevent unauthorized side effects.

1. **Check Requirement**: Tools like `write_file` and `edit_file` are hardcoded as requiring approval [[src/agent/tool-executor.ts:28-28]()].
2. **Approval Request**: If a tool requires approval and hasn't been session-approved, the executor calls the `requestToolApproval` callback [[src/agent/tool-executor.ts:137-138]()].
3. **Decision Handling**: 
    - `allow-session`: Adds the tool to `sessionApprovedTools` to bypass future prompts [[src/agent/tool-executor.ts:144-148]()].
    - `deny`: Emits a `tool_denied` event and halts execution for that specific call [[src/agent/tool-executor.ts:140-142]()].

### Execution Logic and Progress

When executing a tool, the `AgentToolExecutor` performs the following:
1. **Limit Check**: Queries `ctx.scratchpad.canCallTool()` to warn if tool usage limits are being approached [[src/agent/tool-executor.ts:152-155]()].
2. **Progress Channel**: Uses `createProgressChannel()` to stream intermediate status updates from the tool back to the agent loop [[src/agent/tool-executor.ts:167-183]()].
3. **Scratchpad Recording**: After execution, the result and call metadata are stored in the `Scratchpad` via `recordToolCall` and `addToolResult` [[src/agent/tool-executor.ts:191-192]()].

**Sources:** [src/agent/tool-executor.ts:43-200](), [src/agent/agent.ts:62-70]()

---

## Result Processing and Budgeting

To prevent context window overflow and maintain performance, tool results are processed through several layers of trimming and persistence before being added to the message history.

### Tool Result Pipeline

```mermaid
graph TD
    RawResult["Raw Tool Result"] --> SizeCap{"exceedsSizeCap()?<br/>(>50KB)"}
    SizeCap -->|"Yes"| Persist["persistLargeResult()"]
    SizeCap -->|"No"| Budget{"enforceResultBudget()?<br/>(Total Turn > 200KB)"}
    
    Persist --> Disk[".dexter/tool-results/"]
    Disk --> Preview["Create 2KB Preview + Path"]
    
    Budget -->|"Exceeded"| Sort["Sort results by size"]
    Sort --> Persist
    
    Preview --> Scratchpad["Scratchpad.addToolResult()"]
    Budget -->|"Under"| Scratchpad
```

### Persistence and Budgeting
1. **Individual Size Cap**: Results exceeding 50,000 characters are persisted to disk [[src/utils/tool-result-storage.ts:13-13]()]. The agent receives a `ToolMessage` containing a small preview and the file path [[src/utils/tool-result-storage.ts:16-16](), [src/utils/tool-result-storage.ts:49-49]()].
2. **Turn Budgeting**: The `enforceResultBudget` utility ensures the total payload of tool results in a single iteration does not exceed 200,000 characters [[src/utils/tool-result-budget.ts:13-13]()]. If exceeded, the largest results are offloaded to disk until the budget is met [[src/utils/tool-result-budget.ts:37-48]()].

### Microcompaction and Trimming
As the conversation progresses, Dexter employs `microcompactMessages` to trim older tool results without calling an LLM [[src/agent/microcompact.ts:51-51]()].
- **Triggers**: Fired when more than 8 compactable `ToolMessage` objects exist or when total content exceeds 80,000 estimated tokens [[src/agent/microcompact.ts:17-23]()].
- **Action**: Replaces content of older read-only tool results with `[Old tool result content cleared]` while keeping the most recent 4 results intact [[src/agent/microcompact.ts:14-20](), [src/agent/microcompact.ts:84-86]()].

**Sources:** [src/utils/tool-result-storage.ts:1-58](), [src/utils/tool-result-budget.ts:1-67](), [src/agent/microcompact.ts:1-114]()

---

## Delegation via Subagents

The architecture supports a specialized `spawn_subagent` tool which allows the primary agent to delegate tasks to isolated worker loops [[src/tools/subagent/types.ts:4-8]()].

- **Isolation**: Subagents run with a `systemPromptOverride`, a restricted `toolAllowlist`, and their own iteration budget [[src/tools/subagent/types.ts:12-21]()].
- **Types**: Predefined configurations exist for `research` (web/filings focused) and `analysis` (quantitative/financials focused) [[src/tools/subagent/types.ts:62-74]()].
- **Recursive Prevention**: Subagents are explicitly denied access to the `spawn_subagent` and `ask_user_question` tools to prevent deep nesting and interactive deadlocks [[src/tools/subagent/types.ts:27-27]()].

**Sources:** [src/tools/subagent/types.ts:1-85](), [src/agent/agent.ts:94-96]()

---

## Tool Execution Events

The `AgentToolExecutor` emits events that are consumed by the `AgentRunnerController` and ultimately the UI.

| Event Type | Source | Description |
| :--- | :--- | :--- |
| `tool_approval` | `AgentToolExecutor` | Requests user permission for sensitive operations [[src/agent/tool-executor.ts:139-139]()] |
| `tool_denied` | `AgentToolExecutor` | Emitted when a user rejects a tool call [[src/agent/tool-executor.ts:141-141]()] |
| `tool_start` | `AgentToolExecutor` | Signals the beginning of tool execution [[src/agent/tool-executor.ts:157-157]()] |
| `tool_progress` | `AgentToolExecutor` | Streams status messages from within a tool [[src/agent/tool-executor.ts:182-182]()] |
| `tool_end` | `AgentToolExecutor` | Successful execution with result and duration [[src/agent/tool-executor.ts:189-189]()] |
| `tool_error` | `AgentToolExecutor` | Caught exception during tool invocation [[src/agent/tool-executor.ts:195-195]()] |
| `tool_limit` | `AgentToolExecutor` | Warning when tool calls approach scratchpad limits [[src/agent/tool-executor.ts:154-154]()] |

**Sources:** [src/agent/tool-executor.ts:19-26](), [src/controllers/agent-runner.ts:181-186]()

---

# Page: Context Management System

# Context Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/compact.ts](src/agent/compact.ts)
- [src/agent/microcompact.ts](src/agent/microcompact.ts)
- [src/agent/run-context.ts](src/agent/run-context.ts)
- [src/agent/token-counter.ts](src/agent/token-counter.ts)
- [src/utils/in-memory-chat-history.ts](src/utils/in-memory-chat-history.ts)
- [src/utils/tokens.ts](src/utils/tokens.ts)
- [src/utils/tool-result-budget.ts](src/utils/tool-result-budget.ts)
- [src/utils/tool-result-storage.ts](src/utils/tool-result-storage.ts)

</details>



The Context Management System controls how Dexter handles the LLM context window during multi-iteration agent execution. It implements a multi-layered approach including **microcompaction** for per-turn trimming, **LLM-driven full compaction** for context overflows, and **disk-based persistence** for extremely large tool results.

For information about how tool results are stored and tracked, see [Scratchpad & Memory](3.4). For details on the agent execution loop where context management occurs, see [Agent Execution Flow](3.2).

## Purpose and Scope

Financial research tasks often involve fetching high-volume data (SEC filings, market history, web crawls) that can exceed standard context windows (128k–200k tokens) within a few iterations. 

This system:
- **Estimates token usage** to predict context overflows [src/utils/tokens.ts:18-20]().
- **Microcompacts** context by clearing old, read-only tool results [src/agent/microcompact.ts:1-9]().
- **Summarizes context** using a "fast" LLM when thresholds are hit (Full Compaction) [src/agent/compact.ts:1-8]().
- **Offloads large results** to disk, replacing them with searchable previews [src/utils/tool-result-storage.ts:1-7]().
- **Enforces per-turn budgets** to prevent a single tool call from crashing the session [src/utils/tool-result-budget.ts:1-7]().

## Token Estimation

Dexter uses character-based heuristics and model-aware thresholds to manage context. The `Agent` uses the `RunContext` to track `lastApiInputTokens`, which provides the most accurate context size reported directly by the LLM provider [src/agent/run-context.ts:13-20]().

```typescript
// src/utils/tokens.ts
export function estimateTokens(text: string): number {
  return Math.ceil(text.length / 3.5);
}
```

**Key characteristics:**
- **3.5 chars/token**: A conservative ratio that accounts for the density of JSON data [src/utils/tokens.ts:13-20]().
- **Effective Window**: Calculated as the model's native context window minus a 20k token reservation for summary generation (`MAX_OUTPUT_TOKENS_FOR_SUMMARY`) [src/utils/tokens.ts:39-43]().
- **Auto-Compact Threshold**: Triggers compaction when the estimated context reaches `Effective Window - 13,000` tokens (`AUTOCOMPACT_BUFFER_TOKENS`) [src/utils/tokens.ts:45-52]().

**Sources:** [src/utils/tokens.ts:1-52](), [src/agent/run-context.ts:13-20]()

## Multi-Layered Context Strategy

Dexter employs three distinct strategies to maintain a manageable context window:

### 1. Large Result Persistence (Offloading)
If a single tool result exceeds `MAX_TOOL_RESULT_CHARS` (50,000 chars), it is saved to `.dexter/tool-results/` via `persistLargeResult` [src/utils/tool-result-storage.ts:12-27](). The model receives a replacement message built by `buildPersistedContent` containing a preview and a file path [src/utils/tool-result-storage.ts:40-50]().

### 2. Microcompaction (Lightweight Trimming)
Per-turn trimming that replaces old `ToolMessage` content with a marker: `[Old tool result content cleared]` (`MC_CLEARED_MESSAGE`) [src/agent/microcompact.ts:14]().

- **Trigger**: Fired when more than 8 (`COUNT_TRIGGER_THRESHOLD`) compactable tool results exist or total tool content exceeds 80,000 tokens (`TOKEN_TRIGGER_THRESHOLD`) [src/agent/microcompact.ts:17-23]().
- **Retention**: Always keeps the 4 most recent results (`COUNT_KEEP_RECENT`) [src/agent/microcompact.ts:20]().
- **Scope**: Only targets read-only tools defined in `COMPACTABLE_TOOLS`, such as `get_financials`, `web_search`, `read_filings`, and `browser` [src/agent/microcompact.ts:25-30]().

### 3. Full Compaction (LLM Summarization)
When microcompaction is insufficient and the threshold is hit, Dexter triggers a full compaction.

- **Process**: A "fast" LLM is called to summarize the entire session into a structured format using `compactContext` [src/agent/compact.ts:168-175]().
- **Output**: A summary covering original intent, key concepts, numerical data retrieved, and pending needs [src/agent/compact.ts:45-60]().
- **Formatting**: The raw LLM response is cleaned by `formatCompactSummary`, which strips the `<analysis>` scratchpad used by the LLM to think [src/agent/compact.ts:129-149]().
- **State Management**: The system tracks failures to prevent infinite loops, stopping after `MAX_CONSECUTIVE_COMPACTION_FAILURES` [src/agent/compact.ts:19]().

**Sources:** [src/agent/microcompact.ts:1-114](), [src/agent/compact.ts:1-160](), [src/utils/tool-result-storage.ts:1-60]()

## Context Management Lifecycle

The following diagram illustrates the data flow between the Agent, Scratchpad, and Compaction modules.

### Context Flow and Compaction Logic

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant MC as "microcompact.ts"
    participant C as "compact.ts"
    participant S as "Scratchpad"
    participant LLM as "LLM Provider"
    
    Agent->>S: "addToolResult(name, args, result)"
    Agent->>MC: "microcompactMessages(messages)"
    MC-->>Agent: "MicrocompactResult (cleared indices)"
    
    Note over Agent: "Check getAutoCompactThreshold(model)"
    alt "Tokens > Threshold"
        Agent->>C: "compactContext(params)"
        C->>LLM: "callLlm(compactionPrompt)"
        LLM-->>C: "<analysis>...<summary>..."
        C-->>Agent: "formattedSummary"
        Agent->>Agent: "Prepend summary via buildCompactSummaryMessage"
    end
    
    Agent->>LLM: "streamLlmWithMessages(messages)"
```

**Key Points:**
- **Budgeting**: `enforceResultBudget` ensures total characters across all results in a single turn do not exceed 200,000 (`MAX_TURN_RESULT_CHARS`) [src/utils/tool-result-budget.ts:12-21]().
- **Token Tracking**: The `TokenCounter` class accumulates `inputTokens`, `outputTokens`, and `totalTokens` across all calls in a run [src/agent/token-counter.ts:6-17]().

**Sources:** [src/agent/compact.ts:168-180](), [src/utils/tool-result-budget.ts:12-25](), [src/agent/microcompact.ts:51-114](), [src/agent/token-counter.ts:6-33]()

## Code Entity Reference

The following table maps context management concepts to their implementation in the codebase:

| Component | Code Entity | Role |
|:---|:---|:---|
| **Thresholds** | `getAutoCompactThreshold` | Calculates when to trigger LLM summarization [src/utils/tokens.ts:50]() |
| **Microcompactor** | `microcompactMessages` | Trims `ToolMessage` content without LLM calls [src/agent/microcompact.ts:51]() |
| **Summarizer** | `compactContext` | Orchestrates the LLM call to summarize tool history [src/agent/compact.ts:168]() |
| **Disk Storage** | `persistLargeResult` | Saves oversized results to the `.dexter/tool-results` dir [src/utils/tool-result-storage.ts:23]() |
| **Budgeting** | `enforceResultBudget` | Caps total turn content to 200k characters [src/utils/tool-result-budget.ts:21]() |
| **State Tracking** | `RunContext` | Holds `lastApiInputTokens` and `iteration` count [src/agent/run-context.ts:7-20]() |
| **Token Tracking** | `TokenCounter` | Tracks aggregate usage across multiple iterations [src/agent/token-counter.ts:6]() |

## Multi-Turn History Management

Beyond the immediate agent loop, Dexter manages long-running conversation context via `InMemoryChatHistory`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQ["User Query"]
        AgentA["Agent Answer"]
        Summary["1-2 Sentence Summary"]
    end
    
    subgraph "Code Entity Space"
        IMCH["InMemoryChatHistory"]
        Message["Message Interface"]
        GS["generateSummary()"]
        GRT["getRecentTurnsAsMessages()"]
    end
    
    UserQ --> Message
    AgentA --> GS
    GS --> Summary
    Summary --> Message
    Message -- "Stored in messages array" --> IMCH
    IMCH -- "Requested by Agent" --> GRT
    GRT -- "Full Answer (Recent)" --> IMCH
    GRT -- "Summary (Old)" --> IMCH
```

**Implementation Details:**
- **Turn Capping**: `InMemoryChatHistory` limits history to 10 turns by default (`DEFAULT_HISTORY_LIMIT`) [src/utils/in-memory-chat-history.ts:4, 32]().
- **Hybrid Context**: The 3 most recent turns (`FULL_ANSWER_TURNS`) include full answers; older turns are replaced with LLM-generated summaries to save tokens [src/utils/in-memory-chat-history.ts:5, 102-122]().
- **Summary Generation**: A dedicated `MESSAGE_SUMMARY_SYSTEM_PROMPT` is used by `generateSummary` to generate 1-2 sentence previews of past turns [src/utils/in-memory-chat-history.ts:18-21, 47-64]().
- **History Pruning**: `pruneLastTurn` allows the system to remove specific turns (like heartbeat checks) that don't add conversational value [src/utils/in-memory-chat-history.ts:135-139]().

**Sources:** [src/utils/in-memory-chat-history.ts:1-147]()

---

# Page: Tool System Architecture

# Tool System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/index.ts](src/tools/finance/index.ts)
- [src/tools/index.ts](src/tools/index.ts)
- [src/tools/registry.ts](src/tools/registry.ts)

</details>



## Purpose and Scope

This document describes Dexter's tool architecture that organizes capabilities into a hierarchical system: a central registry for discovery and description, intelligent routers (meta-tools) that interpret natural language queries, and specialized atomic tools that perform specific operations. This architecture enables the agent to access dozens of capabilities through a simple, LLM-friendly interface.

For implementation details of individual tools, see [Market Data & News Tools](#5.4). For how tools are executed during agent runtime, see [Tool Execution Architecture](#3.5). For guidance on creating new tools, see [Creating New Tools](#5.11).

---

## Tool System Overview

Dexter's tool system is organized into a registry-driven structure where tools are conditionally loaded based on environment configuration and categorized by their functional domain.

### Architecture Diagram: Natural Language to Code Entity Space

This diagram illustrates how a user's natural language request flows through the system's code entities to execute specific tools.

```mermaid
graph TB
    subgraph Interface["User Interface"]
        Input["User Query"]
    end

    subgraph RegistryLayer["Registry & Discovery (src/tools/registry.ts)"]
        Registry["getToolRegistry()"]
        ToolList["RegisteredTool[]"]
    end

    subgraph ToolEntities["Tool Code Entities"]
        direction TB
        subgraph MetaTools["Meta-Tools (Routers)"]
            FinSearch["get_financials<br/>createGetFinancials()"]
            FinMarket["get_market_data<br/>createGetMarketData()"]
            ReadFilings["read_filings<br/>createReadFilings()"]
            StockScreener["stock_screener<br/>createScreenStocks()"]
            SpawnAgent["spawn_subagent<br/>createSpawnSubagent()"]
        end

        subgraph SpecializedTools["Atomic Tools"]
            WebSearch["web_search<br/>createWebSearchTool()"]
            XSearch["x_search<br/>xSearchTool"]
            Browser["browser<br/>browserTool"]
            Memory["memory_search<br/>memorySearchTool"]
            Skill["skill<br/>skillTool"]
        end
    end

    Input --> Registry
    Registry --> ToolList
    ToolList --> FinSearch
    ToolList --> FinMarket
    ToolList --> WebSearch
    ToolList --> XSearch
    ToolList --> Skill
    ToolList --> SpawnAgent

    FinSearch -.-> Fund["fundamentals.ts"]
    FinMarket -.-> Price["stock-price.ts"]
    FinMarket -.-> Insider["insider_trades.ts"]
    Skill -.-> Disc["discoverSkills()"]
    SpawnAgent -.-> Sub["Agent class"]
```

**Sources:** [src/tools/registry.ts:47-161](), [src/tools/finance/index.ts:1-13](), [src/tools/registry.ts:163-220]()

---

## Tool Registry Layer

The registry layer provides centralized tool discovery and management through the `getToolRegistry()` function in `src/tools/registry.ts`.

### RegisteredTool Interface

The `RegisteredTool` interface defines the structure for every tool made available to the agent orchestrator.

```mermaid
classDiagram
    class RegisteredTool {
        +string name
        +StructuredToolInterface tool
        +string description
        +string compactDescription
        +boolean concurrencySafe
    }
    note for RegisteredTool "Defined in src/tools/registry.ts"
```

- **name**: The unique identifier for the tool (e.g., `get_financials`) [src/tools/registry.ts:29]().
- **tool**: An instance of `StructuredToolInterface` from LangChain [src/tools/registry.ts:31]().
- **description**: A "rich" description used for system prompt injection, providing detailed guidance on when to use or avoid the tool [src/tools/registry.ts:33]().
- **compactDescription**: A 1-2 sentence summary for token-optimized prompts [src/tools/registry.ts:35]().
- **concurrencySafe**: A boolean flag indicating if the tool can run in parallel with others [src/tools/registry.ts:37]().

**Sources:** [src/tools/registry.ts:27-38]()

### Registry Discovery Logic

The registry is built dynamically, checking environment variables and settings to determine which tools are functional.

| Tool Name | Source Entity | Condition for Inclusion |
|-----------|---------------|-------------------------|
| `web_search` | `createWebSearchTool()` | Presence of `EXASEARCH_API_KEY`, `PERPLEXITY_API_KEY`, `TAVILY_API_KEY`, or `LANGSEARCH_API_KEY` [src/tools/registry.ts:163-187]() |
| `x_search` | `xSearchTool` | `X_BEARER_TOKEN` environment variable [src/tools/registry.ts:189-196]() |
| `skill` | `skillTool` | `discoverSkills()` returning non-empty array [src/tools/registry.ts:198-205]() |
| `get_financials` | `createGetFinancials()` | Always included [src/tools/registry.ts:49-55]() |
| `get_market_data` | `createGetMarketData()` | Always included [src/tools/registry.ts:57-62]() |
| `read_filings` | `createReadFilings()` | Always included [src/tools/registry.ts:64-69]() |
| `stock_screener` | `createScreenStocks()` | Always included [src/tools/registry.ts:71-76]() |
| `spawn_subagent` | `createSpawnSubagent()` | Always included [src/tools/registry.ts:78-83]() |
| `memory_search`| `memorySearchTool` | Always included [src/tools/registry.ts:141-146]() |

**Sources:** [src/tools/registry.ts:47-220]()

---

## Meta-Tool Architecture (Routers)

Dexter uses "Meta-Tools" (or Routers) to simplify the agent's decision space. Instead of exposing dozens of individual API endpoints, the agent interacts with high-level routers that use an internal LLM call to select and parameterize the correct specialized tools.

### Data Flow: Meta-Tool Execution

This diagram shows how `get_financials` (a meta-tool) routes a query to specific internal functions.

```mermaid
sequenceDiagram
    participant Agent as Agent Orchestrator
    participant Meta as get_financials (Meta-Tool)
    participant InternalLLM as Internal Router LLM
    participant Atomic as Specialized Tools (Tier 3)

    Agent->>Meta: invoke({query: "Show me AAPL's 2023 revenue"})
    Meta->>InternalLLM: "Which tool fits this query?"
    InternalLLM-->>Meta: "use get_income_statements"
    Meta->>Atomic: getIncomeStatements({ticker: 'AAPL', limit: 1})
    Atomic-->>Meta: [Raw Financial Data]
    Meta-->>Agent: JSON formatted result
```

**Sources:** [src/tools/finance/get-financials.ts:10](), [src/tools/finance/index.ts:1-13](), [src/tools/registry.ts:51]()

---

## Specialized Tool Implementation

Specialized tools handle the actual data fetching and logic. They are often grouped by domain in the file system.

### Financial Tools (`src/tools/finance/`)
These tools wrap the `financialdatasets.ai` API and are grouped by `create` factory functions.
- **Fundamentals**: `getIncomeStatements`, `getBalanceSheets`, `getCashFlowStatements`, `getKeyRatios` [src/tools/finance/index.ts:1-3]().
- **Market Data**: `getStockPrice`, `getCryptoPriceSnapshot`, `getInsiderTrades`, `getEarnings` [src/tools/finance/index.ts:5-9]().
- **Filings**: `getFilings`, `get10KFilingItems`, `get10QFilingItems`, `get8KFilingItems` [src/tools/finance/index.ts:2]().
- **Segments**: `getFinancialSegments` [src/tools/finance/index.ts:4]().

### Search & Interaction Tools
- **Web Search**: Built as a fallback chain over Exa, Perplexity, Tavily, or LangSearch [src/tools/registry.ts:163-187]().
- **X Search**: `xSearchTool` for Twitter research [src/tools/registry.ts:189-196]().
- **Browser**: `browserTool` for Playwright-based interactive navigation [src/tools/registry.ts:99-104]().
- **Ask User**: `ask_user_question` for mid-turn human-in-the-loop interaction [src/tools/registry.ts:85-90]().

### System & Memory Tools
- **Filesystem**: `readFileTool`, `writeFileTool`, `editFileTool` [src/tools/registry.ts:106-125]().
- **Memory**: `memorySearchTool`, `memoryGetTool`, `memoryUpdateTool` [src/tools/registry.ts:141-160]().
- **Automation**: `heartbeatTool` for status checks and `cronTool` for scheduled tasks [src/tools/registry.ts:127-139]().
- **Orchestration**: `spawn_subagent` for delegating tasks to isolated agent instances [src/tools/registry.ts:78-83]().

**Sources:** [src/tools/finance/index.ts:1-13](), [src/tools/registry.ts:47-220]()

---

## Tool Description System

Descriptions are critical for the LLM to understand when to call a tool. Dexter uses a dual-description approach:

1.  **Compact Descriptions**: Short strings used in the registry for token efficiency (e.g., `compactDescription: 'SEC filings (10-K, 10-Q, 8-K)...'`) [src/tools/registry.ts:67]().
2.  **Rich Descriptions**: Detailed markdown strings that include "When to Use" and "When NOT to Use" sections, imported from specific tool modules.

### Example: Registry Descriptions
The `getToolRegistry` function maps specific constants to tools to ensure consistent prompting:
- `GET_FINANCIALS_DESCRIPTION` for `get_financials` [src/tools/registry.ts:52]().
- `WEB_SEARCH_DESCRIPTION` for `web_search` [src/tools/registry.ts:3]().
- `SKILL_TOOL_DESCRIPTION` for the `skill` meta-tool [src/tools/registry.ts:201]().

**Sources:** [src/tools/registry.ts:27-38](), [src/tools/registry.ts:47-220](), [src/tools/index.ts:1-16]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skills/dcf/SKILL.md](src/skills/dcf/SKILL.md)
- [src/skills/dcf/sector-wacc.md](src/skills/dcf/sector-wacc.md)
- [src/skills/index.ts](src/skills/index.ts)
- [src/skills/loader.ts](src/skills/loader.ts)
- [src/skills/registry.ts](src/skills/registry.ts)
- [src/skills/types.ts](src/skills/types.ts)
- [src/tools/browser/browser.ts](src/tools/browser/browser.ts)
- [src/tools/filesystem/read-file.ts](src/tools/filesystem/read-file.ts)
- [src/tools/search/index.ts](src/tools/search/index.ts)

</details>



## Purpose and Scope

The Skills System provides multi-step workflow orchestration for complex financial analysis tasks. A skill is a structured, domain-specific workflow defined in markdown that the agent invokes to perform sophisticated analyses like discounted cash flow (DCF) valuation. Unlike atomic tools, skills provide a guided checklist and validation steps to ensure rigorous execution of complex financial models.

This system allows Dexter to bridge the gap between "Natural Language Space" (user intent) and "Code Entity Space" (tool execution) by providing a high-level blueprint for the LLM to follow.

Sources: [src/skills/types.ts:12-30](), [src/skills/dcf/SKILL.md:1-21]()

## Skill Discovery and Registry

Skills are discovered at runtime by scanning specific directories for `SKILL.md` files. The system supports multiple source tiers, allowing project-specific skills to override built-in ones.

### Skill Source Hierarchy
| Source | Location | Precedence |
| :--- | :--- | :--- |
| `project` | `.dexter/skills/` | Highest (Overrides others) |
| `builtin` | `src/skills/` (relative to registry) | Default |

The `discoverSkills` function in `src/skills/registry.ts` scans these directories and caches the metadata (name, description, path) in a `skillMetadataCache`.

Sources: [src/skills/registry.ts:15-21](), [src/skills/registry.ts:62-78](), [src/skills/types.ts:1-21]()

### Skill Loading Flow

```mermaid
graph TD
    subgraph "Discovery Phase (src/skills/registry.ts)"
        DS["discoverSkills()"] --> Scan["scanSkillDirectory()"]
        Scan --> Meta["extractSkillMetadata()"]
        Meta --> Cache["skillMetadataCache (Map)"]
    end

    subgraph "Execution Phase (src/skills/loader.ts)"
        ST["skillTool.func"] --> GS["getSkill(name)"]
        GS --> Load["loadSkillFromPath()"]
        Load --> Parse["parseSkillFile()"]
        Parse --> Instructions["Full Skill Definition"]
    end

    subgraph "Code Entities"
        Registry["src/skills/registry.ts"]
        Loader["src/skills/loader.ts"]
        SkillTool["src/tools/skill.ts"]
    end

    DS -.-> Registry
    GS -.-> Registry
    Load -.-> Loader
    ST -.-> SkillTool
```

Sources: [src/skills/registry.ts:31-54](), [src/skills/registry.ts:86-99](), [src/skills/loader.ts:15-46]()

## The SKILL.md Format

A skill is defined by a directory containing a `SKILL.md` file. This file uses YAML frontmatter for metadata and Markdown for the workflow logic.

### Metadata (Frontmatter)
The frontmatter contains the `name` and `description`. The `description` is critical as it is injected into the system prompt to help the LLM decide when to trigger the skill. For example, the DCF skill triggers on queries like "what is X worth" or "fair value" [src/skills/dcf/SKILL.md:2-3](). The `parseSkillFile` function validates that these fields exist [src/skills/loader.ts:18-24]().

### Workflow Checklist
Skills typically include a progress tracking checklist. The agent is instructed to copy this checklist into its scratchpad to maintain state across multiple turns. The DCF skill includes steps for gathering financial data, calculating FCF growth, and running sensitivity analysis [src/skills/dcf/SKILL.md:8-21]().

Sources: [src/skills/loader.ts:15-33](), [src/skills/registry.ts:41-51](), [src/skills/dcf/SKILL.md:1-21]()

## Skill Execution Architecture

Skills are executed via the `skillTool`, which acts as a bridge between the agent's general reasoning and the specific skill instructions.

### The `skill` Tool
The `skillTool` (defined in `src/tools/skill.ts`) takes a `skill` name and optional `args`. It performs the following:
1.  **Retrieval**: Fetches the full skill definition via `getSkill()`.
2.  **Path Resolution**: It dynamically resolves relative markdown links in the instructions (e.g., `[sector-wacc.md](sector-wacc.md)`) to absolute filesystem paths. This allows the agent to later use filesystem tools like `read_file` to access supporting domain data [src/tools/filesystem/read-file.ts:39-43]().
3.  **Injection**: Returns the full instruction set to the agent's context.

Sources: [src/tools/skill.ts:37-74](), [src/skills/registry.ts:86-99](), [src/tools/filesystem/read-file.ts:39-43]()

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'What is Apple worth?'"]
        TriggerMatch["Trigger: 'fair value', 'DCF'"]
    end

    subgraph "Agent Orchestration"
        Agent["Agent Class<br/>(src/agent/agent.ts)"]
        SkillTool["skillTool<br/>(src/tools/skill.ts)"]
    end

    subgraph "Code Entity Space"
        SkillFile["SKILL.md file"]
        SkillRegistry["discoverSkills()<br/>(src/skills/registry.ts)"]
        SkillLoader["parseSkillFile()<br/>(src/skills/loader.ts)"]
    end

    UserQuery --> Agent
    Agent -- "Matches description" --> SkillTool
    SkillTool -- "Calls getSkill" --> SkillRegistry
    SkillRegistry -- "Uses" --> SkillLoader
    SkillLoader -- "Reads" --> SkillFile
```

Sources: [src/tools/skill.ts:44-46](), [src/skills/registry.ts:86-99](), [src/skills/loader.ts:15-33](), [src/skills/dcf/SKILL.md:2-3]()

## Skill Discovery and Metadata Injection

To ensure the agent knows which skills are available without overloading the context window, the system uses a two-stage approach.

### Lightweight Discovery
During system prompt construction, `buildSkillMetadataSection` is called. It uses `discoverSkills` to get only the names and descriptions of available skills.

```mermaid
graph TD
    subgraph "System Initialization"
        PromptGen["Prompt Generation"]
        BuildMeta["buildSkillMetadataSection()"]
    end

    subgraph "Registry (src/skills/registry.ts)"
        Discover["discoverSkills()"]
        Cache["skillMetadataCache"]
    end

    PromptGen --> BuildMeta
    BuildMeta --> Discover
    Discover --> Cache
    BuildMeta -- "Returns Markdown List" --> PromptGen
```

Sources: [src/skills/registry.ts:107-117](), [src/skills/registry.ts:62-78]()

### Metadata Example
The formatted string injected into the system prompt looks like this:
- **dcf-valuation**: Performs discounted cash flow (DCF) valuation analysis to estimate intrinsic value per share. [src/skills/dcf/SKILL.md:2-3]()
- **x-research**: Research a company or topic on X/Twitter.

Sources: [src/skills/registry.ts:114-116](), [src/skills/dcf/SKILL.md:2-3]()

## Skill Source Precedence
The system allows users to define custom skills in their project directory that can override built-in ones. If a skill with the same name exists in both `builtin` and `project` directories, the `project` version is stored in the `skillMetadataCache`, effectively overriding the default.

Sources: [src/skills/registry.ts:15-18](), [src/skills/registry.ts:69-75]()

---

# Page: LLM Integration Architecture

# LLM Integration Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/utils/model.ts](src/utils/model.ts)

</details>



## Overview

Dexter integrates with multiple LLM providers through a unified abstraction layer, enabling flexible model selection and runtime switching. The system supports OpenAI, Anthropic, Google, xAI (Grok), Moonshot, DeepSeek, OpenRouter, and local models via Ollama. This architecture allows users to optimize for performance, reasoning capability, or cost.

The agent core interacts with LLMs through a simplified interface in [src/model/llm.ts:1-320]() for two primary purposes:

1.  **Reasoning Loop**: Iterative think-act-observe cycles using `callLlm()` with tool binding [src/model/llm.ts:211-245]().
2.  **Answer Generation**: Streaming final answers using `callLlmStream()` [src/model/llm.ts:247-287]().

The multi-provider architecture is driven by a canonical provider registry [src/providers.ts:21-91](), allowing the system to resolve the correct SDK and configuration based on model name prefixes.

**Sources:** [src/model/llm.ts:1-320](), [src/providers.ts:21-91]()

---

## Provider Architecture

### LLM Integration Layers

The following diagram illustrates how Dexter bridges "Natural Language Space" (User Queries/Prompts) to "Code Entity Space" (Provider SDKs and Factories).

**LLM Provider Resolution Flow**
```mermaid
graph TB
    subgraph "Agent_Layer"
        ["Agent Class"] -- "src/agent/agent.ts" --> Agent
    end
    
    subgraph "LLM_Interface_src_model_llm_ts"
        ["callLlm()"] --> callLlm
        ["callLlmStream()"] --> callLlmStream
        ["getChatModel()"] --> getChatModel
        ["MODEL_FACTORIES"] --> MODEL_FACTORIES
    end
    
    subgraph "Registry_src_providers_ts"
        ["PROVIDERS"] --> PROVIDERS
        ["resolveProvider()"] --> resolveProvider
    end
    
    subgraph "LangChain_Provider_SDKs"
        ["ChatOpenAI"] --> ChatOpenAI
        ["ChatAnthropic"] --> ChatAnthropic
        ["ChatGoogleGenerativeAI"] --> ChatGoogle
        ["ChatOllama"] --> ChatOllama
    end
    
    subgraph "Configuration"
        ["Environment Variables"] --> EnvVars
    end
    
    Agent -->|"executes"| callLlm
    Agent -->|"streams"| callLlmStream
    
    callLlm --> getChatModel
    callLlmStream --> getChatModel
    
    getChatModel --> resolveProvider
    resolveProvider --> PROVIDERS
    
    getChatModel --> MODEL_FACTORIES
    
    MODEL_FACTORIES -->|"anthropic"| ChatAnthropic
    MODEL_FACTORIES -->|"google"| ChatGoogle
    MODEL_FACTORIES -->|"xai/deepseek/etc"| ChatOpenAI
    MODEL_FACTORIES -->|"ollama"| ChatOllama
    
    EnvVars -.->|"provides API keys"| MODEL_FACTORIES
```

The `resolveProvider()` function identifies the `ProviderDef` based on the model name's prefix (e.g., `claude-` for Anthropic, `gemini-` for Google) [src/providers.ts:99-104](). The `getChatModel()` factory then uses this ID to select the appropriate LangChain constructor from `MODEL_FACTORIES` [src/model/llm.ts:153-161]().

**Sources:** [src/model/llm.ts:68-161](), [src/providers.ts:99-104]()

---

## Provider Registry & Factories

### Canonical Provider Registry

The `PROVIDERS` array in `src/providers.ts` is the single source of truth for model metadata, including context window sizes and fast model variants used for sub-tasks like summarization.

| Provider ID | Model Prefix | API Key Env Var | Context Window |
| :--- | :--- | :--- | :--- |
| `openai` | (default) | `OPENAI_API_KEY` | 1,047,576 |
| `anthropic` | `claude-` | `ANTHROPIC_API_KEY` | 200,000 |
| `google` | `gemini-` | `GOOGLE_API_KEY` | 1,000,000 |
| `xai` | `grok-` | `XAI_API_KEY` | 131,072 |
| `moonshot` | `kimi-` | `MOONSHOT_API_KEY` | 131,072 |
| `deepseek` | `deepseek-` | `DEEPSEEK_API_KEY` | 1,000,000 |
| `openrouter` | `openrouter:` | `OPENROUTER_API_KEY` | 128,000 |
| `ollama` | `ollama:` | N/A (Local) | 128,000 |

**Sources:** [src/providers.ts:21-91]()

### Model Factories

`MODEL_FACTORIES` contains functions that instantiate specific LangChain `BaseChatModel` classes. Many providers (xAI, Moonshot, DeepSeek, OpenRouter) are compatible with the OpenAI SDK but require custom `baseURL` configurations [src/model/llm.ts:81-128]().

Special handling is implemented for:
- **Anthropic Caching**: `buildAnthropicMessages` injects `cache_control: { type: 'ephemeral' }` into system prompts to reduce input token costs by up to 90% [src/model/llm.ts:204-210]().
- **DeepSeek Thinking**: Models like `deepseek-v4-pro` and `deepseek-v4-flash` are configured with `reasoning_effort: 'high'` and a `thinking: { type: 'enabled' }` extra body parameter [src/model/llm.ts:108-128]().
- **Ollama**: Supports local execution via `OLLAMA_BASE_URL` [src/model/llm.ts:129-134]() and a cloud-hosted variant [src/model/llm.ts:135-143]().
- **Fast Models**: `getFastModel()` retrieves a lightweight variant (e.g., `claude-haiku-4-5` or `gpt-5.4-mini`) for utility tasks [src/model/llm.ts:25-27]().

**Sources:** [src/model/llm.ts:68-144](), [src/model/llm.ts:204-210](), [src/providers.ts:15-18](), [src/providers.ts:27-37]()

---

## Core LLM Functions

### callLlm

The primary interface for non-streaming, tool-enabled calls used in the reasoning loop.

```typescript
async function callLlm(prompt: string, options: CallLlmOptions = {}): Promise<LlmResult>
```

**Key Behaviors:**
- **Tool Binding**: If `tools` are provided, it calls `llm.bindTools(tools)` [src/model/llm.ts:221]().
- **Structured Output**: If `outputSchema` is provided, it uses `llm.withStructuredOutput(outputSchema)` [src/model/llm.ts:217]().
- **Usage Extraction**: Automatically parses `usage_metadata` or `response_metadata` to return a unified `TokenUsage` object [src/model/llm.ts:176-202]().
- **Retry Logic**: Wraps calls in `withRetry`, providing exponential backoff for transient errors while failing fast on non-retryable errors [src/model/llm.ts:30-50]().

**Sources:** [src/model/llm.ts:163-245](), [src/model/llm.ts:30-50]()

### callLlmStream

An async generator used for the final answer synthesis phase.

```typescript
async function* callLlmStream(prompt: string, options: CallLlmStreamOptions = {}): AsyncGenerator<string>
```

It instantiates the model with `streaming: true` [src/model/llm.ts:253]() and yields content chunks as they arrive from the provider [src/model/llm.ts:277-283]().

**Sources:** [src/model/llm.ts:247-287]()

---

## Data Flow: From Query to Model

The following diagram maps the transition from the "Natural Language Space" (User Input) to "Code Entity Space" (Prompt Builders and Model Factories).

**Agent Execution Data Flow**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserQuery["User Query"]
        Thought["Agent Thought Process"]
        FinalAnswer["Final Synthesized Answer"]
    end

    subgraph "Code_Entity_Space_Agent_Orchestration"
        AgentRun["Agent.run()"] -- "src/agent/agent.ts" --> AR
        PromptSystem["Prompt Generation"] -- "src/agent/prompts.ts" --> PS
        callLlm["callLlm()"] -- "src/model/llm.ts" --> CL
        getChatModel["getChatModel()"] -- "src/model/llm.ts" --> GCM
    end

    UserQuery --> AR
    AR --> PS
    PS -->|"buildUserPrompt()"| CL
    CL --> GCM
    
    GCM -->|"returns AIMessage"| Thought
    Thought --> AR
    
    AR -->|"callLlmStream()"| FinalAnswer
```

### Context and Token Management
The architecture includes built-in logic for tracking and managing context:
- **Token Usage**: Every `LlmResult` includes `inputTokens`, `outputTokens`, and `totalTokens` extracted via `extractUsage()` [src/model/llm.ts:171-174](), [src/model/llm.ts:176-202]().
- **Context Compaction**: The system uses the `contextWindow` defined in `PROVIDERS` [src/providers.ts:18]() to trigger compaction when thresholds are met.
- **Model Display**: `getModelDisplayName()` resolves human-readable names from model IDs (stripping prefixes like `ollama:`) for UI components [src/utils/model.ts:59-70]().

**Sources:** [src/model/llm.ts:171-202](), [src/providers.ts:17-19](), [src/utils/model.ts:59-70]()

---

## API Key and Environment Management

Dexter manages API keys dynamically to support its multi-provider nature.

1.  **Validation**: `getApiKey()` in `llm.ts` throws a descriptive error if a call is attempted without the required key being present in `process.env` [src/model/llm.ts:59-65]().
2.  **Mapping**: The `PROVIDERS` registry defines which environment variable maps to which provider (e.g., `ANTHROPIC_API_KEY` for Anthropic) [src/providers.ts:34]().
3.  **Local Execution**: Providers like `ollama` omit the `apiKeyEnvVar`, signaling they do not require external authentication [src/providers.ts:79-83]().

**Sources:** [src/model/llm.ts:59-65](), [src/providers.ts:6-14](), [src/providers.ts:21-91]()

---

# Page: Event System & Observability

# Event System & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/types.ts](src/agent/types.ts)
- [src/utils/progress-channel.ts](src/utils/progress-channel.ts)

</details>



## Purpose and Scope

Dexter uses an event-driven architecture to provide real-time feedback during autonomous research. The system transitions from the "Natural Language Space" (user queries) to the "Code Entity Space" (tool execution and LLM reasoning) by emitting a stream of typed events. These events drive the terminal UI, manage user approvals for sensitive operations, and provide a detailed execution trace for debugging.

---

## Event Architecture Overview

The `Agent` class implements the core execution loop as an `AsyncGenerator<AgentEvent>` [src/agent/agent.ts:128](). This allows the orchestrator to yield granular updates—such as thinking progress, tool starts, and results—without blocking the main thread.

**Diagram: Event Flow Architecture**

```mermaid
graph TB
    subgraph "Agent Core [src/agent/agent.ts]"
        AgentRun["Agent.run()<br/>AsyncGenerator"]
        ToolExec["AgentToolExecutor<br/>[src/agent/tool-executor.ts]"]
    end
    
    subgraph "Event Types [src/agent/types.ts]"
        ThinkingEvent["ThinkingEvent<br/>Reasoning text"]
        ToolStartEvent["ToolStartEvent<br/>Execution begins"]
        ToolEndEvent["ToolEndEvent<br/>Execution success"]
        ToolProgress["ToolProgressEvent<br/>Sub-step updates"]
        ApprovalEvent["ToolApprovalEvent<br/>User decision"]
    end
    
    subgraph "UI Layer [src/components]"
        WorkingInd["WorkingIndicatorComponent<br/>[src/components/working-indicator.ts]"]
        ToolUI["ToolEventComponent<br/>[src/components/tool-event.ts]"]
    end
    
    AgentRun --> ThinkingEvent
    AgentRun --> ToolStartEvent
    AgentRun --> ToolEndEvent
    AgentRun --> ToolProgress
    AgentRun --> ApprovalEvent
    
    ThinkingEvent --> WorkingInd
    ToolStartEvent --> ToolUI
    ToolProgress --> ToolUI
    ApprovalEvent --> ToolUI
```

**Sources:** [src/agent/agent.ts:128-175](), [src/agent/types.ts:91-165]()

---

## Agent Event Types

The system defines a comprehensive set of events in `src/agent/types.ts` to capture every phase of the agentic loop.

| Event Type | Source File:Lines | Description |
| :--- | :--- | :--- |
| `thinking` | [src/agent/types.ts:94-97]() | Emitted when the LLM produces reasoning text. |
| `tool_start` | [src/agent/types.ts:102-108]() | Emitted before a tool is invoked; includes `toolCallId` for concurrency tracking. |
| `tool_progress` | [src/agent/types.ts:137-143]() | Mid-execution updates from long-running tools (e.g., browser navigation). |
| `tool_approval` | [src/agent/types.ts:160-165]() | Triggered when a sensitive tool requires user consent. |
| `context_cleared` | [src/agent/types.ts:181-187]() | Signals that old tool results were purged to prevent context overflow. |
| `microcompact` | [src/agent/types.ts:245-251]() | Per-turn lightweight trimming of message content. |
| `compaction` | [src/agent/types.ts:256-267]() | Lifecycle of full LLM-based context summarization. |
| `done` | [src/agent/types.ts:272-278]() | Final event containing the answer and cumulative token usage. |

**Sources:** [src/agent/types.ts:88-285]()

---

## Event Emission & Handling

The `Agent` orchestrates emission, while UI components like `ToolEventComponent` and `WorkingIndicatorComponent` react to these events to provide visual feedback.

### 1. Emission (The Producer)
In `Agent.run()`, the loop yields events as it processes LLM responses. For tool execution, it delegates to `AgentToolExecutor`, which handles the logic of approvals and concurrency [src/agent/agent.ts:62-70]().

```mermaid
sequenceDiagram
    participant A as Agent [src/agent/agent.ts]
    participant E as AgentToolExecutor [src/agent/tool-executor.ts]
    participant W as WorkingIndicatorComponent [src/components/working-indicator.ts]
    participant T as ToolEventComponent [src/components/tool-event.ts]

    A->>W: setState({ status: 'thinking' })
    A->>E: execute(toolCalls)
    E->>T: setApproval(decision)
    Note right of T: User chooses ApprovalDecision
    E->>T: setActive(progressMessage)
    Note over E: Tool logic runs...
    E->>T: setComplete(summary, duration)
    A->>W: setState({ status: 'idle' })
```

### 2. Streaming Progress Architecture
For long-running operations like browser automation or multi-step skills, Dexter uses a `ProgressChannel` to bridge synchronous tool calls to the async event loop [src/utils/progress-channel.ts:8-15]().

*   **ProgressChannel**: A lightweight async-iterable queue [src/utils/progress-channel.ts:28-84]().
*   **Emission**: Tools call `emit(message)` to push status updates [src/utils/progress-channel.ts:33-45]().
*   **Consumption**: The `Agent` drains the channel and yields `ToolProgressEvent` to the UI [src/agent/types.ts:137-143]().

**Sources:** [src/agent/agent.ts:149-175](), [src/utils/progress-channel.ts:1-84]()

---

## Observability & Debugging

Beyond real-time events, Dexter provides persistent observability through a hybrid logging and memory system.

### Context Management Events
Observability includes monitoring the "health" of the context window. Events like `microcompact` and `context_cleared` provide visibility into how the agent is managing its memory limits.
*   **MicrocompactEvent**: Shows tokens saved by stripping metadata from `ToolMessage` content [src/agent/types.ts:245-251](). It is triggered in the main loop before LLM calls [src/agent/agent.ts:153-157]().
*   **ContextClearedEvent**: Notifies when the agent has to "forget" old tool results to continue after a context overflow error [src/agent/agent.ts:181-187]().

### Token Tracking & Display
The `TokenUsage` interface tracks `inputTokens`, `outputTokens`, and `totalTokens` [src/agent/types.ts:225-229](). The `StreamProgressEvent` tracks character deltas during streaming to provide real-time feedback on model activity [src/agent/types.ts:216-220]().

### Tool Approval Observability
Sensitive operations require user interaction. The `AgentConfig` allows passing a `requestToolApproval` callback [src/agent/types.ts:55](), which returns an `ApprovalDecision` ('allow-once', 'allow-session', or 'deny') [src/agent/types.ts:36](). This flow is captured by `ToolApprovalEvent` [src/agent/types.ts:160-165]() and `ToolDeniedEvent` [src/agent/types.ts:171-176]().

**Sources:** [src/agent/agent.ts:153-200](), [src/agent/types.ts:30-229](), [src/utils/progress-channel.ts:1-84]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/scratchpad.ts](src/agent/scratchpad.ts)
- [src/utils/index.ts](src/utils/index.ts)

</details>



This document provides a technical overview of the key classes and modules that implement Dexter's core functionality. Each component is described with its primary responsibilities, relationships to other components, and implementation details.

For detailed API documentation of these components, see [API Reference](#11). For architectural patterns and design decisions, see [Architecture](#3).

## Component Catalog

Dexter's core functionality is implemented by the following primary components:

| Component | File Path | Primary Responsibility |
|-----------|-----------|------------------------|
| `Agent` | [src/agent/agent.ts:40-75]() | Orchestrates the execution loop, tool calls, and answer generation |
| `Scratchpad` | [src/agent/scratchpad.ts:66-101]() | Maintains working memory, tracks tool usage, persists execution logs |
| `AgentToolExecutor` | [src/agent/tool-executor.ts:43-63]() | Executes tool calls with concurrency and approval gates |
| Prompt Functions | [src/agent/prompts.ts:5-121]() | Generates system, iteration, and final answer prompts |
| Tool Registry | [src/tools/registry.ts:4-91]() | Discovers and provides access to available tools |
| `InMemoryChatHistory` | [src/utils/in-memory-chat-history.ts:8-8]() | Manages ephemeral conversation context with summarization |
| `LongTermChatHistory` | [src/utils/long-term-chat-history.ts:12-12]() | Persists conversation history to disk |
| `MemoryManager` | [src/memory/index.ts:18-18]() | Manages long-term persistent memory and hybrid search |

---

## Core Class Architecture

The following diagram shows the primary classes, their key methods, and their relationships:

**Core Classes and Their Interactions**

```mermaid
classDiagram
    class Agent["Agent (src/agent/agent.ts)"] {
        -string model
        -int maxIterations
        -StructuredToolInterface[] tools
        -AgentToolExecutor toolExecutor
        -string systemPrompt
        +create(AgentConfig) Agent$
        +run(query, history) AsyncGenerator~AgentEvent~
        -callModelWithStreaming(messages) object
        -stripOldThinking(messages, keep) void
    }
    
    class Scratchpad["Scratchpad (src/agent/scratchpad.ts)"] {
        -string filepath
        -Map~string,number~ toolCallCounts
        -Map~string,string[]~ toolQueries
        -Set~number~ clearedToolIndices
        +addToolResult(name, args, result) void
        +canCallTool(name, query) object
        +recordToolCall(name, query) void
        +getToolUsageStatus() ToolUsageStatus[]
    }
    
    class AgentToolExecutor["AgentToolExecutor (src/agent/tool-executor.ts)"] {
        -Map~string,StructuredToolInterface~ toolMap
        -Map~string,boolean~ concurrencyMap
        -Set~string~ sessionApprovedTools
        +executeAll(response, ctx) AsyncGenerator
        -executeBatchConcurrently(calls, ctx) AsyncGenerator
        -executeSingleWithId(call, ctx) AsyncGenerator
    }
    
    class PromptFunctions["PromptFunctions (src/agent/prompts.ts)"] {
        +buildSystemPrompt(model, soul, channel, ...) string$
        +loadSoulDocument() string$
        +loadRulesDocument() string$
        +getCurrentDate() string$
    }
    
    class InMemoryChatHistory["InMemoryChatHistory (src/utils/in-memory-chat-history.ts)"] {
        -Message[] messages
        -string model
        +saveUserQuery(query) void
        +saveAnswer(answer) void
        +getRecentTurnsAsMessages(limit) BaseMessage[]
    }
    
    Agent --> Scratchpad : "uses via RunContext"
    Agent --> AgentToolExecutor : "delegates execution"
    Agent --> PromptFunctions : "uses for setup"
    Agent --> InMemoryChatHistory : "reads history"
    AgentToolExecutor --> Scratchpad : "records results"
```

**Sources:** [src/agent/agent.ts:40-75](), [src/agent/scratchpad.ts:66-121](), [src/agent/tool-executor.ts:43-63](), [src/utils/index.ts:1-26]()

---

## Agent Execution Flow

The `Agent` class handles the main loop of reasoning, tool execution, and context management. It uses `AgentToolExecutor` to handle the actual invocation of tools, including parallel execution for read-only tools.

**Agent Execution Loop**

```mermaid
sequenceDiagram
    participant runner as "AgentRunnerController"
    participant agent as "Agent"
    participant executor as "AgentToolExecutor"
    participant llm as "LLM Provider"
    participant scratch as "Scratchpad"
    
    runner->>agent: run(query, history)
    agent->>scratch: new Scratchpad(query)
    
    loop "iteration < maxIterations"
        agent->>agent: microcompactMessages()
        agent->>agent: stripOldThinking()
        agent->>llm: streamLlmWithMessages(messages)
        llm-->>agent: response (AIMessage)
        
        alt "has tool_calls"
            agent->>executor: executeAll(response, ctx)
            loop "per tool batch"
                executor->>scratch: canCallTool()
                executor->>runner: yield tool_start
                executor->>scratch: recordToolCall()
                executor->>scratch: addToolResult()
                executor->>runner: yield tool_end
            end
        else "no tool_calls"
            agent->>runner: yield done (final answer)
            break
        end
    end
```

**Sources:** [src/agent/agent.ts:128-245](), [src/agent/scratchpad.ts:131-191](), [src/agent/run-context.ts:1-20](), [src/controllers/agent-runner.ts:149-217]()

---

## Context Management System

Dexter employs a multi-layered strategy to manage the LLM's context window, ensuring it remains efficient even during long research sessions.

| Strategy | Component | Description | Trigger |
|----------|-----------|-------------|---------|
| **Microcompact** | `microcompactMessages` | Replaces old `ToolMessage` content with a marker. | Turn-based check in loop [src/agent/agent.ts:153-157]() |
| **Thinking Stripping** | `stripOldThinking` | Removes `<thought>` blocks from older `AIMessage` entries. | Every turn (keeps last 2) [src/agent/agent.ts:160-160]() |
| **Full Compaction** | `compactContext` | Uses an LLM to summarize the entire research session into a structured report. | Near model context limit [src/agent/agent.ts:233-241]() |
| **Context Clearing** | `truncateMessages` | Truncates old message rounds if a context overflow error occurs. | API Error (400/429) [src/agent/agent.ts:173-180]() |

**Sources:** [src/agent/agent.ts:153-160](), [src/agent/agent.ts:233-241](), [src/agent/compact.ts:14-14](), [src/agent/microcompact.ts:15-15]()

---

## Prompt Generation System

The prompt system builds the agent's persona and provides the necessary context for each iteration.

**Prompt Component Architecture**

```mermaid
graph TD
    subgraph "System Prompt Construction"
        sys["buildSystemPrompt (src/agent/prompts.ts)"]
        soul["loadSoulDocument (src/agent/prompts.ts)"]
        rules["loadRulesDocument (src/agent/prompts.ts)"]
        memory["MemoryManager (src/memory/index.ts)"]
    end

    subgraph "Execution Context"
        query["User Query (HumanMessage)"]
        history["InMemoryChatHistory (src/utils/in-memory-chat-history.ts)"]
        scratch["Scratchpad (src/agent/scratchpad.ts)"]
    end

    sys --> soul
    sys --> rules
    sys --> memory

    query --> Agent["Agent Class (src/agent/agent.ts)"]
    history --> Agent
    sys --> Agent
    Agent --> llm["streamLlmWithMessages (src/model/llm.js)"]
```

**Key Prompt Sections:**
- **Soul:** Defines the agent's core personality and tone [src/agent/agent.ts:98-98]().
- **Rules:** User-defined research constraints and preferences [src/agent/agent.ts:99-99]().
- **Memory:** Context loaded from persistent storage via `MemoryManager` [src/agent/agent.ts:104-110]().

**Sources:** [src/agent/prompts.ts:5-121](), [src/agent/agent.ts:93-121]()

---

## Tool Execution & Concurrency

The `AgentToolExecutor` manages the lifecycle of tool calls. It partitions tool calls into batches based on whether they are "concurrent-safe" (read-only tools like `web_search` or `get_financials`).

- **Sequential:** Tools that modify state or require approval run one by one [src/agent/tool-executor.ts:79-81]().
- **Parallel:** Consecutive read-only tools are batched and executed using `Promise.all` via the `all` utility [src/agent/tool-executor.ts:116-122]().
- **Approval Gates:** Sensitive tools like `write_file` trigger a `tool_approval` event and wait for user input [src/agent/tool-executor.ts:137-149]().

**Sources:** [src/agent/tool-executor.ts:28-29](), [src/agent/tool-executor.ts:69-84](), [src/agent/tool-executor.ts:137-149]()

---

## Chat History Management

Dexter uses `InMemoryChatHistory` to provide context for multi-turn conversations while preventing token bloat.

- **Query Tracking:** Saves every user query to maintain turn continuity [src/controllers/agent-runner.ts:163-163]().
- **Turn Retrieval:** Provides the last few turns to the agent to maintain context [src/agent/agent.ts:140-140]().
- **Persistence:** `LongTermChatHistory` is used for disk-based storage across sessions [src/utils/index.ts:12-12]().

**Sources:** [src/utils/index.ts:8-13](), [src/agent/agent.ts:140-145](), [src/controllers/agent-runner.ts:163-163]()

---

## Scratchpad & Persistence

The `Scratchpad` is the single source of truth for a single query execution. It persists every action to a `.jsonl` file in `.dexter/scratchpad/` [src/agent/scratchpad.ts:66-101]().

- **Tool Tracking:** Records the number of times each tool is called and the specific queries used [src/agent/scratchpad.ts:180-191]().
- **Loop Prevention:** Provides warnings to the LLM if it repeats a similar query or approaches the suggested tool call limit (default 3 per tool) [src/agent/scratchpad.ts:131-175]().
- **Persistence:** Files are named with a timestamp and a hash of the query for easy debugging [src/agent/scratchpad.ts:91-97]().

**Sources:** [src/agent/scratchpad.ts:50-53](), [src/agent/scratchpad.ts:131-163](), [src/agent/scratchpad.ts:180-191]()

---

# Page: Agent Orchestrator

# Agent Orchestrator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/types.ts](src/agent/types.ts)

</details>



The `Agent` class is the central orchestrator of Dexter's execution model. It coordinates the iterative agent loop, manages interactions with language models, executes tools through the `AgentToolExecutor`, maintains execution state via `RunContext`, and streams real-time events to user interfaces.

For architectural context on how the agent fits into the overall system, see [Agent Execution Flow](). For details on the scratchpad state management, see [Scratchpad](). For tool execution specifics, see [Tool Executor](). For prompt construction, see [Prompt Generation]().

---

## Agent Class Structure

The `Agent` class is defined in [src/agent/agent.ts:40-356]() and encapsulates all state and logic needed to execute an agent run. It follows a factory pattern with a private constructor and a static `create()` method.

### Class Fields

| Field | Type | Purpose |
|-------|------|---------|
| `model` | `string` | LLM model identifier (e.g., "gpt-5.5", "claude-3-5-sonnet-20240620") [src/agent/agent.ts:41]() |
| `maxIterations` | `number` | Maximum agent loop iterations (default: 10) [src/agent/agent.ts:42]() |
| `tools` | `StructuredToolInterface[]` | Array of available tools from registry [src/agent/agent.ts:43]() |
| `toolMap` | `Map<string, StructuredToolInterface>` | Map of tool name to tool instance for fast lookup [src/agent/agent.ts:44]() |
| `toolExecutor` | `AgentToolExecutor` | Executor responsible for invoking tools and handling approvals [src/agent/agent.ts:45]() |
| `systemPrompt` | `string` | Pre-built system prompt containing soul, rules, and tool context [src/agent/agent.ts:46]() |
| `signal` | `AbortSignal?` | Optional abort signal for cancellation [src/agent/agent.ts:47]() |
| `memoryEnabled` | `boolean` | Whether persistent memory is active [src/agent/agent.ts:48]() |
| `messageQueue` | `MessageQueue?` | Queue for mid-run injection of new user messages [src/agent/agent.ts:49]() |
| `compactionFailures` | `number` | Counter for consecutive compaction failures to prevent loops [src/agent/agent.ts:50]() |

### Agent Class Diagram

```mermaid
classDiagram
    class Agent {
        -model: string
        -maxIterations: number
        -tools: StructuredToolInterface[]
        -toolMap: Map~string, StructuredToolInterface~
        -toolExecutor: AgentToolExecutor
        -systemPrompt: string
        -signal: AbortSignal
        -memoryEnabled: boolean
        -messageQueue: MessageQueue
        -compactionFailures: number
        +static create(config: AgentConfig): Agent
        +run(query: string, inMemoryHistory?: InMemoryChatHistory): AsyncGenerator~AgentEvent~
        -callModelWithStreaming(messages: BaseMessage[]): AsyncGenerator
        -handleDirectResponse(response: AIMessage, ctx: RunContext): AsyncGenerator~AgentEvent~
        -generateFinalAnswer(ctx: RunContext, messages: BaseMessage[]): AsyncGenerator~AgentEvent~
        -truncateMessages(messages: BaseMessage[], keepRounds: number): number
        -stripOldThinking(messages: BaseMessage[], keep: number): void
    }
    
    class AgentConfig {
        +model?: string
        +modelProvider?: string
        +maxIterations?: number
        +signal?: AbortSignal
        +channel?: string
        +requestToolApproval?: function
        +requestUserInput?: function
        +sessionApprovedTools?: Set~string~
        +memoryEnabled?: boolean
        +messageQueue?: MessageQueue
        +toolAllowlist?: string[]
        +systemPromptOverride?: string
    }
    
    class AgentToolExecutor {
        +executeAll(response: AIMessage, ctx: RunContext): AsyncGenerator
    }
    
    class RunContext {
        +query: string
        +iteration: number
        +startTime: number
        +scratchpad: Scratchpad
        +tokenCounter: TokenCounter
    }
    
    Agent ..> AgentConfig : "configured by [src/agent/agent.ts:53]"
    Agent *-- AgentToolExecutor : "delegates execution to [src/agent/agent.ts:62]"
    Agent ..> RunContext : "tracks state with [src/agent/agent.ts:136]"
```

**Sources:** [src/agent/agent.ts:40-75](), [src/agent/types.ts:41-77]()

---

## Agent Creation and Initialization

The `Agent` class uses a static factory method `create()` for initialization, which resolves tools based on the model and channel, loads memory context, and builds the system prompt.

### Factory Method Pattern

```mermaid
sequenceDiagram
    participant Client
    participant Agent
    participant Registry as "getTools [src/tools/registry.ts]"
    participant Memory as "MemoryManager [src/memory/index.ts]"
    participant Prompts as "buildSystemPrompt [src/agent/prompts.ts]"
    participant Constructor as "Agent Constructor [src/agent/agent.ts]"
    
    Client->>Agent: create(config)
    Agent->>Registry: getTools(model) [src/agent/agent.ts:79]
    Agent->>Memory: loadSessionContext() [src/agent/agent.ts:106]
    Agent->>Prompts: buildSystemPrompt(...) [src/agent/agent.ts:112]
    Agent->>Constructor: new Agent(...) [src/agent/agent.ts:122]
    Constructor-->>Agent: agent instance
    Agent-->>Client: agent instance
```

The `create()` method at [src/agent/agent.ts:77-123]() performs the following steps:

1. **Resolve tools**: Calls `getTools(model)` and `getToolConcurrencyMap(model)` to get model-appropriate tools and concurrency settings [src/agent/agent.ts:79-91]().
2. **Channel Filtering**: If the channel is not `cli`, it filters out `CLI_ONLY_TOOLS` like `ask_user_question` [src/agent/agent.ts:85-88]().
3. **Load Documents**: Loads `SOUL.md` and `RULES.md` to shape agent personality [src/agent/agent.ts:98-99]().
4. **Initialize Memory**: If enabled, loads persistent memory files and session context from the `MemoryManager` [src/agent/agent.ts:103-110]().
5. **Build system prompt**: Calls `buildSystemPrompt()` with all gathered context, or uses a `systemPromptOverride` if provided [src/agent/agent.ts:94-121]().

**Sources:** [src/agent/agent.ts:77-123](), [src/agent/prompts.ts:5-121]()

---

## Main Execution Loop

The `run()` method at [src/agent/agent.ts:128-242]() implements an asynchronous generator that yields events as the agent progresses through its iterative execution.

### Execution Flow

```mermaid
flowchart TB
    Start["run(query, inMemoryHistory)"] --> Init["createRunContext() [src/agent/run-context.ts]"]
    Init --> BuildMsg["Build Message Array [src/agent/agent.ts:141]"]
    BuildMsg --> LoopCheck{"iteration < maxIterations?"}
    
    LoopCheck -->|Yes| Microcompact["microcompactMessages() [src/agent/microcompact.ts]"]
    Microcompact --> StripThinking["stripOldThinking() [src/agent/agent.ts:160]"]
    StripThinking --> CallLLM["callModelWithStreaming() [src/agent/agent.ts:168]"]
    
    CallLLM --> HandleOverflow{"isContextOverflowError?"}
    HandleOverflow -->|Yes| Truncate["truncateMessages() [src/agent/agent.ts:182]"]
    Truncate --> CallLLM
    
    HandleOverflow -->|No| CheckTools{"hasToolCalls() [src/utils/ai-message.ts]"}
    CheckTools -->|No| CheckHistory{"Prior tool results?"}
    
    CheckHistory -->|No| DirectResponse["handleDirectResponse() [src/agent/agent.ts:221]"]
    CheckHistory -->|Yes| FinalAnswer["generateFinalAnswer() [src/agent/agent.ts:225]"]
    
    CheckTools -->|Yes| ExecTools["AgentToolExecutor.executeAll() [src/agent/tool-executor.ts]"]
    ExecTools --> DrainQueue["Drain messageQueue [src/agent/agent.ts:205]"]
    DrainQueue --> CompactCheck{"Threshold exceeded?"}
    
    CompactCheck -->|Yes| Compact["compactContext() [src/agent/compact.ts]"]
    CompactCheck -->|No| LoopCheck
    
    FinalAnswer --> Done["Yield 'done' event [src/agent/agent.ts:237]"]
    DirectResponse --> Done
```

### Key Loop Features

1. **Microcompaction**: Every turn, the agent performs lightweight trimming of old `ToolMessage` content to save tokens before the LLM call [src/agent/agent.ts:153-157]().
2. **Thinking Stripping**: To keep context clean, the agent strips reasoning text from all but the most recent 2 `AIMessage` objects [src/agent/agent.ts:160]().
3. **Streaming**: Responses are streamed via `streamLlmWithMessages`, providing real-time `stream_progress` and `thinking` events [src/agent/agent.ts:247-253]().
4. **Error Recovery**: If a context overflow error occurs, the agent automatically truncates the oldest rounds of the conversation and retries up to 2 times [src/agent/agent.ts:178-185]().
5. **Full Compaction**: If the token count exceeds the `autoCompactThreshold`, the agent triggers a full LLM-based compaction of the tool results [src/agent/agent.ts:212-215]().

**Sources:** [src/agent/agent.ts:128-242](), [src/agent/microcompact.ts:11-20](), [src/agent/compact.ts:14-35]()

---

## Response Handling

The agent handles two types of responses from the LLM:

### Direct Response (No Tools Called)

When the LLM provides an answer without calling tools and no prior tool results exist in the scratchpad, the `handleDirectResponse()` method is used [src/agent/agent.ts:285-300]().

- It yields a `done` event immediately [src/agent/agent.ts:292]().
- It bypasses the final answer generation phase to save latency and tokens.

### Final Answer Generation

The `generateFinalAnswer()` method at [src/agent/agent.ts:305-336]() produces the final response after tool execution:

1. **Yield answer_start**: Signals the UI that the research phase is over [src/agent/agent.ts:306]().
2. **Memory Flush**: If `memory_update` tools were called, it triggers a `runMemoryFlush()` to ensure persistent storage is updated before the final answer [src/agent/agent.ts:311-314]().
3. **Full Context**: Builds a final answer prompt including all research gathered in the scratchpad [src/agent/agent.ts:323]().
4. **Final Call**: Calls the LLM one last time without tool-binding to synthesize the final answer [src/agent/agent.ts:324]().

**Sources:** [src/agent/agent.ts:285-336](), [src/memory/flush.ts:12-25]()

---

## Event Streaming

The agent yields events as an `AsyncGenerator<AgentEvent>`, enabling real-time UI updates. These events are defined in [src/agent/types.ts:91-253]().

### Event Types Summary

| Event Type | Source | Purpose |
|------------|--------|---------|
| `thinking` | `Agent` | Streams the LLM's raw reasoning text [src/agent/agent.ts:260]() |
| `tool_start` | `AgentToolExecutor` | Indicates a tool is about to run [src/agent/agent.ts:192]() |
| `tool_end` | `AgentToolExecutor` | Contains the result of a tool execution [src/agent/agent.ts:192]() |
| `microcompact` | `Agent` | Reports token savings from per-turn trimming [src/agent/agent.ts:156]() |
| `compaction` | `Agent` | Reports status of full context summarization [src/agent/agent.ts:213]() |
| `queue_drain` | `Agent` | Reports injection of user messages during a run [src/agent/agent.ts:206]() |
| `stream_progress` | `Agent` | Accumulates character deltas for the working indicator [src/agent/agent.ts:251]() |
| `done` | `Agent` | Final completion event with answer and metrics [src/agent/agent.ts:237]() |

**Sources:** [src/agent/types.ts:91-253](), [src/agent/agent.ts:128-242]()

---

## Context and Message Management

The agent maintains a `BaseMessage[]` array that grows as the conversation progresses. It uses several utilities to manage the size of this array:

- **`stripOldThinking`**: Removes text content from old `AIMessage` objects while keeping the `tool_calls` property intact for continuity [src/agent/agent.ts:275-280]().
- **`truncateMessages`**: Removes full "rounds" (User -> Assistant -> Tool Results) from the start of the message history to recover from context window overflows [src/agent/agent.ts:338-356]().
- **`microcompactMessages`**: Truncates large `ToolMessage` content if it has already been processed in a previous turn [src/agent/microcompact.ts:11-45]().
- **`enforceResultBudget`**: Limits the size of individual tool outputs to prevent a single tool from exhausting the context window [src/agent/agent.ts:10]().

**Sources:** [src/agent/agent.ts:275-356](), [src/agent/microcompact.ts:11-45](), [src/utils/tool-result-budget.ts:1-10]()

---

# Page: Scratchpad

# Scratchpad

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/scratchpad.ts](src/agent/scratchpad.ts)
- [src/utils/index.ts](src/utils/index.ts)

</details>



The `Scratchpad` class serves as the agent's working memory during query execution, maintaining an append-only log of all work performed. It acts as the single source of truth for tool calls, results, and reasoning steps, tracking both in-memory state and persistent JSONL logs for debugging. The Scratchpad implements soft limit mechanisms to prevent retry loops and manages data compaction for efficient context usage. [src/agent/scratchpad.ts:56-65]()

For information about how the Scratchpad integrates into the overall agent execution flow, see [Agent Execution Flow](3.2). For details on how Scratchpad data is used in prompts, see [Prompt Generation](4.3). For context selection and token budget management, see [Context Management System](3.6).

---

## Core Architecture

The Scratchpad operates as an append-only log that persists all agent work to disk while maintaining in-memory state for fast access. Each query execution creates a new Scratchpad instance with a unique timestamped JSONL file. [src/agent/scratchpad.ts:66-101]()

### Scratchpad Lifecycle Diagram

```mermaid
graph TB
    QueryStart["Agent.run() starts<br/>new query"]
    Init["new Scratchpad(query)<br/>src/agent/scratchpad.ts:84"]
    CreateFile["Create JSONL file<br/>src/agent/scratchpad.ts:97"]
    InitEntry["Append init entry<br/>type: 'init'"]
    
    ToolExec["Tool execution<br/>AgentToolExecutor.execute()"]
    Record["scratchpad.recordToolCall()<br/>src/agent/scratchpad.ts:180"]
    AddResult["scratchpad.addToolResult()<br/>src/agent/scratchpad.ts:108"]
    
    Thinking["LLM reasoning text"]
    AddThinking["scratchpad.addThinking()<br/>src/agent/scratchpad.ts:219"]
    
    IterPrompt["Build iteration prompt<br/>scratchpad.getToolSummaries()"]
    
    FinalAnswer["Generate final answer"]
    GetContexts["scratchpad.getToolResults()<br/>src/agent/scratchpad.ts:326"]
    
    QueryStart --> Init
    Init --> CreateFile
    CreateFile --> InitEntry
    
    InitEntry --> ToolExec
    ToolExec --> Record
    Record --> AddResult
    
    AddResult --> Thinking
    Thinking --> AddThinking
    
    AddThinking --> IterPrompt
    IterPrompt --> ToolExec
    
    IterPrompt --> FinalAnswer
    FinalAnswer --> GetContexts
```

**Sources:** [src/agent/scratchpad.ts:84-120](), [src/agent/scratchpad.ts:180-191](), [src/agent/scratchpad.ts:219-224](), [src/agent/scratchpad.ts:326-348]()

---

## Data Structures

The Scratchpad uses specialized interfaces to track the state of agent reasoning and tool interactions.

### ScratchpadEntry Types

| Field | Type | Description | Used In |
|-------|------|-------------|---------|
| `type` | `'init' \| 'tool_result' \| 'thinking'` | Entry type discriminator | All entries [src/agent/scratchpad.ts:16]() |
| `timestamp` | `string` | ISO 8601 timestamp | All entries [src/agent/scratchpad.ts:17]() |
| `content` | `string?` | Query text or reasoning | `init`, `thinking` [src/agent/scratchpad.ts:19]() |
| `toolName` | `string?` | Tool identifier | `tool_result` [src/agent/scratchpad.ts:21]() |
| `args` | `Record<string, unknown>?` | Tool input arguments | `tool_result` [src/agent/scratchpad.ts:22]() |
| `result` | `unknown?` | Parsed JSON or string | `tool_result` [src/agent/scratchpad.ts:23]() |

**Sources:** [src/agent/scratchpad.ts:15-24]()

### Code Entity Association

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["User's Question"]
        Reasoning["Agent's 'Thinking'"]
        Data["Tool Output Data"]
    end
    
    subgraph "Code Entity Space (src/agent/scratchpad.ts)"
        InitEntry["ScratchpadEntry { type: 'init' }"]
        ThinkingEntry["ScratchpadEntry { type: 'thinking' }"]
        ResultEntry["ScratchpadEntry { type: 'tool_result' }"]
        
        LogFile["JSONL Persistence"]
    end
    
    UserQuery -.-> InitEntry
    Reasoning -.-> ThinkingEntry
    Data -.-> ResultEntry
    
    InitEntry --> LogFile
    ThinkingEntry --> LogFile
    ResultEntry --> LogFile
```

**Sources:** [src/agent/scratchpad.ts:15-24](), [src/agent/scratchpad.ts:405-414]()

---

## File Persistence

The Scratchpad creates a unique JSONL file for each query execution in the `.dexter/scratchpad/` directory. [src/agent/scratchpad.ts:67-68]()

### File Naming Convention

Files are named using a combination of a timestamp and a hash of the query:
1. **Hash**: MD5 hash of the query, sliced to 12 characters [src/agent/scratchpad.ts:91]().
2. **Timestamp**: ISO timestamp formatted as `YYYY-MM-DD-HHMMSS` [src/agent/scratchpad.ts:93-96]().
3. **Path**: Resulting path is `join(this.scratchpadDir, \`\${timestamp}_\${hash}.jsonl\`)` [src/agent/scratchpad.ts:97]().

**Sources:** [src/agent/scratchpad.ts:87-97]()

---

## Tool Limit System

To prevent infinite loops or excessive API usage, the Scratchpad implements a soft limit system. These limits provide warnings to the LLM rather than hard blocks, allowing the model to decide if it needs to adjust its strategy. [src/agent/scratchpad.ts:62-65]()

### Tool Limit Configuration

| Property | Default Value | Description |
|----------|---------------|-------------|
| `maxCallsPerTool` | `3` | Maximum suggested calls per tool per query [src/agent/scratchpad.ts:51]() |
| `similarityThreshold` | `0.7` | Threshold (0-1) for detecting repeated queries [src/agent/scratchpad.ts:52]() |

**Sources:** [src/agent/scratchpad.ts:29-34](), [src/agent/scratchpad.ts:50-53]()

### Similarity Detection

The Scratchpad uses a similarity algorithm to detect if the agent is repeating the same search query multiple times. It tokenizes queries, filters out short words, and calculates the intersection over union of word sets to help prevent retry loops. [src/agent/scratchpad.ts:255-293]()

**Sources:** [src/agent/scratchpad.ts:255-293]()

---

## Context Management & Compaction

The Scratchpad manages the growth of the context window through two primary mechanisms: context clearing and compaction.

### Compaction State

The Scratchpad tracks compaction state in-memory to help the agent manage long-running tasks:
- `compactionSummary`: An LLM-generated summary of work performed before a compaction boundary [src/agent/scratchpad.ts:81]().
- `compactionBoundaryIndex`: The index in the log where the summary replaces previous entries [src/agent/scratchpad.ts:82]().
- `clearedToolIndices`: A set of indices for tool results that have been "cleared" from the active context window [src/agent/scratchpad.ts:77]().

**Sources:** [src/agent/scratchpad.ts:75-82]()

### Context Retrieval Flow

```mermaid
graph TD
    subgraph "src/agent/scratchpad.ts"
        GetResults["getToolResults()"]
        Summary["compactionSummary"]
        Boundary["compactionBoundaryIndex"]
        Cleared["clearedToolIndices"]
    end

    GetResults --> CheckCompaction{Is Compacted?}
    CheckCompaction -- "Yes" --> ReturnSummary["Summary + Results after Boundary"]
    CheckCompaction -- "No" --> FilterCleared["Filter out clearedToolIndices"]
    
    ReturnSummary --> FinalOutput["List of ToolCallRecord"]
    FilterCleared --> FinalOutput
```

**Sources:** [src/agent/scratchpad.ts:326-348]()

---

## API Reference

### Core Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `addToolResult` | `(toolName, args, result)` | Adds a `tool_result` entry and parses JSON strings safely [src/agent/scratchpad.ts:108-120](). |
| `canCallTool` | `(toolName, query?)` | Checks if a tool call is within suggested limits and returns warnings [src/agent/scratchpad.ts:131-175](). |
| `recordToolCall` | `(toolName, query?)` | Increments call counts and tracks queries for similarity [src/agent/scratchpad.ts:180-191](). |
| `addThinking` | `(thought)` | Adds a `thinking` entry for agent reasoning [src/agent/scratchpad.ts:219-224](). |
| `setCompaction` | `(summary, boundaryIndex)` | Sets the compaction state for the scratchpad [src/agent/scratchpad.ts:232-235](). |
| `clearToolResults` | `(indices)` | Marks specific tool results as cleared from context [src/agent/scratchpad.ts:243-247](). |
| `getToolResults` | `()` | Returns tool results, respecting compaction and clearing states [src/agent/scratchpad.ts:326-348](). |

**Sources:** [src/agent/scratchpad.ts:108-348]()

### Utility Functions

- `parseResultSafely(result)`: Attempts to parse tool output as JSON for cleaner logs; falls back to string [src/agent/scratchpad.ts:299-306]().
- `stringifyResult(result)`: Re-serializes parsed results back to strings for LLM consumption [src/agent/scratchpad.ts:312-317]().
- `readEntries()`: Reads the underlying JSONL file and returns an array of `ScratchpadEntry` objects [src/agent/scratchpad.ts:405-414]().

**Sources:** [src/agent/scratchpad.ts:299-414]()

---

# Page: Prompt Generation

# Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/prompts.ts](src/agent/prompts.ts)

</details>



## Purpose and Scope

This document details the implementation of prompt generation functions in Dexter's agent system. These functions construct the LLM prompts used throughout the agent's execution lifecycle, including system prompts, iteration prompts, and final answer prompts.

For architectural context about the prompt system, see [Prompt System](). For how the `Agent` class orchestrates these prompts, see [Agent Orchestrator](). For context management and token budget handling, see [Context Management System]().

---

## Overview

All prompt generation functions are located in [src/agent/prompts.ts:1-382](). The system implements a dynamic prompt construction strategy that adapts based on the communication channel (e.g., CLI vs. WhatsApp), available tools, discovered skills, and persistent memory context.

| Prompt Type | Function | Purpose | When Used |
|-------------|----------|---------|-----------|
| System | `buildSystemPrompt()` | Establishes agent identity, tool descriptions, behavior guidelines, and memory context | Once per query initialization [src/agent/agent.ts:90-98]() |
| Iteration | `buildIterationPrompt()` | Provides query + tool summaries + usage status | Each agent iteration loop [src/agent/agent.ts:420-424]() |
| Final Answer | `buildFinalAnswerPrompt()` | Provides query + full tool results for final synthesis | After loop completes [src/agent/agent.ts:394-397]() |
| Tool Summary | `buildToolSummaryPrompt()` | Generates concise tool result summaries for context management | After each tool execution [src/agent/agent.ts:474-489]() |
| Context Selection | `buildContextSelectionPrompt()` | Selects essential results when over token budget | When final context exceeds limit [src/agent/agent.ts:663-672]() |

**Sources:** [src/agent/prompts.ts:1-382](), [src/agent/agent.ts:1-100]()

---

## Prompt Generation Architecture

The following diagram illustrates how prompt generation functions are called during agent execution and their data sources:

Title: Prompt Generation Data Flow
```mermaid
flowchart TD
    Agent["Agent.run()"]
    Scratchpad["Scratchpad"]
    ToolRegistry["getTools()"]
    SkillDiscovery["discoverSkills()"]
    Memory["MemoryManager"]
    
    subgraph "Initialization"
        BSP["buildSystemPrompt()"]
        BTD["buildCompactToolDescriptions()"]
        BSS["buildSkillsSection()"]
        BMS["buildMemorySection()"]
        GCD["getCurrentDate()"]
    end
    
    subgraph "Iteration Loop"
        BIP["buildIterationPrompt()"]
        GTS["Scratchpad.getToolSummaries()"]
        FTUFP["Scratchpad.formatToolUsageForPrompt()"]
    end
    
    subgraph "Tool Execution"
        BTSP["buildToolSummaryPrompt()"]
        SummarizeLLM["callLlm (fast model)"]
    end
    
    subgraph "Final Answer"
        BFAP["buildFinalAnswerPrompt()"]
        GFCWS["Scratchpad.getFullContextsWithSummaries()"]
        BCSP["buildContextSelectionPrompt()"]
    end
    
    Agent -->|"Agent.create()"| BSP
    BSP --> BTD
    BSP --> BSS
    BSP --> BMS
    BSP --> GCD
    BTD --> ToolRegistry
    BSS --> SkillDiscovery
    BMS --> Memory
    
    Agent -->|"each iteration"| BIP
    BIP --> GTS
    BIP --> FTUFP
    GTS --> Scratchpad
    FTUFP --> Scratchpad
    
    Agent -->|"after tool call"| BTSP
    BTSP --> SummarizeLLM
    SummarizeLLM -->|"summary"| Scratchpad
    
    Agent -->|"before final answer"| BFAP
    BFAP --> GFCWS
    GFCWS --> Scratchpad
    
    BFAP -->|"if over budget"| BCSP
```

**Sources:** [src/agent/agent.ts:72-100](), [src/agent/prompts.ts:1-273]()

---

## System Prompt Generation

### buildSystemPrompt()

The `buildSystemPrompt()` function creates the foundational system prompt. It is highly modular, incorporating external documents like `SOUL.md` and `RULES.md` if they exist.

**Function Signature:**
```typescript
export function buildSystemPrompt(
  model: string,
  soulContent: string | null,
  channel?: string,
  groupContext?: GroupContext,
  memoryFiles: string[] = [],
  memoryContext?: string | null,
  rulesContent?: string | null,
): string
```

**Location:** [src/agent/prompts.ts:208-257]()

### System Prompt Composition

The system prompt is composed of several distinct blocks:

Title: System Prompt Composition
```mermaid
flowchart LR
    subgraph "SystemPromptBuilder"
        Identity["Identity & Date<br/>getCurrentDate()"]
        Channel["Channel Profile<br/>getChannelProfile(channel)"]
        Soul["Soul Document<br/>SOUL.md"]
        Memory["Memory Context<br/>buildMemorySection()"]
        Tools["Tool Descriptions<br/>buildCompactToolDescriptions()"]
        Skills["Skills Metadata<br/>buildSkillsSection()"]
        Rules["Custom Rules<br/>RULES.md"]
    end
    
    Identity --> Channel
    Channel --> Soul
    Soul --> Memory
    Memory --> Tools
    Tools --> Skills
    Skills --> Rules
```

**Sources:** [src/agent/prompts.ts:208-257]()

### Memory Integration

The system prompt includes a dedicated section for persistent memory, instructing the agent on how to use `memory_search` and `memory_update`.

**Key Memory Policies:** [src/agent/prompts.ts:105-111]()
- **Personalization:** Before giving personalized financial advice (buy/sell, portfolio), the agent **ALWAYS** calls `memory_search` [src/agent/prompts.ts:106]() to recall user goals and risk tolerance.
- **Verification:** Before editing/deleting memories, the agent uses `memory_get` to verify exact text [src/agent/prompts.ts:118]().

**Sources:** [src/agent/prompts.ts:88-119]()

### Channel Profiles

The prompt adapts its formatting and behavior guidelines based on the `ChannelProfile`. For example, the `whatsapp` channel profile might have different table formatting rules than the `cli` profile [src/agent/prompts.ts:219-224]().

**Location:** [src/agent/prompts.ts:6](), [src/agent/channels.ts:1-50]()

### Skills Integration

Skills provide specialized workflows (e.g., DCF valuation). The prompt instructs the agent to invoke a skill **IMMEDIATELY** as its first action if a relevant skill is available [src/agent/prompts.ts:83]().

**Sources:** [src/agent/prompts.ts:67-86](), [src/skills/index.ts:1-30]()

---

## Iteration Prompt Generation

### buildIterationPrompt()

Rebuilt after each tool execution, this prompt provides the LLM with accumulated context via **summaries** to manage the context window.

**Location:** [src/agent/prompts.ts:272-292]()

**Structure:**
1. **Original Query:** Reminds the LLM of the user's intent [src/agent/prompts.ts:278]().
2. **Tool Summaries:** LLM-generated 1-sentence descriptions of tool results [src/agent/prompts.ts:281]().
3. **Tool Usage Status:** Current call counts and warnings about limits from `Scratchpad.formatToolUsageForPrompt()` [src/agent/prompts.ts:284]().
4. **Guidance:** Instructions to respond directly if data is sufficient, otherwise identify gaps [src/agent/prompts.ts:287-290]().

**Sources:** [src/agent/prompts.ts:272-292](), [src/agent/agent.ts:420-424]()

---

## Final Answer Prompt Generation

### buildFinalAnswerPrompt()

Constructed with **full tool result data** (unless over budget) to generate the final response.

**Location:** [src/agent/prompts.ts:302-312]()

**Answer Instructions:** [src/agent/prompts.ts:311]()
- "Answer the user's query using this data. Do not ask the user to provide additional data, paste values, or reference JSON/API internals."

**Sources:** [src/agent/prompts.ts:302-312](), [src/agent/agent.ts:394-397]()

---

## Tool Summary Prompt Generation

### buildToolSummaryPrompt()

Used to generate the concise summaries stored in the scratchpad.

**Location:** [src/agent/prompts.ts:322-338]()

**Format Requirement:** [src/agent/prompts.ts:336-337]()
- `[tool_call] -> [what was learned]`
- Example: `financial_search(query="AAPL revenue") -> Retrieved FY2024 revenue of $394.3B`

**Sources:** [src/agent/prompts.ts:322-338](), [src/agent/agent.ts:474-489]()

---

## Context Selection Prompt

### buildContextSelectionPrompt()

When tool results exceed the token budget, this prompt asks a "fast" LLM to select which indices are essential for inclusion in the final answer context.

**Location:** [src/agent/prompts.ts:349-369]()

**Selection Logic:** [src/agent/agent.ts:663-704]()
1. Prepare summaries with token costs.
2. Ask LLM for essential indices [src/agent/prompts.ts:366-368]().
3. Build context using full data for selected indices and summaries for the rest.

**Sources:** [src/agent/prompts.ts:349-369](), [src/agent/agent.ts:663-704]()

---

## Helper Functions

### loadSoulDocument() & loadRulesDocument()

These functions allow for user customization of the agent's "personality" and "rules" via local Markdown files.

- `loadSoulDocument()`: Looks for `SOUL.md` in the `.dexter/` directory using `dexterPath('SOUL.md')` [src/agent/prompts.ts:33](), falling back to the bundled version in the root directory [src/agent/prompts.ts:40]().
- `loadRulesDocument()`: Looks for `.dexter/RULES.md` for user-defined research rules [src/agent/prompts.ts:55]().

**Sources:** [src/agent/prompts.ts:32-61](), [SOUL.md:1-84]()

---

# Page: Tool Registry

# Tool Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/registry.ts](src/tools/registry.ts)

</details>



The Tool Registry is the central system for managing tool availability and discovery in Dexter. It maintains a catalog of all tools that the agent can use, associates each tool with rich descriptions for prompt injection, and conditionally registers tools based on environment configuration. The registry serves as the bridge between tool implementations and the agent's execution system.

For information about how registered tools are executed, see [Tool Executor](4.7). For an overview of the tool ecosystem architecture, see [Tool System Architecture](3.7). For guidance on creating new tools, see [Creating New Tools](5.11).

## Core Concepts

### RegisteredTool Interface

The registry uses the `RegisteredTool` interface to combine tool instances with their metadata and descriptions:

[src/tools/registry.ts:27-38]()

```typescript
export interface RegisteredTool {
  name: string;                      // Tool name (must match the tool's name property)
  tool: StructuredToolInterface;     // LangChain tool instance
  description: string;               // Rich description for system prompt
  compactDescription: string;        // 1-2 sentence description for token-optimization
  concurrencySafe: boolean;          // Whether the tool can run in parallel
}
```

This structure allows the registry to:
- Provide tool instances to the LLM for function calling (`tool` field) [src/tools/registry.ts:31-31]().
- Inject rich usage guidance into system prompts (`description` field) [src/tools/registry.ts:32-33]().
- Support token-efficient prompts via `compactDescription` [src/tools/registry.ts:34-35]().
- Inform the execution engine about thread safety via `concurrencySafe` [src/tools/registry.ts:36-37]().

### Tool Description System

Tool descriptions are imported from specialized modules (e.g., `src/tools/finance/`, `src/tools/search/`) and provide detailed guidance including:
- When to use the tool vs. when NOT to use it [src/tools/registry.ts:13-18]().
- Expected parameters and return values.
- Usage examples and best practices.

Sources: [src/tools/registry.ts:27-38](), [src/tools/registry.ts:13-18]()

## Tool Registry Architecture

The registry provides functions to discover and format tools for different consumers.

### Code Entity to System Space Mapping

```mermaid
graph TB
    subgraph "Code Entity Space (src/tools/)"
        getToolRegistry["getToolRegistry(model)"]
        getTools["getTools(model)"]
        buildCompact["buildCompactToolDescriptions(model)"]
        
        subgraph "Tool Factories & Singletons"
            createGetFinancials["createGetFinancials(model)"]
            createGetMarketData["createGetMarketData(model)"]
            createWebFetch["createWebFetch(model)"]
            browserTool["browserTool"]
            createSpawnSubagent["createSpawnSubagent(model)"]
            skillTool["skillTool"]
        end
    end
    
    subgraph "Natural Language Space (Prompts)"
        SysPrompt["System Prompt Context"]
        ToolInstructions["'When to Use' Guidelines"]
        CompactList["Token-Optimized Tool List"]
    end
    
    getToolRegistry -- "calls" --> createGetFinancials
    getToolRegistry -- "calls" --> createGetMarketData
    getToolRegistry -- "calls" --> createWebFetch
    getToolRegistry -- "calls" --> createSpawnSubagent
    
    getTools -- "maps to" --> toolInstances["StructuredToolInterface[]"]
    buildCompact -- "formats" --> CompactList
    
    toolInstances -- "bound to" --> LLM["LLM Function Calling"]
    getToolRegistry -- "provides" --> ToolInstructions
    ToolInstructions -- "injected into" --> SysPrompt
```

**Tool Registry Mapping**
This diagram shows how TypeScript functions in `src/tools/registry.ts` bridge raw tool code to the natural language instructions used by the LLM.

Sources: [src/tools/registry.ts:47-161](), [src/tools/registry.ts:204-206](), [src/tools/registry.ts:225-231]()

## Registry Functions

### getToolRegistry(model)

The core function that assembles the complete tool registry based on environment variables:

[src/tools/registry.ts:47-161]()

**Functionality:**
- Instantiates core financial tools using the provided `model` string for internal routing [src/tools/registry.ts:49-76]().
- Registers subagent orchestration and user interaction tools (`spawn_subagent`, `ask_user_question`) [src/tools/registry.ts:77-90]().
- Registers web tools including `web_fetch` and the Playwright-based `browser` [src/tools/registry.ts:91-104]().
- Registers filesystem tools (read, write, edit) [src/tools/registry.ts:105-125]().
- Registers system management tools (`heartbeat`, `cron`) [src/tools/registry.ts:126-139]().
- Registers memory management tools for persistent context [src/tools/registry.ts:140-160]().
- **Conditional Logic:** Dynamically builds the `web_search` tool based on available API keys (`EXASEARCH_API_KEY`, `PERPLEXITY_API_KEY`, or `TAVILY_API_KEY`) [src/tools/registry.ts:165-167]().
- **Skill Discovery:** Calls `discoverSkills()` to dynamically register the `skill` tool if custom workflows exist [src/tools/registry.ts:20-20]().

### getTools(model)

A wrapper that extracts only the LangChain `StructuredToolInterface` instances for LLM binding:

[src/tools/registry.ts:204-206]()

### buildCompactToolDescriptions(model)

Generates a bulleted list of tools with their `compactDescription` for use in prompts where token count is a concern (e.g., subagent prompts):

[src/tools/registry.ts:225-231]()

Sources: [src/tools/registry.ts:47-231]()

## Tool Registration Process

The registry follows a priority-based and conditional registration pattern:

```mermaid
flowchart TD
    Start["getToolRegistry(model)"] --> Core["Register Financial & System Tools<br/>(get_financials, browser, spawn_subagent, etc.)"]
    Core --> WebCheck{"Web Search Key?"}
    
    WebCheck -- "EXASEARCH_API_KEY" --> Exa["web_search uses Exa fallback chain"]
    WebCheck -- "PERPLEXITY_API_KEY" --> Perp["web_search uses Perplexity fallback chain"]
    WebCheck -- "TAVILY_API_KEY" --> Tav["web_search uses Tavily fallback chain"]
    
    Exa --> XCheck{"X_BEARER_TOKEN?"}
    Perp --> XCheck
    Tav --> XCheck
    WebCheck -- "None" --> XCheck
    
    XCheck -- "Yes" --> XTool["Register x_search"]
    XCheck -- "No" --> SkillCheck["discoverSkills()"]
    XTool --> SkillCheck
    
    SkillCheck -- "count > 0" --> AddSkill["Register skill tool"]
    SkillCheck -- "0" --> Done["Return RegisteredTool[]"]
    AddSkill --> Done
```

**Conditional Registration Flow**
This diagram illustrates the logic in `getToolRegistry` that determines which tools are available to the agent based on the environment configuration and discovered skills.

Sources: [src/tools/registry.ts:163-195]()

## Core Registered Tools

The following tools are standard in the Dexter environment:

| Tool Name | Factory / Instance | Concurrency Safe | Purpose |
| :--- | :--- | :--- | :--- |
| `get_financials` | `createGetFinancials` | Yes | Financial statements and metrics [src/tools/registry.ts:49-55]() |
| `get_market_data` | `createGetMarketData` | Yes | Prices, news, and insider trades [src/tools/registry.ts:57-62]() |
| `read_filings` | `createReadFilings` | Yes | SEC filings (10-K, 10-Q, 8-K) [src/tools/registry.ts:64-69]() |
| `spawn_subagent` | `createSpawnSubagent` | Yes | Delegate tasks to isolated subagents [src/tools/registry.ts:77-83]() |
| `web_fetch` | `createWebFetch` | Yes | URL to Markdown summarization [src/tools/registry.ts:91-97]() |
| `browser` | `browserTool` | Yes | Interactive Playwright navigation [src/tools/registry.ts:98-104]() |
| `write_file` | `writeFileTool` | **No** | Create or overwrite local files [src/tools/registry.ts:112-118]() |
| `memory_update` | `memoryUpdateTool` | **No** | Add/edit persistent memory entries [src/tools/registry.ts:155-160]() |

Sources: [src/tools/registry.ts:49-160]()

## Integration with Agent Execution

The registry is utilized during the Agent's initialization and every iteration loop:

1. **Initialization:** The `Agent` class calls `getTools(model)` to bind the available function definitions to the LLM [src/tools/registry.ts:204-206]().
2. **Prompting:** The `buildSystemPrompt` function uses `buildToolDescriptions(model)` to provide the agent with its "manual" [src/tools/registry.ts:214-222]().
3. **Execution:** When the LLM requests a tool call by name, the `AgentToolExecutor` uses the registry to find the corresponding `StructuredToolInterface` instance [src/tools/registry.ts:31-31]().

Sources: [src/tools/registry.ts:27-231]()

---

# Page: Chat History Management

# Chat History Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/in-memory-chat-history.ts](src/utils/in-memory-chat-history.ts)
- [src/utils/long-term-chat-history.ts](src/utils/long-term-chat-history.ts)
- [src/utils/tokens.ts](src/utils/tokens.ts)

</details>



This document describes the chat history management system that enables Dexter to maintain context across multi-turn conversations. The system utilizes two primary mechanisms: `InMemoryChatHistory` for managing the current session's conversational flow and `LongTermChatHistory` for persistent storage and input navigation.

## Overview

Dexter manages chat history through two distinct layers:

1.  **In-Memory Session History**: Tracks the current conversation's queries, answers, and LLM-generated summaries to provide context for multi-turn reasoning.
2.  **Long-Term Persistent History**: Saves user messages and agent responses to disk in `.dexter/messages/chat_history.json` to enable cross-session persistence and CLI input history navigation.

**Sources**: [src/utils/in-memory-chat-history.ts:24-26](), [src/utils/long-term-chat-history.ts:25-28]()

## Architecture

The following diagram illustrates how the history components bridge the user's natural language input with the internal code entities.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserQuery["'What is Apple's PE ratio?'"]
        AgentResponse["'Apple's PE ratio is 31.5...'"]
    end

    subgraph "Code Entity Space: Session Management"
        IMCH["InMemoryChatHistory<br/>(src/utils/in-memory-chat-history.ts)"]
        MessageObj["Message Interface<br/>{query, answer, summary}"]
        SummaryGen["generateSummary()<br/>(LLM Call)"]
    end

    subgraph "Code Entity Space: Persistence"
        LTCH["LongTermChatHistory<br/>(src/utils/long-term-chat-history.ts)"]
        JSONFile[".dexter/messages/chat_history.json"]
        ConvEntry["ConversationEntry<br/>{userMessage, agentResponse}"]
    end

    UserQuery --> |"saveUserQuery()"| IMCH
    UserQuery --> |"addUserMessage()"| LTCH
    AgentResponse --> |"saveAnswer()"| IMCH
    AgentResponse --> |"updateAgentResponse()"| LTCH
    
    IMCH --> MessageObj
    MessageObj --> SummaryGen
    LTCH --> JSONFile
    JSONFile --> ConvEntry
```

**Sources**: [src/utils/in-memory-chat-history.ts:10-15](), [src/utils/long-term-chat-history.ts:10-15](), [src/utils/long-term-chat-history.ts:21-22]()

## In-Memory Chat History

The `InMemoryChatHistory` class manages the immediate context of a conversation. It uses a hybrid approach for history injection: recent turns receive full text, while older turns are represented by LLM-generated summaries to conserve the context window.

### Message Structure
Each turn is stored as a `Message` object:
[src/utils/in-memory-chat-history.ts:10-15]()
*   `id`: Numerical identifier.
*   `query`: The user's input string.
*   `answer`: The final response from the agent (null while processing).
*   `summary`: A 1-2 sentence distillation of the answer produced by `generateSummary()`.

### Context Injection Strategy
When the agent requests history via `getRecentTurnsAsMessages()`, the system applies a sliding window logic:
[src/utils/in-memory-chat-history.ts:102-122]()
*   **Full Answer Turns**: The most recent 3 turns (defined by `FULL_ANSWER_TURNS` [src/utils/in-memory-chat-history.ts:5-5]()) include the complete `answer` text.
*   **Summarized Turns**: Turns older than the limit include only the `summary` (falling back to the full `answer` if summary is unavailable) to save tokens.
*   **Limit**: Defaults to 10 turns (`DEFAULT_HISTORY_LIMIT` [src/utils/in-memory-chat-history.ts:4-4]()).

### Summarization Logic
When `saveAnswer()` is called, the system triggers an LLM call using the `MESSAGE_SUMMARY_SYSTEM_PROMPT`. It provides the query and the first 1500 characters of the answer to generate a concise 1-2 sentence summary.
[src/utils/in-memory-chat-history.ts:20-21](), [src/utils/in-memory-chat-history.ts:47-64]()

**Sources**: [src/utils/in-memory-chat-history.ts:4-5](), [src/utils/in-memory-chat-history.ts:27-35](), [src/utils/in-memory-chat-history.ts:81-89]()

## Long-Term Chat History

The `LongTermChatHistory` class provides persistent storage for user messages and agent responses. It is primarily used by the CLI for input history navigation (scrolling through previous commands).

### Data Flow & Persistence
The history is stored in a JSON stack where the most recent message is always at index 0 (`unshift`).

```mermaid
sequenceDiagram
    participant CLI as "CLI Application"
    participant LTCH as "LongTermChatHistory"
    participant FS as "File System"

    CLI->>LTCH: "addUserMessage(text)"
    LTCH->>LTCH: "load() if needed"
    LTCH->>LTCH: "messages.unshift({ id, userMessage, ... })"
    LTCH->>FS: "writeFile(chat_history.json)"
    
    Note over CLI, FS: "Agent finishes processing"
    
    CLI->>LTCH: "updateAgentResponse(text)"
    LTCH->>LTCH: "messages[0].agentResponse = text"
    LTCH->>FS: "writeFile(chat_history.json)"
```

### Key Functions
*   **`load()`**: Reads history from `.dexter/messages/chat_history.json`. If the file is missing or corrupt, it initializes an empty stack. [src/utils/long-term-chat-history.ts:42-61]()
*   **`addUserMessage(message)`**: Prepends a new entry to the history with a unique timestamp-based ID. [src/utils/long-term-chat-history.ts:82-97]()
*   **`getMessageStrings()`**: Returns a deduplicated list of user queries. This implements logic similar to `HISTCONTROL=ignoredups` in Unix shells, preventing consecutive duplicate entries from appearing in history navigation. [src/utils/long-term-chat-history.ts:126-137]()

**Sources**: [src/utils/long-term-chat-history.ts:29-40](), [src/utils/long-term-chat-history.ts:103-112]()

## Token Management & Compaction

Chat history management is tightly coupled with the context window. The `estimateTokens` utility provides character-based estimation (~3.5 chars per token) to determine when history or tool results must be compacted.

[src/utils/tokens.ts:18-20]()

| Constant | Value | Purpose |
| :--- | :--- | :--- |
| `AUTOCOMPACT_BUFFER_TOKENS` | 13,000 | Buffer before limit to trigger compaction [src/utils/tokens.ts:27-27]() |
| `MAX_OUTPUT_TOKENS_FOR_SUMMARY` | 20,000 | Reserved space for LLM output [src/utils/tokens.ts:30-30]() |
| `DEFAULT_CONTEXT_WINDOW` | 128,000 | Fallback window size [src/utils/tokens.ts:33-33]() |

The system uses `getAutoCompactThreshold()` to decide when the conversation history and scratchpad results are becoming too large for the model's effective context window.

**Sources**: [src/utils/tokens.ts:27-52]()

## API Reference

### InMemoryChatHistory
| Method | Description |
| :--- | :--- |
| `saveUserQuery(query)` | Adds a new query to the session history. [src/utils/in-memory-chat-history.ts:69-76]() |
| `saveAnswer(answer)` | Completes the last turn and triggers summarization. [src/utils/in-memory-chat-history.ts:81-89]() |
| `getRecentTurnsAsMessages()` | Converts history to LangChain `BaseMessage` objects for prompt construction. [src/utils/in-memory-chat-history.ts:102-122]() |
| `pruneLastTurn()` | Removes the most recent turn (used for heartbeat cleanup). [src/utils/in-memory-chat-history.ts:135-139]() |
| `setModel(model)` | Updates the model used for summary generation. [src/utils/in-memory-chat-history.ts:40-42]() |

### LongTermChatHistory
| Method | Description |
| :--- | :--- |
| `load()` | Initializes history from disk. [src/utils/long-term-chat-history.ts:42-61]() |
| `addUserMessage(msg)` | Persists a user message to the stack. [src/utils/long-term-chat-history.ts:82-97]() |
| `updateAgentResponse(res)` | Updates the latest entry with the agent's response. [src/utils/long-term-chat-history.ts:103-112]() |
| `getMessageStrings()` | Provides deduplicated strings for CLI history navigation. [src/utils/long-term-chat-history.ts:126-137]() |

**Sources**: [src/utils/in-memory-chat-history.ts:27-147](), [src/utils/long-term-chat-history.ts:29-138]()

---

# Page: CLI Application

# CLI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/components/chat-log.ts](src/components/chat-log.ts)
- [src/components/custom-editor.ts](src/components/custom-editor.ts)
- [src/controllers/input-history.ts](src/controllers/input-history.ts)
- [src/index.tsx](src/index.tsx)
- [src/theme.ts](src/theme.ts)

</details>



## Purpose and Scope

The CLI Application is Dexter's terminal-based entry point and user interface. It is built using `@mariozechner/pi-tui`, a component-based Terminal User Interface (TUI) library. The application provides a real-time, interactive environment for financial research, featuring live tool execution tracking, model selection, and command processing.

This page documents:
1. The application entry point and initialization.
2. The CLI orchestrator and its controller-based architecture.
3. The TUI component tree and event rendering system.

---

## Entry Point and Initialization

The application starts at `src/index.tsx`, which serves as a lightweight bootstrap script.

Title: CLI Startup Flow
```mermaid
graph TD
    Start["src/index.tsx"]
    DotEnv["dotenv.config()"]
    RunCli["runCli() (src/cli.ts)"]
    
    Start --> DotEnv
    DotEnv --> RunCli
```

### Initialization Sequence
1. **Environment Loading**: Loads variables from `.env` using `dotenv` [src/index.tsx:1-6]().
2. **CLI Execution**: Invokes `runCli()`, which initializes the `TUI` instance with a `ProcessTerminal` and a root `Container` [src/cli.ts:186-187]().
3. **Controller Setup**: Initializes the core controllers that manage application state:
    - `ModelSelectionController`: Manages LLM providers and model settings [src/cli.ts:199-207]().
    - `InputHistoryController`: Manages persistent command history using `LongTermChatHistory` [src/cli.ts:189](), [src/controllers/input-history.ts:5-8]().
    - `AgentRunnerController`: Orchestrates the `Agent` execution loop [src/cli.ts:198]().

**Sources:** [src/index.tsx:1-9](), [src/cli.ts:185-207](), [src/controllers/input-history.ts:5-8]()

---

## CLI Orchestrator Architecture

The CLI follows a Controller-Component pattern. Controllers manage the business logic and state, while Components (extending `pi-tui`'s `Container`) handle rendering.

### Core Controllers

| Controller | Responsibility | Key File |
|:---|:---|:---|
| `AgentRunnerController` | Manages agent execution, event streaming, and approval states. | [src/cli.ts:19](), [src/cli.ts:198]() |
| `InputHistoryController` | Handles up/down navigation and storage of previous user queries using `LongTermChatHistory`. | [src/controllers/input-history.ts:5-8]() |
| `ModelSelectionController` | Manages provider selection and API key validation. | [src/cli.ts:21](), [src/cli.ts:199]() |
| `SearchSelectionController` | Manages the selection of search providers (e.g., Exa, Tavily). | [src/cli.ts:22](), [src/cli.ts:208]() |

**Sources:** [src/controllers/input-history.ts:5-14](), [src/cli.ts:18-23](), [src/cli.ts:189-211]()

### Natural Language to Code Entity Mapping

This diagram maps user-facing concepts to the internal code entities that implement them.

Title: User Interaction to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'What is AAPL's P/E ratio?'"]
        ToolFeedback["'⏺ Browser (Opening google.com)'"]
        ModelSwap["'/model' command"]
        Approval["'Dexter wants to write a file...'"]
    end

    subgraph "Code Entity Space"
        AgentRunner["AgentRunnerController (src/cli.ts)"]
        ChatLog["ChatLogComponent (src/components/chat-log.ts)"]
        BrowserComp["BrowserSessionComponent (src/components/chat-log.ts)"]
        SlashCmd["matchCommands (src/commands/index.ts)"]
        ApprovComp["ApprovalPromptComponent (src/components/index.ts)"]
    end

    UserQuery -.-> AgentRunner
    ToolFeedback -.-> BrowserComp
    ToolFeedback -.-> ChatLog
    ModelSwap -.-> SlashCmd
    Approval -.-> ApprovComp
```

**Sources:** [src/cli.ts:18-40](), [src/components/chat-log.ts:64-135](), [src/components/chat-log.ts:137-149]()

---

## TUI Component System

Dexter uses a custom component tree to render the research process. The primary display engine is the `ChatLogComponent`.

### Component Hierarchy

Title: CLI UI Component Tree
```mermaid
graph TD
    TUI["TUI (pi-tui)"]
    Root["Root Container"]
    ChatLog["ChatLogComponent"]
    
    subgraph "Dynamic Log Content"
        UserQ["UserQueryComponent"]
        ToolEv["ToolEventComponent"]
        BrowserS["BrowserSessionComponent"]
        Answer["AnswerBoxComponent"]
    end

    subgraph "Input Overlay"
        Editor["CustomEditor"]
        HintBar["HintBarComponent"]
        ModelSel["Model Selection UI"]
    end

    Root --> ChatLog
    Root --> Editor
    Root --> HintBar
    ChatLog --> UserQ
    ChatLog --> ToolEv
    ChatLog --> BrowserS
    ChatLog --> Answer
```

### Event Rendering Flow
The `runCli` function renders events incrementally into the `ChatLogComponent` via the `renderEvent` helper [src/cli.ts:116-183]().

1. **Thinking Events**: Rendered as text lines. Messages longer than 200 characters are truncated [src/cli.ts:123-130]().
2. **Tool Events**: `ChatLogComponent` manages specialized rendering for different tools. It uses `BrowserSessionComponent` for browser actions [src/components/chat-log.ts:64-135]() and `SubagentGroupComponent` for subagents [src/components/chat-log.ts:193-204]().
3. **Progress Updates**: Active tools can display progress messages via `setActive()` [src/components/chat-log.ts:83-88]().
4. **Completion**: When a tool finishes, `setComplete()` updates the UI with a summary and duration [src/components/chat-log.ts:90-95](). Summaries are generated by `summarizeToolResult` [src/cli.ts:62-89]().
5. **System Events**: Context clearing, microcompaction, and queue drains are rendered directly to the log [src/cli.ts:171-182]().

**Sources:** [src/cli.ts:62-183](), [src/components/chat-log.ts:54-135]()

---

## User Interaction and Commands

### Input Processing
User input is handled by `CustomEditor`, which extends the standard `pi-tui` Editor to support:
- **Slash Commands**: Activating suggestion overlays when a `/` is typed [src/components/custom-editor.ts:81-90]().
- **History Truncation**: Displaying previews for long content in the history buffer while preserving full text for expansion on submission [src/components/custom-editor.ts:19-39]().

### Slash Commands
Commands are matched in real-time as the user types using `matchCommands` [src/cli.ts:40](). Common commands include:
- `/model`: Opens provider/model selection [src/cli.ts:199-207]().
- `/clear`: Clears conversation history [src/components/chat-log.ts:151-164]().

### Tool Approvals
When an agent requires permission (e.g., for tool execution), the CLI renders an `ApprovalPromptComponent` [src/cli.ts:26](). The user's decision (`allow-once`, `allow-session`, or `deny`) is processed by the `AgentRunnerController` and rendered via `setApproval` or `setDenied` [src/components/chat-log.ts:109-127]().

**Sources:** [src/components/custom-editor.ts:3-91](), [src/components/chat-log.ts:109-127](), [src/cli.ts:158-167]()

---

## Theming and Styling

The CLI uses a centralized theme system based on `chalk` to maintain visual consistency [src/theme.ts:1-37]().

| Palette Key | Hex Code | Usage |
|:---|:---|:---|
| `primary` | `#258bff` | Headings, bold text, primary UI elements [src/theme.ts:5](), [src/theme.ts:23]() |
| `success` | `#00cc00` | Successful operations and completion states [src/theme.ts:7](), [src/theme.ts:25]() |
| `error` | `#ff3333` | Error messages and failed tool calls [src/theme.ts:8](), [src/theme.ts:26]() |
| `warning` | `#ffcc00` | Denials and limit warnings [src/theme.ts:9](), [src/theme.ts:27]() |
| `muted` | `#a6a6a6` | Descriptions, timestamps, and secondary text [src/theme.ts:10](), [src/theme.ts:28]() |

The `ChatLogComponent` and its sub-components use these themes to color-code tool states (e.g., `theme.error` for tool failures) [src/components/chat-log.ts:99]().

**Sources:** [src/theme.ts:4-37](), [src/components/chat-log.ts:86-125]()

---

# Page: Tool Executor

# Tool Executor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/tool-executor.ts](src/agent/tool-executor.ts)
- [src/controllers/agent-runner.ts](src/controllers/agent-runner.ts)
- [src/tools/subagent/types.ts](src/tools/subagent/types.ts)

</details>



The `AgentToolExecutor` class is the central component responsible for the secure and efficient execution of tools within the Dexter agent system. It manages parallel execution for read-only tools, enforces manual approval gates for sensitive operations, handles progress streaming from tools, and manages result persistence for large data sets.

---

## Core Responsibilities

The `AgentToolExecutor` acts as a middleman between the LLM's tool call requests and the actual tool implementations.

- **Batching & Concurrency**: Groups consecutive "safe" (read-only) tool calls to run in parallel while ensuring "unsafe" tools run serially [src/agent/tool-executor.ts:36-42]().
- **Approval Gates**: Intercepts calls to sensitive tools (e.g., file system modifications) and requests user permission before proceeding [src/agent/tool-executor.ts:136-149]().
- **Progress Tracking**: Utilizes a `ProgressChannel` to stream real-time updates from long-running tools back to the UI [src/agent/tool-executor.ts:167-183]().
- **State Management**: Records tool results and metadata into the `Scratchpad` to maintain the agent's working memory [src/agent/tool-executor.ts:191-192]().
- **Budget Enforcement**: Checks tool call limits via the scratchpad before execution to prevent runaway costs or loops [src/agent/tool-executor.ts:152-155]().

**Sources**: [src/agent/tool-executor.ts:43-63](), [src/agent/tool-executor.ts:69-84]()

---

## Tool Execution Flow

The following diagram illustrates how a batch of tool calls from an `AIMessage` is processed by the `AgentToolExecutor`.

### Logic Flow: Natural Language to Code Execution

```mermaid
graph TD
    subgraph "Natural Language Space (LLM Output)"
        AIMsg["AIMessage with tool_calls"]
    end

    subgraph "Code Entity Space (AgentToolExecutor)"
        Partition["partitionToolCalls()"]
        BatchExec["executeBatchConcurrently()"]
        SingleExec["executeSingleWithId()"]
        Approval{"requiresApproval()?"}
        Invoke["tool.invoke()"]
        Progress["createProgressChannel()"]
    end

    subgraph "External/System Space"
        User["User Approval UI (requestToolApproval)"]
        ExternalAPI["External APIs / File System"]
    end

    AIMsg --> Partition
    Partition -->|Concurrent Batch| BatchExec
    Partition -->|Serial Call| SingleExec
    
    BatchExec -->|Parallel Map| SingleExec
    
    SingleExec --> Approval
    Approval -->|Yes| User
    User -->|Approved| Invoke
    Approval -->|No| Invoke
    
    Invoke --> Progress
    Invoke --> ExternalAPI
    ExternalAPI -->|Result| SingleExec
    SingleExec -->|yield| EventStream["AsyncGenerator&lt;ToolExecutionEvent&gt;"]
```

**Sources**: [src/agent/tool-executor.ts:69-84](), [src/agent/tool-executor.ts:127-149](), [src/agent/tool-executor.ts:167-175]()

---

## Concurrency and Batching

To optimize performance, Dexter distinguishes between concurrent-safe tools (typically data retrieval) and serial tools (typically state-changing).

### Partitioning Logic
The `partitionToolCalls` method scans the list of requested tool calls. It groups consecutive tools that are marked as safe in the `concurrencyMap` [src/agent/tool-executor.ts:90-111]().
- **Concurrent Batch**: Executed using the `all` concurrency utility with a default limit of 10 (`DEFAULT_MAX_CONCURRENCY`) [src/agent/tool-executor.ts:29](), [src/agent/tool-executor.ts:116-122]().
- **Serial Batch**: Tools not in the safe map are executed one by one [src/agent/tool-executor.ts:78-82]().

### Skill Deduplication
During partitioning, the executor checks the `RunContext.scratchpad` to see if a specific `skill` has already been executed in the current run using `hasExecutedSkill` [src/agent/tool-executor.ts:95-98](). If so, it skips the redundant call to prevent infinite loops.

**Sources**: [src/agent/tool-executor.ts:43-63](), [src/agent/tool-executor.ts:90-111]()

---

## Security and Approvals

Sensitive operations are protected by an approval workflow. Tools requiring approval are explicitly defined in `TOOLS_REQUIRING_APPROVAL` (currently `write_file` and `edit_file`) [src/agent/tool-executor.ts:28]().

| Decision | Effect |
| :--- | :--- |
| `allow` | Executes the current tool call once [src/agent/tool-executor.ts:138-139](). |
| `allow-session` | Adds the tool to `sessionApprovedTools`; subsequent calls in this session skip approval [src/agent/tool-executor.ts:144-148](). |
| `deny` | Emits a `tool_denied` event and skips execution [src/agent/tool-executor.ts:140-143](). |

The `AgentRunnerController` manages the state for these requests, resolving the `approvalResolve` promise when the user interacts with the UI [src/controllers/agent-runner.ts:104-115]().

**Sources**: [src/agent/tool-executor.ts:28](), [src/agent/tool-executor.ts:137-149](), [src/controllers/agent-runner.ts:104-115]()

---

## Interaction with Subagents

When the leader agent spawns a subagent via the `spawn_subagent` tool, it uses a restricted toolset. Subagents are deliberately prevented from using tools that require user interaction or cause side effects to ensure they can run safely in parallel [src/tools/subagent/types.ts:27-33]().

- **Disallowed Tools**: `spawn_subagent` and `ask_user_question` are strictly forbidden for subagents [src/tools/subagent/types.ts:27]().
- **Read-Only Access**: Subagents typically receive a subset of read-only tools like `get_financials`, `web_search`, and `read_filings` [src/tools/subagent/types.ts:34-45]().
- **Subagent Types**: Predefined configurations (`research`, `analysis`, `general-purpose`) dictate the specific `tools` and `maxIterations` allowed for the sub-task [src/tools/subagent/types.ts:55-74]().

**Sources**: [src/tools/subagent/types.ts:23-45](), [src/tools/subagent/types.ts:81-85]()

---

## Event Emission

The `executeAll` method is an `AsyncGenerator` that yields `ToolExecutionEvent` objects. This allows the `AgentRunnerController` and the UI to reactively update as tools start, progress, and finish.

| Event Type | Data Provided |
| :--- | :--- |
| `tool_start` | Tool name, arguments, and `toolCallId` [src/agent/tool-executor.ts:157](). |
| `tool_progress` | Intermediate log messages via `createProgressChannel` [src/agent/tool-executor.ts:181-183](). |
| `tool_end` | Final result string and execution duration [src/agent/tool-executor.ts:189](). |
| `tool_error` | Error message if the tool failed [src/agent/tool-executor.ts:195](). |
| `tool_limit` | Warning if `scratchpad.canCallTool` returns a warning [src/agent/tool-executor.ts:152-155](). |
| `tool_approval` | The result of the approval request (`allow`, `deny`, etc.) [src/agent/tool-executor.ts:139](). |

### Event Flow: Executor to Controller

```mermaid
graph LR
    subgraph "AgentToolExecutor"
        Exec["executeSingleWithId()"]
    end

    subgraph "AgentRunnerController"
        Handle["handleEvent()"]
        Hist["historyValue"]
        WS["workingStateValue"]
    end

    Exec -->|yield ToolStartEvent| Handle
    Exec -->|yield ToolProgressEvent| Handle
    Exec -->|yield ToolEndEvent| Handle
    
    Handle -->|Update| Hist
    Handle -->|Update| WS
```

**Sources**: [src/agent/tool-executor.ts:19-26](), [src/agent/tool-executor.ts:127-200](), [src/controllers/agent-runner.ts:181-186]()

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory/chunker.ts](src/memory/chunker.ts)
- [src/memory/database.ts](src/memory/database.ts)
- [src/memory/embeddings.ts](src/memory/embeddings.ts)
- [src/memory/flush.ts](src/memory/flush.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/memory/indexer.ts](src/memory/indexer.ts)
- [src/memory/mmr.ts](src/memory/mmr.ts)
- [src/memory/search.ts](src/memory/search.ts)
- [src/memory/session-files.ts](src/memory/session-files.ts)
- [src/memory/store.ts](src/memory/store.ts)
- [src/memory/temporal-decay.ts](src/memory/temporal-decay.ts)
- [src/memory/types.ts](src/memory/types.ts)
- [src/tools/memory/memory-search.ts](src/tools/memory/memory-search.ts)

</details>



The Memory System provides Dexter with persistent, long-term recall capabilities across different chat sessions. It utilizes a hybrid search architecture—combining vector embeddings for semantic similarity with SQLite FTS5 for precise keyword matching—to retrieve relevant facts, user preferences, and past conversation transcripts.

## Architectural Overview

The system is centered around the `MemoryManager`, which orchestrates several specialized components to handle storage, indexing, and retrieval.

### Core Components

| Component | Class/Entity | Responsibility |
| :--- | :--- | :--- |
| **Orchestrator** | `MemoryManager` | Singleton interface for all memory operations (search, append, sync) [src/memory/index.ts:55-65](). |
| **Storage Engine** | `MemoryStore` | Manages physical file I/O and directory structure for memory files [src/memory/store.ts:19-40](). |
| **Database** | `MemoryDatabase` | Manages the SQLite schema, FTS5 virtual tables, and embedding cache [src/memory/database.ts:116-126](). |
| **Indexer** | `MemoryIndexer` | Watches files for changes and transforms text into searchable chunks [src/memory/indexer.ts:11-28](). |
| **Search Engine** | `hybridSearch` | Executes the multi-stage retrieval pipeline (Vector + Keyword + MMR + Decay) [src/memory/search.ts:31-44](). |

### Memory Data Flow
This diagram illustrates how natural language queries are transformed into code-level database operations and how memory files are ingested.

Title: "Memory Ingestion and Retrieval Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        MemFiles["MEMORY.md / Daily Logs"]
        Transcripts["chat_history.json"]
    end

    subgraph "Code Entity Space"
        Manager["MemoryManager [src/memory/index.ts]"]
        Indexer["MemoryIndexer [src/memory/indexer.ts]"]
        DB["MemoryDatabase [src/memory/database.ts]"]
        Store["MemoryStore [src/memory/store.ts]"]
        SearchFunc["hybridSearch [src/memory/search.ts]"]
    end

    MemFiles -->|Read| Store
    Transcripts -->|Parse| Indexer
    Store -->|Chunk| Indexer
    Indexer -->|Upsert| DB
    
    UserQuery -->|Query| Manager
    Manager -->|Invoke| SearchFunc
    SearchFunc -->|Vector/Keyword Search| DB
    DB -->|Results| SearchFunc
    SearchFunc -->|Ranked Results| Manager
```
Sources: [src/memory/index.ts:55-72](), [src/memory/database.ts:116-126](), [src/memory/indexer.ts:11-28](), [src/memory/search.ts:31-44](), [src/memory/store.ts:19-40]()

## Hybrid Search Pipeline

The `hybridSearch` function implements a 5-stage pipeline to ensure high-quality retrieval:

1.  **Candidate Retrieval**: Executes parallel searches using `searchVector` (semantic) and `searchKeyword` (FTS5) [src/memory/search.ts:49-51]().
2.  **Weighted Merging**: Combines scores based on configurable `vectorWeight` and `textWeight`. If one path is unavailable, weights are normalized to prevent score suppression [src/memory/search.ts:57-92]().
3.  **Temporal Decay**: Applies an exponential decay function to older memories. "Evergreen" files like `MEMORY.md` and non-dated topic files are exempt from decay to ensure foundational facts remain accessible [src/memory/temporal-decay.ts:66-72](), [src/memory/search.ts:128-134]().
4.  **Maximal Marginal Relevance (MMR)**: Re-ranks results to ensure diversity, preventing the model from receiving redundant information [src/memory/search.ts:137-141]().
5.  **Top-K Selection**: Slices the final list to the requested `maxResults` [src/memory/search.ts:144]().

### Search Logic Detail
Title: "Hybrid Search Stage Association"
```mermaid
graph LR
    subgraph "Logic Stages"
        S1["Stage 1: Retrieval"]
        S2["Stage 2: Scoring"]
        S3["Stage 3: Reranking"]
    end

    subgraph "Code Implementation"
        Embed["embedSingleQuery [src/memory/embeddings.ts]"]
        FTS["buildFtsQuery [src/memory/database.ts]"]
        Decay["applyTemporalDecay [src/memory/temporal-decay.ts]"]
        MMR["applyMMRToHybridResults [src/memory/mmr.ts]"]
    end

    S1 --- Embed
    S1 --- FTS
    S2 --- Decay
    S3 --- MMR
```
Sources: [src/memory/search.ts:44-145](), [src/memory/database.ts:86-95](), [src/memory/embeddings.ts:119-128](), [src/memory/temporal-decay.ts:104-130]()

## Storage & Database Schema

The system uses SQLite (preferring `bun:sqlite` when available) for structured storage and metadata [src/memory/database.ts:135-144]().

### Table Schema
*   **`chunks`**: Stores raw text, line references, content hashes, and the BLOB representation of embeddings [src/memory/database.ts:39-51]().
*   **`chunks_fts`**: A virtual table using the FTS5 engine for full-text search [src/memory/database.ts:55-58]().
*   **`embedding_cache`**: Prevents redundant API calls by caching embeddings indexed by content hash, provider, and model [src/memory/database.ts:60-66]().
*   **`meta`**: Stores provider fingerprints to detect if the database needs re-indexing (e.g., if the embedding model changed) [src/memory/database.ts:68-71]().

Sources: [src/memory/database.ts:38-72]()

## Memory Ingestion & Maintenance

### Automated Indexing
The `MemoryIndexer` maintains search readiness through two mechanisms:
1.  **File Watching**: Uses `node:fs` to watch the memory directory and the chat history directory. It triggers a debounced sync whenever changes are detected [src/memory/indexer.ts:38-59]().
2.  **Session Transcript Parsing**: If `indexSessions` is enabled, it parses `chat_history.json` into searchable chunks via `parseSessionTranscripts`, ensuring past interactions are recallable [src/memory/indexer.ts:168-206](), [src/memory/session-files.ts:40-78]().

### Memory Compaction & Flushing
When the agent's context window approaches the `CONTEXT_THRESHOLD`, the system can trigger a "Memory Flush". The `runMemoryFlush` function uses an LLM to summarize durable facts and user preferences (especially financial goals and risk tolerance) from the current session and appends them to the daily memory log [src/memory/flush.ts:7-25](), [src/memory/flush.ts:39-69]().

## Agent Integration (Tools)

The memory system is exposed to the agent via two primary tools:

### `memory_search`
Performs hybrid semantic and keyword retrieval. It is described as essential before giving personalized financial advice or answering questions about prior user preferences [src/tools/memory/memory-search.ts:6-30]().

### `memory_update`
Allows the agent to modify the persistent store. It supports several operations through `MemoryManager`:
*   **append**: Adds content to specific files or aliases like `long_term` (`MEMORY.md`) and `daily` [src/memory/index.ts:204-209]().
*   **edit**: Performs find-and-replace for correcting existing memory entries [src/memory/index.ts:184-192]().
*   **delete**: Removes specific text segments from memory files [src/memory/index.ts:194-202]().

Sources: [src/tools/memory/memory-search.ts:26-46](), [src/memory/index.ts:172-209](), [src/memory/flush.ts:66-68]()

---

# Page: Tools & Skills

# Tools & Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skills/registry.ts](src/skills/registry.ts)
- [src/skills/types.ts](src/skills/types.ts)
- [src/tools/registry.ts](src/tools/registry.ts)

</details>



This document provides a comprehensive overview of Dexter's tool ecosystem and skills system. Tools are the primary mechanism by which the agent interacts with external data sources, APIs, and systems to gather information and perform actions. Skills orchestrate multiple tools into multi-step workflows for complex tasks.

For implementation details on specific tool categories, see:
- Financial tools: [Financial Data Tools](#5.2), [Stock Screener & Fundamentals](#5.3), [Market Data & News Tools](#5.4), [SEC Filings Tools](#5.5)
- Web capabilities: [Web Search Tools](#5.6), [Browser Tool](#5.7)
- Skills orchestration: [Skills System Overview](#5.8), [Built-in Skills](#5.9)
- Memory: [Memory Tools](#5.10)
- Developer guides: [Creating New Tools](#5.11)

## Tool System Architecture

Dexter's tool system is built around a central registry that manages tool discovery, registration, and provisioning to the agent. The architecture supports multiple tool types with varying levels of abstraction, including specialized financial tools, general-purpose web tools, and agentic delegation tools.

### Tool Registry Structure

```mermaid
graph TB
    subgraph "Agent_Core"
        Agent["Agent.run()"]
        Executor["AgentToolExecutor"]
    end
    
    subgraph "Registry_Module"
        getToolRegistry["getToolRegistry(model)"]
        RegisteredTool["RegisteredTool Interface"]
    end
    
    subgraph "Financial_Tools"
        get_financials["createGetFinancials(model)"]
        get_market_data["createGetMarketData(model)"]
        read_filings["createReadFilings(model)"]
        stock_screener["createScreenStocks(model)"]
    end
    
    subgraph "Web_&_Browser"
        web_fetch["createWebFetch(model)"]
        browser["browserTool"]
        web_search["createWebSearchTool()"]
    end
    
    subgraph "System_&_Memory"
        memory["memory_search / memory_update"]
        files["read_file / write_file / edit_file"]
        subagent["spawn_subagent"]
        automation["heartbeat / cron"]
    end
    
    Agent -->|"calls"| getToolRegistry
    getToolRegistry --> RegisteredTool
    
    RegisteredTool --> get_financials
    RegisteredTool --> get_market_data
    RegisteredTool --> read_filings
    RegisteredTool --> stock_screener
    
    RegisteredTool --> web_fetch
    RegisteredTool --> browser
    RegisteredTool --> web_search
    
    RegisteredTool --> memory
    RegisteredTool --> files
    RegisteredTool --> subagent
    RegisteredTool --> automation
    
    Executor -->|"invokes"| RegisteredTool
```
**Sources:** [src/tools/registry.ts:47-161]()

The `getToolRegistry(model)` function at [src/tools/registry.ts:47-161]() serves as the central entry point for tool provisioning. It returns an array of `RegisteredTool` objects, each containing:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | string | Tool identifier matching the tool's name property [src/tools/registry.ts:29]() |
| `tool` | StructuredToolInterface | LangChain tool instance implementing the logic [src/tools/registry.ts:31]() |
| `description` | string | Rich description for system prompt injection [src/tools/registry.ts:33]() |
| `compactDescription` | string | 1-2 sentence description for token optimization [src/tools/registry.ts:35]() |
| `concurrencySafe` | boolean | Whether the tool can execute in parallel [src/tools/registry.ts:37]() |

## Tool Categories

Dexter's tools are organized into functional categories based on their abstraction level and purpose:

### Financial Intelligence Tools

These tools provide access to institutional-grade financial data via specialized wrappers that handle multi-company and multi-metric queries.

| Tool | Function | Purpose |
|------|----------|---------|
| `get_financials` | `createGetFinancials(model)` | Financial statements and metrics (Income, Balance, Cash Flow) [src/tools/registry.ts:49-55]() |
| `get_market_data` | `createGetMarketData(model)` | Stock/crypto prices, company news, and insider trades [src/tools/registry.ts:56-62]() |
| `read_filings` | `createReadFilings(model)` | SEC filings (10-K, 10-Q, 8-K) section extraction [src/tools/registry.ts:63-69]() |
| `stock_screener` | `createScreenStocks(model)` | Screen stocks by financial criteria like P/E or growth [src/tools/registry.ts:70-76]() |

**Sources:** [src/tools/registry.ts:49-76]()

### Web & Search Capabilities

Dexter supports multiple search providers with conditional registration based on available API keys. The `createWebSearchTool` function builds a fallback chain over configured providers [src/tools/registry.ts:165-180]().

```mermaid
graph LR
    Start["Check API Keys"]
    Exa["EXASEARCH_API_KEY"]
    Perp["PERPLEXITY_API_KEY"]
    Tav["TAVILY_API_KEY"]
    
    Start --> Exa
    Exa --"Yes"--> ToolExa["web_search (Exa)"]
    Exa --"No"--> Perp
    Perp --"Yes"--> ToolPerp["web_search (Perplexity)"]
    Perp --"No"--> Tav
    Tav --"Yes"--> ToolTav["web_search (Tavily)"]
```
**Sources:** [src/tools/registry.ts:165-185]()

In addition to general search, the `browser` tool provides Playwright-based interactive navigation for JavaScript-heavy sites [src/tools/registry.ts:99-104]().

### Memory & Persistence

The memory system allows Dexter to maintain context across sessions and store user preferences through a hybrid search mechanism.

| Tool | Implementation | Purpose |
|------|----------------|---------|
| `memory_search` | `memorySearchTool` | Search persistent memory and past conversations [src/tools/registry.ts:141-146]() |
| `memory_get` | `memoryGetTool` | Read specific memory file sections by line range [src/tools/registry.ts:148-153]() |
| `memory_update` | `memoryUpdateTool` | Add, edit, or delete persistent memory entries [src/tools/registry.ts:155-160]() |

**Sources:** [src/tools/registry.ts:141-160]()

## Skills System

Skills are multi-step workflows defined in `SKILL.md` files. They are discovered dynamically and exposed to the agent via a specialized `skillTool` [src/tools/registry.ts:7]().

### Skill Discovery & Loading

The `discoverSkills()` function scans directories for skills, prioritizing project-specific skills over built-in ones [src/skills/registry.ts:15-18]().

```mermaid
graph TD
    Registry["discoverSkills()"]
    Builtin["src/skills/ (builtin)"]
    Project[".dexter/skills/ (project)"]
    
    Registry --> Builtin
    Registry --> Project
    
    Project --"Overrides"--> Builtin
    
    Registry --> Metadata["SkillMetadata (Name/Description)"]
    Metadata --> Prompt["System Prompt Injection"]
```
**Sources:** [src/skills/registry.ts:15-78](), [src/skills/types.ts:12-21]()

### Skill Execution Flow

1.  **Discovery**: Agent sees available skills in its system prompt generated by `buildSkillMetadataSection()` [src/skills/registry.ts:107-117]().
2.  **Invocation**: Agent calls the `skill` tool with a skill name and arguments.
3.  **Loading**: The system loads the full `instructions` from the `SKILL.md` file on-demand via `getSkill(name)` [src/skills/registry.ts:86-99]().
4.  **Execution**: The skill body (Markdown instructions) is provided to the agent to guide a multi-step orchestration of other tools.

**Sources:** [src/skills/types.ts:27-30](), [src/skills/registry.ts:62-117]()

## Tool Approval & Safety

Dexter categorizes tools by their potential impact. Tools that modify the environment or local filesystem require explicit user approval.

- **Read-Only (Concurrency Safe)**: `get_financials`, `get_market_data`, `read_filings`, `stock_screener`, `web_fetch`, `browser`, `read_file`, `memory_search`, `spawn_subagent` [src/tools/registry.ts:54, 61, 68, 75, 82, 96, 103, 110, 145]().
- **Write/Modify (Requires Approval)**: `write_file`, `edit_file`, `memory_update` [src/tools/registry.ts:117, 124, 159]().

The `concurrencySafe` flag in the `RegisteredTool` metadata informs the `AgentToolExecutor` whether multiple tool calls can be dispatched simultaneously to improve performance [src/tools/registry.ts:37]().

**Sources:** [src/tools/registry.ts:27-161]()

---

# Page: Tool System Overview

# Tool System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/index.ts](src/tools/finance/index.ts)
- [src/tools/index.ts](src/tools/index.ts)
- [src/tools/registry.ts](src/tools/registry.ts)

</details>



This document explains Dexter's tool architecture and how tools are organized, registered, and made available to the agent. The system consists of a central registry, specialized atomic tools that perform data operations, and intelligent routers that interpret natural language queries.

For details on individual tool implementations, see [Specialized Financial Tools](5.4) and [Web Search Tools](5.6). For information about the Skills System that orchestrates tools, see [Skills System Overview](5.8).

---

## Purpose and Architecture

The tool system provides a structured, discoverable interface between the agent and external data sources. Tools are organized into a hierarchy of complexity:

| Tier | Purpose | Examples |
|------|---------|----------|
| **Tool Registry** | Discovery and description management | `getToolRegistry()`, `RegisteredTool` interface |
| **Intelligent Routers** | NL query interpretation and routing | `get_financials`, `get_market_data` |
| **Atomic Tools** | Direct API or system operations | `web_fetch`, `read_file`, `memory_get` |
| **Skills** | Multi-step workflow orchestration | `skill_tool` (e.g., DCF valuation) |

This architecture enables the agent to handle both high-level financial research and low-level system tasks like file manipulation.

---

## Tool System Architecture

The following diagram bridges the "Natural Language Space" (how the agent thinks about tasks) to the "Code Entity Space" (the actual functions and classes).

```mermaid
graph TB
    subgraph Registry["Tool Registry Layer [src/tools/registry.ts]"]
        getToolRegistry["getToolRegistry(model)"]
        RegisteredTool["interface RegisteredTool"]
        buildCompact["buildCompactToolDescriptions()"]
    end
    
    subgraph Routers["Intelligent Routers [src/tools/finance/]"]
        FinMetrics["get_financials<br/>createGetFinancials(model)"]
        MarketData["get_market_data<br/>createGetMarketData(model)"]
        Filings["read_filings<br/>createReadFilings(model)"]
        Screener["stock_screener<br/>createScreenStocks(model)"]
    end
    
    subgraph Atomic["Atomic Tools"]
        Web["web_search<br/>exaSearch / perplexitySearch / tavilySearch"]
        Browser["browser<br/>browserTool"]
        FS["Filesystem<br/>read_file / write_file / edit_file"]
        Mem["Memory<br/>memory_search / memory_get / memory_update"]
        Automation["Automation<br/>heartbeat / cron"]
        Subagent["spawn_subagent<br/>createSpawnSubagent(model)"]
    end
    
    subgraph Skills["Skills Layer [src/tools/skill.ts]"]
        SkillTool["skill_tool<br/>Orchestrates workflows"]
        Discover["discoverSkills()"]
    end
    
    getToolRegistry --> FinMetrics
    getToolRegistry --> MarketData
    getToolRegistry --> Web
    getToolRegistry --> SkillTool
    getToolRegistry --> FS
    getToolRegistry --> Mem
    getToolRegistry --> Subagent
    
    SkillTool -.-> Discover
    
    buildCompact --> RegisteredTool
```
**Sources:** [src/tools/registry.ts:24-161](), [src/tools/index.ts:1-16](), [src/tools/finance/index.ts:1-13]()

---

## Tool Registry System

The central registry manages tool discovery, registration, and description management. All tools are accessed through the `getToolRegistry()` function, which returns an array of `RegisteredTool` objects.

### RegisteredTool Interface

The registry uses a structured interface to associate tools with their rich descriptions and execution metadata:

```typescript
export interface RegisteredTool {
  name: string;                  // Tool name (must match tool.name)
  tool: StructuredToolInterface; // The actual LangChain tool instance
  description: string;           // Rich description for system prompt
  compactDescription: string;    // 1-2 sentence description for optimization
  concurrencySafe: boolean;      // Whether tool can run in parallel
}
```
**Sources:** [src/tools/registry.ts:27-38]()

### Core Registry Functions

| Function | File | Purpose |
|----------|------|---------|
| `getToolRegistry(model)` | [src/tools/registry.ts:47]() | Returns all tools with descriptions, filtered by API key availability. |
| `getTools(model)` | [src/tools/registry.ts:233]() | Extracts just the `tool` instances for LLM binding. |
| `buildCompactToolDescriptions(model)` | [src/tools/registry.ts:242]() | Formats `compactDescription` for token-optimized prompts. |

---

## Tool Registration Flow

Tools are conditionally included based on environment configuration. For example, `web_search` will dynamically use Exa, Perplexity, or Tavily depending on which API keys are present and the user's configuration.

```mermaid
sequenceDiagram
    participant Agent
    participant Registry as getToolRegistry(model)
    participant Env as process.env
    participant Skills as discoverSkills()
    
    Agent->>Registry: Request tools
    
    Registry->>Env: Check EXASEARCH_API_KEY
    alt Exa Present
        Registry->>Registry: Register exaSearch as 'web_search'
    else Perplexity Present
        Registry->>Registry: Register perplexitySearch as 'web_search'
    else Tavily Present
        Registry->>Registry: Register tavilySearch as 'web_search'
    end
    
    Registry->>Env: Check X_BEARER_TOKEN
    alt X Token Present
        Registry->>Registry: Register xSearchTool as 'x_search'
    end
    
    Registry->>Skills: discoverSkills()
    Skills-->>Registry: List of .md skills
    Registry->>Registry: Register skillTool if skills > 0
    
    Registry-->>Agent: Array of RegisteredTool
```
**Sources:** [src/tools/registry.ts:163-231](), [src/tools/search/index.ts:3-16]()

---

## Tool Categories

### 1. Financial Routers
These tools (found in `src/tools/finance/`) are complex tools that often use an LLM internally to route a broad natural language query to specific sub-endpoints of the financial data provider.
- `get_financials`: Handles financial statements, metrics, and analyst estimates [src/tools/registry.ts:49-55]().
- `get_market_data`: Handles prices, news, and insider trades [src/tools/registry.ts:57-62]().
- `read_filings`: Specialized SEC document retrieval and section extraction [src/tools/registry.ts:64-69]().
- `stock_screener`: Screens stocks by financial criteria like P/E or growth [src/tools/registry.ts:71-76]().

### 2. Search & Retrieval
- `web_search`: Unified interface for web research (Exa, Perplexity, or Tavily) [src/tools/registry.ts:163-214]().
- `x_search`: Specialized tool for Twitter/X [src/tools/registry.ts:216-223]().
- `web_fetch`: Extracts content from a specific URL as markdown [src/tools/registry.ts:92-97]().
- `browser`: Playwright-based interactive navigation and JS rendering [src/tools/registry.ts:99-104]().

### 3. System & Memory
- `spawn_subagent`: Delegates focused sub-tasks to isolated agents [src/tools/registry.ts:78-83]().
- `ask_user_question`: Interactively requests clarification or choices from the user [src/tools/registry.ts:85-90]().
- `memory_search` / `memory_get` / `memory_update`: Interface for the persistent memory system [src/tools/registry.ts:141-160]().
- `read_file` / `write_file` / `edit_file`: Local filesystem operations [src/tools/registry.ts:106-125]().

### 4. Automation & Maintenance
- `heartbeat`: View or update periodic maintenance checklists [src/tools/registry.ts:127-132]().
- `cron`: Manage scheduled tasks and cron jobs [src/tools/registry.ts:134-139]().

---

## Rich Descriptions for LLM Guidance

Each tool includes a rich description that guides the LLM on "When to Use" and "When NOT to Use".

```typescript
// Example from src/tools/search/index.ts
export const WEB_SEARCH_DESCRIPTION = `
Search the web for current information on any topic...

## When to Use
- Current events, breaking news...
- Research on topics outside of structured financial data

## When NOT to Use
- Structured financial data (use get_financials instead)
`.trim();
```
**Sources:** [src/tools/search/index.ts:3-15]()

### Description Injection
Descriptions are injected into the agent's system prompt to ensure it understands the toolset's boundaries. The `getToolRegistry` function (in [src/tools/registry.ts:47]()) provides these descriptions, while `buildCompactToolDescriptions` (in [src/tools/registry.ts:242]()) provides a token-saving alternative for specific prompt contexts.

---

## Summary of Tool Registry

| Tool Name | Implementation | Concurrency Safe |
|-----------|----------------|------------------|
| `get_financials` | `createGetFinancials` | Yes |
| `get_market_data` | `createGetMarketData` | Yes |
| `web_search` | `exaSearch`/`perplexitySearch`/`tavilySearch` | Yes |
| `spawn_subagent` | `createSpawnSubagent` | Yes |
| `write_file` | `writeFileTool` | **No** (Requires Approval) |
| `edit_file` | `editFileTool` | **No** (Requires Approval) |
| `memory_update` | `memoryUpdateTool` | **No** |
| `skill` | `skillTool` | Yes |

**Sources:** [src/tools/registry.ts:48-231]()

---

# Page: Financial Data Tools

# Financial Data Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/api.ts](src/tools/finance/api.ts)
- [src/tools/finance/earnings.ts](src/tools/finance/earnings.ts)
- [src/tools/finance/formatters.ts](src/tools/finance/formatters.ts)
- [src/tools/finance/fundamentals.ts](src/tools/finance/fundamentals.ts)
- [src/tools/finance/get-financials.ts](src/tools/finance/get-financials.ts)
- [src/tools/finance/get-market-data.ts](src/tools/finance/get-market-data.ts)
- [src/tools/finance/insider_trades.ts](src/tools/finance/insider_trades.ts)
- [src/tools/finance/institutional_holdings.ts](src/tools/finance/institutional_holdings.ts)
- [src/tools/finance/segments.ts](src/tools/finance/segments.ts)

</details>



## Purpose

The Financial Data Tools in Dexter are structured around two intelligent meta-tools—`get_financials` and `get_market_data`. These routers interpret natural language queries and automatically route them to specialized sub-tools. This abstraction allows the agent to handle complex requests (e.g., "Compare AAPL and MSFT margins over 3 years") in a single tool call rather than manually orchestrating dozens of granular API requests.

This document covers the router architecture, the underlying specialized tools for fundamentals, earnings, news, and insider activity, and the formatting logic that makes this data consumable by LLMs.

**Sources:** [src/tools/finance/get-financials.ts:15-46](), [src/tools/finance/get-market-data.ts:15-48](), [src/tools/finance/index.ts:10-12]()

---

## Overview

Dexter's financial capabilities are powered by the [financialdatasets.ai](https://financialdatasets.ai) API. To manage the breadth of available data, the system uses a routing pattern where a "Router LLM" (configured via `callLlm`) selects the appropriate specialized tools based on the user's intent.

### Meta-Tool Categories

| Meta-Tool | Primary Data Coverage | Sub-Tools |
|-----------|-----------------------|-----------|
| `get_financials` | Fundamental analysis, statements, and ratios | `get_income_statements`, `get_balance_sheets`, `get_cash_flow_statements`, `get_key_ratios`, `get_financial_segments`, `get_earnings` |
| `get_market_data` | Pricing, news, and ownership | `get_stock_price`, `get_stock_prices`, `get_company_news`, `get_insider_trades`, `get_institutional_holdings`, `get_crypto_prices` |

**Sources:** [src/tools/finance/get-financials.ts:60-73](), [src/tools/finance/get-market-data.ts:63-76](), [src/tools/finance/api.ts:4-4]()

---

## Architecture

The following diagram illustrates how a natural language query moves from the Agent through the `get_financials` router into the specialized code entities.

### Natural Language to Code Entity Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["'Compare AAPL vs MSFT P/E ratios over the last 3 years'"]
    end

    subgraph "RouterLogic_CodeEntitySpace"
        Router["createGetFinancials()"]
        Prompt["buildRouterPrompt()"]
        LLM["callLlm()"]
        
        subgraph "InternalRoutingDecision"
            Decision["LLM Tool Call Selection"]
        end
    end

    subgraph "SpecializedToolRegistry"
        Map["FINANCE_TOOL_MAP"]
        T1["get_key_ratios"]
        T2["get_income_statements"]
        T3["get_earnings"]
        T4["get_financial_segments"]
    end

    subgraph "ExternalExecution"
        API["financialdatasets.ai API"]
        Base["api.get()"]
    end

    UserQuery --> Router
    Router --> Prompt
    Router --> LLM
    LLM --> Decision
    Decision -- "Match Name" --> Map
    Map -- "Invoke" --> T1
    Map -- "Invoke" --> T2
    T1 --> Base
    T2 --> Base
    Base --> API
```

**Sources:** [src/tools/finance/get-financials.ts:60-76](), [src/tools/finance/get-financials.ts:79-118](), [src/tools/finance/get-financials.ts:129-152](), [src/tools/finance/api.ts:91-128]()

---

## Router Logic & Components

### 1. Ticker Resolution & Date Inference
The `buildRouterPrompt` function provides the context needed for the LLM to translate human concepts into API parameters.
*   **Ticker Resolution**: Automatically converts names like "Apple" or "Bitcoin" to `AAPL` or `BTC`. [src/tools/finance/get-financials.ts:87-89](), [src/tools/finance/get-market-data.ts:90-93]()
*   **Date Inference**: Maps "last quarter" to `report_period_gte` (3 months ago) and "YTD" to Jan 1 of the current year. [src/tools/finance/get-financials.ts:91-95](), [src/tools/finance/get-market-data.ts:95-99]()

### 2. Tool Selection Strategy
The router prompt provides specific mapping logic:
*   **Financials**: Prefers `get_key_ratios` for valuation and `get_all_financial_statements` for comprehensive deep dives. [src/tools/finance/get-financials.ts:97-109]()
*   **Market Data**: Handles complex logic such as "why did X go up/down" by combining price and news tools. It also manages institutional filer name resolution (e.g., "Citadel") to CIK via `resolveFilerCik`. [src/tools/finance/get-market-data.ts:110-114](), [src/tools/finance/institutional_holdings.ts:51-61]()

### 3. Execution Workflow
The router uses parallel execution to handle multi-part queries efficiently.

### Router Execution Sequence
```mermaid
sequenceDiagram
    participant A as Agent_Core
    participant R as createGetFinancials_Tool
    participant L as LLM_Service_callLlm
    participant S as Sub_Tools_FINANCE_TOOLS

    A->>R: invoke(query: "Apple margins")
    R->>L: callLlm(query, systemPrompt, tools)
    Note right of L: LLM performs ticker resolution<br/>and tool selection (get_key_ratios)
    L-->>R: AIMessage (tool_calls: [get_key_ratios(ticker='AAPL')])
    loop For each ToolCall
        R->>S: invoke(args)
        S-->>R: ToolResult (JSON)
    end
    R-->>A: formatToolResult(aggregatedData)
```

**Sources:** [src/tools/finance/get-financials.ts:143-152](), [src/tools/finance/get-financials.ts:161-172](), [src/tools/finance/get-market-data.ts:150-160]()

---

## Specialized Financial Tools

The sub-tools are implemented using `DynamicStructuredTool` and interact with the `api` utility.

### Fundamentals & Statements
Tools like `get_income_statements`, `get_balance_sheets`, and `get_cash_flow_statements` share a common `FinancialStatementsInputSchema`. They support filtering by `period` (`annual`, `quarterly`, `ttm`) and date ranges.
**Sources:** [src/tools/finance/fundamentals.ts:9-46](), [src/tools/finance/fundamentals.ts:60-114]()

### Earnings & Segments
*   **`get_earnings`**: Fetches company-specific earnings or a market-wide earnings feed. [src/tools/finance/earnings.ts:21-41]()
*   **`get_financial_segments`**: Provides breakdowns by product or geography, stripping redundant fields like `accession_number` to save tokens. [src/tools/finance/segments.ts:23-39]()

### Ownership & Insider Activity
*   **`get_insider_trades`**: Retrieves SEC Form 4 filings for a ticker. [src/tools/finance/insider_trades.ts:43-64]()
*   **`get_institutional_holdings`**: Supports three modes: by ticker (who holds X), by filer name (what does manager X hold), or by CIK. [src/tools/finance/institutional_holdings.ts:63-103]()

---

## Data Management & Formatting

### Token Optimization
To keep the agent's context window manageable, Dexter performs two levels of optimization:
1.  **Field Stripping**: The `stripFieldsDeep` function removes metadata like `accession_number` or `currency` that aren't essential for financial reasoning. [src/tools/finance/api.ts:15-41]()
2.  **Markdown Formatting**: The `formatters.ts` module converts raw JSON into compact markdown tables.

### Formatting Example
The `formatIncomeStatements` function converts raw API arrays into a table:

| Period | Revenue | Op Inc | Net Inc | EPS |
|--------|---------|--------|---------|-----|
| Q4 24  | 94.9B   | 27.2B  | 21.4B   | $1.64 |

**Sources:** [src/tools/finance/formatters.ts:59-70](), [src/tools/finance/formatters.ts:13-24]()

### Implementation Details

#### Parallel Execution & Timeouts
Sub-tools are executed concurrently using `Promise.all` and wrapped in `withTimeout` (30,000ms) to prevent hanging the agent.

```typescript
// Parallel execution in get_financials
const results = await Promise.all(
  toolCalls.map(async (tc) => {
    try {
      const tool = FINANCE_TOOL_MAP.get(tc.name);
      const rawResult = await withTimeout(tool!.invoke(tc.args, config), SUB_TOOL_TIMEOUT_MS, tc.name);
      return { name: tc.name, result: rawResult, args: tc.args };
    } catch (error) {
      return { name: tc.name, error, args: tc.args };
    }
  })
);
```

**Sources:** [src/tools/finance/get-financials.ts:161-172](), [src/tools/finance/utils.ts:8]()

#### Result Aggregation
The routers aggregate results into a single object, appending ticker suffixes to keys (e.g., `get_income_statements_AAPL`) when multiple assets are involved to avoid collisions.

**Sources:** [src/tools/finance/get-financials.ts:175-195](), [src/tools/finance/get-market-data.ts:176-200]()

---

# Page: Stock Screener & Fundamentals

# Stock Screener & Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/key-ratios.ts](src/tools/finance/key-ratios.ts)
- [src/tools/finance/screen-stocks.ts](src/tools/finance/screen-stocks.ts)
- [src/tools/finance/stock-price.ts](src/tools/finance/stock-price.ts)
- [src/tools/finance/utils.ts](src/tools/finance/utils.ts)
- [src/utils/concurrency.ts](src/utils/concurrency.ts)

</details>



The Stock Screener and Fundamentals tools provide Dexter with the ability to perform complex market-wide filtering and deep-dive analysis of company financials. This system comprises the `stock_screener` meta-tool, which translates natural language queries into structured API filters, and a suite of underlying tools for retrieving income statements, balance sheets, cash flow, key ratios, and financial segments.

## Stock Screener Meta-Tool

The `stock_screener` tool allows the agent to find stocks matching specific financial criteria using natural language. It is implemented in [src/tools/finance/screen-stocks.ts:110-120]().

### Natural Language to Code Entity Mapping
The following diagram illustrates how the `stock_screener` bridges natural language intent to the structured API schema required by the Financial Datasets API.

"Stock Screener: Natural Language to Filter Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Query1["'P/E below 15 and revenue growth > 20%'"]
        Query2["'Tech stocks with ROE above 15%'"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (screen-stocks.ts)"]
        ScreenerTool["createScreenStocks(model)"]
        PromptBuilder["buildScreenerPrompt(metrics)"]
        LlmCall["callLlm() with outputSchema"]
        FilterSchema["ScreenerFilterSchema"]
        
        subgraph "APIInteraction" ["API Interaction"]
            GetFilters["getScreenerFilters()"]
            ApiReq["api.post('/financials/search/screener')"]
        end
    end

    Query1 --> ScreenerTool
    Query2 --> ScreenerTool
    ScreenerTool --> GetFilters
    ScreenerTool --> LlmCall
    LlmCall -.->|"Uses"| PromptBuilder
    LlmCall -.->|"Validates with"| FilterSchema
    LlmCall --> ApiReq
```

**Sources:** [src/tools/finance/screen-stocks.ts:70-100](), [src/tools/finance/screen-stocks.ts:110-147]()

### Implementation Details
The screening process involves two distinct steps to ensure accuracy:

1.  **Metric Discovery**: The tool first fetches available screener metrics from the API via `getScreenerFilters()` [src/tools/finance/screen-stocks.ts:43-51](). These metrics are cached in `cachedFilters` to reduce latency [src/tools/finance/screen-stocks.ts:40-41]().
2.  **Structured Translation**: The LLM is provided with the full list of available metrics and the user's query. It must output a JSON object matching the `ScreenerFilterSchema` [src/tools/finance/screen-stocks.ts:53-61]().

**Key Logic:**
*   **Decimal Scaling**: The prompt explicitly instructs the LLM to scale percentages to decimals (e.g., "ROE above 15%" becomes `return_on_equity gt 0.15`) [src/tools/finance/screen-stocks.ts:91]().
*   **GICS Mapping**: Sector and industry queries are mapped to GICS classifications (e.g., "tech" to `sector eq "Information Technology"`) [src/tools/finance/screen-stocks.ts:97]().
*   **Operators**: Supports `gt`, `gte`, `lt`, `lte`, `eq`, and `in` [src/tools/finance/screen-stocks.ts:56]().

**Sources:** [src/tools/finance/screen-stocks.ts:43-61](), [src/tools/finance/screen-stocks.ts:91-97]()

## Fundamental Data Tools

The fundamentals system provides granular access to company financial health through several specialized tools.

### Key Ratios and Metrics
The `get_key_ratios` and `get_historical_key_ratios` tools provide snapshots and time-series data for valuation, profitability, and liquidity.

| Tool Name | Implementation | Description |
| :--- | :--- | :--- |
| `get_key_ratios` | [src/tools/finance/key-ratios.ts:15-26]() | Fetches the latest snapshot of ratios like P/E, ROE, and Debt/Equity. |
| `get_historical_key_ratios` | [src/tools/finance/key-ratios.ts:70-91]() | Retrieves historical ratios for trend analysis (annual, quarterly, or TTM). |

**Sources:** [src/tools/finance/key-ratios.ts:15-91]()

### Data Flow for Fundamentals
All fundamental tools utilize a centralized `api` client and common utility patterns.

"Fundamental Data Retrieval Flow"
```mermaid
sequenceDiagram
    participant Agent as "Agent Orchestrator"
    participant Tool as "Key Ratios / Price Tool"
    participant API as "api.ts (Financial Datasets)"
    participant Cache as "In-Memory Cache"

    Agent->>Tool: invoke({ ticker: "AAPL" })
    Tool->>API: get(path, params, { cacheable: true })
    API->>Cache: Check for valid entry
    alt Cache Hit
        Cache-->>API: Return cached data
    else Cache Miss
        API->>API: Fetch from Financial Datasets API
        API->>Cache: Store result with TTL
    end
    API-->>Tool: data + source URL
    Tool-->>Agent: formatToolResult(data)
```

**Key Implementation Details:**
*   **Caching**: Ratios are cached using `TTL_1H` for snapshots and `TTL_6H` for historical data to optimize performance [src/tools/finance/key-ratios.ts:23](), [src/tools/finance/key-ratios.ts:85]().
*   **Field Stripping**: Redundant fields like `accession_number` and `currency` are stripped from historical responses using `stripFieldsDeep` to conserve context window tokens [src/tools/finance/key-ratios.ts:7](), [src/tools/finance/key-ratios.ts:87]().

**Sources:** [src/tools/finance/key-ratios.ts:7-23](), [src/tools/finance/key-ratios.ts:85-89](), [src/tools/finance/utils.ts:8-12]()

## Stock Price and Market Data

While fundamental analysis often focuses on statements, current market context is provided by price tools.

*   **`get_stock_price`**: Fetches the current real-time snapshot (OHLC, volume, market cap) [src/tools/finance/stock-price.ts:16-27]().
*   **`get_stock_prices`**: Retrieves historical OHLCV data over a date range [src/tools/finance/stock-price.ts:41-60]().
*   **Conditional Caching**: For historical prices, the system only caches the result if the `end_date` is in the past, ensuring that incomplete "today" data is not persisted [src/tools/finance/stock-price.ts:54-57]().

**Sources:** [src/tools/finance/stock-price.ts:16-60]()

## Shared Utilities

The financial tools share a set of utilities to ensure robustness:

*   **Timeouts**: Sub-tools are wrapped in `withTimeout` (defaulting to 15s) to prevent the agent from hanging on slow API responses [src/tools/finance/utils.ts:6](), [src/tools/finance/utils.ts:18-29]().
*   **Concurrency**: When the agent needs to fetch data for multiple tickers, the system can utilize the `all` generator utility to run requests concurrently with a cap [src/utils/concurrency.ts:24-60]().

**Sources:** [src/tools/finance/utils.ts:6-29](), [src/utils/concurrency.ts:24-60]()

---

# Page: Market Data & News Tools

# Market Data & News Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/crypto.ts](src/tools/finance/crypto.ts)
- [src/tools/finance/filings.ts](src/tools/finance/filings.ts)
- [src/tools/finance/key-ratios.ts](src/tools/finance/key-ratios.ts)
- [src/tools/finance/news.ts](src/tools/finance/news.ts)
- [src/tools/finance/stock-price.ts](src/tools/finance/stock-price.ts)

</details>



This page documents the direct API tools within Dexter used for retrieving stock prices, cryptocurrency data, company news, and SEC filing content. These tools provide the raw data layer for market analysis and real-time monitoring, primarily interfacing with the Financial Datasets API.

## Overview

Market data and news tools are implemented as `DynamicStructuredTool` instances. They are designed to be "atomic," meaning they perform a single specific data retrieval task. These tools are often orchestrated by higher-level meta-tools like `get_market_data` but can also be invoked directly by the agent when specific data points (like a crypto price or a specific 10-K section) are required.

### Tool Architecture & Data Flow

The following diagram bridges the Natural Language Space (the agent's intent) to the Code Entity Space (the specific tool implementations and the underlying `api` utility).

**Intent to Implementation Mapping**

```mermaid
graph TD
    subgraph NL_Space["Natural Language Space (Agent Intent)"]
        I1["'What is the current price of BTC?'"]
        I2["'Get the Business section from AAPL's 10-K'"]
        I3["'Show me recent news for TSLA'"]
    end

    subgraph Code_Entity_Space["Code Entity Space (src/tools/finance/)"]
        direction TB
        T1["getCryptoPriceSnapshot<br/>(get_crypto_price_snapshot)"]
        T2["get10KFilingItems<br/>(get_10K_filing_items)"]
        T3["getCompanyNews<br/>(get_company_news)"]
        API["api.get()<br/>(api.ts)"]
    end

    I1 --> T1
    I2 --> T2
    I3 --> T3
    T1 & T2 & T3 --> API
```

Sources: [src/tools/finance/crypto.ts:14-23](), [src/tools/finance/filings.ts:87-102](), [src/tools/finance/news.ts:18-31]()

## Price & Ticker Tools

These tools handle both equity and cryptocurrency pricing, supporting snapshots and historical time-series data.

### Stock Price Tools
- **`get_stock_price`**: Fetches a current snapshot (OHLC, volume, market cap) for a ticker [src/tools/finance/stock-price.ts:16-27]().
- **`get_stock_prices`**: Retrieves historical OHLCV data. It implements conditional caching: if the `end_date` is before today, the data is considered final and cached indefinitely [src/tools/finance/stock-price.ts:41-60]().
- **`get_available_stock_tickers`**: Helper tool to fetch the list of supported tickers, cached for 24 hours [src/tools/finance/stock-price.ts:62-70]().

### Cryptocurrency Tools
- **`get_crypto_price_snapshot`**: Supports both USD pairs (e.g., `BTC-USD`) and crypto-to-crypto pairs (e.g., `BTC-ETH`) [src/tools/finance/crypto.ts:14-23]().
- **`get_crypto_prices`**: Historical data with configurable intervals (`minute`, `day`, `week`, etc.) and an `interval_multiplier` [src/tools/finance/crypto.ts:43-62]().
- **`get_available_crypto_tickers`**: Lists available crypto pairs [src/tools/finance/crypto.ts:64-72]().

Sources: [src/tools/finance/stock-price.ts](), [src/tools/finance/crypto.ts]()

## News & Sentiment Tools

### getCompanyNews
This tool (`get_company_news`) serves two purposes:
1. **Company Specific**: When a `ticker` is provided, it fetches news for that entity [src/tools/finance/news.ts:25]().
2. **Broad Market**: When the `ticker` is omitted, it retrieves macro-economic and general market news (rates, earnings, geopolitics) [src/tools/finance/news.ts:21]().

Results are cached for 15 minutes (`TTL_15M`) to ensure the agent has access to recent developments while preventing redundant API consumption [src/tools/finance/news.ts:28]().

Sources: [src/tools/finance/news.ts:18-31]()

## SEC Filing Content Tools

While `get_filings` returns metadata (accession numbers, URLs), the following tools are used to retrieve the actual text content of specific report sections.

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `get_filings` | Returns list of filings and metadata | `ticker`, `filing_type`, `limit` |
| `get_10K_filing_items` | Extracts sections like "Business" (Item-1) or "MD&A" (Item-7) | `ticker`, `accession_number`, `items` |
| `get_10Q_filing_items` | Extracts quarterly sections like "Financial Statements" (Part-1, Item-1) | `ticker`, `accession_number`, `items` |
| `get_8K_filing_items` | Retrieves the full text of material event reports | `ticker`, `accession_number` |

**Data Retrieval Flow for Filings**

```mermaid
sequenceDiagram
    participant Agent
    participant F_Tool["get_filings"]
    participant I_Tool["get_10K_filing_items"]
    participant API["Financial Datasets API"]

    Agent->>F_Tool: Find latest 10-K for AAPL
    F_Tool->>API: GET /filings/ (ticker=AAPL, type=10-K)
    API-->>F_Tool: Returns accession_number: "0000320193-24-000123"
    F_Tool-->>Agent: Metadata with accession_number
    Agent->>I_Tool: Get Item-1A (Risk Factors) using accession_number
    I_Tool->>API: GET /filings/items/ (accession_number=..., item=Item-1A)
    API-->>I_Tool: Returns text content
    I_Tool-->>Agent: Item content for analysis
```

Sources: [src/tools/finance/filings.ts:57-70](), [src/tools/finance/filings.ts:87-102](), [src/tools/finance/filings.ts:119-134](), [src/tools/finance/filings.ts:145-158]()

## Implementation Details

### API Integration & Caching
All tools in this category utilize the central `api` utility. A critical feature is the use of Time-To-Live (TTL) constants to manage the local file cache:
- **`TTL_15M`**: Used for volatile data like news [src/tools/finance/news.ts:28]().
- **`TTL_1H`**: Used for metrics snapshots [src/tools/finance/key-ratios.ts:23]().
- **`TTL_24H`**: Used for immutable or slow-changing data like SEC filing items or ticker lists [src/tools/finance/filings.ts:99](), [src/tools/finance/stock-price.ts:67]().

### Result Formatting
Every tool wraps its output in `formatToolResult()`, which standardizes the response for the agent's scratchpad and includes the source URL for transparency [src/tools/types.ts]().

Sources: [src/tools/finance/api.ts](), [src/tools/finance/utils.ts]()

---

# Page: SEC Filings Tools

# SEC Filings Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/crypto.ts](src/tools/finance/crypto.ts)
- [src/tools/finance/filings.ts](src/tools/finance/filings.ts)
- [src/tools/finance/read-filings.ts](src/tools/finance/read-filings.ts)

</details>



This page documents Dexter's tools for retrieving and reading SEC filings (10-K annual reports, 10-Q quarterly reports, and 8-K current reports). These tools provide both direct access to filing metadata and content, as well as an intelligent meta-tool that orchestrates multi-step retrieval workflows using LLM-powered planning.

For general financial data tools like stock prices and fundamentals, see [Specialized Financial Tools](5.4). For web search capabilities, see [Web Search Tools](5.6).

## Tool Architecture

Dexter's SEC filings tools are organized into two layers: **direct access tools** that make specific API calls to retrieve filing metadata or content, and a **meta-tool** (`read_filings`) that uses LLMs to intelligently plan and execute multi-step retrieval workflows.

### System Components Diagram
This diagram bridges the natural language space (user queries) to the code entity space (specific tool classes and functions).

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Query["'Read Apple's 10-K risk factors'"]
    end

    subgraph "Code_Entity_Space:_Meta-Tool_Layer"
        ReadFilings["read_filings<br/>createReadFilings()"]
        PlanSchema["FilingPlanSchema<br/>(Zod Schema)"]
    end
    
    subgraph "Code_Entity_Space:_Direct_Tools_Layer"
        GetFilings["get_filings<br/>getFilings"]
        Get10K["get_10K_filing_items<br/>get10KFilingItems"]
        Get10Q["get_10Q_filing_items<br/>get10QFilingItems"]
        Get8K["get_8K_filing_items<br/>get8KFilingItems"]
    end
    
    subgraph "Infrastructure_&_API"
        APIClient["api.ts<br/>api.get()"]
        FinDataAPI["Financial Datasets API<br/>/filings/"]
    end
    
    Query --> ReadFilings
    ReadFilings -- "Step 1: Plan" --> PlanSchema
    ReadFilings -- "Step 2: Execute" --> GetFilings
    ReadFilings -- "Step 2: Execute" --> Get10K
    ReadFilings -- "Step 2: Execute" --> Get10Q
    ReadFilings -- "Step 2: Execute" --> Get8K
    
    GetFilings --> APIClient
    Get10K --> APIClient
    Get10Q --> APIClient
    Get8K --> APIClient
    APIClient --> FinDataAPI
```

**Sources:** [src/tools/finance/filings.ts:57-159](), [src/tools/finance/read-filings.ts:162-289](), [src/tools/finance/api.ts:1-20]()

## Filing Metadata Tool

The `get_filings` tool retrieves metadata about a company's SEC filings without fetching the actual content. This is useful for discovering what filings are available and obtaining accession numbers needed to retrieve filing content.

### Tool Definition

| Property | Value |
|----------|-------|
| **Name** | `get_filings` |
| **Implementation** | [src/tools/finance/filings.ts:57-70]() |
| **Purpose** | Retrieve filing metadata (accession numbers, types, URLs) |
| **Returns** | Filing metadata only, NOT content |

### Input Schema

```typescript
{
  ticker: string;              // Stock ticker (e.g., 'AAPL') [src/tools/finance/filings.ts:40-42]()
  filing_type?: Array<'10-K' | '10-Q' | '8-K'>;  // Optional filter [src/tools/finance/filings.ts:43-48]()
  limit?: number;              // Max filings to return (default: 10) [src/tools/finance/filings.ts:49-54]()
}
```

**Sources:** [src/tools/finance/filings.ts:39-70]()

## Filing Content Tools

Three specialized tools retrieve the actual text content from specific filing types. Each tool requires an `accession_number` (obtained from `get_filings`) and supports selective retrieval of specific sections (items).

### Tool Comparison

| Tool | Filing Type | Sections Support | Implementation |
|------|-------------|------------------|----------------|
| `get_10K_filing_items` | 10-K Annual Reports | Optional `items` selection | [src/tools/finance/filings.ts:87-102]() |
| `get_10Q_filing_items` | 10-Q Quarterly Reports | Optional `items` selection | [src/tools/finance/filings.ts:119-134]() |
| `get_8K_filing_items` | 8-K Current Reports | No item selection | [src/tools/finance/filings.ts:145-159]() |

### Caching Strategy

All filing content tools use caching because **SEC filings are legally immutable once filed**. The API call includes `{ cacheable: true }` and a 24-hour TTL (`TTL_24H`) to enable local file caching via the cache system.

```typescript
// SEC filings are legally immutable once filed
const { data, url } = await api.get('/filings/items/', params, { cacheable: true, ttlMs: TTL_24H });
```

**Sources:** [src/tools/finance/filings.ts:98-99](), [src/tools/finance/filings.ts:130-131](), [src/tools/finance/filings.ts:155-156](), [src/tools/finance/utils.ts:1-5]()

## Filing Item Types System

The `getFilingItemTypes()` function fetches canonical item type names from the API, which provides structured metadata about each filing section including names, titles, and descriptions. This metadata is used to guide the LLM in selecting specific sections.

### Implementation Details

The function implements **request-level caching** using a local variable `cachedItemTypes` to avoid redundant API calls within a single query execution.

```typescript
let cachedItemTypes: FilingItemTypes | null = null;

export async function getFilingItemTypes(): Promise<FilingItemTypes> {
  if (cachedItemTypes) {
    return cachedItemTypes;
  }
  // ... fetch and populate cachedItemTypes
}
```

**Sources:** [src/tools/finance/filings.ts:19-37]()

## The read_filings Meta-Tool

The `read_filings` tool is an **intelligent meta-tool** that takes a natural language query and orchestrates a multi-step workflow. It is created via `createReadFilings(model)` to ensure it uses the agent's current LLM for internal routing.

### Two-LLM Workflow Architecture

The tool implements a sequence of operations: planning, metadata retrieval, and content extraction.

```mermaid
sequenceDiagram
    participant Agent
    participant ReadFilings as "read_filings<br/>createReadFilings()"
    participant LLM1 as "LLM Step 1<br/>Planning"
    participant GetFilings as "get_filings"
    participant LLM2 as "LLM Step 2<br/>Content Selection"
    participant ContentTools as "Filing Item Tools"
    
    Agent->>ReadFilings: invoke({query: "AAPL risk factors"})
    
    Note over ReadFilings,LLM1: Step 1: Planning
    ReadFilings->>LLM1: buildPlanPrompt()
    LLM1-->>ReadFilings: FilingPlan {ticker: "AAPL", types: ["10-K"]}
    
    Note over ReadFilings,GetFilings: Metadata Discovery
    ReadFilings->>GetFilings: invoke()
    GetFilings-->>ReadFilings: Accession numbers
    
    Note over ReadFilings,LLM2: Step 2: Selective Reading
    ReadFilings->>LLM2: buildStep2Prompt() + Filing Metadata
    LLM2-->>ReadFilings: tool_calls: [get_10K_filing_items(items: ["Item-1A"])]
    
    Note over ReadFilings,ContentTools: Execution
    ReadFilings->>ContentTools: invoke()
    ContentTools-->>ReadFilings: Text Content
    
    ReadFilings->>Agent: Final combined result
```

**Sources:** [src/tools/finance/read-filings.ts:162-289]()

### Step 1: Planning with Structured Output

The first LLM call uses **structured output** (`outputSchema: FilingPlanSchema`) to resolve company names to tickers and infer the required filing types (e.g., "risk factors" → 10-K).

**Sources:** [src/tools/finance/read-filings.ts:49-65](), [src/tools/finance/read-filings.ts:177-182]()

### Step 2: Content Selection with Tool Calling

The second LLM call uses **native tool calling** (`tools: STEP2_TOOLS`) to select specific items (e.g., `Item-1A` for risk factors) and appropriate content retrieval tools.

**Guidelines for Step 2:**
1. Select most relevant filings (max 3). [src/tools/finance/read-filings.ts:138]()
2. **Always specify items** for 10-K and 10-Q to avoid massive payloads. [src/tools/finance/read-filings.ts:139-140]()
3. Use `get_10K_filing_items`, `get_10Q_filing_items`, or `get_8K_filing_items` as appropriate. [src/tools/finance/read-filings.ts:147-149]()

**Sources:** [src/tools/finance/read-filings.ts:119-152](), [src/tools/finance/read-filings.ts:211-224]()

## Execution and Error Handling

### Parallel Execution
The meta-tool executes content retrieval tool calls in parallel using `Promise.all`, with a timeout wrapper `withTimeout` to prevent execution hangs.

**Sources:** [src/tools/finance/read-filings.ts:230-234](), [src/tools/finance/utils.ts:9-10]()

### Error Reporting
Errors during individual filing retrieval are captured and returned in an `_errors` field within the tool result, allowing the agent to see partial successes.

```typescript
if (failedResults.length > 0) {
  combinedData._errors = failedResults.map((r) => ({
    tool: r.tool,
    args: r.args,
    error: r.error,
  }));
}
```

**Sources:** [src/tools/finance/read-filings.ts:278-284]()

## Progress Reporting

The `read_filings` tool provides real-time feedback through the `onProgress` callback, informing the user of each stage:
- "Planning filing search..." [src/tools/finance/read-filings.ts:175]()
- "Fetching [Types] filings for [Ticker]..." [src/tools/finance/read-filings.ts:193]()
- "Selecting content to read..." [src/tools/finance/read-filings.ts:208]()
- "Reading [N] filings..." [src/tools/finance/read-filings.ts:233]()

**Sources:** [src/tools/finance/read-filings.ts:171-233]()

---

# Page: Web Search Tools

# Web Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/components/index.ts](src/components/index.ts)
- [src/components/select-list.ts](src/components/select-list.ts)
- [src/controllers/search-selection.ts](src/controllers/search-selection.ts)
- [src/tools/search/exa.ts](src/tools/search/exa.ts)
- [src/tools/search/langsearch.ts](src/tools/search/langsearch.ts)
- [src/tools/search/perplexity.ts](src/tools/search/perplexity.ts)
- [src/tools/search/tavily.ts](src/tools/search/tavily.ts)
- [src/tools/types.ts](src/tools/types.ts)

</details>



## Purpose and Scope

This document covers the web search capabilities in Dexter, which enable the agent to query the internet for current information. The system provides conditional provider selection across multiple search APIs (Exa, Perplexity, Tavily, and LangSearch) with user-configurable preferences.

For browser-based web interaction and content extraction, see [Browser Tool](5.7). For specialized financial data retrieval, see [Financial Search Router](5.2).

## Architecture Overview

The web search system implements a provider abstraction where multiple search engines can be used through a unified `web_search` tool interface. Dexter allows users to select their preferred provider and manages the necessary API keys through an interactive selection flow.

### Search Selection Flow

The `SearchSelectionController` manages the state machine for choosing a search provider. It handles checking for existing API keys, prompting for new ones, and saving preferences to the local configuration. [src/controllers/search-selection.ts:23-51]()

```mermaid
flowchart TD
    Start["User triggers /search"]
    Controller["SearchSelectionController<br/>src/controllers/search-selection.ts"]
    UI["createSearchProviderSelector<br/>src/components/select-list.ts"]
    Config["getSetting/setSetting<br/>src/utils/config.js"]
    
    Start --> Controller
    Controller --> UI
    UI -->|"Provider Selected"| CheckKey{"checkApiKeyForSearchProvider()"}
    CheckKey -->|"Key Exists"| Commit["commitPreference()"]
    CheckKey -->|"Key Missing"| Confirm["api_key_confirm state"]
    Confirm -->|"Wants to set"| Input["api_key_input state"]
    Input -->|"API Key Submitted"| Save["saveApiKeyForSearchProvider()"]
    Save --> Commit
    Commit --> Config
```

**Sources:** [src/controllers/search-selection.ts:9-17](), [src/controllers/search-selection.ts:63-73](), [src/components/select-list.ts:57-76](), [src/utils/config.js:1-2]()

### Tool Interface Structure

All search providers are implemented as `DynamicStructuredTool` instances from LangChain. They share a common schema requiring a `query` string and returning a formatted result string. [src/tools/search/exa.ts:25-31](), [src/tools/search/perplexity.ts:51-57](), [src/tools/search/tavily.ts:17-23](), [src/tools/search/langsearch.ts:55-61]()

```mermaid
classDiagram
    class DynamicStructuredTool {
        +name: string
        +description: string
        +schema: ZodObject
        +func: async function
    }
    
    class exaSearch {
        +name: "web_search"
    }
    
    class tavilySearch {
        +name: "web_search"
    }
    
    class perplexitySearch {
        +name: "web_search"
    }

    class langSearch {
        +name: "web_search"
    }
    
    DynamicStructuredTool <|-- exaSearch
    DynamicStructuredTool <|-- tavilySearch
    DynamicStructuredTool <|-- perplexitySearch
    DynamicStructuredTool <|-- langSearch
```

**Sources:** [src/tools/search/exa.ts:25-43](), [src/tools/search/tavily.ts:17-35](), [src/tools/search/perplexity.ts:51-89](), [src/tools/search/langsearch.ts:55-91]()

## Provider Implementations

### Exa Search
Exa is a neural search engine. Dexter uses the `ExaSearchResults` wrapper to return relevant links with content highlights. [src/tools/search/exa.ts:17-20]()

*   **API Key:** `EXASEARCH_API_KEY` [README.md:106]()
*   **Implementation:** Uses `exa-js` and `parseSearchResults` to normalize output. [src/tools/search/exa.ts:11-23]()

**Sources:** [src/tools/search/exa.ts:11-23](), [src/tools/search/exa.ts:34-36]()

### Perplexity Search
Perplexity provides a grounded LLM-generated answer alongside citations. [src/tools/search/perplexity.ts:51-54]()

*   **API Key:** `PERPLEXITY_API_KEY` [src/tools/search/perplexity.ts:25]()
*   **Model:** `sonar` [src/tools/search/perplexity.ts:7]()
*   **Data Flow:** Calls the Perplexity Chat Completions API (`https://api.perplexity.ai/chat/completions`) and extracts both the generated `content` and `citations`. [src/tools/search/perplexity.ts:30-41](), [src/tools/search/perplexity.ts:60-82]()

**Sources:** [src/tools/search/perplexity.ts:6-7](), [src/tools/search/perplexity.ts:24-49](), [src/tools/search/perplexity.ts:60-82]()

### Tavily Search
Tavily is optimized for LLM agents to provide clean, extracted content. [src/tools/search/tavily.ts:17-20]()

*   **API Key:** `TAVILY_API_KEY` [README.md:107]()
*   **Implementation:** Uses LangChain's native `TavilySearch` class with a limit of 5 results. [src/tools/search/tavily.ts:12]()

**Sources:** [src/tools/search/tavily.ts:8-15](), [src/tools/search/tavily.ts:24-28]()

### LangSearch
LangSearch provides a web search API with summary capabilities. [src/tools/search/langsearch.ts:55-58]()

*   **API Key:** `LANGSEARCH_API_KEY` [src/tools/search/langsearch.ts:29]()
*   **Implementation:** Sends a POST request to `https://api.langsearch.com/v1/web-search` with `summary: true`. [src/tools/search/langsearch.ts:6-44]()
*   **Data Extraction:** Maps `webPages.value` to a standard format including titles, URLs, and snippets. [src/tools/search/langsearch.ts:70-84]()

**Sources:** [src/tools/search/langsearch.ts:6-53](), [src/tools/search/langsearch.ts:62-84]()

## Result Processing

### Search Result Normalization
The `parseSearchResults` utility in `src/tools/types.ts` is critical for maintaining provider agnosticism. It identifies the "shape" of the response and extracts source URLs regardless of whether the provider returns a nested object or a direct array. [src/tools/types.ts:19-53]()

| Provider | Response Shape | Extraction Logic |
| :--- | :--- | :--- |
| **Exa** | `{ results: [{ url: string }] }` | Maps `results` array for `url` keys. [src/tools/types.ts:37-44]() |
| **Tavily** | `[{ url: string }]` | Maps the top-level array for `url` keys. [src/tools/types.ts:46-50]() |

**Sources:** [src/tools/types.ts:19-53]()

### Standardized Output
All tools use `formatToolResult` to wrap their data. This ensures the agent receives a consistent JSON string containing the `data` and an optional `sourceUrls` array for citation tracking. [src/tools/types.ts:6-12]()

**Sources:** [src/tools/types.ts:6-12]()

## Performance and Error Handling

1.  **Lazy Initialization**: Clients (Exa, Tavily) are only instantiated upon the first tool call to prevent environment errors during startup if keys are missing. [src/tools/search/exa.ts:8-23](), [src/tools/search/tavily.ts:7-15]()
2.  **Error Context**: Errors are caught and re-thrown with provider-specific prefixes (e.g., `[Perplexity API]`) to assist in debugging via the scratchpad logs. [src/tools/search/perplexity.ts:83-88](), [src/tools/search/exa.ts:37-41](), [src/tools/search/langsearch.ts:85-89]()
3.  **Scratchpad Logging**: Every search tool result is logged to a JSONL file in `.dexter/scratchpad/`, including the raw result and the LLM's summary of the findings. [README.md:140-160]()

**Sources:** [src/tools/search/exa.ts:8-23](), [src/tools/search/perplexity.ts:83-88](), [src/tools/search/langsearch.ts:85-89](), [README.md:140-160]()

---

# Page: Browser Tool

# Browser Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skills/dcf/SKILL.md](src/skills/dcf/SKILL.md)
- [src/skills/dcf/sector-wacc.md](src/skills/dcf/sector-wacc.md)
- [src/tools/browser/browser.ts](src/tools/browser/browser.ts)
- [src/tools/browser/index.ts](src/tools/browser/index.ts)
- [src/tools/filesystem/read-file.ts](src/tools/filesystem/read-file.ts)
- [src/tools/search/index.ts](src/tools/search/index.ts)

</details>



## Purpose and Scope

The Browser Tool provides Playwright-based web automation capabilities for the Dexter agent, enabling navigation, content extraction, and interactive web page manipulation. This tool allows the agent to access dynamic web content, interact with JavaScript-heavy sites, and extract information not available through static scraping [src/tools/browser/browser.ts:27-38]().

While `web_fetch` is the preferred tool for simple, one-shot reading of static pages due to its speed and built-in caching, the `browser` tool is reserved for interactive tasks requiring JavaScript rendering, clicking, or form filling [src/tools/browser/browser.ts:30-38]().

**Sources:** [src/tools/browser/browser.ts:27-130](), [src/tools/search/index.ts:5-27]()

---

## Architecture Overview

The browser tool is implemented as a `DynamicStructuredTool` that manages a persistent Playwright browser instance with stateful element tracking. It exposes six primary actions through a single tool interface [src/tools/browser/browser.ts:1-130]().

### Browser Tool Architecture

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["Agent Orchestrator"]
        ToolExecutor["AgentToolExecutor"]
    end
    
    subgraph "Browser Tool Entity Space"
        BrowserTool["browserTool<br/>DynamicStructuredTool"]
        ActionRouter["Action Router<br/>switch(action)"]
        
        Navigate["navigate action"]
        Open["open action"]
        Snapshot["snapshot action"]
        Act["act action"]
        Read["read action"]
        Close["close action"]
    end
    
    subgraph "Browser Management"
        EnsureBrowser["ensureBrowser()"]
        BrowserInstance["browser: Browser"]
        PageInstance["page: Page"]
        CloseBrowser["closeBrowser()"]
    end
    
    subgraph "Element Tracking"
        TakeSnapshot["takeSnapshot()"]
        SnapshotForAI["page._snapshotForAI()"]
        ParseRefs["parseRefsFromSnapshot()"]
        CurrentRefs["currentRefs: Map"]
        ResolveRef["resolveRefToLocator()"]
    end
    
    subgraph "Playwright API"
        ChromiumLaunch["chromium.launch()"]
        PageGoto["page.goto()"]
        PageLocator["page.locator()"]
        LocatorClick["locator.click()"]
    end
    
    Agent --> ToolExecutor
    ToolExecutor --> BrowserTool
    
    BrowserTool --> ActionRouter
    ActionRouter --> Navigate
    ActionRouter --> Open
    ActionRouter --> Snapshot
    ActionRouter --> Act
    ActionRouter --> Read
    ActionRouter --> Close
    
    Navigate --> EnsureBrowser
    Open --> EnsureBrowser
    Snapshot --> EnsureBrowser
    Act --> EnsureBrowser
    Read --> EnsureBrowser
    Close --> CloseBrowser
    
    EnsureBrowser --> BrowserInstance
    EnsureBrowser --> PageInstance
    
    Snapshot --> TakeSnapshot
    TakeSnapshot --> SnapshotForAI
    TakeSnapshot --> ParseRefs
    ParseRefs --> CurrentRefs
    
    Act --> CurrentRefs
    Act --> ResolveRef
    
    EnsureBrowser --> ChromiumLaunch
    Navigate --> PageGoto
    ResolveRef --> PageLocator
    Act --> LocatorClick
```

**Sources:** [src/tools/browser/browser.ts:1-12](), [src/tools/browser/index.ts:1-2]()

---

## Browser Lifecycle Management

The browser tool maintains a singleton Chromium browser instance and page that persist across multiple tool calls within an agent session.

### Initialization

The browser is lazily initialized on first use through the `ensureBrowser()` function [src/tools/browser/browser.ts:132-145]().

```typescript
async function ensureBrowser(): Promise<Page>
```

| State Variable | Type | Purpose |
|---------------|------|---------|
| `browser` | `Browser \| null` | Singleton Chromium browser instance [src/tools/browser/browser.ts:7]() |
| `page` | `Page \| null` | Current active page [src/tools/browser/browser.ts:8]() |
| `currentRefs` | `Map<string, RefMetadata>` | Element references from last snapshot [src/tools/browser/browser.ts:11]() |

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> "Uninitialized"
    
    "Uninitialized" --> "BrowserLaunching": "ensureBrowser() called"
    "BrowserLaunching" --> "BrowserReady": "chromium.launch()"
    
    "BrowserReady" --> "ContextCreating": "First page needed"
    "ContextCreating" --> "PageReady": "context.newPage()"
    
    "PageReady" --> "Navigating": "navigate/open action"
    "Navigating" --> "PageReady": "goto complete"
    
    "PageReady" --> "Snapshotting": "snapshot action"
    "Snapshotting" --> "PageReady": "snapshot complete"
    
    "PageReady" --> "Acting": "act action"
    "Acting" --> "PageReady": "interaction complete"
    
    "PageReady" --> "Reading": "read action"
    "Reading" --> "PageReady": "content extracted"
    
    "PageReady" --> "Closing": "close action"
    "Closing" --> "Uninitialized": "closeBrowser()"
    
    "BrowserReady" --> "Closing": "close action"
    "Closing" --> [*]
```

**Sources:** [src/tools/browser/browser.ts:7-157]()

### Cleanup

The `closeBrowser()` function resets all state and frees system resources [src/tools/browser/browser.ts:150-157]().

- Closes the browser instance.
- Nullifies `browser` and `page` references.
- Clears the `currentRefs` map.

---

## Action System

The browser tool exposes six actions through a unified schema. Each action is handled by a dispatcher within the tool's execution function.

### Action Reference Table

| Action | Purpose | Required Parameters | Returns |
|--------|---------|---------------------|---------|
| `navigate` | Load a URL in current page | `url` | Page metadata + hint [src/tools/browser/browser.ts:68]() |
| `open` | Open URL in new tab | `url` | Page metadata + hint [src/tools/browser/browser.ts:69]() |
| `snapshot` | Get AI-optimized page structure | `maxChars?` | Structured snapshot with refs [src/tools/browser/browser.ts:70]() |
| `act` | Interact with page elements | `request` | Action result + hint [src/tools/browser/browser.ts:71]() |
| `read` | Extract full text content | none | Page text content [src/tools/browser/browser.ts:72]() |
| `close` | Close browser and cleanup | none | Success confirmation [src/tools/browser/browser.ts:73]() |

**Sources:** [src/tools/browser/browser.ts:66-74]()

---

## Snapshot System and Element Tracking

The snapshot system provides structured page representations optimized for LLM consumption, using an accessibility tree format with clickable refs.

### Snapshot Generation Flow

```mermaid
sequenceDiagram
    participant Agent
    participant BrowserTool as "browserTool"
    participant TakeSnapshot as "takeSnapshot()"
    participant Page as "Playwright Page"
    participant ParseRefs as "parseRefsFromSnapshot()"
    participant CurrentRefs as "currentRefs Map"
    
    Agent->>BrowserTool: action="snapshot"
    BrowserTool->>Page: waitForLoadState("networkidle")
    BrowserTool->>TakeSnapshot: takeSnapshot(page, maxChars)
    
    TakeSnapshot->>Page: _snapshotForAI({timeout, track})
    Page-->>TakeSnapshot: {full: snapshotString}
    
    TakeSnapshot->>ParseRefs: parseRefsFromSnapshot(snapshot)
    ParseRefs->>ParseRefs: "Extract [ref=eN] patterns"
    ParseRefs-->>TakeSnapshot: "Map of refs"
    TakeSnapshot->>CurrentRefs: "Store ref mappings"
    
    TakeSnapshot-->>BrowserTool: {snapshot, truncated, refs}
    BrowserTool-->>Agent: "Formatted result with hint"
```

**Sources:** [src/tools/browser/browser.ts:54-81](), [src/tools/browser/browser.ts:163-190]()

### Ref Format and Parsing

The snapshot uses refs like `[ref=e12]`. The `parseRefsFromSnapshot()` function extracts these patterns to build a metadata map [src/tools/browser/browser.ts:163-190]().

| Ref Component | Pattern | Purpose |
|---------------|---------|---------|
| `ref` | `[ref=e\d+]` | Unique element identifier [src/tools/browser/browser.ts:169]() |
| `role` | First word after `-` | ARIA role (button, link, etc.) [src/tools/browser/browser.ts:175]() |
| `name` | Text in `"quotes"` | Accessible name [src/tools/browser/browser.ts:179]() |
| `nth` | `[nth=\d+]` | Index for duplicate elements [src/tools/browser/browser.ts:183]() |

---

## Element Interaction via Act Action

The `act` action provides interaction primitives (click, type, press, scroll, hover, wait) for manipulating page elements [src/tools/browser/browser.ts:71]().

### Ref Resolution Strategy

The `resolveRefToLocator()` function converts refs back to Playwright locators using the stored metadata from the last snapshot [src/tools/browser/browser.ts:195-218]().

**Resolution Algorithm:**
1. Look up ref in `currentRefs` map [src/tools/browser/browser.ts:196]().
2. If found, use stored metadata (role, name, nth) to call `page.getByRole()` [src/tools/browser/browser.ts:200-209]().
3. If not found, it falls back to a generic `page.locator()` call [src/tools/browser/browser.ts:217]().

### Interaction Primitives

| Kind | Parameters | Behavior | Post-Action Wait |
|------|-----------|----------|------------------|
| `click` | `ref` | Click element via locator | `networkidle` |
| `type` | `ref`, `text` | Fill input with text | None |
| `press` | `key` | Press keyboard key (e.g. "Enter") | `networkidle` |
| `hover` | `ref` | Hover over element | None |
| `scroll` | `direction` | Scroll page up/down | 500ms timeout |
| `wait` | `timeMs` | Sleep for specified duration | N/A |

**Sources:** [src/tools/browser/browser.ts:71](), [src/tools/browser/browser.ts:102-112]()

---

## Navigation and Reading

### Navigate Action
Loads a URL in the current tab. It waits for `networkidle` to ensure dynamic content has loaded [src/tools/browser/browser.ts:68](). The tool instructions emphasize that `navigate` returns only URL and title, requiring a subsequent `snapshot` call to see content [src/tools/browser/browser.ts:49-51]().

### Read Action
Extracts full text content from the page. This is used after the agent has navigated to the specific page containing the desired information [src/tools/browser/browser.ts:72]().

### Use Cases in Financial Research
The browser tool is critical for workflows like the DCF Valuation Skill when financial data is not available via structured APIs and requires navigating investor relations pages or interactive charts [src/skills/dcf/SKILL.md:23-61]().

**Sources:** [src/tools/browser/browser.ts:47-72](), [src/skills/dcf/SKILL.md:23-61]()

---

# Page: Skills System Overview

# Skills System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skills/index.ts](src/skills/index.ts)
- [src/skills/loader.ts](src/skills/loader.ts)
- [src/skills/registry.ts](src/skills/registry.ts)
- [src/skills/types.ts](src/skills/types.ts)
- [src/tools/skill.ts](src/tools/skill.ts)

</details>



## Purpose and Scope

This document explains the Skills System, which provides high-level, multi-step workflow capabilities to Dexter's agent. Skills orchestrate multiple tools and domain knowledge to solve complex tasks like DCF valuation analysis or X/Twitter research. 

Unlike atomic tools, skills are structured guides that instruct the agent on how to execute complex financial analyses using validated methodologies and checklists.

---

## Skills vs Tools: Conceptual Distinction

Skills differ from atomic tools in their scope and orchestration capabilities:

| Aspect | Atomic Tools | Skills |
|--------|-------------|--------|
| **Scope** | Single operation (e.g., fetch price data) | Multi-step workflow (e.g., complete DCF analysis) |
| **Orchestration** | Standalone, no coordination | Coordinates multiple tool calls in sequence |
| **Domain Knowledge** | Minimal, focused on data retrieval | Incorporates extensive domain expertise |
| **LLM Involvement** | Called directly by agent LLM | Guides agent through structured process |
| **Output** | Raw data structures | Formatted analysis with caveats |
| **Implementation** | TypeScript code | `SKILL.md` (Markdown + YAML) |

**Sources:** [src/skills/types.ts:1-31](), [src/tools/skill.ts:10-31]()

---

## Skill Architecture

The Skills System bridges Natural Language instructions with Code Entity execution by providing a `skill` tool that the LLM can invoke to load domain-specific procedures.

### System Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SkillMD["SKILL.md (Instructions & Frontmatter)"]
        WACC["sector-wacc.md (Reference Data)"]
    end
    
    subgraph "CodeEntitySpace"
        Registry["registry.ts:discoverSkills()"]
        Loader["loader.ts:parseSkillFile()"]
        STool["skill.ts:skillTool"]
        Types["types.ts:interface Skill"]
    end

    STool -- "invokes" --> Registry
    Registry -- "utilizes" --> Loader
    Loader -- "parses" --> SkillMD
    Loader -- "returns" --> Types
    SkillMD -- "relative links" --> WACC
    STool -- "resolves links for" --> SkillMD
```

**Diagram: Entity Mapping - Connecting Markdown Skills to Code Registry**

**Sources:** [src/skills/registry.ts:62-78](), [src/skills/loader.ts:15-33](), [src/tools/skill.ts:37-74](), [src/skills/types.ts:27-31]()

### Data Flow Architecture

```mermaid
graph TD
    subgraph "DiscoveryPhase"
        Builtin["src/skills/ (builtin)"]
        Project[".dexter/skills/ (project)"]
        Disc["registry.ts:discoverSkills()"]
        MetaCache["skillMetadataCache (Map)"]
    end
    
    subgraph "ExecutionPhase"
        Agent["Agent Orchestrator"]
        LLM["LLM Provider"]
        SCall["skill.ts:skillTool.func()"]
        LoadFull["loader.ts:loadSkillFromPath()"]
    end

    Builtin --> Disc
    Project --> Disc
    Disc --> MetaCache
    
    Agent --> LLM
    LLM -- "Tool Call: skill({skill: 'dcf'})" --> SCall
    SCall -- "Lookup Metadata" --> MetaCache
    SCall -- "Trigger Load" --> LoadFull
    LoadFull -- "Read & Parse SKILL.md" --> SCall
    SCall -- "Return Instruction Body" --> LLM
```

**Diagram: Skill Discovery and Execution Data Flow**

**Sources:** [src/skills/registry.ts:15-21](), [src/skills/registry.ts:86-99](), [src/tools/skill.ts:44-73]()

---

## Skill Discovery and Registration

### Discovery Process

The system scans for skills in a specific order of precedence, allowing project-level skills to override built-in ones.

1.  **Built-in Skills**: Located in the package directory relative to the registry file [src/skills/registry.ts:16]().
2.  **Project Skills**: Located in the current working directory at `.dexter/skills/` [src/skills/registry.ts:17]().

The `discoverSkills()` function populates a `skillMetadataCache` to avoid repeated filesystem hits [src/skills/registry.ts:21-78]().

### Skill Definition Format (SKILL.md)

Skills are defined using `SKILL.md` files which must contain YAML frontmatter. The `parseSkillFile` function in `src/skills/loader.ts` validates these fields using the `gray-matter` library [src/skills/loader.ts:1-33]().

```markdown
---
name: dcf
description: Performs a Discounted Cash Flow valuation for a ticker.
---
# DCF Valuation Workflow
1. Gather historical FCF...
2. Calculate WACC using [sector-wacc.md](./sector-wacc.md)...
```

**Sources:** [src/skills/types.ts:12-30](), [src/skills/loader.ts:15-33]()

---

## The Skill Tool Implementation

The `skillTool` is a `DynamicStructuredTool` that acts as the bridge between the Agent and the Skill files [src/tools/skill.ts:37-74]().

### Key Functionalities:

1.  **Discovery**: It uses `getSkill(name)` to retrieve the specific skill definition, which includes both metadata and full instructions [src/tools/skill.ts:45](), [src/skills/registry.ts:86-99]().
2.  **Error Handling**: If a skill is not found, it returns a list of all available skills to the agent by calling `discoverSkills()` [src/tools/skill.ts:48-49]().
3.  **Path Resolution**: It automatically resolves relative Markdown links in the skill instructions to absolute paths using `path.resolve`. This allows the agent's `read_file` tool to correctly find auxiliary reference files (like `sector-wacc.md`) [src/tools/skill.ts:59-68]().
4.  **Context Injection**: It prepends any provided arguments (e.g., a ticker symbol) to the instructions so the agent knows what entity to apply the skill to [src/tools/skill.ts:55-57]().

**Sources:** [src/tools/skill.ts:37-74](), [src/skills/registry.ts:86-99]()

---

## System Prompt Integration

To make the agent aware of available skills, the system injects a "Skill Metadata Section" into the system prompt.

The `buildSkillMetadataSection()` function formats the discovered skills into a lightweight list [src/skills/registry.ts:107-117]():
- **name**: The unique identifier used by the agent to call the `skill` tool [src/skills/types.ts:14]().
- **description**: The guide used by the agent to decide *when* a skill is appropriate for the user's request [src/skills/types.ts:16]().

**Sources:** [src/skills/registry.ts:107-117](), [src/tools/skill.ts:10-31]()

---

## Summary of Key Classes and Functions

| Entity | File | Role |
|:---|:---|:---|
| `SkillMetadata` | `src/skills/types.ts` | Interface for lightweight skill info (name, desc, path, source) [src/skills/types.ts:12-21]() |
| `Skill` | `src/skills/types.ts` | Interface for full skill including the `instructions` body [src/skills/types.ts:27-30]() |
| `discoverSkills` | `src/skills/registry.ts` | Scans `SKILL_DIRECTORIES` and populates the `skillMetadataCache` [src/skills/registry.ts:62-78]() |
| `getSkill` | `src/skills/registry.ts` | Retrieves metadata from cache and triggers `loadSkillFromPath` [src/skills/registry.ts:86-99]() |
| `parseSkillFile` | `src/skills/loader.ts` | Uses `gray-matter` to separate YAML frontmatter from Markdown body [src/skills/loader.ts:15-33]() |
| `skillTool` | `src/tools/skill.ts` | The LangChain tool the agent invokes to "learn" a workflow [src/tools/skill.ts:37-74]() |

**Sources:** [src/skills/types.ts:1-31](), [src/skills/registry.ts:1-125](), [src/skills/loader.ts:1-74](), [src/tools/skill.ts:1-74]()

---

# Page: Built-in Skills

# Built-in Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skills/dcf/SKILL.md](src/skills/dcf/SKILL.md)
- [src/skills/dcf/sector-wacc.md](src/skills/dcf/sector-wacc.md)
- [src/skills/write-memo/SKILL.md](src/skills/write-memo/SKILL.md)
- [src/skills/write-memo/examples.md](src/skills/write-memo/examples.md)
- [src/skills/write-memo/memo-style.md](src/skills/write-memo/memo-style.md)
- [src/skills/write-memo/memo-template.html](src/skills/write-memo/memo-template.html)
- [src/skills/x-research/SKILL.md](src/skills/x-research/SKILL.md)
- [src/tools/browser/browser.ts](src/tools/browser/browser.ts)
- [src/tools/filesystem/read-file.ts](src/tools/filesystem/read-file.ts)
- [src/tools/search/index.ts](src/tools/search/index.ts)

</details>



Built-in skills are high-level, multi-step workflow orchestrators that guide the agent through complex financial research tasks. Unlike individual tools which perform single atomic actions, skills provide a structured "recipe" or checklist that the agent follows to achieve a sophisticated analytical goal.

Dexter currently features three primary built-in skills:
1.  **DCF Valuation**: A comprehensive fundamental analysis workflow to estimate intrinsic value.
2.  **Write Investment Memo**: A professional-grade synthesis workflow that produces a formatted HTML investment thesis.
3.  **X/Twitter Research**: A real-time sentiment analysis workflow using social media signals.

Sources: [src/skills/dcf/SKILL.md:1-4](), [src/skills/write-memo/SKILL.md:1-4](), [src/skills/x-research/SKILL.md:1-9]()

## 1. DCF Valuation Skill

The DCF (Discounted Cash Flow) Valuation Skill orchestrates financial data gathering, analysis, and valuation calculations. It triggers when users request fundamental valuation analysis using queries like "what is [company] worth?", "fair value of [ticker]", or "is [stock] undervalued?" [src/skills/dcf/SKILL.md:2-3]().

### Workflow Architecture

The skill follows an 8-step checklist defined in its markdown documentation [src/skills/dcf/SKILL.md:12-21](). The agent tracks progress by maintaining this checklist in its scratchpad.

```mermaid
flowchart TD
    Trigger["User Query: 'What is AAPL worth?'"]
    
    subgraph Step1["Step 1: Data Gathering [src/skills/dcf/SKILL.md:23-61]"]
        CF["Cash Flow History<br/>(5 years)"]
        Metrics["Financial Metrics<br/>Snapshot"]
        BS["Balance Sheet<br/>(latest)"]
        Price["Current Price"]
        Facts["Company Facts<br/>(sector)"]
    end
    
    subgraph Step2["Step 2: Growth Rate [src/skills/dcf/SKILL.md:62-71]"]
        CAGR["Calculate 5-Year<br/>FCF CAGR"]
        CrossVal["Cross-Validate with<br/>revenue_growth"]
        Cap["Apply 15% Cap"]
    end
    
    subgraph Step3["Step 3: WACC Estimation [src/skills/dcf/SKILL.md:72-86]"]
        SectorLookup["Lookup Sector WACC<br/>from sector-wacc.md"]
        DebtWeight["Calculate Weights<br/>from debt_to_equity"]
        Adjust["Apply Adjustment<br/>Factors"]
    end
    
    subgraph Step4["Step 4: Cash Flow Projection [src/skills/dcf/SKILL.md:87-92]"]
        Y1to5["Years 1-5 FCF<br/>(with 5% decay)"]
        Terminal["Terminal Value<br/>(Gordon Growth 2.5%)"]
    end
    
    subgraph Step5["Step 5: Present Value [src/skills/dcf/SKILL.md:93-96]"]
        Discount["Discount FCFs<br/>at WACC"]
        NetDebt["Subtract Net Debt"]
        PerShare["Divide by<br/>outstanding_shares"]
    end
    
    subgraph Step6["Step 6: Sensitivity [src/skills/dcf/SKILL.md:97-99]"]
        Matrix["3x3 Matrix:<br/>WACC ±1%<br/>Terminal 2.0-3.0%"]
    end
    
    subgraph Step7["Step 7: Validation [src/skills/dcf/SKILL.md:101-115]"]
        EVCheck["EV within 30%<br/>of enterprise_value?"]
        TVRatio["Terminal Value<br/>50-80% of EV?"]
        FCFCheck["FCF per share<br/>× 15-25 sanity check"]
    end
    
    subgraph Step8["Step 8: Output [src/skills/dcf/SKILL.md:116-124]"]
        Summary["Valuation Summary"]
        InputTable["Key Inputs Table"]
        FCFTable["Projected FCF Table"]
        SensTable["Sensitivity Matrix"]
        Caveats["Caveats + Risks"]
    end
    
    Trigger --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Step8
```

Sources: [src/skills/dcf/SKILL.md:8-124]()

### WACC Estimation Logic
The skill uses `sector-wacc.md` to determine the appropriate discount rate. It maps the `sector` returned by `get_financials` to a base range and applies adjustment factors for risk [src/skills/dcf/sector-wacc.md:11-38]().

| Factor | Condition | Impact |
| :--- | :--- | :--- |
| High Debt | D/E > 1.5 | +1-2% |
| Small Cap | < $2B Market Cap | +1-2% |
| Moat | Market leader | -0.5-1% |
| Recurring Rev | SaaS/Subscription | -0.5-1% |

Sources: [src/skills/dcf/sector-wacc.md:1-38](), [src/skills/dcf/SKILL.md:72-86]()

## 2. Write Investment Memo Skill

The Investment Memo skill produces a buyside-quality professional memo as a self-contained HTML file [src/skills/write-memo/SKILL.md:8](). It is designed to be opinionated and falsifiable, leading with a "variant view" [src/skills/write-memo/SKILL.md:33]().

### Workflow and Implementation
The agent follows a rigorous drafting process that includes building three discrete scenarios (Bear, Base, Bull) with specific driver-based assumptions [src/skills/write-memo/SKILL.md:72-82]().

1.  **Frame the Trade**: Establish ticker, direction, horizon, and variant view [src/skills/write-memo/SKILL.md:25-36]().
2.  **Data Gathering**: Parallel calls to `get_financials`, `get_market_data`, and `read_filings` [src/skills/write-memo/SKILL.md:37-71]().
3.  **Scenario Construction**: Calculate probability-weighted returns and check for asymmetry (target > 2x) [src/skills/write-memo/SKILL.md:84-89]().
4.  **Drafting**: Use `memo-template.html` and follow the `memo-style.md` guide to ensure professional tone [src/skills/write-memo/SKILL.md:94-132](). The agent is specifically instructed to avoid "AI-generated tells" like "delve", "robust", or "tricolons" [src/skills/write-memo/memo-style.md:12-32]().
5.  **Output**: Render the final HTML to `.dexter/memos/` [src/skills/write-memo/SKILL.md:13-23]().

Sources: [src/skills/write-memo/SKILL.md:14-23](), [src/skills/write-memo/memo-style.md:1-88](), [src/skills/write-memo/memo-template.html:1-284](), [src/skills/write-memo/examples.md:1-120]()

## 3. X Research Skill

The X (Twitter) Research skill provides agentic sentiment analysis. It decomposes research questions into targeted searches, iterates to find signal, and synthesizes a sourced sentiment briefing [src/skills/x-research/SKILL.md:11-15]().

### Research Loop Implementation

The skill implements a recursive loop of searching and refining until a clear sentiment signal is established.

```mermaid
sequenceDiagram
    participant A as "Agent (agent.ts)"
    participant X as "xSearchTool (x-search.ts)"
    participant S as "Scratchpad (scratchpad.ts)"

    Note over A: 1. Decompose into 3-5 Queries
    A->>X: "search(query: '$TICKER (bullish OR catalyst)', sort: 'likes')"
    X-->>A: List of top tweets
    A->>S: Log high-signal tweets
    
    Note over A: 2. Check Key Accounts
    A->>X: "profile(username: 'analyst_handle')"
    X-->>A: Recent posts
    
    Note over A: 3. Follow Threads
    A->>X: "thread(tweet_id: '12345')"
    X-->>A: Full thread context
    
    Note over A: 4. Synthesize Briefing
    A->>A: Group by Theme (Bullish/Bearish)
    A->>A: Calculate Overall Sentiment
```

Sources: [src/skills/x-research/SKILL.md:17-50](), [src/tools/search/x-search.ts:33-33]()

### Noise Reduction Heuristics
To handle the high noise-to-signal ratio on social media, the skill instructs the agent to use specific operators and filters:
*   **Filters**: `-is:reply` to focus on original posts; `-airdrop -giveaway` for crypto topics [src/skills/x-research/SKILL.md:28]().
*   **Thresholds**: Uses `min_likes: 5` or higher to filter low-engagement noise [src/skills/x-research/SKILL.md:35]().
*   **Operators**: Uses `has:links` to surface tweets that provide external sources/evidence [src/skills/x-research/SKILL.md:27]().

Sources: [src/skills/x-research/SKILL.md:21-28](), [src/skills/x-research/SKILL.md:67-76]()

## 4. Skill Integration with Tools

Skills rely on underlying tools to interact with the external world. The following table maps skill requirements to the specific code entities that fulfill them.

| Skill Requirement | Code Entity (Tool Name) | Implementation File |
| :--- | :--- | :--- |
| Read Sector WACC Data | `read_file` | [src/tools/filesystem/read-file.ts:39-44]() |
| Gather Financial Metrics | `get_financials` | [src/skills/dcf/SKILL.md:25]() |
| Search Social Media | `x_search` | [src/skills/x-research/SKILL.md:32]() |
| Interactive Navigation | `browser` | [src/tools/browser/browser.ts:27-130]() |
| General Web Search | `web_search` | [src/tools/search/index.ts:5-27]() |

### Natural Language to Code Entity Mapping

The agent bridges the gap between the natural language instructions in `SKILL.md` and the actual tool execution via the `AgentToolExecutor`.

```mermaid
graph LR
    subgraph "Natural Language Space (SKILL.md)"
        Step1["'Call the get_financials tool'"]
        Step2["'Use the x_search tool'"]
        Step3["'Read sector-wacc.md'"]
    end

    subgraph "Code Entity Space"
        Agent["Agent class"]
        Executor["AgentToolExecutor"]
        Registry["ToolRegistry"]
        
        Tool1["get_financials tool"]
        Tool2["xSearchTool"]
        Tool3["readFileTool"]
    end

    Step1 -.-> Agent
    Step2 -.-> Agent
    Step3 -.-> Agent
    
    Agent --> Executor
    Executor --> Registry
    Registry --> Tool1
    Registry --> Tool2
    Registry --> Tool3
```

Sources: [src/skills/dcf/SKILL.md:25-61](), [src/skills/x-research/SKILL.md:32-32](), [src/tools/filesystem/read-file.ts:39-44](), [src/tools/browser/browser.ts:27-130](), [src/tools/search/x-search.ts:33-33]()

---

# Page: Memory Tools

# Memory Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory/flush.ts](src/memory/flush.ts)
- [src/memory/indexer.ts](src/memory/indexer.ts)
- [src/memory/search.ts](src/memory/search.ts)
- [src/memory/store.ts](src/memory/store.ts)
- [src/memory/types.ts](src/memory/types.ts)
- [src/tools/memory/index.ts](src/tools/memory/index.ts)
- [src/tools/memory/memory-get.ts](src/tools/memory/memory-get.ts)
- [src/tools/memory/memory-search.ts](src/tools/memory/memory-search.ts)
- [src/tools/memory/memory-update.ts](src/tools/memory/memory-update.ts)

</details>



The Memory Tools enable Dexter to maintain persistent, long-term context across multiple sessions. This system allows the agent to recall user preferences, financial goals, and past decisions using a hybrid retrieval mechanism that combines semantic vector search with precise keyword matching.

## Overview

The memory system is built around the `MemoryManager` [src/memory/index.ts:55-227](), which orchestrates the interaction between a local SQLite-based vector store, a file-based storage system, and an automated background indexing process. The primary interface for the agent consists of three tools: `memory_search` for retrieval, `memory_get` for precise reading, and `memory_update` for modification.

### Data Flow: Memory Search and Update

The following diagram illustrates how natural language queries from the agent are transformed into technical database operations.

**Memory System Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'What was my risk tolerance?'"]
        AgentAction["memory_search(query)"]
    end

    subgraph "Code Entity Space"
        Tool["memorySearchTool (src/tools/memory/memory-search.ts)"]
        Manager["MemoryManager (src/memory/index.ts)"]
        Search["hybridSearch (src/memory/search.ts)"]
        DB["MemoryDatabase (src/memory/database.ts)"]
        Store["MemoryStore (src/memory/store.ts)"]
    end

    UserQuery --> AgentAction
    AgentAction --> Tool
    Tool -->|get instance| Manager
    Manager -->|execute| Search
    Search -->|vector search| DB
    Search -->|FTS5 keyword search| DB
    DB -->|read chunks| Store
    Store -->|return text| Search
    Search -->|ranked results| Tool
```
Sources: [src/tools/memory/memory-search.ts:26-46](), [src/memory/index.ts:131-158](), [src/memory/search.ts:31-145](), [src/memory/store.ts:19-158]()

---

## The `memory_search` Tool

The `memory_search` tool provides semantic search over persistent memory (`MEMORY.md`), daily logs, and past conversation transcripts [src/tools/memory/memory-search.ts:6-20]().

### Implementation Details
- **Tool Definition**: Defined as a `DynamicStructuredTool` using Zod for schema validation [src/tools/memory/memory-search.ts:26-30]().
- **Hybrid Retrieval**: It invokes `MemoryManager.search()`, which performs a `hybridSearch` [src/memory/search.ts:31-44]().
- **Ranking Logic**:
    1. **Vector Search**: Uses cosine similarity on embeddings generated by the configured provider [src/memory/search.ts:49-50]().
    2. **Keyword Search**: Uses SQLite FTS5 for precise token matching [src/memory/search.ts:51]().
    3. **Temporal Decay**: Recent memories are boosted in score via `applyTemporalDecay`, while `MEMORY.md` is treated as evergreen [src/memory/search.ts:128-134]().
    4. **MMR (Maximal Marginal Relevance)**: Re-ranks results via `applyMMRToHybridResults` to ensure diversity and reduce redundancy [src/memory/search.ts:137-141]().

Sources: [src/tools/memory/memory-search.ts:1-46](), [src/memory/search.ts:31-145](), [src/memory/types.ts:5-13]()

---

## The `memory_get` Tool

The `memory_get` tool allows the agent to read specific memory file segments for precise citation-backed recall [src/tools/memory/memory-get.ts:26-30](). It is typically used after a `memory_search` has identified relevant files or lines.

- **Parameters**: Accepts a `path`, a 1-indexed `from` line offset, and the number of `lines` to read [src/tools/memory/memory-get.ts:20-24]().
- **Execution**: Calls `MemoryManager.get()`, which utilizes `MemoryStore.readLines()` to slice the file content [src/memory/store.ts:102-116]().

Sources: [src/tools/memory/memory-get.ts:1-41](), [src/memory/store.ts:102-116]()

---

## The `memory_update` Tool

The `memory_update` tool allows the agent to modify the persistent state. It supports three primary actions: `append`, `edit`, and `delete` [src/tools/memory/memory-update.ts:41-44]().

### File Aliases
The tool uses aliases to simplify agent interaction [src/tools/memory/memory-update.ts:31-33]():
- `long_term`: Resolves to `MEMORY.md` (durable facts and preferences) [src/tools/memory/memory-update.ts:121]().
- `daily`: Resolves to the current date's file (e.g., `YYYY-MM-DD.md`) [src/tools/memory/memory-update.ts:122]().

### Operation Logic
| Action | Requirement | Code Implementation |
| :--- | :--- | :--- |
| **append** | `content` | `MemoryManager.appendMemory()` [src/memory/index.ts:197-202]() |
| **edit** | `old_text`, `new_text` | `MemoryManager.editMemory()` [src/memory/index.ts:177-185]() |
| **delete** | `old_text` | `MemoryManager.deleteMemory()` [src/memory/index.ts:187-195]() |

Sources: [src/tools/memory/memory-update.ts:68-116](), [src/memory/index.ts:177-202]()

---

## Backend Components

### MemoryStore
The `MemoryStore` class manages physical file I/O within the `memory` directory [src/memory/store.ts:19-23]().
- **Path Resolution**: Ensures all operations stay within the designated memory directory [src/memory/store.ts:148-157]().
- **Session Context**: Loads `MEMORY.md` and the most recent daily logs to provide immediate context for the agent's prompt [src/memory/store.ts:118-146]().

### MemoryIndexer
The `MemoryIndexer` ensures the database stays in sync with the filesystem [src/memory/indexer.ts:11-28]().
- **File Watching**: Uses `node:fs` to watch the memory directory and `messages` directory for changes, triggering debounced syncs [src/memory/indexer.ts:38-68]().
- **Session Indexing**: If `indexSessions` is enabled, it parses `chat_history.json` and indexes past conversations as `sessions/chat_history.json` [src/memory/indexer.ts:168-205]().
- **Chunking**: Breaks files into overlapping segments based on token counts using `chunkMemoryText` [src/memory/indexer.ts:130-135]().

**Memory Indexing Pipeline**
```mermaid
graph LR
    subgraph "Storage"
        MD["MEMORY.md (src/memory/store.ts)"]
        Daily["YYYY-MM-DD.md (src/memory/store.ts)"]
        Chat["chat_history.json (src/memory/indexer.ts)"]
    end

    subgraph "Indexer (src/memory/indexer.ts)"
        Watch["FSWatcher (node:fs)"]
        Chunker["chunkMemoryText (src/memory/chunker.ts)"]
        Embedder["MemoryEmbeddingClient (src/memory/types.ts)"]
    end

    subgraph "Database (src/memory/database.ts)"
        SQL["SQLite chunks table"]
        FTS["FTS5 Virtual Table"]
    end

    MD & Daily & Chat --> Watch
    Watch --> Chunker
    Chunker --> Embedder
    Embedder --> SQL
    Chunker --> FTS
```
Sources: [src/memory/indexer.ts:38-68](), [src/memory/indexer.ts:130-149](), [src/memory/store.ts:22-36]()

---

## Automated Memory Flushing

To prevent important information from being lost during context window compaction, Dexter uses a "Memory Flush" mechanism [src/memory/flush.ts:7-25]().

When the session context exceeds a specific threshold (defined by `CONTEXT_THRESHOLD`), the system triggers `runMemoryFlush()` [src/memory/flush.ts:39-45](). This function:
1. Calls the LLM with a specialized prompt to summarize "durable facts" (financial goals, risk tolerance, life events) from the current conversation [src/memory/flush.ts:7-25]().
2. Appends the summary to the daily memory file via `MemoryManager.appendDailyMemory()` [src/memory/flush.ts:67]().
3. This update marks the memory as "dirty", triggering a re-index so the new facts are immediately searchable [src/memory/indexer.ts:30-32]().

Sources: [src/memory/flush.ts:7-69](), [src/memory/indexer.ts:30-32]()

---

# Page: Creating New Tools

# Creating New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/filesystem/edit-file.ts](src/tools/filesystem/edit-file.ts)
- [src/tools/filesystem/write-file.ts](src/tools/filesystem/write-file.ts)
- [src/tools/registry.ts](src/tools/registry.ts)

</details>



## Purpose and Scope

This document provides a comprehensive guide for developers to create and register new tools in Dexter. Tools are the primary mechanism through which the agent interacts with external APIs, services, and data sources. This page covers the technical requirements for tool implementation, schema definition using Zod, description formatting, and integration into the centralized tool registry.

For an architectural overview of the tool ecosystem, see [Tool System Architecture](). For a higher-level development guide, see [Adding New Tools]().

---

## Tool Structure and Requirements

### Core Components

Every tool in Dexter consists of three essential components that work together to enable agent interaction:

1.  **Implementation**: A class or object implementing the `StructuredToolInterface` [src/tools/registry.ts:1]() (usually via `DynamicStructuredTool` [src/tools/filesystem/write-file.ts:36]()).
2.  **Schema**: A Zod schema defining the input arguments the LLM must provide [src/tools/filesystem/write-file.ts:31-34]().
3.  **Metadata**: Entry in the registry including rich and compact descriptions for prompt injection [src/tools/registry.ts:27-38]().

**Tool Architecture Bridge**
The following diagram bridges the Natural Language requirements (how the LLM understands the tool) with the Code Entity Space (how the tool is implemented).

```mermaid
graph TB
    subgraph "Natural Language Space"
        ToolDesc["WRITE_FILE_DESCRIPTION<br/>src/tools/filesystem/write-file.ts"]
        CompactDesc["compactDescription<br/>src/tools/registry.ts"]
    end
    
    subgraph "Code Entity Space"
        ToolImpl["writeFileTool: DynamicStructuredTool<br/>src/tools/filesystem/write-file.ts"]
        Schema["writeFileSchema: z.object({...})<br/>src/tools/filesystem/write-file.ts"]
        Registry["getToolRegistry(model)<br/>src/tools/registry.ts"]
    end
    
    subgraph "Execution Flow"
        Agent["Agent Orchestrator<br/>src/agent/agent.ts"]
        ToolExecutor["AgentToolExecutor<br/>src/agent/executor.ts"]
    end
    
    ToolDesc --> Registry
    CompactDesc --> Registry
    ToolImpl --> Registry
    Schema --> ToolImpl
    Registry --> Agent
    Agent --> ToolExecutor
    ToolExecutor --> ToolImpl
```

**Sources:** [src/tools/registry.ts:27-38](), [src/tools/registry.ts:113-118](), [src/tools/filesystem/write-file.ts:8-58]()

### RegisteredTool Interface

Tools are registered using the `RegisteredTool` interface in `src/tools/registry.ts`. This interface bridges the functional tool with the metadata required for the Agent's system prompt.

| Property | Type | Description |
|----------|------|-------------|
| `name` | `string` | Unique identifier (must match the tool's name property). [src/tools/registry.ts:29]() |
| `tool` | `StructuredToolInterface` | The actual tool instance. [src/tools/registry.ts:31]() |
| `description` | `string` | Full markdown description for system prompt injection. [src/tools/registry.ts:33]() |
| `compactDescription` | `string` | 1-2 sentence summary for token-optimized prompts. [src/tools/registry.ts:35]() |
| `concurrencySafe` | `boolean` | Whether this tool can safely execute concurrently. [src/tools/registry.ts:37]() |

**Sources:** [src/tools/registry.ts:27-38]()

---

## Creating a Tool Implementation

### Using DynamicStructuredTool

Most tools in Dexter are created using `DynamicStructuredTool`. This requires a `name`, `description`, `schema` (Zod), and an asynchronous `func` (the implementation).

**Tool Logic Flow**
```mermaid
graph LR
    subgraph "Input Definition"
        Zod["writeFileSchema<br/>z.object({ path, content })"]
    end
    
    subgraph "Logic"
        Func["func(input)<br/>assertSandboxPath + fs.writeFile"]
    end
    
    subgraph "Output"
        Format["formatToolResult<br/>Standardized JSON"]
    end
    
    Zod --> Func
    Func --> Format
```

**Example: Filesystem Tool Creation**
Filesystem tools like `edit_file` demonstrate complex logic including fuzzy matching and diff generation before returning a result.

```typescript
// src/tools/filesystem/edit-file.ts
export const editFileTool = new DynamicStructuredTool({
  name: 'edit_file',
  description: '...',
  schema: editFileSchema,
  func: async (input) => {
    // 1. Validate path safety via assertSandboxPath
    // 2. Perform logic (fuzzy find, replace)
    // 3. Return formatted result
    return formatToolResult({ ... });
  },
});
```

**Sources:** [src/tools/filesystem/edit-file.ts:46-110](), [src/tools/filesystem/write-file.ts:36-58]()

---

## Creating Tool Descriptions

### The System Prompt Description

Rich descriptions are critical for guiding the LLM on tool selection. These are typically stored as exported constants and include sections for "When to Use", "When NOT to Use", and "Usage Notes".

*   **Example**: `EDIT_FILE_DESCRIPTION` provides specific guidance on surgical edits versus full file writes [src/tools/filesystem/edit-file.ts:17-38]().
*   **Example**: `WRITE_FILE_DESCRIPTION` explicitly mentions it creates parent directories automatically [src/tools/filesystem/write-file.ts:8-29]().

**Sources:** [src/tools/filesystem/edit-file.ts:17-38](), [src/tools/filesystem/write-file.ts:8-29]()

### Compact Descriptions

Compact descriptions are defined directly in the registry. They are used when the agent needs to minimize token usage while still knowing what tools are available.

*   **Example**: `edit_file` -> "Edit a file by replacing text. Requires user approval." [src/tools/registry.ts:123]()
*   **Example**: `write_file` -> "Create or overwrite a file. Requires user approval." [src/tools/registry.ts:116]()
*   **Example**: `read_file` -> "Read a local file by path. Returns file content as text." [src/tools/registry.ts:109]()

**Sources:** [src/tools/registry.ts:48-161]()

---

## Registering Tools in the Registry

### The Registration Flow

Tools are added to the `getToolRegistry(model)` function in `src/tools/registry.ts`.

```mermaid
graph TB
    subgraph "Registry Orchestration [src/tools/registry.ts]"
        GetReg["getToolRegistry(model)"]
        ToolsArr["tools: RegisteredTool[]"]
        
        subgraph "Registration Logic"
            Static["Static Tools<br/>(financials, filesystem, memory)"]
            Cond["Conditional Tools<br/>(web_search providers)"]
            Skills["Skill Discovery<br/>(discoverSkills)"]
        end
    end
    
    GetReg --> ToolsArr
    ToolsArr --> Static
    Static --> Cond
    Cond --> Skills
```

**Sources:** [src/tools/registry.ts:47-165]()

### Concurrency Safety

When registering a tool, the `concurrencySafe` flag must be set.
*   **Safe**: Read-only tools or tools with isolated side effects (e.g., `read_file` [src/tools/registry.ts:110](), `get_financials` [src/tools/registry.ts:54]()).
*   **Unsafe**: Tools that modify state or require sequential user interaction (e.g., `write_file` [src/tools/registry.ts:117](), `edit_file` [src/tools/registry.ts:124](), `ask_user_question` [src/tools/registry.ts:89]()).

**Sources:** [src/tools/registry.ts:48-161]()

---

## Meta-Tools and LLM Routing

Some tools act as "routers." They do not perform a single API call but instead use an LLM internally to decide which specific sub-tools or API endpoints to invoke.

1.  **Factory Function**: These tools are created via factory functions (e.g., `createGetFinancials(model)`) because they require a reference to an LLM to perform internal routing [src/tools/registry.ts:51]().
2.  **Abstraction**: The agent only sees one tool (`get_financials`), simplifying the system prompt, while the internal implementation handles the complexity of mapping natural language to specific financial data endpoints [src/tools/registry.ts:49-55]().

**Sources:** [src/tools/registry.ts:2](), [src/tools/registry.ts:47-70]()

---

## Complete Tool Creation Workflow

1.  **Define Logic**: Create the core functionality (e.g., an API wrapper or filesystem operation) in a new directory under `src/tools/`.
2.  **Implement Tool**: Use `DynamicStructuredTool` to define the name, schema, and `func` [src/tools/filesystem/write-file.ts:36-58]().
3.  **Write Descriptions**: 
    *   Create a full markdown description constant (e.g., `WRITE_FILE_DESCRIPTION`) [src/tools/filesystem/write-file.ts:8-29]().
    *   Craft a 1-sentence compact description for the registry [src/tools/registry.ts:116]().
4.  **Export**: Export the tool and its description from its module [src/tools/filesystem/write-file.ts:8-36]().
5.  **Register**: Add an entry to the `tools` array in `src/tools/registry.ts` [src/tools/registry.ts:48-161]().
6.  **Verify Concurrency**: Determine if the tool can run in parallel with others and set `concurrencySafe` accordingly [src/tools/registry.ts:37]().

**Sources:** [src/tools/registry.ts:1-161](), [src/tools/filesystem/write-file.ts:1-58]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/components/chat-log.ts](src/components/chat-log.ts)
- [src/components/custom-editor.ts](src/components/custom-editor.ts)
- [src/controllers/input-history.ts](src/controllers/input-history.ts)
- [src/index.tsx](src/index.tsx)
- [src/theme.ts](src/theme.ts)

</details>



The User Interface subsystem provides Dexter's terminal-based user experience through a rich set of interactive components built on the `@mariozechner/pi-tui` framework. This system renders real-time agent events, handles user input, and provides visual feedback during agent execution.

This page covers the terminal UI (TUI) component architecture, theming system, and how agent events are rendered visually. For information about the CLI application entry point and execution flow, see [CLI Application](#4.6). For details about the agent's event streaming mechanism, see [Event System & Observability](#3.10).

## Component Architecture

Dexter's UI is built using a modular component system where each component handles a specific aspect of the user interface. Components are rendered using the `pi-tui` library, which provides terminal UI primitives. The `runCli` function initializes the `TUI` and coordinates high-level state through various controllers.

```mermaid
graph TB
    subgraph "Entry & Control"
        RunCli["runCli()<br/>src/cli.ts"]
        AgentRunner["AgentRunnerController<br/>src/controllers/index.ts"]
        InputHistory["InputHistoryController<br/>src/controllers/input-history.ts"]
    end
    
    subgraph "Display Components"
        ChatLog["ChatLogComponent<br/>src/components/chat-log.ts"]
        ToolEvent["ToolEventComponent<br/>src/components/tool-event.ts"]
        AnswerBox["AnswerBoxComponent<br/>src/components/answer-box.ts"]
        WorkingIndicator["WorkingIndicatorComponent<br/>src/components/working-indicator.ts"]
        BrowserSession["BrowserSessionComponent<br/>src/components/chat-log.ts"]
    end
    
    subgraph "Interactive Components"
        CustomEditor["CustomEditor<br/>src/components/custom-editor.ts"]
        HintBar["HintBarComponent<br/>src/components/hint-bar.ts"]
        Selectors["Select List Factories<br/>src/components/index.ts"]
    end
    
    RunCli --> AgentRunner
    RunCli --> ChatLog
    RunCli --> CustomEditor
    
    ChatLog --> ToolEvent
    ChatLog --> AnswerBox
    ChatLog --> BrowserSession
    
    CustomEditor --> HintBar
    RunCli --> Selectors
```

**Sources:** [src/cli.ts:185-212](), [src/components/chat-log.ts:137-149](), [src/components/custom-editor.ts:3-10](), [src/controllers/input-history.ts:5-13]()

### Component Categories

Components are organized into three primary categories:

| Category | Components | Purpose |
|----------|-----------|---------|
| **Display Components** | `ChatLogComponent`, `ToolEventComponent`, `AnswerBoxComponent`, `WorkingIndicatorComponent` | Render agent events, tool executions, and final answers in real-time. |
| **Interactive Components** | `CustomEditor`, `ApprovalPromptComponent`, `ApiKeyInputComponent`, `HintBarComponent` | Handle multi-line text input, slash commands, and tool approval decisions. |
| **Controller Layer** | `AgentRunnerController`, `InputHistoryController`, `ModelSelectionController` | Manage the state transition between the UI and the underlying Agent logic. |

**Sources:** [src/cli.ts:18-38](), [src/components/chat-log.ts:137-145](), [src/controllers/input-history.ts:5-13]()

## Theme System

Dexter uses a centralized theming system defined in `src/theme.ts` that provides consistent colors and styling. It utilizes the `chalk` library for terminal colors and defines specialized themes for markdown, selection lists, and the text editor.

### Core Theme Properties

The `theme` object provides styling functions mapped to a specific hex palette.

| Function | Hex Color | Usage |
|----------|-----------|-------|
| `theme.primary` | `#258bff` | Headings, titles, and primary emphasis. |
| `theme.success` | `#00cc00` | Active tool indicators (pulsing circle) and success states. |
| `theme.error` | `#ff3333` | Error messages and failed tool calls. |
| `theme.warning` | `#ffcc00` | Denied permissions and limit warnings. |
| `theme.muted` | `#a6a6a6` | Secondary text, tool arguments, and durations. |
| `theme.queryBg` | `#3D3D3D` | Background highlight for user queries. |

**Sources:** [src/theme.ts:4-37](), [src/components/chat-log.ts:86-125]()

For details on extending or modifying styles, see [Theming & Styling](#6.5).

## Event Rendering Flow

As the `Agent` runs, it emits events like `tool_start` or `thinking`. The `AgentRunnerController` captures these, and the `runCli` loop renders them incrementally into the `ChatLogComponent` to avoid full-screen flickers. Specialized tools like the `browser` trigger dedicated UI handlers like `BrowserSessionComponent`.

```mermaid
sequenceDiagram
    participant A as "Agent (src/agent/index.ts)"
    participant ARC as "AgentRunnerController"
    participant CLI as "runCli (src/cli.ts)"
    participant CLC as "ChatLogComponent"
    participant BSC as "BrowserSessionComponent"

    A->>ARC: Emit ToolStartEvent (tool='browser')
    ARC->>CLI: Trigger onChange callback
    CLI->>CLC: startTool(id, 'browser', args)
    CLC->>BSC: setStep(args)
    Note over BSC: Renders "⏺ Browser" header
    
    A->>ARC: Emit ToolEndEvent
    ARC->>CLI: Trigger onChange callback
    CLI->>CLI: renderEvent() with completed status
    CLI->>CLC: startTool(...)
    CLC->>BSC: setComplete(summary, duration)
```

**Sources:** [src/cli.ts:116-183](), [src/components/chat-log.ts:64-135](), [src/components/chat-log.ts:179-214]()

### Event-to-Component Mapping

| Agent Event | UI Action | Component |
|-------------|-----------|-----------|
| `thinking` | Adds truncated text message to log | `ChatLogComponent` |
| `tool_start` | Creates tool entry with pulsing indicator | `ToolEventComponent` or `BrowserSessionComponent` |
| `tool_approval` | Displays approval status (Approved/Denied) | `ToolEventComponent` |
| `context_cleared` | Adds system notification for token management | `ChatLogComponent` |
| `microcompact` | Renders token savings from micro-compaction | `ChatLogComponent` |
| `done` | Renders the final markdown answer | `AnswerBoxComponent` |

**Sources:** [src/cli.ts:123-183](), [src/components/chat-log.ts:171-182](), [src/components/chat-log.ts:5-8]()

## Sub-Pages

For more detailed technical information on specific UI areas, refer to the following child pages:

### [CLI Components Overview](#6.1)
Deep dive into the `pi-tui` integration, the `runCli` loop, and the architecture of high-level controllers like `AgentRunnerController`.

### [Event Display System](#6.2)
Detailed breakdown of how real-time events (thinking, tool calls, and progress) are rendered and summarized in the terminal using `summarizeToolResult`.

### [Model Selection UI](#6.3)
Documentation of the interactive provider and model selection screens, including API key validation and confirmation flows via `createModelSelector`.

### [Answer Display & Formatting](#6.4)
How the agent's final response is transformed from raw markdown into a formatted terminal view using the `markdownTheme`.

### [Theming & Styling](#6.5)
The complete color palette, utility functions in `src/theme.ts`, and the specific themes for markdown, editors, and selection lists.

---

# Page: CLI Components Overview

# CLI Components Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli.ts](src/cli.ts)
- [src/components/chat-log.ts](src/components/chat-log.ts)
- [src/components/custom-editor.ts](src/components/custom-editor.ts)
- [src/components/index.ts](src/components/index.ts)
- [src/components/select-list.ts](src/components/select-list.ts)
- [src/controllers/input-history.ts](src/controllers/input-history.ts)
- [src/controllers/search-selection.ts](src/controllers/search-selection.ts)
- [src/index.tsx](src/index.tsx)
- [src/theme.ts](src/theme.ts)
- [src/tools/search/langsearch.ts](src/tools/search/langsearch.ts)

</details>



## Purpose and Scope

This page provides a technical overview of Dexter's terminal user interface (TUI) architecture. The system is built using **pi-tui**, a synchronous component-based TUI library for Node.js. This architecture emphasizes low latency, manual render control, and a strict controller-component separation.

Key areas covered include:
- The component hierarchy and rendering loop.
- State management via Controllers (`AgentRunnerController`, `ModelSelectionController`, `InputHistoryController`, `SearchSelectionController`).
- Theming and styling utilities.
- Integration with the Agent event system and specialized tool rendering.

---

## TUI Architecture Overview

Dexter uses a custom TUI framework centered around a `TUI` instance and a `ProcessTerminal` [src/cli.ts:186](). Components are organized in a tree structure using `Container` and `Text` primitives provided by the `@mariozechner/pi-tui` library.

**Rendering Architecture**

```mermaid
graph TB
    subgraph "Controller Layer"
        ARC["AgentRunnerController"]
        MSC["ModelSelectionController"]
        IHC["InputHistoryController"]
        SSC["SearchSelectionController"]
    end
    
    subgraph "UI Component Tree"
        Root["Container (Root)"]
        ChatLog["ChatLogComponent"]
        Editor["CustomEditor"]
        HintBar["HintBarComponent"]
    end
    
    subgraph "TUI Core"
        PITUI["TUI"]
        ProcTerm["ProcessTerminal"]
    end
    
    ARC -- "onChange" --> PITUI
    MSC -- "onChange" --> PITUI
    IHC -- "onChange" --> PITUI
    SSC -- "onChange" --> PITUI
    
    PITUI -- "requestRender()" --> Root
    Root --> ChatLog
    Root --> Editor
    Root --> HintBar
    
    PITUI --> ProcTerm
    ProcTerm -- "stdout" --> Terminal["User Terminal"]
```

**Key Implementation Details:**
- **Manual Rendering**: The TUI does not automatically re-render on state changes. Controllers invoke `tui.requestRender()` via an `onChange` callback [src/cli.ts:189, 195, 206, 208]().
- **Event Loop**: User input is captured by the `ProcessTerminal` and passed to the active `CustomEditor` or selection components [src/cli.ts:186]().
- **Incremental History**: To optimize performance, the CLI tracks `lastRenderedEventCount` and `lastRenderedQueryId` to only append new events to the `ChatLogComponent` rather than rebuilding the entire log on every update [src/cli.ts:214-220]().

**Sources:** [src/cli.ts:186-220](), [src/controllers/input-history.ts:5-12]()

---

## Component Hierarchy

The UI is built from modular components defined in `src/components/`.

**Component Data Flow**

```mermaid
graph TD
    subgraph "Layout Containers"
        Main["runCli (Root)"]
        ChatLog["ChatLogComponent"]
    end

    subgraph "Interactive Components"
        Editor["CustomEditor"]
        Selector["VimSelectList (Model/Provider)"]
        Approval["ApprovalPromptComponent"]
        APIKey["ApiKeyInputComponent"]
    end

    subgraph "Display Components"
        ToolEv["ToolEventComponent"]
        AnsBox["AnswerBoxComponent"]
        Hint["HintBarComponent"]
        WorkInd["WorkingIndicatorComponent"]
        Browser["BrowserSessionComponent"]
        Subagent["SubagentGroupComponent"]
    end

    Main --> ChatLog
    Main --> Editor
    Main --> Hint
    Main --> WorkInd
    
    ChatLog --> ToolEv
    ChatLog --> AnsBox
    ChatLog --> Browser
    ChatLog --> Subagent
    
    Main -. "Overlay" .-> Selector
    Main -. "Overlay" .-> Approval
    Main -. "Overlay" .-> APIKey
```

| Component | Responsibility | File Reference |
| :--- | :--- | :--- |
| `ChatLogComponent` | Manages the scrollback of queries, tool calls, and answers. | [src/components/chat-log.ts:137]() |
| `ToolEventComponent` | Renders a single tool execution with status (active/done/error). | [src/components/tool-event.ts:16]() |
| `BrowserSessionComponent` | Specialized display for browser automation steps (open, navigate, read). | [src/components/chat-log.ts:64]() |
| `CustomEditor` | Multi-line text input with history truncation and slash command support. | [src/components/custom-editor.ts:3]() |
| `ApprovalPromptComponent` | Modal-like UI for requesting tool execution permissions. | [src/components/approval-prompt.ts:2]() |
| `SubagentGroupComponent` | Groups events related to spawned subagents. | [src/components/subagent-group.ts:7]() |
| `VimSelectList` | Extended `SelectList` with 'j' and 'k' navigation support. | [src/components/select-list.ts:6]() |
| `ApiKeyInputComponent` | Masked input field for entering API keys. | [src/components/select-list.ts:120]() |

**Sources:** [src/cli.ts:25-38](), [src/components/chat-log.ts:1-149](), [src/components/select-list.ts:6-18](), [src/components/custom-editor.ts:19-30]()

---

## State Management (Controllers)

State logic is decoupled from UI components using Controller classes.

### AgentRunnerController
Manages the lifecycle of an `Agent` run, including event streaming and tool approvals. It bridges the agent's internal events to the TUI render loop [src/cli.ts:198]().

### ModelSelectionController
Manages the active LLM provider and model configuration. It triggers a re-render and updates the `AgentRunnerController` whenever the user switches models [src/cli.ts:199-207]().

### InputHistoryController
Handles the persistence and retrieval of previous user queries using `LongTermChatHistory`. It implements truncation for history previews to keep the UI clean [src/controllers/input-history.ts:5-34]().

### SearchSelectionController
Manages the preferred web search provider (Exa, Perplexity, Tavily, LangSearch) and handles the flow for missing API keys, including confirmation and input states [src/controllers/search-selection.ts:23-57]().

**Sources:** [src/cli.ts:189-212](), [src/controllers/search-selection.ts:9-17](), [src/controllers/input-history.ts:25-34]()

---

## Event Display System

The `ChatLogComponent` acts as the primary visual sink for agent events. The `renderEvent` function in `src/cli.ts` maps `AgentEvent` types to specific UI actions.

| Event Type | UI Action | Component / Method |
| :--- | :--- | :--- |
| `thinking` | Appends a text snippet to the log. | `ChatLogComponent.addChild(Text)` [src/cli.ts:123-130]() |
| `tool_start` | Creates a tool entry with a spinner. | `ChatLogComponent.startTool()` [src/cli.ts:133-156]() |
| `tool_approval` | Shows approval status (Approved/Denied). | `ToolEventComponent.setApproval()` [src/cli.ts:158-161]() |
| `context_cleared` | Logs context window reduction events. | `ChatLogComponent.addContextCleared()` [src/cli.ts:171-173]() |
| `microcompact` | Logs token savings from microcompaction. | `ChatLogComponent.addMicrocompact()` [src/cli.ts:174-176]() |
| `compaction` | Logs full context compaction results. | `ChatLogComponent.addCompaction()` [src/cli.ts:180-182]() |

### Tool Summarization
To keep the UI clean, tool results are summarized via `summarizeToolResult`. For example, `get_financials` or `stock_screener` results are condensed to "Called X data sources" instead of printing raw JSON [src/cli.ts:62-89]().

### Specialized Tool Rendering: Browser
The `BrowserSessionComponent` handles the `browser` tool specifically, formatting actions like `open`, `navigate`, `snapshot`, or `read` into user-friendly messages [src/components/chat-log.ts:33-52, 76-81]().

**Sources:** [src/cli.ts:62-89](), [src/cli.ts:116-183](), [src/components/chat-log.ts:33-135]()

---

## Theming and Styling

The system uses a centralized theme based on `chalk` for ANSI styling.

### Palette and Themes
The `theme` object in `src/theme.ts` provides helper functions for standard colors (primary, success, error, muted).
- **Primary Colors**: Used for headers and important UI elements [src/theme.ts:23-24]().
- **Status Colors**: `theme.error` for failures and `theme.warning` for permissions or limits [src/theme.ts:26-27]().
- **Markdown Theme**: A specialized `MarkdownTheme` for rendering agent answers with bolding, links, and code blocks [src/theme.ts:39-54]().

### Component Styling
- **UserQueryComponent**: Renders user input with a specific background color (`queryBg`) and prefix to separate it from agent output [src/components/user-query.ts:15-17]().
- **SelectList**: Uses `selectListTheme` to style selected items, descriptions, and scroll information [src/theme.ts:56-62]().

**Sources:** [src/theme.ts:1-67](), [src/components/user-query.ts:1-18]()

---

## Interactive Input and Selection

Dexter uses specialized components for user interaction beyond text input.

### VimSelectList
A custom implementation of `SelectList` that adds support for Vim-style `j` and `k` navigation keys, mapping them to arrow up/down sequences [src/components/select-list.ts:6-18]().

### Selection Factories
Factory functions create pre-configured selectors for different application flows:
- `createProviderSelector`: Lists AI providers (OpenAI, Anthropic, etc.) [src/components/select-list.ts:43-55]().
- `createSearchProviderSelector`: Lists search providers (Exa, Perplexity, etc.) [src/components/select-list.ts:57-76]().
- `createApprovalSelector`: Provides choices for tool execution approval [src/components/select-list.ts:97-107]().

### Custom Editor Features
The `CustomEditor` class extends the base `Editor` to handle:
- **Slash Commands**: Detects text starting with `/` and emits events for command suggestions [src/components/custom-editor.ts:82-90]().
- **History Restoration**: Restores full text from truncated history entries when selected [src/components/custom-editor.ts:36-39]().

**Sources:** [src/components/select-list.ts:43-118](), [src/components/custom-editor.ts:3-91]()

---

# Page: Event Display System

# Event Display System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/subagent-group.ts](src/components/subagent-group.ts)
- [src/components/tool-event.ts](src/components/tool-event.ts)
- [src/components/working-indicator.ts](src/components/working-indicator.ts)
- [src/tools/subagent/progress.ts](src/tools/subagent/progress.ts)
- [src/types.ts](src/types.ts)
- [src/utils/format.ts](src/utils/format.ts)
- [src/utils/spinner.ts](src/utils/spinner.ts)

</details>



## Purpose and Scope

The Event Display System defines the real-time streaming architecture that allows Dexter's terminal UI to render agent execution as it happens. This system specifies the event types emitted by the agent during execution and how they are aggregated and displayed in the CLI.

This document covers:
- Event type definitions and their purposes.
- The aggregation pattern for combining lifecycle events into display units.
- Event flow from agent execution to terminal rendering.
- Component-level rendering of thinking, tool calls, and execution progress.
- Specialized subagent progress tracking via structured protocols.

For information about how these events are rendered visually in the terminal, see [Answer Display & Formatting](6.4). For details on the agent's execution flow that generates these events, see [Agent Execution Flow](3.2). For the overall CLI component architecture, see [CLI Components Overview](6.1).

---

## Event Type Hierarchy

The Event Display System defines a union type `AgentEvent` representing different stages and actions during agent execution.

**Event Type Taxonomy**

```mermaid
graph TB
    AgentEvent["AgentEvent<br/>(Union Type)"]
    
    subgraph "Lifecycle Events"
        ThinkingEvent["ThinkingEvent<br/>type: 'thinking'"]
        AnswerStartEvent["AnswerStartEvent<br/>type: 'answer_start'"]
        DoneEvent["DoneEvent<br/>type: 'done'"]
    end
    
    subgraph "Tool Execution Events"
        ToolStartEvent["ToolStartEvent<br/>type: 'tool_start'"]
        ToolProgressEvent["ToolProgressEvent<br/>type: 'tool_progress'"]
        ToolEndEvent["ToolEndEvent<br/>type: 'tool_end'"]
        ToolErrorEvent["ToolErrorEvent<br/>type: 'tool_error'"]
    end
    
    subgraph "Control Flow & Optimization"
        ToolApprovalEvent["ToolApprovalEvent<br/>type: 'tool_approval'"]
        ToolDeniedEvent["ToolDeniedEvent<br/>type: 'tool_denied'"]
        ContextClearedEvent["ContextClearedEvent<br/>type: 'context_cleared'"]
        MicrocompactEvent["MicrocompactEvent<br/>type: 'microcompact'"]
        CompactionEvent["CompactionEvent<br/>type: 'compaction'"]
    end
    
    AgentEvent --> ThinkingEvent
    AgentEvent --> AnswerStartEvent
    AgentEvent --> DoneEvent
    AgentEvent --> ToolStartEvent
    AgentEvent --> ToolProgressEvent
    AgentEvent --> ToolEndEvent
    AgentEvent --> ToolErrorEvent
    AgentEvent --> ToolApprovalEvent
    AgentEvent --> ToolDeniedEvent
    AgentEvent --> ContextClearedEvent
    AgentEvent --> MicrocompactEvent
    AgentEvent --> CompactionEvent
```

Sources: `AgentEvent` is consumed across the UI layer, defined in `src/agent/types.ts` (implied) and used in `src/types.ts:1-23]().

---

## Display Aggregation Pattern

The CLI tracks agent execution by aggregating related lifecycle events into a display unit. This is particularly critical for tool execution, where `tool_start`, `tool_progress`, and `tool_end`/`tool_error` events represent a single logical operation.

**Display Object Structure**

```mermaid
graph LR
    subgraph "Raw Events (src/agent/index.ts)"
        TSE["ToolStartEvent"]
        TPE["ToolProgressEvent"]
        TEE["ToolEndEvent"]
    end

    subgraph "Code Entity (src/types.ts)"
        HI["HistoryItem<br/>id: string<br/>events: DisplayEvent[]<br/>status: HistoryItemStatus<br/>activeToolId: string"]
    end
    
    TSE -->|Initial| HI
    TPE -->|Update DisplayEvent| HI
    TEE -->|Set status=complete| HI
```

The UI state is managed via the `HistoryItem` interface, which tracks the `activeToolId` to route progress updates to the correct UI component [src/types.ts:12-23]().

Sources: [src/types.ts:3-23]()

---

## Event Flow Architecture

The flow begins in the `Agent` class and is managed by the `AgentRunnerController`, which maintains the session state for the CLI.

**Event Flow: Code Entity Mapping**

```mermaid
sequenceDiagram
    participant Agent as "Agent (src/agent/index.ts)"
    participant Controller as "AgentRunnerController (src/controllers/index.ts)"
    participant ToolComp as "ToolEventComponent (src/components/tool-event.ts)"
    participant SubagentComp as "SubagentGroupComponent (src/components/subagent-group.ts)"
    participant Indicator as "WorkingIndicatorComponent (src/components/working-indicator.ts)"

    Agent->>Controller: yield AgentEvent (stream)
    Controller->>Indicator: setState(WorkingState)
    
    alt Standard Tool
        Controller->>ToolComp: setActive(progressMessage)
        Controller->>ToolComp: setComplete(summary, duration)
    else Subagent Tool
        Controller->>SubagentComp: addCall(args)
        Agent->>SubagentComp: progressMessage (Encoded Protocol)
        SubagentComp->>SubagentComp: decodeSubagentProgress()
    end
```

### 1. Working State Tracking
The `WorkingIndicatorComponent` tracks the agent's high-level state (`thinking`, `tool`, `approval`, or `question`) [src/components/working-indicator.ts:35-59](). It uses a `TurnStatsProvider` to display live metrics such as tokens per second and elapsed time [src/components/working-indicator.ts:99-117]().

### 2. Subagent Progress Protocol
For complex tasks involving delegated agents, a specialized protocol is used to ship structured data over the standard progress string channel.
- **Encoding**: The subagent handler uses `encodeSubagentProgress` to wrap tool counts and token estimates [src/tools/subagent/progress.ts:24-27]().
- **Decoding**: The `SubagentGroupComponent` uses `decodeSubagentProgress` to extract this data and update the tree-view UI [src/components/subagent-group.ts:155-165]().

Sources: [src/components/working-indicator.ts:35-59](), [src/components/subagent-group.ts:52-66](), [src/tools/subagent/progress.ts:1-39]()

---

## UI Component Details

### ToolEventComponent
Manages the visual lifecycle of a standard tool call. It uses a "pulsing circle" (⏺) to indicate activity [src/components/tool-event.ts:6-6]().

| Method | Visual Behavior | Code Pointer |
|--------|-----------------|--------------|
| `setActive` | Starts a blinking animation using the shared `subscribeSpinner` [src/components/tool-event.ts:102-109]() | [src/components/tool-event.ts:94-114]() |
| `setComplete`| Changes circle to primary color, shows summary and duration [src/components/tool-event.ts:118-125]() | [src/components/tool-event.ts:116-126]() |
| `setError` | Changes circle to error color, shows error text [src/components/tool-event.ts:131-134]() | [src/components/tool-event.ts:128-135]() |
| `setApproval`| Shows decision label (e.g., "Approved") with color logic [src/components/tool-event.ts:158-163]() | [src/components/tool-event.ts:156-164]() |

### SubagentGroupComponent
Groups delegated subagents under a single header. It renders a tree-like structure where each node shows:
- **Tool Use Count**: Number of tools invoked by the subagent [src/components/subagent-group.ts:117]().
- **Token Estimate**: Live token usage [src/components/subagent-group.ts:118]().
- **Activity**: A short rolled-up description of current work [src/components/subagent-group.ts:123]().

### WorkingIndicatorComponent
Provides real-time feedback at the bottom of the CLI.
- **Thinking Verbs**: Selects a random verb (e.g., "Analyzing", "Calculating") when entering a thinking state [src/components/working-indicator.ts:42-44]().
- **Token Chase**: Implements a "smooth chase" animation so token counts increment fluidly rather than jumping [src/components/working-indicator.ts:125-136]().
- **Stats Suffix**: Formats the duration and token count (e.g., `(12s · ↓ 1.2k tokens)`) [src/components/working-indicator.ts:116]().

### Spinner Integration
All animated UI elements (circles, spinners, progress bars) subscribe to a single global interval in `src/utils/spinner.ts` (default 50ms) to ensure synchronized rendering and minimize CPU usage [src/utils/spinner.ts:11-22]().

Sources: [src/components/tool-event.ts:77-180](), [src/components/subagent-group.ts:52-126](), [src/components/working-indicator.ts:16-137](), [src/utils/spinner.ts:1-59]()

---

# Page: Model Selection UI

# Model Selection UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/index.ts](src/components/index.ts)
- [src/components/select-list.ts](src/components/select-list.ts)
- [src/controllers/model-selection.ts](src/controllers/model-selection.ts)
- [src/controllers/search-selection.ts](src/controllers/search-selection.ts)
- [src/tools/search/langsearch.ts](src/tools/search/langsearch.ts)
- [src/utils/ollama.ts](src/utils/ollama.ts)

</details>



## Purpose and Scope

The Model Selection UI provides an interactive terminal-based interface for configuring the LLM provider, specific model, and web search provider used by Dexter. It handles multi-step flows for selecting providers (e.g., Anthropic, OpenAI, Ollama), choosing specific model IDs, and configuring API keys if they are missing from the environment.

The system is managed by two primary controllers:
1.  **`ModelSelectionController`**: Manages the LLM provider and model selection state machine.
2.  **`SearchSelectionController`**: Manages the preferred web search provider (e.g., Exa, Perplexity, Tavily, LangSearch).

---

## Component Architecture

The UI utilizes a controller-based architecture to manage transitions between different UI states and interactive components.

### ModelSelectionController
The `ModelSelectionController` [src/controllers/model-selection.ts:35]() is the central logic hub for LLM configuration. It maintains the current `AppState` [src/controllers/model-selection.ts:25]() and handles transitions between selection steps.

| State | Description |
|:---|:---|
| `idle` | No selection in progress. |
| `provider_select` | User is choosing a provider (e.g., OpenAI, Anthropic) [src/controllers/model-selection.ts:89](). |
| `model_select` | User is choosing from a list of known models for the provider [src/controllers/model-selection.ts:125](). |
| `model_input` | User is manually typing a model name (used for OpenRouter) [src/controllers/model-selection.ts:154](). |
| `api_key_confirm` | Prompting user to set a missing API key [src/controllers/model-selection.ts:175](). |
| `api_key_input` | Secure input for entering a new API key [src/controllers/model-selection.ts:198](). |

### SearchSelectionController
The `SearchSelectionController` [src/controllers/search-selection.ts:23]() manages the selection of the preferred web search tool. It follows a similar state machine logic for API key validation.

| State | Description |
|:---|:---|
| `provider_select` | User selects from Exa, Perplexity, Tavily, or LangSearch [src/controllers/search-selection.ts:63](). |
| `api_key_confirm` | Triggered if the selected search provider lacks a key [src/controllers/search-selection.ts:75](). |
| `api_key_input` | Input field for search provider API keys [src/controllers/search-selection.ts:93](). |

**Sources:** [src/controllers/model-selection.ts:16-54](), [src/controllers/search-selection.ts:9-57]()

---

## UI Components and Selection Logic

Dexter uses `pi-tui` based components to render the selection interface.

### VimSelectList
The `VimSelectList` [src/components/select-list.ts:6]() extends the standard `SelectList` to support Vim-style navigation (`j` for down, `k` for up) [src/components/select-list.ts:8-15]().

### Selector Factories
Several factory functions create the interactive lists used in the controllers:
*   **`createProviderSelector`**: Lists LLM providers from the `PROVIDERS` constant [src/components/select-list.ts:43-55]().
*   **`createModelSelector`**: Lists models for a provider; returns `EmptyModelSelector` if no models are found (e.g., Ollama not running) [src/components/select-list.ts:78-95]().
*   **`createSearchProviderSelector`**: Lists available web search providers (Exa, Perplexity, Tavily, LangSearch) [src/components/select-list.ts:57-76]().
*   **`ApiKeyInputComponent`**: A specialized component for entering API keys, supporting masking for security [src/components/select-list.ts:120-162]().

---

## Data Flow and State Transitions

### Selection Flow Diagram
This diagram maps the logical flow within the controllers to the underlying configuration and environment utilities.

```mermaid
graph TD
    subgraph "ModelSelectionController"
        IDLE["AppState: idle"]
        PS["provider_select"]
        MS["model_select"]
        MI["model_input"]
        AKC["api_key_confirm"]
        AKI["api_key_input"]
    end

    subgraph "Logic & Persistence"
        GMOD["getModelsForProvider()"]
        GOL["getOllamaModels()"]
        GOLC["getOllamaCloudModels()"]
        SAK["saveApiKeyForProvider()"]
        SET_S["setSetting()"]
    end

    IDLE -- "startSelection()" --> PS
    PS -- "handleProviderSelect()" --> MS
    PS -- "ollama" --> GOL
    PS -- "ollama-cloud" --> GOLC
    PS -- "openrouter" --> MI
    MS -- "handleModelSelect()" --> AKC
    MS -- "Key Exists" --> SET_S
    AKC -- "handleApiKeyConfirm(true)" --> AKI
    AKI -- "handleApiKeySubmit()" --> SAK
    SAK --> SET_S
    SET_S -- "completeModelSwitch()" --> IDLE
```
**Sources:** [src/controllers/model-selection.ts:80-229](), [src/utils/model.ts:7-11](), [src/utils/ollama.ts:18-57]()

### Code Entity Relationship
This diagram associates UI logic with specific code entities and storage mechanisms.

```mermaid
classDiagram
    class ModelSelectionController {
        +providerValue: string
        +modelValue: string
        +appStateValue: AppState
        +handleProviderSelect(id)
        +handleModelSelect(id)
        +completeModelSwitch(p, m)
    }
    class SearchSelectionController {
        +preferredProviderValue: SearchProviderId
        +handleProviderSelect(id)
        +handleApiKeySubmit(key)
    }
    class EnvUtils {
        +checkApiKeyExistsForProvider(p)
        +saveApiKeyForProvider(p, k)
        +saveApiKeyForSearchProvider(p, k)
    }
    class ConfigUtils {
        +getSetting(key)
        +setSetting(key, value)
    }
    class OllamaUtils {
        +getOllamaModels()
        +getOllamaCloudModels()
    }

    ModelSelectionController --|> ConfigUtils : Persists LLM Settings
    SearchSelectionController --|> ConfigUtils : Persists Search Preference
    ModelSelectionController --|> EnvUtils : Validates LLM Keys
    SearchSelectionController --|> EnvUtils : Validates Search Keys
    ModelSelectionController --|> OllamaUtils : Fetches Local/Cloud Models
```
**Sources:** [src/controllers/model-selection.ts:35-54](), [src/controllers/search-selection.ts:23-57](), [src/utils/ollama.ts:18-57]()

---

## Configuration Persistence

### Settings Management
The controllers interact with the configuration layer to read and write user preferences.

| Setting Key | Description | Controller Interaction |
|:---|:---|:---|
| `provider` | The active LLM service provider | `ModelSelectionController` [src/controllers/model-selection.ts:49](). |
| `modelId` | The specific model string | `ModelSelectionController` [src/controllers/model-selection.ts:50](). |
| `webSearchPreferredProvider` | Preferred search tool | `SearchSelectionController` [src/controllers/search-selection.ts:33](). |

### Implementation Details
*   **Ollama Integration**: When `ollama` is selected, the controller calls `getOllamaModels()` [src/utils/ollama.ts:18]() to dynamically fetch models from the local Ollama API (defaulting to `http://localhost:11434`) [src/utils/ollama.ts:19](). For `ollama-cloud`, it calls `getOllamaCloudModels()` [src/utils/ollama.ts:41]().
*   **Chat History Sync**: When a model is switched, the `InMemoryChatHistory` is updated via `this.chatHistory.setModel(newModelId)` [src/controllers/model-selection.ts:234]() to ensure context remains consistent with the new model's capabilities.
*   **Search Provider API Keys**: The `SearchSelectionController` handles API key persistence for search providers like LangSearch [src/tools/search/langsearch.ts:29]() via `saveApiKeyForSearchProvider` [src/controllers/search-selection.ts:107]().

**Sources:** [src/controllers/model-selection.ts:1-236](), [src/controllers/search-selection.ts:1-132](), [src/utils/ollama.ts:1-57](), [src/tools/search/langsearch.ts:28-53]()

---

# Page: Answer Display & Formatting

# Answer Display & Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/answer-box.ts](src/components/answer-box.ts)
- [src/utils/markdown-table.ts](src/utils/markdown-table.ts)

</details>



## Purpose

This document explains how Dexter displays agent-generated answers in the terminal, including the markdown formatting pipeline and the table transformation system. It covers the `AnswerBoxComponent` for real-time answer display and the utilities that transform markdown content into visually formatted terminal output using Unicode box-drawing tables.

For information about the broader CLI component structure, see [CLI Components Overview (6.1)](). For progress indicators and event visualization, see [Event Display System (6.2)]().

---

## Answer Rendering Architecture

The `AnswerBoxComponent` is responsible for displaying agent answers. It integrates with the `pi-tui` library to render markdown and uses a custom formatting pipeline to enhance visual presentation.

### AnswerBoxComponent Structure

The component is defined as a `Container` subclass [src/components/answer-box.ts:5](). It manages the accumulation and rendering of answer text.

| Property | Type | Purpose |
|------|------|---------|
| `body` | `Markdown` | The `pi-tui` Markdown component for rendering content [src/components/answer-box.ts:6]() |
| `value` | `string` | The raw, unformatted answer text [src/components/answer-box.ts:7]() |

**Diagram: Answer Display Flow**

```mermaid
sequenceDiagram
    participant CLI["CLI Application [src/app.ts]"]
    participant AnswerBox["AnswerBoxComponent [src/components/answer-box.ts]"]
    participant Formatter["formatResponse() [src/utils/markdown-table.ts]"]
    participant MarkdownComp["Markdown (pi-tui)"]
    
    CLI->>AnswerBox: "setText(chunk)"
    activate AnswerBox
    AnswerBox->>Formatter: "formatResponse(text) [src/components/answer-box.ts:19]"
    activate Formatter
    Formatter-->>AnswerBox: "rendered (box-drawing + ANSI)"
    deactivate Formatter
    
    AnswerBox->>AnswerBox: "Normalize & Prefix [src/components/answer-box.ts:21-22]"
    AnswerBox->>MarkdownComp: "this.body.setText()"
    deactivate AnswerBox
```

Sources: [src/components/answer-box.ts:5-24](), [src/utils/markdown-table.ts:222-227]()

### Text Normalization and Prefixing

When `setText` is called, the component performs several steps to prepare the text for the terminal [src/components/answer-box.ts:17-23]():

1.  **Formatting**: It calls `formatResponse` to handle tables and bold text [src/components/answer-box.ts:19]().
2.  **Normalization**: It removes leading newlines to prevent the answer indicator from appearing on an empty line [src/components/answer-box.ts:21]().
3.  **Prefixing**: It prepends a primary-colored circle indicator (`⏺ `) to the start of the answer [src/components/answer-box.ts:22]().

Sources: [src/components/answer-box.ts:17-23]()

---

## Response Formatting Pipeline

Before rendering, all answer content passes through the `formatResponse` utility. This pipeline converts standard markdown syntax into terminal-friendly Unicode and ANSI formatting.

### Format Response Function

The main entry point is `formatResponse` [src/utils/markdown-table.ts:222-227](), which applies transformations in sequence:

1.  **Table transformation**: Converts markdown tables to Unicode box-drawing tables via `transformMarkdownTables` [src/utils/markdown-table.ts:224]().
2.  **Bold transformation**: Converts `**text**` to ANSI bold formatting via `transformBold` [src/utils/markdown-table.ts:225]().

Sources: [src/utils/markdown-table.ts:222-227]()

### Bold Text Transformation

The `transformBold` function [src/utils/markdown-table.ts:213-215]() uses a regular expression to identify markdown bold syntax:

-   **Pattern**: `/\*\*([^*]+)\*\*/g`
-   **Implementation**: Replaces the match with the result of `chalk.bold(text)`, applying ANSI escape codes for terminal bolding.

Sources: [src/utils/markdown-table.ts:213-215]()

---

## Markdown Table Processing

Dexter transforms standard markdown tables into Unicode box-drawing tables. This improves readability in monospaced terminal environments by ensuring proper alignment and clear borders.

### Table Detection and Parsing

The `transformMarkdownTables` function [src/utils/markdown-table.ts:166-208]() uses regex to identify tables within the content. It handles both standard tables (with leading/trailing pipes) and tables where the outer pipes are omitted [src/utils/markdown-table.ts:179-182]().

The `parseMarkdownTable` function [src/utils/markdown-table.ts:37-85]() extracts the structure:
-   **Headers**: Extracted from the first line [src/utils/markdown-table.ts:43-57]().
-   **Separator**: Validates the presence of the `---|---|---` separator line [src/utils/markdown-table.ts:62-63]().
-   **Rows**: Parses subsequent lines into arrays of cell strings [src/utils/markdown-table.ts:66-82]().

Sources: [src/utils/markdown-table.ts:37-85](), [src/utils/markdown-table.ts:166-208]()

### Box-Drawing Character Set

The rendering uses a set of Unicode characters defined in the `BOX` constant [src/utils/markdown-table.ts:11-23]():

| Character | Name | Value |
|-----------|------|-------|
| `┌` | `topLeft` | Unicode U+250C |
| `┐` | `topRight` | Unicode U+2510 |
| `└` | `bottomLeft` | Unicode U+2514 |
| `┘` | `bottomRight` | Unicode U+2518 |
| `─` | `horizontal` | Unicode U+2500 |
| `│` | `vertical` | Unicode U+2502 |
| `┼` | `cross` | Unicode U+253C |

Sources: [src/utils/markdown-table.ts:11-23]()

### Numeric Detection and Alignment

The `renderBoxTable` function [src/utils/markdown-table.ts:90-161]() implements automatic column alignment:

1.  **Width Calculation**: It determines the maximum width for each column based on headers and row data [src/utils/markdown-table.ts:92-100]().
2.  **Alignment Logic**: It checks if a column is primarily numeric using the `isNumeric` helper [src/utils/markdown-table.ts:103-112]().
    -   The `isNumeric` regex matches numbers with optional currency symbols (`$`), percentages (`%`), and financial suffixes (`B`, `M`, `K`) [src/utils/markdown-table.ts:31]().
    -   If more than 50% of the rows in a column are numeric, the entire column is right-aligned [src/utils/markdown-table.ts:111]().
3.  **Padding**: Cells are padded using `padStart` for right-alignment and `padEnd` for left-alignment [src/utils/markdown-table.ts:115-120]().

**Diagram: Table Rendering Pipeline**

```mermaid
graph TD
    subgraph "Data Parsing [src/utils/markdown-table.ts]"
        RawTable["Raw Markdown Table"] --> Parse["parseMarkdownTable()"]
        Parse --> Struct["{ headers: string[], rows: string[][] }"]
    end

    subgraph "Layout Calculation [src/utils/markdown-table.ts]"
        Struct --> Widths["colWidths: number[]"]
        Struct --> Align["alignRight: boolean[]"]
        Align -.-> IsNum["isNumeric() check"]
    end

    subgraph "Rendering [src/utils/markdown-table.ts]"
        Widths & Align --> Build["renderBoxTable()"]
        Build --> Top["Top Border (┌───┬───┐)"]
        Build --> Header["Header Row (│ Col │)"]
        Build --> Sep["Separator (├───┼───┤)"]
        Build --> Data["Data Rows (│ Val │)"]
        Build --> Bottom["Bottom Border (└───┴───┘)"]
    end

    Data --> Final["Final Unicode Table"]
```

Sources: [src/utils/markdown-table.ts:28-32](), [src/utils/markdown-table.ts:90-161]()

### Table Construction Sequence

The table is built line-by-line in the following order [src/utils/markdown-table.ts:123-160]():

1.  **Top Border**: Uses `topLeft`, `horizontal`, and `topT`.
2.  **Header Row**: Padded header names separated by `vertical`.
3.  **Header Separator**: Uses `leftT`, `horizontal`, `cross`, and `rightT`.
4.  **Data Rows**: Padded cell values (aligned based on numeric detection) separated by `vertical`.
5.  **Bottom Border**: Uses `bottomLeft`, `horizontal`, and `bottomT`.

Sources: [src/utils/markdown-table.ts:123-160]()

---

# Page: Theming & Styling

# Theming & Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/custom-editor.ts](src/components/custom-editor.ts)
- [src/controllers/input-history.ts](src/controllers/input-history.ts)
- [src/index.tsx](src/index.tsx)
- [src/theme.ts](src/theme.ts)

</details>



This document covers Dexter's theming and styling system for the terminal UI. It details the centralized theme configuration, color palette, chalk-based styling utilities, and specialized theme objects for markdown rendering, select lists, and editors.

For information about the overall CLI architecture, see [6.1 CLI Components Overview](). For details on answer formatting and markdown rendering, see [6.4 Answer Display & Formatting]().

---

## Theme Configuration System

Dexter uses a centralized theme configuration located in [src/theme.ts:1-68](). This file exports four primary theme objects that provide consistent styling across the terminal UI by wrapping the `chalk` library for ANSI styling and implementing interfaces from `@mariozechner/pi-tui` [src/theme.ts:1-2]().

1. **`theme`**: Core styling utilities using chalk for text formatting [src/theme.ts:22-37]().
2. **`markdownTheme`**: Specialized theme for markdown rendering via `pi-tui` [src/theme.ts:39-54]().
3. **`selectListTheme`**: Theme for interactive selection components [src/theme.ts:56-62]().
4. **`editorTheme`**: Theme for the `CustomEditor` component [src/theme.ts:64-67]().

### Theme Architecture and Data Flow

The following diagram shows how the static palette flows into functional theme objects used by UI components.

**Theme Implementation Flow**
```mermaid
graph TB
    ThemeFile["src/theme.ts"]
    
    ThemeFile --> Palette["palette object<br/>13 semantic colors"]
    ThemeFile --> Helpers["fg() & bg()<br/>Chalk hex wrappers"]
    
    Helpers --> ThemeObj["theme object<br/>Styled text functions"]
    Palette --> ThemeObj
    
    ThemeObj --> MarkdownTheme["markdownTheme<br/>MarkdownTheme type"]
    ThemeObj --> SelectListTheme["selectListTheme<br/>SelectListTheme type"]
    ThemeObj --> EditorTheme["editorTheme<br/>EditorTheme type"]
    
    ThemeObj --> Components["UI Components"]
    MarkdownTheme --> MarkdownRenderer["Markdown rendering"]
    SelectListTheme --> SelectComponents["Interactive selectors"]
    EditorTheme --> EditorComponent["CustomEditor"]
```
**Sources:** [src/theme.ts:1-68]()

---

## Color Palette

The color palette is defined as a constant object with 13 semantic color tokens [src/theme.ts:4-17](). These tokens ensure visual consistency across different terminal emulators by using specific hex codes.

| Color Token | Value | Usage Context |
|------------|----------|---------------|
| `primary` | `#258bff` | Primary UI elements and headers [src/theme.ts:23]() |
| `primaryLight` | `#a5cfff` | Highlights, links, and code blocks [src/theme.ts:41-44]() |
| `success` | `#00cc00` | Success messages and completed operations [src/theme.ts:25]() |
| `error` | `#ff3333` | Error messages and failures [src/theme.ts:26]() |
| `warning` | `#ffcc00` | Warning messages and cautions [src/theme.ts:27]() |
| `muted` | `#a6a6a6` | Secondary text and metadata [src/theme.ts:28]() |
| `mutedDark` | `#303030` | Borders for code blocks and quotes [src/theme.ts:45-48]() |
| `accent` | `cyan` | Accent elements and supplementary highlights [src/theme.ts:30]() |
| `white` | `#ffffff` | High contrast text [src/theme.ts:31]() |
| `info` | `#6CB6FF` | Informational messages and blockquotes [src/theme.ts:32]() |
| `queryBg` | `#3D3D3D` | Background color for user query input areas [src/theme.ts:33]() |
| `border` | `#303030` | Border colors for the `CustomEditor` [src/theme.ts:34]() |

**Sources:** [src/theme.ts:4-17]()

---

## Core Theme Object

The `theme` object provides functional wrappers around `chalk` [src/theme.ts:19-20](). It includes both color-specific functions and general styling modifiers like `bold` and `dim` [src/theme.ts:35-36]().

**Natural Language to Code Entity: Styling Utilities**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["Primary Blue Text"]
        S2["Muted Gray Text"]
        S3["Bold Text"]
        S4["Dimmed Text"]
    end

    subgraph "CodeEntitySpace"
        S1 --- T1["theme.primary()"]
        S2 --- T2["theme.muted()"]
        S3 --- T3["theme.bold()"]
        S4 --- T4["theme.dim()"]
    end
    
    T1 --- C1["chalk.hex('#258bff')"]
    T2 --- C2["chalk.hex('#a6a6a6')"]
    T3 --- C3["chalk.bold()"]
    T4 --- C4["chalk.dim()"]
```

### Theme Function Reference

| Function | Implementation | Purpose |
|----------|----------------|---------|
| `theme.primary()` | `fg(palette.primary)` | Branding and primary headers [src/theme.ts:23]() |
| `theme.muted()` | `fg(palette.muted)` | Metadata and secondary hints [src/theme.ts:28]() |
| `theme.dim()` | `chalk.dim()` | Reducing visual noise for less important text [src/theme.ts:35]() |
| `theme.bold()` | `chalk.bold()` | Emphasis and headers [src/theme.ts:36]() |
| `theme.queryBg()` | `bg(palette.queryBg)` | Applying background color to user input blocks [src/theme.ts:33]() |

**Sources:** [src/theme.ts:22-37]()

---

## Specialized Component Themes

### Markdown Theme
The `markdownTheme` [src/theme.ts:39-54]() defines how the agent's responses are rendered in the terminal. It maps markdown elements (headings, links, code) to specific `theme` functions. For example, headings are rendered using `theme.bold(theme.primary(text))` [src/theme.ts:40]().

### Select List Theme
Used by interactive selectors (like model or provider pickers), the `selectListTheme` [src/theme.ts:56-62]() styles the selection cursor and item descriptions.
- `selectedPrefix`: Styles the selection indicator [src/theme.ts:57]().
- `selectedText`: Applies bold light primary styling to the currently highlighted item [src/theme.ts:58]().

### Editor Theme
The `editorTheme` [src/theme.ts:64-67]() configures the `CustomEditor` component. It specifically sets the `borderColor` [src/theme.ts:65]() and nests the `selectListTheme` [src/theme.ts:66]() for suggestion dropdowns.

**Sources:** [src/theme.ts:39-67]()

---

## UI Logic & History Styling

The UI components utilize specific controllers to manage state that influences how content is styled and presented, particularly regarding input history and slash commands.

### Editor History Truncation
The `CustomEditor` class [src/components/custom-editor.ts:3]() and `InputHistoryController` [src/controllers/input-history.ts:5]() implement logic to truncate multi-line messages for cleaner display in history lists while preserving the full content for execution.

**Natural Language to Code Entity: UI Components**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI1["Terminal Input"]
        UI2["Slash Commands"]
        UI3["Input History"]
        UI4["Color Theme"]
    end

    subgraph "CodeEntitySpace"
        UI1 --- C1["CustomEditor"]
        UI2 --- C2["CustomEditor.onSlashChange"]
        UI3 --- C3["InputHistoryController"]
        UI4 --- C4["theme"]
    end
    
    C1 --- C2
    C3 --- C1
    C4 --- C1
```

### Custom Editor Functionality
- **Slash Commands**: The editor detects leading `/` characters to activate `slashActive` mode [src/components/custom-editor.ts:83-85](). It handles navigation and selection via `onSlashNavigate` and `onSlashSelect` [src/components/custom-editor.ts:7-9]().
- **History Management**: `addToHistoryWithTruncation` formats multi-line strings into a single-line preview (e.g., `preview [+N lines]`) and stores the mapping in `historyFullText` [src/components/custom-editor.ts:19-30]().
- **Full Text Retrieval**: `getFullText()` ensures that even if a truncated history entry is selected, the original multi-line string is retrieved from the `historyFullText` Map [src/components/custom-editor.ts:36-39]().
- **History Navigation**: The `InputHistoryController` manages the index and provides the formatted `historyValue` for the UI [src/controllers/input-history.ts:25-34]().

**Sources:** [src/components/custom-editor.ts:3-91](), [src/controllers/input-history.ts:5-83](), [src/theme.ts:1-68]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/utils/model.ts](src/utils/model.ts)

</details>



This document describes Dexter's multi-provider LLM integration system, which provides a unified abstraction layer over multiple language model providers including OpenAI, Anthropic, Google, xAI (Grok), Moonshot, DeepSeek, OpenRouter, and Ollama. The system enables seamless switching between providers, intelligent model selection, and cost optimization through fast model variants.

For detailed information about specific aspects:
- Multi-provider support and provider-specific configurations: see [Multi-Provider Support](#7.1)
- Model selection, fast models, and configuration: see [Model Configuration](#7.2)
- API key management and validation: see [API Key Management](#7.3)

## System Architecture

The LLM integration layer consists of a central provider registry in `src/providers.ts`, a factory system in `src/model/llm.ts` that instantiates provider-specific chat models using prefix-based matching, and a unified interface that handles prompts, tools, and structured outputs.

**Architecture Diagram: LLM Integration Components**

```mermaid
graph TB
    subgraph "ApplicationLayer"
        ["Agent (src/agent/index.ts)"]
        ["Evaluator (src/evals/run.ts)"]
    end
    
    subgraph "AbstractionLayer [src/model/llm.ts]"
        ["getChatModel() Factory"]
        ["getFastModel() Optimization"]
        ["withRetry() Helper"]
    end
    
    subgraph "MODEL_FACTORIES"
        ["ChatAnthropic"]
        ["ChatGoogleGenerativeAI"]
        ["ChatOpenAI (xai, moonshot, deepseek)"]
        ["ChatOpenAI (openrouter)"]
        ["ChatOllama"]
        ["DEFAULT_FACTORY (openai)"]
    end
    
    subgraph "ConfigurationSystem"
        ["src/utils/env.ts API Management"]
        ["src/providers.ts ProviderDef Registry"]
        [".env file"]
    end
    
    ["Agent (src/agent/index.ts)"] --> ["getChatModel() Factory"]
    ["Evaluator (src/evals/run.ts)"] --> ["getChatModel() Factory"]
    
    ["getChatModel() Factory"] --> ["ChatAnthropic"]
    ["getChatModel() Factory"] --> ["ChatGoogleGenerativeAI"]
    ["getChatModel() Factory"] --> ["ChatOpenAI (xai, moonshot, deepseek)"]
    ["getChatModel() Factory"] --> ["ChatOpenAI (openrouter)"]
    ["getChatModel() Factory"] --> ["ChatOllama"]
    ["getChatModel() Factory"] --> ["DEFAULT_FACTORY (openai)"]
    
    ["src/providers.ts ProviderDef Registry"] --> ["getChatModel() Factory"]
    ["src/utils/env.ts API Management"] --> [".env file"]
    [".env file"] --> ["getChatModel() Factory"]
```

Sources: [src/model/llm.ts:68-152](), [src/providers.ts:1-91](), [src/utils/env.ts:1-47]()

## Provider Detection and Model Instantiation

The system uses a canonical registry in `src/providers.ts` to define provider metadata, including model prefixes used for routing. The `getChatModel` factory function uses `resolveProvider` to determine the correct factory based on the model name prefix [src/model/llm.ts:153-161]().

**Model Name Resolution Flow**

```mermaid
flowchart TD
    ["getChatModel(modelName)"] --> ["resolveProvider(modelName)"]
    ["resolveProvider(modelName)"] --> ["Match modelPrefix in PROVIDERS"]
    
    ["Match modelPrefix in PROVIDERS"] -- "claude-" --> ["anthropic"]
    ["Match modelPrefix in PROVIDERS"] -- "gemini-" --> ["google"]
    ["Match modelPrefix in PROVIDERS"] -- "grok-" --> ["xai"]
    ["Match modelPrefix in PROVIDERS"] -- "ollama:" --> ["ollama"]
    ["Match modelPrefix in PROVIDERS"] -- "No Match" --> ["openai (default)"]
    
    ["anthropic"] --> ["getApiKey('ANTHROPIC_API_KEY')"]
    ["google"] --> ["getApiKey('GOOGLE_API_KEY')"]
    ["openai (default)"] --> ["getApiKey('OPENAI_API_KEY')"]
    
    ["getApiKey(...)"] --> ["process.env Check"]
    ["process.env Check"] --> ["Instantiate LangChain Chat Model"]
```

Sources: [src/providers.ts:21-91](), [src/providers.ts:99-104](), [src/model/llm.ts:153-161]()

### Provider Registry

The `PROVIDERS` array in `src/providers.ts` is the single source of truth for all supported LLM backends [src/providers.ts:21-91]().

| Provider ID | Display Name | Model Prefix | API Key Env Var | Fast Model |
|-------------|--------------|--------------|-----------------|------------|
| `openai` | OpenAI | (empty) | `OPENAI_API_KEY` | `gpt-5.4-mini` |
| `anthropic` | Anthropic | `claude-` | `ANTHROPIC_API_KEY` | `claude-haiku-4-5` |
| `google` | Google | `gemini-` | `GOOGLE_API_KEY` | `gemini-3-flash-preview` |
| `xai` | xAI | `grok-` | `XAI_API_KEY` | `grok-4-1-fast-reasoning` |
| `deepseek` | DeepSeek | `deepseek-` | `DEEPSEEK_API_KEY` | `deepseek-v4-flash` |
| `ollama` | Ollama | `ollama:` | None | None |

Sources: [src/providers.ts:21-91]()

## Unified Call Capabilities

While Dexter uses LangChain primitives, it adds several layers of robustness and optimization:

- **Retry Logic**: The `withRetry` helper implements exponential backoff for transient API errors, filtering out non-retryable errors via `isNonRetryableError` [src/model/llm.ts:30-50]().
- **Anthropic Caching**: The system is designed to handle `cache_control` on system prompts for Anthropic models, significantly reducing input token costs for iterative agent loops [src/model/llm.ts:204-220]().
- **Thinking Models**: Specialized support for DeepSeek's "thinking" mode (`deepseek-v4-pro` and `deepseek-v4-flash`), which enables `reasoning_effort: 'high'` and extra body parameters [src/model/llm.ts:108-127]().
- **Token Tracking**: The `extractUsage` utility normalizes token usage metadata from different provider formats into a unified `TokenUsage` interface [src/model/llm.ts:176-202]().

Sources: [src/model/llm.ts:30-220]()

## Fast Model Optimization

Dexter optimizes performance and cost by using "fast models" for lightweight tasks. The `getFastModel` function retrieves the optimized variant for a given provider defined in the registry [src/model/llm.ts:25-27]().

| Provider | Fast Model Variant | Context Window |
|----------|--------------------|----------------|
| OpenAI | `gpt-5.4-mini` | 1,047,576 |
| Anthropic| `claude-haiku-4-5` | 200,000 |
| Google | `gemini-3-flash-preview` | 1,000,000 |
| xAI | `grok-4-1-fast-reasoning` | 131,072 |

Sources: [src/providers.ts:21-91](), [src/model/llm.ts:25-27]()

## API Key Management

Dexter manages API keys through the `.env` file and `process.env`. The system includes utilities to check for key existence and save keys entered via the UI.

- **Validation**: `checkApiKeyExistsForProvider` verifies if a key is present in the environment or `.env` file and is not a placeholder [src/utils/env.ts:16-47]().
- **Persistence**: `saveApiKeyForProvider` updates the `.env` file with new credentials and reloads the environment [src/utils/env.ts:49-101]().
- **Mapping**: `getApiKeyNameForProvider` retrieves the correct env var name (e.g., `ANTHROPIC_API_KEY`) for a given provider ID [src/utils/env.ts:8-10]().

Sources: [src/utils/env.ts:1-101]()

---

# Page: Multi-Provider Support

# Multi-Provider Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/model-selection.ts](src/controllers/model-selection.ts)
- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/utils/model.ts](src/utils/model.ts)
- [src/utils/ollama.ts](src/utils/ollama.ts)

</details>



## Purpose and Scope

This document explains Dexter's multi-provider LLM abstraction layer, which enables seamless switching between different language model providers. The system supports OpenAI, Anthropic, Google, xAI (Grok), Moonshot, DeepSeek, OpenRouter, and Ollama. The architecture uses a unified interface that abstracts provider-specific implementation details while maintaining full access to provider capabilities like streaming, tool calling, and structured output.

For details on model configuration, see [Model Configuration](7.2). For API key management workflows, see [API Key Management](7.3).

---

## Architecture Overview

The multi-provider system is built around a canonical provider registry (`PROVIDERS`), a factory system (`MODEL_FACTORIES`) that instantiates LangChain chat models, and a unified invocation function (`callLlm`) that provides a consistent interface regardless of the underlying provider.

### Provider Abstraction Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Agent["Agent Class"]
        Evaluator["LLM-as-Judge"]
    end
    
    subgraph "Abstraction Layer - src/model/llm.ts"
        callLlm["callLlm()<br/>Unified invocation"]
        getChatModel["getChatModel()<br/>Factory dispatcher"]
        getFastModel["getFastModel()<br/>Variant selection"]
        withRetry["withRetry()<br/>Exponential backoff"]
    end
    
    subgraph "Provider Registry - src/providers.ts"
        PROVIDERS["PROVIDERS Registry<br/>Metadata & Prefixes"]
        resolveProvider["resolveProvider()<br/>Prefix matching logic"]
    end
    
    subgraph "Model Factories - src/model/llm.ts"
        MODEL_FACTORIES["MODEL_FACTORIES<br/>Record&lt;string, ModelFactory&gt;"]
    end
    
    subgraph "LangChain Integrations"
        ChatOpenAI["ChatOpenAI [@langchain/openai]"]
        ChatAnthropic["ChatAnthropic [@langchain/anthropic]"]
        ChatGoogle["ChatGoogleGenerativeAI [@langchain/google-genai]"]
        ChatOllama["ChatOllama [@langchain/ollama]"]
    end
    
    Agent --> callLlm
    Evaluator --> callLlm
    
    callLlm --> getChatModel
    callLlm --> withRetry
    getFastModel --> getChatModel
    
    getChatModel --> resolveProvider
    resolveProvider --> PROVIDERS
    getChatModel --> MODEL_FACTORIES
    
    MODEL_FACTORIES --> ChatOpenAI
    MODEL_FACTORIES --> ChatAnthropic
    MODEL_FACTORIES --> ChatGoogle
    MODEL_FACTORIES --> ChatOllama
```

**Sources:** [src/model/llm.ts:1-161](), [src/providers.ts:1-111]()

---

## Canonical Provider Registry

The `PROVIDERS` array in `src/providers.ts` serves as the single source of truth for all provider metadata. Each entry defines how a provider is identified, routed, and configured.

### Provider Definition (`ProviderDef`)

| Property | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Unique slug used in config (e.g., `'anthropic'`) |
| `displayName` | `string` | Human-readable name (e.g., `'Anthropic'`) |
| `modelPrefix` | `string` | Prefix used for routing (e.g., `'claude-'`). OpenAI uses `''`. |
| `apiKeyEnvVar` | `string` | Environment variable for the API key |
| `fastModel` | `string` | Lightweight variant for auxiliary tasks |
| `contextWindow` | `number` | Default token limit for context management |

**Sources:** [src/providers.ts:6-19](), [src/providers.ts:21-91]()

### Prefix-Based Routing Logic

The `resolveProvider` function determines which provider to use by checking if the model name starts with a known `modelPrefix`. If no prefix matches, it defaults to OpenAI.

```mermaid
graph TD
    Input["Model Name<br/>(e.g., 'claude-3-5-sonnet')"]
    Resolve["resolveProvider(modelName) [src/providers.ts]"]
    Find["PROVIDERS.find(p => <br/>modelName.startsWith(p.modelPrefix))"]
    Found{Match Found?}
    
    ReturnMatch["Return ProviderDef<br/>(Anthropic)"]
    ReturnDefault["Return OpenAI ProviderDef"]
    
    Input --> Resolve
    Resolve --> Find
    Find --> Found
    Found -->|Yes| ReturnMatch
    Found -->|No| ReturnDefault
```

**Sources:** [src/providers.ts:99-104]()

---

## Supported Providers & Factories

Model instantiation is handled by `MODEL_FACTORIES`, a record of functions that map provider IDs to LangChain model constructors.

| Provider | ID | Prefix | Base URL Override | Source |
| :--- | :--- | :--- | :--- | :--- |
| **OpenAI** | `openai` | `""` | Default | [src/model/llm.ts:146-151]() |
| **Anthropic** | `anthropic` | `"claude-"` | Default | [src/model/llm.ts:69-74]() |
| **Google** | `google` | `"gemini-"` | Default | [src/model/llm.ts:75-80]() |
| **xAI** | `xai` | `"grok-"` | `https://api.x.ai/v1` | [src/model/llm.ts:81-89]() |
| **OpenRouter** | `openrouter` | `"openrouter:"` | `https://openrouter.ai/api/v1` | [src/model/llm.ts:90-98]() |
| **Moonshot** | `moonshot` | `"kimi-"` | `https://api.moonshot.cn/v1` | [src/model/llm.ts:99-107]() |
| **DeepSeek** | `deepseek` | `"deepseek-"` | `https://api.deepseek.com` | [src/model/llm.ts:108-128]() |
| **Ollama** | `ollama` | `"ollama:"` | `process.env.OLLAMA_BASE_URL` | [src/model/llm.ts:129-134]() |
| **Ollama Cloud** | `ollama-cloud` | `"ollama-cloud:"` | `https://ollama.com` | [src/model/llm.ts:135-143]() |

### Special Implementations

*   **DeepSeek Thinking Mode:** The `deepseek` factory includes specific logic for `deepseek-v4-pro` and `deepseek-v4-flash` models. It sets `reasoning_effort: 'high'` and enables thinking via the `extraBody` parameter [src/model/llm.ts:108-128]().
*   **Anthropic Caching:** `buildAnthropicMessages` is designed to inject `cache_control` into system prompts to reduce input token costs by approximately 90% on subsequent calls [src/model/llm.ts:204-213]().
*   **OpenAI Compatibility:** xAI, Moonshot, DeepSeek, and OpenRouter all use the `ChatOpenAI` class with custom `baseURL` configurations to interact with their respective API endpoints [src/model/llm.ts:81-128]().

---

## Model Selection and Interaction

The `ModelSelectionController` manages the state of model and provider selection in the UI, including dynamic model discovery for local providers like Ollama.

### Model Selection Flow

```mermaid
graph TD
    Start["startSelection() [src/controllers/model-selection.ts]"]
    PSelect["handleProviderSelect(providerId)"]
    
    subgraph "Dynamic Discovery"
        OllamaCheck{"Is Ollama?"}
        FetchOllama["getOllamaModels() [src/utils/ollama.ts]"]
    end
    
    MSelect["handleModelSelect(modelId)"]
    KeyCheck{"API Key Exists?"}
    Complete["completeModelSwitch()"]
    
    Start --> PSelect
    PSelect --> OllamaCheck
    OllamaCheck -->|Yes| FetchOllama
    OllamaCheck -->|No| MSelect
    FetchOllama --> MSelect
    MSelect --> KeyCheck
    KeyCheck -->|Yes| Complete
    KeyCheck -->|No| KeyInput["handleApiKeySubmit()"]
    KeyInput --> Complete
```

**Sources:** [src/controllers/model-selection.ts:35-236](), [src/utils/ollama.ts:18-57]()

---

## Fast Model Optimization

The `getFastModel` function retrieves the optimized lightweight model for a specific provider. This is used for "non-thinking" tasks like summarization or selection to save tokens and reduce latency.

| Provider | Fast Model Variant |
| :--- | :--- |
| OpenAI | `gpt-5.4-mini` |
| Anthropic | `claude-haiku-4-5` |
| Google | `gemini-3-flash-preview` |
| xAI | `grok-4-1-fast-reasoning` |
| DeepSeek | `deepseek-v4-flash` |

**Sources:** [src/model/llm.ts:25-27](), [src/providers.ts:21-91]()

---

## Token Usage Extraction

The `extractUsage` helper provides a unified interface for parsing token consumption metadata across different provider response formats. It handles both LangChain's `usage_metadata` and the standard `response_metadata.usage` structure.

```mermaid
graph TD
    Input["Provider Response [src/model/llm.ts]"]
    CheckMetadata{"Check usage_metadata?"}
    CheckResponse{"Check response_metadata.usage?"}
    
    MapUsageMetadata["Map input_tokens, output_tokens, total_tokens"]
    MapResponseMetadata["Map prompt_tokens, completion_tokens, total_tokens"]
    ReturnUndefined["Return undefined"]
    
    Input --> CheckMetadata
    CheckMetadata -->|Found| MapUsageMetadata
    CheckMetadata -->|Not Found| CheckResponse
    CheckResponse -->|Found| MapResponseMetadata
    CheckResponse -->|Not Found| ReturnUndefined
```

**Sources:** [src/model/llm.ts:176-202]()

---

## Model Selection Metadata

The system provides utilities in `src/utils/model.ts` to map internal provider IDs and model IDs to human-readable names for UI components.

| Function | Purpose |
| :--- | :--- |
| `getModelsForProvider(id)` | Returns list of available `Model` objects (id, displayName) [src/utils/model.ts:45-48]() |
| `getModelDisplayName(id)` | Normalizes prefixed IDs and looks up display names [src/utils/model.ts:59-70]() |
| `getDefaultModelForProvider(id)` | Retrieves the primary recommended model for a provider [src/utils/model.ts:54-57]() |

**Sources:** [src/utils/model.ts:1-70]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/model.ts](src/utils/model.ts)

</details>



This page documents Dexter's model configuration system, including default model settings, fast model optimization for lightweight tasks, provider-specific model catalogs, and the implementation of provider-specific features like Anthropic prompt caching and DeepSeek thinking mode.

---

## Default Model Configuration

Dexter defines default model settings that are used when no explicit configuration exists. These defaults are primarily centered around OpenAI.

**Default Constants:**

| Constant | Value | Location |
|----------|-------|----------|
| `DEFAULT_PROVIDER` | `'openai'` | [src/model/llm.ts:18]() |
| `DEFAULT_MODEL` | `'gpt-5.5'` | [src/model/llm.ts:19]() |

The system resolves the provider for a given model name using `resolveProvider(modelName)`, which matches prefixes defined in the canonical provider registry in `src/providers.ts`.

**Sources:** [src/model/llm.ts:18-19](), [src/providers.ts:92-97]()

---

## Fast Model Optimization

Dexter maintains a mapping of lightweight "fast" model variants for each provider via the `fastModel` property in the `ProviderDef` interface [src/providers.ts:16](). These models are used for non-critical tasks like tool result summarization or small-scale reasoning to reduce costs and latency.

### Fast Model Mapping

| Provider | Fast Model Variant |
|----------|--------------------|
| OpenAI | `gpt-5.4-mini` |
| Anthropic | `claude-haiku-4-5` |
| Google | `gemini-3-flash-preview` |
| xAI | `grok-4-1-fast-reasoning` |
| Moonshot | `kimi-k2-5` |
| DeepSeek | `deepseek-v4-flash` |
| OpenRouter | `openrouter:openai/gpt-4o-mini` |

**Fast Model Selection Logic**

```mermaid
graph TD
    Request["Request for fast model"]
    GetFast["getFastModel(modelProvider, fallbackModel)"]
    FindProv["getProviderById(modelProvider)"]
    CheckFast{"Has fastModel?"}
    ReturnFast["Return provider.fastModel"]
    ReturnFallback["Return fallbackModel"]
    
    Request --> GetFast
    GetFast --> FindProv
    FindProv --> CheckFast
    CheckFast -->|Yes| ReturnFast
    CheckFast -->|No| ReturnFallback
    
    subgraph "Code Entities"
        GetFast_Fn["getFastModel() in src/model/llm.ts"]
        ProvRegistry["PROVIDERS in src/providers.ts"]
    end
```

**Sources:** [src/providers.ts:21-91](), [src/model/llm.ts:25-27]()

---

## Provider Configuration & Routing

The `PROVIDERS` registry in `src/providers.ts` serves as the single source of truth for all model metadata, including context windows and API key environment variables.

### Provider Registry Structure

| Provider ID | Display Name | Model Prefix | API Key Env Var | Context Window |
|-------------|--------------|--------------|-----------------|----------------|
| `openai` | OpenAI | `""` (Default) | `OPENAI_API_KEY` | 1,047,576 |
| `anthropic` | Anthropic | `claude-` | `ANTHROPIC_API_KEY` | 200,000 |
| `google` | Google | `gemini-` | `GOOGLE_API_KEY` | 1,000,000 |
| `xai` | xAI | `grok-` | `XAI_API_KEY` | 131,072 |
| `deepseek` | DeepSeek | `deepseek-` | `DEEPSEEK_API_KEY` | 1,000,000 |
| `ollama` | Ollama | `ollama:` | *(None - Local)* | 128,000 |

**Sources:** [src/providers.ts:21-91]()

### Model Factory Pattern

The `getChatModel` function uses the `MODEL_FACTORIES` record to instantiate the correct LangChain chat model based on the resolved provider [src/model/llm.ts:153-161]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'Use Claude Sonnet'"]
    end

    subgraph "Code Entity Space"
        ModelName["modelName: 'claude-sonnet-4-6'"]
        Resolve["resolveProvider() in src/providers.ts"]
        Registry["PROVIDERS Registry in src/providers.ts"]
        Factory["MODEL_FACTORIES in src/model/llm.ts"]
        Instance["BaseChatModel Instance"]
    end

    UserQuery --> ModelName
    ModelName --> Resolve
    Resolve --> Registry
    Registry --> Factory
    Factory --> Instance
```

**Sources:** [src/model/llm.ts:68-161](), [src/providers.ts:92-97]()

---

## Provider-Specific Optimizations

### Anthropic Prompt Caching
Dexter implements prompt caching for Anthropic models to reduce costs during iterative agent loops. The `buildAnthropicMessages` function wraps the system prompt with `cache_control: { type: 'ephemeral' }`, allowing the static system prompt to be cached across turns [src/model/llm.ts:204-215]().

### DeepSeek Thinking Mode
For DeepSeek models (`deepseek-v4-pro` and `deepseek-v4-flash`), Dexter enables "thinking" mode. In this mode, parameters like `temperature` and `top_p` are ignored per DeepSeek API documentation, and `reasoning_effort` is set to `high` via the `extraBody` configuration [src/model/llm.ts:108-127]().

### Token Usage Extraction
Since different providers return token usage in varying formats (e.g., `usage_metadata` vs `response_metadata.usage`), the `extractUsage` function normalizes these into a unified `TokenUsage` interface [src/model/llm.ts:176-202]().

**Sources:** [src/model/llm.ts:108-128](), [src/model/llm.ts:176-215]()

---

## Configuration Persistence & Migration

Model preferences are stored in a local JSON file to persist across CLI sessions. The system includes logic to handle legacy configuration keys and deprecated model identifiers.

### Settings Management
The `loadConfig` function reads from `settings.json` and performs automatic upgrades for deprecated models (e.g., upgrading `gpt-5.2` to `gpt-5.5`) [src/utils/config.ts:35-54]().

| Key | Description |
|-----|-------------|
| `provider` | The slug of the selected provider (e.g., `anthropic`) [src/utils/config.ts:22]() |
| `modelId` | The specific model identifier (e.g., `gpt-5.5` or `ollama:llama3.1`) [src/utils/config.ts:23]() |

### Migration Logic
The `migrateModelToProvider` function ensures backwards compatibility by converting legacy `model` keys to the newer `provider` format using a `MODEL_TO_PROVIDER_MAP` [src/utils/config.ts:8-14](), [src/utils/config.ts:73-91]().

**Sources:** [src/utils/config.ts:1-115]()

---

## Environment Variable Integration

API keys are loaded from `.env` files and validated by the model factories before model instantiation.

### API Key Validation
The `getApiKey` helper function ensures that the required environment variable for a provider is present before attempting to create a chat model instance [src/model/llm.ts:59-65]().

```mermaid
graph TD
    Factory["MODEL_FACTORIES in src/model/llm.ts"]
    KeyHelper["getApiKey(envVar)"]
    Env["process.env"]
    Error["Throw Error: Env Var Not Found"]
    Instance["ChatModel Instance"]

    Factory --> KeyHelper
    KeyHelper --> Env
    Env -- "Missing" --> Error
    Env -- "Present" --> Instance
```

**Sources:** [src/model/llm.ts:59-151](), [src/providers.ts:21-91]()

---

# Page: API Key Management

# API Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [env.example](env.example)
- [src/utils/env.ts](src/utils/env.ts)

</details>



## Overview

Dexter uses API keys to authenticate with external services including LLM providers (OpenAI, Anthropic, Google, xAI, Moonshot, DeepSeek, OpenRouter, Ollama), financial data APIs, and search services. This page documents the API key storage, validation, and management system.

API keys are primarily managed through environment variables, typically stored in a `.env` file in the project root. The system provides:
- **Canonical Provider Registry**: A single source of truth for provider metadata, including environment variable names and model prefixes [src/providers.ts:6-84]().
- **Validation Logic**: Checks both `process.env` and the `.env` file directly to verify keys exist and are not placeholders [src/utils/env.ts:16-47]().
- **Programmatic Management**: Functions to save and update API keys to the `.env` file from within the application [src/utils/env.ts:49-101]().
- **Automatic Reloading**: Ability to refresh environment variables without restarting the process when keys are updated [src/utils/env.ts:89]().
- **Search Provider Abstraction**: Dedicated management for web search providers (Exa, Perplexity, Tavily, LangSearch) [src/utils/env.ts:103-126]().

---

## Storage Mechanism

API keys are stored in a `.env` file at the project root. The file is loaded automatically on module import using the `dotenv` package [src/utils/env.ts:5-6]().

### API Key Environment Variables

The following environment variables are supported as defined in the provider registry and example configuration:

| Variable | Provider/Service | Required |
|----------|------------------|----------|
| `OPENAI_API_KEY` | OpenAI | Conditional* |
| `ANTHROPIC_API_KEY` | Anthropic | Conditional* |
| `GOOGLE_API_KEY` | Google (Gemini) | Conditional* |
| `XAI_API_KEY` | xAI (Grok) | Conditional* |
| `MOONSHOT_API_KEY` | Moonshot (Kimi) | Conditional* |
| `DEEPSEEK_API_KEY` | DeepSeek | Conditional* |
| `OPENROUTER_API_KEY` | OpenRouter | Conditional* |
| `FINANCIAL_DATASETS_API_KEY` | Financial Datasets AI | Yes (for financial tools) |
| `EXASEARCH_API_KEY` | Exa Search | No |
| `PERPLEXITY_API_KEY` | Perplexity Search | No |
| `TAVILY_API_KEY` | Tavily Search | No |
| `LANGSEARCH_API_KEY` | LangSearch | No |
| `X_BEARER_TOKEN` | X/Twitter API | No |
| `LANGSMITH_API_KEY` | LangSmith | No |

\* **Conditional**: At least one LLM provider API key must be configured. Ollama (local) does not require an API key but uses `OLLAMA_BASE_URL` [src/providers.ts:79-83](). Persistent memory embeddings reuse existing keys from OpenAI, Google, or Ollama [env.example:14-16]().

**Sources:** [src/providers.ts:21-84](), [env.example:1-35](), [src/utils/env.ts:105-110]()

---

## Provider Registry System

Dexter uses a centralized registry in `src/providers.ts` to map provider IDs to their respective environment variables and model characteristics.

### Provider Data Model

```mermaid
classDiagram
    class ProviderDef {
        +string id
        +string displayName
        +string modelPrefix
        +string apiKeyEnvVar
        +string fastModel
        +number contextWindow
    }
    class PROVIDERS {
        +ProviderDef[] registry
    }
    PROVIDERS o-- ProviderDef
```
**Diagram: Provider Definition Structure** [src/providers.ts:6-19]()

The `PROVIDERS` array contains metadata for all supported integrations. Functions like `getApiKeyNameForProvider(providerId)` use this registry to resolve which environment variable to look for [src/utils/env.ts:8-10]().

**Sources:** [src/providers.ts:6-84](), [src/utils/env.ts:8-10]()

---

## API Key Validation

The system implements strict validation to ensure keys are present and valid (not just template placeholders like `your-openai-api-key`).

### Validation Logic

The `checkApiKeyExists` function performs a two-stage check:
1. **Process Check**: Verifies if the key exists in `process.env` and does not start with the template prefix `your-` [src/utils/env.ts:23-26]().
2. **File Check**: If not in the process environment, it manually parses the `.env` file to look for the key-value pair [src/utils/env.ts:29-44]().

```mermaid
flowchart TD
    Start["checkApiKeyExists(apiKeyName)"] --> ProcEnv{"In process.env?"}
    ProcEnv -- "Yes" --> ValidVal{"Starts with 'your-'?"}
    ValidVal -- "No" --> Success["Return true"]
    ValidVal -- "Yes" --> ReadFile["Read .env file"]
    ProcEnv -- "No" --> ReadFile
    ReadFile --> Parse["Parse lines"]
    Parse --> Found{"Key found?"}
    Found -- "Yes" --> ValidFile{"Starts with 'your-'?"}
    ValidFile -- "No" --> Success
    ValidFile -- "Yes" --> Fail["Return false"]
    Found -- "No" --> Fail
```
**Diagram: API Key Validation Flow** [src/utils/env.ts:22-47]()

**Sources:** [src/utils/env.ts:16-47]()

---

## Programmatic Management

Dexter allows users to update API keys through the application. This is handled by `saveApiKeyToEnv`.

### Update Flow

When `saveApiKeyToEnv(apiKeyName, apiKeyValue)` is called:
1. It reads the existing `.env` file [src/utils/env.ts:55]().
2. It iterates through lines, preserving comments and existing unrelated keys [src/utils/env.ts:58-73]().
3. It replaces the value for the target key or appends it if not found [src/utils/env.ts:64-79]().
4. It writes the updated content back to disk [src/utils/env.ts:86]().
5. It triggers a `dotenv` reload with `override: true` to update the running process [src/utils/env.ts:89]().

### Search Provider Management
Web search providers are managed via a specific map `SEARCH_PROVIDERS` which links provider IDs like `exa` or `tavily` to their specific environment variables [src/utils/env.ts:105-110](). Functions like `saveApiKeyForSearchProvider` wrap the generic environment persistence for these tools [src/utils/env.ts:124-126]().

**Sources:** [src/utils/env.ts:49-126]()

---

## API Key Data Flow

This diagram bridges the natural language concept of "API Key Management" to the specific code entities that handle the data flow.

```mermaid
graph TD
    subgraph "Environment_Space"
        DotEnv[".env file"]
        ProcEnv["process.env"]
    end

    subgraph "Utility_Space"
        SaveFn["saveApiKeyToEnv()"]
        CheckFn["checkApiKeyExists()"]
        GetVarName["getApiKeyNameForProvider()"]
    end

    subgraph "Registry_Space"
        LLMProviders["PROVIDERS Registry"]
        SearchProviders["SEARCH_PROVIDERS Map"]
    end

    subgraph "Consumer_Space"
        ProviderCall["getProviderById()"]
        EnvConfig["dotenv.config()"]
    end

    DotEnv <-->|"Read/Write"| SaveFn
    EnvConfig -->|"Populate"| ProcEnv
    ProcEnv --> CheckFn
    
    LLMProviders --> ProviderCall
    SearchProviders --> GetVarName
    ProviderCall --> GetVarName
    GetVarName --> SaveFn
    CheckFn -->|"Validate"| ProcEnv
```
**Diagram: API Key Code Entity Association**

### Key Code Entities

- **`getApiKeyNameForProvider(providerId)`**: Retrieves the environment variable name (e.g., `ANTHROPIC_API_KEY`) for a given provider by looking it up in the central registry [src/utils/env.ts:8-10]().
- **`checkApiKeyExistsForProvider(providerId)`**: A provider-specific wrapper that checks if the required key for a specific LLM provider is configured [src/utils/env.ts:16-20]().
- **`saveApiKeyForProvider(providerId, apiKey)`**: High-level utility that looks up the correct environment variable name from the registry and persists the key to the `.env` file [src/utils/env.ts:97-101]().
- **`SEARCH_PROVIDERS`**: A specialized registry for web search tools mapping provider IDs (e.g., `exa`, `perplexity`) to their environment variables [src/utils/env.ts:105-110]().

**Sources:** [src/utils/env.ts:8-126](), [src/providers.ts:6-84](), [env.example:1-35]()

---

# Page: Evaluation & Testing

# Evaluation & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)

</details>



This document describes Dexter's evaluation framework for testing agent performance against a curated dataset of financial research tasks. The evaluation system uses an LLM-as-judge approach to score answer correctness and provides real-time progress tracking through a terminal UI. Results are logged to LangSmith for experiment tracking and long-term analysis.

For information about running the agent itself, see [Running Dexter](#2.3). For details on the agent's execution flow during evaluation, see [Agent Execution Flow](#3.2).

## Overview

The evaluation framework validates that Dexter can correctly answer financial research questions by:

1.  Loading questions and expected answers from a CSV dataset [src/evals/run.ts:220-222]().
2.  Running the `Agent` on each question independently [src/evals/run.ts:143-154]().
3.  Using an LLM (`gpt-5.5`) as a judge to score answer correctness [src/evals/run.ts:157-169]().
4.  Displaying real-time progress in a terminal UI using `pi-tui` [src/evals/run.ts:10-19]().
5.  Logging all runs to LangSmith for tracking and analysis [src/evals/run.ts:11-12]().

The system supports running on the full dataset or random samples for faster iteration during development [src/evals/run.ts:4-7]().

**Key Components:**
*   **Dataset**: CSV file containing questions and expected answers [src/evals/run.ts:220-222]().
*   **Target Function**: Wraps the `Agent` for evaluation, setting a standard model (`gpt-5.5`) and iteration limit [src/evals/run.ts:143-154]().
*   **Correctness Evaluator**: LLM-as-judge that scores answers using structured output via `zod` and `withStructuredOutput` [src/evals/run.ts:160-211]().
*   **Evaluation Runner**: `AsyncGenerator` that orchestrates execution and emits `EvalProgressEvent` [src/evals/run.ts:217-332]().
*   **Terminal UI**: Real-time progress visualization with `EvalApp` [src/evals/run.ts:19]().

Sources: [src/evals/run.ts:1-211](), [AGENTS.md:21-34]()

## Evaluation Architecture

The evaluation system follows an event-driven architecture where the runner emits progress events consumed by the UI components.

### System Flow Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        Question["User Question (CSV)"]
        Expected["Expected Answer (CSV)"]
    end

    subgraph "Code Entity Space"
        CLI["src/evals/run.ts"]
        Runner["createEvaluationRunner()"]
        Target["target()"]
        AgentClass["Agent (src/agent/agent.ts)"]
        Evaluator["correctnessEvaluator()"]
        JudgeLLM["ChatOpenAI (gpt-5.5)"]
        UI["EvalApp (src/evals/components/index.js)"]
    end

    CLI --> Runner
    Runner --> Target
    Target --> AgentClass
    Runner --> Evaluator
    Evaluator --> JudgeLLM
    Runner --> UI
    
    Question -.-> Runner
    Expected -.-> Evaluator
```

Sources: [src/evals/run.ts:143-211](), [src/evals/run.ts:18-19]()

### Event Flow Diagram

```mermaid
sequenceDiagram
    participant CLI as "src/evals/run.ts"
    participant Runner as "createEvaluationRunner"
    participant UI as "EvalApp"
    participant Agent as "Agent.ts"
    participant Judge as "correctnessEvaluator"

    CLI->>Runner: Start evaluation
    Runner->>UI: yield { type: "init" }
    
    loop For each Example
        Runner->>Agent: agent.run(question)
        Agent-->>Runner: yield event.answer
        Runner->>Judge: invoke(prompt)
        Judge-->>Runner: return { score, comment }
        Runner->>UI: yield { type: "question_end" }
    end
    
    Runner->>UI: yield { type: "complete" }
```

Sources: [src/evals/run.ts:143-211](), [src/evals/run.ts:217-332]()

## Child Pages

For detailed documentation on specific parts of the evaluation suite, see the following child pages:

### [Evaluation Framework](#8.1)
Details the architecture of the evaluation system, the `createEvaluationRunner` generator, and how it orchestrates the lifecycle of an evaluation session from dataset loading to completion.
*   **Key File**: [src/evals/run.ts:217-332]()

### [LLM-as-Judge](#8.2)
Explains the implementation of the `correctnessEvaluator`. It describes the comparison prompt used to evaluate the `Actual Answer` against the `Expected Answer` and the `EvaluatorOutputSchema` used for structured scoring via `gpt-5.5`.
*   **Key File**: [src/evals/run.ts:157-211]()

### [Dataset Format](#8.3)
Covers the structure of the CSV dataset and the custom `parseCSV` and `parseRow` logic [src/evals/run.ts:34-124]() that handles multi-line quoted fields required for financial data.
*   **Key File**: [src/evals/run.ts:34-124]()

### [Running Evaluations](#8.4)
Provides a guide on using the CLI to trigger evaluations. Includes details on the `--sample` flag for random subset testing [src/evals/run.ts:4-7]() and how to interpret the terminal output.
*   **Key File**: [src/evals/run.ts:1-7]()

### [LangSmith Integration](#8.5)
Describes how Dexter uses the `langsmith` client to log evaluation results, create datasets, and track experiments for longitudinal performance analysis.
*   **Key File**: [src/evals/run.ts:11-12]()

Sources: [src/evals/run.ts:1-211](), [AGENTS.md:80-86]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/components/eval-app.ts](src/evals/components/eval-app.ts)
- [src/evals/components/eval-current-question.ts](src/evals/components/eval-current-question.ts)
- [src/evals/components/eval-progress.ts](src/evals/components/eval-progress.ts)
- [src/evals/components/eval-recent-results.ts](src/evals/components/eval-recent-results.ts)
- [src/evals/components/eval-stats.ts](src/evals/components/eval-stats.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)

</details>



## Purpose and Scope

The Evaluation Framework is a specialized subsystem within Dexter designed to measure agent performance on complex financial research tasks. It orchestrates automated test runs by executing the agent against a curated dataset of financial questions and scoring the results using an LLM-as-judge approach. The framework is built to provide real-time feedback via a terminal UI while simultaneously logging detailed experiment data to LangSmith for long-term tracking.

**Sources:** [src/evals/run.ts:1-7](), [AGENTS.md:21-21]()

---

## Architecture Overview

The evaluation framework follows a decoupled architecture where the execution logic (the "Runner") is separated from the presentation logic (the "UI Layer") through an `AsyncGenerator` pattern.

### System Components and Data Flow

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main()<br/>src/evals/run.ts"]
        Args["CLI Arguments<br/>--sample N"]
    end
    
    subgraph "Execution Engine"
        Runner["createEvaluationRunner()<br/>src/evals/run.ts"]
        Target["target()<br/>src/evals/run.ts"]
        Judge["correctnessEvaluator()<br/>src/evals/run.ts"]
    end
    
    subgraph "Data & External"
        CSV["finance_agent.csv<br/>src/evals/dataset/"]
        LS["Client<br/>langsmith"]
        LLM["ChatOpenAI<br/>gpt-5.5"]
    end
    
    subgraph "UI Layer (pi-tui)"
        EvalApp["EvalApp<br/>src/evals/components/eval-app.ts"]
        Components["EvalProgress, EvalStats,<br/>EvalRecentResults"]
    end
    
    Main --> Args
    Main --> Runner
    Runner --> CSV
    Runner --> Target
    Target --> AgentRun["Agent.run()<br/>src/agent/agent.ts"]
    Runner --> Judge
    Judge --> LLM
    
    Runner -- "yields EvalProgressEvent" --> EvalApp
    EvalApp --> Components
    Runner --> LS
```

| Component | Code Entity | Responsibility |
|-----------|-------------|----------------|
| **Runner Factory** | `createEvaluationRunner` | Initializes the evaluation stream, handles sampling, and manages the loop over dataset examples. [src/evals/run.ts:217-218]() |
| **Agent Wrapper** | `target` | Orchestrates a single `Agent.run()` call, collecting the final answer from the event stream. [src/evals/run.ts:143-154]() |
| **Evaluator** | `correctnessEvaluator` | Invokes a structured LLM call to compare the agent's answer against the reference answer. [src/evals/run.ts:172-211]() |
| **UI Orchestrator** | `EvalApp` | Consumes the generator events and manages the state for the terminal interface. [src/evals/components/eval-app.ts:33-59]() |

**Sources:** [src/evals/run.ts:143-218](), [src/evals/components/eval-app.ts:33-59]()

---

## Core Execution Logic

### The Target Function
The `target` function serves as the bridge between the evaluation framework and the core `Agent` class. It abstracts the event-based nature of the agent into a simple Promise-based input/output interface.

*   **Model Selection:** It explicitly creates an agent using `gpt-5.5`. [src/evals/run.ts:144-144]()
*   **Iteration Limit:** Set to a maximum of 10 iterations per question. [src/evals/run.ts:144-144]()
*   **Event Handling:** It iterates through the `agent.run()` generator, specifically looking for the `done` event to capture the final `answer`. [src/evals/run.ts:147-151]()

### CSV Parsing and Dataset Management
The framework includes a custom CSV parser capable of handling complex financial data, including multi-line fields and escaped quotes often found in financial reports.

*   **Function:** `parseCSV` handles skipping the header and calling `parseRow` for each line. [src/evals/run.ts:34-57]()
*   **Row Parsing:** `parseRow` manages the `inQuotes` state to handle multi-line fields and escaped double quotes (`""`). [src/evals/run.ts:59-124]()
*   **Sampling:** The `shuffleArray` utility allows for running evaluations on a random subset of the data via the `--sample` flag. [src/evals/run.ts:130-137]()

**Sources:** [src/evals/run.ts:34-154]()

---

## The AsyncGenerator Pattern

The framework uses an `AsyncGenerator<EvalProgressEvent>` to stream execution state to the UI. This prevents the UI from freezing during long-running LLM calls and allows for granular progress tracking.

### Event Lifecycle

```mermaid
sequenceDiagram
    participant R as "createEvaluationRunner"
    participant UI as "EvalApp"
    participant A as "Agent"
    participant J as "correctnessEvaluator"
    
    R->>UI: yield { type: "init", total }
    loop For each Example
        R->>UI: yield { type: "question_start", question }
        R->>A: target(question)
        A-->>R: return answer
        R->>J: correctnessEvaluator(answer, reference)
        J-->>R: return { score, comment }
        R->>UI: yield { type: "question_end", score, comment }
    end
    R->>UI: yield { type: "complete" }
```

### Event Types
The `EvalProgressEvent` interface defines the communication protocol between the runner and the `EvalApp`:
*   `init`: Sent once after the dataset is loaded, providing `total` count and `datasetName`. [src/evals/components/eval-app.ts:23-25]()
*   `question_start`: Sent before the agent begins processing a specific question. [src/evals/components/eval-app.ts:26-26]()
*   `question_end`: Sent after the agent has finished and the judge has provided a `score` and `comment`. [src/evals/components/eval-app.ts:23-28]()
*   `complete`: Sent after all selected questions are processed, providing final `averageScore`. [src/evals/components/eval-app.ts:23-31]()

**Sources:** [src/evals/run.ts:218-223](), [src/evals/components/eval-app.ts:22-31]()

---

## LLM-as-Judge Implementation

The evaluation framework uses a "Correctness Evaluator" to determine if the agent's output matches the ground truth.

### Scoring Mechanism
*   **Model:** `gpt-5.5` via `ChatOpenAI`. [src/evals/run.ts:165-168]()
*   **Schema:** Uses Zod (`EvaluatorOutputSchema`) to enforce a structured response containing a `score` (0 to 1) and a `comment`. [src/evals/run.ts:160-163]()
*   **Criteria:** The judge is instructed to look for "key information" while allowing for minor differences in wording or formatting. [src/evals/run.ts:183-195]()

The evaluator uses `withStructuredOutput` to ensure the LLM response adheres to the Zod schema, providing reliable programmatic access to the score. [src/evals/run.ts:170-170]()

**Sources:** [src/evals/run.ts:157-211]()

---

## Terminal UI Architecture

The evaluation UI is built using `@mariozechner/pi-tui`. It consists of several modular components that react to the stream of `EvalProgressEvent` objects.

### Component Hierarchy

```mermaid
graph TD
    EvalApp["EvalApp<br/>src/evals/components/eval-app.ts"]
    
    subgraph "Display Components"
        EvalProgress["EvalProgress<br/>src/evals/components/eval-progress.ts"]
        EvalStats["EvalStats<br/>src/evals/components/eval-stats.ts"]
        EvalCurrent["EvalCurrentQuestion<br/>src/evals/components/eval-current-question.ts"]
        EvalRecent["EvalRecentResults<br/>src/evals/components/eval-recent-results.ts"]
    end
    
    EvalApp --> EvalProgress
    EvalApp --> EvalStats
    EvalApp --> EvalCurrent
    EvalApp --> EvalRecent
```

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Progress Bar** | `EvalProgress` | Renders a visual bar using `█` and `░` characters. [src/evals/components/eval-progress.ts:4-27]() |
| **Statistics** | `EvalStats` | Tracks correct/incorrect counts and manages an internal timer for elapsed duration. [src/evals/components/eval-stats.ts:14-71]() |
| **Current Task** | `EvalCurrentQuestion` | Displays a `Loader` with the text of the question currently being evaluated. [src/evals/components/eval-current-question.ts:15-59]() |
| **Recent Results** | `EvalRecentResults` | Shows a list of the last 5 results with checkmarks (`✓`) or crosses (`✗`). [src/evals/components/eval-recent-results.ts:21-38]() |

**Sources:** [src/evals/components/eval-app.ts:33-59](), [src/evals/components/eval-stats.ts:14-27](), [src/evals/components/eval-progress.ts:4-27](), [src/evals/components/eval-current-question.ts:15-59](), [src/evals/components/eval-recent-results.ts:21-38]()

---

# Page: LLM-as-Judge

# LLM-as-Judge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)

</details>



## Purpose and Scope

This page documents Dexter's **LLM-as-judge evaluator**, which uses a separate language model instance to assess the correctness of the agent's answers. The evaluator compares the agent's output against expected reference answers and produces structured scores with explanations.

The judge is a critical component of the evaluation suite, moving beyond simple string matching to semantic validation of financial data points and research findings. It is primarily utilized within the LangSmith evaluation runner [src/evals/run.ts:2-11]().

---

## Architecture

### Judge Model Setup

The judge uses a dedicated `ChatOpenAI` instance configured with `gpt-5.5` [src/evals/run.ts:165-168]() and a structured output schema defined via `zod` [src/evals/run.ts:160-163](). This ensures that the evaluation logic remains independent of the agent's own model configuration.

Title: LLM-as-Judge Architecture
```mermaid
graph TD
    subgraph "Initialization [src/evals/run.ts:160-170]"
        Schema["EvaluatorOutputSchema (Zod)"]
        BaseLLM["ChatOpenAI (gpt-5.5)"]
        StructuredLLM["structuredLlm"]
    end

    subgraph "Execution [src/evals/run.ts:172-211]"
        InputData["outputs.answer & referenceOutputs.answer"]
        PromptBuilder["Prompt Template"]
        Invoke["structuredLlm.invoke()"]
    end

    subgraph "Output [src/evals/run.ts:199-203]"
        Result["EvaluationResult { key: 'correctness', score, comment }"]
    end

    Schema --> StructuredLLM
    BaseLLM --> StructuredLLM
    InputData --> PromptBuilder
    PromptBuilder --> Invoke
    StructuredLLM --> Invoke
    Invoke --> Result
```

**Sources:** [src/evals/run.ts:160-211](), [src/utils/config.ts:8-14]()

### Component Mapping

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **Judge Model** | `llm` | [src/evals/run.ts:165-168]() |
| **Output Schema** | `EvaluatorOutputSchema` | [src/evals/run.ts:160-163]() |
| **Structured Wrapper** | `structuredLlm` | [src/evals/run.ts:170-170]() |
| **Core Evaluator** | `correctnessEvaluator` | [src/evals/run.ts:172-211]() |

**Sources:** [src/evals/run.ts:160-172]()

---

## Implementation Details

### Structured Output Schema
The evaluator enforces a strict output format using `zod`. This prevents parsing errors when the LLM generates its critique and ensures the `EvaluationResult` interface is satisfied [src/evals/run.ts:179]().

```typescript
const EvaluatorOutputSchema = z.object({
  score: z.number().min(0).max(1),
  comment: z.string(),
});
```
**Sources:** [src/evals/run.ts:160-163]()

### The Evaluation Prompt
The judge is instructed to prioritize "key information" over exact formatting [src/evals/run.ts:185](). This is essential for financial research where values like `$3.5B` and `$3,500,000,000` are semantically identical.

**Prompt Logic:**
1. **Role**: Financial question correctness evaluator [src/evals/run.ts:183]().
2. **Criteria**: Actual answer is correct if it conveys the same core facts as the expected answer [src/evals/run.ts:185]().
3. **Tolerance**: Minor differences in wording or additional context are acceptable [src/evals/run.ts:185]().
4. **Input**: Injects `${expectedAnswer}` and `${actualAnswer}` into the template [src/evals/run.ts:187-191]().

**Sources:** [src/evals/run.ts:183-195]()

---

## Data Flow and Integration

The `correctnessEvaluator` is integrated into the main evaluation loop. The agent is initialized via `Agent.create` with `gpt-5.5` for the evaluation run [src/evals/run.ts:144](), while the judge independently validates the final output.

Title: Evaluation Data Flow
```mermaid
sequenceDiagram
    participant Runner as "createEvaluationRunner [src/evals/run.ts:217]"
    participant Agent as "Agent [src/agent/agent.ts]"
    participant Judge as "correctnessEvaluator [src/evals/run.ts:172]"
    participant OpenAI as "GPT-5.5 API"

    Runner->>Agent: Agent.create({ model: 'gpt-5.5' })
    Runner->>Agent: agent.run(inputs.question)
    Agent-->>Runner: { answer: "Actual Answer" }
    
    Runner->>Judge: correctnessEvaluator({ outputs, referenceOutputs })
    Note over Judge: Build Prompt with<br/>Expected vs Actual
    
    Judge->>OpenAI: structuredLlm.invoke(prompt)
    OpenAI-->>Judge: { score: 1, comment: "Matches facts" }
    
    Judge-->>Runner: EvaluationResult
    Runner->>Runner: Log to LangSmith / UI
```

**Sources:** [src/evals/run.ts:143-154](), [src/evals/run.ts:172-211](), [AGENTS.md:73-77]()

### Error Handling
If the LLM call fails (e.g., rate limits or API errors), the system defaults to a score of `0` and captures the error message in the comment field to avoid halting the entire evaluation suite [src/evals/run.ts:204-210]().

```typescript
} catch (error) {
  return {
    key: 'correctness',
    score: 0,
    comment: `Evaluator error: ${error instanceof Error ? error.message : String(error)}`,
  };
}
```
**Sources:** [src/evals/run.ts:204-210]()

---

## Dataset Interaction

The judge operates on pairs of data extracted from the `finance_agent.csv` dataset [src/evals/run.ts:220](). The `parseCSV` function handles multi-line quoted fields typical in financial reports [src/evals/run.ts:34-57]().

| Dataset Column | Evaluator Mapping |
| :--- | :--- |
| `Question` | Passed to `agent.run()` via `inputs.question` [src/evals/run.ts:46]() |
| `Answer` | Passed as `referenceOutputs.answer` to Judge [src/evals/run.ts:47]() |

**Sources:** [src/evals/run.ts:34-57](), [src/evals/run.ts:180-181](), [AGENTS.md:21-21]()

---

## Model Selection for Judging

While Dexter supports many providers such as Anthropic, Google, and xAI [AGENTS.md:48-50](), the evaluator is currently hardcoded to use `gpt-5.5` via the `ChatOpenAI` class [src/evals/run.ts:165-168](). This provides a stable, high-reasoning baseline for scoring, even if the agent being tested is running on a different model like `claude-sonnet-4-5` or `gemini-3` [src/utils/config.ts:12-13]().

**Sources:** [src/evals/run.ts:165-168](), [src/utils/config.ts:8-14](), [AGENTS.md:48-50]()

---

# Page: Dataset Format

# Dataset Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/evals/dataset/finance_agent.csv](src/evals/dataset/finance_agent.csv)

</details>



## Purpose and Scope

This document explains the CSV dataset format used by Dexter's evaluation system. The dataset contains test questions, expected answers, and evaluation rubrics for assessing the agent's performance on financial research tasks. For information about how evaluations are executed, see [8.4 Running Evaluations](). For details on the LLM-as-judge evaluator that uses this dataset, see [8.2 LLM-as-Judge]().

---

## Dataset Location and Structure

The evaluation dataset is located at [src/evals/dataset/finance_agent.csv](). It contains structured test cases for evaluating Dexter's financial research capabilities across multiple question types.

**CSV Structure:**

| Column Name | Data Type | Required | Description |
|------------|-----------|----------|-------------|
| `Question` | String (multi-line) | Yes | The financial research question to ask the agent |
| `Answer` | String (multi-line) | Yes | The expected answer used as ground truth |
| `Question Type` | String | Yes | Category of question (e.g., "Market Analysis", "Quantitative Retrieval") |
| `Expert time (mins)` | Integer | Yes | Estimated time for a human expert to answer |
| `Rubric` | JSON String | Yes | Evaluation criteria as JSON array |

Sources: [src/evals/dataset/finance_agent.csv:1-2]()

---

## Dataset Structure and Code Mapping

The following diagram illustrates how the raw CSV data is transformed into the internal `Example` interface used by the evaluation runner.

**Data Flow: CSV to Evaluation Runner**

```mermaid
graph TB
    subgraph "Natural_Language_Space_(finance_agent.csv)"
        CSV["finance_agent.csv"]
        Headers["'Question' | 'Answer' | 'Question Type' | 'Expert time' | 'Rubric'"]
        Row1["Row with multi-line fields"]
        Row2["Quoted strings with embedded newlines"]
    end
    
    subgraph "Code_Entity_Space_(src/evals/run.ts)"
        ParseCSV["parseCSV(csvContent: string)"]
        ParseRow["parseRow(lines: string[], startIndex: number)"]
        InQuotes["inQuotes: boolean state"]
        EscapedQuotes["char === '\"' && nextChar === '\"'"]
    end
    
    subgraph "Internal_Data_Structures"
        Example["interface Example"]
        Inputs["inputs: { question: string }"]
        Outputs["outputs: { answer: string }"]
        RubricJSON["Rubric: JSON Array"]
    end
    
    subgraph "Execution_Flow"
        Runner["createEvaluationRunner()"]
        Target["target(inputs)"]
        Evaluator["correctnessEvaluator()"]
    end
    
    CSV --> ParseCSV
    Headers --> ParseRow
    Row1 --> ParseRow
    Row2 --> ParseRow
    
    ParseRow --> InQuotes
    ParseRow --> EscapedQuotes
    
    ParseCSV --> Example
    Example --> Inputs
    Example --> Outputs
    
    Inputs --> Target
    Outputs --> Evaluator
    
    Example --> Runner
```

Sources: [src/evals/run.ts:25-29](), [src/evals/run.ts:34-57](), [src/evals/run.ts:59-124]()

---

## Multi-line Field Support

The CSV format supports multi-line fields through quoted strings. This is critical for financial questions and answers that span multiple lines, such as earnings guidance or year-over-year tables.

**Parsing Rules:**

1.  Fields are enclosed in double quotes (`"`) [src/evals/run.ts:91-94]().
2.  Embedded quotes are escaped with double quotes (`""`) [src/evals/run.ts:78-81]().
3.  Line breaks within quoted fields are preserved [src/evals/run.ts:107-112]().
4.  Fields are separated by commas [src/evals/run.ts:95-99]().
5.  The `parseRow` function maintains `inQuotes` state across line boundaries [src/evals/run.ts:66-112]().

**Example Multi-line Field:**

```csv
"How large was the range (in % terms) for AMD's revenue guidance for Q2 2024, Q3 2024, Q4 2024, and Q1 2025?  Format answer as: ""Q[X] [YEAR]: $[X.X] billion (low) to $[X.X] billion (high), [X.X]% of midpoint"". Add line break for each period."
```

The parser logic handles this via a character-by-character scan:

```typescript
// From parseRow() in src/evals/run.ts
if (inQuotes) {
  if (char === '"' && nextChar === '"') {
    // Escaped quote
    currentField += '"';
    charIndex += 2;
  } else if (char === '"') {
    // End of quoted field
    inQuotes = false;
    charIndex++;
  } else {
    currentField += char;
    charIndex++;
  }
}
```

Sources: [src/evals/run.ts:77-104](), [src/evals/dataset/finance_agent.csv:12]()

---

## Column Specifications

### Question Column

Contains the financial research question posed to the agent.

**Characteristics:**
-   Multi-line support for complex prompts [src/evals/run.ts:107-112]().
-   Often includes specific formatting instructions [src/evals/dataset/finance_agent.csv:12]().
-   Mapped to `inputs.question` in the `Example` interface [src/evals/run.ts:46]().

### Answer Column

Provides the expected answer that serves as ground truth for evaluation. Mapped to `outputs.answer` [src/evals/run.ts:47]().

**Format Variations:**

| Question Type | Answer Format | Example |
|--------------|---------------|---------|
| Quantitative Retrieval | Single value | `"$3.25 Billion"` |
| Numerical Reasoning | Calculation with work | `"CAGR: 22.9%"` |
| Trends | Multi-line tables | `2019: 10.82\n2020: 10.91...` |
| Qualitative Retrieval | List of names | `"Thomas Carley\nJoseph Clabby..."` |

Sources: [src/evals/dataset/finance_agent.csv:3-37](), [src/evals/run.ts:47]()

### Question Type Column

Categorizes questions into standardized types for analysis.

**Standard Question Types Found in Dataset:**
-   `Quantitative Retrieval`: Retrieving specific financial figures [src/evals/dataset/finance_agent.csv:32]().
-   `Qualitative Retrieval`: Retrieving names or non-numeric facts [src/evals/dataset/finance_agent.csv:17]().
-   `Numerical Reasoning`: Performing math on retrieved data [src/evals/dataset/finance_agent.csv:37]().
-   `Trends`: Analyzing data over time [src/evals/dataset/finance_agent.csv:10]().
-   `Beat or Miss`: Comparing results against guidance [src/evals/dataset/finance_agent.csv:11]().
-   `Complex Retrieval`: Multi-part data extraction [src/evals/dataset/finance_agent.csv:16]().
-   `Market Analysis`: Qualitative strategic assessment [src/evals/dataset/finance_agent.csv:2]().

### Rubric Column

Contains a JSON-encoded array of evaluation criteria. While the `correctnessEvaluator` currently uses a generalized prompt [src/evals/run.ts:183-195](), the rubric in the CSV provides specific criteria for manual review or future structured evaluation logic.

**Operator Types in Dataset:**
-   `correctness`: Validates specific facts (e.g., `"2019: 10.82"`).
-   `contradiction`: Used to ensure the answer matches the core logic of the reference.

Sources: [src/evals/dataset/finance_agent.csv:2-37]()

---

## CSV Parsing Implementation

The following diagram details the state machine logic inside `parseRow`.

**State Machine: CSV Row Parsing**

```mermaid
graph TD
    subgraph "parseRow()_State_Machine"
        Start["Start charIndex = 0"]
        CheckQuote{"char === '\"'?"}
        InQuotes["inQuotes = true"]
        OutQuotes["inQuotes = false"]
        CheckComma{"char === ','?"}
        PushField["fields.push(currentField)"]
        CheckEscaped{"nextChar === '\"'?"}
        AddEscaped["currentField += '\"'"]
        CheckLineEnd{"end of line?"}
        NextLine["lineIndex++"]
        AddNewline["currentField += '\\n'"]
    end
    
    Start --> CheckQuote
    CheckQuote -->|Yes| CheckEscaped
    CheckQuote -->|No| CheckComma
    
    CheckEscaped -->|Yes| AddEscaped
    CheckEscaped -->|No| InQuotes
    
    CheckComma -->|Yes| PushField
    CheckComma -->|No| OutQuotes
    
    InQuotes --> CheckLineEnd
    CheckLineEnd -->|Yes| AddNewline
    CheckLineEnd -->|No| OutQuotes
    AddNewline --> NextLine
```

Sources: [src/evals/run.ts:70-123]()

---

## Dataset Sampling

The evaluation system supports sampling for faster testing cycles. This is implemented in the `createEvaluationRunner` function.

**Implementation Details:**
-   **Shuffle Utility**: `shuffleArray<T>(array: T[])` uses the Fisher-Yates algorithm [src/evals/run.ts:130-137]().
-   **Sampling Logic**: If a `sampleSize` is provided, the parsed examples are shuffled and sliced [src/evals/run.ts:226-228]().

**Command-line Usage:**
```bash
# Run on random sample of 10 questions
bun run src/evals/run.ts --sample 10
```

Sources: [src/evals/run.ts:130-137](), [src/evals/run.ts:226-228]()

---

## Adding New Test Cases

To add new evaluation questions to the dataset:

1.  **Open** `src/evals/dataset/finance_agent.csv`.
2.  **Add a new row** following the existing format.
3.  **Ensure quoting**: Wrap multi-line questions and answers in double quotes.
4.  **Escape quotes**: If your answer contains a double quote, use `""` [src/evals/run.ts:78-81]().
5.  **Define Rubric**: Provide a JSON array of criteria for the `Rubric` column [src/evals/dataset/finance_agent.csv:2]().

**Example Row Addition:**
```csv
"Who is the current CFO of Airbnb (NASDAQ: ABNB)?",Ellie Mertz,Qualitative Retrieval,2,"[{'operator': 'correctness', 'criteria': 'Ellie Mertz is the current CFO of Airbnb'}]"
```

Sources: [src/evals/dataset/finance_agent.csv:31]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/components/index.ts](src/evals/components/index.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)

</details>



## Purpose and Scope

This document explains how to execute Dexter's evaluation framework from the command line and interpret the results displayed in the terminal UI. The evaluation suite is designed to measure the performance of the Dexter agent against a curated dataset of financial research questions, utilizing an LLM-as-judge approach to score accuracy.

**Sources:** [src/evals/run.ts:1-7](), [AGENTS.md:34-35]()

---

## Command-Line Interface

### Basic Commands

The evaluation runner is invoked using Bun. It processes the dataset located at `src/evals/dataset/finance_agent.csv` [src/evals/run.ts:220-221]().

```bash
# Run evaluations on all questions in the dataset
bun run src/evals/run.ts

# Run on a random sample of N questions
bun run src/evals/run.ts --sample 10
```

**Sources:** [src/evals/run.ts:4-7](), [AGENTS.md:34-35]()

### Command-Line Arguments

| Argument | Format | Description |
|----------|--------|-------------|
| `--sample` | `--sample N` | Run evaluations on a random subset of N questions instead of the full dataset. |

When the `--sample` flag is used, the runner shuffles the parsed examples using `shuffleArray` [src/evals/run.ts:130-137]() and slices the array to the requested size [src/evals/run.ts:226-228]().

**Sources:** [src/evals/run.ts:130-137](), [src/evals/run.ts:226-228]()

---

## Evaluation Execution Flow

### High-Level Process

The evaluation system bridges the gap between raw natural language financial queries and the code entities that process them.

```mermaid
sequenceDiagram
    participant CLI as "src/evals/run.ts (Main)"
    participant Runner as "createEvaluationRunner"
    participant Agent as "Agent (src/agent/agent.ts)"
    participant Judge as "correctnessEvaluator"
    participant UI as "EvalApp (Ink UI)"
    participant LS as "LangSmith Client"
    
    CLI->>Runner: "createEvaluationRunner(sampleSize?)"
    CLI->>UI: "Render EvalApp component"
    
    Runner->>Runner: "parseCSV(finance_agent.csv)"
    Runner->>LS: "Initialize Dataset/Client"
    Runner->>UI: "Yield 'init' event"
    
    loop For each Example
        Runner->>UI: "Yield 'question_start'"
        
        Runner->>Agent: "target({ question })"
        Agent->>Agent: "Agent.create({ model: 'gpt-5.5' })"
        Agent-->>Runner: "Return { answer }"
        
        Runner->>Judge: "Invoke LLM-as-Judge"
        Judge->>Judge: "Compare Actual vs Expected"
        Judge-->>Runner: "Return { score, comment }"
        
        Runner->>LS: "client.createRun() (Log to LangSmith)"
        Runner->>UI: "Yield 'question_end'"
    end
    
    Runner->>UI: "Yield 'complete'"
```

**Diagram: Evaluation execution flow and component interaction**

**Sources:** [src/evals/run.ts:143-154](), [src/evals/run.ts:217-218](), [AGENTS.md:21-21]()

### Code Entry Point

The script `src/evals/run.ts` initializes the environment and UI:
1. **Argument Parsing**: Extracts the sample size from `process.argv` [src/evals/run.ts:338-342]().
2. **Runner Creation**: Calls `createEvaluationRunner(sampleSize)` which returns an `AsyncGenerator` yielding `EvalProgressEvent` objects [src/evals/run.ts:217-218]().
3. **UI Rendering**: Uses the `@mariozechner/pi-tui` library to render the `EvalApp` component [src/evals/run.ts:10-10](), passing the generator to it [src/evals/run.ts:347-350]().

**Sources:** [src/evals/run.ts:337-355]()

### Target Function (Agent Wrapper)

The `target` function acts as the bridge to the core agent logic. It instantiates an `Agent` with specific parameters for the evaluation run, defaulting to `gpt-5.5` [src/evals/run.ts:144-144]():

```typescript
async function target(inputs: { question: string }): Promise<{ answer: string }> {
  const agent = await Agent.create({ model: 'gpt-5.5', maxIterations: 10 });
  let answer = '';
  
  for await (const event of agent.run(inputs.question)) {
    if (event.type === 'done') {
      answer = event.answer;
    }
  }
  
  return { answer };
}
```

**Sources:** [src/evals/run.ts:143-154]()

---

## LLM-as-Judge Scoring

The evaluation uses `gpt-5.5` via `ChatOpenAI` to judge the correctness of the agent's output against a reference answer [src/evals/run.ts:165-170]().

### Evaluator Implementation

The `correctnessEvaluator` uses structured output via Zod to ensure consistent scoring [src/evals/run.ts:160-163]():

*   **Score**: `1` if correct (contains key info), `0` if incorrect [src/evals/run.ts:161-161]().
*   **Comment**: A brief explanation of the judgment [src/evals/run.ts:162-162]().

The judge is instructed to accept minor differences in wording or formatting as long as the core facts match the `Expected Answer` [src/evals/run.ts:183-195]().

**Sources:** [src/evals/run.ts:160-211]()

---

## Terminal UI Components

The evaluation interface is a reactive terminal application built with components exported from `src/evals/components/index.ts` [src/evals/run.ts:19-19]().

### Component Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q["Question (finance_agent.csv)"]
        A["Answer (Agent Response)"]
    end

    subgraph "Code Entity Space"
        EA["EvalApp (src/evals/run.ts)"]
        EP["EvalProgress (src/evals/components/eval-progress.ts)"]
        ECQ["EvalCurrentQuestion (src/evals/components/eval-current-question.ts)"]
        ES["EvalStats (src/evals/components/eval-stats.ts)"]
        ERR["EvalRecentResults (src/evals/components/eval-recent-results.ts)"]
    end

    Q --> ECQ
    EA --> EP
    EA --> ECQ
    EA --> ES
    EA --> ERR
    A --> ERR
```

**Diagram: UI Component mapping and data flow**

**Sources:** [src/evals/run.ts:19-19](), [src/evals/components/index.ts:1-6](), [AGENTS.md:21-21]()

### Key UI Features
*   **EvalProgress**: Renders a progress bar showing completion percentage [src/evals/components/index.ts:2]().
*   **EvalStats**: Displays real-time counts of correct vs. incorrect answers and elapsed time [src/evals/components/index.ts:4]().
*   **EvalRecentResults**: Shows a rolling list of the most recent evaluation outcomes [src/evals/components/index.ts:5]().

**Sources:** [src/evals/run.ts:19-19](), [src/evals/components/index.ts:1-6]()

---

## LangSmith Integration

The system integrates with LangSmith for persistent experiment tracking and deep inspection of agent traces [src/evals/run.ts:11-11]().

### Dataset and Experiment Management
1. **Dataset Initialization**: The runner checks for an existing dataset named `dexter-finance-eval` and creates it if missing [src/evals/run.ts:235-271]().
2. **Experiment Creation**: Each run is grouped under a unique `experimentName` formatted as `dexter-eval-[timestamp]` [src/evals/run.ts:274-274]().
3. **Run Logging**: For every question, the runner logs a run to LangSmith containing the question, agent output, reference answer, and the evaluator's score/comment [src/evals/run.ts:299-315]().

**Sources:** [src/evals/run.ts:11-12](), [src/evals/run.ts:235-315]()

---

## Troubleshooting

### Evaluator Failures
If the LLM-as-judge fails (e.g., due to rate limits or schema mismatch), the `correctnessEvaluator` catches the error and returns a score of `0` with the error message in the comment field to allow the rest of the suite to continue [src/evals/run.ts:204-210]().

### CSV Parsing
The `parseCSV` and `parseRow` functions are custom-built to handle complex financial data in the CSV, specifically multi-line quoted fields common in detailed financial answers [src/evals/run.ts:34-124]().

**Sources:** [src/evals/run.ts:34-124](), [src/evals/run.ts:204-210]()

---

# Page: LangSmith Integration

# LangSmith Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [env.example](env.example)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



## Purpose and Scope

This document details how Dexter integrates with LangSmith for evaluation tracking and observability. LangSmith provides persistent storage for evaluation datasets, run tracking, and experiment management, enabling analysis of agent performance over time.

The integration is primarily housed within the evaluation runner `src/evals/run.ts`, which orchestrates the execution of the `Agent` against a financial dataset and logs results for structured analysis.

**Sources:** [src/evals/run.ts:1-22](), [AGENTS.md:21-21](), [AGENTS.md:84-85]()

---

## Overview

LangSmith serves as the observability and tracking backend for Dexter's evaluation system. It stores three key pieces of information:

| Component | Description | Purpose |
|-----------|-------------|---------|
| **Datasets** | Collections of question/answer pairs | Version-controlled test sets for reproducible evaluation |
| **Runs** | Individual agent execution records | Detailed logs of inputs, outputs, timing, and evaluation scores |
| **Experiments** | Named groups of runs | Track performance across multiple evaluation sessions |

The integration is built on the `langsmith` npm package's `Client` class and operates during the evaluation lifecycle, wrapping the agent's `target` function and the LLM-as-judge `correctnessEvaluator`.

**Sources:** [src/evals/run.ts:11-12](), [src/evals/run.ts:143-154](), [src/evals/run.ts:172-211]()

---

## Configuration

### Environment Variables

LangSmith configuration is managed through environment variables defined in the project's `.env` file. These variables are loaded via `dotenv` at the start of the evaluation process.

| Variable | Purpose |
|----------|---------|
| `LANGSMITH_API_KEY` | Authentication token for LangSmith API |
| `LANGSMITH_ENDPOINT` | API endpoint URL (default: `https://api.smith.langchain.com`) |
| `LANGSMITH_PROJECT` | Default project for grouping runs (default: `dexter`) |
| `LANGSMITH_TRACING` | Set to `true` to enable automatic tracing of LangChain components |

**Sources:** [AGENTS.md:84-85](), [src/evals/run.ts:9-9](), [env.example:30-35](), [src/utils/env.ts:5-6]()

### Client Initialization

The evaluation runner initializes a LangSmith `Client` which automatically consumes the environment variables.

```typescript
// src/evals/run.ts
const client = new Client();
```

**Sources:** [src/evals/run.ts:11-11]()

---

## Dataset Management

### Dataset Structure

The system maps the `finance_agent.csv` file into LangSmith's internal representation. The `parseCSV` function handles multi-line quoted fields common in financial data.

```mermaid
graph TB
    subgraph "Code Entity Space (src/evals/run.ts)"
        CSV["finance_agent.csv"]
        Parse["parseCSV()"]
        ExampleType["interface Example"]
    end

    subgraph "Natural Language Space (LangSmith)"
        Dataset["LangSmith Dataset"]
        Inputs["Inputs: {question}"]
        Outputs["Outputs: {answer}"]
    end
    
    CSV --> Parse
    Parse --> ExampleType
    ExampleType -- "client.createExamples()" --> Dataset
    Dataset --> Inputs
    Dataset --> Outputs
```

**Diagram: Mapping Code Entities to LangSmith Dataset Structure**  
**Sources:** [src/evals/run.ts:25-28](), [src/evals/run.ts:34-57](), [src/evals/run.ts:220-222]()

### Dataset Naming Logic

The evaluation runner uses different naming strategies based on whether a sample is being run or a full evaluation:

| Run Type | Dataset Name Logic |
|----------|-------------------|
| **Full Run** | `dexter-finance-eval` |
| **Sampled Run** | `dexter-finance-eval-sample-{sampleSize}-{Date.now()}` |

**Sources:** [src/evals/run.ts:217-228]()

### Creation and Upload Flow

The runner checks for existing datasets to avoid duplication during full runs using the `Client` methods.

```mermaid
sequenceDiagram
    participant R as "runEvaluation() (src/evals/run.ts)"
    participant C as "Client (langsmith)"
    
    R->>C: readDataset({ datasetName })
    alt Dataset Exists
        C-->>R: dataset object
    else Dataset Missing
        R->>C: createDataset({ datasetName })
        R->>C: createExamples({ datasetId, inputs, outputs })
    end
```

**Diagram: Dataset Lifecycle in runEvaluation**  
**Sources:** [src/evals/run.ts:11-12](), [src/evals/run.ts:217-228]()

---

## Run Tracking and Evaluation

### The Target Function

The `target` function wraps the `Agent` class to provide a consistent interface for the LangSmith evaluator. It initializes the agent with `gpt-5.5` and a `maxIterations` limit of 10. It iterates through the `agent.run()` generator to capture the final `done` event.

**Sources:** [src/evals/run.ts:143-154](), [AGENTS.md:49-49](), [src/agent/agent.ts:1-78]()

### Correctness Evaluator (LLM-as-Judge)

Dexter uses an LLM-as-judge approach to score the agent's output against the reference answer.

- **Model:** `gpt-5.5` (via `ChatOpenAI`)
- **Output Schema:** `EvaluatorOutputSchema` (Zod object) containing `score` (0-1) and `comment` (string).
- **Logic:** Compares `actualAnswer` to `expectedAnswer`. It is instructed to prioritize core facts over minor wording differences.

**Sources:** [src/evals/run.ts:160-170](), [src/evals/run.ts:172-211]()

### Run Schema and Metadata

For every question processed, a "run" is logged to LangSmith containing:

| Field | Source |
|-------|--------|
| `inputs` | `inputs.question` |
| `outputs` | `outputs.answer` |
| `referenceOutputs` | `referenceOutputs.answer` |
| `evaluation` | `EvaluationResult` (key: 'correctness', score, comment) |

**Sources:** [src/evals/run.ts:25-28](), [src/evals/run.ts:172-211]()

---

## Integration Architecture

The following diagram illustrates the data flow from the local CSV dataset through the Agent and Evaluator into the LangSmith API.

```mermaid
flowchart TD
    subgraph "Local Execution (src/evals/run.ts)"
        Dataset["finance_agent.csv"]
        Runner["createEvaluationRunner()"]
        Target["target()"]
        AgentInstance["Agent (src/agent/agent.ts)"]
        Judge["correctnessEvaluator()"]
    end

    subgraph "External Services"
        LS["LangSmith API (Client)"]
        LLM["OpenAI (gpt-5.5)"]
    end

    Dataset --> Runner
    Runner -- "1. Initialize Dataset" --> LS
    Runner --> Target
    Target -- "2. Generate Answer" --> AgentInstance
    AgentInstance <--> LLM
    Target --> Judge
    Judge -- "3. Score Answer" --> LLM
    Judge --> Runner
    Runner -- "4. Log Run & Score" --> LS
```

**Diagram: End-to-End Evaluation and Logging Architecture**  
**Sources:** [src/evals/run.ts:143-154](), [src/evals/run.ts:172-211](), [src/evals/run.ts:217-218](), [src/agent/agent.ts:18-18]()

---

## Execution and Output

When the evaluation completes, the runner yields progress events to the `EvalApp` TUI component.

- **Experiment Name Format:** `dexter-eval-{timestamp}`
- **CLI Commands:**
    - Full: `bun run src/evals/run.ts`
    - Sampled: `bun run src/evals/run.ts --sample 10`

**Sources:** [src/evals/run.ts:5-6](), [AGENTS.md:34-34](), [src/evals/run.ts:19-20]()

### Summary of Key Code Entities

| Entity | Role | Definition |
|--------|------|------------|
| `Client` | LangSmith SDK client for API interaction | [src/evals/run.ts:11]() |
| `target` | Execution wrapper for the `Agent` | [src/evals/run.ts:143-154]() |
| `correctnessEvaluator` | LLM-as-judge implementation using `gpt-5.5` | [src/evals/run.ts:172-211]() |
| `createEvaluationRunner` | Main orchestration logic for dataset and run logging | [src/evals/run.ts:217-218]() |
| `Agent` | The core agent class being evaluated | [src/agent/agent.ts:18]() |

**Sources:** [src/evals/run.ts:11-218](), [src/agent/agent.ts:18-18]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cron/executor.ts](src/cron/executor.ts)
- [src/gateway/gateway.ts](src/gateway/gateway.ts)
- [src/gateway/heartbeat/suppression.ts](src/gateway/heartbeat/suppression.ts)
- [src/tools/search/x-search.test.ts](src/tools/search/x-search.test.ts)
- [src/tools/search/x-search.ts](src/tools/search/x-search.ts)

</details>



This document describes Dexter's integrations with external APIs and services. Dexter depends on multiple third-party services for LLM inference, institutional financial data retrieval, web search, and messaging gateways. The system implements a provider-agnostic architecture that abstracts these dependencies behind unified interfaces.

For specific details on financial data APIs, see [Financial Datasets API](#9.1). For web search integrations, see [Search APIs](#9.2). For the WhatsApp integration, see [WhatsApp Gateway Architecture](#9.3). For the background task system, see [Cron & Heartbeat System](#9.4).

---

## Integration Overview

Dexter integrates with five primary categories of external services:

| Category | Services | Purpose | Configuration |
|----------|----------|---------|---------------|
| **LLM Providers** | OpenAI, Anthropic, Google, xAI, OpenRouter, Ollama | Natural language inference, tool routing, and reasoning | API keys in `.env` |
| **Financial Data** | Financial Datasets API | SEC filings, income statements, stock/crypto prices, analyst estimates | `FINANCIAL_DATASETS_API_KEY` |
| **Web Search** | Exa, Perplexity, Tavily, X (Twitter) | General web search and real-time social sentiment | `EXASEARCH_API_KEY`, `X_BEARER_TOKEN`, etc. |
| **Messaging** | WhatsApp (via Baileys) | Mobile interface for interacting with the agent | `gateway.json` and session QR login [src/gateway/gateway.ts:10-11]() |
| **Observability** | LangSmith | Agent execution tracing and evaluation tracking | `LANGSMITH_API_KEY` |

### System Integration Map

The following diagram bridges high-level service concepts to the specific code entities responsible for managing them.

```mermaid
graph TB
    subgraph "Dexter Core"
        Agent["Agent class<br/>(src/agent/agent.ts)"]
        ToolExecutor["AgentToolExecutor<br/>(src/agent/tool-executor.ts)"]
    end

    subgraph "Data & Search Tools"
        FinAPI["api client<br/>(src/tools/finance/api.ts)"]
        SearchRouter["web_search router<br/>(src/tools/search/index.ts)"]
        XSearch["x_search tool<br/>(src/tools/search/x-search.ts)"]
    end

    subgraph "Interface Gateways"
        WAGateway["WhatsApp Gateway<br/>(src/gateway/gateway.ts)"]
        CronRunner["Cron Runner<br/>(src/cron/runner.ts)"]
        AgentRunner["runAgentForMessage<br/>(src/gateway/agent-runner.ts)"]
    end

    Agent --> ToolExecutor
    ToolExecutor --> FinAPI
    ToolExecutor --> SearchRouter
    ToolExecutor --> XSearch
    WAGateway --> AgentRunner
    AgentRunner --> Agent
    CronRunner --> AgentRunner
```

**Sources:** [src/gateway/gateway.ts:1-15](), [src/gateway/agent-runner.ts:12-24](), [src/cron/executor.ts:1-15](), [src/tools/search/x-search.ts:209-215]()

---

## Search & Social Integrations

Dexter utilizes a suite of search APIs to provide the agent with real-time information. Beyond traditional search engines like Exa and Tavily, Dexter integrates directly with the X (Twitter) API for social sentiment and breaking news.

### X (Twitter) Integration
The `x_search` tool allows the agent to perform three primary actions: `search` (recent tweets), `profile` (user timeline), and `thread` (conversation retrieval) [src/tools/search/x-search.ts:211-216](). It includes sophisticated handling for X's aggressive rate limits, implementing a wait-and-retry strategy based on the `x-rate-limit-reset` header [src/tools/search/x-search.ts:57-73]().

For details, see [Search APIs](#9.2).

---

## WhatsApp Gateway

The WhatsApp integration allows Dexter to function as a messaging bot. It uses the `Baileys` library to establish a socket connection and handles inbound messages via `handleInbound` in `src/gateway/gateway.ts` [src/gateway/gateway.ts:44-50]().

### Message Processing Flow
1. **Inbound & Gating**: Messages are received; for groups, the system checks for bot mentions via `isBotMentioned` before proceeding [src/gateway/gateway.ts:51-74]().
2. **Session Management**: Each chat is assigned a `sessionKey` to maintain conversation history [src/gateway/gateway.ts:77-93]().
3. **Typing Indicators**: The `startTypingLoop` maintains the "typing..." status on WhatsApp during long-running agent iterations [src/gateway/gateway.ts:99-117]().
4. **Outbound Verification**: Before replying, `assertOutboundAllowed` verifies the destination is permitted [src/gateway/gateway.ts:120-130]().

For details, see [WhatsApp Gateway Architecture](#9.3).

**Sources:** [src/gateway/gateway.ts:44-180](), [src/gateway/agent-runner.ts:12-24]()

---

## Cron & Heartbeat System

Dexter includes a background execution framework for scheduled tasks. This is primarily used for the **Heartbeat**, a periodic check that monitors market conditions or specific tickers.

### Execution & Suppression
- **Execution**: The `executeCronJob` function runs an isolated agent session to evaluate a specific monitoring task [src/cron/executor.ts:94-149]().
- **Suppression**: To avoid noise, the system uses `evaluateSuppression` to check for a `HEARTBEAT_OK_TOKEN` [src/gateway/heartbeat/suppression.ts:58-97](). If the agent finds nothing noteworthy, the message is suppressed and not sent to the user [src/cron/executor.ts:166-169]().
- **Scheduling**: Supports active hours (e.g., market hours) and specific timezones via `isWithinActiveHours` [src/cron/executor.ts:49-70]().

The following diagram shows the flow from a scheduled trigger to a WhatsApp notification:

```mermaid
graph LR
    [Cron Trigger] --> Executor["executeCronJob<br/>(src/cron/executor.ts)"]
    Executor --> Agent["Agent Run<br/>(isolated)"]
    Agent --> Eval["evaluateSuppression<br/>(suppression.ts)"]
    Eval -- "Alert Found" --> WA["sendMessageWhatsApp<br/>(whatsapp/index.ts)"]
    Eval -- "HEARTBEAT_OK" --> Log["Suppress Message"]
```

For details, see [Cron & Heartbeat System](#9.4).

**Sources:** [src/cron/executor.ts:94-197](), [src/gateway/heartbeat/suppression.ts:1-97]()

---

# Page: Financial Datasets API

# Financial Datasets API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/api.ts](src/tools/finance/api.ts)
- [src/tools/finance/fundamentals.ts](src/tools/finance/fundamentals.ts)
- [src/tools/finance/get-financials.ts](src/tools/finance/get-financials.ts)
- [src/tools/finance/get-market-data.ts](src/tools/finance/get-market-data.ts)
- [src/tools/finance/insider_trades.ts](src/tools/finance/insider_trades.ts)
- [src/tools/finance/segments.ts](src/tools/finance/segments.ts)

</details>



## Purpose and Scope

This page documents Dexter's integration with the Financial Datasets API (`financialdatasets.ai`), which provides institutional-grade market data including stock prices, cryptocurrency prices, financial statements, key ratios, company news, analyst estimates, insider trades, and SEC filings data. This integration serves as the primary data source for Dexter's financial research capabilities.

The integration is designed to provide structured data to the LLM while minimizing token usage through field stripping and intelligent caching. It also utilizes a "meta-tool" routing pattern to handle complex natural language queries by dispatching them to specific specialized financial tools.

**Sources:** [src/tools/finance/api.ts:4-6](), [src/tools/finance/fundamentals.ts:60-114](), [src/tools/finance/get-financials.ts:15-46]()

## API Client Architecture

The core integration is implemented in the `api` object, which provides a unified interface for all Financial Datasets API requests. The implementation handles caching, authentication, URL construction, error handling, and response parsing.

### API Call Flow

The following diagram illustrates the lifecycle of a request through the `api.get` method.

```mermaid
sequenceDiagram
    participant Tool as "Financial Tool"
    participant API_JS as "api.get()<br/>api.ts"
    participant Cache as "Cache Layer<br/>utils/cache.ts"
    participant Network as "executeRequest()<br/>api.ts"
    participant Remote as "financialdatasets.ai"
    
    Tool->>API_JS: "api.get(endpoint, params, options)"
    
    alt options.cacheable == true
        API_JS->>Cache: "readCache(endpoint, params, ttlMs)"
        Cache-->>API_JS: "Cached ApiResponse or null"
        Note over API_JS: If hit, return immediately
    end
    
    alt Cache miss or non-cacheable
        API_JS->>Network: "executeRequest(url, label, init)"
        Network->>Network: "getApiKey() from process.env"
        Network->>Remote: "fetch() with x-api-key"
        Remote-->>Network: "200 OK + JSON"
        Network-->>API_JS: "data (Record)"
        
        alt options.cacheable == true
            API_JS->>Cache: "writeCache(endpoint, params, data, url)"
        end
        
        API_JS-->>Tool: "{ data, url }"
    end
```

**Sources:** [src/tools/finance/api.ts:91-128](), [src/tools/finance/api.ts:50-89]()

### Shared Request Execution

All requests (GET and POST) flow through `executeRequest`, which centralizes:
1.  **Authentication**: Injects the `x-api-key` header retrieved via `getApiKey()` [src/tools/finance/api.ts:43-45,66]().
2.  **Logging**: Uses `logger` to track network errors, HTTP errors (non-200), and JSON parse failures [src/tools/finance/api.ts:72,78,84]().
3.  **Error Handling**: Throws descriptive errors containing the request `label` (generated by `describeRequest`) and the specific failure reason [src/tools/finance/api.ts:72,78,84]().

**Sources:** [src/tools/finance/api.ts:50-89]()

## Token Optimization (Field Stripping)

To manage the context window effectively, the API client includes `stripFieldsDeep`. This utility removes redundant or low-value fields from large financial payloads before they are returned to the LLM.

```typescript
export function stripFieldsDeep(value: unknown, fields: readonly string[]): unknown
```

The system uses specialized lists of fields to strip depending on the data type:
- **Insider Trades**: Strips `issuer` [src/tools/finance/insider_trades.ts:7,60]().
- **Financial Statements**: Strips `accession_number`, `currency`, and `period` from statements like Income Statements and Balance Sheets [src/tools/finance/fundamentals.ts:7,68,82]().
- **Financial Segments**: Strips `accession_number`, `currency`, and `period` [src/tools/finance/segments.ts:7,35]().

**Sources:** [src/tools/finance/api.ts:15-41](), [src/tools/finance/insider_trades.ts:7,60](), [src/tools/finance/fundamentals.ts:7,68,82,96,110](), [src/tools/finance/segments.ts:7,35]()

## Caching Strategy

The system uses a local file-based cache to avoid redundant network calls for immutable or slow-changing financial data.

### Cache Implementation

-   **TTL Enforcement**: `readCache` accepts an optional `ttlMs` (Time-To-Live). If the file age exceeds this value, the cache is ignored [src/tools/finance/api.ts:101]().
-   **Execution**: When calling `api.get`, tools specify if the result is `cacheable` and provide a `ttlMs` [src/tools/finance/api.ts:95,100]().

### Common TTL Values
| Constant | Value | Used In |
|----------|-------|---------|
| `TTL_1H` | 1 Hour | `get_insider_trades` [src/tools/finance/insider_trades.ts:5,58]() |
| `TTL_24H` | 24 Hours | `get_income_statements`, `get_balance_sheets`, `get_financial_segments` [src/tools/finance/fundamentals.ts:5,66](), [src/tools/finance/segments.ts:5,33]() |

**Sources:** [src/tools/finance/api.ts:91-128](), [src/tools/finance/insider_trades.ts:58](), [src/tools/finance/fundamentals.ts:66,80,94,108](), [src/tools/finance/segments.ts:33]()

## Intelligent Routing (Meta-Tools)

Dexter uses "meta-tools" to bridge natural language queries to specific API endpoints. These tools use an internal LLM call to resolve tickers, infer dates, and select the most efficient sub-tools.

### The `get_financials` Router
This tool handles fundamentals, ratios, and earnings. It routes to tools like `getIncomeStatements`, `getBalanceSheets`, and `getFinancialSegments` [src/tools/finance/get-financials.ts:60-73](). It uses `buildRouterPrompt` to guide the LLM in resolving tickers (e.g., Apple to AAPL) and inferring date ranges (e.g., "last quarter" to `report_period_gte`) [src/tools/finance/get-financials.ts:79-118]().

### The `get_market_data` Router
This tool handles prices, news, and activity. It routes to tools like `getStockPrice`, `getCryptoPriceSnapshot`, and `getInsiderTrades` [src/tools/finance/get-market-data.ts:63-76](). Similar to the financials router, it handles ticker resolution for both stocks and cryptocurrencies (e.g., Bitcoin to BTC) [src/tools/finance/get-market-data.ts:90-94]().

**Sources:** [src/tools/finance/get-financials.ts:129-147](), [src/tools/finance/get-market-data.ts:133-154](), [src/tools/finance/get-financials.ts:79-118](), [src/tools/finance/get-market-data.ts:82-122]()

## Core Financial Tools

Dexter implements several direct tools that wrap the Financial Datasets API endpoints.

| Tool Name | Endpoint | Description |
|-----------|----------|-------------|
| `get_income_statements` | `/financials/income-statements/` | Revenues, expenses, and net income [src/tools/finance/fundamentals.ts:60-72](). |
| `get_balance_sheets` | `/financials/balance-sheets/` | Assets, liabilities, and equity snapshot [src/tools/finance/fundamentals.ts:74-86](). |
| `get_cash_flow_statements` | `/financials/cash-flow-statements/` | Operating, investing, and financing cash flows [src/tools/finance/fundamentals.ts:88-100](). |
| `get_all_financial_statements` | `/financials/` | Returns all three statements in one call [src/tools/finance/fundamentals.ts:102-114](). |
| `get_financial_segments` | `/financials/segments/` | Revenue/metrics breakdown by product or geography [src/tools/finance/segments.ts:23-39](). |
| `get_insider_trades` | `/insider-trades/` | SEC Form 4 insider transactions [src/tools/finance/insider_trades.ts:43-64](). |
| `get_earnings` | N/A | EPS/revenue beat-miss and earnings surprises [src/tools/finance/get-financials.ts:57,67](). |

**Sources:** [src/tools/finance/fundamentals.ts:60-114](), [src/tools/finance/insider_trades.ts:43-64](), [src/tools/finance/segments.ts:23-39](), [src/tools/finance/get-financials.ts:57,67]()

## Data Mapping: Natural Language to Code Entities

This diagram bridges the gap between a user's intent and the specific code entities that interact with the Financial Datasets API.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q1["'Show me AAPL's recent balance sheet'"]
        Q2["'Has Elon Musk sold TSLA recently?'"]
        Q3["'Breakdown of Apple revenue by product'"]
    end

    subgraph "Meta-Tool Routers"
        RT_FIN["createGetFinancials"]
        RT_MKT["createGetMarketData"]
    end

    subgraph "Specialized Tools (Code Entity Space)"
        T_BS["get_balance_sheets"]
        T_IT["get_insider_trades"]
        T_SEG["get_financial_segments"]
    end

    subgraph "API Client"
        API_GET["api.get()"]
    end

    Q1 --> RT_FIN
    Q2 --> RT_MKT
    Q3 --> RT_FIN

    RT_FIN --> T_BS
    RT_FIN --> T_SEG
    RT_MKT --> T_IT

    T_BS --> API_GET
    T_IT --> API_GET
    T_SEG --> API_GET
    
    API_GET -->|"Endpoint: /financials/segments/"| FD_API["financialdatasets.ai"]
```

**Sources:** [src/tools/finance/get-financials.ts:129-147](), [src/tools/finance/get-market-data.ts:133-154](), [src/tools/finance/fundamentals.ts:74-86](), [src/tools/finance/segments.ts:23-39](), [src/tools/finance/insider_trades.ts:43-64]()

## Error Handling and Logging

The `executeRequest` function ensures that every failure is attributed to a specific tool call via the `label` parameter.

| Scenario | Log Level | Source of Detail |
|----------|-----------|------------------|
| Missing API Key | `warn` | `process.env` [src/tools/finance/api.ts:58]() |
| Network Timeout | `error` | `fetch` exception [src/tools/finance/api.ts:72]() |
| HTTP Error (e.g. 401, 404) | `error` | `response.status` [src/tools/finance/api.ts:78]() |
| Malformed JSON | `error` | `response.json()` catch [src/tools/finance/api.ts:84]() |

**Sources:** [src/tools/finance/api.ts:50-89]()

---

# Page: Search APIs

# Search APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/tools/search/exa.ts](src/tools/search/exa.ts)
- [src/tools/search/perplexity.ts](src/tools/search/perplexity.ts)
- [src/tools/search/tavily.ts](src/tools/search/tavily.ts)
- [src/tools/search/x-search.test.ts](src/tools/search/x-search.test.ts)
- [src/tools/search/x-search.ts](src/tools/search/x-search.ts)
- [src/tools/types.ts](src/tools/types.ts)

</details>



This document covers Dexter's integration with external web search providers (Exa, Perplexity, and Tavily) and social media search (X/Twitter) that enable the agent to retrieve current information from the web. These search tools provide the agent with access to real-time data beyond the training cutoff of the underlying LLM.

For browser-based web content extraction, see [Browser Tool](5.7). For financial data APIs, see [Financial Datasets API](9.1).

## Overview

Dexter integrates three web search providers through a unified `web_search` tool interface and a specialized `x_search` tool for social media intelligence. Each provider is implemented as a `DynamicStructuredTool` from LangChain, sharing a common schema but backed by different search APIs. The system uses conditional provider selection based on API key availability for general web search.

**Key Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `exaSearch` | [src/tools/search/exa.ts:25-43]() | Exa API integration using `ExaSearchResults` |
| `perplexitySearch` | [src/tools/search/perplexity.ts:51-89]() | Perplexity API integration using the `sonar` model |
| `tavilySearch` | [src/tools/search/tavily.ts:17-35]() | Tavily API integration using `TavilySearch` |
| `xSearchTool` | [src/tools/search/x-search.ts:236-281]() | Specialized tool for searching and fetching X/Twitter content |
| `parseSearchResults` | [src/tools/types.ts:19-53]() | Unified result parser for multiple provider formats |
| `formatToolResult` | [src/tools/types.ts:6-12]() | Formats results into a standardized JSON string with source URLs |

Sources: [src/tools/search/exa.ts:25-43](), [src/tools/search/perplexity.ts:51-89](), [src/tools/search/tavily.ts:17-35](), [src/tools/search/x-search.ts:236-281](), [src/tools/types.ts:1-53]()

## Search Tool Architecture

The following diagram shows how search tools are integrated into the Dexter agent system and how provider selection works:

```mermaid
graph TB
    Agent["Agent Core"]
    ToolRegistry["Tool Registry<br/>getToolRegistry()"]
    WebSearchTool["web_search<br/>DynamicStructuredTool"]
    XSearchTool["x_search<br/>DynamicStructuredTool"]
    
    subgraph "Provider Selection (Conditional)"
        ExaCheck{"EXASEARCH_API_KEY<br/>available?"}
        PerplexityCheck{"PERPLEXITY_API_KEY<br/>available?"}
        TavilyCheck{"TAVILY_API_KEY<br/>available?"}
    end
    
    subgraph "Search Provider Implementations"
        ExaSearch["exaSearch<br/>src/tools/search/exa.ts"]
        PerplexitySearch["perplexitySearch<br/>src/tools/search/perplexity.ts"]
        TavilySearch["tavilySearch<br/>src/tools/search/tavily.ts"]
        XSearch["xSearchTool<br/>src/tools/search/x-search.ts"]
    end
    
    subgraph "Integration Clients"
        ExaClient["ExaSearchResults<br/>@langchain/exa"]
        PerplexityClient["callPerplexity()<br/>Fetch API"]
        TavilyClient["TavilySearch<br/>@langchain/tavily"]
        XClient["xApiGet()<br/>X API v2"]
    end
    
    subgraph "External APIs"
        ExaAPI["Exa API<br/>exa.ai"]
        PerplexityAPI["Perplexity API<br/>api.perplexity.ai"]
        TavilyAPI["Tavily API<br/>tavily.com"]
        XAPI["X API<br/>api.x.com"]
    end
    
    subgraph "Result Processing"
        ParseResults["parseSearchResults()<br/>src/tools/types.ts"]
        FormatResult["formatToolResult()<br/>src/tools/types.ts"]
    end
    
    Agent --> ToolRegistry
    ToolRegistry --> WebSearchTool
    ToolRegistry --> XSearchTool
    
    WebSearchTool --> ExaCheck
    XSearchTool --> XSearch
    
    ExaCheck -->|Yes| ExaSearch
    ExaCheck -->|No| PerplexityCheck
    PerplexityCheck -->|Yes| PerplexitySearch
    PerplexityCheck -->|No| TavilyCheck
    TavilyCheck -->|Yes| TavilySearch
    
    ExaSearch --> ExaClient
    PerplexitySearch --> PerplexityClient
    TavilySearch --> TavilyClient
    XSearch --> XClient
    
    ExaClient --> ExaAPI
    PerplexityClient --> PerplexityAPI
    TavilyClient --> TavilyAPI
    XClient --> XAPI
    
    ExaClient --> ParseResults
    PerplexityClient --> FormatResult
    TavilyClient --> ParseResults
    XClient --> FormatResult
    
    ParseResults --> FormatResult
    FormatResult --> Agent
```

Sources: [src/tools/search/exa.ts:25-43](), [src/tools/search/perplexity.ts:51-89](), [src/tools/search/tavily.ts:17-35](), [src/tools/search/x-search.ts:49-81](), [src/tools/types.ts:19-53]()

## Provider Selection Strategy

Dexter uses a priority-based provider selection mechanism for the generic `web_search` tool. The system checks for API key availability in environment variables and selects the first available provider in this order:

1. **Exa** (`EXASEARCH_API_KEY`) - Preferred provider for high-quality semantic search [README.md:106]().
2. **Perplexity** (`PERPLEXITY_API_KEY`) - Fallback providing grounded, citation-backed answers [src/tools/search/perplexity.ts:25-28]().
3. **Tavily** (`TAVILY_API_KEY`) - Final fallback option for search results [README.md:107]().

This conditional logic ensures that at least one search provider is available while allowing users to prioritize their preferred service based on API key configuration.

## Common Tool Interface

All search providers implement consistent tool interfaces to ensure predictability for the agent.

### Web Search Interface
| Property | Value |
|----------|-------|
| `name` | `"web_search"` |
| `description` | "Search the web for current information on any topic..." [src/tools/search/exa.ts:27-28]() |
| Schema | `{ query: string }` [src/tools/search/exa.ts:29-31]() |
| Return Type | `string` (JSON-formatted `ToolResult`) |

### X (Twitter) Search Interface
| Property | Value |
|----------|-------|
| `name` | `"x_search"` |
| `description` | "Search X (Twitter) for real-time discussions, sentiment, and news..." [src/tools/search/x-search.ts:239-242]() |
| Commands | `search`, `profile`, `thread` [src/tools/search/x-search.ts:212-216]() |

Sources: [src/tools/search/x-search.ts:211-234](), [src/tools/search/exa.ts:25-31](), [src/tools/search/perplexity.ts:51-57]()

## Search Request Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Tool as "web_search / x_search Tool"
    participant Provider as "Provider Implementation"
    participant API as "External API"
    participant Parser as "parseSearchResults() / Custom Map"
    participant Formatter as "formatToolResult()"
    
    Agent->>Tool: invoke({query: "string", ...})
    
    Tool->>Provider: func(input)
    Provider->>API: HTTP Request / Client Invoke
    API-->>Provider: Raw Response
    
    alt Standard Provider (Exa/Tavily)
        Provider->>Parser: parseSearchResults(result)
        Parser-->>Provider: {parsed, urls}
    else Perplexity / X
        Provider->>Provider: Map citations & choices / parseTweets()
    end
    
    Provider->>Formatter: formatToolResult(data, urls)
    Formatter-->>Tool: JSON string {data, sourceUrls}
    
    Tool-->>Agent: Formatted result string
```

Sources: [src/tools/search/exa.ts:32-42](), [src/tools/search/perplexity.ts:58-82](), [src/tools/search/tavily.ts:24-34](), [src/tools/search/x-search.ts:245-280](), [src/tools/types.ts:6-53]()

## Exa Search Integration

The Exa integration uses the `@langchain/exa` package with lazy initialization.

**Implementation Details:**
- **Client:** `ExaSearchResults` from `@langchain/exa` [src/tools/search/exa.ts:17-20]()
- **Configuration:** `{ numResults: 5, highlights: true }` [src/tools/search/exa.ts:19]()
- **Lazy Init:** `getExaTool()` initializes on first use to prevent errors if the API key is missing during startup [src/tools/search/exa.ts:11-23]()
- **Type Handling:** Includes a workaround for incompatible private fields between `exa-js` versions [src/tools/search/exa.ts:14-18]().

## Perplexity Search Integration

Perplexity is integrated via a direct `fetch` call to the `sonar` model, returning grounded natural language answers.

**Implementation Details:**
- **API URL:** `https://api.perplexity.ai/chat/completions` [src/tools/search/perplexity.ts:6]()
- **Model:** `sonar` [src/tools/search/perplexity.ts:7]()
- **Data Mapping:** Manually extracts `choices[0].message.content` and `citations` from the completion response [src/tools/search/perplexity.ts:61-72]().

## X (Twitter) Search Integration

The `x_search` tool interacts with the X API v2 to retrieve real-time social data. It supports three distinct commands: `search`, `profile`, and `thread`.

**Key Features:**
- **Rate Limit Handling:** Detects `429` status and calculates wait time from `x-rate-limit-reset` header, with up to 3 retries [src/tools/search/x-search.ts:57-73]().
- **Time Parsing:** `parseSince` converts shorthand strings like "1h" or "3d" into ISO 8601 timestamps [src/tools/search/x-search.ts:119-134]().
- **Pagination:** `searchTweets` supports multi-page fetching (up to 5 pages) with a `350ms` delay between requests [src/tools/search/x-search.ts:145-171]().

Sources: [src/tools/search/x-search.ts:5-207]()

## Result Parsing and Formatting

The `parseSearchResults` function provides unified parsing for multiple provider response formats, while `formatToolResult` creates a consistent output structure.

### Result Parsing Logic

```mermaid
flowchart TD
    Start["parseSearchResults(result)"]
    CheckString{"result is<br/>string?"}
    ParseJSON["Try JSON.parse()"]
    ParseFail["Use string as-is"]
    
    CheckShape{"Result shape?"}
    Shape1["Shape 1 (Exa):<br/>{results: [{url}]}"]
    Shape2["Shape 2 (Tavily):<br/>[{url}]"]
    
    ExtractURLs1["Extract URLs from<br/>results array"]
    ExtractURLs2["Extract URLs from<br/>direct array"]
    
    Return["Return {parsed, urls}"]
    
    Start --> CheckString
    CheckString -->|Yes| ParseJSON
    CheckString -->|No| CheckShape
    ParseJSON -->|Success| CheckShape
    ParseJSON -->|Fail| ParseFail
    ParseFail --> CheckShape
    
    CheckShape -->|Object with results| Shape1
    CheckShape -->|Array| Shape2
    
    Shape1 --> ExtractURLs1
    Shape2 --> ExtractURLs2
    
    ExtractURLs1 --> Return
    ExtractURLs2 --> Return
```

**Supported Response Formats:**

| Format | Provider | Structure |
|--------|----------|-----------|
| Exa Format | Exa | `{ results: [{ url: string, ... }] }` [src/tools/types.ts:37-44]() |
| Tavily Format | Tavily | `[{ url: string, ... }]` [src/tools/types.ts:46-50]() |

### Result Formatting

The `formatToolResult` function creates a standardized JSON output containing `data` and `sourceUrls`:
[src/tools/types.ts:6-12]()

## Error Handling

All search tool implementations include comprehensive error handling with provider-specific logging:

* **Exa:** Catches errors and logs with `[Exa API]` prefix [src/tools/search/exa.ts:37-41]().
* **Perplexity:** Catches errors and logs with `[Perplexity API]` prefix [src/tools/search/perplexity.ts:83-87]().
* **Tavily:** Catches errors and logs with `[Tavily API]` prefix [src/tools/search/tavily.ts:29-33]().
* **X/Twitter:** `xApiGet` handles `429` rate limits with exponential backoff logic and throws on non-ok responses [src/tools/search/x-search.ts:57-78]().

Sources: [src/tools/search/exa.ts:37-41](), [src/tools/search/perplexity.ts:83-87](), [src/tools/search/tavily.ts:29-33](), [src/tools/search/x-search.ts:57-78]()

---

# Page: WhatsApp Gateway Architecture

# WhatsApp Gateway Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cron/executor.ts](src/cron/executor.ts)
- [src/gateway/access-control.test.ts](src/gateway/access-control.test.ts)
- [src/gateway/access-control.ts](src/gateway/access-control.ts)
- [src/gateway/channels/index.ts](src/gateway/channels/index.ts)
- [src/gateway/channels/manager.ts](src/gateway/channels/manager.ts)
- [src/gateway/channels/types.ts](src/gateway/channels/types.ts)
- [src/gateway/channels/whatsapp/auth-store.ts](src/gateway/channels/whatsapp/auth-store.ts)
- [src/gateway/channels/whatsapp/inbound.ts](src/gateway/channels/whatsapp/inbound.ts)
- [src/gateway/channels/whatsapp/outbound.ts](src/gateway/channels/whatsapp/outbound.ts)
- [src/gateway/channels/whatsapp/reconnect.test.ts](src/gateway/channels/whatsapp/reconnect.test.ts)
- [src/gateway/config.ts](src/gateway/config.ts)
- [src/gateway/gateway.ts](src/gateway/gateway.ts)
- [src/gateway/heartbeat/suppression.ts](src/gateway/heartbeat/suppression.ts)
- [src/gateway/routing/resolve-route.test.ts](src/gateway/routing/resolve-route.test.ts)
- [src/gateway/sessions/store.test.ts](src/gateway/sessions/store.test.ts)
- [src/gateway/sessions/store.ts](src/gateway/sessions/store.ts)

</details>



This document describes the technical architecture of the WhatsApp Gateway, which enables Dexter to send and receive messages through the WhatsApp messaging platform. The gateway implements access control policies, message routing, session management, and integration with the Baileys WhatsApp Web protocol library.

For information about setting up and using the gateway, see [WhatsApp Gateway](#2.5). For the agent orchestration system that processes gateway messages, see [Agent Orchestrator](#4.1).

## System Overview

The WhatsApp Gateway is a standalone service that runs independently of the CLI, monitoring WhatsApp messages and routing them to agent sessions. It implements strict access control policies to prevent unauthorized use and supports both direct messages and group chats.

**Architecture Layers**

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["CLI Entry<br/>src/gateway/index.ts<br/>run()"]
    end
    
    subgraph "Gateway Service"
        Gateway["Gateway Service<br/>src/gateway/gateway.ts<br/>handleInbound()"]
        Runner["Agent Runner<br/>src/gateway/agent-runner.ts<br/>runAgentForMessage()"]
    end
    
    subgraph "Channel Layer"
        Manager["Channel Manager<br/>src/gateway/channels/manager.ts"]
        Plugin["WhatsApp Plugin<br/>src/gateway/channels/whatsapp/plugin.ts"]
    end
    
    subgraph "WhatsApp Protocol"
        Monitor["Inbox Monitor<br/>src/gateway/channels/whatsapp/inbound.ts<br/>monitorWebInbox()"]
        Session["WaSocket<br/>src/gateway/channels/whatsapp/session.ts"]
        Baileys["@whiskeysockets/baileys<br/>WhatsApp Web Protocol"]
    end
    
    subgraph "Access Control"
        ACL["Access Control<br/>src/gateway/access-control.ts<br/>checkInboundAccessControl()"]
        Pairing["Pairing System<br/>recordPairingRequest()"]
        Config["Gateway Config<br/>src/gateway/config.ts<br/>loadGatewayConfig()"]
    end
    
    subgraph "Scheduled Tasks"
        Cron["Cron Runner<br/>src/cron/runner.ts"]
        Executor["Cron Executor<br/>src/cron/executor.ts<br/>executeCronJob()"]
        Suppression["Suppression Logic<br/>src/gateway/heartbeat/suppression.ts"]
    end
    
    subgraph "Storage"
        Sessions["Session Store<br/>src/gateway/sessions/store.ts<br/>upsertSessionMeta()"]
        AuthStore["Auth Store<br/>src/gateway/channels/whatsapp/auth-store.ts"]
        DebugLog["Debug Logs<br/>~/.dexter/gateway-debug.log"]
    end
    
    CLI --> Gateway
    Gateway --> Manager
    Manager --> Plugin
    Plugin --> Monitor
    Monitor --> Session
    Session --> Baileys
    
    Monitor --> ACL
    ACL --> Pairing
    ACL --> Config
    
    Gateway --> Runner
    Gateway --> DebugLog
    
    Cron --> Executor
    Executor --> Runner
    Executor --> Suppression
    
    Runner --> Sessions
    Monitor --> AuthStore
```

Sources: [src/gateway/gateway.ts:1-13](), [src/gateway/agent-runner.ts:74-150](), [src/gateway/channels/whatsapp/outbound.ts:93-111](), [src/cron/executor.ts:94-153]()

## Core Components

### Gateway Service

The gateway service orchestrates the channel manager, WhatsApp plugin, and message handling pipeline. It provides service lifecycle management through the `GatewayService` type [src/gateway/gateway.ts:34-37]().

**Key Responsibilities:**
- Load gateway configuration via `loadGatewayConfig()` [src/gateway/config.ts:139-177]().
- Initialize WhatsApp plugin with message callback.
- Provide service lifecycle management (`stop`, `snapshot`) [src/gateway/gateway.ts:34-37]().

The gateway service returns a `GatewayService` interface:

| Method | Description |
|--------|-------------|
| `stop()` | Gracefully shut down all channel connections |
| `snapshot()` | Get current status of all accounts (accountId, running, connected) |

Sources: [src/gateway/gateway.ts:34-37](), [src/gateway/config.ts:139-177]()

### Message Handler

The `handleInbound()` function in `src/gateway/gateway.ts` processes each incoming WhatsApp message through a multi-stage pipeline:

```mermaid
sequenceDiagram
    participant WA as "WhatsApp"
    participant Handler as "handleInbound()"
    participant ACL as "assertOutboundAllowed()"
    participant Route as "resolveRoute()"
    participant Store as "upsertSessionMeta()"
    participant Loop as "Typing Loop"
    participant Agent as "runAgentForMessage()"
    participant Send as "sendMessageWhatsApp()"
    
    WA->>Handler: "inbound message"
    Handler->>Handler: "debugLog message preview"
    Handler->>Route: "resolve route"
    Route-->>Handler: "{ agentId, sessionKey, accountId }"
    Handler->>Store: "upsert session metadata"
    
    Handler->>ACL: "verify destination allowed"
    ACL-->>Handler: "{ toJid, recipientE164 }"
    
    Handler->>Loop: "startTypingLoop()"
    Note over Loop: "sendComposing() every 5s"
    
    Handler->>Agent: "process query"
    Agent-->>Handler: "answer"
    
    Handler->>Loop: "stopTypingLoop()"
    Handler->>Handler: "cleanMarkdownForWhatsApp()"
    Handler->>Send: "send reply"
    Send->>WA: "deliver message"
```

**Defense-in-Depth Outbound Validation:**

Before sending any message, the handler calls `assertOutboundAllowed()` [src/gateway/gateway.ts:124]() to verify the destination is permitted. This prevents accidental message delivery to unauthorized recipients even if earlier access control checks are bypassed.

**Markdown Cleanup:**

The `cleanMarkdownForWhatsApp()` function transforms markdown formatting into WhatsApp-compatible syntax, such as converting `**text**` to `*text*` [src/gateway/gateway.ts:187]().

**Typing Indicator:**

The handler maintains a typing indicator loop that refreshes every 5 seconds (`TYPING_INTERVAL_MS = 5000`) during agent processing [src/gateway/gateway.ts:96-109]().

Sources: [src/gateway/gateway.ts:44-200](), [src/gateway/channels/whatsapp/outbound.ts:57-91]()

## Access Control System

The gateway implements a multi-layered access control system to prevent unauthorized use. The core logic is in `checkInboundAccessControl()` [src/gateway/access-control.ts:95-252]().

**Access Control Decision Tree:**

```mermaid
graph TB
    Start["checkInboundAccessControl()"] --> SelfChat{"isSelfChatMode()?<br/>allowFrom = [user's phone]"}
    
    SelfChat -->|Yes| IsGroup1{"message.group?"}
    IsGroup1 -->|Yes| Block1["DENY<br/>group_blocked_self_chat_mode"]
    IsGroup1 -->|No| IsSelfSender{"sender === selfE164?"}
    IsSelfSender -->|No| Block2["DENY<br/>sender_not_self_in_self_chat_mode"]
    IsSelfSender -->|Yes| Allow1["ALLOW<br/>isSelfChat=true"]
    
    SelfChat -->|No| IsGroup2{"message.group?"}
    
    IsGroup2 -->|Yes| GroupPolicy{"groupPolicy?"}
    GroupPolicy -->|disabled| Block3["DENY<br/>group_policy_not_permissive"]
    GroupPolicy -->|open| Allow2["ALLOW<br/>shouldMarkRead=true"]
    GroupPolicy -->|allowlist| CheckGroupList{"sender in groupAllowFrom<br/>or '*'?"}
    CheckGroupList -->|No| Block4["DENY<br/>group_sender_not_allowlisted"]
    CheckGroupList -->|Yes| Allow3["ALLOW<br/>shouldMarkRead=true"]
    
    IsGroup2 -->|No| DmPolicy{"dmPolicy?"}
    DmPolicy -->|disabled| Block5["DENY<br/>dm_policy_disabled"]
    DmPolicy -->|open| Allow4["ALLOW<br/>shouldMarkRead=true"]
    DmPolicy -->|allowlist| CheckDmList{"sender in allowFrom<br/>or '*'?"}
    DmPolicy -->|pairing| CheckDmListPair{"sender in allowFrom?"}
    
    CheckDmList -->|No| Block6["DENY<br/>dm_sender_not_allowlisted"]
    CheckDmList -->|Yes| Allow5["ALLOW<br/>shouldMarkRead=true"]
    
    CheckDmListPair -->|No| SendPairing["recordPairingRequest()<br/>reply with pairing code"]
    SendPairing --> Block7["DENY<br/>dm_sender_not_allowlisted"]
    CheckDmListPair -->|Yes| Allow6["ALLOW<br/>shouldMarkRead=true"]
```

Sources: [src/gateway/access-control.ts:95-252](), [src/gateway/utils.ts:4]()

### Self-Chat Mode

Self-chat mode is automatically enabled when `allowFrom` contains the user's own phone number. In this mode:
- **Blocks all group messages** [src/gateway/access-control.ts:135-143]().
- **Blocks all direct messages** from numbers other than the user's own phone [src/gateway/access-control.ts:148-155]().

### Pairing System

The pairing system allows unknown senders to request access by receiving a 6-digit pairing code. When `dmPolicy: 'pairing'` is configured:

1. Unknown sender sends a message.
2. System calls `recordPairingRequest()` [src/gateway/access-control.ts:49-64]().
3. System generates 6-digit code via `createPairingCode()` [src/gateway/access-control.ts:45-47]().
4. System stores pairing request in `.dexter/pairing/whatsapp.json` [src/gateway/access-control.ts:17-22]().

Sources: [src/gateway/access-control.ts:45-85]()

## Outbound Message Flow

### Outbound Validation

Before sending any message, `assertOutboundAllowed()` validates the destination [src/gateway/channels/whatsapp/outbound.ts:57-91]():

```mermaid
graph TB
    Start["assertOutboundAllowed({ to, accountId })"] --> LoadConfig["loadGatewayConfig()"]
    LoadConfig --> GetAccount["resolveWhatsAppAccount(cfg, accountId)"]
    GetAccount --> NormalizeJid["toWhatsappJid(to)"]
    
    NormalizeJid --> IsGroup{"toJid.endsWith('@g.us')?"}
    IsGroup -->|Yes| BlockGroup["THROW: group destinations<br/>disabled in strict self-chat mode"]
    
    IsGroup -->|No| ExtractPhone["extractE164FromJid(toJid)"]
    ExtractPhone --> ValidPhone{"recipientE164 valid?"}
    ValidPhone -->|No| BlockInvalid["THROW: invalid recipient JID"]
    
    ValidPhone -->|Yes| GetExplicit["explicitAllowedRecipients =<br/>account.allowFrom<br/>.filter(e => e !== '*')"]
    GetExplicit --> HasExplicit{"explicitAllowedRecipients.length > 0?"}
    HasExplicit -->|No| BlockEmpty["THROW: no explicit allowFrom<br/>recipient configured"]
    
    HasExplicit -->|Yes| InList{"recipientE164 in<br/>explicitAllowedRecipients?"}
    InList -->|No| BlockNotInList["THROW: not in allowFrom"]
    InList -->|Yes| Return["RETURN { toJid, recipientE164 }"]
```

**Strict Outbound Policy:**
- **Groups are blocked** if `groupPolicy` is disabled [src/gateway/channels/whatsapp/outbound.ts:67-69]().
- **Wildcard `*` is ignored** for outbound [src/gateway/channels/whatsapp/outbound.ts:80-82]().
- **Empty allowlist blocks all outbound** [src/gateway/channels/whatsapp/outbound.ts:83-85]().

Sources: [src/gateway/channels/whatsapp/outbound.ts:57-91]()

### Sending Messages

The `sendMessageWhatsApp()` function sends messages through the active WhatsApp socket [src/gateway/channels/whatsapp/outbound.ts:93-111](). It uses `getActive(accountId)` to retrieve the connected `WaSocket` [src/gateway/channels/whatsapp/outbound.ts:34-46]().

Sources: [src/gateway/channels/whatsapp/outbound.ts:34-46](), [src/gateway/channels/whatsapp/outbound.ts:93-111]()

## Agent Execution & Routing

### Agent Runner

The `runAgentForMessage()` function in `src/gateway/agent-runner.ts` manages the agent lifecycle for a gateway message. It supports message queueing and isolated sessions [src/gateway/agent-runner.ts:74-150]().

**Concurrency & Serialization:**
- Per-session turns are serialized using a `tail` promise [src/gateway/agent-runner.ts:142-145]().
- Multiple sessions can run concurrently.
- If an agent is already running for a session, new messages are enqueued via `enqueueForSession()` [src/gateway/agent-runner.ts:44-57]().

Sources: [src/gateway/agent-runner.ts:74-150](), [src/gateway/agent-runner.ts:15-30]()

### Group Context & Mentions

Dexter can participate in group chats, responding only when @-mentioned [src/gateway/gateway.ts:54-61]().
- **History Buffering:** Non-mention messages are buffered for context using `recordGroupMessage()` [src/gateway/gateway.ts:65-70]().
- **Context Injection:** When mentioned, the buffered history is formatted into the query via `formatGroupHistoryContext()` [src/gateway/gateway.ts:140-145]().

Sources: [src/gateway/gateway.ts:51-74](), [src/gateway/gateway.ts:134-157]()

## Scheduled Tasks & Heartbeats

The gateway integrates with a cron-based execution system for scheduled financial research tasks.

### Cron Execution Loop
Scheduled jobs are processed by `executeCronJob()` in `src/cron/executor.ts`. This flow includes:
1. **Target Selection:** Finding the most recent active WhatsApp session to deliver alerts using `findTargetSession()` [src/cron/executor.ts:81-88]().
2. **Isolated Execution:** Running the agent in an `isolatedSession` to minimize token usage and avoid context pollution [src/cron/executor.ts:147]().
3. **Suppression Logic:** Using `evaluateSuppression()` to determine if an agent's response is a "no-action" heartbeat or a duplicate of a recent alert [src/gateway/heartbeat/suppression.ts:58-97]().

### Heartbeat Suppression
To prevent alert fatigue, the system suppresses messages that:
- Contain only the `HEARTBEAT_OK` token [src/gateway/heartbeat/suppression.ts:69-72]().
- Match "no action needed" linguistic patterns defined in `NO_ACTION_PATTERNS` [src/gateway/heartbeat/suppression.ts:43-53]().
- Are exact duplicates of a message sent within the last 24 hours (`DUPLICATE_WINDOW_MS`) [src/gateway/heartbeat/suppression.ts:16](), [src/gateway/heartbeat/suppression.ts:86-94]().

Sources: [src/cron/executor.ts:94-197](), [src/gateway/heartbeat/suppression.ts:1-97]()

## LID Resolution

For direct chats, the gateway attempts to resolve LID JIDs (used by WhatsApp internally) to standard phone JIDs to ensure reliable replies and consistent access control [src/gateway/channels/whatsapp/inbound.ts:182-192](). It uses the `signalRepository.lidMapping` provided by the Baileys library [src/gateway/channels/whatsapp/inbound.ts:138-142]().

Sources: [src/gateway/channels/whatsapp/inbound.ts:138-142](), [src/gateway/channels/whatsapp/inbound.ts:182-192]()

---

# Page: Cron & Heartbeat System

# Cron & Heartbeat System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [src/cron/executor.ts](src/cron/executor.ts)
- [src/cron/heartbeat-migration.ts](src/cron/heartbeat-migration.ts)
- [src/cron/runner.ts](src/cron/runner.ts)
- [src/cron/schedule.ts](src/cron/schedule.ts)
- [src/cron/store.ts](src/cron/store.ts)
- [src/cron/types.ts](src/cron/types.ts)
- [src/gateway/gateway.ts](src/gateway/gateway.ts)
- [src/gateway/heartbeat/index.ts](src/gateway/heartbeat/index.ts)
- [src/gateway/heartbeat/prompt.ts](src/gateway/heartbeat/prompt.ts)
- [src/gateway/heartbeat/suppression.ts](src/gateway/heartbeat/suppression.ts)
- [src/tools/cron/cron-tool.ts](src/tools/cron/cron-tool.ts)
- [src/tools/heartbeat/heartbeat-tool.ts](src/tools/heartbeat/heartbeat-tool.ts)

</details>



The Cron & Heartbeat system provides Dexter with the capability to perform autonomous, scheduled financial research and monitoring. It allows the agent to "wake up" independently of user interaction to check market conditions, follow up on price targets, or perform routine tasks, delivering results directly to the user via the WhatsApp gateway.

## System Architecture

The system is built on a decoupled architecture where a centralized runner manages job schedules and an executor handles isolated agent invocation and message delivery.

### Core Components

| Component | File | Responsibility |
|:---|:---|:---|
| **Cron Runner** | [src/cron/runner.ts:24-122]() | The main event loop that wakes up to execute due jobs. |
| **Cron Executor** | [src/cron/executor.ts:94-197]() | Handles the logic of running an agent for a job and processing the output. |
| **Cron Store** | [src/cron/store.ts:15-48]() | Manages persistence of scheduled jobs in `jobs.json`. |
| **Schedule Engine** | [src/cron/schedule.ts:10-51]() | Calculates the next execution time based on intervals or cron expressions. |
| **Suppression Engine** | [src/gateway/heartbeat/suppression.ts:58-97]() | Filters "noisy" agent responses to ensure users only receive meaningful alerts. |
| **Heartbeat Migration** | [src/cron/heartbeat-migration.ts:17-92]() | Ensures the legacy heartbeat configuration is migrated to the new Cron system. |

### Data Flow: Cron Execution
This diagram shows how a scheduled job transitions from the scheduler to an active agent run and finally to a WhatsApp notification.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CR["startCronRunner (src/cron/runner.ts)"]
        LCS["loadCronStore (src/cron/store.ts)"]
        ECJ["executeCronJob (src/cron/executor.ts)"]
        RAM["runAgentForMessage (src/gateway/agent-runner.ts)"]
        ES["evaluateSuppression (src/gateway/heartbeat/suppression.ts)"]
        SMW["sendMessageWhatsApp (src/gateway/channels/whatsapp/index.ts)"]
    end

    CR -->|"Ticks every 60s or on next job"| LCS
    LCS -->|"Identifies due jobs"| ECJ
    ECJ -->|"Spawns isolated agent"| RAM
    RAM -->|"Returns answer"| ES
    ES -->|"If not suppressed"| SMW
```
Sources: [src/cron/runner.ts:24-84](), [src/cron/executor.ts:94-179](), [src/cron/store.ts:15-29]()

## Cron Job Lifecycle

Jobs are stored in a centralized `jobs.json` file managed by the `CronStore` [src/cron/store.ts:7-13](). Each job contains a schedule, a payload (the agent prompt), and a fulfillment mode.

### Schedule Types
Dexter supports three scheduling mechanisms via the `CronSchedule` type [src/cron/types.ts:7]():
1.  **At**: A one-shot execution at a specific ISO-8601 timestamp [src/cron/types.ts:3]().
2.  **Every**: Recurring execution at a fixed millisecond interval (minimum 60s) [src/cron/types.ts:4]().
3.  **Cron**: Standard cron expressions with optional timezone support [src/cron/types.ts:5]().

### Fulfillment Modes
Fulfillment modes determine what happens to a job after it successfully delivers an alert:
*   **keep**: The job remains enabled and continues on its schedule [src/cron/types.ts:20]().
*   **once**: The job is automatically disabled after the first non-suppressed alert is delivered [src/cron/executor.ts:186-193]().
*   **ask**: The agent is instructed to ask the user if monitoring should continue [src/cron/executor.ts:133-135]().

Sources: [src/cron/types.ts:1-64](), [src/cron/executor.ts:133-193](), [src/cron/schedule.ts:10-51]()

## The Heartbeat System

The "Heartbeat" is a specialized cron job designed for general portfolio and market monitoring. It is driven by a user-editable markdown file: `.dexter/HEARTBEAT.md` [src/tools/heartbeat/heartbeat-tool.ts:10]().

### Heartbeat Management Tool
Users interact with the heartbeat via the `heartbeatTool`, which allows viewing and updating the monitoring checklist [src/tools/heartbeat/heartbeat-tool.ts:83-87](). When the checklist is updated, the system:
1.  Enables the heartbeat in the gateway configuration if it was disabled [src/tools/heartbeat/heartbeat-tool.ts:48-61]().
2.  Syncs the content of `HEARTBEAT.md` into the message payload of the "Heartbeat" cron job via `syncHeartbeatCronJob` [src/tools/heartbeat/heartbeat-tool.ts:66-81]().

### Heartbeat Suppression Logic
To prevent spamming the user with "No changes" messages, the system uses a suppression engine [src/gateway/heartbeat/suppression.ts:58-61](). It specifically looks for a `HEARTBEAT_OK` token which indicates the agent found nothing noteworthy [src/gateway/heartbeat/suppression.ts:1-7]().

```mermaid
graph TD
    subgraph "Logic Flow"
        A["Agent Answer"] --> B{"Is Empty?"}
        B -- "Yes" --> S["Suppress (Reason: empty)"]
        B -- "No" --> C{"Is HEARTBEAT_OK?"}
        C -- "Yes" --> S["Suppress (Reason: ok-token)"]
        C -- "No" --> D{"Matches No-Action Pattern?"}
        D -- "Yes" --> S["Suppress (Reason: no-action)"]
        D -- "No" --> E{"Duplicate (24h)?"}
        E -- "Yes" --> S["Suppress (Reason: duplicate)"]
        E -- "No" --> P["Deliver Message"]
    end

    subgraph "Code Symbols"
        HEARTBEAT_OK_TOKEN["HEARTBEAT_OK_TOKEN (suppression.ts)"]
        ESUP["evaluateSuppression (suppression.ts)"]
        NAP["NO_ACTION_PATTERNS (suppression.ts)"]
        DWM["DUPLICATE_WINDOW_MS (suppression.ts)"]
    end
```
Sources: [src/gateway/heartbeat/suppression.ts:1-97](), [src/tools/heartbeat/heartbeat-tool.ts:13-34](), [src/cron/executor.ts:157-168]()

## Execution Environment

Cron jobs run in an **Isolated Session**. Unlike standard user interactions, cron executions set `isolatedSession: true` [src/cron/executor.ts:147](), which creates a fresh context for the agent run under a unique session key (e.g., `cron:jobId`) [src/cron/executor.ts:142]().

### Active Hours & Timezones
Jobs can be restricted to specific windows (e.g., NYSE trading hours) using the `ActiveHours` configuration [src/cron/types.ts:11-16](). The `isWithinActiveHours` function checks these bounds, supporting IANA timezones and specific days of the week [src/cron/executor.ts:49-70]().

### Error Handling and Backoff
If a job fails due to API errors, the system applies a backoff schedule defined in `BACKOFF_SCHEDULE_MS` [src/cron/executor.ts:26-32]():
*   **1st error**: 30 seconds
*   **2nd error**: 1 minute
*   **3rd error**: 5 minutes
*   **4th error**: 15 minutes
*   **5th+ error**: 60 minutes

If a job fails to schedule correctly 3 consecutive times, it is disabled via `SCHEDULE_ERROR_DISABLE_THRESHOLD` [src/cron/executor.ts:35]().

Sources: [src/cron/executor.ts:26-75](), [src/cron/types.ts:32-40]()

## Tool Integration

The `cronTool` [src/tools/cron/cron-tool.ts:87]() allows the agent to manage its own schedule via the following actions:
*   `list`: Returns a summary of all jobs from the `CronStore` [src/tools/cron/cron-tool.ts:93-97]().
*   `add`: Creates a new `CronJob` with a unique ID and calculates its first run time [src/tools/cron/cron-tool.ts:99-140]().
*   `update`: Modifies existing job parameters like `schedule`, `message`, or `enabled` status [src/tools/cron/cron-tool.ts:142-168]().
*   `remove`: Permanently deletes a job from the store [src/tools/cron/cron-tool.ts:170-176]().
*   `run`: Manually triggers `executeCronJob` immediately for testing purposes [src/tools/cron/cron-tool.ts:178-185]().

Sources: [src/tools/cron/cron-tool.ts:9-185](), [src/cron/store.ts:31-48]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)

</details>



This guide is for developers who want to contribute to or extend Dexter. It covers the development environment setup, project structure, common workflows, and how to add new capabilities to the agent system.

**Scope**: This page provides an overview of the development process and links to detailed subsections. For installation and usage instructions, see [Getting Started](#2). For architectural details, see [Architecture](#3). For API documentation, see [API Reference](#11).

---

## Prerequisites

Dexter requires the following development environment:

- **Bun** runtime (v1.0 or higher) - JavaScript runtime and package manager [[AGENTS.md:28-28]()]
- **TypeScript** 5.9+ for type checking [[package.json:58-58]()]
- **Node.js** compatible environment (Bun provides Node.js compatibility)
- **API Keys** for LLM providers and data sources (see [Configuration](#2.2)) [[AGENTS.md:80-86]()]

**Sources:** [package.json:46-59](), [AGENTS.md:26-36]()

---

## Quick Start for Development

### Installation

```bash
# Clone the repository
git clone https://github.com/virattt/dexter.git
cd dexter

# Install dependencies
bun install
```

### Development Mode

Run Dexter with hot reload enabled for development:

```bash
# Run with watch mode (automatically restarts on file changes)
bun run dev

# Or run without watch mode
bun run start
```

### Type Checking

```bash
# Run TypeScript type checker
bun run typecheck
```

### Testing

```bash
# Run all tests
bun test

# Run tests in watch mode
bun run test:watch
```

**Sources:** [package.json:10-18](), [AGENTS.md:26-36]()

---

## Technology Stack Overview

Dexter is built using a modern TypeScript stack with Bun as the runtime. The key technologies include:

| Technology | Purpose | Version |
|------------|---------|---------|
| **Bun** | JavaScript runtime and package manager | Latest |
| **TypeScript** | Type-safe development | ^5.9.3 |
| **LangChain** | LLM orchestration and tool framework | ^1.x |
| **pi-tui** | Terminal UI components | ^0.52.12 |
| **Playwright** | Browser automation | ^1.58.2 |
| **Baileys** | WhatsApp protocol implementation | 7.0.0-rc.9 |
| **Zod** | Schema validation | ^4.3.6 |
| **Better-SQLite3** | Local storage and memory | ^12.8.0 |

For a complete list of technologies and their roles, see [Technology Stack](#10.1).

**Sources:** [package.json:20-45]()

---

## Project Structure

Dexter follows a modular architecture organized by functional domains:

### Code Entity Map
This diagram maps the high-level system components to their specific locations and roles within the codebase.

```mermaid
graph TB
    subgraph "Code Entity Space"
    Root["dexter/"]
    Src["src/"]
    Agent["src/agent/"]
    Tools["src/tools/"]
    Model["src/model/"]
    Utils["src/utils/"]
    UI["src/components/"]
    Gateway["src/gateway/"]
    Evals["src/evals/"]
    Skills["src/skills/"]
    
    Root --> Src
    Src --> Agent
    Src --> Tools
    Src --> Model
    Src --> Utils
    Src --> UI
    Src --> Gateway
    Src --> Evals
    Src --> Skills
    
    Agent --> AgentCore["agent.ts<br/>Agent orchestrator"]
    Agent --> Scratchpad["scratchpad.ts<br/>State tracking"]
    
    Tools --> Registry["registry.ts<br/>Tool registry"]
    Tools --> Finance["finance/<br/>Financial tools"]
    Tools --> Search["search/<br/>Web search"]
    
    Model --> LLM["llm.ts<br/>Multi-provider LLM abstraction"]
    
    Utils --> Config["config.ts<br/>loadConfig() & saveConfig()"]
    Utils --> History["in-memory-chat-history.ts<br/>Chat history"]
    
    UI --> UIComp["index.tsx<br/>UI components"]
    
    Gateway --> GWIndex["index.ts<br/>Gateway entry"]
    
    Evals --> Run["run.ts<br/>Evaluation runner"]
    
    Skills --> SkillReg["registry.ts<br/>Skill registry"]
    end
```

**Key Directories**:
- `src/agent/` - Core agent loop and scratchpad logic [[AGENTS.md:9-9]()]
- `src/tools/` - Tool implementations (finance, search, browser) [[AGENTS.md:14-18]()]
- `src/model/` - LLM provider abstraction [[AGENTS.md:13-13]()]
- `src/components/` - Terminal UI components using `pi-tui` [[AGENTS.md:11-11]()]
- `src/gateway/` - WhatsApp gateway for messaging interface [[package.json:13-14]()]
- `src/evals/` - Evaluation framework and datasets [[AGENTS.md:21-21]()]
- `src/skills/` - Multi-step workflow skills (SKILL.md format) [[AGENTS.md:19-19]()]
- `src/utils/` - Shared utilities for config, history, and tokens [[AGENTS.md:20-20]()]

For detailed structure documentation, see [Project Structure](#10.2).

**Sources:** [AGENTS.md:6-21](), [package.json:6-9]()

---

## Development Workflow

### CLI Commands to Code Execution
The following diagram maps developer intentions (Natural Language) to the underlying CLI scripts and code entry points.

```mermaid
graph LR
    subgraph "Natural Language Space"
    DevCmd["'I want to run in dev mode'"]
    LoginCmd["'I want to link WhatsApp'"]
    CheckCmd["'I want to check types'"]
    EvalCmd["'I want to run benchmarks'"]
    end

    subgraph "Code Entity Space"
    Dev["bun run dev"]
    Start["bun run start"]
    TypeCheck["bun run typecheck"]
    GatewayLogin["bun run gateway:login"]
    RunEval["bun run src/evals/run.ts"]
    
    Dev --> WatchMode["bun --watch run src/index.tsx"]
    Start --> NormalMode["bun run src/index.tsx"]
    TypeCheck --> TSC["tsc --noEmit"]
    GatewayLogin --> GatewayAuth["tsx src/gateway/index.ts login"]
    RunEval --> EvalScript["src/evals/run.ts"]
    
    DevCmd -.-> Dev
    LoginCmd -.-> GatewayLogin
    CheckCmd -.-> TypeCheck
    EvalCmd -.-> RunEval
    end
```

### Typical Development Cycle

1. **Edit Code** - Modify source files in `src/`.
2. **Type Check** - Run `bun run typecheck` to verify types [[package.json:15-15]()]
3. **Test** - Run `bun test` to ensure no regressions [[package.json:16-16]()]
4. **Run** - Use `bun run dev` for testing with hot reload [[package.json:12-12]()]
5. **Evaluate** - Run `bun run src/evals/run.ts --sample 5` to verify agent accuracy on financial tasks [[src/evals/run.ts:5-6]()]

**Sources:** [package.json:10-18](), [src/evals/run.ts:1-7]()

---

## Development Mode Features

### Watch Mode

The `bun run dev` command enables hot reload using the `--watch` flag [[package.json:12-12]()]. When you modify any source file, Bun automatically restarts the process.

### Browser Installation

Playwright's Chromium browser is automatically installed via the `postinstall` script [[package.json:18-18]()]:

```bash
# Automatically runs after bun install
playwright install chromium
```

This is required for the `browser` tool functionality which uses Playwright [[AGENTS.md:60-60]()].

**Sources:** [package.json:12](), [package.json:18](), [AGENTS.md:60-60]()

---

## Adding New Capabilities

### Adding Tools

To add a new tool, implement the tool logic in `src/tools/` and register it in `src/tools/registry.ts` [[AGENTS.md:62-62]()]. Tools are conditionally included based on available environment variables.

See [Adding New Tools](#10.3) for a complete guide.

### Creating Skills

Skills are multi-step workflows defined as `SKILL.md` files with YAML frontmatter [[AGENTS.md:66-66]()]. The `src/skills/registry.ts` scans for these files at startup [[AGENTS.md:68-68]()].

See [Creating Skills](#10.4) for detailed instructions.

---

## Debugging and Observability

### Scratchpad Logs

Dexter logs tool calls and reasoning to `.dexter/scratchpad/` in JSONL format [[AGENTS.md:74-75]()]. This is the single source of truth for all tool results within a query [[AGENTS.md:74-74]()].

See [Debugging & Scratchpad Logs](#10.5) for advanced debugging techniques.

**Sources:** [AGENTS.md:71-78]()

---

## Configuration Management

### Configuration Files

Dexter stores configuration in `.dexter/settings.json` [[AGENTS.md:22-22]()]. The `loadConfig` and `saveConfig` functions in `src/utils/config.ts` handle reading, writing, and migrating these settings [[src/utils/config.ts:35-67]()].

### Environment Variables

API keys are managed via `.env` files [[AGENTS.md:23-23]()]. Supported keys include `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, and specialized data keys like `FINANCIAL_DATASETS_API_KEY` [[AGENTS.md:80-85]()].

See [Configuration Management](#10.6) for details on how settings are migrated across versions [[src/utils/config.ts:73-91]()].

**Sources:** [src/utils/config.ts:1-115](), [AGENTS.md:80-87]()

---

## Next Steps

- **For technology details**: See [Technology Stack](#10.1)
- **For project layout**: See [Project Structure](#10.2)  
- **To add tools**: See [Adding New Tools](#10.3)
- **To create skills**: See [Creating Skills](#10.4)
- **For debugging**: See [Debugging & Scratchpad Logs](#10.5)
- **For configuration**: See [Configuration Management](#10.6)

---

# Page: Technology Stack

# Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the technologies, frameworks, and libraries used in the Dexter codebase. It explains the implementation details of the runtime, the UI layer, the LLM orchestration framework, and the data persistence layer.

---

## Core Runtime and Language

### Bun Runtime

Dexter is built to run on **Bun** (v1.2+), a fast JavaScript all-in-one runtime. Bun is used for its superior performance in CLI applications, native TypeScript execution, and integrated test runner.

- **Fast Startup**: Essential for the responsive feel of the Dexter CLI.
- **Native TypeScript**: Eliminates the need for a separate build step (e.g., `tsc` or `babel`) during development.
- **Package Management**: Uses `bun install` for high-speed dependency resolution, tracked in `bun.lock`.

**Configuration**: [package.json:11-12]()

```json
"scripts": {
  "start": "bun run src/index.tsx",
  "dev": "bun --watch run src/index.tsx"
}
```

### TypeScript

The project uses **TypeScript 5.9.3**. It leverages advanced features like template literal types for event names and Zod-to-TypeScript inference for tool schemas.

**Sources**: [package.json:58](), [bun.lock:45]()

---

## UI Framework: pi-tui

Unlike earlier versions that used Ink, the current implementation of Dexter uses **pi-tui**, a lightweight Terminal User Interface (TUI) library designed for high-performance streaming and interactive CLI components.

### Implementation Details

The TUI is orchestrated in the main entry point `src/index.tsx`. It handles:
- **Streaming Updates**: Real-time rendering of agent "thinking" blocks.
- **Interactive Inputs**: Model selection and provider configuration menus.
- **Event-Driven UI**: The UI reacts to events emitted by the `Agent` class.

**Sources**: [package.json:28](), [package.json:6-8]()

---

## LLM Integration: LangChain.js

Dexter uses **LangChain.js** as a unified abstraction layer to support multiple LLM providers. This allows the agent to switch between models (e.g., GPT-4o, Claude 3.5 Sonnet, Gemini 1.5 Pro) without changing the core logic.

### Supported Providers
Dexter integrates specific LangChain provider packages:
- **OpenAI**: `@langchain/openai` [package.json:26]()
- **Anthropic**: `@langchain/anthropic` [package.json:21]()
- **Google**: `@langchain/google-genai` [package.json:24]()
- **Ollama**: `@langchain/ollama` [package.json:25]()
- **Search Integrations**: `@langchain/exa` [package.json:23](), `@langchain/tavily` [package.json:27]()

### Implementation: Natural Language to Code Entity Space

The following diagram shows how LangChain abstractions bridge the gap between the Agent's natural language reasoning and the specific code implementations of tools.

**Agent-to-Tool Mapping Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "UserQuery"["'Find NVDA's P/E ratio'"]
        "AgentLogic"["Agent Reasoning Loop"]
    end

    subgraph "LangChainAbstraction"
        "BaseChatModel"["BaseChatModel Interface"]
        "DSSTool"["DynamicStructuredTool Interface"]
    end

    subgraph "CodeEntitySpace"
        "ChatAnthropic"["ChatAnthropic"]
        "GetFinancials"["get_financials"]
        "ScreenStocks"["stock_screener"]
    end

    "UserQuery" --> "AgentLogic"
    "AgentLogic" --> "BaseChatModel"
    "BaseChatModel" --> "ChatAnthropic"
    "AgentLogic" --> "DSSTool"
    "DSSTool" --> "GetFinancials"
    "DSSTool" --> "ScreenStocks"
```

**Sources**: [package.json:21-27]()

---

## Browser Automation: Playwright

For tasks requiring web navigation beyond simple API-based search, Dexter utilizes **Playwright**.

### Key Functions
- **Headless Browsing**: Navigating to complex financial news sites or investor relations pages.
- **Content Extraction**: Used in conjunction with `@mozilla/readability` [package.json:29]() to turn messy HTML into clean, LLM-friendly Markdown.
- **Installation**: Handled via a `postinstall` script [package.json:18]().

**Sources**: [package.json:18](), [package.json:41](), [package.json:29]()

---

## Data Persistence: SQLite

Dexter uses **SQLite** (via `better-sqlite3`) for local data persistence, specifically for the **Long-Term Memory** system and message gateway state.

### Data Flow and Implementation
The memory system uses a hybrid approach:
1.  **Metadata/Text**: Stored in SQLite tables.
2.  **State Management**: The `better-sqlite3` library provides synchronous, high-performance access to the local database file.

**Database Interaction Diagram**
```mermaid
graph LR
    subgraph "AgentCore"
        "MemoryManager"["MemoryManager"]
    end

    subgraph "PersistenceLayer"
        "SQLite"["better-sqlite3"]
        "TableMem"["memory_entries table"]
        "TableCtx"["conversation_context table"]
    end

    "MemoryManager" --> "SQLite"
    "SQLite" --> "TableMem"
    "SQLite" --> "TableCtx"
```

**Sources**: [package.json:32](), [package.json:19]()

---

## Schema and Validation: Zod

**Zod** is the backbone of type safety in Dexter. It is used for:
- **Tool Input Validation**: Defining the exact parameters an LLM must provide to call a tool.
- **Structured Output**: Ensuring LLM responses conform to expected JSON shapes.

**Sources**: [package.json:44]()

---

## Messaging Gateway: WhatsApp

Dexter includes a gateway for interacting via WhatsApp, built using the **Baileys** library (`@whiskeysockets/baileys`).

- **Implementation**: [package.json:13-14]() defines the gateway start and login scripts.
- **Functionality**: Handles QR code authentication via `qrcode-terminal` and maintains a persistent socket connection to WhatsApp servers.

**Sources**: [package.json:30](), [package.json:42](), [package.json:13-14]()

---

## Task Scheduling: Croner

For background tasks, heartbeats, and scheduled research updates, Dexter uses **Croner**.

- **Implementation**: Enables standard cron syntax (e.g., `0 * * * *`) for triggering agent workflows autonomously.

**Sources**: [package.json:33]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/scratchpad.ts](src/agent/scratchpad.ts)
- [src/tools/registry.ts](src/tools/registry.ts)
- [src/utils/index.ts](src/utils/index.ts)

</details>



This document describes the physical organization of the Dexter codebase, including the directory hierarchy, module organization, and entry points. The codebase is implemented in TypeScript using the Bun runtime, with a modular architecture that separates the CLI interface, agent orchestration, tool system, and external integrations.

## Overview

Dexter is organized as a TypeScript application using the `src/` layout pattern. The codebase uses Bun as its runtime and package manager, with all application code residing in `src/` and configuration files at the repository root. The structure follows a layered architecture:

- **CLI Layer** (`src/index.tsx`, `src/components/`, `src/hooks/`) - Terminal interface with Ink React and state management.
- **Agent Core** (`src/agent/`) - ReAct-style agent orchestration with iteration loops and scratchpad management. [src/agent/index.ts:1-5]()
- **Tool System** (`src/tools/`, `src/skills/`) - Financial data tools, intelligent routers, and skills. [src/tools/registry.ts:1-22]()
- **Supporting Systems** (`src/utils/`, `src/llm/`) - Chat history, configuration, and LLM integration. [src/utils/index.ts:1-26]()
- **Evaluation Framework** (`src/evals/`) - Testing and quality assurance system.
- **Gateway Layer** (`src/gateway/`) - WhatsApp integration and messaging gateway.

**Sources:** [src/tools/registry.ts:1-22](), [src/agent/index.ts:1-32](), [src/utils/index.ts:1-26]()

## Directory Structure

The repository is organized into the following top-level structure:

**Title: Top-Level Directory Organization**

```mermaid
graph TB
    ROOT["Repository Root"]
    
    SRC["src/"]
    INDEX_TSX["index.tsx"]
    COMPONENTS_DIR["components/"]
    HOOKS_DIR["hooks/"]
    AGENT_DIR["agent/"]
    UTILS_DIR["utils/"]
    TOOLS_DIR["tools/"]
    SKILLS_DIR["skills/"]
    MODEL_DIR["model/"]
    EVALS_DIR["evals/"]
    GATEWAY_DIR["gateway/"]
    
    COMPONENT_MODULES["Input.tsx<br/>AnswerBox.tsx<br/>ModelSelector.tsx<br/>EventListView.tsx"]
    AGENT_MODULES["index.ts<br/>scratchpad.ts<br/>prompts.ts<br/>agent.ts"]
    UTIL_MODULES["config.ts<br/>env.ts<br/>in-memory-chat-history.ts<br/>long-term-chat-history.ts"]
    TOOL_MODULES["registry.ts<br/>finance/<br/>search/<br/>browser/<br/>memory/<br/>subagent/"]
    MODEL_MODULES["llm.ts"]
    
    CONFIG_FILES["package.json<br/>.env<br/>tsconfig.json<br/>bun.lock"]
    RUNTIME_DIR[".dexter/<br/>settings.json<br/>messages/<br/>scratchpad/"]
    
    ROOT --> SRC
    ROOT --> CONFIG_FILES
    ROOT --> RUNTIME_DIR
    
    SRC --> INDEX_TSX
    SRC --> COMPONENTS_DIR
    SRC --> HOOKS_DIR
    SRC --> AGENT_DIR
    SRC --> UTILS_DIR
    SRC --> TOOLS_DIR
    SRC --> SKILLS_DIR
    SRC --> MODEL_DIR
    SRC --> EVALS_DIR
    SRC --> GATEWAY_DIR
    
    COMPONENTS_DIR --> COMPONENT_MODULES
    AGENT_DIR --> AGENT_MODULES
    UTILS_DIR --> UTIL_MODULES
    TOOLS_DIR --> TOOL_MODULES
    MODEL_DIR --> MODEL_MODULES
```

**Directory Layout:**

| Directory/File | Purpose |
|---------------|---------|
| `src/` | Root source directory containing all TypeScript modules. |
| `src/index.tsx` | CLI application entry point with Ink React UI. |
| `src/agent/` | Agent orchestrator implementing ReAct pattern and `Scratchpad`. [src/agent/index.ts:1-5]() |
| `src/tools/` | Tool registry and specialized tool implementations (Finance, Search, Browser, Memory). [src/tools/registry.ts:1-22]() |
| `src/model/` | LLM provider abstraction and model factories. |
| `src/gateway/` | WhatsApp gateway implementation for remote interaction. |
| `src/skills/` | Skills system for complex multi-step workflows. [src/tools/registry.ts:20-20]() |
| `.dexter/` | Runtime directory for settings, message history, and scratchpad logs. [src/agent/scratchpad.ts:67-68]() |

**Sources:** [src/tools/registry.ts:1-22](), [src/agent/scratchpad.ts:66-101](), [src/agent/index.ts:1-5]()

## Core Module Structure

The `src/` directory contains the complete implementation, organized into layered subsystems:

**Title: Core Module Organization and Dependencies**

```mermaid
graph TB
    subgraph "CLI Layer"
        INDEX_TSX["index.tsx<br/>(CLI App component)"]
        USE_AGENT["hooks/useAgentRunner.ts<br/>(useAgentRunner hook)"]
    end
    
    subgraph "Agent Core"
        AGENT_INDEX["agent/index.ts<br/>(Agent class)"]
        SCRATCHPAD["agent/scratchpad.ts<br/>(Scratchpad class)"]
        PROMPTS["agent/prompts.ts<br/>(buildSystemPrompt)"]
    end
    
    subgraph "Tool System"
        TOOL_REGISTRY["tools/registry.ts<br/>(getToolRegistry)"]
        FIN_TOOLS["tools/finance/index.ts<br/>(Financial Tool Exports)"]
        SEARCH_TOOLS["tools/search/index.ts<br/>(Search Tool Exports)"]
        MEMORY_TOOLS["tools/memory/index.ts<br/>(Memory Tool Exports)"]
    end
    
    subgraph "LLM Integration"
        LLM_MOD["model/llm.ts<br/>(callLlm)"]
    end
    
    INDEX_TSX --> USE_AGENT
    USE_AGENT --> AGENT_INDEX
    AGENT_INDEX --> SCRATCHPAD
    AGENT_INDEX --> TOOL_REGISTRY
    AGENT_INDEX --> PROMPTS
    
    TOOL_REGISTRY --> FIN_TOOLS
    TOOL_REGISTRY --> SEARCH_TOOLS
    TOOL_REGISTRY --> MEMORY_TOOLS
    
    FIN_TOOLS --> LLM_MOD
    SEARCH_TOOLS --> LLM_MOD
```

**Tool Registry Details:**

The `getToolRegistry` function in `src/tools/registry.ts` serves as the central hub for all agent capabilities. It returns an array of `RegisteredTool` objects containing the tool instance and its system prompt descriptions [src/tools/registry.ts:27-47]().

- **Financial Tools**: `get_financials`, `get_market_data`, `read_filings`, `stock_screener`. [src/tools/registry.ts:49-76]()
- **Search Tools**: `web_search` (routed to Exa, Perplexity, or Tavily) and `x_search`. [src/tools/registry.ts:163-178]()
- **System Tools**: `browser`, `web_fetch`, `read_file`, `write_file`, `edit_file`, `spawn_subagent`. [src/tools/registry.ts:77-125]()
- **Memory Tools**: `memory_search`, `memory_get`, `memory_update`. [src/tools/registry.ts:141-160]()
- **Utility Tools**: `heartbeat`, `cron`, `ask_user_question`. [src/tools/registry.ts:85-139]()

**Sources:** [src/tools/registry.ts:47-161](), [src/agent/index.ts:1-32](), [src/agent/scratchpad.ts:15-24]()

## Entry Points and Execution Flow

Dexter manages its execution flow through a combination of the `Agent` orchestrator and the `Scratchpad` for state persistence.

**Title: Natural Language Space to Code Entity Space Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        QUERY["'What is AAPL's P/E ratio?'"]
        TASK["'Write a DCF for Tesla'"]
    end

    subgraph "Code Entity Space"
        AGENT["class Agent<br/>(src/agent/agent.ts)"]
        SCRATCH["class Scratchpad<br/>(src/agent/scratchpad.ts)"]
        REGISTRY["getToolRegistry()<br/>(src/tools/registry.ts)"]
        FIN_TOOL["createGetFinancials()<br/>(src/tools/finance/index.ts)"]
    end

    QUERY --> AGENT
    TASK --> AGENT
    AGENT --> SCRATCH
    AGENT --> REGISTRY
    REGISTRY --> FIN_TOOL
```

### Execution Components

- **Agent Orchestrator**: The `Agent` class coordinates the iterative loop, calling the LLM and managing tool execution. [src/agent/index.ts:1-1]()
- **Scratchpad**: The `Scratchpad` class provides an append-only JSONL log of all agent work, including tool results and thinking steps. It also tracks tool call limits to prevent infinite loops. [src/agent/scratchpad.ts:56-74]()
- **Tool Executor**: Handles the actual invocation of tools, including user approvals for sensitive actions like `write_file` or `edit_file`. [src/tools/registry.ts:113-125](), [src/agent/index.ts:7-24]()

**Sources:** [src/agent/scratchpad.ts:66-101](), [src/agent/index.ts:1-32](), [src/tools/registry.ts:47-161]()

## Specialized Tool Structure

The tool system is highly structured, with each tool often containing its own logic for mapping natural language to API calls.

**Title: Tool Implementation Pattern (Example: Financial Metrics)**

```mermaid
graph TB
    subgraph "Financial Tools (src/tools/finance/)"
        GET_FIN["createGetFinancials<br/>(Main Logic)"]
        FIN_DESC["GET_FINANCIALS_DESCRIPTION<br/>(System Prompt)"]
    end
    
    subgraph "Agent Core Interaction"
        REG["getToolRegistry"]
        SCRATCH_LOG["Scratchpad.addToolResult"]
    end
    
    REG --> GET_FIN
    GET_FIN --> FIN_DESC
    GET_FIN -- "Returns Result" --> SCRATCH_LOG
```

The `Scratchpad` acts as the single source of truth for all tool interactions during a query, allowing the agent to "remember" previous tool outputs within a single execution session [src/agent/scratchpad.ts:60-65](). It handles the parsing of results into structured objects when possible for cleaner logging [src/agent/scratchpad.ts:108-120]().

**Sources:** [src/tools/registry.ts:49-55](), [src/agent/scratchpad.ts:108-120](), [src/utils/index.ts:1-26]()

---

# Page: Adding New Tools

# Adding New Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/filesystem/edit-file.ts](src/tools/filesystem/edit-file.ts)
- [src/tools/filesystem/write-file.ts](src/tools/filesystem/write-file.ts)
- [src/tools/registry.ts](src/tools/registry.ts)

</details>



This document provides a step-by-step guide for implementing and registering new tools in Dexter. Tools are the primary mechanism for the agent to access external data sources, perform financial analysis, or interact with the environment.

---

## Tool Architecture Overview

Dexter utilizes a structured tool registry where every tool is wrapped in a `RegisteredTool` interface. This ensures that the agent has access to the executable logic, a full rich description for the system prompt, and a compact version for token optimization.

### The Tool Entity Space

The following diagram maps the natural language concepts of "Tools" to the specific TypeScript entities in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Tool["'A Tool'"]
        NL_Desc["'Tool Description'"]
        NL_Schema["'Input Parameters'"]
    end

    subgraph "Code Entity Space (src/tools/)"
        RT["RegisteredTool (interface)"]
        ST["StructuredToolInterface (LangChain)"]
        REG["getToolRegistry (function)"]
        DSC["GET_FINANCIALS_DESCRIPTION (string)"]
    end

    NL_Tool --> RT
    RT --> ST
    NL_Schema --> ST
    NL_Desc --> DSC
    DSC --> RT
    REG --> RT
```

**Sources:** [src/tools/registry.ts:27-38](), [src/tools/registry.ts:47-47]()

---

## Implementing a New Tool

### 1. Define the Implementation Logic
Tools in Dexter are implemented using the `DynamicStructuredTool` class from LangChain. They require a `name`, a `description` for the LLM's function-calling interface, a Zod `schema` for input validation, and an asynchronous `func` for execution.

**Example: File Write Implementation**
The `write_file` tool demonstrates the standard pattern:
- Define a description constant [src/tools/filesystem/write-file.ts:8-29]().
- Define a Zod schema for inputs [src/tools/filesystem/write-file.ts:31-34]().
- Instantiate `DynamicStructuredTool` with the logic [src/tools/filesystem/write-file.ts:36-58]().

### 2. Sandbox and Security
Tools that interact with the local filesystem must use `assertSandboxPath` to ensure operations stay within the allowed workspace directory. This is critical for tools like `write_file` and `edit_file`.

**Sources:** [src/tools/filesystem/write-file.ts:43-47](), [src/tools/filesystem/edit-file.ts:53-57]()

### 3. Tool Result Formatting
Tools should return data using the `formatToolResult` helper to ensure consistent output structure for the agent's scratchpad.

**Sources:** [src/tools/filesystem/write-file.ts:52-56](), [src/tools/filesystem/edit-file.ts:103-108]()

---

## Registering the Tool

Tools must be added to the central registry in `src/tools/registry.ts`. This registry handles the construction of the toolset available to the `Agent`.

### The Registration Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent Class"
    participant Reg as "getToolRegistry(model)"
    participant Tool as "DynamicStructuredTool (e.g. writeFileTool)"
    participant Config as "getSetting / process.env"

    Agent->>Reg: Request tools for model
    Reg->>Config: Check for API Keys/Settings
    Reg->>Tool: Instantiate or Reference Tool
    Reg->>Reg: Wrap in RegisteredTool object
    Reg-->>Agent: Array of RegisteredTool[]
```

**Sources:** [src/tools/registry.ts:47-48](), [src/tools/registry.ts:165-167]()

### Step-by-Step Registration
1.  **Import the tool** and its rich description in `src/tools/registry.ts` [src/tools/registry.ts:1-22]().
2.  **Add to the `tools` array** inside `getToolRegistry` [src/tools/registry.ts:48-49]().
3.  **Define Metadata**:
    *   `name`: The string name the LLM uses to invoke it [src/tools/registry.ts:29-29]().
    *   `tool`: The actual `StructuredToolInterface` instance [src/tools/registry.ts:31-31]().
    *   `description`: The full, detailed instruction set for the LLM [src/tools/registry.ts:33-33]().
    *   `compactDescription`: A 1-2 sentence summary for token-optimized prompts [src/tools/registry.ts:35-35]().
    *   `concurrencySafe`: Boolean flag for parallel execution [src/tools/registry.ts:37-37]().

### Concurrency and Safety
When registering, determine if the tool is `concurrencySafe`. 
- **Safe**: Read-only operations (e.g., `get_financials`, `read_file`, `memory_search`) [src/tools/registry.ts:54-54](), [src/tools/registry.ts:110-110](), [src/tools/registry.ts:145-145]().
- **Unsafe**: State-modifying operations (e.g., `write_file`, `edit_file`, `memory_update`) or tools requiring sequential user interaction (e.g., `ask_user_question`) [src/tools/registry.ts:117-117](), [src/tools/registry.ts:124-124](), [src/tools/registry.ts:89-89](), [src/tools/registry.ts:159-159]().

---

## Writing Effective Tool Descriptions

Dexter relies on "Rich Descriptions" to help the LLM decide which tool to use. These descriptions are exported as constants and should follow the pattern found in `EDIT_FILE_DESCRIPTION` or `WRITE_FILE_DESCRIPTION`:

1.  **When to Use**: Clear bullet points for ideal use cases [src/tools/filesystem/edit-file.ts:20-25]().
2.  **When NOT to Use**: Guidance on avoiding the tool in favor of others [src/tools/filesystem/edit-file.ts:26-29]().
3.  **Usage Notes**: Technical details like whether the tool requires user approval or handles specific formatting [src/tools/filesystem/edit-file.ts:31-38]().

**Sources:** [src/tools/filesystem/edit-file.ts:17-38](), [src/tools/filesystem/write-file.ts:8-29]()

---

## Tool Categories and Factories

Tools are organized by domain to keep the registry manageable.

| Category | Key Files | Purpose |
| :--- | :--- | :--- |
| **Finance** | `src/tools/finance/` | Market data, financials, filings, and stock screening [src/tools/registry.ts:2-2](). |
| **Search** | `src/tools/search/` | Web search (Exa, Perplexity, Tavily) and X (Twitter) search [src/tools/registry.ts:3-4](). |
| **Filesystem** | `src/tools/filesystem/` | Reading, writing, and editing local files [src/tools/registry.ts:10-12](). |
| **Memory** | `src/tools/memory/` | Semantic search and updates to the persistent memory system [src/tools/registry.ts:19-19](). |
| **Subagents** | `src/tools/subagent/` | Delegating tasks to isolated subagents [src/tools/registry.ts:21-21](). |

**Sources:** [src/tools/registry.ts:1-22]()

---

# Page: Creating Skills

# Creating Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/skills/dcf/SKILL.md](src/skills/dcf/SKILL.md)
- [src/skills/dcf/sector-wacc.md](src/skills/dcf/sector-wacc.md)
- [src/skills/registry.ts](src/skills/registry.ts)
- [src/skills/types.ts](src/skills/types.ts)
- [src/skills/write-memo/SKILL.md](src/skills/write-memo/SKILL.md)
- [src/skills/write-memo/examples.md](src/skills/write-memo/examples.md)
- [src/skills/write-memo/memo-style.md](src/skills/write-memo/memo-style.md)
- [src/skills/write-memo/memo-template.html](src/skills/write-memo/memo-template.html)
- [src/tools/browser/browser.ts](src/tools/browser/browser.ts)
- [src/tools/filesystem/read-file.ts](src/tools/filesystem/read-file.ts)
- [src/tools/search/index.ts](src/tools/search/index.ts)

</details>



This page provides a comprehensive guide for developers to create multi-step workflow skills in Dexter. Skills are markdown-based instruction sets that guide the agent through complex, multi-step analytical workflows by breaking them into discrete, manageable steps with clear validation criteria.

---

## What Are Skills?

Skills are **markdown files** that get injected into the agent's system prompt to provide structured, step-by-step guidance for complex analytical tasks. Unlike tools (which are code that executes), skills are **instructions** that teach the agent how to orchestrate multiple tool calls in a specific sequence to accomplish sophisticated workflows.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Format** | Markdown files with YAML frontmatter [src/skills/types.ts:9-21]() |
| **Location** | `src/skills/<skill-name>/SKILL.md` [src/skills/registry.ts:41-42]() |
| **Activation** | Triggered by keywords in the skill's `description` field [src/skills/dcf/SKILL.md:1-4]() |
| **Execution** | Agent follows instructions, calling tools as directed |
| **State** | Agent uses checklist to track progress through workflow [src/skills/dcf/SKILL.md:8-21]() |
| **Validation** | Built-in sanity checks and cross-validation steps [src/skills/dcf/SKILL.md:101-114]() |

**Sources:** [src/skills/dcf/SKILL.md:1-124](), [src/skills/types.ts:1-31](), [src/skills/registry.ts:1-125]()

---

## Skill Architecture

### Skill Discovery and Loading

Skills are discovered from two primary locations: `builtin` skills (shipped with the core) and `project` skills (stored in the local `.dexter/skills` directory) [src/skills/registry.ts:15-18](). The `discoverSkills` function scans these directories for `SKILL.md` files and extracts metadata from their YAML frontmatter [src/skills/registry.ts:62-78]().

### Skill Lifecycle Diagram

```mermaid
sequenceDiagram
    participant User
    participant Agent as "Agent (src/agent/agent.ts)"
    participant Registry as "SkillRegistry (src/skills/registry.ts)"
    participant Loader as "SkillLoader (src/skills/loader.ts)"
    participant Tools as "ToolRegistry (src/tools/registry.ts)"
    
    User->>Agent: "What is AAPL's fair value?"
    Agent->>Registry: "discoverSkills()"
    Registry->>Loader: "extractSkillMetadata(path)"
    Loader-->>Registry: "SkillMetadata { name, description }"
    
    Note over Agent: System prompt includes<br/>skill descriptions
    
    Agent->>Agent: "Match query to dcf-valuation"
    Agent->>Registry: "getSkill('dcf-valuation')"
    Registry->>Loader: "loadSkillFromPath(path)"
    Loader-->>Agent: "Skill { instructions: 'Full MD body' }"
    
    loop Workflow Steps
        Agent->>Agent: "Follow SKILL.md Step"
        Agent->>Tools: "Call get_financials / get_market_data"
        Tools-->>Agent: "Tool Result"
        Agent->>Agent: "Update Progress Checklist"
    end
    
    Agent->>User: "Final Answer"
```

**Sources:** [src/skills/registry.ts:12-117](), [src/skills/types.ts:1-31](), [src/skills/dcf/SKILL.md:25-52]()

---

## Skill File Structure

### Directory Organization

```
src/skills/
├── dcf/
│   ├── SKILL.md           # Main skill definition (required)
│   ├── sector-wacc.md     # Supporting reference data (optional)
├── write-memo/
│   ├── SKILL.md           # Investment memo generation
│   ├── memo-template.html # HTML structure for output
│   ├── memo-style.md      # Tone and vocabulary constraints
│   └── examples.md        # Calibration examples
```

Each skill lives in its own subdirectory. The `SKILL.md` file is **required** and must contain YAML frontmatter with `name` and `description` [src/skills/types.ts:12-21]().

**Sources:** [src/skills/registry.ts:31-54](), [src/skills/dcf/SKILL.md:1-4](), [src/skills/write-memo/SKILL.md:1-4]()

---

## SKILL.md File Format

### Frontmatter

The YAML frontmatter defines metadata used for tool discovery and prompt injection:

```yaml
---
name: write-memo
description: Drafts a professional investment memo (HTML output)... Triggers when the user asks to "write a memo", "pitch this stock"...
---
```

The `description` is critical as it guides the LLM on when to invoke the specific instructions contained within the skill [src/skills/write-memo/SKILL.md:1-4]().

### Workflow Checklist Pattern

Every skill should start with a **copy-paste checklist** that the agent uses to track progress in its scratchpad:

```markdown
## Workflow Checklist

Copy and track progress:
- [ ] Step 1: Frame the trade
- [ ] Step 2: Gather data (financials, market, filings)
...
```

This pattern ensures the agent maintains state across multiple turns and tool calls [src/skills/write-memo/SKILL.md:10-23]().

**Sources:** [src/skills/dcf/SKILL.md:1-21](), [src/skills/write-memo/SKILL.md:1-23]()

---

## Step-by-Step Instructions

Instructions should be explicit about which tools to call and what data to extract.

### Template and Examples

| Component | Purpose | Example from `write-memo` |
|-----------|---------|---------------------------|
| **Step Title** | Defines the current phase | `## Step 3: Build Scenarios` [src/skills/write-memo/SKILL.md:72]() |
| **Tool Directive** | Explicitly names the tool | `Call get_market_data: [TICKER] price snapshot` [src/skills/write-memo/SKILL.md:53-54]() |
| **Logic/Heuristics** | Provides "if-then" logic | `If upside/downside < 2x, flag this prominently.` [src/skills/write-memo/SKILL.md:88]() |
| **Refinement** | Style and tone constraints | `Read the template and style guide: memo-style.md` [src/skills/write-memo/SKILL.md:95-98]() |

**Sources:** [src/skills/write-memo/SKILL.md:25-132](), [src/skills/dcf/SKILL.md:23-68]()

---

## Tool Integration Patterns

Skills instruct the agent to use specific tools like `read_filings`, `browser`, or `get_financials`.

### Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language (SKILL.md)"
        Step1["'Gather financials'"]
        Step2["'Read SEC filings'"]
        Step3["'Interact with JS page'"]
        Step4["'Read local template'"]
        Step5["'Search X/Twitter'"]
    end

    subgraph "Code Entities (src/tools/)"
        FinTool["get_financials<br/>(src/tools/financials/)"]
        FilingsTool["read_filings<br/>(src/tools/sec/)"]
        BrowserTool["browser<br/>(src/tools/browser/browser.ts)"]
        ReadFile["read_file<br/>(src/tools/filesystem/read-file.ts)"]
        XSearch["x_search<br/>(src/tools/search/x-search.ts)"]
    end

    Step1 --> FinTool
    Step2 --> FilingsTool
    Step3 --> BrowserTool
    Step4 --> ReadFile
    Step5 --> XSearch

    style FinTool stroke-dasharray: 5 5
    style FilingsTool stroke-dasharray: 5 5
    style BrowserTool stroke-dasharray: 5 5
    style ReadFile stroke-dasharray: 5 5
    style XSearch stroke-dasharray: 5 5
```

**Usage Notes:**
- **read_filings**: Used in the `write-memo` skill to source risk factors from 10-K Item 1A [src/skills/write-memo/SKILL.md:63]().
- **browser**: Used for interactive tasks requiring JS rendering, clicking, or form filling. It returns an AI-optimized accessibility tree with clickable refs [src/tools/browser/browser.ts:27-130]().
- **get_financials**: Used for structured metrics like 5-year cash flow history [src/skills/dcf/SKILL.md:25-33]().
- **read_file**: Used for reading local workspace files or reference documents like `memo-template.html` [src/tools/filesystem/read-file.ts:10-31]().
- **x_search**: Integrated for time-sensitive sentiment analysis or material chatter on a ticker [src/skills/write-memo/SKILL.md:69-70](), [src/tools/search/index.ts:33]().

**Sources:** [src/tools/browser/browser.ts:27-130](), [src/skills/dcf/SKILL.md:23-68](), [src/tools/filesystem/read-file.ts:10-31](), [src/skills/write-memo/SKILL.md:60-70](), [src/tools/search/index.ts:1-34]()

---

## Validation and Output

### Sanity Checks
Skills must include a validation step to prevent "hallucinated" or erroneous calculations. In the `dcf-valuation` skill, the agent must verify that the calculated Enterprise Value is within 30% of the reported `enterprise_value` [src/skills/dcf/SKILL.md:105-106]().

### Style Constraints
For complex outputs like the investment memo, skills include strict style guides to avoid "AI tells." This includes banning words like "delve" or "comprehensive" and enforcing specific thesis bullet formats [src/skills/write-memo/memo-style.md:12-32, 41-52]().

### Structured Output
Final steps define the deliverable. For the `write-memo` skill, the output is a self-contained HTML file rendered to `.dexter/memos/` [src/skills/write-memo/SKILL.md:8, 21]().

**Sources:** [src/skills/dcf/SKILL.md:101-124](), [src/skills/write-memo/SKILL.md:8-23](), [src/skills/write-memo/memo-style.md:1-88]()

---

## Creating a New Skill: Step-by-Step

1. **Create Directory**: Add a new folder in `src/skills/`.
2. **Write SKILL.md**:
    - Add YAML frontmatter with `name` and `description` [src/skills/types.ts:12-21]().
    - Define a `Workflow Checklist` for the agent to copy [src/skills/dcf/SKILL.md:8-21]().
    - Write sequential steps (Step 1, Step 2, etc.) using headers.
3. **Specify Tool Queries**: Use backticks to suggest exact queries for tools like `get_financials` [src/skills/dcf/SKILL.md:28]().
4. **Add Reference Files**: If the skill requires complex lookups (like WACC by sector), create a separate markdown file and link it [src/skills/dcf/sector-wacc.md:1-44]().
5. **Deduplication**: Note that skills in the `project` directory (`.dexter/skills/`) will override `builtin` skills of the same name [src/skills/registry.ts:15-18, 71-73]().

**Sources:** [src/skills/registry.ts:15-78](), [src/skills/dcf/SKILL.md:1-124](), [src/skills/dcf/sector-wacc.md:1-44]()

---

# Page: Debugging & Scratchpad Logs

# Debugging & Scratchpad Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/scratchpad.ts](src/agent/scratchpad.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [src/utils/logger.ts](src/utils/logger.ts)

</details>



## Purpose and Scope

This document explains how to use Dexter's scratchpad JSONL logs and debug logger to troubleshoot agent behavior. The scratchpad is an append-only log that records every action the agent takes during query execution, including tool calls, LLM reasoning, and results. These logs are essential for understanding the agent's decision-making process and diagnosing issues in financial research tasks.

For the Scratchpad API reference, see [Scratchpad API (11.2)](). For architecture details, see [Scratchpad & Memory (3.4)]().

**Sources:** [src/agent/scratchpad.ts:55-65](), [src/agent/index.ts:1-32]()

---

## What Are Scratchpad Logs?

Scratchpad logs are append-only JSONL (newline-delimited JSON) files that record the single source of truth for all agent work on a specific query. Each query creates a new scratchpad file that serves as a complete audit trail.

### Key Characteristics

| Characteristic | Description |
|----------------|-------------|
| **Append-Only** | Entries are written sequentially; the JSONL format ensures resilience [src/agent/scratchpad.ts:56-57](). |
| **JSONL Format** | One JSON object per line for easy parsing and streaming. |
| **Per-Query Files** | Each query gets its own timestamped file based on a hash of the query [src/agent/scratchpad.ts:91-97](). |
| **Tool Limit Tracking** | Records tool usage counts and query similarity to help prevent retry loops [src/agent/scratchpad.ts:62-64](). |
| **Persistent Storage** | Files remain in `.dexter/scratchpad/` for debugging and history [src/agent/scratchpad.ts:58](). |

**Sources:** [src/agent/scratchpad.ts:55-77](), [src/agent/scratchpad.ts:84-101]()

---

## Scratchpad File Location

Scratchpad files are stored in the `.dexter/scratchpad/` directory with timestamped filenames. The directory path is resolved using the `dexterPath` utility [src/utils/paths.js]().

### File Naming Convention

```
.dexter/scratchpad/
├── 2026-01-21-153045_9a8f10723f79.jsonl
├── 2026-01-21-153522_a1b2c3d4e5f6.jsonl
└── 2026-01-22-090512_3c4d5e6f7a8b.jsonl
```

**Filename Format:**
```
{timestamp}_{hash}.jsonl

Where:
  timestamp: YYYY-MM-DD-HHMMSS (e.g., 2026-01-21-153045)
  hash: First 12 characters of MD5 hash of the query [src/agent/scratchpad.ts:91-97]().
```

### Scratchpad Directory Structure

```mermaid
graph TB
    DexterRoot[".dexter/"]
    ScratchpadDir["scratchpad/"]
    File1["2026-01-21-153045_9a8f10723f79.jsonl"]
    File2["2026-01-21-153522_a1b2c3d4e5f6.jsonl"]
    
    DexterRoot --> ScratchpadDir
    ScratchpadDir --> File1
    ScratchpadDir --> File2
    
    subgraph "Code Entities"
    ScratchpadClass["Scratchpad Class"]
    DexterPathFn["dexterPath()"]
    end
    
    ScratchpadClass -- "uses" --> DexterPathFn
    DexterPathFn -- "defines" --> ScratchpadDir
```

**Sources:** [src/agent/scratchpad.ts:67-68](), [src/agent/scratchpad.ts:87-97](), [src/agent/scratchpad.ts:4-4]()

---

## JSONL Entry Types

Each line in a scratchpad file is a `ScratchpadEntry` object with a `type` field [src/agent/scratchpad.ts:15-24]().

### Entry Type Reference

| Type | When Created | Purpose |
|------|-------------|---------|
| `init` | Constructor | Records the original user query [src/agent/scratchpad.ts:100](). |
| `tool_result` | `addToolResult()` | Records tool name, args, and parsed result [src/agent/scratchpad.ts:108-120](). |
| `thinking` | Agent Iteration | Records agent reasoning (thought process) [src/agent/scratchpad.ts:16](). |

### init Entry
The `init` entry is written as soon as the `Scratchpad` is instantiated [src/agent/scratchpad.ts:100]().

**Example:**
```json
{
  "type": "init",
  "content": "What was Apple's revenue in 2024?",
  "timestamp": "2026-01-21T15:30:45.000Z"
}
```

### tool_result Entry
Records the outcome of a tool execution. Dexter attempts to parse the result as an object for cleaner JSONL output via `parseResultSafely` [src/agent/scratchpad.ts:118]().

**Example:**
```json
{
  "type": "tool_result",
  "timestamp": "2026-01-21T15:30:50.123Z",
  "toolName": "financial_search",
  "args": { "query": "AAPL revenue 2024" },
  "result": { "revenue": 391035000000 }
}
```

**Sources:** [src/agent/scratchpad.ts:15-24](), [src/agent/scratchpad.ts:100-120]()

---

## Debug Logger

In addition to the persistent scratchpad, Dexter maintains an in-memory `DebugLogger` for real-time system events. This is used for tracking non-agent-specific system state like API connectivity or UI events.

### Logger Implementation

The `DebugLogger` stores a rolling window of the last 50 log entries [src/utils/logger.ts:16]().

```mermaid
classDiagram
    class DebugLogger {
        -logs: LogEntry[]
        -subscribers: Set
        -maxLogs: 50
        +debug(message: string, data?: unknown)
        +info(message: string, data?: unknown)
        +warn(message: string, data?: unknown)
        +error(message: string, data?: unknown)
        +subscribe(fn: LogSubscriber)
        +clear()
    }
    class LogEntry {
        +id: string
        +level: LogLevel
        +message: string
        +timestamp: Date
        +data: unknown
    }
    DebugLogger "1" *-- "many" LogEntry : manages
```

**Key Features:**
- **Levels**: Supports `debug`, `info`, `warn`, and `error` [src/utils/logger.ts:1]().
- **Subscribers**: UI components can subscribe to log updates via `subscribe(fn)` to display them in the terminal [src/utils/logger.ts:53-57]().
- **Data Payloads**: Logs can include arbitrary JSON data for deep inspection [src/utils/logger.ts:8]().

**Sources:** [src/utils/logger.ts:1-68]()

---

## Tool Limit Enforcement

The scratchpad tracks tool usage to guide the LLM and prevent infinite loops or redundant API calls.

### Soft Limits vs. Hard Blocks
Dexter uses "soft limits." The `canCallTool` method always returns `allowed: true` but provides a `warning` string if limits are approached or exceeded [src/agent/scratchpad.ts:131-174](). This allows the LLM to make the final decision while being informed of its repetition.

### Limit Logic Flow

```mermaid
graph TD
    A["Scratchpad.canCallTool(toolName, query)"] --> B{"currentCount >= maxCalls?"}
    B -- "Yes" --> C["Return warning: 'suggested limit exceeded'"]
    B -- "No" --> D{"findSimilarQuery(query)?"}
    D -- "Yes" --> E["Return warning: 'query very similar'"]
    D -- "No" --> F["Return allowed: true"]
    
    subgraph "State Tracking"
    toolCallCounts["toolCallCounts: Map"]
    toolQueries["toolQueries: Map"]
    end
    
    B -. "reads" .-> toolCallCounts
    D -. "reads" .-> toolQueries
```

**Configurable Thresholds:**
- `maxCallsPerTool`: Default is 3 [src/agent/scratchpad.ts:51]().
- `similarityThreshold`: Default is 0.7 [src/agent/scratchpad.ts:52]().

**Sources:** [src/agent/scratchpad.ts:29-53](), [src/agent/scratchpad.ts:131-174](), [src/agent/scratchpad.ts:72-73]()

---

## Troubleshooting Scenarios

### Scenario 1: Agent Stuck in a Loop
If the agent calls the same tool with the same parameters repeatedly, check the scratchpad for `tool_result` entries. 
1. Open the `.jsonl` file.
2. Look for `toolName` and `args` duplicates.
3. Check if the `canCallTool` warning was ignored by the LLM [src/agent/scratchpad.ts:131-144]().

### Scenario 2: Context Window Management
When debugging why the agent "forgot" earlier data, check the internal state of the scratchpad.
- The `Scratchpad` tracks `clearedToolIndices` for Anthropic-style context clearing [src/agent/scratchpad.ts:77]().
- It also maintains `compactionSummary` and `compactionBoundaryIndex` for systems that use summarization to save tokens [src/agent/scratchpad.ts:81-82]().
- Check the `estimateTokens` utility in `src/utils/tokens.ts` to see if token usage is being calculated correctly [src/utils/tokens.ts:19]().

### Scenario 3: Missing Financial Data
If a tool returns an error, it is recorded in the `tool_result`.
1. Inspect the `result` field in the JSONL [src/agent/scratchpad.ts:23]().
2. Dexter uses `parseResultSafely` to ensure even complex errors are stored in a readable format [src/agent/scratchpad.ts:118]().

**Sources:** [src/agent/scratchpad.ts:108-120](), [src/utils/tokens.ts:19-20](), [src/agent/scratchpad.ts:75-83]()

---

## Common Debugging Commands

**Pretty-print the latest scratchpad:**
```bash
cat $(ls -t .dexter/scratchpad/*.jsonl | head -n 1) | jq .
```

**Filter for only tool calls:**
```bash
grep '"type":"tool_result"' .dexter/scratchpad/your_file.jsonl | jq .
```

**Check tool usage counts programmatically:**
The `getToolUsageStatus()` method returns an array of `ToolUsageStatus` objects showing `callCount`, `remainingCalls`, and whether a tool is `isBlocked` (though Dexter currently prefers warnings) [src/agent/scratchpad.ts:39-47](), [src/agent/scratchpad.ts:197-202]().

**Sources:** [src/agent/scratchpad.ts:39-47](), [src/agent/scratchpad.ts:197-202]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [env.example](env.example)
- [scripts/release.sh](scripts/release.sh)
- [src/controllers/agent-runner.test.ts](src/controllers/agent-runner.test.ts)
- [src/evals/run.ts](src/evals/run.ts)
- [src/utils/config.ts](src/utils/config.ts)
- [src/utils/env.ts](src/utils/env.ts)

</details>



This page provides a technical deep dive into how Dexter manages persistent configuration, including settings storage, retrieval, environment variable management, and automated migration between versions. The configuration management system is responsible for maintaining user preferences, managing the `.dexter` directory structure, and ensuring API keys are securely handled across different providers.

---

## Configuration File Architecture

Dexter stores all persistent user settings in a single JSON file located at `settings.json` within the application data directory. This file contains key-value pairs for user preferences such as the active LLM provider, model selections, and search provider preferences. The path is resolved via the `dexterPath` utility [src/utils/config.ts:5]().

### Data Model

The `Config` interface defines the structure of the configuration object [src/utils/config.ts:21-33]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `provider` | `string` | The active LLM provider (e.g., "openai", "anthropic") [src/utils/config.ts:22]() |
| `modelId` | `string` | The specific model identifier (e.g., "gpt-5.5", "ollama:llama3.1") [src/utils/config.ts:23]() |
| `model` | `string` | **Legacy** key used for model selection in older versions [src/utils/config.ts:24]() |
| `webSearchPreferredProvider` | `'exa' \| 'perplexity' \| 'tavily'` | Preferred search engine for tools [src/utils/config.ts:25]() |
| `memory` | `object` | Configuration for the long-term memory system including embeddings [src/utils/config.ts:26-31]() |

**Sources:** [src/utils/config.ts:5-33](), [AGENTS.md:22]()

---

## Configuration Data Flow

The configuration system provides a functional API to interact with the filesystem. It utilizes synchronous I/O to ensure that settings are fully loaded or persisted before the application continues execution.

### Logic Flow: Natural Language to Code Entity

The following diagram maps high-level configuration actions to the specific functions implemented in `src/utils/config.ts` and environment management in `src/utils/env.ts`.

```mermaid
graph TD
    subgraph "User Actions"
        A["Start Application"]
        B["Change Provider"]
        C["Update API Key"]
    end

    subgraph "Code Entity Space (src/utils/config.ts & src/utils/env.ts)"
        A --> Load["loadConfig()"]
        B --> Set["setSetting(key, value)"]
        C --> SaveKey["saveApiKeyToEnv(key, value)"]
        
        Load --> Read["readFileSync(SETTINGS_FILE)"]
        Set --> Save["saveConfig(config)"]
        SaveKey --> WriteEnv["writeFileSync('.env')"]
        SaveKey --> ReloadEnv["dotenv.config({override: true})"]
        
        subgraph "Migration Logic"
            Load --> Mig2["DEPRECATED_MODEL_UPGRADES check"]
            Get["getSetting()"] --> Mig1["migrateModelToProvider(config)"]
        end
    end

    subgraph "Storage"
        Read -.-> File[".dexter/settings.json"]
        WriteEnv -.-> EnvFile[".env"]
    end
```

**Sources:** [src/utils/config.ts:35-115](), [src/utils/env.ts:49-95]()

---

## Environment and API Key Management

Dexter manages API keys primarily through `.env` files. The system includes utilities to check for existence and programmatically update these keys.

### Provider-to-Key Mapping
The system resolves which environment variable to use based on the provider ID by querying the provider registry [src/utils/env.ts:8-10](). For search providers, it uses a specialized map `SEARCH_PROVIDERS` [src/utils/env.ts:105-110]().

| Search Provider | Environment Variable |
| :--- | :--- |
| Exa | `EXASEARCH_API_KEY` |
| Perplexity | `PERPLEXITY_API_KEY` |
| Tavily | `TAVILY_API_KEY` |
| LangSearch | `LANGSEARCH_API_KEY` |

### Key Persistence
When a user provides a new API key via the UI, the `saveApiKeyToEnv` function performs a surgical update of the `.env` file [src/utils/env.ts:49-95]():
1. It reads the existing `.env` file if it exists [src/utils/env.ts:54-55]().
2. It parses lines to find the matching key while preserving comments and other variables [src/utils/env.ts:58-73]().
3. It appends the key if not found [src/utils/env.ts:75-80]().
4. It calls `config({ override: true })` from `dotenv` to refresh the `process.env` state in the running process [src/utils/env.ts:89]().

**Sources:** [src/utils/env.ts:8-126](), [env.example:1-35]()

---

## Migration and Versioning

Dexter implements a multi-stage migration strategy to handle breaking changes in configuration schema without requiring manual user intervention.

### 1. Model ID Upgrades
On every call to `loadConfig()`, the system checks if the current `modelId` exists in the `DEPRECATED_MODEL_UPGRADES` map [src/utils/config.ts:45-48](). If a match is found (e.g., `gpt-5.2` -> `gpt-5.5`), the value is updated and persisted automatically [src/utils/config.ts:17-19]().

### 2. Model-to-Provider Migration
Legacy versions stored a single `model` key. The `migrateModelToProvider` function handles the transition to the decoupled `provider` and `modelId` architecture [src/utils/config.ts:73-91]().

```mermaid
sequenceDiagram
    participant User as "App Logic"
    participant Config as "src/utils/config.ts"
    participant Map as "MODEL_TO_PROVIDER_MAP"
    participant FS as "Filesystem"

    User->>Config: getSetting('provider')
    Config->>Config: loadConfig()
    Config->>Config: migrateModelToProvider(config)
    Note over Config: Check if 'provider' exists
    alt Provider Missing & Legacy Model Exists
        Config->>Map: Lookup provider for legacy model
        Map-->>Config: Returns 'openai'
        Config->>Config: config.provider = 'openai'
        Config->>Config: delete config.model
        Config->>FS: saveConfig(config)
    end
    Config-->>User: Returns 'openai'
```

**Sources:** [src/utils/config.ts:8-19](), [src/utils/config.ts:73-91]()

---

## Implementation Details

### Core API Summary

| Function | Signature | Implementation Detail |
| :--- | :--- | :--- |
| `loadConfig` | `(): Config` | Returns `{}` if file is missing or JSON is invalid [src/utils/config.ts:35-54](). |
| `saveConfig` | `(config: Config): boolean` | Uses `JSON.stringify(config, null, 2)` and ensures directory exists [src/utils/config.ts:56-67](). |
| `getSetting` | `<T>(key: string, defaultValue: T): T` | Lazily triggers `migrateModelToProvider` for the `provider` key [src/utils/config.ts:93-102](). |
| `setSetting` | `(key: string, value: unknown): boolean` | Removes legacy `model` key if `provider` is updated [src/utils/config.ts:104-114](). |
| `saveApiKeyToEnv` | `(name: string, val: string): boolean` | Surgically updates `.env` and reloads `dotenv` [src/utils/env.ts:49-95](). |
| `checkApiKeyExists` | `(apiKeyName: string): boolean` | Validates key is present and not a placeholder (e.g. "your-...") [src/utils/env.ts:22-47](). |

### Version Management
Releases are managed via `scripts/release.sh`. This script bumps the version in `package.json`, creates a Git tag, and generates release notes by categorizing commits into "Changes" and "Fixes" [scripts/release.sh:48-71]().

**Sources:** [src/utils/config.ts:35-115](), [src/utils/env.ts:22-95](), [scripts/release.sh:1-117]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/types.ts](src/agent/types.ts)

</details>



This page documents the public API surface of Dexter's core components, including classes, functions, types, and interfaces. This is a technical reference for developers building on or extending Dexter.

For architectural context about how these components work together, see [Architecture](#3). For implementation guides on extending specific subsystems, see:
- Creating new tools: [Adding New Tools](#10.3)
- Implementing skills: [Creating Skills](#10.4)
- Understanding agent execution: [Agent Execution Flow](#3.2)

---

## API Surface Overview

The following diagram maps Dexter's public API surface by module:

**Diagram: API Module Organization**

```mermaid
graph TB
    subgraph "Agent_Module [src/agent/]"
        Agent["Agent class<br/>run(), create()"]
        ToolExecutor["AgentToolExecutor<br/>execute()"]
        Prompts["Prompt Functions<br/>buildSystemPrompt(), loadSoulDocument()"]
        Types["AgentConfig, AgentEvent<br/>TokenUsage, etc."]
    end
    
    subgraph "Tool_Module [src/tools/]"
        Registry["getTools()<br/>getToolConcurrencyMap()"]
        ToolTypes["StructuredToolInterface<br/>Tool implementations"]
    end
    
    subgraph "Model_Module [src/model/]"
        LLM["callLlmWithMessages()<br/>streamLlmWithMessages()"]
        Providers["resolveProvider()"]
    end
    
    subgraph "Utils_Module [src/utils/]"
        ChatHistory["InMemoryChatHistory"]
        Tokens["estimateTokens()<br/>getAutoCompactThreshold()"]
        AIMessage["extractTextContent()<br/>hasToolCalls()"]
        Storage["persistLargeResult()<br/>enforceResultBudget()"]
    end
    
    subgraph "Memory_Module [src/memory/]"
        MemoryManager["MemoryManager<br/>get(), listFiles()"]
        Flush["runMemoryFlush()<br/>shouldRunMemoryFlush()"]
    end
    
    Agent --> ToolExecutor
    Agent --> Prompts
    Agent --> LLM
    Agent --> Registry
    Agent --> Types
    Agent --> MemoryManager
```

**Sources:** [src/agent/agent.ts:40-75](), [src/agent/tool-executor.ts:18-30](), [src/agent/prompts.ts:100-120](), [src/memory/index.ts:1-20](), [src/tools/registry.ts:1-15]()

---

## Agent Class

The `Agent` class is the core orchestrator that handles the agent loop, tool execution, and context management. It is defined in [src/agent/agent.ts:40-75]().

### Constructor and Factory

The `Agent` class uses a private constructor and provides a static `create` factory method to handle asynchronous initialization of prompts, tool filtering, and memory context.

```typescript
// Factory method - preferred way to create instances
static async create(config?: AgentConfig): Promise<Agent>

// Private constructor
private constructor(
  config: AgentConfig,
  tools: StructuredToolInterface[],
  systemPrompt: string,
  concurrencyMap: Map<string, boolean>,
)
```

**Sources:** [src/agent/agent.ts:52-123]()

### AgentConfig Interface

The `AgentConfig` interface defines the behavior and constraints for an agent instance.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `model` | `string` | `'gpt-5.5'` | LLM model identifier |
| `maxIterations` | `number` | `10` | Maximum agent loop iterations |
| `signal` | `AbortSignal?` | `undefined` | Optional abort signal for cancellation |
| `memoryEnabled` | `boolean` | `true` | Enable persistent memory integration |
| `channel` | `string?` | `undefined` | Delivery channel (e.g., 'whatsapp', 'cli') |
| `toolAllowlist` | `string[]?` | `undefined` | Restrict agent to specific tools |

**Sources:** [src/agent/agent.ts:23-24](), [src/agent/types.ts:41-77]()

### Primary Method: run()

The `run()` method executes the agent loop and yields events as an async generator. It handles microcompaction, thinking stripping, streaming, and concurrent tool execution via the `AgentToolExecutor`.

```typescript
async *run(
  query: string, 
  inMemoryHistory?: InMemoryChatHistory
): AsyncGenerator<AgentEvent>
```

For details, see [Agent API](#11.1).

**Sources:** [src/agent/agent.ts:128-210]()

---

## Scratchpad & Context Management

While not a standalone class in the latest core loop, scratchpad logic and context management are handled through utility functions and the `RunContext`.

| Component | Purpose |
|-----------|---------|
| `createRunContext()` | Initializes state for a single `run()` call, including iteration tracking. |
| `microcompactMessages()` | Performs per-turn lightweight trimming of tool results to save tokens. |
| `compactContext()` | Threshold-based full compaction that summarizes tool results. |
| `persistLargeResult()` | Moves large tool outputs to disk, replacing them with a pointer in context. |

For details, see [Scratchpad API](#11.2).

**Sources:** [src/agent/run-context.ts:1-15](), [src/agent/microcompact.ts:1-10](), [src/agent/compact.ts:1-20](), [src/utils/tool-result-storage.ts:1-15]()

---

## Prompt Building Functions

Prompt functions are responsible for constructing the instructions sent to the LLM. They are defined in [src/agent/prompts.ts]().

| Function | Purpose |
|----------|---------|
| `buildSystemPrompt()` | Builds the main system instructions including tools, memory, and channel profiles. |
| `loadSoulDocument()` | Loads `SOUL.md` personality and identity guidelines. |
| `loadRulesDocument()` | Loads `RULES.md` research and formatting guidelines. |

For details, see [Prompt Functions](#11.3).

**Sources:** [src/agent/prompts.ts:98-120](), [src/agent/agent.ts:98-120]()

---

## Tool & Executor APIs

Tools are the capabilities available to the agent. The `AgentToolExecutor` manages their lifecycle, including concurrent execution and user approvals.

### AgentToolExecutor

The executor is responsible for mapping LLM `tool_calls` to actual implementation executions.

```typescript
class AgentToolExecutor {
  async *execute(
    toolCalls: ToolCall[],
    ctx: RunContext,
  ): AsyncGenerator<AgentEvent, ToolMessage[]>
}
```

For details, see [Tool APIs](#11.4) and [Tool Executor API](#11.5).

**Sources:** [src/agent/tool-executor.ts:60-70](), [src/agent/agent.ts:62-70]()

---

## Chat History & Memory

Dexter maintains short-term conversation context and long-term persistent storage.

### Chat History

| Class | Description |
|-------|-------------|
| `InMemoryChatHistory` | Manages current session turns, providing recent messages for the LLM prompt. |

**Sources:** [src/utils/in-memory-chat-history.ts:15-30]()

### Memory System

The `MemoryManager` coordinates persistent knowledge across sessions using a hybrid search system.

```typescript
const memoryManager = await MemoryManager.get();
const files = await memoryManager.listFiles();
const session = await memoryManager.loadSessionContext();
```

For details, see [Memory System API](#11.7).

**Sources:** [src/agent/agent.ts:104-110](), [src/memory/index.ts:1-10]()

---

## Type Reference

Dexter uses a comprehensive set of TypeScript interfaces for its event-driven architecture.

**Diagram: Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        Reasoning["'Thinking'"]
        Action["'Tool Call'"]
        Feedback["'Tool Result'"]
        Outcome["'Final Answer'"]
        Trimming["'Context Management'"]
    end

    subgraph "Code_Entity [src/agent/types.ts]"
        ThinkingEvent["ThinkingEvent"]
        ToolStartEvent["ToolStartEvent"]
        ToolEndEvent["ToolEndEvent"]
        DoneEvent["DoneEvent"]
        MicrocompactEvent["MicrocompactEvent"]
    end

    Reasoning -.-> ThinkingEvent
    Action -.-> ToolStartEvent
    Feedback -.-> ToolEndEvent
    Outcome -.-> DoneEvent
    Trimming -.-> MicrocompactEvent
```

**Diagram: System Components to Code Entities**

```mermaid
graph LR
    subgraph "System_Function"
        Loop["'Agent Loop'"]
        Execution["'Tool Execution'"]
        Context["'Context Trimming'"]
        History["'Short-term Memory'"]
    end

    subgraph "Code_Symbol"
        AgentClass["Agent.run()"]
        ExecutorClass["AgentToolExecutor.execute()"]
        CompactFunc["microcompactMessages()"]
        HistoryClass["InMemoryChatHistory"]
    end

    Loop --> AgentClass
    Execution --> ExecutorClass
    Context --> CompactFunc
    History --> HistoryClass
```

For a full list of types, see [Type Reference](#11.8).

**Sources:** [src/agent/types.ts:91-230](), [src/agent/agent.ts:149-160](), [src/agent/tool-executor.ts:60-65]()

---

# Page: Agent API

# Agent API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/types.ts](src/agent/types.ts)

</details>



This page provides the complete API reference for the `Agent` class, which is the core orchestrator of Dexter's autonomous reasoning system. The `Agent` class manages the iterative loop, coordinates tool execution through `AgentToolExecutor`, handles context management via microcompaction and full compaction, and integrates persistent memory.

For architectural context on agent execution flow, see page 3.2. For prompt construction details, see page 3.3. For scratchpad operations, see page 4.2.

---

## Agent Class Overview

The `Agent` class, defined in [src/agent/agent.ts:40-331](), implements a reasoning engine that supports concurrent tool execution, streaming LLM responses, and proactive context window management.

**Agent Initialization and Components**

```mermaid
graph TB
    AgentConfig["AgentConfig<br/>{model, maxIterations, signal,<br/>requestToolApproval, memoryEnabled}"]
    
    AgentCreate["Agent.create(config)<br/>src/agent/agent.ts:77-123"]
    
    AgentCreate -->|"calls"| GetTools["getTools(model)<br/>src/tools/registry.ts:79"]
    AgentCreate -->|"calls"| MemoryMgr["MemoryManager.get()<br/>src/memory/index.ts:104"]
    AgentCreate -->|"calls"| BuildPrompt["buildSystemPrompt()<br/>src/agent/prompts.ts:112"]
    AgentCreate -->|"calls"| Constructor["new Agent(config, tools, systemPrompt)<br/>src/agent/agent.ts:52-75"]
    
    Constructor -->|"initializes"| ToolExecutor["AgentToolExecutor<br/>src/agent/tool-executor.ts:62"]
    Constructor -->|"stores"| SystemPrompt["this.systemPrompt"]
    Constructor -->|"configures"| Memory["this.memoryEnabled"]
    
    GetTools -->|"provides"| ToolsArray["StructuredToolInterface[]"]
    ToolsArray -->|"used by"| ToolExecutor
    
    Constructor -->|"returns"| AgentInstance["Agent instance"]
```

Sources: [src/agent/agent.ts:40-123](), [src/agent/types.ts:41-77]()

---

## Agent.create() Static Method

### Signature

```typescript
static async create(config: AgentConfig = {}): Promise<Agent>
```

The primary way to instantiate an Agent. This method performs asynchronous initialization, including loading the `SOUL.md` document [src/agent/agent.ts:98](), user-defined `RULES.md` [src/agent/agent.ts:99](), and initializing the `MemoryManager` to inject long-term context into the system prompt [src/agent/agent.ts:104-110]().

It also handles channel-specific tool filtering, such as removing interactive tools like `ask_user_question` for non-CLI channels [src/agent/agent.ts:86-88]().

Sources: [src/agent/agent.ts:77-123]()

### AgentConfig Interface

The configuration object supports the following properties:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `model` | `string` | `"gpt-5.5"` | LLM model identifier [src/agent/agent.ts:58]() |
| `maxIterations` | `number` | `10` | Maximum reasoning loops before termination [src/agent/agent.ts:59]() |
| `signal` | `AbortSignal` | `undefined` | Signal for cancelling execution [src/agent/agent.ts:72]() |
| `channel` | `string` | `undefined` | Delivery channel (e.g., `"whatsapp"`, `"cli"`) [src/agent/types.ts:51]() |
| `memoryEnabled` | `boolean` | `true` | Enable/disable persistent memory integration [src/agent/agent.ts:73]() |
| `requestToolApproval` | `Function` | `undefined` | Callback for sensitive tool approvals [src/agent/types.ts:55]() |
| `messageQueue` | `MessageQueue` | `undefined` | Queue for mid-run message injection [src/agent/types.ts:63]() |
| `toolAllowlist` | `string[]` | `undefined` | Restrict agent to specific tools [src/agent/types.ts:68]() |

Sources: [src/agent/types.ts:41-77](), [src/agent/agent.ts:23-24]()

---

## run() Method

### Signature

```typescript
async *run(
  query: string, 
  inMemoryHistory?: InMemoryChatHistory
): AsyncGenerator<AgentEvent>
```

An async generator that manages the complete execution lifecycle. It yields `AgentEvent` objects for real-time UI updates while handling tool results, reasoning continuity, and context overflows [src/agent/agent.ts:128-266]().

### Execution Flow

**Agent.run() Reasoning Loop**

```mermaid
sequenceDiagram
    participant Caller
    participant Agent["Agent.run()"]
    participant Microcompact["microcompactMessages()"]
    participant LLM["streamLlmWithMessages()"]
    participant ToolExecutor["AgentToolExecutor"]
    participant Memory["runMemoryFlush()"]
    
    Caller->>Agent: run(query)
    
    loop While iteration < maxIterations
        Agent->>Microcompact: Per-turn lightweight trimming
        Microcompact-->>Agent: yield MicrocompactEvent
        
        Agent->>Agent: stripOldThinking(keep=2)
        
        Agent->>LLM: Stream LLM response
        LLM-->>Agent: yield ThinkingEvent / ToolCalls
        
        alt Has Tool Calls
            Agent->>ToolExecutor: executeAll(toolCalls)
            ToolExecutor-->>Agent: yield ToolStart/End/Error
            
            opt Memory Flush Needed
                Agent->>Memory: runMemoryFlush()
                Memory-->>Agent: yield MemoryFlushEvent
            end
            
            Agent->>Agent: compactContext() if threshold met
        else Final Answer
            Agent->>Agent: yield DoneEvent
            Note over Agent: Break Loop
        end
    end
```

Sources: [src/agent/agent.ts:149-266](), [src/agent/microcompact.ts:10-44](), [src/agent/compact.ts:25-80]()

### Context Management Strategies

The Agent employs three layers of context management:

1.  **Microcompaction**: Performed every iteration via `microcompactMessages()`. It clears older `ToolMessage` content while preserving the last 3 rounds of results [src/agent/microcompact.ts:10-44]().
2.  **Reasoning Stripping**: `stripOldThinking()` removes `<thinking>` blocks from all but the most recent `AIMessage` objects to save tokens while maintaining continuity [src/agent/agent.ts:316-331]().
3.  **Full Compaction**: When tokens exceed a threshold, `compactContext()` uses an LLM to summarize conversation history into a concise "State of the Union" [src/agent/compact.ts:25-80]().

---

## Agent Events

The `Agent.run()` method yields a discriminated union of `AgentEvent` types defined in [src/agent/types.ts:88-246]().

| Event Type | Properties | Description |
|------------|------------|-------------|
| `thinking` | `message: string` | Streaming reasoning text from the model [src/agent/types.ts:94]() |
| `tool_start`| `tool: string`, `args: object` | Execution of a tool has begun [src/agent/types.ts:102]() |
| `tool_end`  | `result: string`, `duration: number` | Tool execution finished successfully [src/agent/types.ts:113]() |
| `microcompact`| `cleared: number`, `tokensSaved: number` | Lightweight trimming of old tool results [src/agent/types.ts:227]() |
| `compaction` | `phase: 'start' \| 'end'`, `success: boolean` | Full context summarization lifecycle [src/agent/types.ts:238]() |
| `context_cleared`| `clearedCount: number` | Truncation due to context overflow error [src/agent/types.ts:181]() |
| `memory_flush`| `phase: 'start' \| 'end'` | Periodic sync of short-term memory to disk [src/agent/types.ts:201]() |
| `stream_progress`| `charDelta: number`, `mode: StreamMode` | Incremental character progress in stream [src/agent/types.ts:216]() |
| `done`      | `answer: string`, `toolCalls: object[]` | Final completion of the agent task [src/agent/types.ts:245]() |

Sources: [src/agent/types.ts:88-246]()

---

## Internal Implementation Details

### Tool Execution Logic
The agent utilizes `AgentToolExecutor` to handle execution. Tools are executed via `executeAll()`, which manages concurrency and user approvals [src/agent/agent.ts:211](). Read-only tools are executed concurrently based on the `concurrencyMap` [src/agent/agent.ts:62-64]().

### Context Overflow Recovery
If an LLM call fails with a context overflow, the agent catches the error and attempts recovery via `truncateMessages()`, which removes the oldest `OVERFLOW_KEEP_ROUNDS` rounds and retries [src/agent/agent.ts:175-182]().

### Memory Integration
The agent checks if a memory flush is needed after tool executions. If `shouldRunMemoryFlush()` returns true, it triggers `runMemoryFlush()`, which persists new facts to the memory store [src/agent/agent.ts:234-242]().

**Code Entity Association**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["'What is AAPL revenue?'"]
        Thinking["'I need to search...'"]
        ToolResult["'Revenue is $394B'"]
    end

    subgraph "Code Entity Space"
        HumanMsg["HumanMessage<br/>src/agent/agent.ts:144"]
        ThinkEvent["ThinkingEvent<br/>src/agent/types.ts:94"]
        ToolMsg["ToolMessage<br/>src/agent/agent.ts:213"]
        RunCtx["RunContext<br/>src/agent/run-context.ts:16"]
    end

    UserQuery -.-> HumanMsg
    Thinking -.-> ThinkEvent
    ToolResult -.-> ToolMsg
    ToolMsg -.-> RunCtx
```

Sources: [src/agent/agent.ts:128-266](), [src/agent/types.ts:88-246](), [src/agent/run-context.ts:1-35]()

---

## Prompt Construction

The system prompt is dynamically assembled in `buildSystemPrompt()` unless an override is provided [src/agent/agent.ts:94-121]().

1.  **Soul & Rules**: Injects content from `SOUL.md` and `RULES.md` [src/agent/agent.ts:98-99]().
2.  **Memory Context**: Retrieves session context and file lists from `MemoryManager` [src/agent/agent.ts:104-110]().
3.  **Channel Profile**: Injects behavior and formatting rules specific to the output channel (CLI, WhatsApp, etc.) [src/agent/agent.ts:115]().
4.  **Group Context**: Adds specific instructions for group chat environments if applicable [src/agent/agent.ts:116]().

Sources: [src/agent/agent.ts:93-121](), [src/agent/prompts.ts:208-278]()

---

# Page: Scratchpad API

# Scratchpad API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/scratchpad.ts](src/agent/scratchpad.ts)
- [src/utils/index.ts](src/utils/index.ts)

</details>



This page documents the `Scratchpad` class and related type definitions. The Scratchpad serves as the agent's working memory during query execution, providing append-only JSONL persistence, tool result management, and soft limit warnings to guide LLM behavior. It also handles context management strategies such as tool result clearing and compaction.

## Overview

The Scratchpad is the single source of truth for all agent work on a query. It stores:
- The original query.
- Tool results with full data.
- Thinking/reasoning traces.
- Tool usage statistics for soft limit warnings and repetition detection.
- Context management state (cleared indices and compaction summaries).

All data is persisted to append-only JSONL files in `.dexter/scratchpad/` for debugging and history tracking.

**Sources:** [src/agent/scratchpad.ts:55-83](), [src/agent/scratchpad.ts:405-416]()

## Type Definitions

### ToolCallRecord

Record of a tool call for external consumers (e.g., `DoneEvent`).

```typescript
export interface ToolCallRecord {
  tool: string;
  args: Record<string, unknown>;
  result: string;
}
```

**Sources:** [src/agent/scratchpad.ts:9-13]()

### ScratchpadEntry

JSONL log entry format. Each line in the JSONL file is one entry.

```typescript
export interface ScratchpadEntry {
  type: 'init' | 'tool_result' | 'thinking';
  timestamp: string;
  // For init/thinking:
  content?: string;
  // For tool_result:
  toolName?: string;
  args?: Record<string, unknown>;
  result?: unknown; // Stored as parsed object when possible, string otherwise
}
```

**Sources:** [src/agent/scratchpad.ts:15-24]()

### ToolLimitConfig

Configuration for tool call limits and similarity detection.

```typescript
export interface ToolLimitConfig {
  maxCallsPerTool: number;      // Default: 3
  similarityThreshold: number;  // 0-1, Default: 0.7
}
```

**Sources:** [src/agent/scratchpad.ts:29-34](), [src/agent/scratchpad.ts:50-53]()

### ToolUsageStatus

Status of tool usage for graceful exit mechanism.

```typescript
export interface ToolUsageStatus {
  toolName: string;
  callCount: number;
  maxCalls: number;
  remainingCalls: number;
  recentQueries: string[];
  isBlocked: boolean;
  blockReason?: string;
}
```

**Sources:** [src/agent/scratchpad.ts:39-47]()

## Scratchpad Class

### Constructor

```typescript
constructor(query: string, limitConfig?: Partial<ToolLimitConfig>)
```

Creates a new `Scratchpad` instance. It creates the `.dexter/scratchpad/` directory using `dexterPath`, generates a unique filename based on an MD5 hash of the query and a timestamp, and writes an `init` entry.

**Filename format:** `YYYY-MM-DD-HHMMSS_{12-char-hash}.jsonl`

**Sources:** [src/agent/scratchpad.ts:84-101](), [src/agent/scratchpad.ts:67-68](), [src/agent/scratchpad.ts:4-4]()

---

### Data Storage Methods

#### addToolResult()

```typescript
addToolResult(
  toolName: string,
  args: Record<string, unknown>,
  result: string
): void
```

Adds a tool result. The `result` string is safely parsed into an object via `parseResultSafely()` if it is valid JSON to ensure the JSONL log remains readable.

**Sources:** [src/agent/scratchpad.ts:108-120](), [src/agent/scratchpad.ts:418-428]()

#### addThinking()

```typescript
addThinking(thought: string): void
```

Appends a thinking/reasoning trace to the scratchpad as a `ScratchpadEntry` with type `thinking`.

**Sources:** [src/agent/scratchpad.ts:321-323]()

---

### Tool Limit & Graceful Exit

The `Scratchpad` implements a **soft limit system**. It does not hard-block calls but provides warnings to the LLM to prevent infinite loops or redundant searches.

#### canCallTool()

```typescript
canCallTool(toolName: string, query?: string): { allowed: boolean; warning?: string }
```

Checks if a tool call should proceed.
- **Over limit:** If `currentCount >= maxCallsPerTool`, returns a warning suggesting alternative tools or search terms.
- **Similarity:** If the `query` is similar to a previous one (using Jaccard similarity), warns the LLM that it is repeating itself.
- **Approaching limit:** Warns when only one call remains (`currentCount === maxCalls - 1`).

**Sources:** [src/agent/scratchpad.ts:131-175]()

#### recordToolCall()

```typescript
recordToolCall(toolName: string, query?: string): void
```

Updates the internal `toolCallCounts` and `toolQueries` history for a tool. This should be called after a tool successfully returns data.

**Sources:** [src/agent/scratchpad.ts:180-191]()

#### formatToolUsageForPrompt()

```typescript
formatToolUsageForPrompt(): string | null
```

Formats tool usage status as a markdown string for injection into the agent's system or iteration prompt, helping the LLM stay aware of its own limits.

**Sources:** [src/agent/scratchpad.ts:233-249]()

---

### Context Management Methods

The `Scratchpad` supports two strategies for managing growing context windows: **Clearing** (removing old results) and **Compaction** (summarizing history).

#### clearOldToolResults()

```typescript
clearOldToolResults(keepCount: number = 5): number
```

Marks older `tool_result` entries as "cleared" by adding their indices to the `clearedToolIndices` Set. These entries remain in the JSONL file but are excluded from subsequent `getToolResults()` calls.

**Sources:** [src/agent/scratchpad.ts:340-362](), [src/agent/scratchpad.ts:77]()

#### setCompactionSummary()

```typescript
setCompactionSummary(summary: string): void
```

Sets a `compactionSummary` and updates the `compactionBoundaryIndex`. Subsequent calls to `getToolResults()` will return this summary followed by any new results added after the boundary.

**Sources:** [src/agent/scratchpad.ts:370-374](), [src/agent/scratchpad.ts:81-82]()

---

## Scratchpad Data Flow

**Diagram: Scratchpad Integration in Agent Loop**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input Query"]
        LLMThought["LLM Reasoning/Thought"]
    end

    subgraph "Code Entity Space: Scratchpad API"
        ScratchpadClass["class Scratchpad"]
        JSONL[".jsonl Persistent File"]
        AddTool["addToolResult()"]
        AddThink["addThinking()"]
        CanCall["canCallTool()"]
        RecordCall["recordToolCall()"]
    end

    UserQuery -->|"constructor(query)"| ScratchpadClass
    ScratchpadClass -->|"append()"| JSONL
    LLMThought -->|"addThinking(thought)"| AddThink
    AddThink -->|"append()"| JSONL
    
    subgraph "Tool Execution Flow"
        Agent["Agent.run()"]
        Agent -->|"canCallTool(name, query)"| CanCall
        CanCall -->|"Warning if repetitive"| Agent
        Agent -->|"recordToolCall()"| RecordCall
        RecordCall --> ScratchpadClass
        Agent -->|"addToolResult()"| AddTool
        AddTool --> JSONL
    end
```

**Sources:** [src/agent/scratchpad.ts:66-120](), [src/agent/scratchpad.ts:131-144](), [src/agent/scratchpad.ts:180-191]()

---

## Context Retrieval Methods

#### getToolResults()

```typescript
getToolResults(): string[]
```

Returns the formatted tool results for the LLM prompt.
1. If **Compaction** is active: Returns the `compactionSummary` + any results added after the `compactionBoundaryIndex`.
2. If **Clearing** is active: Returns only the results that haven't been added to `clearedToolIndices`.
3. Otherwise: Returns all results.

**Sources:** [src/agent/scratchpad.ts:285-316]()

#### getToolCallRecords()

```typescript
getToolCallRecords(): ToolCallRecord[]
```

Returns a list of all tool calls and results by reading the JSONL file and filtering for `tool_result` types. This is used for the final `DoneEvent`.

**Sources:** [src/agent/scratchpad.ts:386-398]()

---

## Repetition Detection

The `Scratchpad` uses Jaccard similarity to detect if an agent is performing the same search repeatedly.

**Diagram: Similarity Logic**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Q1["'What is Apple's revenue?'"]
        Q2["'Apple revenue results'"]
    end

    subgraph "Code Entity Space: Scratchpad Repetition Detection"
        Tokenize["tokenizeQuery()"]
        Jaccard["calculateJaccardSimilarity()"]
        FindSim["findSimilarQuery()"]
        Threshold["limitConfig.similarityThreshold (0.7)"]
    end

    Q1 --> Tokenize
    Q2 --> Tokenize
    Tokenize -->|"Set A: {apple, revenue}"| Jaccard
    Tokenize -->|"Set B: {apple, revenue, results}"| Jaccard
    Jaccard -->|"Score: 0.66"| Threshold
    Threshold -->|"Result: Below Threshold"| FindSim
    FindSim -->|"allowed: true"| CanCall["canCallTool()"]
```

**Sources:** [src/agent/scratchpad.ts:255-278](), [src/agent/scratchpad.ts:149-163]()

## Summary of Key Metrics

| Metric | Default Value | Description |
| :--- | :--- | :--- |
| `maxCallsPerTool` | 3 | Suggested limit before the LLM is warned to try a different approach. |
| `similarityThreshold` | 0.7 | Jaccard similarity score required to trigger a repetition warning. |
| `keepCount` | 5 | Default number of recent tool results to preserve when clearing context via `clearOldToolResults()`. |

**Sources:** [src/agent/scratchpad.ts:50-53](), [src/agent/scratchpad.ts:340-341]()

---

# Page: Prompt Functions

# Prompt Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/prompts.ts](src/agent/prompts.ts)

</details>



This page documents the prompt building functions used throughout Dexter's agent execution. These functions construct the various prompts sent to LLMs at different stages of execution, including system prompts, group chat context, and iteration instructions.

For the overall prompt system architecture, see [Prompt System](3.3). For how prompts are used within the agent execution loop, see [Agent Orchestrator](4.1).

---

## Prompt System Overview

Dexter uses a structured set of prompt building functions to orchestrate agent execution. The system is designed to be dynamic, incorporating user-defined rules, persistent memory, and channel-specific formatting.

| Function | Stage | Purpose |
|----------|-------|---------|
| `buildSystemPrompt()` | Initialization | Core agent behavior, tools, skills, and memory |
| `buildGroupSection()` | Initialization | Context for WhatsApp/Group interactions |
| `loadSoulDocument()` | Initialization | Loads agent personality from `SOUL.md` |
| `loadRulesDocument()` | Initialization | Loads custom research rules from `RULES.md` |

All prompt functions are primarily located in [src/agent/prompts.ts:1-273]().

**Sources:** [src/agent/prompts.ts:1-273]()

---

## Prompt Construction Flow

The following diagram illustrates how the `Agent` class aggregates various data sources to construct the final system prompt.

**System Prompt Assembly**

```mermaid
graph TD
    AgentCreate["Agent.create()"]
    
    subgraph "Data Fetching"
        LoadSoul["loadSoulDocument()"]
        LoadRules["loadRulesDocument()"]
        LoadMem["MemoryManager.loadSessionContext()"]
        GetTools["getTools(model)"]
        GetSkills["discoverSkills()"]
    end

    subgraph "Prompt Assembly"
        BuildSystem["buildSystemPrompt()"]
        BuildGroup["buildGroupSection()"]
        BuildSkills["buildSkillsSection()"]
        BuildMem["buildMemorySection()"]
    end

    LoadSoul --> BuildSystem
    LoadRules --> BuildSystem
    LoadMem --> BuildSystem
    GetTools --> BuildSystem
    GetSkills --> BuildSkills
    BuildSkills --> BuildSystem
    BuildMem --> BuildSystem
    BuildGroup --> BuildSystem
    
    BuildSystem --> FinalPrompt["Final SystemMessage"]
    AgentCreate --> FinalPrompt
```

**Sources:** [src/agent/agent.ts:72-100](), [src/agent/prompts.ts:206-258]()

---

## Code-to-Natural-Language Mapping

The prompt system acts as the bridge between structured code entities and the natural language instructions provided to the LLM.

**Entity Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        Registry["buildCompactToolDescriptions()"]
        Skills["buildSkillMetadataSection()"]
        Paths["dexterPath('RULES.md')"]
        Profile["getChannelProfile(channel)"]
    end

    subgraph "Natural Language Prompt Space"
        ToolList["## Available Tools section"]
        SkillList["## Available Skills section"]
        RulesSection["## Custom Rules section"]
        FormatRules["## Response Format section"]
    end

    Registry -.-> ToolList
    Skills -.-> SkillList
    Paths -.-> RulesSection
    Profile -.-> FormatRules
```

**Sources:** [src/agent/prompts.ts:1-2](), [src/agent/prompts.ts:67-86](), [src/agent/prompts.ts:206-258]()

---

## Core Helper Functions

### getCurrentDate()
Returns the current date formatted for prompt inclusion, providing temporal context to the LLM.
- **Implementation:** [src/agent/prompts.ts:19-27]()
- **Format:** Long form (e.g., "Monday, January 1, 2024").

### loadSoulDocument()
Loads the agent's "personality" or "soul" from a markdown file. It first checks for a user-defined `SOUL.md` in the `.dexter/` directory using `dexterPath('SOUL.md')` before falling back to the bundled version [src/agent/prompts.ts:32-48]().
- **Implementation:** [src/agent/prompts.ts:32-48]()

### loadRulesDocument()
Loads user-defined research rules from `.dexter/RULES.md`. These rules allow users to customize the agent's research methodology.
- **Implementation:** [src/agent/prompts.ts:54-61]()

**Sources:** [src/agent/prompts.ts:19-61]()

---

## System Prompt Components

### buildSystemPrompt()
The primary entry point for creating the agent's system instructions. It combines identity, tools, memory, and channel-specific formatting.

**Function Signature:**
```typescript
export function buildSystemPrompt(
  model: string,
  soulContent?: string | null,
  channel?: string,
  groupContext?: GroupContext,
  memoryFiles: string[] = [],
  memoryContext?: string | null,
  rulesContent?: string | null,
): string
```

**Key Sections:**
1.  **Identity & Soul:** Injects content from `SOUL.md` [src/agent/prompts.ts:219-223]().
2.  **Channel Profile:** Applies formatting based on the delivery channel (e.g., CLI vs. WhatsApp) via `getChannelProfile` [src/agent/prompts.ts:225-230]().
3.  **Group Context:** Adds instructions for group chat behavior if `groupContext` is provided [src/agent/prompts.ts:232-234]().
4.  **Tools & Skills:** Lists available tools using `buildCompactToolDescriptions` and discovered skills via `buildSkillsSection` [src/agent/prompts.ts:236-240]().
5.  **Memory:** Injects known facts about the user and persistent file lists [src/agent/prompts.ts:242-247]().
6.  **Rules:** Appends custom research rules from `RULES.md` [src/agent/prompts.ts:249-253]().

**Sources:** [src/agent/prompts.ts:206-258]()

---

### buildMemorySection()
Constructs the `## Memory` section of the prompt. This section instructs the agent on how to use `memory_search`, `memory_get`, and `memory_update`.

**Implementation:** [src/agent/prompts.ts:88-119]()

**Key Instructions:**
- **Recalling:** Instructs the agent to ALWAYS call `memory_search` before giving personalized financial advice — including buy/sell decisions, portfolio suggestions, or trade sizing [src/agent/prompts.ts:105-108]().
- **Storage:** Explicitly forbids using `write_file` or `edit_file` for memory files, requiring `memory_update` instead [src/agent/prompts.ts:113-114]().

**Sources:** [src/agent/prompts.ts:88-119]()

---

### buildSkillsSection()
Orchestrates the discovery and inclusion of complex multi-step workflows.

**Implementation:** [src/agent/prompts.ts:67-86]()

- **Discovery:** Calls `discoverSkills()` to find available skills [src/agent/prompts.ts:68]().
- **Metadata:** Uses `buildSkillMetadataSection()` to generate the prompt text [src/agent/prompts.ts:74]().
- **Policy:** Enforces that skills should be invoked immediately as the first action when relevant and must not be re-invoked for the same query [src/agent/prompts.ts:83-85]().

**Sources:** [src/agent/prompts.ts:67-86]()

---

### buildGroupSection()
Provides specific behavioral guidelines for when Dexter is participating in a group chat (typically via WhatsApp).

**Implementation:** [src/agent/prompts.ts:180-203]()

**Group Behavior Guidelines:**
- Address the person who mentioned the agent by name [src/agent/prompts.ts:191]().
- Keep responses concise for the group environment [src/agent/prompts.ts:193]().
- Reference recent group context and avoid repeating information [src/agent/prompts.ts:192-194]().

**Sources:** [src/agent/prompts.ts:180-203]()

---

## Formatting and Channels

Dexter uses `ChannelProfile` to adjust its output style based on where the message is displayed.

### Channel Profile Interface
The `ChannelProfile` defines how the agent should behave and format its responses for a specific interface.
```typescript
export interface ChannelProfile {
  label: string;
  preamble: string;
  behavior: string[];
  responseFormat: string[];
  tables: string | null;
}
```
**Sources:** [src/agent/types.ts:12-23]()

### Table Formatting Policy
The system prompt enforces a strict markdown table format to ensure compatibility with terminal rendering:
- Must start and end with `|` [src/agent/prompts.ts:151]().
- Use `|---|` separators [src/agent/prompts.ts:153]().
- Compact design: Max 2-3 columns, abbreviated headers (e.g., "Rev" instead of "Revenue"), and compact numbers (e.g., "102.5B") [src/agent/prompts.ts:159-164]().

**Sources:** [src/agent/prompts.ts:147-165]()

---

## Context Management in Prompts

The `Agent` class performs "Microcompaction" and reasoning stripping before sending messages to the LLM to keep the prompt within token limits.

### Microcompacting
The `microcompactMessages` function is called at the start of every iteration to perform lightweight trimming of old `ToolMessage` content [src/agent/agent.ts:130-134]().

### Reasoning Stripping
To save tokens, the agent strips old `<thinking>` blocks from previous `AIMessages`, typically keeping only the last 2 rounds for continuity [src/agent/agent.ts:137]().

**Sources:** [src/agent/agent.ts:126-137](), [src/agent/microcompact.ts]()

---

# Page: Tool APIs

# Tool APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/finance/index.ts](src/tools/finance/index.ts)
- [src/tools/index.ts](src/tools/index.ts)
- [src/tools/registry.ts](src/tools/registry.ts)

</details>



This document provides comprehensive API reference documentation for Dexter's tool registry system. It covers the interfaces and functions used to register, discover, and access tools that the agent can invoke during its execution loop.

## Overview

The tool API consists of core functions and interfaces defined in [src/tools/registry.ts:1-223](). These APIs provide the agent with access to all available tools, their rich descriptions for prompt injection, and mechanisms for conditional tool inclusion based on environment configuration. Dexter uses a "Registry" pattern to decouple tool implementation from agent orchestration.

## Core Interface

### RegisteredTool

The `RegisteredTool` interface represents a tool entry in the registry, containing the executable tool instance, its metadata, and descriptions optimized for different prompt strategies.

```typescript
export interface RegisteredTool {
  name: string;
  tool: StructuredToolInterface;
  description: string;
  compactDescription: string;
  concurrencySafe: boolean;
}
```

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `name` | `string` | Unique identifier for the tool, matching the tool's internal `name` property. [src/tools/registry.ts:29-29]() |
| `tool` | `StructuredToolInterface` | The executable LangChain tool instance implementing the tool's logic. [src/tools/registry.ts:31-31]() |
| `description` | `string` | Rich, multi-paragraph description including "When to Use" and "When NOT to Use" sections. [src/tools/registry.ts:33-33]() |
| `compactDescription` | `string` | A 1-2 sentence description for token-optimized system prompts. [src/tools/registry.ts:35-35]() |
| `concurrencySafe` | `boolean` | Flag indicating if the tool can execute concurrently with other safe tools. [src/tools/registry.ts:37-37]() |

**Sources:** [src/tools/registry.ts:27-38]()

---

## Tool Registry Functions

### getToolRegistry

The primary function for accessing all registered tools with their complete metadata.

```typescript
export function getToolRegistry(model: string): RegisteredTool[]
```

**Parameters:**
- `model` (`string`): The LLM model name. This is required because some tools (like `get_financials` or `read_filings`) are factory-instantiated and may require model-specific configuration. [src/tools/registry.ts:47-47]()

**Returns:**
- `RegisteredTool[]`: Array of all registered tools, including conditionally-available tools based on environment configuration. [src/tools/registry.ts:48-217]()

**Behavior:**
1. **Core Financial Tools**: Includes `get_financials`, `get_market_data`, `read_filings`, and `stock_screener`. [src/tools/registry.ts:49-76]()
2. **Agentic Tools**: Includes `spawn_subagent` for task delegation [src/tools/registry.ts:78-83]() and `ask_user_question` for interactive queries [src/tools/registry.ts:85-90]().
3. **Web & Browser Tools**: Includes `web_fetch` [src/tools/registry.ts:92-97]() and the Playwright-based `browser` tool [src/tools/registry.ts:99-104]().
4. **Filesystem Tools**: Includes `read_file`, `write_file`, and `edit_file`. [src/tools/registry.ts:106-125]()
5. **System & Memory Tools**: Includes `heartbeat` [src/tools/registry.ts:127-132](), `cron` [src/tools/registry.ts:134-139](), and the memory suite (`memory_search`, `memory_get`, `memory_update`) [src/tools/registry.ts:141-160]().
6. **Web Search**: Conditionally builds a fallback chain (Exa, Perplexity, Tavily, LangSearch) based on available environment keys. [src/tools/registry.ts:165-201]()
7. **Skills**: Dynamically discovers and registers the `skill` tool if valid skill definitions exist via `discoverSkills`. [src/tools/registry.ts:211-215]()

**Sources:** [src/tools/registry.ts:47-217](), [src/tools/finance/index.ts:10-13]()

### getTools

Convenience function that extracts just the tool instances for binding to the LLM.

```typescript
export function getTools(model: string): StructuredToolInterface[]
```

**Usage:**
This is used during the agent initialization phase to bind tools to the LLM via `llm.bindTools(tools)`.

**Sources:** [src/tools/registry.ts:225-227]()

### buildCompactToolDescriptions

Generates a token-efficient summary of all available tools for use in iteration prompts.

```typescript
export function buildCompactToolDescriptions(model: string): string
```

**Returns:**
A formatted string of tool names and their `compactDescription` fields.

**Sources:** [src/tools/registry.ts:247-251]()

---

## Tool Implementation & Data Flow

Dexter standardizes tool output using a unified structure to ensure the agent receives structured JSON containing both data and metadata.

### Financial Tool Factories
Financial tools are created via factory functions to allow for model-specific optimizations or context injection.

| Factory Function | Created Tool | File Path |
|------------------|--------------|-----------|
| `createGetFinancials` | `get_financials` | [src/tools/finance/get-financials.ts]() |
| `createGetMarketData` | `get_market_data` | [src/tools/finance/get-market-data.ts]() |
| `createReadFilings` | `read_filings` | [src/tools/finance/read-filings.ts]() |
| `createScreenStocks` | `stock_screener` | [src/tools/finance/screen-stocks.ts]() |

**Sources:** [src/tools/finance/index.ts:10-13](), [src/tools/registry.ts:49-76]()

**Diagram: Natural Language to Code Entity Mapping (Financial Data Flow)**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["'Show me AAPL's 2023 revenue and net income'"]
    end

    subgraph "AgentDecisionSpace"
        Agent["Agent Orchestrator"]
        Registry["getToolRegistry(model)"]
    end

    subgraph "CodeEntitySpace_FinanceTools"
        direction LR
        ToolCall["get_financials"]
        Factory["createGetFinancials (src/tools/finance/get-financials.ts)"]
        Logic["getIncomeStatements (src/tools/finance/fundamentals.ts)"]
    end

    UserQuery --> Agent
    Agent --> Registry
    Registry -- "initializes" --> Factory
    Factory -- "returns" --> ToolCall
    Agent -- "invokes" --> ToolCall
    ToolCall --> Logic
```
**Sources:** [src/tools/registry.ts:47-55](), [src/tools/finance/index.ts:1-10]()

---

## Tool Execution Architecture

The following diagram illustrates how tools are registered and subsequently consumed by the orchestrator.

**Diagram: Tool Registration and Consumption Architecture**

```mermaid
graph TB
    subgraph "ToolImplementationSpace"
        F1["src/tools/finance/get-financials.ts"]
        S1["src/tools/search/index.ts"]
        M1["src/tools/memory/index.ts"]
        K1["src/tools/skill.ts"]
    end

    subgraph "RegistrySpace_src_tools_registry_ts"
        RT["RegisteredTool Interface"]
        GTR["getToolRegistry(model)"]
        BCTD["buildCompactToolDescriptions(model)"]
        EnvLogic{"Environment Check"}
    end

    subgraph "AgentExecutionSpace"
        Agent["Agent Orchestrator"]
        Prompt["Prompt System"]
    end

    F1 --> GTR
    S1 --> EnvLogic
    M1 --> GTR
    K1 --> GTR
    EnvLogic -- "EXASEARCH_API_KEY?" --> GTR
    
    GTR -- "getTools()" --> Agent
    GTR -- "buildCompactToolDescriptions()" --> Prompt
    
    Agent -- "tool_call" --> F1
    Agent -- "tool_call" --> S1
```
**Sources:** [src/tools/registry.ts:47-217](), [src/tools/index.ts:1-16]()

---

## Tool API Reference Table

| Tool Name | Class/Instance Factory | Description Constant | Concurrency |
|-----------|----------------|--------------------|-------------|
| `get_financials` | `createGetFinancials` | `GET_FINANCIALS_DESCRIPTION` | Safe |
| `get_market_data` | `createGetMarketData` | `GET_MARKET_DATA_DESCRIPTION` | Safe |
| `web_search` | `createWebSearchTool` | `WEB_SEARCH_DESCRIPTION` | Safe |
| `x_search` | `xSearchTool` | `X_SEARCH_DESCRIPTION` | Safe |
| `write_file` | `writeFileTool` | `WRITE_FILE_DESCRIPTION` | **Unsafe** |
| `memory_update`| `memoryUpdateTool` | `MEMORY_UPDATE_DESCRIPTION` | **Unsafe** |
| `skill` | `skillTool` | `SKILL_TOOL_DESCRIPTION` | Safe |
| `spawn_subagent` | `createSpawnSubagent` | `SPAWN_SUBAGENT_DESCRIPTION` | Safe |
| `ask_user_question` | `createAskUserQuestion` | `ASK_USER_QUESTION_DESCRIPTION` | **Unsafe** |

**Sources:** [src/tools/registry.ts:49-215](), [src/tools/finance/index.ts:1-13](), [src/tools/search/index.ts:3-15]()

---

# Page: Tool Executor API

# Tool Executor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/tool-executor.ts](src/agent/tool-executor.ts)
- [src/controllers/agent-runner.ts](src/controllers/agent-runner.ts)
- [src/tools/subagent/types.ts](src/tools/subagent/types.ts)

</details>



## Purpose and Scope

The `AgentToolExecutor` class is a core component responsible for the lifecycle of tool execution within Dexter's iterative loop. It handles complex requirements such as parallel execution for read-only tools, sequential execution with manual approval gates for sensitive operations, progress streaming, and integration with the context management system via the `Scratchpad`.

**Sources**: [src/agent/tool-executor.ts:1-41](), [src/agent/run-context.ts:1-20]()

---

## Class Architecture

The `AgentToolExecutor` manages state related to tool approvals and concurrency limits during a single agent run. It operates within a `RunContext` which provides access to the `Scratchpad` and token tracking.

### Constructor and Configuration

[src/agent/tool-executor.ts:42-63]()

```typescript
constructor(
  private readonly toolMap: Map<string, StructuredToolInterface>,
  private readonly concurrencyMap: Map<string, boolean>,
  private readonly signal?: AbortSignal,
  private readonly requestToolApproval?: (request: {
    tool: string;
    args: Record<string, unknown>;
  }) => Promise<ApprovalDecision>,
  sessionApprovedTools?: Set<string>,
  maxConcurrency?: number,
  private readonly requestUserInput?: (request: {
    questions: Question[];
  }) => Promise<UserAnswers>,
)
```

| Property | Description |
| :--- | :--- |
| `toolMap` | Registry mapping tool names to LangChain `StructuredToolInterface` implementations. |
| `concurrencyMap` | Boolean map indicating if a tool is "safe" for parallel execution (typically read-only tools). |
| `sessionApprovedTools` | A `Set` tracking tools granted "allow-session" permission by the user. |
| `maxConcurrency` | Caps the number of parallel tool invocations (default: 10). |
| `requestUserInput` | Callback for tools (like `ask_user_question`) to prompt the user for data. |

**Sources**: [src/agent/tool-executor.ts:28-63]()

---

## Tool Execution Strategy

Dexter optimizes execution by partitioning tool calls into batches based on their concurrency safety.

### Partitioning and Batching

The `partitionToolCalls` method groups consecutive concurrent-safe tools together while keeping non-concurrent tools (like file writes) in individual serial batches. It also performs skill deduplication by checking `ctx.scratchpad.hasExecutedSkill`.

[src/agent/tool-executor.ts:86-111]()

```mermaid
graph TD
    A["AIMessage.tool_calls"] --> B["partitionToolCalls()"]
    B --> SK["ctx.scratchpad.hasExecutedSkill()"]
    SK -- "Already Run" --> SKIP["Skip Tool Call"]
    SK -- "New" --> C{"Is Tool Concurrent-Safe?"}
    C -- "Yes" --> D["Add to current Concurrent Batch"]
    C -- "No" --> E["Create Serial Batch"]
    D --> F["executeBatchConcurrently()"]
    E --> G["executeSingleWithId()"]
    F --> H["all() (concurrency helper)"]
    G --> I["Sequential Execution"]
```

**Sources**: [src/agent/tool-executor.ts:65-84](), [src/agent/tool-executor.ts:90-111](), [src/agent/tool-executor.ts:116-122]()

---

## Tool Approval & Safety

Sensitive tools that modify the environment require explicit user intervention unless previously authorized for the session.

### Approval Flow Logic

The executor identifies sensitive tools via the `TOOLS_REQUIRING_APPROVAL` constant: `['write_file', 'edit_file']`.

[src/agent/tool-executor.ts:28-28](), [src/agent/tool-executor.ts:136-149]()

```mermaid
sequenceDiagram
    participant Executor as "AgentToolExecutor"
    participant Controller as "AgentRunnerController"
    participant Tool as "Tool Implementation"

    Executor->>Executor: "requiresApproval(toolName)?"
    alt "Requires Approval"
        Executor->>Controller: "requestToolApproval({tool, args})"
        Note over Controller: "src/controllers/agent-runner.ts:225"
        Controller-->>Executor: "ApprovalDecision ('allow' | 'allow-session' | 'deny')"
        
        alt "decision == 'deny'"
            Executor-->>Executor: "yield ToolDeniedEvent"
            Note over Executor: "Stop Execution"
        else "decision == 'allow-session'"
            Executor->>Executor: "Add all TOOLS_REQUIRING_APPROVAL to sessionApprovedTools"
        end
    end
    Executor->>Tool: "invoke(args, config)"
```

**Sources**: [src/agent/tool-executor.ts:127-149](), [src/agent/tool-executor.ts:211-213](), [src/controllers/agent-runner.ts:225-231]()

---

## Progress and Event System

The executor uses a `ProgressChannel` to stream real-time updates from tools to the UI.

### Event Lifecycle

As a tool executes, the following events are yielded to the agent orchestrator:

| Event Type | Description | Source |
| :--- | :--- | :--- |
| `tool_approval` | Emitted when an approval request is resolved. | [src/agent/tool-executor.ts:139]() |
| `tool_denied` | Emitted when the user rejects a tool execution request. | [src/agent/tool-executor.ts:141]() |
| `tool_limit` | Emitted if `Scratchpad` detects a soft limit warning. | [src/agent/tool-executor.ts:154]() |
| `tool_start` | Marks the beginning of actual tool invocation. | [src/agent/tool-executor.ts:157]() |
| `tool_progress` | Real-time status updates from the tool's `onProgress` metadata. | [src/agent/tool-executor.ts:182]() |
| `tool_end` | Success event containing the result and execution duration. | [src/agent/tool-executor.ts:189]() |
| `tool_error` | Failure event capturing the error message. | [src/agent/tool-executor.ts:195]() |

### Implementation Detail: Progress Channel

[src/agent/tool-executor.ts:167-184]()

The executor wraps the tool invocation in a promise and simultaneously iterates over the `ProgressChannel`. This ensures that even if a tool takes a long time to return (e.g., `web_fetch` or `read_filings`), the UI receives constant status updates.

**Sources**: [src/agent/tool-executor.ts:19-26](), [src/agent/tool-executor.ts:167-184]()

---

## Context and Memory Integration

The executor is tightly coupled with the `Scratchpad` to ensure every tool interaction is recorded for the LLM's context and for limit enforcement.

### Scratchpad Interaction Flow

[src/agent/tool-executor.ts:186-198]()

1.  **Pre-check**: Calls `ctx.scratchpad.canCallTool()` to check for repetitive queries or rate limits.
2.  **Execution**: Invokes the tool via `tool.invoke()`.
3.  **Recording**:
    *   `recordToolCall(name, query)`: Updates internal counters for usage tracking.
    *   `addToolResult(name, args, result)`: Appends the tool output to the message history.

**Sources**: [src/agent/tool-executor.ts:152-155](), [src/agent/tool-executor.ts:186-198]()

---

## Data Flow: Natural Language to Tool Execution

This diagram shows how a natural language request from a user flows through the system entities to become a tool execution.

```mermaid
graph TD
    User["User Query (Natural Language)"] --> Runner["AgentRunnerController.runQuery()"]
    Runner --> Agent["Agent.run()"]
    Agent --> LLM["LLM (Chat Model)"]
    LLM -- "ToolCall (JSON)" --> Executor["AgentToolExecutor.executeAll()"]
    Executor --> Partition["partitionToolCalls()"]
    Partition -- "Concurrent" --> Batch["executeBatchConcurrently()"]
    Partition -- "Serial" --> Single["executeSingleWithId()"]
    Single --> ToolMap["toolMap.get(toolName)"]
    ToolMap --> Tool["StructuredToolInterface.invoke()"]
    Tool -- "Result" --> Scratchpad["Scratchpad.addToolResult()"]
```

**Sources**: [src/controllers/agent-runner.ts:149-180](), [src/agent/tool-executor.ts:69-84](), [src/agent/tool-executor.ts:162-176](), [src/agent/tool-executor.ts:191-192]()

---

## Method Reference

### executeAll()
Iterates through all `tool_calls` in an `AIMessage`. It performs skill deduplication by checking `ctx.scratchpad.hasExecutedSkill(skillName)` before processing and partitions calls into batches.
**Sources**: [src/agent/tool-executor.ts:69-84](), [src/agent/tool-executor.ts:90-111]()

### executeSingleWithId() (private)
The core logic for a single tool call. Handles the full lifecycle: Extraction of query strings (via `extractQueryFromArgs`), approval checks for sensitive tools, limit warnings, invocation via LangChain, and scratchpad updates.
**Sources**: [src/agent/tool-executor.ts:127-200]()

### extractQueryFromArgs() (private)
Heuristic to find the "intent" of a tool call. It looks for keys like `query`, `search`, `question`, `q`, `text`, or `input` to pass to the `Scratchpad` for limit checking.
**Sources**: [src/agent/tool-executor.ts:202-208]()

### requiresApproval() (private)
Checks if the tool name is present in the `TOOLS_REQUIRING_APPROVAL` array.
**Sources**: [src/agent/tool-executor.ts:211-213]()

---

# Page: Chat History APIs

# Chat History APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/in-memory-chat-history.ts](src/utils/in-memory-chat-history.ts)
- [src/utils/long-term-chat-history.ts](src/utils/long-term-chat-history.ts)
- [src/utils/tokens.ts](src/utils/tokens.ts)

</details>



This document provides a comprehensive technical reference for Dexter's chat history management system. It covers the `InMemoryChatHistory` class used for active session context and the `LongTermChatHistory` class used for persistent message storage and CLI input navigation.

## Overview

Dexter employs a dual-layered chat history strategy. `InMemoryChatHistory` manages the immediate conversational context, including LLM-generated summaries and message selection for token efficiency. `LongTermChatHistory` provides a file-based persistence layer primarily used for the CLI's command history and session recovery.

### System Architecture & Data Flow

The following diagram illustrates how these components bridge the natural language interaction space with the underlying code entities.

**Chat History Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Input String"]
        AgentResponse["Final Markdown Answer"]
        Summary["1-2 Sentence Summary"]
    end

    subgraph "Code Entity Space (src/utils/)"
        IMCH["InMemoryChatHistory"]
        LTCH["LongTermChatHistory"]
        Msg["Message Interface"]
        ConvEntry["ConversationEntry Interface"]
    end

    subgraph "Persistence (Filesystem)"
        ChatJSON[".dexter/messages/chat_history.json"]
    end

    UserQuery -->|"saveUserQuery()"| IMCH
    UserQuery -->|"addUserMessage()"| LTCH
    AgentResponse -->|"saveAnswer()"| IMCH
    AgentResponse -->|"updateAgentResponse()"| LTCH

    IMCH -->|"implements"| Msg
    LTCH -->|"implements"| ConvEntry

    LTCH -->|"writes to"| ChatJSON
    
    subgraph "Logic Flow"
        IMCH -->|"generateSummary()"| LLM["callLlm()"]
        IMCH -->|"getRecentTurnsAsMessages()"| Agent["Agent Class"]
    end
```

**Sources:** [src/utils/in-memory-chat-history.ts:1-147](), [src/utils/long-term-chat-history.ts:1-138]()

---

## InMemoryChatHistory

The `InMemoryChatHistory` class manages multi-turn conversation state within a single execution session. It stores user queries, final answers, and generates summaries to stay within context window limits.

### Key Interfaces

#### Message
Represents a single conversation turn. [src/utils/in-memory-chat-history.ts:10-15]()
*   `id`: `number` - Sequential identifier. [src/utils/in-memory-chat-history.ts:11-11]()
*   `query`: `string` - The original user input. [src/utils/in-memory-chat-history.ts:12-12]()
*   `answer`: `string | null` - The final response from the agent. [src/utils/in-memory-chat-history.ts:13-13]()
*   `summary`: `string | null` - A brief LLM-generated summary of the answer. [src/utils/in-memory-chat-history.ts:14-14]()

### Core Methods

| Method | Description |
| :--- | :--- |
| `saveUserQuery(query)` | Appends a new query to the internal `messages` array with null answer/summary. [src/utils/in-memory-chat-history.ts:69-76]() |
| `saveAnswer(answer)` | Updates the last message with the final answer and triggers `generateSummary()`. [src/utils/in-memory-chat-history.ts:81-89]() |
| `getRecentTurnsAsMessages(limit)` | Converts history into LangChain `BaseMessage` objects. It provides full answers for the most recent 3 turns (`FULL_ANSWER_TURNS`) and summaries for older turns. [src/utils/in-memory-chat-history.ts:102-122]() |
| `generateSummary(query, answer)` | Private method that calls the LLM to condense an answer into 1-2 sentences for future context injection. [src/utils/in-memory-chat-history.ts:47-64]() |
| `pruneLastTurn()` | Removes the last message from history, typically used to discard `HEARTBEAT_OK` turns. [src/utils/in-memory-chat-history.ts:135-139]() |

### Context Compression Strategy
To manage the context window, `InMemoryChatHistory` uses a "sliding detail" window:
1.  **Full Detail:** The most recent 3 turns (`FULL_ANSWER_TURNS`) include the complete `answer` text. [src/utils/in-memory-chat-history.ts:5-5](), [src/utils/in-memory-chat-history.ts:112-114]()
2.  **Summarized Detail:** Turns older than the limit use the `summary` generated by the LLM. [src/utils/in-memory-chat-history.ts:115-115]()
3.  **Hard Limit:** The total history is capped by `maxTurns` (default 10). [src/utils/in-memory-chat-history.ts:4-4](), [src/utils/in-memory-chat-history.ts:32-35]()

**Sources:** [src/utils/in-memory-chat-history.ts:1-147]()

---

## LongTermChatHistory

The `LongTermChatHistory` class handles persistent storage in `.dexter/messages/chat_history.json`. It is primarily utilized by the CLI to provide "up-arrow" history navigation and to keep a permanent log of interactions.

### Data Structure
It uses a **Stack Ordering** (most recent at index 0) for $O(1)$ access to the latest entries. [src/utils/long-term-chat-history.ts:9-9]()

#### ConversationEntry
[src/utils/long-term-chat-history.ts:10-15]()
*   `id`: `string` - Timestamp-based ID. [src/utils/long-term-chat-history.ts:11-11]()
*   `timestamp`: `string` - ISO format. [src/utils/long-term-chat-history.ts:12-12]()
*   `userMessage`: `string` - User input. [src/utils/long-term-chat-history.ts:13-13]()
*   `agentResponse`: `string | null` - Persistent record of the agent's reply. [src/utils/long-term-chat-history.ts:14-14]()

### Implementation Details

*   **Storage Path:** Data is stored in `.dexter/messages/chat_history.json`. [src/utils/long-term-chat-history.ts:21-22](), [src/utils/long-term-chat-history.ts:35-35]()
*   **Deduplication:** The `getMessageStrings()` method deduplicates consecutive identical queries (similar to `HISTCONTROL=ignoredups` in bash). [src/utils/long-term-chat-history.ts:126-137]()
*   **Lazy Loading:** The `load()` method is called internally by `addUserMessage` and `updateAgentResponse` if the history hasn't been initialized. [src/utils/long-term-chat-history.ts:83-85](), [src/utils/long-term-chat-history.ts:104-106]()

**Sources:** [src/utils/long-term-chat-history.ts:1-138]()

---

## Token Estimation & Limits

Chat history management relies on the `tokens.ts` utility to determine when history or context windows need management.

| Constant | Value | Description |
| :--- | :--- | :--- |
| `AUTOCOMPACT_BUFFER_TOKENS` | 13,000 | Buffer kept before context limit to trigger compaction. [src/utils/tokens.ts:27-27]() |
| `MAX_OUTPUT_TOKENS_FOR_SUMMARY` | 20,000 | Tokens reserved for the model to generate its response. [src/utils/tokens.ts:30-30]() |
| `CONTEXT_THRESHOLD` | 100,000 | Fallback threshold for memory flushes. [src/utils/tokens.ts:61-61]() |
| `DEFAULT_CONTEXT_WINDOW` | 128,000 | Fallback window if provider doesn't specify one. [src/utils/tokens.ts:33-33]() |

**Estimation Logic:**
Dexter uses a conservative character-based estimation for performance: `Math.ceil(text.length / 3.5)`. [src/utils/tokens.ts:18-20]()

**Sources:** [src/utils/tokens.ts:1-66]()

---

## Scratchpad Interaction

While not strictly "Chat History," the `Scratchpad` manages the history of **internal tool calls** for a single query. It is the "short-term memory" of the agent's current thought process.

**Agent Execution Interaction Flow**

```mermaid
sequenceDiagram
    participant A as "Agent Class"
    participant S as "Scratchpad Class"
    participant L as "LongTermChatHistory Class"

    A->>L: "addUserMessage(query)"
    A->>S: "new Scratchpad(query)"
    Note over S: "Creates .jsonl file in .dexter/scratchpad/"
    
    loop "Tool Iteration"
        A->>S: "canCallTool(toolName)"
        S-->>A: "{ allowed: true, warning?: string }"
        A->>S: "addToolResult(name, args, result)"
        S->>S: "Appends to JSONL file"
    end

    A->>L: "updateAgentResponse(finalAnswer)"
```

### Tool Limits
The `Scratchpad` enforces limits to prevent infinite loops and context overflow. The system maintains a constant `KEEP_TOOL_USES` to determine how many recent tool results are preserved when clearing context. [src/utils/tokens.ts:66-66]()

**Sources:** [src/utils/long-term-chat-history.ts:82-112](), [src/utils/tokens.ts:1-66]()

---

# Page: Memory System API

# Memory System API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory/chunker.ts](src/memory/chunker.ts)
- [src/memory/database.ts](src/memory/database.ts)
- [src/memory/embeddings.ts](src/memory/embeddings.ts)
- [src/memory/flush.ts](src/memory/flush.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/memory/indexer.ts](src/memory/indexer.ts)
- [src/memory/search.ts](src/memory/search.ts)
- [src/memory/store.ts](src/memory/store.ts)
- [src/memory/types.ts](src/memory/types.ts)
- [src/tools/memory/memory-search.ts](src/tools/memory/memory-search.ts)

</details>



The Memory System provides Dexter with a persistent, long-term memory layer that transcends individual chat sessions. It utilizes a hybrid search approach—combining vector embeddings for semantic recall and FTS5 (Full-Text Search) for precise keyword matching—to retrieve user preferences, financial goals, and historical context.

## System Architecture

The memory system is managed by the `MemoryManager`, which coordinates between file-based storage (`MemoryStore`), a relational/vector index (`MemoryDatabase`), and an automated background indexing process (`MemoryIndexer`).

### Code Entity Map: Memory Components
This table maps the high-level functional areas to the specific classes and files that implement them.

| Functional Area | Code Entity | File Path |
|:---|:---|:---|
| **Orchestration** | `MemoryManager` | [src/memory/index.ts:55-72]() |
| **Persistence** | `MemoryStore` | [src/memory/store.ts:19-20]() |
| **Search Engine** | `MemoryDatabase` | [src/memory/database.ts:116-117]() |
| **Search Logic** | `hybridSearch` | [src/memory/search.ts:31-44]() |
| **Background Sync** | `MemoryIndexer` | [src/memory/indexer.ts:11-28]() |
| **Embeddings** | `MemoryEmbeddingClient` | [src/memory/types.ts:92-97]() |

### Data Flow: Memory Search & Retrieval
The following diagram illustrates how a natural language query is transformed into a set of ranked memory results.

```mermaid
graph TD
  User["User/Agent Query"] -- "query string" --> MM["MemoryManager.search()"]
  MM -- "call" --> HS["hybridSearch()"]
  
  subgraph "Code Entity Space"
    HS -- "embedSingleQuery()" --> EC["MemoryEmbeddingClient"]
    HS -- "searchVector()" --> MDB["MemoryDatabase (SQLite)"]
    HS -- "searchKeyword()" --> MDB
    
    MDB -- "FTS5 Match" --> KC["Keyword Candidates"]
    MDB -- "Cosine Similarity" --> VC["Vector Candidates"]
    
    KC --> Merge["Weighted Merge"]
    VC --> Merge
    
    Merge -- "applyTemporalDecay()" --> TD["Temporal Decay Logic"]
    TD -- "applyMMRToHybridResults()" --> MMR["MMR Diversity Filter"]
  end
  
  MMR -- "MemorySearchResult[]" --> User
```
Sources: [src/memory/index.ts:138-165](), [src/memory/search.ts:31-145](), [src/memory/database.ts:271-330]()

---

## Core Components

### MemoryManager
The `MemoryManager` is a singleton that provides the primary API for the rest of the system. It handles initialization, configuration resolution, and provides methods for searching and updating memory.

*   **Initialization**: Loads configuration from `getSetting('memory')` and initializes the `MemoryDatabase` and `MemoryIndexer` [src/memory/index.ts:45-117]().
*   **Availability**: Checks if memory is enabled and the database is healthy via `isAvailable()` [src/memory/index.ts:119-121]().
*   **Session Context**: Loads `MEMORY.md` and recent daily logs into the agent's prompt context via `loadSessionContext()` [src/memory/index.ts:216-219]().
*   **Update Interface**: Provides high-level methods like `appendLongTermMemory`, `appendDailyMemory`, and `editMemory` which automatically mark the indexer as dirty [src/memory/index.ts:172-192]().

### MemoryDatabase
A wrapper around SQLite (using `bun:sqlite` or `better-sqlite3`) that manages the persistent index [src/memory/database.ts:135-163]().

*   **Schema**: Maintains a `chunks` table for raw text and metadata, and a `chunks_fts` virtual table for keyword search [src/memory/database.ts:38-72]().
*   **Hybrid Search**:
    *   `searchVector`: Performs cosine similarity in-memory against BLOB embeddings stored in SQLite [src/memory/database.ts:271-300]().
    *   `searchKeyword`: Uses SQLite FTS5 with an `AND` query for precise matching [src/memory/database.ts:302-330]().
*   **Embedding Cache**: Stores generated embeddings in the `embedding_cache` table to avoid redundant API calls to providers [src/memory/database.ts:60-66](), [src/memory/database.ts:187-208]().

### MemoryStore
Handles the physical file operations within the `~/.dexter/memory` directory [src/memory/store.ts:22-24]().

*   **File Structure**: Manages `MEMORY.md` (long-term facts) and daily logs formatted as `YYYY-MM-DD.md` [src/memory/store.ts:7-17]().
*   **CRUD Operations**: Provides safe methods to append, edit, and delete text within memory files while preventing directory traversal [src/memory/store.ts:57-82](), [src/memory/store.ts:149-157]().
*   **Session Context Loader**: Aggregates files for the current session context window based on a token budget [src/memory/store.ts:118-146]().

### MemoryIndexer
A background service that monitors memory files and chat history for changes.

*   **Watching**: Uses `node:fs` to watch the memory directory and `chat_history.json` [src/memory/indexer.ts:38-67]().
*   **Syncing**: When files change, it re-chunks the text using `chunkMemoryText`, generates embeddings for new content, and updates the `MemoryDatabase` [src/memory/indexer.ts:91-166]().
*   **Session Indexing**: Optionally indexes past conversation transcripts to allow the agent to recall previous interactions [src/memory/indexer.ts:168-205]().

Sources: [src/memory/index.ts:55-234](), [src/memory/database.ts:38-330](), [src/memory/store.ts:19-158](), [src/memory/indexer.ts:11-205](), [src/memory/chunker.ts:62-139]()

---

## Search & Ranking Logic

The `hybridSearch` function implements a multi-stage pipeline to ensure relevant and diverse results [src/memory/search.ts:31-145]().

| Stage | Description | Code Reference |
|:---|:---|:---|
| **1. Retrieval** | Executes vector and keyword searches in parallel using `searchVector` and `searchKeyword`. | [src/memory/search.ts:49-51]() |
| **2. Weighted Merge** | Combines scores using `vectorWeight` (default 0.7) and `textWeight` (default 0.3). | [src/memory/search.ts:85-92]() |
| **3. Temporal Decay** | Scores for daily logs decay over time (half-life of 30 days), while `MEMORY.md` remains evergreen. | [src/memory/search.ts:128-134]() |
| **4. MMR Re-ranking** | Maximal Marginal Relevance ensures the top results are not redundant by diversifying the result set. | [src/memory/search.ts:137-141]() |

Sources: [src/memory/search.ts:31-145](), [src/memory/index.ts:18-33]()

---

## Memory Tools

The memory system is exposed to the agent via specialized tools.

### `memory_search`
Allows the agent to perform semantic and keyword searches over its long-term memory [src/tools/memory/memory-search.ts:26-46]().
*   **Usage**: The agent is instructed to use this before giving personalized advice or recalling user preferences [src/tools/memory/memory-search.ts:6-20]().
*   **Implementation**: Invokes `MemoryManager.search(query)` and returns formatted results including snippets and source metadata [src/tools/memory/memory-search.ts:31-45]().

### Memory Flush (Automatic)
When a session context nears the token limit, the system can trigger a "Memory Flush" to capture important information before compaction.
*   **Logic**: `shouldRunMemoryFlush` determines if the current context token count exceeds the `CONTEXT_THRESHOLD` [src/memory/flush.ts:27-37]().
*   **Function**: `runMemoryFlush` calls the LLM with a specialized prompt to summarize durable facts (financial goals, risk tolerance, portfolio decisions) [src/memory/flush.ts:7-25](), [src/memory/flush.ts:39-69]().
*   **Storage**: Summarized facts are appended to the daily memory file via `manager.appendDailyMemory` [src/memory/flush.ts:67-68]().

Sources: [src/tools/memory/memory-search.ts:6-46](), [src/memory/flush.ts:1-70]()

---

# Page: Type Reference

# Type Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/types.ts](src/agent/types.ts)
- [src/tools/ask-user-question/types.ts](src/tools/ask-user-question/types.ts)
- [src/tools/subagent/spawn-subagent.ts](src/tools/subagent/spawn-subagent.ts)

</details>



This page provides a comprehensive reference for all TypeScript types and interfaces used throughout the Dexter codebase. These type definitions establish the contracts between different system components and ensure type safety across the agent execution pipeline, event system, and tool infrastructure.

---

## Core Agent Configuration Types

### AgentConfig

The `AgentConfig` interface defines the configuration options for creating and running an agent instance. It coordinates model selection, iteration limits, and integration with external systems like the message queue and memory manager.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `model` | `string` | No | Model identifier (e.g., `'gpt-4o'`, `'claude-3-5-sonnet-20240620'`) [src/agent/types.ts:42-43]() |
| `modelProvider` | `string` | No | Provider name (e.g., `'openai'`, `'anthropic'`, `'google'`, `'ollama'`) [src/agent/types.ts:44-45]() |
| `maxIterations` | `number` | No | Maximum agent loop iterations (default: 10) [src/agent/types.ts:46-47]() |
| `signal` | `AbortSignal` | No | Signal for cancelling agent execution [src/agent/types.ts:48-49]() |
| `channel` | `string` | No | Delivery channel (e.g., `'whatsapp'`, `'cli'`) affecting formatting [src/agent/types.ts:50-51]() |
| `groupContext` | `GroupContext` | No | Context for group chat interactions [src/agent/types.ts:52-53]() |
| `requestToolApproval` | `function` | No | Callback for requesting user approval for sensitive tools [src/agent/types.ts:54-55]() |
| `requestUserInput` | `function` | No | CLI-only: called when the agent asks interactive questions [src/agent/types.ts:56-57]() |
| `sessionApprovedTools` | `Set<string>` | No | Shared set of session-approved tool names [src/agent/types.ts:58-59]() |
| `memoryEnabled` | `boolean` | No | Enable/disable persistent memory integration [src/agent/types.ts:60-61]() |
| `messageQueue` | `MessageQueue` | No | Queue for mid-run injection of user messages [src/agent/types.ts:62-63]() |
| `toolAllowlist` | `string[]` | No | Restrict agent to a subset of tools [src/agent/types.ts:65-68]() |
| `systemPromptOverride`| `string` | No | Use a custom system prompt instead of the default [src/agent/types.ts:69-74]() |
| `agentLabel` | `string` | No | Optional short label used to prefix nested progress lines [src/agent/types.ts:75-76]() |

**Sources:** [src/agent/types.ts:41-77]()

### ApprovalDecision

User's response to a tool approval prompt. This type controls tool execution authorization flow.

```typescript
export type ApprovalDecision = 'allow-once' | 'allow-session' | 'deny';
```

| Value | Behavior |
|-------|----------|
| `'allow-once'` | Approve this single invocation only [src/agent/types.ts:32-32]() |
| `'allow-session'` | Approve all invocations of this tool for the rest of the session [src/agent/types.ts:33-33]() |
| `'deny'` | Reject and immediately end the agent's turn [src/agent/types.ts:34-34]() |

**Sources:** [src/agent/types.ts:30-36]()

---

## Event System Types

The event system provides real-time streaming feedback about agent execution. All events extend from the `AgentEvent` union type.

### Event Type Hierarchy

```mermaid
graph TB
    AgentEvent["AgentEvent (Union Type)"]
    
    ThinkingEvent["ThinkingEvent"]
    ToolStartEvent["ToolStartEvent"]
    ToolProgressEvent["ToolProgressEvent"]
    ToolEndEvent["ToolEndEvent"]
    ToolErrorEvent["ToolErrorEvent"]
    ToolApprovalEvent["ToolApprovalEvent"]
    ToolDeniedEvent["ToolDeniedEvent"]
    ToolLimitEvent["ToolLimitEvent"]
    ContextClearedEvent["ContextClearedEvent"]
    MicrocompactEvent["MicrocompactEvent"]
    CompactionEvent["CompactionEvent"]
    MemoryRecalledEvent["MemoryRecalledEvent"]
    MemoryFlushEvent["MemoryFlushEvent"]
    QueueDrainEvent["QueueDrainEvent"]
    StreamProgressEvent["StreamProgressEvent"]
    DoneEvent["DoneEvent"]
    
    AgentEvent --> ThinkingEvent
    AgentEvent --> ToolStartEvent
    AgentEvent --> ToolProgressEvent
    AgentEvent --> ToolEndEvent
    AgentEvent --> ToolErrorEvent
    AgentEvent --> ToolApprovalEvent
    AgentEvent --> ToolDeniedEvent
    AgentEvent --> ToolLimitEvent
    AgentEvent --> ContextClearedEvent
    AgentEvent --> MicrocompactEvent
    AgentEvent --> CompactionEvent
    AgentEvent --> MemoryRecalledEvent
    AgentEvent --> MemoryFlushEvent
    AgentEvent --> QueueDrainEvent
    AgentEvent --> StreamProgressEvent
    AgentEvent --> DoneEvent
    
    ToolStartEvent -.lifecycle.-> ToolEndEvent
    ToolStartEvent -.lifecycle.-> ToolErrorEvent
    ToolStartEvent -.progress.-> ToolProgressEvent
```

**Sources:** [src/agent/types.ts:88-255]()

### Tool Execution Events

#### ToolStartEvent
Emitted when tool execution begins. Includes a `toolCallId` for tracking concurrent execution.
- `tool`: Name of the tool [src/agent/types.ts:104]()
- `args`: Arguments passed to the tool [src/agent/types.ts:105]()
- `toolCallId`: Unique ID from the LLM message [src/agent/types.ts:107]()

#### ToolEndEvent
Emitted on successful completion.
- `result`: The stringified output of the tool [src/agent/types.ts:117]()
- `duration`: Execution time in ms [src/agent/types.ts:118]()

#### ToolProgressEvent
Mid-execution progress update, often from a subagent tool.
- `message`: Progress message [src/agent/types.ts:140]()
- `toolCallId`: Routes progress to the correct row in concurrent execution [src/agent/types.ts:142]()

**Sources:** [src/agent/types.ts:102-143]()

---

## UI and Display Types

### StreamProgressEvent

Represents the current activity of the model within a streamed turn, providing character deltas for the UI working indicator.

```typescript
export interface StreamProgressEvent {
  type: 'stream_progress';
  charDelta: number;
  mode: StreamMode;
}
```

**Sources:** [src/agent/types.ts:216-220]()

### Natural Language to Code Entity Mapping

This diagram bridges the conceptual "Agent States" seen by the user to the internal TypeScript entities and components.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Thinking["'Thinking...'"]
        ToolUse["'Running Tool'"]
        Waiting["'Waiting for Approval'"]
    end

    subgraph "CodeEntitySpace"
        WS["StreamMode Type"]
        AE["AgentEvent Union"]
        SP["StreamProgressEvent"]
        TSE["ToolStartEvent"]
        TAE["ToolApprovalEvent"]
        
        WS -- "defines state for" --> Thinking
        TSE -- "represents" --> ToolUse
        TAE -- "represents" --> Waiting
        
        SP -- "contains" --> WS
        AE -- "wraps" --> SP
        AE -- "wraps" --> TSE
        AE -- "wraps" --> TAE
    end

    [src/agent/types.ts:210-210] --> WS
    [src/agent/types.ts:88-255] --> AE
    [src/agent/types.ts:216-220] --> SP
```

**Sources:** [src/agent/types.ts:210-210](), [src/agent/types.ts:88-255](), [src/agent/types.ts:216-220]()

---

## Tool Interaction Types

### Interactive Questions (ask_user_question)

When the agent requires interactive input via the `ask_user_question` tool, it uses specific interfaces to define the questionnaire structure.

| Interface | Description |
|-----------|-------------|
| `Question` | Defines a single question with options, headers, and multi-select capability [src/tools/ask-user-question/types.ts:17-29]() |
| `QuestionOption` | A selectable choice within a question [src/tools/ask-user-question/types.ts:9-14]() |
| `QuestionAnswer` | The user's response to a single question [src/tools/ask-user-question/types.ts:32-43]() |
| `UserAnswers` | The full result set from an interactive session [src/tools/ask-user-question/types.ts:46-50]() |

**Sources:** [src/tools/ask-user-question/types.ts:1-50]()

### Subagent Progress Encoding

Subagents communicate their progress back to the parent agent using an encoded string format.

| Property | Type | Description |
|----------|------|-------------|
| `toolUseCount` | `number` | Total tools invoked by subagent [src/tools/subagent/spawn-subagent.ts:114]() |
| `tokens` | `number \| null` | Estimated or actual token usage [src/tools/subagent/spawn-subagent.ts:121]() |
| `activity` | `string` | Summarized activity (e.g., "Searched 3x, read 2 sources") [src/tools/subagent/spawn-subagent.ts:126]() |
| `done` | `boolean` | Completion status [src/tools/subagent/spawn-subagent.ts:127]() |

**Sources:** [src/tools/subagent/spawn-subagent.ts:13-27](), [src/tools/subagent/spawn-subagent.ts:113-130]()

---

## Data Structure References

### Message

The `Message` interface represents a single turn in the conversation history.

| Property | Type | Description |
|----------|------|-------------|
| `role` | `'user' \| 'assistant' \| 'tool'` | The sender role [src/agent/types.ts:83]() |
| `content` | `string` | The text or tool output [src/agent/types.ts:84]() |

**Sources:** [src/agent/types.ts:82-85]()

### Channel to Code Entity Mapping

Maps human-readable communication channels to the formatting profiles defined in the code.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WhatsApp["'WhatsApp Messaging'"]
        CLI["'Terminal Interface'"]
    end

    subgraph "CodeEntitySpace"
        CP["ChannelProfile Interface"]
        WProfile["'whatsapp' Channel"]
        CProfile["'cli' Channel"]
        AC["AgentConfig"]

        WhatsApp --> WProfile
        CLI --> CProfile
        WProfile --> AC
        CProfile --> AC
        AC -- "uses" --> CP
    end

    [src/agent/types.ts:13-24] --> CP
    [src/agent/types.ts:41-77] --> AC
```

**Sources:** [src/agent/types.ts:13-24](), [src/agent/types.ts:41-77]()

---

## Prompt and Channel Types

### ChannelProfile

Defines how the agent should behave and format its output for different platforms (CLI vs WhatsApp).

- `label`: Human-readable name (e.g., "CLI") [src/agent/types.ts:15]()
- `preamble`: One-liner describing the output surface [src/agent/types.ts:17]()
- `behavior`: Array of behavioral instructions [src/agent/types.ts:19]()
- `responseFormat`: Array of formatting rules [src/agent/types.ts:21]()
- `tables`: Markdown table instructions or `null` to omit [src/agent/types.ts:23]()

**Sources:** [src/agent/types.ts:13-24]()

### TokenUsage

Standard structure for tracking LLM resource consumption.

- `inputTokens`: Number of tokens in the prompt [src/agent/types.ts:225]()
- `outputTokens`: Number of tokens in the completion [src/agent/types.ts:226]()
- `totalTokens`: Sum of input and output [src/agent/types.ts:227]()

**Sources:** [src/agent/types.ts:224-228]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/prompts.ts](src/agent/prompts.ts)
- [src/memory/chunker.ts](src/memory/chunker.ts)
- [src/memory/database.ts](src/memory/database.ts)
- [src/memory/embeddings.ts](src/memory/embeddings.ts)
- [src/memory/index.ts](src/memory/index.ts)
- [src/model/llm.ts](src/model/llm.ts)
- [src/providers.ts](src/providers.ts)
- [src/skills/registry.ts](src/skills/registry.ts)
- [src/skills/types.ts](src/skills/types.ts)
- [src/tools/finance/get-financials.ts](src/tools/finance/get-financials.ts)
- [src/tools/finance/get-market-data.ts](src/tools/finance/get-market-data.ts)
- [src/tools/registry.ts](src/tools/registry.ts)
- [src/utils/model.ts](src/utils/model.ts)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Dexter repository. It serves as a technical reference for onboarding engineers to understand the implementation and data flow associated with these terms.

## Core Agent Concepts

### Agent Loop
The iterative process where the `Agent` class coordinates between the LLM and available tools. Each iteration involves sending the current message history to the LLM, parsing tool calls, executing them via the `AgentToolExecutor`, and appending results back to the history until a final answer is produced or `maxIterations` is reached.
*   **Implementation**: `Agent.run()` in [src/agent/agent.ts:128-174]() manages the while-loop and event emission.
*   **Configuration**: Defaulted to 10 iterations in [src/agent/agent.ts:24-24]().

### Scratchpad
An append-only, newline-delimited JSON (JSONL) file that serves as the single source of truth for all work performed during a single query execution. It tracks initialization, thinking steps, and tool results. It also includes soft limit warnings to guide the LLM and prevent retry loops.
*   **Implementation**: `Scratchpad` class in `src/agent/scratchpad.ts`.
*   **Storage**: Persisted in `.dexter/scratchpad/` with a filename combining a timestamp and a query hash.
*   **Graceful Exit**: Uses call tracking to inject warnings into the prompt if the agent repeats similar queries or exceeds call limits.

### Microcompact
A per-turn lightweight context management strategy that clears the content of old `ToolMessage` entities to save tokens while preserving the logical sequence of the conversation.
*   **Implementation**: `microcompactMessages` function in [src/agent/microcompact.ts:15-15]() (referenced in [src/agent/agent.ts:152-157]()).
*   **Data Flow**: Triggered at the start of every agent iteration before the LLM call [src/agent/agent.ts:152-157]().

### Context Compaction
A heavy-duty context management process where the agent uses an LLM to summarize previous tool results and reasoning into a single block, effectively "resetting" the token count when approaching the model's context window limit.
*   **Implementation**: `compactContext` in [src/agent/compact.ts:14-14]() (referenced in [src/agent/agent.ts:14-14]()).
*   **Threshold**: Calculated based on the model's context window minus a safety buffer [src/utils/tokens.ts:8-8]().

## Tooling & Execution

### Tool Registry
The central repository of all capabilities available to the agent. Each tool is registered with a name, a LangChain `StructuredToolInterface` instance, and both rich and compact descriptions for prompt injection.
*   **Implementation**: `getToolRegistry` in [src/tools/registry.ts:47-161]().
*   **Concurrency**: Tools are marked as `concurrencySafe: true` if they are read-only and can be executed in parallel [src/tools/registry.ts:54-54]().

### Meta-Tools (Routers)
Specialized tools like `get_financials` or `get_market_data` that act as routers. They take a complex user intent and internally map it to specific API calls (e.g., income statements, stock prices) to provide a unified interface to the LLM by performing internal "sub-calls" to more granular tools.
*   **Implementation**: `createGetFinancials` in [src/tools/finance/get-financials.ts:129-158]() and `createGetMarketData` in [src/tools/finance/get-market-data.ts:133-162]().
*   **Logic**: Uses a specialized router prompt to guide a fast LLM call to select specific sub-tools [src/tools/finance/get-financials.ts:79-118]().

### Tool Approval Flow
A safety mechanism for "sensitive" tools (e.g., `write_file`, `edit_file`) that requires explicit user confirmation before execution.
*   **Implementation**: `AgentToolExecutor` in [src/agent/agent.ts:62-70]() handles the approval logic during the tool execution phase.

## Memory & Context

### Memory System
A hybrid storage and retrieval system combining a Markdown-based `MemoryStore` with a SQLite-backed `MemoryDatabase` for vector and keyword search.
*   **Manager**: `MemoryManager` orchestrates indexing and search [src/memory/index.ts:55-72]().
*   **Hybrid Search**: Combines FTS5 keyword matching and cosine similarity on vector embeddings [src/memory/database.ts:86-114]().
*   **Embeddings**: Supports multiple providers including OpenAI, Gemini, and Ollama [src/memory/embeddings.ts:69-117]().

### SOUL.md & RULES.md
Specialized Markdown documents that define Dexter's core personality and user-defined research rules.
*   **SOUL.md**: Defines personality, tone, and behavioral constraints [src/agent/prompts.ts:32-48]().
*   **RULES.md**: Contains user-defined research rules injected into the system prompt [src/agent/prompts.ts:54-61]().

## System Architecture Diagrams

### Agent Execution Data Flow
The following diagram maps the Natural Language Space (User Query) to the Code Entity Space (Agent Logic).

```mermaid
graph TD
    User["User Query (String)"] --> AgentRun["Agent.run() [src/agent/agent.ts]"]
    AgentRun --> History["InMemoryChatHistory [src/utils/in-memory-chat-history.ts]"]
    
    subgraph "Iteration Loop"
        AgentRun --> MC["microcompactMessages() [src/agent/microcompact.ts]"]
        MC --> LLM["callLlmWithMessages() [src/model/llm.ts]"]
        LLM --> ToolCalls["AIMessage (with tool_calls)"]
        ToolCalls --> Executor["AgentToolExecutor [src/agent/agent.ts]"]
        Executor --> Registry["getToolRegistry() [src/tools/registry.ts]"]
        Registry --> MetaTool["get_financials [src/tools/finance/get-financials.ts]"]
        MetaTool --> SubTool["get_income_statements [src/tools/finance/fundamentals.ts]"]
        SubTool --> Result["Tool Output"]
    end
    
    AgentRun --> Final["AgentEvent (type: done)"]
```
**Sources**: [src/agent/agent.ts:128-174](), [src/tools/registry.ts:47-161](), [src/tools/finance/get-financials.ts:129-158]()

### Context & Memory Integration
This diagram shows how different memory entities are synthesized into the LLM's system prompt.

```mermaid
graph LR
    subgraph "Filesystem (.dexter/)"
        Soul["SOUL.md"]
        Rules["RULES.md"]
        MemFiles["memory/*.md"]
    end

    subgraph "Context Assembly"
        BP["buildSystemPrompt() [src/agent/prompts.ts]"]
        MM["MemoryManager [src/memory/index.ts]"]
        DB["MemoryDatabase [src/memory/database.ts]"]
        SR["discoverSkills() [src/skills/registry.ts]"]
    end

    Soul --> BP
    Rules --> BP
    MemFiles --> MM
    MM --> DB
    SR --> BP
    MM -->|loadSessionContext| BP
    
    BP --> Agent["Agent.create() [src/agent/agent.ts]"]
    Agent --> Provider["resolveProvider() [src/providers.ts]"]
```
**Sources**: [src/agent/prompts.ts:112-120](), [src/agent/agent.ts:77-123](), [src/memory/index.ts:55-117](), [src/skills/registry.ts:62-78]()

## Key Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **JSONL** | Newline-delimited JSON. Used for scratchpad logs to allow resilient appending. | N/A |
| **Token Usage** | Metadata returned by LLMs indicating input, output, and total tokens consumed. | [src/model/llm.ts:176-202]() |
| **Channel** | The interface through which the agent communicates (e.g., `cli`, `whatsapp`). | [src/agent/prompts.ts:115-115]() |
| **Group Context** | Metadata about a WhatsApp group (members, group name) used to adjust agent behavior. | [src/agent/prompts.ts:171-180]() |
| **Heartbeat** | A periodic check/task system that Dexter uses to maintain state or perform scheduled research. | [src/tools/registry.ts:127-132]() |
| **Skill** | A predefined, multi-step workflow (e.g., DCF Valuation) that orchestrates multiple tools via `SKILL.md`. | [src/skills/registry.ts:62-78]() |
| **FTS5** | SQLite Full-Text Search extension used for keyword-based memory retrieval. | [src/memory/database.ts:55-58]() |
| **MMR** | Maximum Marginal Relevance. A re-ranking algorithm used to balance relevance and diversity in memory search. | [src/memory/index.ts:31-31]() |
| **Provider** | An LLM service abstraction (OpenAI, Anthropic, etc.) handled via factories. | [src/model/llm.ts:68-144]() |
| **Fast Model** | A smaller, faster model variant used for routing and summarization tasks. | [src/providers.ts:15-16]() |

**Sources**: [src/model/llm.ts:1-202](), [src/agent/prompts.ts:1-202](), [src/memory/database.ts:38-72](), [src/skills/registry.ts:1-125](), [src/providers.ts:1-111]()