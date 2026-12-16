<!-- source: DeepWiki mcp.deepwiki.com · repo i12bp8/decomp.wtf · page 4 Agents and Automation · fetched 2026-11-16 -->

# Agents and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_app_server.py](tests/test_app_server.py)

</details>



## Purpose and Scope

The `decomp.wtf` system (packaged under `decompnet`) bridges the gap between binary machine code and clean, matching C source code by orchestrating artificial intelligence agents and automated heuristic routines. This page provides a high-level overview of how AI coding assistants and background algorithms interact with decompilation projects. 

The automation stack is split into four primary pillars:
1. **Agent Management and Sessions**: Spawning and supervising headless CLI agents or running managed API tool loops [src/decompnet/app/agents.py:1-11]()
2. **The MCP Tool Surface**: Exposing project inspection, compilation, and editing capabilities over the Model Context Protocol (MCP) [src/decompnet/app/tools.py:1-2]()
3. **Autopilot, Twins, and Permuter**: Non-agent background mechanics that propagate identical code, generate drafts, and automatically rewrite near-miss functions
4. **Agent Guides and Plugins**: Architecture-specific technical references and IDE/chat integrations

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Claude Code / Codex / Antigravity / opencode"] --> B["decompnet.app.agents.Manager"]
        C["DeepSeek / Ollama / OpenAI API"] --> D["decompnet.app.agents._run_api"]
    end
    
    subgraph "Coordination & Protocol Space"
        B --> E["decompnet.app.bridge.stdio_bridge"]
        D --> F["decompnet.app.tools.build_mcp"]
        E --> F
    end

    subgraph "Code Entity Space"
        F --> G["decompnet.network.Network.claim_function"]
        F --> H["decompnet.compiler.compile_source"]
        F --> I["decompnet.elfobj.extract_function"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `[src/decompnet/app/agents.py:1-11]`, `[src/decompnet/app/tools.py:1-2]`, `[src/decompnet/network.py:72-780]`

---

## 4.1 Agent Manager and Sessions

The `decompnet.app.agents` module implements the `Manager` and `Session` classes responsible for launching and supervising AI agents. Supported backends include dedicated CLI tools like Claude Code, OpenAI Codex, Google Antigravity CLI (`agy`), and `opencode`, as well as generic LLMs accessed via direct API keys (DeepSeek, OpenRouter, local Ollama, or OpenAI-compatible endpoints) [src/decompnet/app/agents.py:3-67](). 

CLI agents operate headless inside isolated working directories, communicating exclusively through the MCP bridge. Because command-line length limits can truncate long system prompts and architecture guides, session prompts are fed securely via standard input (`stdin`) [src/decompnet/app/agents.py:9-11](). For API-backed models, a built-in Python tool loop handles tool execution iteratively until functions match or session bounds are reached [src/decompnet/app/agents.py:5-7]().

For deep technical details on session lifecycle management, stream-JSON output parsing, cost tracking, and token window budgeting, see [Agent Manager and Sessions](#4.1).

Sources: `[src/decompnet/app/agents.py:1-1111]`, `[tests/test_app_server.py:85-126]`

---

## 4.2 MCP Tool Surface

The Model Context Protocol (MCP) tool surface defined in `decompnet.app.tools` provides the secure interface through which agents query the project state and modify source files [src/decompnet/app/tools.py:1-2](). Built on top of the `mcp` server library, `build_mcp()` registers targeted tools that allow agents to claim functions, invoke the compiler toolchain, diff output objects, edit shared headers, rename symbols, split functions, and consult platform-specific architectural guides [src/decompnet/app/tools.py:1-38]().

```mermaid
graph TD
    subgraph "MCP Client"
        J["Agent Tool Call"]
    end

    subgraph "decompnet.app.tools"
        K["decompnet.app.tools.build_mcp"] --> L["claim_function"]
        K --> M["compile_and_diff"]
        K --> N["edit_context"]
        K --> O["rename_symbol"]
        K --> P["guide"]
    end

    subgraph "Core Engine"
        M --> Q["decompnet.compiler.compile_source"]
        L --> R["decompnet.network.Network"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `[src/decompnet/app/tools.py:1-40]`, `[src/decompnet/network.py:72-150]`

For full details on tool schemas, the standard-IO bridge (`bridge.py`), client configuration generation (`connect.py`), and chat integrations, see [MCP Tool Surface](#4.2).

Sources: `[src/decompnet/app/tools.py:1-395]`

---

## 4.3 Autopilot, Twins and Permuter

Not all matching requires active LLM reasoning. The automation subsystem features specialized non-agent algorithms designed to tackle repetitive or formulaic decompilation tasks programmatically:
- **Twins (`twins.py`)**: Automatically propagates identical machine code matches across functions that share identical binary contents within a project.
- **Drafts and Seeds (`forks/drafts.py`, `seeds.py`)**: Generates preliminary C drafts using tools like `m2c` or Ghidra export scripts to give agents a viable starting point.
- **Permuter (`permuter.py`, `app/permute.py`)**: Performs automated local rewrites (reordering statements, swapping operands, adjusting register assignments) on near-miss functions to achieve byte-identical output without human or LLM intervention.

For deep technical details on heuristic matching pipelines and automated code rewriting, see [Autopilot, Twins and Permuter](#4.3).

Sources: `[src/decompnet/network.py:29-46]`, `[src/decompnet/app/tools.py:18-40]`

---

## 4.4 Agent Guides and Claude Plugin

To ensure agents understand game architecture quirks, compiler specificities, and calling conventions, `decomp.wtf` ships with a comprehensive set of Markdown instruction files under `src/decompnet/app/guide/` [src/decompnet/app/tools.py:18-40](). These documents cover platforms such as PowerPC (GameCube/Wii), MIPS (N64/PSX/PS2), ARM (GBA/DS), x86, Metrowerks CodeWarrior (`mwcc`), `agbcc`, C++ name mangling, and `objdiff` usage. They are served dynamically to agents via the `guide` tool [src/decompnet/app/tools.py:18-40](). Additionally, the `plugins/decomp-wtf` directory houses the official Claude Code plugin manifest and marketplace distribution configurations.

For complete guide texts, architectural breakdowns, and plugin setup instructions, see [Agent Guides and Claude Plugin](#4.4).

Sources: `[src/decompnet/app/tools.py:18-48]`

---

