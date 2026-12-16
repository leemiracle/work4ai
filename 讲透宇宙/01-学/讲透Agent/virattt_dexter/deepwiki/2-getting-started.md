<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 2 Getting Started · fetched 2026-11-13 -->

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

