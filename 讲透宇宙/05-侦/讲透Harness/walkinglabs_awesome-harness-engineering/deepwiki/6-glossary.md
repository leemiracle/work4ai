<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/awesome-harness-engineering · page 6 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This glossary defines the technical terminology, architectural patterns, and domain-specific acronyms used throughout the **Awesome Harness Engineering** repository. It serves as a foundational reference for engineers building reliable environments for autonomous AI agents.

## Core Definitions

### Harness Engineering
The practice of shaping the environment, state, and constraints around an AI model to ensure it can perform complex, long-running tasks reliably [README.md:3-5](). Unlike "prompt engineering," which focuses on the model's input text, harness engineering focuses on the **infrastructure** that supports the model, including sandboxing, state management, and tool interfaces [README.md:31-32]().

### Context Engineering
The strategic management of the LLM context window as a limited "working memory" budget [README.md:39-40](). This includes techniques to prevent context drift, manage KV-cache locality, and condense history to maintain performance in long-running sessions [README.md:40-44]().

---

## Architectural Terms & Components

| Term | Definition | Implementation/Reference |
| :--- | :--- | :--- |
| **Backpressure** | Mechanisms to prevent an agent from consuming excessive context or tokens on low-value or repetitive tasks. | [README.md:43-43]() |
| **Confirmation Mode** | A safety constraint requiring human intervention or secondary "analyzer" approval before executing high-risk tools. | [README.md:52-52]() |
| **Handoff Artifact** | A structured file or state object passed between different context windows or agent sessions to maintain continuity. | [README.md:29-30]() |
| **MCP (Model Context Protocol)** | An open standard for connecting AI models to data sources and tools via explicit, inspectable boundaries. | [README.md:50-50]() |
| **Sandboxing** | The isolation of an agent's execution environment (typically via Docker or WASM) to prevent unauthorized system access. | [README.md:49-49]() |
| **Trace Grading** | The process of evaluating an agent's performance by analyzing the step-by-step logs (traces) of its decision-making process. | [README.md:111-111]() |

**Sources:** [README.md:29-52](), [README.md:111-111]()

---

## Agentic Workflow Concepts

### The Execution-Feedback Loop
The fundamental cycle of an autonomous coding agent. The harness executes a command, captures the output (including errors), and injects that feedback back into the context for the model's next decision.

**Logic Flow: From Code to Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["User Goal (e.g., 'Fix Bug #101')"]
    end

    subgraph "Harness Code Entity Space"
        AgentModel["Model (e.g., Claude/Codex)"]
        ToolCall["Tool Interface (MCP)"]
        Runtime["Sandbox Runtime (init.sh)"]
        Verifier["Deterministic Verifier"]
    end

    UserGoal --> AgentModel
    AgentModel -->|"Generates Tool Call"| ToolCall
    ToolCall -->|"Executes Command"| Runtime
    Runtime -->|"Stdout/Stderr"| Verifier
    Verifier -->|"Context Injection"| AgentModel
```
**Sources:** [README.md:28-31](), [README.md:50-51](), [README.md:105-108]()

### Repo-Local Instructions
Files stored within a codebase that provide persistent, machine-readable guidance to any agent operating on that repository.

*   **`CLAUDE.md`**: Guidelines for coding style, testing, and architecture specific to the repo [README.md:45-45]().
*   **`AGENTS.md`**: A standardized format for defining how agents should interact with a specific project [README.md:60-60]().
*   **`init.sh`**: A bootstrap script used by the harness to set up the agent's environment (dependencies, environment variables) before task execution [README.md:29-29]().

---

## Evaluation & Benchmarking

### Verifiers vs. Critics
*   **Deterministic Verifier**: A programmatic check (e.g., a unit test or linter) that provides a binary pass/fail on an agent's output [README.md:29-30]().
*   **Trajectory Critic**: An LLM-based evaluator that reviews the "path" an agent took to solve a problem, looking for efficiency or safety violations [README.md:111-111]().

### Benchmark Suite
The repository tracks several benchmarks that stress-test different harness capabilities:

| Benchmark | Primary Focus |
| :--- | :--- |
| **SWE-bench** | Real-world software engineering (GitHub issue resolution) [README.md:119-119](). |
| **OSWorld** | General computer use and OS-level tool interaction [README.md:124-124](). |
| **WebArena** | Long-horizon planning in web environments [README.md:125-125](). |
| **Harbor** | A generalized evaluation harness for multi-agent systems [README.md:121-121](). |

**Sources:** [README.md:119-125]()

---

## System Integration

The following diagram illustrates how the harness acts as the "Operating System" for the AI model, bridging high-level intent with low-level system calls.

**System Architecture: Harness as Middleware**
```mermaid
graph LR
    subgraph "Input Layer"
        AGENTS_MD["AGENTS.md"]
        UserPrompt["User Prompt"]
    end

    subgraph "Harness (The 'OS')"
        Orchestrator["Orchestrator (Inngest/AgentKit)"]
        ContextManager["Context Manager (Condensation)"]
        ToolMask["Tool Masking / Policy"]
    end

    subgraph "Execution Layer"
        Docker["Docker Sandbox"]
        MCP_Server["MCP Tool Server"]
    end

    AGENTS_MD --> Orchestrator
    UserPrompt --> Orchestrator
    Orchestrator --> ContextManager
    ContextManager --> ToolMask
    ToolMask --> Docker
    ToolMask --> MCP_Server
```
**Sources:** [README.md:35-35](), [README.md:44-44](), [README.md:50-52](), [README.md:139-141]()

---

## Repository Maintenance Terms

*   **Lychee**: The link-checking tool used in CI to ensure all curated resources remain reachable [link-check.yml:17-22]().
*   **12 Factor Agents**: A set of principles (modeled after 12 Factor Apps) for building portable and resilient agentic systems [README.md:63-63]().
*   **Context Condensation**: The process of summarizing or pruning the conversation history to fit within model limits while preserving critical state (e.g., current goals, failing tests) [README.md:44-44]().

**Sources:** [.github/workflows/link-check.yml:17-22](), [README.md:44-63]()