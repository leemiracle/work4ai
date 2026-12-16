<!-- source: DeepWiki mcp.deepwiki.com · repo walkinglabs/learn-harness-engineering · page 2 Harness Engineering Concepts · fetched 2026-11-13 -->

# Harness Engineering Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md](docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md)
- [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md](docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md)
- [docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md](docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md)

</details>



This page provides a high-level overview of the **Harness Engineering** methodology. Harness Engineering is the practice of building the infrastructure, instructions, and feedback loops surrounding an AI model to ensure reliable execution in complex software environments.

The core premise is that **model capability does not equal execution reliability** [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:6-10](). Even the most advanced models (e.g., GPT-4o, Claude 3.5 Sonnet) fail frequently in real-world repositories not because they lack "intelligence," but because they lack a "saddle"—the engineering harness that provides context, constraints, and verification [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:16-22]().

## Why Agents Fail: Root Causes

Understanding agent failure is the first step in engineering a solution. Failures are rarely random; they typically fall into predictable categories that can be diagnosed and fixed at the harness level.

| Failure Mode | Description |
| :--- | :--- |
| **Capability Gap** | The difference between a model's benchmark performance and its performance on messy, real-world tasks [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:42](). |
| **Harness-Induced Failure** | When a model is capable of the task but fails because the environment is broken, dependencies are missing, or instructions are vague [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:44](). |
| **Verification Gap** | The discrepancy between an agent's self-reported confidence ("I'm done!") and the actual correctness of the code [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:45](). |
| **Context Anxiety** | A phenomenon where agents rush to finish or skip steps as the context window fills up [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:34](). |

For a deep dive into these diagnostic frameworks, see **[Why Agents Fail: Root Causes](#2.1)**.

**Sources:**
- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:24-48]()
- [docs/zh/lectures/lecture-01-why-capable-agents-still-fail/index.md:24-48]()

## The Five-Subsystem Harness Architecture

A robust harness is more than just a prompt. It is a structured system composed of five functional subsystems that mirror a professional engineering environment.

### The Kitchen Analogy
A harness is like a professional kitchen. Having the best ingredients (the model) is useless without a stove, knives, recipes, and a way to taste the food before it leaves the kitchen [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:8-10]().

### System Overview Diagram
The following diagram bridges the conceptual subsystems to specific entities found within a harnessed codebase.

**Harness Subsystem Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (Intent)"
        Rules["Instruction Subsystem<br/>'The Recipe'"]
        State["State Subsystem<br/>'The Prep Station'"]
    end

    subgraph "Code Entity Space (Execution)"
        Agent["AI Agent<br/>(e.g. Claude Code / Cursor)"]
        
        subgraph "Filesystem & Runtime"
            AGENTS_MD["AGENTS.md / CLAUDE.md"]
            PROGRESS_MD["PROGRESS.md"]
            ENV_FILES[".nvmrc / pyproject.toml"]
        end

        subgraph "Tooling & Feedback"
            SHELL["Shell / Terminal"]
            TESTS["npm test / pytest"]
            LINT["eslint / ruff"]
        end
    end

    Rules -.-> AGENTS_MD
    State -.-> PROGRESS_MD
    AGENTS_MD --> Agent
    PROGRESS_MD <--> Agent
    Agent --> SHELL
    SHELL --> ENV_FILES
    SHELL --> TESTS
    TESTS --> Agent
    LINT --> Agent
```

### The Five Subsystems
1.  **Instruction Subsystem**: Provides the "Map" (e.g., `AGENTS.md`) containing tech stacks and architectural constraints [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:52]().
2.  **Tool Subsystem**: Grants the agent necessary access to the filesystem and shell [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:54]().
3.  **Environment Subsystem**: Ensures the runtime is self-describing and reproducible (e.g., `package.json`, `.python-version`) [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:56]().
4.  **State Subsystem**: Manages continuity across sessions using files like `PROGRESS.md` [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:58]().
5.  **Feedback Subsystem**: The highest-ROI component; provides machine-verifiable "Definitions of Done" via test and lint commands [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:60-67]().

For detailed implementation patterns for each subsystem, see **[The Five-Subsystem Harness Architecture](#2.2)**.

**Sources:**
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:38-71]()
- [docs/zh/lectures/lecture-02-what-a-harness-actually-is/index.md:38-71]()

## Verification, Testing, and Observability

Harness Engineering moves the focus from "writing prompts" to "building feedback loops." A key methodology is the **Diagnostic Loop**: executing a task, observing the specific layer where it failed, and patching the harness rather than the model [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:46]().

### The Verification Flow
Reliability is achieved by moving from "implicit trust" to "explicit verification."

**Verification Feedback Loop**
```mermaid
sequenceDiagram
    participant A as AI Agent
    participant H as Harness (AGENTS.md)
    participant E as Environment (Shell)
    participant V as Verification (Tests/Lint)

    A->>H: Read 'Definition of Done'
    A->>E: Execute Code Changes
    A->>V: Run 'npm test' (Verification Command)
    V-->>A: Failure (Stack Trace / Lint Error)
    Note over A: Diagnostic Loop: Identify failure layer
    A->>E: Fix Code / Update Environment
    A->>V: Re-run Verification
    V-->>A: Success (Exit Code 0)
    A->>H: Update PROGRESS.md
```

This approach utilizes a "dual-gate" model where the agent must pass automated checks (Verification) before a human evaluates the result (Validation).

For details on setting up observability and automated testing for agents, see **[Verification, Testing, and Observability](#2.3)**.

**Sources:**
- [docs/en/lectures/lecture-01-why-capable-agents-still-fail/index.md:57-71]()
- [docs/en/lectures/lecture-02-what-a-harness-actually-is/index.md:60-67]()

---

