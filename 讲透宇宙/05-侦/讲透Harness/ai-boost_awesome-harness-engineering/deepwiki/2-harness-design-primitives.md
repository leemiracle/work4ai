<!-- source: DeepWiki mcp.deepwiki.com · repo ai-boost/awesome-harness-engineering · page 2 Harness Design Primitives · fetched 2026-11-13 -->

# Harness Design Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Harness engineering is the discipline of designing the scaffolding—context delivery, tool interfaces, planning artifacts, verification loops, memory systems, and sandboxes—that surrounds an AI agent [README.md:26-26](). This page provides a high-level overview of the core problem domains that constitute a robust agent harness.

The "harness not the model" philosophy assumes that every component exists because the model cannot yet perform a specific task autonomously [README.md:28-28](). As models improve, these primitives co-evolve, with some components becoming unnecessary while others shift toward higher-level orchestration [README.md:69-69]().

### The Harness Ecosystem

The following diagram illustrates how these primitives bridge the gap between Natural Language instructions and concrete Code Entity execution.

**Harness Architecture: From Intent to Execution**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserIntent["User Intent / Task"]
        SystemPrompt["System Prompt"]
    end

    subgraph "HarnessPrimitives"["Harness Primitives (The Scaffolding)"]
        Loop["Agent Loop (ReAct)"]
        Planner["Planning (PLAN.md)"]
        Context["Context Compactor"]
        Memory["Memory (Session Logs)"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        MCP["Model Context Protocol (MCP)"]
        Tools["Tool Definitions (JSON Schema)"]
        Sandbox["E2B / Firecracker Sandbox"]
        Verifier["Linter / Test Runner"]
    end

    UserIntent --> Planner
    Planner --> Loop
    SystemPrompt --> Context
    Context --> Loop
    Loop --> Tools
    Tools --> MCP
    MCP --> Sandbox
    Sandbox --> Verifier
    Verifier --> Loop
    Loop --> Memory
```
Sources: [README.md:32-57](), [README.md:75-76]()

---

### 2.1 Agent Loop & Orchestration
The **Agent Loop** is the core execution engine, typically following the ReAct (Thought/Action/Observation) cycle [README.md:66-66](). Orchestration involves managing the topology of agents—whether they act as a single loop, a router with specialized skills, or a supervisor managing subagents [README.md:74-74](). Advanced loops use middleware to intercept and modify agent behavior at specific execution points.

For details, see [Agent Loop & Orchestration](#2.1).

### 2.2 Planning & Task Decomposition
**Planning** transforms high-level goals into manageable milestones. This primitive relies on structured artifacts like `PLAN.md` and `IMPLEMENT.md` to maintain state across long-horizon tasks [README.md:67-67](). It often involves specialized "Planner" agents that decompose tasks before an "Executor" begins work, using patterns like LATS (Language Agent Tree Search) for complex reasoning [templates/PLAN.md:1-10]().

For details, see [Planning & Task Decomposition](#2.2).

### 2.3 Context Delivery & Compaction
**Context Engineering** manages the finite window of the LLM. This includes system prompt construction, tool definitions, and compaction strategies to prevent "context rot" [README.md:76-76](). Techniques range from BM25 fragment retrieval to autonomous compression using specialized libraries like `LLMLingua` or `Token Savior` [README.md:38-38]().

For details, see [Context Delivery & Compaction](#2.3).

### 2.4 Tool Design & Skills
**Tool Design** is considered "Agent UX" [README.md:70-70](). This primitive focuses on creating minimal, self-documenting schemas and utilizing the **Model Context Protocol (MCP)** for standardized connectivity [README.md:40-40](). It covers how agents interact with the external world and each other via protocols like A2A (Agent-to-Agent) [README.md:39-40]().

For details, see [Tool Design & Skills](#2.4).

### 2.5 Memory & State Management
**Memory** provides cross-session persistence, moving beyond simple message history. It utilizes a three-tier model (core, archival, and recall) and represents knowledge as hash-addressed fact tuples to ensure the agent remembers project-specific context over time [README.md:42-42](), [README.md:76-76]().

For details, see [Memory & State Management](#2.5).

### 2.6 Permissions, Sandboxing & Security
**Security** in harness engineering centers on the principle of least privilege. It involves isolating agent execution in environments like **E2B** or **Firecracker** and implementing structured permission tiers (allowed/restricted/not-allowed) rather than relying on natural language prompts [README.md:53-53](), [README.md:71-71]().

For details, see [Permissions, Sandboxing & Security](#2.6).

### 2.7 Verification, Evals & Observability
**Verification** loops provide the "ground truth" for agent actions, using deterministic tools like linters or inferential "LLM-as-judge" patterns [README.md:44-44](). **Observability** ensures that every decision made by the agent is traceable, while **Human-in-the-Loop (HITL)** patterns allow for escalation when confidence is low [README.md:45-47]().

For details, see [Verification, Evals & Observability](#2.7).

---

### Primitive Interaction Map
The following diagram demonstrates how specific code-level artifacts and classes from the harness ecosystem interact during a standard task lifecycle.

**Code Entity Interaction Flow**
```mermaid
sequenceDiagram
    participant A as AgentLoop
    participant P as PLAN.md
    participant C as ContextManager
    participant T as ToolRegistry (MCP)
    participant S as Sandbox (E2B)

    A->>P: Read/Update Milestones
    A->>C: Fetch Compacted Context
    C-->>A: Token-Optimized Prompt
    A->>T: Call tool_name(args)
    T->>S: Execute in Isolated VM
    S-->>T: Return Stdout/Stderr
    T-->>A: Observation
    A->>P: Mark Milestone Complete
```
Sources: [README.md:65-67](), [README.md:76-76](), [templates/PLAN.md:1-20]()

---

