<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 11 Use Cases and Examples · fetched 2026-11-25 -->

# Use Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.md](docs/examples.md)
- [examples/browser_cdp/README.md](examples/browser_cdp/README.md)
- [examples/browser_cdp/cdp.py](examples/browser_cdp/cdp.py)
- [examples/browser_cdp/main.py](examples/browser_cdp/main.py)

</details>



This page provides a high-level overview of the primary use cases, patterns, and practical example applications built on top of Monty. Monty is designed primarily to safely execute untrusted, LLM-generated Python code in sandboxed environments, replacing multi-turn sequential JSON tool calls with expressive programmatic tool execution.

For detailed technical breakdowns, see the child pages:
- [AI Agent Code Execution](#11.1)
- [Plugin and Tool Patterns](#11.2)

---

## Primary Use Case: AI Agent Code Execution and Code Mode

Monty is integrated directly into agent harnesses like Pydantic AI via `CodeModeToolset` [docs/examples.md:5-6](). Instead of forcing an LLM to make sequential, round-trip tool calls, the model writes a single Python script that invokes tools as standard function calls [docs/examples.md:7-8](). 

This approach minimizes context window pollution, allows complex control flow (loops, conditionals, parallel tasks via `asyncio`), and keeps side effects strictly confined within the Monty sandbox.

**Diagram: Natural Language Space to Code Entity Space — Code Mode Execution**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL["LLM Prompt: 'Compare weather of London, Paris, Tokyo'"]
    end

    subgraph "Code Entity Space"
        Agent["pydantic_ai.Agent"]
        CodeToolset["pydantic_ai.toolsets.code_mode.CodeModeToolset"]
        MontyRun["monty_python.MontyRun"]
        FuncTool["pydantic_ai.toolsets.function.FunctionToolset"]
    end

    NL --> Agent
    Agent --> CodeToolset
    CodeToolset --> MontyRun
    MontyRun --> FuncTool
```

Sources: [docs/examples.md:5-8](), [docs/examples.md:16-18]()

---

## Worked Examples in the Repository

The [`examples/`](https://github.com/pydantic/monty/tree/main/examples) directory contains several runnable reference applications demonstrating different capabilities of the interpreter and its bindings [docs/examples.md:91-93]().

| Example Directory | Description & Core Concepts |
|---|---|
| [`sql_playground`](https://github.com/pydantic/monty/tree/main/examples/sql_playground) | Customer purchase CSV data joined with JSON tweets; sentiment analysis inside loops; file sandboxing via `os` callbacks [docs/examples.md:95-99](). |
| [`expense_analysis`](https://github.com/pydantic/monty/tree/main/examples/expense_analysis) | Anthropic programmatic tool calling cookbook example running inside Monty [docs/examples.md:100-102](). |
| [`browser_cdp`](https://github.com/pydantic/monty/tree/main/examples/browser_cdp) | Pydantic AI agent driving Chrome via Chrome DevTools Protocol (`browser_cdp`) commands sent from the sandbox [docs/examples.md:103-106](). |
| [`spreadsheet`](https://github.com/pydantic/monty/tree/main/examples/spreadsheet) | Untidy Excel workbook inspection using `openpyxl` host objects wrapped for the sandbox [docs/examples.md:107-111](). |
| [`antigravity`](https://github.com/pydantic/monty/tree/main/examples/antigravity) | XKCD 353 port running on WebAssembly with `time.sleep()`, `random`, and DOM host objects [docs/examples.md:112-117](). |
| [`classes`](https://github.com/pydantic/monty/tree/main/examples/classes) | Host object behaviors: explicit policies, lazy attributes, sandbox copies, and round-tripping custom classes [docs/examples.md:118-120](). |
| [`julia_image.py`](https://github.com/pydantic/monty/blob/main/examples/julia_image.py) | High-performance rendering of a Julia set, returning flat `list[int]` pixel data to the host for Pillow PNG encoding [docs/examples.md:121-125](). |

**Diagram: Example Application Architecture**

```mermaid
flowchart TD
    subgraph "Host Environment"
    Pillow["Pillow / Chrome / openpyxl"]
    ExtFunc["External Functions / OSAccess"]
    end

    subgraph "Monty Sandbox"
    SandboxCode["LLM / User Python Code"]
    HostObjects["Host Object Proxies"]
    end

    SandboxCode -->|"Function Invocation"| ExtFunc
    ExtFunc -->|"Data Exchange"| Pillow
    HostObjects -->|"Wrapped References"| SandboxCode
```

Sources: [docs/examples.md:93-125](), [examples/browser_cdp/main.py:22-31]()

---

## Detailed Sections

### 11.1 AI Agent Code Execution
For details on running LLM-generated Python safely across browser CDP navigation, SQL playgrounds, expense analytics, and spreadsheet parsing, see [AI Agent Code Execution](#11.1).

### 11.2 Plugin and Tool Patterns
For details on capability injection, external function lookup tables, host-guest data exchange mechanisms, and print stream capturing, see [Plugin and Tool Patterns](#11.2).

Sources: [docs/examples.md:1-125](), [examples/browser_cdp/README.md:1-29]()

---

