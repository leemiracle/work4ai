<!-- source: DeepWiki mcp.deepwiki.com · repo agent-infra/sandbox · page 9 Evaluation Framework · fetched 2026-11-16 -->

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/.env.example](evaluation/.env.example)
- [evaluation/.gitignore](evaluation/.gitignore)
- [evaluation/.python-version](evaluation/.python-version)
- [evaluation/README.md](evaluation/README.md)
- [evaluation/README_zh.md](evaluation/README_zh.md)
- [evaluation/agent_loop.py](evaluation/agent_loop.py)
- [evaluation/dataset/README.md](evaluation/dataset/README.md)
- [evaluation/dataset/evaluation_basic.xml](evaluation/dataset/evaluation_basic.xml)
- [evaluation/dataset/evaluation_browser.xml](evaluation/dataset/evaluation_browser.xml)
- [evaluation/dataset/evaluation_browser_advanced.xml](evaluation/dataset/evaluation_browser_advanced.xml)

</details>



The **Evaluation Framework** is a comprehensive testing suite designed to validate the capabilities of MCP (Model Context Protocol) tools and AI agent integration within the AIO Sandbox. Inspired by industry standards like Anthropic's "Writing Tools for Agents" [evaluation/README.md:7-7](), it provides a structured way to measure how effectively agents can utilize the sandbox's shell, file system, browser, and code execution environments to solve complex tasks.

The framework automates the process of task execution, tool calling, and response validation, generating detailed reports to help developers identify regressions or areas for improvement in agent reasoning [evaluation/README.md:95-98]().

### System Overview

The evaluation system bridges the gap between high-level natural language requirements and low-level sandbox operations. It uses a structured XML dataset to define tasks and an agent loop to orchestrate the interaction between an LLM and the MCP servers.

**Natural Language to Code Entity Mapping**

The following table illustrates how natural language tasks are translated into sandbox operations through the evaluation components:

| Natural Language Concept | Code Entity / Symbol | File Reference |
|:---|:---|:---|
| **Task Definition** | `task` (XML element) | [evaluation/dataset/evaluation_basic.xml:7-12]() |
| **Agent Loop** | `BaseAgentLoop` / `AzureOpenAIAgentLoop` | [evaluation/agent_loop.py:63-114]() |
| **Tool Execution** | `mcp_session` (`ClientSession`) | [evaluation/agent_loop.py:85-86]() |
| **Dataset Parsing** | `dataset_parser.py` | [evaluation/README.md:87-87]() |
| **Orchestration** | `main.py` | [evaluation/README.md:85-85]() |

**Evaluation Workflow Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["XML Dataset (evaluation_*.xml)"] --> B["Task Prompt"]
        B --> C["Expected Response/Pattern"]
    end

    subgraph "Evaluation Engine"
        D["main.py (Orchestrator)"] --> E["AzureOpenAIAgentLoop"]
        E --> F["ClientSession (MCP)"]
    end

    subgraph "Code Entity Space (Sandbox)"
        F --> G["MCP Hub / Server"]
        G --> H["execute_bash"]
        G --> I["execute_code"]
        G --> J["browser_element_click"]
    end

    E -- "Validates Output" --> C
    E -- "Generates Report" --> K["result/YYYYMMDD/*.md"]
```
Sources: [evaluation/README.md:83-98](), [evaluation/agent_loop.py:63-106](), [evaluation/dataset/evaluation_basic.xml:1-12]()

---

### Core Components

The framework consists of three primary layers: the dataset, the agent loop, and the orchestration logic.

#### 1. Evaluation Datasets
Datasets are defined in XML format within the `evaluation/dataset/` directory [evaluation/README.md:90-94](). Each file targets specific capabilities, such as `evaluation_browser.xml` for web automation [evaluation/dataset/evaluation_browser.xml:1-8]() or `evaluation_basic.xml` for file and shell operations [evaluation/dataset/evaluation_basic.xml:23-28](). Tasks include a natural language prompt, a complexity rating, and validation criteria—either exact `<response>` matches or `<response_pattern>` regexes [evaluation/dataset/evaluation_basic.xml:17-20]().

For details on the dataset schema and available test categories, see [Evaluation Datasets & Agent Loop](#9.2).

#### 2. Agent Loop
The `agent_loop.py` module implements the strategy pattern via the `BaseAgentLoop` class [evaluation/agent_loop.py:63-71](). It manages the conversation state with the LLM, handles tool call requests from the model, executes those tools via the `mcp_session`, and returns the results to the model until a final answer is reached [evaluation/agent_loop.py:184-207](). It uses a specialized `DEFAULT_SYSTEM_PROMPT` to enforce structured output including `<summary>`, `<feedback>`, and `<response>` tags [evaluation/agent_loop.py:22-55]().

For details on the agent implementations and system prompts, see [Evaluation Datasets & Agent Loop](#9.2).

#### 3. Execution & Reporting
The framework is executed via `main.py`, which supports running the entire suite or specific categories using the `--eval` flag [evaluation/README.md:55-62](). Results are persisted in the `evaluation/result/` directory, organized by date, providing a markdown-based summary of successes, failures, and tool-use metrics [evaluation/README.md:95-98]().

For details on running evaluations and interpreting results, see [Evaluation Setup & Usage](#9.1).

---

### Key Evaluation Categories

The framework covers a wide range of sandbox functionalities to ensure robust agent performance:

| Category | Target Capabilities | Source File |
|:---|:---|:---|
| **Ping** | Basic connectivity and system version checks | [evaluation/dataset/README.md:3-5]() |
| **Basic** | File I/O, Python package checks, simple Shell commands | [evaluation/dataset/evaluation_basic.xml:1-80]() |
| **Browser** | Navigation, DOM manipulation, form filling, tab management | [evaluation/dataset/evaluation_browser.xml:1-120]() |
| **Browser Advanced** | Click, hover, keyboard events, scroll, and history | [evaluation/dataset/evaluation_browser_advanced.xml:1-141]() |
| **Collaboration** | Multi-step workflows (e.g., browser navigation + file write) | [evaluation/dataset/README.md:158-196]() |
| **Editor** | Advanced file editing using `str_replace_editor` (insert, undo, etc.) | [evaluation/dataset/README.md:197-231]() |
| **Advanced Code** | Async JavaScript, Python error handling, complex data structures | [evaluation/dataset/README.md:108-157]() |

**Tool Interaction Mapping**

```mermaid
graph LR
    subgraph "Agent Actions (MCP Tools)"
        direction TB
        T1["execute_bash"]
        T2["file_operations (write)"]
        T3["browser_navigate"]
        T4["evaluate (JS)"]
        T5["str_replace_editor"]
    end

    subgraph "Sandbox Resources"
        direction TB
        R1["/home/gem (Shared FS)"]
        R2["Jupyter Kernel"]
        R3["Puppeteer/CDP Session"]
        R4["Shell Session"]
    end

    T1 --> R4
    T2 --> R1
    T3 --> R3
    T4 --> R3
    T5 --> R1
    R4 --> R1
    R2 --> R1
```
Sources: [evaluation/dataset/README.md:1-279](), [evaluation/agent_loop.py:22-55](), [evaluation/dataset/evaluation_basic.xml:23-28]()

---

### Child Pages

*   **[Evaluation Setup & Usage](#9.1)**: Practical guide on environment configuration (`.env`), installation via `uv`, and running specific evaluation suites.
*   **[Evaluation Datasets & Agent Loop](#9.2)**: Deep dive into the XML task structure, the `AzureOpenAIAgentLoop` implementation, and instructions for extending the framework with custom tasks.

---

