<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 10 Development Guide · fetched 2026-11-13 -->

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

