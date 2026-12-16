# Page: Overview: Awesome Harness Engineering

# Overview: Awesome Harness Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This repository serves as a curated technical index for **Harness Engineering**: the emerging discipline of designing the environment, state management, and constraints that surround AI agents to ensure they operate reliably in production workflows [README.md:3-5](). 

While raw model capabilities (prompting) are foundational, harness engineering focuses on the "infrastructure" of the agent—treating the model as a stochastic core that must be governed by deterministic software patterns, observability suites, and architectural boundaries [README.md:31-35]().

### The Harness Engineering Ecosystem

The following diagram illustrates how the components curated in this repository bridge the gap between a raw LLM and a production-ready agentic system.

**Agent Anatomy: From Model to Harness**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Model (LLM)"]
        B["System Prompt"]
    end

    subgraph "Code Entity Space (The Harness)"
        direction TB
        C["Context Manager"]
        D["Tool Executor / MCP"]
        E["State Persistence / Working Memory"]
        F["Constraint Engine / Guardrails"]
        G["Evaluation / Trace Logger"]
    end

    A <--> C
    C <--> E
    A --> D
    D --> F
    F --> A
    A --> G
    
    style A stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [README.md:28-35](), [README.md:49-51]()

---

## What Is Harness Engineering?

Harness engineering is the practice of shaping the environment around AI agents so they can work reliably [README.md:3-4](). It moves complexity out of the prompt and into the system architecture. Key sub-disciplines include:

*   **Context Engineering:** Managing the context window as a finite "working memory" budget [README.md:39-41]().
*   **Safe Autonomy:** Implementing sandboxing and tool-masking to allow agents to execute code without compromising the host system [README.md:49-50]().
*   **Evaluation:** Using deterministic verifiers and trajectory traces to measure agent success beyond simple pass/fail metrics [README.md:16-17]().

For a deeper dive into the core thesis and sub-disciplines, see **[What Is Harness Engineering?](#1.1)**.

**Sources:** [README.md:3-7](), [README.md:28-35]()

---

## Repository Structure & Navigation

The repository is organized into eight primary sections designed to guide engineers from foundational theory to concrete implementation [README.md:9-20]().

| Section | Focus | Key Examples |
| :--- | :--- | :--- |
| **Foundations** | Core philosophy and field reports | Anthropic's "Effective Harnesses", OpenAI's "Codex Field Report" |
| **Context & Memory** | State management and window efficiency | `OpenHands` condensation, KV-cache locality, `CLAUDE.md` |
| **Constraints** | Safety and autonomous boundaries | MCP tool boundaries, sandboxing, confirmation modes |
| **Specs & Workflow** | Standardizing agent instructions | `AGENTS.md`, `agent.md`, GitHub Spec Kit |
| **Evals & Obs** | Measuring and tracing performance | Trajectory grading, JSONL trace logs |
| **Benchmarks** | Standardized testing environments | `SWE-bench`, `OSWorld`, `WebArena` |
| **Runtimes** | Concrete execution environments | `SWE-agent`, `Harbor`, `AgentKit` |
| **Courses** | Structured learning paths | `learn-harness-engineering` |

For details on how to navigate these resources and the formatting of entries, see **[Repository Structure & Navigation](#1.2)**.

**Sources:** [README.md:9-20](), [README.md:22-24](), [README.md:60-61]()

---

## Technical Integration Flow

Harness engineering bridges high-level requirements with low-level execution. The diagram below shows how repo-local instructions (like `AGENTS.md`) and runtimes (like `Harbor`) interact within the "Code Entity Space."

**Harness Execution Loop**
```mermaid
sequenceDiagram
    participant Repo as "Repository (AGENTS.md / CLAUDE.md)"
    participant Harness as "Harness Runtime (e.g., SWE-agent / Harbor)"
    participant Env as "Sandbox Environment (MCP / Docker)"
    participant Model as "LLM (Claude / GPT-4o)"

    Harness->>Repo: Load instructions & local context
    Harness->>Model: Initialize with System Prompt + Context
    Model->>Harness: Request Action (Tool Call)
    Harness->>Env: Execute Tool (init.sh / code run)
    Env-->>Harness: Return Stdout / Stderr / Artifacts
    Harness->>Harness: Context Condensation (OpenHands logic)
    Harness->>Model: Provide Feedback Loop
```
**Sources:** [README.md:29-30](), [README.md:44-45](), [README.md:49-51](), [README.md:60-61]()

---

## How to Use This Wiki

This wiki is structured to mirror the technical depth required for different engineering stages:

1.  **Conceptual Alignment:** Use the **Core Harness Concepts** section to understand the "why" behind context management and safe autonomy.
2.  **Implementation Reference:** Use the **Runtimes & Reference Implementations** section to find codebases like `SWE-agent` or `AgentKit` to use as templates.
3.  **Validation:** Use the **Evaluation & Observability** section to learn how to build verifiers that ensure your harness is actually improving agent performance.
4.  **Contribution:** If you find a resource that advances the state of harness design, refer to **Contributing to the List** for guidelines on adding it to the README [CONTRIBUTING.md:5-15]().

**Sources:** [README.md:9-20](), [CONTRIBUTING.md:7-15]()

---

# Page: What Is Harness Engineering?

# What Is Harness Engineering?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Harness engineering is the discipline of designing and implementing the environment, state management, and operational constraints that surround an AI agent. Its primary goal is to ensure reliability, predictability, and safety in autonomous or semi-autonomous workflows.

While traditional "prompt engineering" focuses on the natural language input to a model, harness engineering treats the agent as a system component. It shifts the burden of complexity away from the raw prompt and into the software architecture—specifically into the tools, middleware, and runtime infrastructure that ground the agent's actions in reality [README.md:3-7]().

## The Core Thesis: Complexity Belongs in the Harness

The fundamental principle of harness engineering is that **reliability is a property of the system, not the model**. A "naked" model often fails at long-horizon tasks due to context drift, lack of stateful memory, or the absence of feedback loops.

A robust harness provides:
1.  **Grounded Context**: Ensuring the agent has exactly the information it needs, without overwhelming its context window [README.md:39-41]().
2.  **Deterministic Verification**: Moving quality checks into the agent loop so the harness—not just a human—validates the agent's work [README.md:53-55]().
3.  **Durable State**: Managing long-running sessions through checkpoints, handoff artifacts, and "garbage collection" of context entropy [README.md:29-32]().

### Diagram: The Agent-Harness Relationship
This diagram illustrates how the harness acts as the interface between the Model (Natural Language Space) and the Environment (Code/System Space).

**System Architecture: Model vs. Harness**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM / Model"]
    end

    subgraph "Harness Engineering Space"
        B["Orchestrator / Runtime"]
        C["Context Manager"]
        D["Constraint Engine"]
        E["Tooling & MCP"]
    end

    subgraph "Code Entity Space"
        F["Filesystem / Repo"]
        G["CI/CD / Tests"]
        H["Sandbox / Docker"]
    end

    A <-->|"System Prompts / Traces"| B
    B --> C
    B --> D
    B --> E
    C <-->|"KV-Cache / Context Budget"| A
    E <-->|"Tool Calls / JSON"| F
    E <-->|"Execution Feedback"| H
    D <-->|"Policies / Guardrails"| B
    H -->|"Stdout / Stderr"| G
```
Sources: [README.md:3-5](), [README.md:31-33]()

---

## Key Sub-Disciplines

Harness engineering is composed of several intersecting technical domains that transform a generic model into a specialized agentic system.

### 1. Context Engineering & Memory
Treating the context window as a **working memory budget** rather than a dumping ground. This involves:
*   **Context Condensation**: Summarizing previous turns to preserve goals and progress while discarding noisy logs [README.md:44]().
*   **KV-Cache Locality**: Structuring prompts to maximize cache hits and reduce latency [README.md:40]().
*   **Backpressure**: Implementing mechanisms to stop an agent from "burning" context on failing loops or high-entropy tasks [README.md:43]().

### 2. Constraints & Safe Autonomy
Establishing the boundaries within which an agent can operate. This is critical for preventing prompt injection and ensuring system integrity.
*   **Sandboxing**: Executing agent-generated code in isolated environments (e.g., Docker or specialized runtimes like `SWE-ReX`) [README.md:49-50]().
*   **Confirmation Mode**: Implementing "Human-in-the-loop" checkpoints for high-risk actions [README.md:52]().
*   **Tool Masking**: Dynamically limiting the tools available to an agent based on its current state or permissions.

### 3. Evaluation & Observability
Building the "eyes" of the harness to measure performance and debug failures.
*   **Trajectory Critics**: Using models or deterministic scripts to grade the path an agent took, not just the final result [README.md:16]().
*   **Deterministic Verifiers**: Using compilers, linters, or test suites to provide immediate, objective feedback to the agent [README.md:53]().

### 4. Specs & Workflow Design
Standardizing how agents understand the codebase they are working in.
*   **Repo-local Instructions**: Using files like `CLAUDE.md`, `AGENTS.md`, or `agent.md` to provide durable, machine-readable guidance [README.md:60-61]().
*   **Handoff Artifacts**: Creating structured summaries that allow a new agent session to resume where a previous one left off [README.md:29]().

---

## Implementation Flow: The Feedback Loop

A functional harness operates as a continuous loop. Instead of a single request-response, the harness manages the "thinking" and "acting" phases of the agent.

**Data Flow: The Execution-Feedback Loop**
```mermaid
sequenceDiagram
    participant Agent as "Agent (LLM)"
    participant Harness as "Harness (Runtime)"
    participant Env as "Environment (Sandbox)"
    participant Eval as "Evaluator / Verifier"

    Note over Agent, Eval: Initialization via init.sh
    Harness->>Agent: "System Prompt + Context Budget"
    Agent->>Harness: "Tool Call (e.g., run_test.py)"
    Harness->>Env: "Execute in Sandbox"
    Env-->>Harness: "Stdout / Exit Code"
    Harness->>Eval: "Validate Output"
    Eval-->>Harness: "Success / Failure Trace"
    Harness->>Agent: "Context Update: Test Results + Error Logs"
    Note over Agent: "Refines strategy based on feedback"
```
Sources: [README.md:29-31](), [README.md:53](), [README.md:4.1]()

## Scope of the Discipline
The "Awesome Harness Engineering" list focuses on resources that specifically address these architectural layers. While generic AI frameworks (like LangChain or LlamaIndex) are foundational, this discipline prioritizes **reliability-critical primitives**:
*   **Runtimes**: Specialized execution environments like `Harbor` or `SWE-agent` [README.md:18]().
*   **Benchmarks**: Real-world stress tests like `SWE-bench` or `OSWorld` that measure an agent's ability to navigate complex harnesses [README.md:17]().
*   **Standards**: Protocols like the **Model Context Protocol (MCP)** that define how tools and harnesses communicate [README.md:50]().

Sources: [README.md:1-20](), [README.md:28-35](), [README.md:39-45](), [README.md:49-56]()

---

# Page: Repository Structure & Navigation

# Repository Structure & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page provides a technical overview of how the **Awesome Harness Engineering** repository is organized, the logic behind its categorization, and the standardized format used for its entries. The repository serves as a structured knowledge base for the emerging discipline of harness engineering, moving beyond raw prompting into the architectural concerns of agent reliability.

## Content Sections

The repository is divided into eight primary functional sections within the `README.md`. These sections are designed to follow the data flow of a typical agentic system: from foundational theory to state management, execution constraints, and finally, evaluation and runtime infrastructure.

| Section | Focus | Key Concepts |
| :--- | :--- | :--- |
| **Foundations** | High-level theory and framing | Architectural constraints, agent-first worldviews, model vs. harness distinction. |
| **Context, Memory & Working State** | Information flow and retention | KV-cache locality, context condensation, backpressure, and filesystem memory. |
| **Constraints, Guardrails & Safe Autonomy** | Security and execution boundaries | Sandboxing, MCP tool boundaries, confirmation modes, and tool masking. |
| **Specs, Agent Files & Workflow Design** | Standardization and instructions | `CLAUDE.md`, `AGENTS.md`, 12-factor agents, and spec-driven development. |
| **Evals & Observability** | Measurement and monitoring | Trace grading, deterministic verifiers, and trajectory critics. |
| **Benchmarks** | Standardized testing suites | SWE-bench, OSWorld, WebArena, and tool-use evaluations. |
| **Runtimes, Harnesses & Implementations** | Concrete software systems | SWE-agent, Harbor, OpenHands, and AgentKit. |
| **Courses & Learning Resources** | Structured education | Project-based learning and lecture handouts. |

**Sources:** [README.md:9-20](), [README.md:22-132]()

## Entry Formatting & Data Schema

To maintain consistency and readability, every entry in the `README.md` must adhere to a specific markdown schema. This ensures that users can quickly parse the source, the link, and the technical relevance of the resource.

### The Standard Entry Pattern
As defined in the contribution guidelines, entries follow this structure:
`- [Name](URL) - Description focused on harness engineering utility.`

### Implementation Constraints
*   **Conciseness:** Descriptions must explain the "harness angle" (e.g., how it handles state or retries) rather than general AI capabilities [CONTRIBUTING.md:37-38]().
*   **Uniqueness:** Resources should be placed in the most specific section and avoid duplication across sections [CONTRIBUTING.md:42-45]().
*   **Quality Bar:** Entries prefer primary sources (original technical write-ups) over secondary aggregators [CONTRIBUTING.md:22-28]().

**Sources:** [CONTRIBUTING.md:22-38](), [CONTRIBUTING.md:40-46]()

## Navigation Logic

The repository is designed to be navigated based on the lifecycle of an agent harness project. The following diagram maps the logical flow from a developer's intent to the corresponding section in the `README.md`.

### Developer Intent Mapping
The diagram below bridges the natural language goals of a developer to the specific code-like headers within `README.md`.

"Harness Engineering Navigation Flow"
```mermaid
graph TD
    "Start" --> "Design_Phase"
    "Start" --> "Build_Phase"
    "Start" --> "Verify_Phase"

    subgraph "Design_Phase" ["Design Phase"]
        "Design_Phase" --> "Foundations_Header"["## Foundations"]
        "Design_Phase" --> "Specs_Header"["## Specs, Agent Files & Workflow Design"]
    end

    subgraph "Build_Phase" ["Build Phase"]
        "Build_Phase" --> "Context_Header"["## Context, Memory & Working State"]
        "Build_Phase" --> "Constraints_Header"["## Constraints, Guardrails & Safe Autonomy"]
        "Build_Phase" --> "Runtimes_Header"["## Runtimes, Harnesses & Reference Implementations"]
    end

    subgraph "Verify_Phase" ["Verify Phase"]
        "Verify_Phase" --> "Evals_Header"["## Evals & Observability"]
        "Verify_Phase" --> "Benchmarks_Header"["## Benchmarks"]
    end

    style "Foundations_Header" stroke-dasharray: 5 5
    style "Context_Header" stroke-dasharray: 5 5
    style "Evals_Header" stroke-dasharray: 5 5
```
**Sources:** [README.md:9-18](), [CONTRIBUTING.md:7-15]()

## Technical Data Flow: Resource Integration

When a new resource is added to the repository, it undergoes a validation process. The repository structure is enforced via a combination of manual review and automated CI (documented in section 5.2).

### Resource Classification Logic
This diagram represents the decision tree for where a resource (an "Entity") belongs within the `README.md` structure.

"Resource Classification Decision Tree"
```mermaid
flowchart TD
    "New_Resource" --> "Is_Theoretical?"
    "Is_Theoretical?" -- "Yes" --> "Foundations_Section"["Section: Foundations"]
    "Is_Theoretical?" -- "No" --> "Is_Software_Tool?"
    
    "Is_Software_Tool?" -- "Yes" --> "Is_Runtime?"
    "Is_Runtime?" -- "Yes" --> "Runtimes_Section"["Section: Runtimes & Harnesses"]
    "Is_Runtime?" -- "No" --> "Is_Eval_Tool?"
    
    "Is_Eval_Tool?" -- "Yes" --> "Evals_Section"["Section: Evals & Observability"]
    "Is_Eval_Tool?" -- "No" --> "Is_Instruction_Format?"
    
    "Is_Instruction_Format?" -- "Yes" --> "Specs_Section"["Section: Specs & Agent Files"]
    "Is_Instruction_Format?" -- "No" --> "Context_Section"["Section: Context & Memory"]

    subgraph "README_md" ["README.md Structure"]
        "Foundations_Section"
        "Runtimes_Section"
        "Evals_Section"
        "Specs_Section"
        "Context_Section"
    end
```
**Sources:** [CONTRIBUTING.md:7-15](), [README.md:9-18]()

## Finding Resources by Topic

To find specific resources efficiently, users should look for the following "Anchor Terms" within the section descriptions:

*   **For State Management:** Search `Context, Memory & Working State` for terms like "KV-cache", "condensation", or "resumability" [README.md:37-46]().
*   **For Security:** Search `Constraints, Guardrails & Safe Autonomy` for "sandboxing", "injection", or "MCP" [README.md:47-57]().
*   **For Implementation:** Search `Runtimes, Harnesses & Reference Implementations` for "SDK", "runtime", or "architecture" [README.md:104-132]().
*   **For Standardization:** Search `Specs, Agent Files & Workflow Design` for ".md" formats or "12-factor" [README.md:58-75]().

**Sources:** [README.md:9-18](), [CONTRIBUTING.md:7-15]()

---

# Page: Core Harness Concepts

# Core Harness Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level overview of the foundational technical concepts that underpin harness engineering. Harness engineering is defined as the practice of shaping the environment, state, and constraints around AI agents to ensure they work reliably within complex software systems [README.md:3-5](). 

The core thesis of this discipline is that complexity belongs in the **harness** (the infrastructure and environment) rather than in raw prompting [README.md:5-7](). By focusing on architectural constraints and runtime control, developers can create agents capable of long-horizon tasks that raw models cannot achieve alone.

## The Agent-Harness Architecture

A functional agent is composed of the model plus its harness. The harness acts as the "scaffolding" that provides the model with tools, middleware, and a managed runtime [README.md:31-31]().

### Conceptual System Map: From Language to Code

The following diagram illustrates how abstract harness concepts translate into specific architectural components and code-level entities.

**Harness Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        A["'Working Memory'"]
        B["'Safe Autonomy'"]
        C["'Project Guidelines'"]
    end

    subgraph "Code Entity Space (Implementation)"
        A --> A1["KV-cache & Context Condensation"]
        A --> A2["filesystem_memory"]
        
        B --> B1["Sandboxing (SWE-ReX)"]
        B --> B2["Confirmation Mode / Tool Masking"]
        
        C --> C1["CLAUDE.md / AGENTS.md"]
        C --> C2["init.sh / Initializer Agents"]
    end

    subgraph "Infrastructure"
        A1 & A2 --> D["Context Manager"]
        B1 & B2 --> E["Runtime Harness"]
        C1 & C2 --> F["Orchestrator"]
    end
```
Sources: [README.md:28-31](), [README.md:39-45](), [README.md:49-52]()

---

## 2.1 Context & Memory Management
Context engineering treats the model's context window as a finite **working memory budget** rather than a simple data dump [README.md:39-39](). Effective harnesses implement strategies to prevent "context drift" and manage the high entropy of long-running sessions.

Key technical patterns include:
*   **Context Condensation:** Summarizing previous turns while preserving critical state like goals and failing tests [README.md:44-44]().
*   **KV-Cache Locality:** Optimizing how data is presented to the model to improve retrieval performance [README.md:40-40]().
*   **Backpressure:** Preventing the agent from consuming the context budget on low-value or noisy logs [README.md:43-43]().

For details, see [Context & Memory Management](#2.1).

---

## 2.2 Constraints, Guardrails & Safe Autonomy
To enable agents to work autonomously without constant human intervention, the harness must provide a secure and constrained execution environment. This moves the burden of safety from "prompted politeness" to hard technical boundaries [README.md:49-50]().

Key technical patterns include:
*   **Sandboxing:** Using tools like `SWE-ReX` to isolate code execution [README.md:49-49]().
*   **Tool Masking & MCP:** Defining explicit, inspectable boundaries for what an agent can execute via the Model Context Protocol [README.md:50-51]().
*   **In-Loop Quality Checks:** Moving linting and test verification into the agent's internal loop so it self-corrects before human review [README.md:53-53]().

For details, see [Constraints, Guardrails & Safe Autonomy](#2.2).

---

## 2.3 Specs, Agent Files & Workflow Design
Reliable agent behavior is often driven by repo-local instructions and standardized handoff artifacts. This ensures continuity across multiple sessions and provides the agent with "ground truth" for the specific codebase [README.md:28-29]().

Key technical patterns include:
*   **Agent Files:** Using `CLAUDE.md`, `AGENTS.md`, or `agent.md` to store durable, machine-readable instructions within the repository [README.md:60-61]().
*   **Initializer Agents:** Specialized agent configurations that set up the `init.sh` environment and prepare the workspace for the primary worker [README.md:29-29]().
*   **Spec-Driven Development:** Using frameworks like `GitHub Spec Kit` to define task requirements that the harness can programmatically verify [README.md:62-62]().

For details, see [Specs, Agent Files & Workflow Design](#2.3).

---

## Harness Operational Flow

This diagram demonstrates how the concepts above interact during a standard agent execution cycle within a harness.

**The Execution Feedback Loop**
```mermaid
sequenceDiagram
    participant H as Harness (Orchestrator)
    participant M as Model (Agent)
    participant R as Runtime (Sandbox/Tools)

    Note over H: Load CLAUDE.md & init.sh
    H->>M: Context + Task + Constraints
    M->>H: Tool Call (e.g., execute_code)
    H->>R: Execute in Sandbox
    R-->>H: Stdout/Stderr + Test Results
    Note over H: Apply Context Condensation
    H->>M: Feedback (Observations)
    M->>H: Final Artifact / Handoff State
```
Sources: [README.md:29-31](), [README.md:44-44](), [README.md:56-56]()

---

# Page: Context & Memory Management

# Context & Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Context engineering is the practice of treating the LLM context window as a finite working memory budget rather than a passive data repository. In harness engineering, memory management involves active strategies to preserve signal, reduce noise, and maintain state across long-running autonomous sessions.

## The Working Memory Budget

Effective harness design treats the context window as a "working memory" that must be aggressively managed to prevent performance degradation. Unlike simple RAG (Retrieval-Augmented Generation), context engineering for agents focuses on the dynamic state of the task, including execution feedback, file contents, and goal tracking [README.md:39-41]().

### Context Condensation & Garbage Collection
As an agent session progresses, the history of tool calls and outputs often contains "entropy" that can confuse the model. Harnesses implement "garbage collection" or condensation to prune low-value information while preserving critical state [README.md:32-33]().

The **OpenHands Context Condensation** pattern illustrates a bounded memory approach that preserves:
*   Active goals and progress markers.
*   Critical file snippets currently under modification.
*   Failing test logs (to prevent regression).
*   Summary of past actions [README.md:44-45]().

### Context-Efficient Backpressure
To prevent agents from "burning" their context window on noisy or repetitive errors, harnesses implement backpressure. This mechanism detects when an agent is stuck in a loop (e.g., repeatedly failing the same test) and forces a pause or a state reset before the context window is exhausted [README.md:43-44]().

## Memory Hierarchy in Agent Harnesses

Harnesses often implement a multi-tiered memory system to balance immediate reasoning with long-term persistence.

| Memory Type | Implementation | Purpose |
| :--- | :--- | :--- |
| **KV-Cache Memory** | Model-level caching | Optimizing for "locality" to speed up repeated prefix processing [README.md:40-41](). |
| **Filesystem Memory** | `CLAUDE.md`, `AGENTS.md` | Durable, repo-local instructions that survive session restarts [README.md:45-46, 60-61](). |
| **Handoff Artifacts** | `init.sh`, State files | Passing state between different specialized agents or sessions [README.md:29-30](). |
| **Working State** | JSONL Trace logs | Capturing the trajectory of the agent for evaluation and resume behavior [README.md:104-106](). |

### Diagram: Memory Flow and State Persistence
This diagram shows how different memory entities interact within the harness to maintain continuity.

**Memory State Transition**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User_Goal"]
        B["CLAUDE.md_Instructions"]
    end

    subgraph "Code_Entity_Space"
        C["Agent_Runtime"]
        D["KV_Cache_Locality"]
        E["Filesystem_Memory"]
        F["init.sh_Handoff"]
        G["JSONL_Trace_Logs"]
    end

    A --> C
    B --> E
    E --> C
    C <--> D
    C --> G
    G --> F
    F --> C
```
Sources: [README.md:29-30](), [README.md:40-41](), [README.md:45-46](), [README.md:104-106]()

## KV-Cache Locality & Optimization

Modern agent harnesses, such as **Manus**, emphasize **KV-cache locality**. By structuring prompts so that the static parts (system instructions, tool definitions) appear first and remain unchanged, the harness allows the inference engine to cache these tokens. This reduces latency and cost during the multi-turn "Plan-Act-Observe" loop [README.md:40-41]().

## Pause-Resume & Handoff Behavior

Long-running tasks often exceed the capacity of a single context window or a single continuous execution. Harnesses manage this through **Pause-Resume** logic and **Handoff Artifacts**.

1.  **Initializer Agents**: A specialized agent sets up the environment and creates an `init.sh` or similar script [README.md:29-30]().
2.  **State Checkpointing**: The harness periodically flushes the current "Working State" to durable storage.
3.  **Handoff**: When a session reaches a limit, the harness generates a summary artifact that a fresh agent instance can use to resume the task without re-processing the entire history [README.md:29-30, 42-43]().

### Diagram: The Handoff Loop
The transition from an active session to a resumed session via handoff artifacts.

**Session Handoff Logic**
```mermaid
sequenceDiagram
    participant H as "Harness_Runtime"
    participant A1 as "Primary_Agent"
    participant FS as "Filesystem_Memory"
    participant A2 as "Resume_Agent"

    H->>A1: Execute Task
    A1->>FS: Update "CLAUDE.md" (Rules)
    A1->>FS: Write "init.sh" (State)
    Note over A1: Context Limit Reached
    H->>A1: Terminate Session
    H->>A2: Spawn with "init.sh"
    A2->>FS: Read "init.sh"
    A2->>A2: Reconstruct Working Memory
    A2->>H: Continue Task
```
Sources: [README.md:29-30](), [README.md:45-46](), [README.md:56-57]()

## Implementation Reference: Filesystem Memory

Harnesses use specific files to anchor agent behavior and provide "durable memory" that doesn't consume the dynamic context window's token budget for every turn:

*   **`CLAUDE.md`**: Used by Anthropic's Claude Code to store project-specific norms, build commands, and test instructions [README.md:45-46, 56-57]().
*   **`AGENTS.md` / `agent.md`**: Open standards for machine-readable instructions that guide agent behavior across different toolsets [README.md:60-61]().

Sources:
* [README.md:29-33]()
* [README.md:39-46]()
* [README.md:56-57]()
* [README.md:60-61]()
* [README.md:104-106]()

---

# Page: Constraints, Guardrails & Safe Autonomy

# Constraints, Guardrails & Safe Autonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The primary objective of harness engineering in the domain of constraints and safe autonomy is to move from reactive human oversight to proactive, architectural enforcement of safety and quality. This involves creating a "sandbox" for agent operations where the model can exert maximum utility with minimum risk. By shifting quality checks and security policies into the agent loop—rather than treating them as post-hoc reviews—the harness enables long-running, autonomous workflows that remain grounded in the intended system state.

## Core Architectural Guardrails

Safe autonomy is achieved by wrapping the agent's interaction with the external world in multiple layers of protection. These layers ensure that the agent operates within a defined blast radius and adheres to organizational or project-specific policies.

### Sandboxing and Execution Boundaries
To prevent destructive actions or unauthorized access, agents must operate within isolated environments. Anthropic’s approach to Claude Code emphasizes reducing approval friction by implementing robust sandboxing, allowing the agent to execute code without constant manual permission prompts [README.md:49-50](). This is often implemented through:
*   **Ephemeral Runtimes:** Isolated containers (e.g., Docker or specialized micro-VMs) that are destroyed after the task is completed.
*   **Tool Masking:** Restricting the agent's view of available tools based on the current context or security tier [README.md:40-40]().
*   **Confirmation Mode:** A selective gate where the harness requires human intervention only for high-risk actions (e.g., deleting a database or pushing to production), while allowing low-risk actions (e.g., reading files) to proceed autonomously [README.md:52-52]().

### MCP-Based Tool Boundaries
The Model Context Protocol (MCP) provides a standardized way to define tool boundaries. By using MCP, developers can give agents controlled execution power through explicit, inspectable interfaces [README.md:50-51](). This moves the "trust" from the model's intent to the tool's implementation; if the tool interface is designed safely, the model cannot exceed the tool's predefined capabilities regardless of its prompt.

### Safe Autonomy Data Flow
The following diagram illustrates how a harness intercepts agent actions to apply constraints before they reach the execution environment.

**Agent-Harness Execution Gate**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Model"] -- "Generate Tool Call" --> B["Harness Action Interceptor"]
    end

    subgraph "Harness Logic (Code Entity Space)"
        B -- "Validate Policy" --> C{"PolicyEngine"}
        C -- "Rejected" --> D["Error Feedback to Agent"]
        C -- "Approved" --> E["Execution Sandbox"]
        
        subgraph "Safe Execution Environment"
            E -- "Run command" --> F["Ephemeral Container"]
            F -- "Return Stdout/Stderr" --> G["Output Analyzer"]
        end
    end

    G -- "Sanitized Result" --> A
    D -- "Context Injection" --> A
```
Sources: [README.md:49-52](), [README.md:31-31]()

## Prompt Injection & Security Mitigation

Autonomous agents are susceptible to prompt injection, where malicious data in the environment (e.g., a README file or a web page the agent reads) contains instructions that hijack the agent's control flow. 

Mitigation strategies implemented in harnesses like OpenHands include:
*   **Analyzers:** Background processes that scan agent inputs and tool outputs for suspicious patterns or "jailbreak" attempts [README.md:52-52]().
*   **Hard Policies:** Immutable rules coded into the harness that the model cannot override via prompting (e.g., "never access the `/etc/` directory").
*   **Execution Feedback Loops:** When an agent attempts an unauthorized action, the harness provides a structured error message that steers the agent back into the allowed operational space [README.md:52-52]().

## Moving Quality into the Loop

A key principle of harness engineering is the transition from manual review to automated, in-loop verification. Rather than a human checking the agent's work at the end, the harness forces the agent to verify its own work against architectural constraints.

### Reference Applications and Exemplars
Thoughtworks suggests "anchoring" agents to a reference application. By providing concrete exemplars of "good" code or architecture within the harness, the agent is constrained to produce consistent, high-quality output that matches the existing codebase's patterns [README.md:54-54]().

### Self-Verification and Internal Quality
Harnesses can automate quality checks by integrating tools like linters, test runners, and type checkers directly into the agent's workflow.
1.  **Agent Action:** The agent modifies a file.
2.  **Harness Trigger:** The harness automatically runs `pytest` or `npm test`.
3.  **Feedback:** The results are injected back into the context window.
4.  **Correction:** The agent is required to fix any regressions before the task is considered "complete" [README.md:53-53](), [README.md:56-56]().

**In-Loop Quality Verification Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent (Claude/GPT)"
    participant Harness as "Harness (e.g., SWE-agent/OpenHands)"
    participant Env as "Execution Sandbox"
    participant Verifier as "Quality Verifier (Linter/Tests)"

    Agent->>Harness: Request File Edit
    Harness->>Env: Apply Edit to Filesystem
    Harness->>Verifier: Trigger `run_quality_checks()`
    Verifier-->>Harness: Return Test Failures/Lint Errors
    Harness->>Agent: Inject Errors into Context (Backpressure)
    Note over Agent: Agent analyzes failures
    Agent->>Harness: Request Fix Edit
    Harness->>Env: Apply Fix
    Harness->>Verifier: Trigger `run_quality_checks()`
    Verifier-->>Harness: Return Success (All Passed)
    Harness->>Agent: Confirm Task Completion
```
Sources: [README.md:29-30](), [README.md:53-53](), [README.md:56-56]()

## Summary of Safe Autonomy Primitives

| Primitive | Description | Key Reference |
| :--- | :--- | :--- |
| **Sandboxing** | Isolated execution environments to prevent host system damage. | [README.md:49-49]() |
| **Tool Masking** | Dynamic filtering of available tools based on security context. | [README.md:40-40]() |
| **Confirmation Mode** | Human-in-the-loop gates for destructive or high-cost actions. | [README.md:52-52]() |
| **In-Loop Verifiers** | Automated tests and linters that must pass for an agent to finish. | [README.md:53-53]() |
| **MCP Boundaries** | Using Model Context Protocol to strictly define tool capabilities. | [README.md:50-51]() |

Sources: [README.md:40-56]()

---

# Page: Specs, Agent Files & Workflow Design

# Specs, Agent Files & Workflow Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section details the mechanisms for defining, constraining, and persisting agent behavior through repo-local instruction files and structured specifications. It covers the transition from ephemeral prompting to durable, version-controlled harness configurations that allow agents to maintain continuity across sessions and handoffs.

## Repo-Local Instruction Files

Repo-local instruction files serve as the "permanent memory" and "standard operating procedures" (SOPs) for agents working within a specific codebase. By placing these files in the root of a repository, developers provide the agent with immediate context regarding coding standards, build commands, and architectural constraints without requiring manual re-entry of instructions in every new session.

### Core File Formats

*   **CLAUDE.md**: Originally popularized by Anthropic's Claude Code, this file contains project-specific instructions, preferred libraries, and style guides [README.md:45-45](). It acts as a guide for the agent to ensure its output aligns with the existing codebase's patterns [README.md:56-56]().
*   **AGENTS.md**: A lightweight, open format designed to tell agents how to work inside a codebase, providing a standardized location for agent-specific metadata and instructions [README.md:60-60]().
*   **agent.md**: A standardization effort focused on making agent instructions machine-readable across different tools and platforms [README.md:61-61]().

### Data Flow: From File to Context

The following diagram illustrates how repo-local files are ingested by an agent runtime to shape the operational environment.

**Agent Instruction Ingestion Workflow**

```mermaid
graph TD
    subgraph "Repository Root"
        C["CLAUDE.md"]
        A["AGENTS.md"]
        S["spec.md"]
    end

    subgraph "Agent Runtime / Harness"
        R["Runtime Loader"]
        P["System Prompt Assembler"]
        T["Tool Constraint Engine"]
    end

    C --> R
    A --> R
    S --> R

    R --> P
    R --> T

    P -->|"Injected Context"| LLM["LLM (Codex/Claude)"]
    T -->|"Allowed Toolset"| LLM
    LLM -->|"Action/Code"| FS["Filesystem/Execution Sandbox"]
```
Sources: [README.md:28-29](), [README.md:45-45](), [README.md:60-61]()

---

## Spec-Driven Development

Spec-driven development in harness engineering involves using structured documents to define the "Definition of Done" and the technical boundaries for a task before the agent begins execution.

### GitHub Spec Kit & Kiro
The **GitHub Spec Kit** provides a framework for defining technical specifications that agents can ingest to reduce ambiguity [README.md:62-62](). **Kiro** (Kiro Is Research-Oriented) extends this by focusing on research-heavy workflows where the agent must explore and document findings within a spec-driven harness [README.md:63-63]().

### 12 Factor Agents
The **12 Factor Agents** principles provide a methodology for building portable and resilient agents. Key factors relevant to workflow design include:
*   **Codebase**: One codebase tracked in revision control, many deploys.
*   **Dependencies**: Explicitly declare and isolate dependencies (e.g., via MCP or `init.sh`).
*   **Config**: Store configuration in the environment or repo-local files.
*   **Statelessness**: Treating the agent as a stateless process that relies on externalized state (handoff artifacts) for continuity.

Sources: [README.md:62-64](), [README.md:67-67]()

---

## Workflow Continuity & Handoff Artifacts

Long-running tasks often exceed the context window of a single session. Harness engineering solves this through **handoff artifacts** and **session resumption patterns**.

### The Handoff Pattern
When an agent reaches a context limit or a logical milestone, it generates a "handoff" artifact—a summary of current progress, pending tasks, and critical state. This allows a subsequent agent (or the same agent in a fresh window) to resume work without re-processing the entire history.

**Multi-Session Continuity via Handoffs**

```mermaid
sequenceDiagram
    participant S1 as Session 1 (Agent)
    participant FS as Filesystem (Harness)
    participant S2 as Session 2 (Agent)

    S1->>S1: Executes Task (Build/Test)
    S1->>FS: Write progress to 'handoff.md'
    S1->>FS: Write state to 'init.sh'
    Note over S1, FS: Context Window Exhausted
    
    S2->>FS: Read 'CLAUDE.md' (SOPs)
    S2->>FS: Read 'handoff.md' (Current State)
    S2->>FS: Execute 'init.sh' (Restore Env)
    S2->>S2: Resume Task
```
Sources: [README.md:29-30](), [README.md:42-42](), [README.md:44-44]()

### Key Continuity Artifacts
| Artifact | Purpose | Reference |
| :--- | :--- | :--- |
| `init.sh` | Shell script to bootstrap the environment and restore state. | [README.md:29-29]() |
| `handoff.md` | Human/machine-readable summary of work-in-progress. | [README.md:29-30]() |
| `checkpoints` | Version-controlled snapshots of the codebase at known good states. | [README.md:56-56]() |
| `context_condenser` | Logic to prune the history while keeping failing tests and goals. | [README.md:44-44]() |

---

## Workflow Design Patterns

Effective harness design moves beyond simple loops to structured workflows.

1.  **Initializer Agents**: Specialized agents that set up the environment, run `init.sh`, and verify the harness before the primary agent starts [README.md:29-29]().
2.  **Self-Verification**: Agents are instructed to run validation suites (browser validation, unit tests) as part of their "done" criteria [README.md:28-28](), [README.md:29-29]().
3.  **Pause-Resume**: The ability for a harness to detect context pressure and trigger a "save state" operation, preserving the `working_memory` into a file for the next turn [README.md:39-40]().

**Workflow Logic Comparison**

| Feature | Raw Prompting | Harness-Driven Workflow |
| :--- | :--- | :--- |
| **State** | Lost between sessions | Persisted in repo-local artifacts |
| **Instructions** | Repeated in system prompt | Externalized in `CLAUDE.md` / `AGENTS.md` |
| **Validation** | Manual or absent | Automated via `init.sh` and test loops |
| **Scalability** | Limited by context window | Extended via handoffs and condensation |

Sources: [README.md:28-30](), [README.md:33-33](), [README.md:39-40](), [README.md:44-44]()

---

# Page: Evaluation & Observability

# Evaluation & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Evaluation and observability in harness engineering represent the shift from anecdotal "vibe-based" testing to rigorous, automated measurement of agent performance. This page provides a high-level overview of how harness quality is quantified through trace analysis, deterministic verification, and standardized benchmarks.

The core objective is to move beyond measuring simple model accuracy and instead evaluate the entire **agent-harness system**. This includes how well the harness provides context, handles tool-call failures, and enforces architectural constraints during long-horizon tasks.

## Measurement Framework

Measuring an agent's success requires a multi-layered approach that bridges the gap between natural language goals and concrete code states.

### Trace Grading & Observability
Observability focuses on the "how" of an agent's trajectory. By capturing JSONL trace logs of every model interaction, tool call, and environment response, developers can apply trajectory critics to identify where a harness failed to provide necessary information or where an agent ignored a constraint. 

For details on trace logs and trajectory critics, see [Evals Methodology & Observability](#3.1).

### Deterministic Verifiers
Unlike standard LLM evals, harness evaluation often relies on deterministic verifiers—code-based checks (like test suites or linter outputs) that provide a binary pass/fail on the agent's work. This moves the evaluation from "does this look right?" to "does this function correctly in the runtime?"

### System Mapping: From Task to Execution
The following diagram illustrates how a high-level task is translated through the harness into measurable code entities and verified.

**Harness Evaluation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task (README.md)"]
        Critique["Trajectory Critic (LLM-as-a-Judge)"]
    end

    subgraph "Harness & Logic Space"
        Harness["Agent Harness"]
        Trace["JSONL Trace Logs"]
        Verifier["Deterministic Verifier (init.sh / tests)"]
    end

    subgraph "Code Entity Space"
        Files["Source Code (repo-local)"]
        Runtime["Sandboxed Runtime"]
        Output["Process Exit Codes / Stdout"]
    end

    Task --> Harness
    Harness --> Files
    Files --> Runtime
    Runtime --> Output
    Output --> Verifier
    Verifier --> Trace
    Trace --> Critique
```
Sources: [README.md:28-31](), [README.md:104-108]()

## Evals Methodology & Observability

Evaluating an agent is distinct from evaluating a static model. It requires measuring multi-turn interactions and the agent's ability to recover from errors. Methodology covers:
*   **Single-step vs. Full-run Evals**: Testing individual tool calls versus the entire task completion.
*   **Infrastructure Noise**: Managing flakiness in the sandboxed environment that might skew results.
*   **Workflow-level Measurement**: Assessing how the harness facilitates handoffs between different agent sessions.

For details, see [Evals Methodology & Observability](#3.1).

## Benchmark Landscape

Benchmarks provide the "ground truth" for validating harness improvements. The landscape ranges from coding-specific challenges to general-purpose OS navigation:
*   **SWE-bench**: Focuses on resolving real-world GitHub issues.
*   **Terminal-Bench/Harbor**: Tests proficiency in CLI environments.
*   **WebArena/OSWorld**: Measures agents acting across complex UI and operating system boundaries.

The choice of benchmark depends on whether the harness is optimized for context handling, tool calling, or long-horizon planning.

For details, see [Benchmark Landscape](#3.2).

## Bridging Logic and Execution

The evaluation process must map high-level instructions to the low-level execution feedback that the harness provides to the agent.

**Evaluation Feedback Loop**
```mermaid
graph LR
    subgraph "Harness Infrastructure"
        direction TB
        "JSONL_Logger"["JSONL Trace Logger"]
        "Env_Feedback"["Runtime Feedback (stderr/stdout)"]
    end

    subgraph "Evaluation Logic"
        direction TB
        "Verifier_Script"["deterministic_verifier.py / init.sh"]
        "Bench_Suite"["SWE-bench / Harbor"]
    end

    "Env_Feedback" --> "Verifier_Script"
    "Verifier_Script" --> "JSONL_Logger"
    "Bench_Suite" --> "Verifier_Script"
    "JSONL_Logger" --> "Score_Report"["Final Evaluation Score"]
```
Sources: [README.md:104-115](), [README.md:130-135]()

| Component | Role in Evaluation | Source |
| :--- | :--- | :--- |
| **JSONL Traces** | Captures the step-by-step trajectory for post-hoc analysis. | [README.md:104-108]() |
| **Deterministic Verifiers** | Uses `init.sh` or test runners to validate state changes. | [README.md:29-30]() |
| **Trajectory Critics** | LLM-based review of the agent's decision-making process. | [README.md:104-108]() |
| **Benchmarks** | Standardized datasets (e.g., GAIA, OSWorld) for comparative scoring. | [README.md:120-130]() |

Sources: [README.md:29-30](), [README.md:104-108](), [README.md:120-135]()

---

# Page: Evals Methodology & Observability

# Evals Methodology & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the technical design and implementation of evaluation systems for AI agent harnesses. Unlike standard LLM benchmarks that measure model knowledge, harness evaluations focus on the reliability of the **environment-agent loop**. This includes the analysis of JSONL trace logs, the development of deterministic verifiers, and the orchestration of multi-turn trajectories to measure workflow-level success.

## The Agent Evaluation Loop

Evaluating an agent within a harness requires moving beyond single-turn prompt/response pairs to multi-step trajectories. The harness must capture the full interaction between the model and its environment (tools, filesystem, and shell).

### JSONL Trace Logging and Telemetry
The primary artifact for observability in harness engineering is the **trace**. High-fidelity traces are typically stored as JSONL files, where each line represents a state transition, a tool call, or a model response. This allows for asynchronous "replay" of agent sessions for grading.

*   **System Traces:** Capture the raw interaction between the model and the harness [README.md:28-31]().
*   **Trajectory Logs:** Record the sequence of actions taken by the agent, often including the specific tool arguments and the resulting environment feedback (e.g., stdout/stderr from a sandboxed shell) [README.md:76-78]().

### Deterministic Verifiers vs. LLM Critics
Effective evaluation utilizes a tiered approach to grading:

| Evaluator Type | Implementation | Purpose |
| :--- | :--- | :--- |
| **Deterministic Verifiers** | Code-based checks (e.g., `grep`, unit test runners, file existence) | Validating hard constraints and functional correctness [README.md:68-71](). |
| **Trajectory Critics** | LLM-based agents (e.g., "Judge" models) | Grading "soft" qualities like efficiency, tool-calling style, and adherence to `CLAUDE.md` instructions [README.md:73-75](). |
| **Self-Verification** | The agent itself checks its work via an `init.sh` or validation script | Reducing the burden on external evaluators by building quality into the loop [README.md:29-30](). |

**Sources:** [README.md:28-31](), [README.md:68-78](), [README.md:29-30]()

---

## Evaluation Scopes: Task vs. Workflow

Harness engineering distinguishes between the ability to complete a single unit of work and the ability to maintain a healthy system state over long durations.

### 1. Task-Level Measurement (Single-Step / Full-Run)
Focuses on whether the agent solved a specific, isolated problem (e.g., "Fix the bug in `auth.py`").
*   **Single-Step Evals:** Measure the accuracy of a single tool call or response given a static context.
*   **Full-Run Evals:** Measure the agent's ability to navigate from an initial state to a goal state using multiple turns [README.md:33-35]().

### 2. Workflow-Level Measurement (Multi-Turn / Multi-Session)
Focuses on the agent's behavior over long horizons, including its ability to handle "backpressure" and context entropy.
*   **Context Efficiency:** Measuring if the agent "burns" context window on repetitive failing actions or noisy tool output [README.md:43-44]().
*   **Handoff Artifacts:** Evaluating the quality of summary files or state checkpoints that allow a new agent session to resume work [README.md:29-30]().

### 3. Infrastructure Noise and Flakiness
A critical component of harness observability is distinguishing between **model failure** and **infrastructure noise**. Evaluations must account for:
*   **Sandboxing Latency:** Delays in tool execution that might trigger timeouts.
*   **Non-deterministic Environment State:** Residual files from previous eval runs affecting the current run.

**Sources:** [README.md:29-30](), [README.md:33-35](), [README.md:43-44]()

---

## Technical Architecture: Evals Data Flow

The following diagram illustrates how evaluation data flows from the agent runtime into observability tools and verifiers.

### Agent-Harness Telemetry Flow
```mermaid
graph TD
    subgraph "Execution Environment"
        A["Agent Model"] -- "Tool Call" --> B["Harness Runtime"]
        B -- "Execute (init.sh/Shell)" --> C["Sandbox/Filesystem"]
        C -- "Stdout/Stderr" --> B
        B -- "Observation" --> A
    end

    subgraph "Observability & Evals"
        B -- "Log Event" --> D[("JSONL Trace Logs")]
        D --> E["Deterministic Verifiers"]
        D --> F["LLM Trajectory Critic"]
        E -- "Pass/Fail" --> G["Eval Dashboard"]
        F -- "Qualitative Score" --> G
    end

    subgraph "Code Entities"
        B -- "Read" --> H["CLAUDE.md / AGENTS.md"]
        E -- "Check" --> I["Unit Tests / Linters"]
    end
```
**Sources:** [README.md:28-31](), [README.md:60-61](), [README.md:68-71](), [README.md:76-78]()

---

## Implementation Patterns

### Deterministic Verifiers (Unit-Test Based)
The most robust evaluations use existing software engineering artifacts as the "ground truth." For coding agents, this involves the harness automatically running a test suite after the agent signals completion.

*   **Success Metric:** Did the agent transition the codebase from a failing test state to a passing test state without regressing existing tests? [README.md:53-55]().
*   **Artifacts:** The harness tracks the creation of new test files or modifications to existing ones as part of the eval record.

### Trajectory Critics (Agent-as-Judge)
When evaluating "agenticness"—the quality of reasoning and tool selection—harnesses employ a "Judge" model.
*   **Input:** The full JSONL trace of the session.
*   **Criteria:** Did the agent use the most efficient tool? Did it ignore relevant context in `AGENTS.md`? [README.md:73-75]().

### Bridging Natural Language to Code Space
This diagram maps high-level evaluation concepts to the specific code entities and files defined in the repository and referenced articles.

```mermaid
graph LR
    subgraph "Natural Language Space (Intent)"
        NL1["'Fix the bug'"] 
        NL2["'Follow repo style'"]
    end

    subgraph "Code Entity Space (Implementation)"
        CE1["Deterministic Verifier"]
        CE2["Trajectory Critic"]
        CE3["Harness Trace"]
        
        NL1 --> CE1
        NL2 --> CE2
        
        CE1 -- "References" --> FILE1["test_suite.py"]
        CE2 -- "Parses" --> FILE2["session.jsonl"]
        CE3 -- "Reads" --> FILE3["CLAUDE.md"]
        CE3 -- "Reads" --> FILE4["AGENTS.md"]
    end
```
**Sources:** [README.md:45-46](), [README.md:60-61](), [README.md:68-71](), [README.md:76-78]()

---

## Key Metrics for Harness Performance

1.  **Resolution Rate:** The percentage of tasks (e.g., from SWE-bench) successfully resolved by the agent-harness pair [README.md:100-103]().
2.  **Tokens-to-Solution:** A measure of context efficiency; how many tokens were consumed before the verifier passed [README.md:39-40]().
3.  **Tool Call Accuracy:** Frequency of malformed tool calls or calls that violate sandboxing constraints [README.md:51-52]().
4.  **Recovery Rate:** The ability of the agent to recover from a "useful failure" (e.g., a compiler error) within the same session [README.md:40-41]().

**Sources:** [README.md:39-41](), [README.md:51-52](), [README.md:100-103]()

---

# Page: Benchmark Landscape

# Benchmark Landscape

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Benchmark Landscape section of the Awesome Harness Engineering repository provides a curated collection of evaluation frameworks designed to stress-test the interaction between an AI model and its surrounding harness. Unlike traditional LLM benchmarks that measure raw reasoning or knowledge retrieval, harness-centric benchmarks focus on the agent's ability to navigate complex environments, manage long-horizon state, and utilize tools effectively within sandboxed runtimes.

## Purpose and Scope

In harness engineering, benchmarks serve as the primary validation mechanism for architectural decisions such as context condensation strategies, tool definitions, and sandboxing policies. This landscape categorizes benchmarks by their primary "stressor"—the specific harness capability they are designed to break or measure.

### Key Benchmark Stressors
| Stressor | Description | Primary Benchmarks |
| :--- | :--- | :--- |
| **Context Handling** | Ability to manage KV-cache, prune irrelevant logs, and maintain "working memory" over thousands of tokens. | SWE-bench, OpenHands Trajectory |
| **Tool Calling/MCP** | Precision in using Model Context Protocol (MCP) servers and external APIs without hallucination. | MCP Bench, AgentBench |
| **Long-Horizon Planning** | Maintaining a goal across hundreds of turns and multiple environment resets. | GAIA, Terminal-Bench/Harbor |
| **Environment Interaction** | Navigation of real-world interfaces (CLI, Browser, OS). | OSWorld, WebArena, Terminal-Bench |

Sources: [README.md:3-7](), [README.md:104-106]()

---

## Technical Landscape of Agent Benchmarks

The following diagram maps the relationship between the natural language intent of a benchmark and the specific code entities/runtimes used to execute it.

### Benchmark Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task (e.g., 'Fix Issue #123')"]
        Spec["Benchmark Spec (JSONL/YAML)"]
    end

    subgraph "Harness Code Entity Space"
        Harness["Agent Harness (e.g., Harbor/SWE-agent)"]
        Verifier["Deterministic Verifier (e.g., pytest, diff)"]
        Runtime["Sandboxed Runtime (Docker/MCP)"]
    end

    Spec -->|"defines"| Task
    Task -->|"ingested by"| Harness
    Harness -->|"executes in"| Runtime
    Runtime -->|"provides feedback"| Harness
    Harness -->|"submits trace"| Verifier
    Verifier -->|"compares against"| Spec
```
Sources: [README.md:104-122](), [README.md:124-135]()

---

## Detailed Benchmark Survey

### 1. SWE-bench (Software Engineering Benchmark)
SWE-bench is the industry standard for evaluating coding agents on real-world GitHub issues. It stresses the harness's ability to provide a usable development environment (compilers, linters, test runners) and the agent's ability to navigate large codebases.
- **Harness Requirement:** High-fidelity filesystem access and `pytest`/`unittest` integration.
- **Focus:** Context engineering for massive repositories and patch generation.
- **Reference:** [README.md:104-105]()

### 2. Harbor & Terminal-Bench
Harbor is a generalized evaluation harness that provides a unified interface for various benchmarks, specifically focusing on terminal-based interactions.
- **Implementation Detail:** It utilizes a "sandbox-first" approach where the harness manages the lifecycle of Docker containers for every task instance.
- **Focus:** CLI-based tool use and multi-step terminal workflows.
- **Reference:** [README.md:124-125](), [README.md:144-145]()

### 3. GAIA (General AI Assistants)
GAIA focuses on tasks that are conceptually simple for humans but difficult for AI, requiring the use of multiple tools (web search, file manipulation, calculation).
- **Harness Requirement:** Orchestration of disparate tools and multi-modal input handling.
- **Focus:** Tool-use accuracy and reasoning over provided context.
- **Reference:** [README.md:107-108]()

### 4. OSWorld & WebArena
These benchmarks move beyond the terminal into GUI-based environments.
- **OSWorld:** Evaluates agents in a full Linux desktop environment.
- **WebArena:** Focuses on autonomous web navigation and interaction with complex sites (e.g., GitLab, Map).
- **Harness Requirement:** VNC/Screen capture streams and pixel-to-coordinate mapping.
- **Reference:** [README.md:109-112]()

### 5. MCP Bench
A specialized benchmark for the Model Context Protocol (MCP).
- **Focus:** Specifically measures the reliability of tool discovery and execution through MCP servers.
- **Harness Requirement:** Implementation of an `MCP Client` capable of dynamic server attachment.
- **Reference:** [README.md:113-114]()

---

## Benchmark Selection Logic

Choosing the right benchmark depends on the component of the harness being validated. The following diagram illustrates the selection process based on the `Agent Harness` architecture.

### Harness Validation Mapping
```mermaid
graph LR
    subgraph "Harness Component"
        CM["Context Manager"]
        TE["Tool Executor"]
        OSI["OS/Browser Interface"]
        LHP["Long-Horizon Planner"]
    end

    subgraph "Recommended Benchmark"
        SWE["SWE-bench"]
        MCPB["MCP Bench"]
        WA["WebArena / OSWorld"]
        HAR["Harbor / Terminal-Bench"]
    end

    CM --> SWE
    TE --> MCPB
    OSI --> WA
    LHP --> HAR
```
Sources: [README.md:104-114](), [README.md:124-125]()

### Comparison Table for Harness Engineers

| Benchmark | Environment | Primary Feedback Loop | Difficulty Driver |
| :--- | :--- | :--- | :--- |
| **SWE-bench** | Repo / Git | Unit Test Results | Repo size & dependency hell |
| **Terminal-Bench** | Bash / CLI | Stdout / Stderr | Command syntax & state |
| **GAIA** | File / Web | Exact Match String | Tool orchestration |
| **WebArena** | Browser | DOM / Visual State | Element identification |
| **AgentBench** | Multi-env | Mixed | Task diversity |

Sources: [README.md:104-122]()

---

## Implementation Considerations

When integrating these benchmarks into a harness (such as `SWE-agent` or `Harbor`), engineers must handle the following data flow:

1.  **Environment Initialization:** Using scripts like `init.sh` to set up the sandbox state as defined in the benchmark metadata [README.md:29-30]().
2.  **Trajectory Logging:** Capturing every model turn, tool call, and environment response in a `trace.jsonl` for post-run evaluation [README.md:92-93]().
3.  **Deterministic Verification:** Running a "verifier" script that checks the final state of the environment against the "gold" solution (e.g., checking if a specific bug in a repo was fixed by running the reproduction script) [README.md:94-95]().

Sources: [README.md:29-30](), [README.md:92-95](), [README.md:131-133]()

---

# Page: Runtimes, Harnesses & Reference Implementations

# Runtimes, Harnesses & Reference Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section provides an overview of concrete harness implementations and the runtime infrastructure required to support autonomous agents. While earlier sections focus on the theory of context and constraints, this page introduces the physical "scaffolding" that executes agent actions, manages state across sessions, and provides the feedback loops necessary for self-correction.

The resources curated here bridge the gap between high-level orchestration and low-level execution environment design, focusing on how specific implementations like `SWE-agent` or `AgentKit` handle the complexities of long-running tasks.

## Architecture of a Harness Implementation

A reference harness implementation typically consists of a model-agnostic runtime that manages the interaction between the LLM and a target environment (e.g., a filesystem, a container, or a browser). The harness is responsible for translating model outputs into system commands and injecting the resulting execution feedback back into the model's context.

### Conceptual Mapping: Natural Language to Code Entity Space

The following diagram illustrates how high-level harness requirements (Natural Language Space) map to specific code entities and infrastructure patterns (Code Entity Space) found in the reference implementations.

**Harness Implementation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        A["'Execute code safely'"]
        B["'Remember task progress'"]
        C["'Provide feedback loops'"]
        D["'Initialize environment'"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["Sandboxed Container / Docker"]
        B1["Durable State / Event Log"]
        C1["STDERR/STDOUT Capture"]
        D1["init.sh / Setup Scripts"]
        
        A --> A1
        B --> B1
        C --> C1
        D --> D1
    end

    subgraph "Reference Entities"
        A1 --- E1["SWE-ReX"]
        B1 --- E2["Inngest / AgentKit"]
        C1 --- E3["execution-feedback loop"]
        D1 --- E4["Anthropic init.sh pattern"]
    end
```
Sources: [README.md:29-31](), [README.md:35-35](), [README.md:112-114]()

## Coding-Agent Harnesses

Coding-agent harnesses are specialized environments designed to solve software engineering problems. They focus heavily on the **execution-feedback loop**, where a sandboxed run produces compiler or test output that is immediately injected back into the agent's context to inform the next action.

Key implementations in this category include:
*   **SWE-agent**: A baseline for autonomous software engineering that turns LMs into agents that can interact with a local shell.
*   **SWE-ReX**: A sandboxed execution environment designed specifically for the SWE-bench evaluation cycle.
*   **Claude Agent SDK**: Anthropic's reference for building agents that follow the "initializer agent" and "handoff artifact" patterns.

For a deep dive into sandboxed execution and feedback loops, see **[Coding-Agent Harnesses](#4.1)**.

Sources: [README.md:112-118](), [README.md:29-30]()

## General-Purpose Runtimes & Toolkits

General-purpose runtimes provide the infrastructure for agents that extend beyond simple coding tasks. These toolkits often treat state, retries, and traces as first-class citizens, moving away from simple "scripts" toward durable infrastructure.

### Framework vs. Runtime vs. Harness
The distinction is critical for engineering reliability:
*   **Framework**: Provides the abstractions (e.g., LangChain).
*   **Runtime**: Provides the execution engine and durable state (e.g., Inngest).
*   **Harness**: The specific configuration of prompts, tools, and constraints applied to a task.

**Infrastructure Relationship**
```mermaid
graph LR
    subgraph "Runtime Infrastructure"
        R1["Inngest (Event-Driven)"]
        R2["Durable State / Retries"]
    end

    subgraph "Harness Logic"
        H1["init.sh (Environment Setup)"]
        H2["Tool Masking / Policy"]
        H3["Context Condensation"]
    end

    subgraph "Execution"
        E1["Agent Action"]
        E2["Environment Feedback"]
    end

    R1 --> H1
    R2 --> H2
    H1 --> E1
    E1 --> E2
    E2 --> H3
    H3 --> R2
```
Sources: [README.md:31-31](), [README.md:35-35](), [README.md:44-44]()

Key toolkits include:
*   **AgentKit**: A TypeScript-based, event-driven runtime using Inngest for durable execution.
*   **Harbor**: A generalized evaluation harness designed to run benchmarks across different agent architectures.

For details on durable state and `init.sh` patterns, see **[General-Purpose Runtimes & Toolkits](#4.2)**.

Sources: [README.md:35-35](), [README.md:123-123](), [README.md:29-29]()

---

# Page: Coding-Agent Harnesses

# Coding-Agent Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Coding-agent harnesses are specialized execution environments designed to bridge the gap between high-level natural language intent and low-level filesystem and process operations. Unlike general-purpose chat interfaces, these harnesses implement a tight **execution-feedback loop**: they provide the agent with tools to modify code, a sandbox to execute that code, and a mechanism to inject compiler or test output back into the context window for iterative refinement.

This page explores the architectural patterns of leading coding harnesses, focusing on how they manage the transition from "Natural Language Space" to "Code Entity Space" through sandboxed runtimes and structured feedback.

## The Execution-Feedback Loop

The core of a coding-agent harness is the loop that allows an agent to observe the consequences of its actions. This loop typically follows a four-stage process:

1.  **Action Selection**: The agent selects a tool (e.g., `ls`, `grep`, `python`, `npm test`) based on the current goal.
2.  **Sandboxed Execution**: The harness executes the command in an isolated environment (Docker, MicroVM, or WASM) to prevent side effects on the host system [README.md:49-50]().
3.  **Output Capture**: The harness captures `stdout`, `stderr`, and exit codes.
4.  **Context Injection**: The captured output is formatted and appended to the agent's context, often with "backpressure" or "condensation" to prevent context overflow [README.md:43-44]().

### Logic Flow: Execution-Feedback Loop

The following diagram illustrates the flow of data between the LLM (Natural Language Space) and the Runtime (Code Entity Space).

| Component | Role |
| :--- | :--- |
| **Agent SDK** | Manages the conversation state and tool-calling logic. |
| **Execution Sandbox** | Provides a safe, reproducible environment for code execution. |
| **Feedback Handler** | Parses raw CLI output into structured context for the model. |

**Data Flow in a Coding Harness**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM / Agent Logic"] -- "1. Tool Call (e.g., 'run_tests')" --> B["Agent SDK"]
        D["Context Injector"] -- "4. Observations & Errors" --> A
    end

    subgraph "Code Entity Space"
        B -- "2. Execute Command" --> C["Sandboxed Runtime (Docker/MicroVM)"]
        C -- "3. stdout / stderr / exit_code" --> E["Output Parser"]
        E -- "Structured Feedback" --> D
    end

    subgraph "Filesystem"
        C <--> F["Source Code (.py, .js, .go)"]
        C <--> G["Test Suites (pytest, jest)"]
    end
```
Sources: [README.md:29-31](), [README.md:49-51]()

## Key Harness Implementations

Several reference implementations define the current state of harness engineering for coding tasks.

### SWE-agent & SWE-ReX
SWE-agent (and its sandboxed evolution, SWE-ReX) focuses on turning LLMs into software engineers that can solve real-world GitHub issues. It utilizes a specialized **Agent-Computer Interface (ACI)** that simplifies the environment for the agent, providing high-level tools for file navigation and editing rather than raw bash access alone [README.md:122-123]().

### Claude Agent SDK
The Claude Agent SDK provides a structured way to build agents that interact with the Model Context Protocol (MCP). It emphasizes **safe autonomy** by using tool boundaries and explicit confirmation modes [README.md:49-51]().

### DeepAgents
DeepAgents focuses on long-horizon planning and deep reasoning within the coding loop, often employing "initializer agents" to set up the environment (`init.sh`) before the primary coding agent begins work [README.md:29-30]().

### Comparison of Harness Capabilities

| Feature | SWE-agent / ReX | Claude Agent SDK | DeepAgents |
| :--- | :--- | :--- | :--- |
| **Primary Goal** | GitHub Issue Solving | General Tool Use/Coding | Long-horizon Planning |
| **Sandbox Type** | Docker Containers | MCP-based Boundaries | Environment-specific |
| **State Management** | Filesystem-centric | Session-based | Handoff Artifacts |
| **Feedback Loop** | ACI-optimized output | Structured JSON | Multi-agent handoffs |

Sources: [README.md:29-31](), [README.md:122-124]()

## Context Engineering in Coding Harnesses

Coding harnesses must manage the "working memory" of the agent to prevent performance degradation as the session grows.

*   **Context Condensation**: Systems like OpenHands implement "condensation" where they prune old logs but preserve critical entities like failing tests and active goals [README.md:44-44]().
*   **Backpressure**: Harnesses apply backpressure when an agent produces too much output (e.g., a massive compiler error log), truncating the data to keep the most relevant snippets in the context window [README.md:43-43]().
*   **Repo-Local Instructions**: Files like `CLAUDE.md` or `AGENTS.md` act as "permanent memory" for the harness, ensuring the agent follows project-specific style guides and architectural constraints [README.md:45-45](), [README.md:60-61]().

### Mapping Entities: Instructions to Execution

This diagram shows how repo-local instruction files (Natural Language Space) are translated into runtime constraints (Code Entity Space).

```mermaid
graph LR
    subgraph "Natural Language Space (Instructions)"
        CL["CLAUDE.md / AGENTS.md"] -- "Defines" --> BS["Build Scripts"]
        CL -- "Defines" --> TS["Test Patterns"]
    end

    subgraph "Harness Orchestration"
        ORCH["Orchestrator"] -- "Reads" --> CL
        ORCH -- "Injects" --> SYS["System Prompt"]
    end

    subgraph "Code Entity Space (Execution)"
        SYS -- "Guides" --> EXEC["Sandboxed Execution"]
        EXEC -- "Runs" --> BS
        EXEC -- "Validates" --> TS
    end
```
Sources: [README.md:45-45](), [README.md:60-62](), [README.md:122-124]()

## Implementation Details: The Sandboxed Run

A robust coding harness typically implements a `run_command` or `execute` function that wraps the underlying shell.

1.  **Isolation**: Every command is executed in a fresh or persistent container to ensure that the agent's environment does not leak into the host [README.md:49-49]().
2.  **Telemetry**: Every action is logged as a "trace," allowing for post-run evaluation and grading [README.md:35-35]().
3.  **Verification**: After an agent modifies code, the harness often triggers an automated verification step (e.g., running `init.sh` or a test suite) before allowing the agent to proceed [README.md:29-30](), [README.md:53-53]().

### Key Components of a Sandboxed Harness

| Component | Function |
| :--- | :--- |
| `init.sh` | Sets up the environment, installs dependencies, and ensures the agent starts from a known good state [README.md:29-29](). |
| `Environment` | A class or module that manages the Docker/VM lifecycle and file I/O [README.md:122-123](). |
| `Trajectory` | A structured log of every prompt, completion, and tool output for debugging and evaluation [README.md:82-83](). |

Sources: [README.md:29-30](), [README.md:35-35](), [README.md:122-124]()

---

# Page: General-Purpose Runtimes & Toolkits

# General-Purpose Runtimes & Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the architectural foundations and reference implementations of general-purpose agent runtimes. Unlike specialized coding harnesses, these toolkits focus on the infrastructure required to support long-running, event-driven, and verifiable agentic workflows. It explores the distinction between frameworks and runtimes, the role of durable state, and the use of standardized initialization patterns.

## The Harness vs. Framework Distinction

A critical concept in harness engineering is the distinction between a "framework" and a "harness" or "runtime." While frameworks often focus on the abstraction of model calls and prompt templating, a harness focuses on the environment, state management, and reliability primitives [README.md:31-35]().

| Component | Focus | Responsibility |
| :--- | :--- | :--- |
| **Model** | Intelligence | Token prediction, reasoning, tool selection. |
| **Framework** | Abstraction | Prompt templates, model providers, basic chaining. |
| **Harness / Runtime** | Infrastructure | State persistence, retries, sandboxing, telemetry, and event-driven orchestration. |

LangChain defines the agent as a combination of the model plus the harness, where the harness provides the tools, middleware, and infrastructure necessary for the model to interact with the world [README.md:31-31](). Inngest further argues that agents require a harness that treats state and concurrency as first-class primitives rather than just a library of abstractions [README.md:35-35]().

## AgentKit: Event-Driven Runtimes

**AgentKit** (developed by Inngest) represents a shift toward event-driven, durable execution for agents. It leverages TypeScript and Inngest's orchestration engine to ensure that agentic steps are resilient to failures and context-aware [README.md:124-124]().

### Implementation & Data Flow
AgentKit treats each agentic action as a step in a durable workflow. This allows for:
*   **Durable State:** If a long-running task (like a research loop) fails halfway through, the harness can resume from the exact state of the last successful tool call [README.md:35-35]().
*   **Event-Driven Triggers:** Agents can be triggered by external system events (e.g., a GitHub webhook or a database change) rather than just manual prompts.
*   **Concurrency Control:** Managing multiple agents or tool calls in parallel without losing track of the execution graph.

### System Mapping: Event-Driven Orchestration
The following diagram maps the conceptual flow of an event-driven harness to the infrastructure entities that manage it.

**Diagram: Event-to-Action Flow in AgentKit/Inngest**
```mermaid
graph TD
    subgraph "External World"
        Event["External Event (e.g., Webhook)"]
    end

    subgraph "Inngest Infrastructure"
        Queue["Event Queue"]
        StepExecutor["Step Executor (Durable Context)"]
        StateStore["State Store (JSON Persistence)"]
    end

    subgraph "AgentKit Runtime (TypeScript)"
        Handler["Agent Handler Function"]
        ToolCall["Tool Execution Loop"]
        ContextManager["Context & Token Budget Manager"]
    end

    Event --> Queue
    Queue --> Handler
    Handler --> StepExecutor
    StepExecutor --> ToolCall
    ToolCall --> StateStore
    StateStore --> StepExecutor
    StepExecutor --> ContextManager
```
**Sources:** [README.md:35-35](), [README.md:124-124]()

## Harbor: Generalized Evaluation Harness

**Harbor** serves as a generalized harness designed specifically for evaluating agents across diverse environments. It provides a standardized containerized environment where agents can be tested against benchmarks like `Terminal-Bench` [README.md:125-125]().

Key features include:
*   **Environment Abstraction:** Providing a consistent interface for agents to interact with shell, filesystem, and network resources.
*   **Standardized Verification:** Using deterministic verifiers to check the state of the environment after an agent completes its task [README.md:104-104]().
*   **Benchmarking Integration:** Acting as the "glue" between the agent's logic and the specific requirements of benchmarks like `OSWorld` or `WebArena` [README.md:112-114]().

**Sources:** [README.md:104-104](), [README.md:112-114](), [README.md:125-125]()

## Initialization & Durable State Patterns

Effective harnesses use specific patterns to ensure agents start with the correct context and can persist their progress across many context windows.

### The `init.sh` Pattern
Anthropic's research emphasizes the use of an `init.sh` pattern (or "initializer agents"). When an agent starts in a new environment or session, the harness executes a standardized set of scripts to:
1.  Set up the environment (installing dependencies, setting PATH).
2.  Index the codebase or environment state.
3.  Provide the agent with a "Feature List" or "Task State" so it doesn't have to rediscover the context from scratch [README.md:29-30]().

### Durable State Infrastructure
To handle long-running tasks that exceed a single context window, the harness must manage "handoff artifacts." This involves:
*   **Checkpointing:** Saving the agent's internal reasoning and current progress to a file (e.g., `CHECKPOINTS.md` or a hidden state directory) [README.md:56-56]().
*   **Context Condensation:** Summarizing previous turns to fit within the token budget while preserving critical goals and failing tests [README.md:44-44]().

### System Mapping: Harness Initialization
This diagram illustrates how the harness prepares the environment for the model using initialization scripts and state recovery.

**Diagram: Harness Initialization Sequence**
```mermaid
sequenceDiagram
    participant H as Harness Runtime
    participant Env as Sandboxed Environment (Docker/LXC)
    participant Init as init.sh / Initializer Agent
    participant State as Durable State Store
    participant M as Model (LLM)

    H->>Env: Spin up container
    H->>State: Fetch last known State Artifact
    State-->>H: JSON State / Summary
    H->>Init: Execute Setup Scripts
    Init->>Env: Install Tools & Index Files
    H->>M: Inject Context (System Prompt + State Artifact + init.sh output)
    M->>Env: First Action (Tool Call)
```
**Sources:** [README.md:29-30](), [README.md:44-44](), [README.md:56-56]()

## Summary of General-Purpose Tools

| Tool/Project | Primary Role | Key Technology |
| :--- | :--- | :--- |
| **AgentKit** | Durable, event-driven agent orchestration. | TypeScript, Inngest [README.md:124-124]() |
| **Harbor** | Generalized evaluation and benchmarking harness. | Docker, Python [README.md:125-125]() |
| **Inngest** | Infrastructure for stateful, retriable workflows. | Go/TypeScript [README.md:35-35]() |
| **MCP** | Standardized protocol for tool-to-harness communication. | JSON-RPC [README.md:50-50]() |

**Sources:** [README.md:35-35](), [README.md:50-50](), [README.md:124-125]()

---

# Page: Contributing to the List

# Contributing to the List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The **Awesome Harness Engineering** repository is a curated collection of resources dedicated to the technical discipline of shaping environments for AI agents. This page provides a high-level overview of how to contribute new resources, the standards for inclusion, and the automated validation processes that maintain the list's integrity.

## Contribution Overview

To maintain the high technical quality of the list, every contribution must adhere to specific scope requirements and formatting rules. We prioritize primary sources that provide concrete guidance on context engineering, tool design, and agent evaluation over generic AI news or marketing materials.

The contribution process is governed by two main pillars:
1.  **Human Review**: Guided by the standards in `CONTRIBUTING.md` and enforced via the `pull_request_template.md`.
2.  **Automated Validation**: Powered by a GitHub Actions workflow that verifies link health and availability.

### High-Level Workflow

The following diagram illustrates the lifecycle of a contribution from the initial proposal to the automated CI checks.

**Contribution Lifecycle**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Contributor identifies resource"] --> B["Draft description with 'harness angle'"]
    end

    subgraph "Code Entity Space"
        B --> C["Modify README.md"]
        C --> D["Open PR using .github/pull_request_template.md"]
        D --> E["Trigger .github/workflows/link-check.yml"]
        E --> F{"lychee-action status"}
        F -- "Success" --> G["Maintainer Review"]
        F -- "Failure" --> H["Fix broken links"]
        H --> E
    end
```
Sources: [.github/workflows/link-check.yml:1-31](), [.github/pull_request_template.md:1-16](), [CONTRIBUTING.md:1-61]()

## Key Guidelines

### What Belongs in the List
The repository focuses on the "harness"—the infrastructure and constraints surrounding the model. Contributions should focus on:
*   **Context & State**: Management of working memory and KV-cache.
*   **Tooling**: Environment control, sandboxing, and MCP implementations.
*   **Reliability**: Evals, grading, and orchestration patterns like resumability.
*   **Local Specs**: Standards like `AGENTS.md` or workflow scaffolding.

For details on the quality bar and specific entry formats, see [Contribution Guidelines & Entry Format](#5.1).

### The Pull Request Process
Every Pull Request must satisfy a checklist defined in the repository's template to ensure consistency.

| Requirement | Description |
| :--- | :--- |
| **Relevance** | Must be directly related to harness engineering, not just broad AI. |
| **Uniqueness** | The resource must not already exist in the `README.md`. |
| **Placement** | Must be placed in the most specific applicable section. |
| **Format** | Must follow the `[Name](URL) - Description` markdown pattern. |

Sources: [CONTRIBUTING.md:5-19](), [CONTRIBUTING.md:29-35](), [.github/pull_request_template.md:5-12]()

## Automated Link Validation

To prevent "link rot" and ensure all resources remain reachable, the repository utilizes an automated CI pipeline.

**Link Check System Architecture**
```mermaid
graph LR
    subgraph "CI Environment"
        workflow[".github/workflows/link-check.yml"]
        lychee["lycheeverse/lychee-action@v2"]
    end

    subgraph "Target Files"
        readme["README.md"]
        contributing["CONTRIBUTING.md"]
    end

    workflow --> lychee
    lychee -- "scans" --> readme
    lychee -- "scans" --> contributing
    lychee -- "ignores" --> exclusions["OpenAI Docs (Regex)"]
```

The validation engine, `lychee`, is configured to run on every push to `main` and every Pull Request. It specifically targets `README.md` and `CONTRIBUTING.md` while excluding certain domains that may have aggressive rate-limiting or specific path structures.

For details on the CI configuration and handling failures, see [CI/CD: Automated Link Validation](#5.2).

Sources: [.github/workflows/link-check.yml:1-31]()

---

## Detailed Sub-Pages

### [Contribution Guidelines & Entry Format](#5.1)
Details the `CONTRIBUTING.md` rules: what belongs (harness-specific resources), what does not (generic AI news), the markdown entry format, placement logic, and the quality bar (primary sources, non-duplicative, reachable, specific).

### [CI/CD: Automated Link Validation](#5.2)
Documents the lychee-based GitHub Actions link-check workflow (`.github/workflows/link-check.yml`): triggers (push to main, PRs), excluded domains (OpenAI docs), target files (`README.md`, `CONTRIBUTING.md`), and how to handle failures.

---

# Page: Contribution Guidelines & Entry Format

# Contribution Guidelines & Entry Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page defines the technical standards and submission protocols for the `awesome-harness-engineering` repository. It outlines the scope of acceptable content, the required markdown structure for entries, and the quality control mechanisms enforced during the Pull Request (PR) process.

## Scope of Inclusion

The repository is strictly focused on **Harness Engineering**: the infrastructure, state management, and environmental constraints that surround an AI agent. 

### What Belongs
Submissions must directly address the design, evaluation, or operation of agent harnesses. Key areas include:
*   **State Management**: Context engineering, working-state persistence, and memory condensation [CONTRIBUTING.md:10-10]().
*   **Environment Control**: Tool design, tool-calling protocols, and sandboxing [CONTRIBUTING.md:11-11]().
*   **Validation**: Evals, grading frameworks, benchmarks, and observability traces [CONTRIBUTING.md:12-12]().
*   **Resiliency**: Orchestration patterns for long-running agents, including resumability and retry logic [CONTRIBUTING.md:13-13]().
*   **Developer Experience**: Repo-local instructions (e.g., `AGENTS.md`), specification-driven development, and workflow scaffolding [CONTRIBUTING.md:14-14]().
*   **Implementations**: Reference codebases that demonstrate inspectable harness design [CONTRIBUTING.md:15-15]().

### What Does Not Belong
To maintain a high signal-to-noise ratio, the following are generally excluded:
*   Generic AI news or model launch announcements [CONTRIBUTING.md:17-17]().
*   Broad agent-framework marketing pages without technical harness guidance [CONTRIBUTING.md:17-18]().
*   Duplicate resources already present in the list [CONTRIBUTING.md:25-25]().

### Data Flow: Contribution Pipeline
The following diagram illustrates the logical flow from a contributor identifying a resource to its inclusion in the `README.md`.

**Contribution Logic Flow**
```mermaid
graph TD
    "Start"["New Resource Discovery"] --> "ScopeCheck"{"Is it Harness Specific?"}
    "ScopeCheck" -- "No (Generic AI)" --> "Reject"["Discard"]
    "ScopeCheck" -- "Yes" --> "FormatCheck"{"Follows Entry Format?"}
    
    "FormatCheck" -- "No" --> "FixFormat"["Apply Markdown Template"]
    "FixFormat" --> "Placement"
    "FormatCheck" -- "Yes" --> "Placement"["Determine Section in README.md"]
    
    "Placement" --> "PR_Template"["Fill .github/pull_request_template.md"]
    "PR_Template" --> "CI_Check"["lychee Link Check (CI)"]
    "CI_Check" -- "Fail" --> "FixLink"["Update URL"]
    "CI_Check" -- "Pass" --> "Review"["Maintainer Review"]
    "Review" --> "Merge"["README.md Updated"]
```
Sources: [CONTRIBUTING.md:5-19](), [.github/pull_request_template.md:1-16]()

## Entry Format and Placement

All entries must adhere to a standardized markdown format to ensure readability and consistent parsing.

### Markdown Specification
The entry format is defined as a single-line list item:
```md
- [Name](URL) - Short description focused on why this matters for harness engineering.
```
[CONTRIBUTING.md:31-35]()

### Description Requirements
*   **Conciseness**: Descriptions must be practical and brief [CONTRIBUTING.md:37-37]().
*   **Harness Focus**: Descriptions should explain the "harness angle" (e.g., "enables KV-cache locality") rather than just summarizing the general topic [CONTRIBUTING.md:37-38]().

### Placement Logic
*   **Specificity**: Entries must be placed in the most specific applicable section [CONTRIBUTING.md:42-42]().
*   **Uniqueness**: A single resource should not be duplicated across multiple sections [CONTRIBUTING.md:45-45]().
*   **Section Creation**: New sections should only be created if a genuine gap exists, using short and broad titles [CONTRIBUTING.md:43-44]().

## Quality Bar & Validation

Before a PR is submitted, contributors are expected to verify the resource against the project's quality standards.

### Primary Source Preference
The repository prioritizes primary sources or original technical write-ups over secondary summaries [CONTRIBUTING.md:22-24]().

### Pre-Submission Checklist
The `.github/pull_request_template.md` defines a mandatory checklist for all contributors:
1.  **Relevance**: Confirm the resource is directly relevant to harness engineering [.github/pull_request_template.md:7-7]().
2.  **Reachability**: Ensure the link is functional and the content is still available [.github/pull_request_template.md:8-8](), [CONTRIBUTING.md:26-26]().
3.  **Originality**: Verify the resource is not already listed in `README.md` [.github/pull_request_template.md:9-9]().
4.  **Tone**: Ensure the description is technical and non-promotional [.github/pull_request_template.md:10-10](), [CONTRIBUTING.md:51-51]().

### PR Structure
*   **Focused Diffs**: PRs should be small and focused on specific additions [CONTRIBUTING.md:53-57]().
*   **Thematic Grouping**: If adding multiple links, the contributor must provide a note explaining the connecting theme and the rationale for the chosen section [CONTRIBUTING.md:59-60]().

### System Mapping: Submission to Code Entity
This diagram maps the natural language requirements of the contribution process to the specific files and sections that govern them.

**Contribution Requirement Mapping**
```mermaid
graph LR
    subgraph "Natural Language Requirements"
        "R1"["Must be Harness-Specific"]
        "R2"["Must be Link-Validated"]
        "R3"["Must be Non-Promotional"]
        "R4"["Must use Standard Format"]
    end

    subgraph "Code Entity Space"
        "C1"["CONTRIBUTING.md#Quality-bar"]
        "C2"["CONTRIBUTING.md#Entry-format"]
        "C3"["PR_TEMPLATE:Checklist"]
        "C4"["README.md"]
    end

    "R1" --> "C1"
    "R4" --> "C2"
    "R2" --> "C3"
    "R3" --> "C3"
    "C2" -- "Validates Format In" --> "C4"
    "C1" -- "Filters Content In" --> "C4"
```
Sources: [CONTRIBUTING.md:20-38](), [.github/pull_request_template.md:5-12]()

---

# Page: CI/CD: Automated Link Validation

# CI/CD: Automated Link Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/link-check.yml](.github/workflows/link-check.yml)

</details>



The `awesome-harness-engineering` repository utilizes automated CI/CD pipelines to ensure the integrity of the curated resource list. Given that the value of the repository depends on the accessibility of external research papers, tools, and benchmarks, a link-validation engine is integrated into the development workflow to prevent "link rot" and ensure all referenced materials are reachable.

## Workflow Overview

The validation logic is encapsulated in a GitHub Actions workflow defined in [.github/workflows/link-check.yml:1-31](). This workflow utilizes `lychee`, a fast, async link checker written in Rust, to parse Markdown files and verify the status codes of all embedded URLs.

### Triggers and Execution
The link checker is configured to run automatically under two primary conditions:
1.  **Pull Requests**: Every PR submitted to the repository triggers a check to ensure new entries do not contain broken links [.github/workflows/link-check.yml:7-7]().
2.  **Push to Main**: Any direct changes or merged PRs on the `main` branch trigger a validation pass to maintain the "green" state of the production branch [.github/workflows/link-check.yml:4-6]().

### Technical Implementation: Data Flow
The workflow operates by checking out the repository code and executing the `lycheeverse/lychee-action` [.github/workflows/link-check.yml:13-17]().

**Link Validation Data Flow**
```mermaid
graph TD
    subgraph "GitHub Actions Runner"
        A["Checkout Action (actions/checkout@v4)"] --> B["Lychee Action (lycheeverse/lychee-action@v2)"]
        B --> C{"Target Files"}
        C --> D["README.md"]
        C --> E["CONTRIBUTING.md"]
        
        B --> F["Link Parsing Engine"]
        F --> G{"Status Code Check"}
        G -- "200 OK" --> H["Pass"]
        G -- "4xx/5xx/Timeout" --> I["Fail Workflow"]
        
        B -.-> J["Exclusion Logic (Regex)"]
    end
    
    subgraph "External Web"
        G --> K["GitHub Repos"]
        G --> L["ArXiv Papers"]
        G --> M["Documentation Sites"]
    end
```
**Sources:** [.github/workflows/link-check.yml:1-31]()

---

## Configuration Details

The link checker is fine-tuned to balance strictness with practical constraints, such as rate-limiting or known-unstable documentation endpoints.

### Target Files
The workflow specifically targets the core documentation files where resources are listed:
*   `README.md`: The primary list of harness engineering resources [.github/workflows/link-check.yml:26-26]().
*   `CONTRIBUTING.md`: The guidelines for new contributors [.github/workflows/link-check.yml:27-27]().

### Excluded Domains and Patterns
Certain URLs are excluded from validation using regex patterns. This is typically done for domains that employ aggressive anti-bot measures or frequently return transient errors despite being valid. Specifically, several OpenAI documentation paths are excluded [.github/workflows/link-check.yml:22-25]():
*   `openai.com/index/harness-engineering/`
*   `platform.openai.com/docs/guides/agent-evals/`
*   `platform.openai.com/docs/guides/evaluation-best-practices/`
*   `platform.openai.com/docs/guides/trace-grading/`

### CLI Arguments
The `lychee` engine is invoked with specific flags to optimize CI performance:
*   `--no-progress`: Disables progress bars to keep CI logs clean [.github/workflows/link-check.yml:20-20]().
*   `--verbose`: Provides detailed output for debugging failed links [.github/workflows/link-check.yml:21-21]().
*   `fail: true`: Ensures the GitHub Action step fails if any broken links (excluding those in the exclusion list) are found [.github/workflows/link-check.yml:28-28]().

**Workflow Configuration Mapping**
| Feature | Code Entity / Argument | Purpose |
| :--- | :--- | :--- |
| **Engine** | `lycheeverse/lychee-action@v2` | Core validation logic [.github/workflows/link-check.yml:17-17]() |
| **Auth** | `GITHUB_TOKEN` | Used to avoid GitHub API rate limits [.github/workflows/link-check.yml:30-30]() |
| **Exclusions** | `--exclude` | Prevents false positives from specific domains [.github/workflows/link-check.yml:22-25]() |
| **Targets** | `README.md`, `CONTRIBUTING.md` | Files parsed for URLs [.github/workflows/link-check.yml:26-27]() |

**Sources:** [.github/workflows/link-check.yml:16-31]()

---

## Handling Failures

When the `Link Check` job fails, it blocks the Pull Request from being merged. This is a deliberate design choice to maintain the quality of the resource list.

### Debugging Steps
1.  **Inspect Logs**: Open the failed GitHub Action run. Because the `--verbose` flag is enabled [.github/workflows/link-check.yml:21-21](), the logs will explicitly list the URL that failed and the returned status code (e.g., `404 Not Found` or `503 Service Unavailable`).
2.  **Verify Manually**: Attempt to open the link in a browser. 
3.  **Remediation**:
    *   If the link is permanently moved, update the URL in the source file.
    *   If the link is dead, remove the entry or find an archived version (e.g., Wayback Machine).
    *   If the link is valid but blocked by the checker (e.g., due to a CAPTCHA), consider adding it to the `--exclude` list in [.github/workflows/link-check.yml:22-25]().

**CI Failure Logic**
```mermaid
flowchart TD
    A["lychee-action Executed"] --> B{"Broken Links Found?"}
    B -- "No" --> C["Job Success (Green Check)"]
    B -- "Yes" --> D{"URL in Exclude List?"}
    D -- "Yes" --> C
    D -- "No" --> E["Job Failure (Red X)"]
    E --> F["Block PR Merge"]
    F --> G["Developer Fixes Link"]
    G --> A
```
**Sources:** [.github/workflows/link-check.yml:16-28]()

---

# Page: Glossary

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