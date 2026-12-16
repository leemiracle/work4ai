# Page: Overview: Harness Engineering Learning Archive

# Overview: Harness Engineering Learning Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



The **Harness Engineering Learning Archive** is a structured repository documenting the transition from traditional software engineering to an agent-first engineering paradigm. As proposed by OpenAI in 2026, **Harness Engineering** shifts the engineer's primary output from writing manual code to designing "harnesses"—constrained environments where AI agents can reliably execute intent through continuous feedback loops [README.md:13-17]().

This repository serves as both a theoretical knowledge base and a practical laboratory for implementing these concepts. It tracks a five-phase learning journey: conceptual breakdown, independent analysis, hands-on experimentation, feedback iteration, and final publication [README.md:120-127]().

### The Core Philosophy: Humans Steer, Agents Execute
In this paradigm, the relationship between human and machine is redefined:
*   **Traditional Engineering:** Humans write code $\rightarrow$ Machines run code [README.md:26]().
*   **Harness Engineering:** Humans design constraints $\rightarrow$ Agents write code $\rightarrow$ Machines run code [README.md:27-28]().

The engineer becomes a **Harness Designer**, responsible for the `AGENTS.md` entry points, architecture rules, custom linters, and the mechanical enforcement of system invariants [README.md:30]().

### System Architecture: From Concept to Code
The following diagram illustrates how the natural language concepts of Harness Engineering are mapped to specific file entities and directory structures within this repository.

**Harness Engineering Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        C1["Repo as System of Record"]
        C2["Map Not Manual"]
        C3["Mechanical Enforcement"]
        C4["Agent Readability"]
        C5["Throughput Merge"]
        C6["Entropy Management"]
    end

    subgraph "Code Entity Space (Repository Structure)"
        R["Root Directory"]
        A_MD["/AGENTS.md"]
        CON["/concepts/"]
        PRAC["/practice/"]
        THINK["/thinking/"]
        WORKS["/works/"]
        PROM["/prompts/"]
    end

    C1 --> R
    C2 --> A_MD
    C3 --> CON
    C4 --> PRAC
    C5 --> THINK
    C6 --> CON

    A_MD ---| "Defines Navigation" | R
    CON ---| "01-repo-as-source-of-truth.md" | C1
    CON ---| "00-overview.md" | C2
    CON ---| "02-mechanical-enforcement.md" | C3
    PRAC ---| "01-ralph-demo/" | C4
    THINK ---| "evaluation-elephant-in-the-room.md" | C6
```
Sources: [README.md:32-81](), [README.md:94-116](), [AGENTS.md:7-17]()

---

## Repository Structure and Navigation (#1.1)

The repository is organized to reflect the **Progressive Disclosure** principle. Instead of a single, monolithic instruction file, the system uses a hierarchical "Map Not Manual" approach [README.md:42-48]().

*   **Entry Point:** The root `AGENTS.md` serves as the primary navigation map for both humans and agents, defining the repository's purpose and layout [AGENTS.md:1-18]().
*   **Directory-Level Maps:** Each sub-directory (e.g., `concepts/`, `practice/`) contains its own `AGENTS.md` file, which provides localized context and writing conventions for that specific domain [README.md:118-119]().
*   **The Five Phases:** The archive is structured chronologically by learning maturity:
    1.  `concepts/`: Deconstruction of the 6 core OpenAI concepts plus Fowler’s cybernetic extensions [README.md:101-109]().
    2.  `thinking/`: Critical analysis and independent viewpoints on the limitations of current agent architectures [README.md:110]().
    3.  `practice/`: Hands-on validation, including the **Ralph Orchestrator** demo [README.md:111]().
    4.  `feedback/`: Documentation of failures, iterations, and lessons learned during practice [README.md:112]().
    5.  `works/`: High-value outputs, including 11 professional translations of seminal Harness Engineering literature [README.md:113](), [README.md:142-159]().

For details on how to navigate and contribute to this structure, see **[Repository Structure and Navigation](#1.1)**.

Sources: [README.md:94-116](), [README.md:120-127](), [AGENTS.md:19-31]()

---

## Getting Started: Key Concepts at a Glance (#1.2)

Harness Engineering is built upon six foundational pillars that ensure agents can operate with high throughput and reliability. Central to this is the formula: **Agent = Model + Harness** [README.md:108]().

| Concept | Technical Implication |
| :--- | :--- |
| **Repo as System of Record** | If a decision or spec isn't in a versioned file, it is invisible to the agent [README.md:35-39](). |
| **Map Not Manual** | Use small entry files (~100 lines) to guide agents; avoid context-crowding giant prompts [README.md:42-48](). |
| **Mechanical Enforcement** | Use custom linters and structural tests to provide immediate, actionable feedback to agents [README.md:50-56](). |
| **Agent Readability** | Select "boring" technologies with stable APIs and high training data representation [README.md:58-64](). |
| **Entropy Management** | Treat technical debt as a high-interest loan; use "garbage collection" agents to refactor bad patterns [README.md:74-80](). |
| **Humans Steer, Agents Execute** | Shift from manual coding to designing the "Harness" (Guides and Sensors) [README.md:13-17](). |

**The Cybernetic Harness Framework**
```mermaid
graph LR
    subgraph "The Harness (Environment)"
        G["Guides (Intent/Constraints)"]
        S["Sensors (Feedback/Tests)"]
    end

    subgraph "The Agent"
        M["Model (LLM/Reasoning)"]
        EX["Execution (Code Generation)"]
    end

    G --> M
    M --> EX
    EX --> S
    S -->| "Feedback Loop" | M
```
Sources: [README.md:32-81](), [README.md:180-189]()

For a deeper dive into these principles and the supporting data points (e.g., 3.5 PRs per engineer per day), see **[Getting Started: Key Concepts at a Glance](#1.2)**.

Sources: [README.md:23-31](), [README.md:82-92]()

---

# Page: Repository Structure and Navigation

# Repository Structure and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [concepts/AGENTS.md](concepts/AGENTS.md)
- [feedback/AGENTS.md](feedback/AGENTS.md)
- [practice/AGENTS.md](practice/AGENTS.md)
- [prompts/AGENTS.md](prompts/AGENTS.md)

</details>



This page outlines the organizational logic of the Harness Engineering Learning Archive. The repository is designed not merely as a collection of documents, but as a functional "Harness" itself, implementing the core principles of Agent-First development to guide both human learners and AI agents through a structured five-phase evolution.

## Directory Layout and Purpose

The repository is partitioned into seven primary directories, each representing a specific stage in the lifecycle of acquiring and applying Harness Engineering expertise. This structure ensures that every artifact—from a raw thought to a polished technical translation—has a deterministic location, fulfilling the "Repo as System of Record" principle [README.md:35-39]().

| Directory | Role | Description |
| :--- | :--- | :--- |
| `concepts/` | **Phase 1: Knowledge Acquisition** | Deconstruction of the six core OpenAI concepts and Fowler's cybernetic extensions [concepts/AGENTS.md:1-3](). |
| `thinking/` | **Phase 2: Critical Analysis** | Independent interpretation, questioning, and synthesis of theoretical frameworks [AGENTS.md:12-12](). |
| `practice/` | **Phase 3: Validation** | Hands-on experiments (e.g., Ralph Orchestrator) where agents execute code under human-designed constraints [practice/AGENTS.md:1-3](). |
| `feedback/` | **Phase 4: Iteration** | Post-mortem logs of failures, "context rot," and refinement of harness strategies [feedback/AGENTS.md:1-3](). |
| `works/` | **Phase 5: Publication** | High-fidelity translations and original technical papers resulting from the learning process [README.md:142-158](). |
| `prompts/` | **Tooling: Prompt Library** | A validated repository of scenario-specific instructions (init, review, refactor) [prompts/AGENTS.md:1-9](). |
| `references/` | **Source: External Index** | Deep summaries and cross-article mappings of 18+ foundational research papers [README.md:130-138](). |

**Sources:** [README.md:94-116](), [AGENTS.md:7-18](), [concepts/AGENTS.md:1-3]()

## Navigation via AGENTS.md (Progressive Disclosure)

A central architectural pattern in this repository is the use of `AGENTS.md` files. These serve as "Maps, Not Manuals" [README.md:42-48](). Rather than providing exhaustive documentation in a single location, the repository employs a recursive navigation strategy.

### Implementation of the AGENTS.md Pattern
1.  **Entry Point:** The root `AGENTS.md` provides a high-level map of the entire system for an AI agent [AGENTS.md:7-18]().
2.  **Sub-directory Context:** Every major directory contains its own `AGENTS.md` which defines:
    *   The specific purpose of that directory [concepts/AGENTS.md:1-3]().
    *   File naming conventions (e.g., `{index}-{slug}.md` for concepts) [concepts/AGENTS.md:7-8]().
    *   "Next Step" pointers to guide the agent/user to the next logical phase in the workflow [concepts/AGENTS.md:23-25](), [feedback/AGENTS.md:11-13]().
3.  **Constraint Enforcement:** These files act as the "Source of Truth" for how agents should interact with the folder's content, preventing context overflow by limiting the initial scope to ~100 lines [README.md:45-45]().

### Data Flow: Navigating the Learning Archive
The following diagram illustrates how a user or agent traverses the repository structure using the `AGENTS.md` entry points.

**Diagram: Repository Traversal Logic**
```mermaid
graph TD
    ROOT["root/AGENTS.md"] -->|Routes to| CON["concepts/AGENTS.md"]
    ROOT -->|Routes to| PRAC["practice/AGENTS.md"]
    ROOT -->|Routes to| WORK["works/AGENTS.md"]
    
    subgraph Phase1 [Phase 1: Concepts]
        CON --> C01["01-repo-as-source-of-truth.md"]
        CON --> C02["02-mechanical-enforcement.md"]
    end
    
    subgraph Phase3 [Phase 3: Practice]
        PRAC --> R_DEMO["practice/01-ralph-demo/"]
        R_DEMO --> R_CFG["ralph.yml"]
        R_DEMO --> R_PMT["PROMPT.md"]
    end
    
    C02 -.->|Informs Constraints| R_CFG
    R_DEMO -->|Generates Feedback| FEED["feedback/AGENTS.md"]
```
**Sources:** [AGENTS.md:27-31](), [README.md:118-119](), [practice/AGENTS.md:7-9]()

## The Five-Phase Learning Path

The repository is organized to facilitate a linear progression from abstract understanding to concrete technical output. This is codified in the `README.md` and tracked via the directory structure.

### 1. Concept Understanding (`concepts/`)
The foundation involves deconstructing the six core concepts: Repo as System of Record, Map Not Manual, Mechanical Enforcement, Agent Readability, Throughput Merging, and Entropy Management [README.md:32-80]().
*   **Key Files:** `00-overview.md` to `06-harness-definition.md` [concepts/AGENTS.md:13-21]().

### 2. Independent Thinking (`thinking/`)
Users move from passive reading to active critique. This phase focuses on "Why" and "What if," addressing tensions like behavioral verification and language-specific harnessability [README.md:110-110]().

### 3. Practical Experimentation (`practice/`)
Execution of the "Ralph Wiggum Loop" (Planner → Builder → Critic → Finalizer). In this phase, humans "Steer" by defining the harness (constraints and prompts), while agents "Execute" the code generation [README.md:171-178]().
*   **Key Entity:** `ralph-orchestrator` for event-driven agent coordination [README.md:176-176]().

### 4. Feedback and Iteration (`feedback/`)
Capturing the "delta" between expected and actual agent behavior. This phase focuses on fixing "context rot" and refining the `AGENTS.md` maps based on real-world failures [feedback/AGENTS.md:7-9]().

### 5. Published Works (`works/`)
The final stage where insights are synthesized into permanent assets, such as the 11 core technical translations provided in this repository [README.md:142-158]().

**Diagram: Natural Language Intent to Code Entity Mapping**
This diagram bridges the conceptual "Harness" (Natural Language Space) to the actual file entities (Code Space) used to manage agents.

```mermaid
graph LR
    subgraph NL_Space [Natural Language Space (Intent)]
        DIRECTION["Human Direction (Steering)"]
        CONSTRAINT["Architectural Constraints"]
        FEEDBACK["Evaluation Signals"]
    end

    subgraph Code_Entity_Space [Code Entity Space (Implementation)]
        DIRECTION -->|Implemented by| P_MD["PROMPT.md"]
        DIRECTION -->|Navigated by| A_MD["AGENTS.md"]
        CONSTRAINT -->|Enforced by| LINT["Custom Linters / pytest"]
        CONSTRAINT -->|Defined in| R_YML["ralph.yml"]
        FEEDBACK -->|Stored in| S_MD["scratchpad.md"]
        FEEDBACK -->|Logged in| F_DIR["feedback/*.md"]
    end

    A_MD -->|Points Agent to| P_MD
    R_YML -->|Configures| LINT
```
**Sources:** [README.md:27-30](), [README.md:180-188](), [practice/AGENTS.md:7-9](), [feedback/AGENTS.md:7-8]()

## Summary of Key Conventions
*   **Atomic Concepts:** One file per concept, numbered for sequential reading [concepts/AGENTS.md:7-8]().
*   **Validated Prompts Only:** The `prompts/` directory rejects unverified snippets; every entry must include an effectiveness rating and improvement log [prompts/AGENTS.md:8-9]().
*   **Mechanical Over Manual:** Documentation is secondary to mechanical enforcement (linters/tests) which are referenced in the `concepts/02-mechanical-enforcement.md` [README.md:51-55]().

**Sources:** [concepts/AGENTS.md:7-9](), [prompts/AGENTS.md:5-9](), [README.md:114-115]()

---

# Page: Getting Started: Key Concepts at a Glance

# Getting Started: Key Concepts at a Glance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [concepts/00-overview.md](concepts/00-overview.md)
- [concepts/06-harness-definition.md](concepts/06-harness-definition.md)

</details>



This page provides a technical summary of the six foundational pillars of Harness Engineering as defined by OpenAI and extended through cybernetic frameworks. Harness Engineering shifts the role of the engineer from a code author to a designer of constraints, feedback loops, and environments.

## The Core Formula: Agent = Model + Harness

In this paradigm, a Large Language Model (LLM) is not an agent by itself; it is a stateless inference engine. An agent emerges only when a model is integrated into a **Harness** [concepts/06-harness-definition.md:7-11]().

| Component | Technical Role |
| :--- | :--- |
| **Model** | Probabilistic next-token prediction; provides reasoning and semantic understanding. |
| **Harness** | The deterministic "scaffolding" including state management, tools (MCP), sandboxes, and constraints. |

**Source:** [concepts/06-harness-definition.md:7-11]()

---

## The Six Core Concepts

### 1. Repo as System of Record
For an agent, the repository is the entire universe. Knowledge stored in Slack threads, Google Docs, or human memory is invisible to the agent and therefore non-existent for the purpose of code generation [concepts/00-overview.md:12-17](). Every architectural decision, specification, and plan must be committed as a versioned artifact [README.md:35-40]().

### 2. Map Not Manual (Progressive Disclosure)
Instead of providing massive, monolithic instruction files that exhaust context windows, the harness uses a hierarchical "Map" pattern [concepts/00-overview.md:18-23]().
*   **AGENTS.md**: A high-level entry point (ideally ~100 lines) that directs the agent to deeper, domain-specific documentation [README.md:43-48]().
*   **Avoidance of Context Rot**: Large manuals are hard to maintain and often lead to reasoning failures. Small, linked files allow agents to load only relevant context [concepts/06-harness-definition.md:33]().

### 3. Mechanical Enforcement
Documentation "rots" because it is not executable. Harness Engineering replaces passive documentation with active **Sensors** [concepts/00-overview.md:24-29]().
*   **Custom Linters**: Used to enforce structural invariants (e.g., dependency flow) [concepts/00-overview.md:54-56]().
*   **Self-Correction**: Lint error messages should include fix instructions, enabling the agent to enter a "Fix-it Loop" without human intervention [README.md:51-56]().

### 4. Agent Readability
System design should prioritize the agent's ability to reason over human aesthetic preferences [concepts/00-overview.md:30-35]().
*   **"Boring" Technology**: Prefer stable APIs with high training data density [README.md:59-64]().
*   **Isolated Runtimes**: Applications must be launchable per `git worktree` so agents can run parallel validation instances [concepts/00-overview.md:34]().

### 5. Entropy Management (Garbage Collection)
Agents tend to replicate existing patterns, including technical debt. If a "bad" pattern exists in the repo, the agent will treat it as a valid template [concepts/00-overview.md:36-41]().
*   **Golden Rules**: Hardcoded standards that "Garbage Collection Agents" use to scan the repo and issue refactoring PRs [README.md:75-80]().
*   **Technical Debt as High-Interest Loans**: Small, continuous repayments via automated agents prevent system collapse [concepts/00-overview.md:40]().

### 6. Humans Steer, Agents Execute
The engineer's role transitions from "Pilot" to "Harness Designer" [concepts/00-overview.md:42-47]().
*   **Backpressure over Prescription**: Instead of telling the agent *how* to write code, the engineer sets up gates (tests, types, linters) that reject "bad" output [concepts/06-harness-definition.md:35]().
*   **High Throughput**: In a harness-driven system, a 3-person team can manage 1,500+ PRs and 1M lines of code in 5 months [README.md:84-92]().

**Sources:** [README.md:32-80](), [concepts/00-overview.md:10-47](), [concepts/06-harness-definition.md:30-35]()

---

## Technical Implementation: The Guides × Sensors Framework

The harness functions as a cybernetic control system, categorized into a 2x2 matrix based on whether a component is **Computational** (deterministic/CPU) or **Inferential** (probabilistic/LLM) [concepts/06-harness-definition.md:58-62]().

### Control Matrix

| | Computational (Deterministic) | Inferential (Probabilistic) |
| :--- | :--- | :--- |
| **Guides (Feed-forward)** | `bootstrap` scripts, LSP, `OpenRewrite` [concepts/06-harness-definition.md:66]() | `AGENTS.md`, `architecture.md`, Skills [concepts/06-harness-definition.md:66]() |
| **Sensors (Feedback)** | `pytest`, `ArchUnit`, Type Checkers [concepts/06-harness-definition.md:67]() | LLM-as-Judge, AI Code Review [concepts/06-harness-definition.md:67]() |

### Data Flow: The Ralph Wiggum Loop
The "Ralph" pattern is the practical execution of these concepts, where an agent operates in a loop until the harness sensors report success [README.md:171-177]().

**Agent Execution Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PROMPT.md (Human Intent)"] --> B["AGENTS.md (Map/Guide)"]
    end

    subgraph "Code Entity Space"
        B --> C["Ralph Orchestrator (Orchestration Logic)"]
        C --> D["Model (Claude/Codex)"]
        D --> E["Worktree (Filesystem Sandbox)"]
        E --> F{"Sensors (Mechanical Enforcement)"}
        F -- "Fail (Lint/Test Error)" --> D
        F -- "Pass" --> G["PR/Commit"]
    end

    subgraph "Harness Components"
        F1["custom_linter.py"] -.-> F
        F2["ArchUnit/pytest"] -.-> F
    end
```
**Sources:** [concepts/06-harness-definition.md:58-74](), [README.md:171-189]()

---

## Architectural Hierarchy

Harness Engineering enforces a strict dependency flow to maintain "Harnessability"—the ease with which an agent can navigate and modify the system [concepts/06-harness-definition.md:84-91]().

### Layered Constraints
The codebase is organized into layers where dependencies only flow forward, enforced by mechanical sensors [concepts/00-overview.md:48-56]().

| Layer | Code Entities | Enforcement Mechanism |
| :--- | :--- | :--- |
| **Types** | `models.ts`, `schema.sql` | Compiler / Type Checker |
| **Config** | `ralph.yml`, `settings.json` | Schema Validation |
| **Repo** | `repository/`, `db/` | `ArchUnit` / Structural Tests |
| **Service** | `logic/`, `services/` | Integration Tests |
| **Runtime** | `main.py`, `app.go` | Health Checks / E2E Tests |

### System Components Bridge
This diagram bridges the conceptual "Harness" to the actual file-system artifacts and code entities used in the repository.

```mermaid
graph LR
    subgraph "Harness Concept"
        H1["Repo as System of Record"]
        H2["Map Not Manual"]
        H3["Mechanical Enforcement"]
    end

    subgraph "Code Implementation"
        H1 --- C1["/concepts/*.md, /works/*.md"]
        H2 --- C2["AGENTS.md (Root & Sub-dirs)"]
        H3 --- C3["ralph.yml (Backpressure Config)"]
        H3 --- C4["pytest / custom linters"]
    end

    subgraph "Agent Runtime"
        C2 --> R1["Context Injection"]
        C3 --> R2["Loop Termination"]
        C4 --> R3["Self-Correction Input"]
    end
```

**Sources:** [concepts/00-overview.md:48-56](), [concepts/06-harness-definition.md:26-36](), [README.md:94-118]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concepts/00-overview.md](concepts/00-overview.md)
- [concepts/06-harness-definition.md](concepts/06-harness-definition.md)
- [concepts/AGENTS.md](concepts/AGENTS.md)

</details>



This page provides a high-level overview of the six foundational pillars of Harness Engineering. These concepts shift the role of the engineer from a "writer of code" to a "designer of environments" where AI agents can operate with high autonomy and reliability.

The central thesis of this methodology is defined by the equation:
**Agent = Model + Harness** [concepts/06-harness-definition.md:7-9]().

While the **Model** provides reasoning capabilities, the **Harness** consists of all code, configurations, and execution logic—such as sandboxes, tools, and feedback loops—that constrain and enable the agent [concepts/06-harness-definition.md:9-11]().

## 1. Repo as System of Record
For an agent to act on information, that information must exist within the repository. Knowledge stored in Slack threads, Google Docs, or human memory is invisible to the agent and therefore non-existent for the purpose of automated engineering [concepts/00-overview.md:14-16](). All decisions, specifications, and plans must be versioned artifacts [concepts/00-overview.md:17-17]().

## 2. Map, Not Manual
Agents struggle with "instruction bloat." Instead of giant, monolithic instruction files that consume context and become unmaintainable, Harness Engineering uses a **Progressive Disclosure** pattern [concepts/00-overview.md:20-22]().

The primary entry point is an `AGENTS.md` file (typically limited to ~100 lines), which acts as a directory or "map" pointing to deeper, more specific documentation and sub-agents [concepts/00-overview.md:20-21]().

For details on these first two pillars, see [Repo as System of Record and Map-Not-Manual](#2.1).

## 3. Mechanical Enforcement & Entropy Management
Human-written documentation "rots," but mechanical constraints do not. This concept focuses on using **Custom Linters** and **Structural Tests** as the guardians of system invariants [concepts/00-overview.md:26-27]().

*   **Self-Correction:** Error messages from these linters should include fix instructions, allowing agents to enter a self-correction loop [concepts/00-overview.md:28-28]().
*   **Garbage Collection:** Automated agents are used to scan the codebase for deviations from "Golden Rules," treating technical debt as a high-interest loan that must be continuously repaid [concepts/00-overview.md:38-40]().

For details, see [Mechanical Enforcement and Entropy Management](#2.2).

## 4. Agent Readability & Throughput
The codebase must be optimized for machine consumption. This involves selecting "boring" technologies with stable APIs and high training-set density [concepts/00-overview.md:32-32]().

*   **Isolation:** Applications should support per-git-worktree launches, allowing agents to run isolated instances for validation [concepts/00-overview.md:34-34]().
*   **Throughput:** The goal is a high-volume PR lifecycle where humans focus on steering and intent, while agents handle the execution [concepts/00-overview.md:46-46]().

For details, see [Agent Readability, Throughput, and the Human Role](#2.3).

## 5. The Harness Framework: Guides and Sensors
A robust harness functions as a cybernetic control system, categorized into a 2x2 matrix of **Guides** (feed-forward) and **Sensors** (feedback) [concepts/06-harness-definition.md:60-62]().

### Harness Control Matrix
| | Computational (Deterministic) | Inferential (Probabilistic) |
|---|---|---|
| **Guides (Feed-forward)** | Bootstrap scripts, LSP, OpenRewrite | `AGENTS.md`, `architecture.md` |
| **Sensors (Feedback)** | Linters, Type checks, `ArchUnit` | AI Code Review, LLM-as-judge |

[concepts/06-harness-definition.md:64-67]()

For a detailed breakdown of the components and the three regulation dimensions (Maintainability, Architecture Fitness, and Behavior), see [The Harness Definition: Agent = Model + Harness](#2.4).

## System Mapping: From Concept to Code
The following diagram illustrates how high-level Harness Engineering concepts map to specific file patterns and architectural layers within the repository.

### Conceptual to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        [C1_Repo_Record] --> [C2_Map_Not_Manual]
        [C3_Mechanical_Enforcement]
        [C5_Entropy_Mgmt]
    end

    subgraph "Code Entity Space (Implementation)"
        [C1_Repo_Record] -.-> [VERSIONED_DOCS]
        [C2_Map_Not_Manual] -.-> AGENTS.md["AGENTS.md (Entry Point)"]
        [C2_Map_Not_Manual] -.-> CLAUDE.md["CLAUDE.md (Context)"]
        
        [C3_Mechanical_Enforcement] -.-> LINTERS["Custom Linters / ArchUnit"]
        [C3_Mechanical_Enforcement] -.-> BACKPRESSURE["Back-pressure Hooks"]
        
        [C5_Entropy_Mgmt] -.-> GC_AGENTS["Garbage Collection Agents"]
        [C5_Entropy_Mgmt] -.-> GOLDEN_RULES["Golden Rules Config"]
    end

    AGENTS.md --> |"Links to"| LINTERS
    BACKPRESSURE --> |"Triggers"| GC_AGENTS
```
Sources: [concepts/00-overview.md:12-47](), [concepts/06-harness-definition.md:17-47]()

### The Harness Component Model
This diagram shows the relationship between the Model and the various Harness components as defined in the LangChain and HumanLayer frameworks.

```mermaid
graph LR
    subgraph "Agent_System"
        [Model_Reasoning_Core]
        
        subgraph "Harness_Infrastructure"
            [System_Prompts] --- AGENTS_MD["AGENTS.md"]
            [Tools_MCP] --- SANDBOX["Sandbox / FileSystem"]
            [Hooks_Middleware] --- LINT_CHECK["Lint / Type Check"]
            [Back_Pressure] --- TEST_SUITE["Pytest / Unit Tests"]
        end
    end

    [Model_Reasoning_Core] <--> [Harness_Infrastructure]
    [Harness_Infrastructure] --> |"Self-Correction"| [Model_Reasoning_Core]
```
Sources: [concepts/06-harness-definition.md:7-35]()

---
**Child Pages:**
*   [Repo as System of Record and Map-Not-Manual](#2.1)
*   [Mechanical Enforcement and Entropy Management](#2.2)
*   [Agent Readability, Throughput, and the Human Role](#2.3)
*   [The Harness Definition: Agent = Model + Harness](#2.4)

---

# Page: Repo as System of Record and Map-Not-Manual

# Repo as System of Record and Map-Not-Manual

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [concepts/00-overview.md](concepts/00-overview.md)
- [concepts/01-repo-as-source-of-truth.md](concepts/01-repo-as-source-of-truth.md)

</details>



This page provides a technical deep dive into the first two foundational concepts of Harness Engineering: **Repo as System of Record** and **Map-Not-Manual**. These principles shift the repository from a mere code storage bin into a machine-readable environment where every decision, constraint, and navigation path is versioned and discoverable by autonomous agents.

## 1. Repo as System of Record

The core axiom of Harness Engineering is: **If it is not in the repository, it does not exist for the agent** [concepts/01-repo-as-source-of-truth.md:5-5](). While humans can rely on "tribal knowledge," Slack threads, or Google Docs, agents are bounded by the context provided within the version control system (VCS).

### The Visibility Gap
Traditional engineering allows for significant "dark matter"—knowledge that exists outside the codebase. In an agent-first workflow, this creates a failure state where the agent hallucinates or violates unwritten rules [concepts/01-repo-as-source-of-truth.md:9-16]().

| Knowledge Location | Human Visibility | Agent Visibility |
| :--- | :--- | :--- |
| Slack / Teams | ✅ High | ❌ Zero |
| Google Docs | ✅ High | ❌ Zero |
| Developer's Mind | ✅ High | ❌ Zero |
| **VCS Markdown** | ✅ High | ✅ High |
| **Lint Rules** | ✅ Indirect | ✅ Forced |

### Implementation: Execution Plans as First-Class Artifacts
In this model, "Execution Plans" (the intent of what to build) are not ephemeral chat messages. They are committed to the repo as versioned files [concepts/01-repo-as-source-of-truth.md:42-42](). This allows agents to track progress across multiple sessions and provides a "Decision Log" that persists in the git history [concepts/01-repo-as-source-of-truth.md:25-27]().

**Sources:** [concepts/01-repo-as-source-of-truth.md:1-43](), [concepts/00-overview.md:12-17]()

---

## 2. Map-Not-Manual: Progressive Disclosure

To prevent context window saturation, Harness Engineering rejects the "Giant Instruction File" (the "Manual"). Instead, it uses a **Map**—a hierarchy of small, high-density entry points that guide the agent to deeper documentation only when needed [concepts/00-overview.md:18-22]().

### The AGENTS.md Pattern
The primary entry point is `AGENTS.md`. This file is strictly limited to ~100 lines [concepts/00-overview.md:20-20](). Its role is to provide a high-level "you are here" map and pointers to specialized sub-documents.

### Data Flow: From Entry Point to Code Entity
The following diagram illustrates how an agent traverses the repository structure to find the necessary context for a task.

**Diagram: Progressive Disclosure Path**
```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        A["AGENTS.md (Entry Point)"] --> B["ARCHITECTURE.md (System Map)"]
        A --> C["docs/design-docs/ (Decisions)"]
        A --> D["docs/exec-plans/ (Current Tasks)"]
    end

    subgraph "Code Entity Space (Implementation)"
        B --> E["/src/domain/types.ts"]
        B --> F["/src/infrastructure/repo.ts"]
        C --> G["Custom Linter Rules (Constraints)"]
        D --> H["Feature Branch / PR"]
    end

    subgraph "Feedback Loop"
        H --> I["CI/CD Sensors"]
        I --> G
    end
```
**Sources:** [concepts/01-repo-as-source-of-truth.md:20-35](), [concepts/00-overview.md:50-56]()

---

## 3. The Directory Hierarchy

The repository structure is designed to support "Doc-Gardening" agents—specialized bots that scan for outdated documentation and issue PRs to keep the "System of Record" accurate [concepts/01-repo-as-source-of-truth.md:41-41]().

### Standardized Structure
The following structure is utilized to ensure agents can predictably locate context:

*   `AGENTS.md`: The ~100 line directory of the repo [concepts/01-repo-as-source-of-truth.md:21-21]().
*   `ARCHITECTURE.md`: Top-level map of domains and package layering [concepts/01-repo-as-source-of-truth.md:22-22]().
*   `docs/exec-plans/`: Contains `active/` and `completed/` subdirectories to manage work-in-progress state [concepts/01-repo-as-source-of-truth.md:25-27]().
*   `docs/generated/`: Machine-readable artifacts like DB schemas, ensuring the agent has the latest "truth" of the runtime [concepts/01-repo-as-source-of-truth.md:30-30]().

### System Component Mapping
This diagram bridges the conceptual "Rules" to the "Mechanical Enforcement" entities within the code.

**Diagram: Constraint Mapping to Code Entities**
```mermaid
graph LR
    subgraph "Policy (Markdown)"
        P1["QUALITY_SCORE.md"]
        P2["RELIABILITY.md"]
    end

    subgraph "Enforcement (Code)"
        E1["custom-linter/rules/*.js"]
        E2["tests/structural/*.test.ts"]
    end

    subgraph "Execution (Runtime)"
        R1["Agent Workflow"]
    end

    P1 -.-> E1
    P2 -.-> E2
    E1 --> R1
    E2 --> R1
    R1 -- "Auto-Fix" --> E1
```
**Sources:** [concepts/01-repo-as-source-of-truth.md:31-34](), [concepts/00-overview.md:24-28]()

---

## 4. Dangers of Giant Instruction Files

Harness Engineering explicitly warns against "Manuals" (large, monolithic prompt/instruction files) for three technical reasons [concepts/00-overview.md:22-22]():

1.  **Context Crowding**: Large files consume the agent's limited context window, leaving less room for the actual code and reasoning [concepts/00-overview.md:22-22]().
2.  **Maintenance Rot**: Human engineers cannot easily keep 1,000-line instruction files in sync with a rapidly evolving codebase [concepts/00-overview.md:22-22]().
3.  **Mechanical Verification Failure**: It is nearly impossible to write a linter or test that validates if a 5,000-word natural language "Manual" is still factually correct [concepts/00-overview.md:22-22]().

Instead, the **Map** approach uses small files that can be individually linted and cross-linked, ensuring that the "System of Record" remains verifiable [concepts/01-repo-as-source-of-truth.md:40-40]().

**Sources:** [concepts/00-overview.md:18-23](), [concepts/01-repo-as-source-of-truth.md:37-43]()

---

# Page: Mechanical Enforcement and Entropy Management

# Mechanical Enforcement and Entropy Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concepts/00-overview.md](concepts/00-overview.md)
- [concepts/02-mechanical-enforcement.md](concepts/02-mechanical-enforcement.md)
- [concepts/03-entropy-and-garbage-collection.md](concepts/03-entropy-and-garbage-collection.md)

</details>



This page details the mechanisms used to maintain system integrity and combat technical decay in an agent-driven development environment. It focuses on the transition from manual oversight to automated, mechanical guardians that ensure AI agents remain within architectural boundaries while providing them with the necessary feedback loops for self-correction.

## 1. Mechanical Enforcement: Invariant Guardians

In Harness Engineering, documentation is recognized as a "rotting" asset, whereas code-based rules are persistent and executable [concepts/02-mechanical-enforcement.md:7-8](). Mechanical enforcement shifts the burden of consistency from human memory to the CI pipeline.

### Architectural Constraints (Structural Tests)
The system enforces a strict hierarchical layering for every business domain to prevent circular dependencies and "spaghetti" architecture. The defined flow of dependencies is:
`Types → Config → Repo → Service → Runtime → UI` [concepts/00-overview.md:51-52](), [concepts/02-mechanical-enforcement.md:12]().

Key enforcement rules include:
*   **Unidirectional Flow:** Dependencies can only move forward in the sequence [concepts/02-mechanical-enforcement.md:13]().
*   **Provider Injection:** Cross-cutting concerns (authentication, telemetry, feature flags) must be injected via Providers rather than direct imports [concepts/02-mechanical-enforcement.md:14]().
*   **Hard Gating:** Any violation of these structural rules results in an immediate CI block, preventing the merge of the offending PR [concepts/02-mechanical-enforcement.md:15]().

### Taste Invariants (Custom Linters)
While structural tests handle architecture, custom linters enforce "taste"—the subjective quality standards of the engineering team [concepts/02-mechanical-enforcement.md:17]().
*   **Structured Logging:** Prohibition of raw `console.log` in favor of typed, structured telemetry [concepts/02-mechanical-enforcement.md:18]().
*   **Naming Conventions:** Strict enforcement of schema and type naming patterns [concepts/02-mechanical-enforcement.md:19]().
*   **Complexity Management:** Hard limits on file size (e.g., 500 lines) to force modularization [concepts/02-mechanical-enforcement.md:20]().

**Sources:** [concepts/00-overview.md:50-56](), [concepts/02-mechanical-enforcement.md:1-22]()

---

## 2. Agent Self-Correction via Error Messages

A critical innovation in Harness Engineering is the transformation of error messages from passive reports into active instructions. Because agents read the output of the harness, the error message serves as a prompt for the next iteration.

### The Fix Instruction Pattern
Instead of a generic "File too large" error, the harness provides a specific path to resolution [concepts/02-mechanical-enforcement.md:23-33]().

**Diagram: Feedback Loop for Agent Self-Correction**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Agent/Codex"] -- "Writes Code" --> B["Source File"]
        B -- "Triggers" --> C["Custom Linter/CI"]
        C -- "Validates Invariants" --> D{"Violation?"}
    end

    subgraph "Natural Language Space"
        D -- "Yes: Error + Fix Instruction" --> E["Instruction: 'Split into domain-specific modules'"]
        E -- "Context Injection" --> A
    end

    D -- "No" --> F["Green Build / Merge"]
```
**Sources:** [concepts/02-mechanical-enforcement.md:23-35]()

---

## 3. Entropy Management and Garbage Collection

AI agents are "pattern replicators." If a repository contains "bad" patterns (e.g., inconsistent error handling, duplicated helpers), the agent will proliferate them across the codebase [concepts/03-entropy-and-garbage-collection.md:5-11](). Entropy management is the process of actively pruning these deviations.

### The "Golden Rules"
To prevent "YOLO-style" (guesswork) coding, the repository encodes subjective preferences into "Golden Rules" [concepts/03-entropy-and-garbage-collection.md:19-21]():
1.  **Centralized Utilities:** Shared packages are always preferred over ad-hoc local helpers [concepts/03-entropy-and-garbage-collection.md:23]().
2.  **Boundary Validation:** Data must be validated at boundaries using typed SDKs rather than blind probing [concepts/03-entropy-and-garbage-collection.md:24]().
3.  **Owned Subsets:** Prefer custom implementations of critical upstream logic to ensure 100% test coverage and predictable behavior [concepts/03-entropy-and-garbage-collection.md:25]().

### Automated Garbage Collection (GC)
Manual "cleanup Fridays" are discarded in favor of automated agents that treat technical debt as a high-interest loan [concepts/03-entropy-and-garbage-collection.md:15-17](), [concepts/03-entropy-and-garbage-collection.md:39-42]().

**Data Flow: Automated Refactoring**
1.  **Scan:** Background tasks (e.g., Codex-driven cron jobs) scan the repo for deviations from Golden Rules [concepts/03-entropy-and-garbage-collection.md:30-31]().
2.  **Score:** The agent updates quality scores for modules based on linter and structural test output [concepts/03-entropy-and-garbage-collection.md:32]().
3.  **Refactor:** The agent automatically generates refactoring PRs to align code with the latest standards [concepts/03-entropy-and-garbage-collection.md:33]().
4.  **Merge:** Human reviewers approve these "small-installment" repayments of technical debt, often in under a minute [concepts/03-entropy-and-garbage-collection.md:34]().

**Sources:** [concepts/03-entropy-and-garbage-collection.md:1-42]()

---

## 4. Implementation Summary

The following table summarizes the transition from human-centric to harness-centric enforcement.

| Aspect | Manual Approach (Manual) | Harness Engineering (Mechanical) |
| :--- | :--- | :--- |
| **Policy** | Wiki/Docs | `Custom Linter` + `Structural Tests` |
| **Review** | Human PR Comments | `Fix: <instruction>` in CI Output |
| **Refactoring** | Large-scale Rewrites | Continuous Automated GC PRs |
| **Debt** | "When we have time" | High-interest loan (daily repayment) |
| **Standards** | Tribal Knowledge | "Golden Rules" encoded in Repo |

**Diagram: Propagation of Engineering Taste**
This diagram shows how human intuition is converted into mechanical enforcement that governs the `Source File` entities.

```mermaid
graph LR
    H["Human Engineer"] -- "Reviews Code" --> R["PR Comments"]
    R -- "Generalizes" --> D["docs/ARCHITECTURE.md"]
    D -- "Encodes" --> L["Custom Linter Rules"]
    L -- "Mechanical Guard" --> S["Source Code Entities"]
    S -- "Agent Reads Patterns" --> A["Agent Output"]
    A -- "Checked By" --> L
```

**Sources:** [concepts/00-overview.md:40-46](), [concepts/02-mechanical-enforcement.md:37-45](), [concepts/03-entropy-and-garbage-collection.md:46-52]()

---

# Page: Agent Readability, Throughput, and the Human Role

# Agent Readability, Throughput, and the Human Role

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [concepts/00-overview.md](concepts/00-overview.md)
- [concepts/04-agent-readability.md](concepts/04-agent-readability.md)
- [concepts/05-throughput-changes-merge.md](concepts/05-throughput-changes-merge.md)

</details>



This page covers the transition from traditional human-centric development to an agent-first engineering paradigm. It details the technical implementation of **Agent Readability** (optimizing for model reasoning), high-velocity **Throughput** (redefining the PR lifecycle), and the evolving **Human Role** (from pilot to harness designer). These concepts form the operational backbone of Harness Engineering, enabling small teams to manage million-line codebases with minimal manual intervention.

## 1. Agent Readability: Optimizing for Reasoning

Agent Readability shifts the optimization target from "human-readable" to "agent-reasoning-friendly." If a component, constraint, or state is not accessible within the agent's context window, it effectively does not exist [concepts/04-agent-readability.md:1-5]().

### 1.1 Selecting "Boring" Stable Technologies
To maximize reliability, Harness Engineering favors "boring" technologies—those with stable APIs and extensive representation in model training sets [concepts/04-agent-readability.md:9-12]().
*   **Predictability:** Models reason more accurately about libraries with established patterns.
*   **Subsetting:** In cases where upstream dependencies are opaque or complex, it is often more cost-effective to re-implement a minimal, 100% test-covered subset that fits the internal observability stack [concepts/04-agent-readability.md:14-21]().

### 1.2 Infrastructure as Agent Interface
For an agent to verify its work, the application must be "operable" by the agent. This requires:
*   **Per-Git-Worktree Launch:** The ability to spin up isolated application instances for every branch/worktree, allowing agents to run functional tests in parallel [concepts/04-agent-readability.md:25]().
*   **Local Observability:** Exposing LogQL and PromQL endpoints to the agent so it can query logs and metrics to verify performance requirements (e.g., "ensure startup completes within 800ms") [concepts/04-agent-readability.md:27-32]().

### 1.3 Context Rot Prevention
As context windows fill, model performance enters the "dumb zone" [concepts/04-agent-readability.md:35-37](). The harness manages this via:
*   **Compaction:** Summarizing or offloading older context [concepts/04-agent-readability.md:38]().
*   **Progressive Disclosure:** Using `AGENTS.md` files (limited to ~60-100 lines) as entry points that point to deeper documentation only when needed [concepts/00-overview.md:18-22](); [concepts/04-agent-readability.md:42-44]().

**Sources:** [concepts/04-agent-readability.md:1-50](), [concepts/00-overview.md:18-22]().

---

## 2. High-Throughput PR Lifecycles

In an agent-first world, the bottleneck shifts from "code production" to "code integration." When agents produce 3.5+ PRs per human per day, traditional synchronous review processes fail [concepts/05-throughput-changes-merge.md:1-15]().

### 2.1 The Ralph Wiggum Loop
The "Ralph Loop" is the primary mechanism for autonomous execution. It allows an agent to work in a continuous cycle, persisting state to the disk and re-injecting context until the task is complete [concepts/05-throughput-changes-merge.md:38-44]().

**Diagram: The Ralph Wiggum Execution Loop**
```mermaid
graph TD
    subgraph "Human Space"
        "PROMPT.md"["PROMPT.md (Intent)"]
    end

    subgraph "Agent Runtime (Ralph Orchestrator)"
        "Planner"["Planner (Hat)"] --> "Builder"["Builder (Hat)"]
        "Builder" --> "Critic"["Critic (Hat)"]
        "Critic" --> "Finalizer"["Finalizer (Hat)"]
        
        "Finalizer" -- "Failure/Incomplete" --> "Planner"
        "Finalizer" -- "Success" --> "PR_Creation"["Create PR"]
    end

    subgraph "Code Entity Space"
        "File_System"["File System / Git Worktree"]
        "Pytest_Gating"["pytest (Backpressure)"]
        "Scratchpad"["scratchpad.md (Memory)"]
    end

    "PROMPT.md" --> "Planner"
    "Builder" <--> "File_System"
    "Critic" <--> "Pytest_Gating"
    "Planner" <--> "Scratchpad"
    "Builder" <--> "Scratchpad"
```
**Sources:** [concepts/05-throughput-changes-merge.md:27-44](), [practice/01-ralph-demo/README.md]().

### 2.2 Shift in Merge Philosophy
*   **Low Cost of Correction:** Because agents can fix bugs rapidly, the cost of a "bad" merge is lower than the cost of "waiting" [concepts/05-throughput-changes-merge.md:7-8]().
*   **Minimal Gating:** Teams minimize blocking gates. Flaky tests are handled by automated retries rather than human investigation [concepts/05-throughput-changes-merge.md:17-21]().
*   **Agent-on-Agent Review:** Humans may audit PRs, but the primary review cycle is an agent reviewing another agent's output against the harness's mechanical constraints [concepts/05-throughput-changes-merge.md:23-27]().

**Sources:** [concepts/05-throughput-changes-merge.md:1-58]().

---

## 3. The Human Role: Harness Designer

The engineer's role transitions from "Pilot" (writing code) to "Harness Designer" (building the environment where code is written) [README.md:26-30]().

### 3.1 Steering via Signals
When an agent fails, the human does not "work harder" at coding. Instead, they diagnose the harness failure [concepts/00-overview.md:42-47]():
1.  **Missing Context:** Did the agent lack the necessary `AGENTS.md` or architectural docs?
2.  **Missing Tools:** Does the agent need a new linter or a specialized CLI tool?
3.  **Missing Constraints:** Should a new `custom_linter` be added to prevent this class of error?

### 3.2 Backpressure Gating
Humans design the "Backpressure" mechanisms—the automated tests and linters that reject low-quality agent output. This allows the human to "sit on the loop" rather than "in the loop" [README.md:181-188]().

**Diagram: Human-as-Harness-Designer Data Flow**
```mermaid
graph LR
    subgraph "Human Designer"
        "Intent_Definition"["Define Intent (PROMPT.md)"]
        "Constraint_Design"["Design Constraints (Linter/Tests)"]
    end

    subgraph "Harness (The Environment)"
        "AGENTS_md"["AGENTS.md (Map)"]
        "Mechanical_Enforcement"["Mechanical Enforcement (Sensors)"]
        "Entropy_GC"["Garbage Collection (Maintenance)"]
    end

    subgraph "Agent (The Executor)"
        "Codex_Model"["Codex / Claude"]
    end

    "Intent_Definition" --> "Codex_Model"
    "Constraint_Design" --> "Mechanical_Enforcement"
    "AGENTS_md" -.-> "Codex_Model"
    "Mechanical_Enforcement" -- "Feedback" --> "Codex_Model"
    "Codex_Model" -- "Code Changes" --> "Entropy_GC"
```
**Sources:** [README.md:12-30](), [concepts/00-overview.md:42-47](), [README.md:179-188]().

### 3.3 Summary of Roles
| Metric | Traditional Engineering | Harness Engineering |
| :--- | :--- | :--- |
| **Primary Output** | Code (Lines) | Constraints (Harness) |
| **Scaling Factor** | Headcount (Linear) | Throughput (Exponential) |
| **Review Style** | Human-Synchronous | Agent-Asynchronous |
| **Failure Response** | "Fix the bug" | "Fix the Harness" |

**Sources:** [README.md:26-30](), [concepts/05-throughput-changes-merge.md:51-58]().

---

# Page: The Harness Definition: Agent = Model + Harness

# The Harness Definition: Agent = Model + Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concepts/06-harness-definition.md](concepts/06-harness-definition.md)
- [thinking/cross-article-insights.md](thinking/cross-article-insights.md)
- [thinking/harnessability-and-java.md](thinking/harnessability-and-java.md)
- [works/AGENTS.md](works/AGENTS.md)
- [works/fowler-harness-engineering-full-translation.md](works/fowler-harness-engineering-full-translation.md)
- [works/harness-engineering-chinese-interpretation.md](works/harness-engineering-chinese-interpretation.md)

</details>



This page provides a detailed technical treatment of the sixth core concept of Harness Engineering. It explores the structural composition of an agent, the cybernetic control matrix used to regulate agent behavior, and the lifecycle management required to maintain these systems.

## 1. The Core Equation: Agent = Model + Harness

In Harness Engineering, a "Model" (LLM) is viewed as a non-deterministic engine that processes tokens. It lacks the ability to maintain state, execute code, or access real-time system context natively. An "Agent" is the functional result of wrapping that model in a "Harness" [concepts/06-harness-definition.md:7-12]().

The Harness consists of all code, configuration, and execution logic external to the model. This includes system prompts, tool protocols (like MCP), sandboxed infrastructure, and orchestration logic [concepts/06-harness-definition.md:15-24]().

### Component Architecture
The following diagram bridges the conceptual "Harness" to specific implementation entities found in the codebase and research.

**Harness Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        A["PROMPT.md"]
        B["AGENTS.md"]
    end

    subgraph "Code Entity Space (Harness)"
        C["SystemPrompts"]
        D["Tools_MCP"]
        E["Sandbox_Infra"]
        F["Orchestration_Logic"]
        G["Hooks_Middleware"]
    end

    subgraph "Execution Space (Sensors)"
        H["Linter_Fixes"]
        I["Pytest_Backpressure"]
        J["ArchUnit_Tests"]
    end

    A --> C
    B --> C
    C --> F
    D --> F
    E --> F
    F --> G
    G --> H
    G --> I
    G --> J
```
**Sources:** [concepts/06-harness-definition.md:15-35](), [practice/01-ralph-demo/README.md](), [works/fowler-harness-engineering-full-translation.md:78-81]()

---

## 2. The 2x2 Control Matrix

To regulate an agent effectively, the harness must employ both **Feed-forward (Guides)** and **Feedback (Sensors)** mechanisms. These are further categorized by their execution type: **Computational** (CPU-bound, deterministic) or **Inferential** (GPU-bound, semantic) [works/fowler-harness-engineering-full-translation.md:28-47]().

| | Computational (Deterministic/CPU) | Inferential (Semantic/LLM) |
| :--- | :--- | :--- |
| **Guides (Feed-forward)** | Bootstrap scripts, OpenRewrite, LSP [concepts/06-harness-definition.md:66]() | `AGENTS.md`, `architecture.md`, Skills [concepts/06-harness-definition.md:66]() |
| **Sensors (Feedback)** | Linters, ArchUnit, Type Checkers [concepts/06-harness-definition.md:67]() | AI Code Review, LLM-as-judge [concepts/06-harness-definition.md:67]() |

### The Feedback Loop
A harness is ineffective if it only contains one dimension. Feedback without guidance leads to repetitive errors; guidance without sensors leads to silent failures [works/fowler-harness-engineering-full-translation.md:36-37]().

**Cybernetic Control Flow**
```mermaid
sequenceDiagram
    participant H as Human (Designer)
    participant G as Guides (Feed-forward)
    participant M as Model (Agent)
    participant S as Sensors (Feedback)
    
    H->>G: Define Constraints (AGENTS.md)
    G->>M: Inject Context & Instructions
    M->>S: Generate Output/Code
    S->>S: Run Computational Checks (Linter/Test)
    alt Failure Detected
        S->>M: Inject Error + Fix Instructions (Back-pressure)
        M->>S: Self-Corrected Output
    else Success
        S->>H: Final PR/Result
    end
```
**Sources:** [works/fowler-harness-engineering-full-translation.md:30-37](), [concepts/06-harness-definition.md:58-74]()

---

## 3. The Three Regulation Dimensions

Harnesses are designed to regulate three distinct aspects of the software system, each with varying levels of maturity [works/fowler-harness-engineering-full-translation.md:86-125]().

1.  **Maintainability Harness (High Maturity):** Regulates internal code quality using established tools like `eslint`, `ArchUnit`, and coverage metrics [concepts/06-harness-definition.md:80]().
2.  **Architecture Fitness Harness (Medium Maturity):** Uses "Fitness Functions" to ensure the system adheres to architectural traits (e.g., performance, observability) [works/fowler-harness-engineering-full-translation.md:102-109]().
3.  **Behavioral Harness (Low Maturity):** Referred to as "the elephant in the room." Verifying that the code actually performs the intended business logic remains the most difficult challenge [works/fowler-harness-engineering-full-translation.md:110-122]().

---

## 4. Harnessability and Technology Selection

Not all codebases are equally "harnessable." The choice of technology stack directly impacts the effectiveness of the sensors available to the harness [works/fowler-harness-engineering-full-translation.md:126-130]().

*   **Strong Typing:** Languages like Java provide "free" computational sensors via the compiler [thinking/harnessability-and-java.md:22-32]().
*   **Stable Frameworks:** Frameworks like Spring Boot reduce the "variety" (per Ashby's Law) that the model must handle by providing standardized topologies [thinking/harnessability-and-java.md:34-45]().
*   **Ambient Affordances:** The structural properties of the environment that make it readable and navigable for an agent [works/fowler-harness-engineering-full-translation.md:132-133]().

**Sources:** [concepts/06-harness-definition.md:84-96](), [thinking/harnessability-and-java.md:1-17]()

---

## 5. Lifecycle and "Gardening"

A harness is not a static artifact; it has a lifecycle that often mirrors the generation of the underlying model (typically 3-6 months) [thinking/cross-article-insights.md:8-20]().

*   **Birth:** Initial design of `AGENTS.md` and custom linters [thinking/cross-article-insights.md:14]().
*   **Growth:** Addition of sub-agents and complex orchestration [thinking/cross-article-insights.md:15]().
*   **Obsolescence:** As models improve (e.g., Sonnet to Opus), specific harness constraints may become "dead weight" or performance bottlenecks [thinking/cross-article-insights.md:17-20]().
*   **Gardening:** The continuous practice of pruning outdated constraints and adding new sensors to match model evolution [thinking/cross-article-insights.md:20-23]().

---

## 6. Comparison: Harness Engineering vs. CI/CD

While often confused with CI/CD platforms (like Harness.io), AI Harness Engineering operates on a different stage of the lifecycle [concepts/06-harness-definition.md:98-111]().

| Feature | AI Harness Engineering | CI/CD (e.g., Harness.io) |
| :--- | :--- | :--- |
| **Primary Goal** | Reliable Code **Generation** | Reliable Code **Deployment** |
| **Mechanism** | `AGENTS.md`, Back-pressure, LLM-as-judge | Pipelines, Policy-as-Code, Gating |
| **Input** | Requirements/Prompts | Committed Source Code |
| **Philosophy** | "Back-pressure over Prescription" | "Repeatability over Flexibility" |

**Sources:** [concepts/06-harness-definition.md:98-111](), [works/fowler-harness-engineering-full-translation.md:68-75]()

---

# Page: Theoretical Foundations and Research

# Theoretical Foundations and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/AGENTS.md](references/AGENTS.md)
- [references/articles.md](references/articles.md)
- [works/AGENTS.md](works/AGENTS.md)
- [works/harness-engineering-chinese-interpretation.md](works/harness-engineering-chinese-interpretation.md)

</details>



This page provides a high-level overview of the theoretical underpinnings of Harness Engineering. The repository's methodology is not merely a collection of tools but a synthesis of cybernetics, software architecture, and early empirical research into AI-native development. 

The core premise, as established across the research archive, is that **Agent = Model + Harness** [references/articles.md:101-101](). While the model provides raw intelligence, the harness provides the constraints, sensors, and execution environment necessary for reliable software production.

---

## The Cybernetic Framework: Guides and Sensors

The foundational mental model for the codebase is the **Guides × Sensors** matrix. This framework categorizes harness components by their temporal role (pre-action vs. post-action) and their nature (deterministic vs. probabilistic).

### Control Matrix Overview
| | Computational (Deterministic) | Inferential (Probabilistic) |
|---|---|---|
| **Guides (Feed-forward)** | Bootstrap scripts, Linters, LSP | `AGENTS.md`, Skills, `architecture.md` |
| **Sensors (Feedback)** | Unit tests, Type checks, ArchUnit | AI Code Review, LLM-as-judge |

This framework, derived from the work of Fowler and Böckeler, introduces **Ashby’s Law of Requisite Variety**: a regulator must have as much variety as the system it is regulating [references/articles.md:53-54](). Since LLMs have near-infinite generative variety, the harness must use "boring" technologies and strict topologies to reduce that variety to a manageable state [references/articles.md:55-56]().

For details, see [Fowler/Böckeler: Guides, Sensors, and Harnessability](#3.1).

**Sources:** [references/articles.md:13-93](), [works/fowler-harness-engineering-full-translation.md:1-17]()

---

## Meta-Harness and Managed Infrastructure

Research from Anthropic shifts the focus from tactical harness design (individual rules) to strategic architecture. This involves the decoupling of the agent's "Brain" from its "Hands" through a tiered infrastructure.

### The Session/Harness/Sandbox Architecture
The "Meta-Harness" model proposes a three-layer decoupling to ensure security and scalability:
1.  **Session:** Manages state and conversation history.
2.  **Harness:** The logic layer containing tools, prompts, and MCP (Model Context Protocol) proxies.
3.  **Sandbox:** The isolated execution environment (e.g., Docker, firewalled VMs).

This architecture addresses **Context Anxiety**—the tendency for models to degrade as they approach context limits—by implementing automated context resets and "compaction" hooks [references/articles.md:109-121]().

For details, see [Anthropic: Managed Agents and Meta-Harness Architecture](#3.2).

**Sources:** [references/articles.md:113-168](), [works/anthropic-managed-agents-translation.md:1-19]()

---

## Synthesis of Industry Patterns

Beyond the primary frameworks, the research archive incorporates specialized patterns from major AI engineering entities:

*   **LangChain:** Focuses on the "Anatomy of a Harness" and the **Ralph Loop**, a mechanism for intercepting agent exits to force self-correction in a fresh context window [references/articles.md:94-112]().
*   **GitHub:** Documents **Agent-driven Development (ADD)**, where the agent is the primary driver of the development lifecycle, and humans shift to "Harness Gardening" [references/articles.md:29-29]().
*   **Huawei (Inside the Scaffold):** Provides a taxonomy of 13 scaffold types found in open-source coding agents, categorizing them by how they handle tool use and memory [references/articles.md:30-30]().

For details, see [LangChain, GitHub, and Other Source Translations](#3.3).

**Sources:** [references/articles.md:94-112](), [works/AGENTS.md:21-27]()

---

## Theoretical Schools and the "Elephant"

The research concludes with a synthesis of four distinct "Schools of Thought" regarding the future of AI-driven engineering:

### The Four Schools
1.  **Constraint School:** More constraints lead to more autonomy (OpenAI/HumanLayer).
2.  **Cybernetic School:** Focus on feed-forward/feedback loop integrity (Fowler).
3.  **Architectural School:** Harness as swappable infrastructure (Anthropic).
4.  **Skeptic School:** Questioning if coding is the actual bottleneck (YDD/TOC).

A recurring theme across all research is the **"Elephant in the Room"**: the difficulty of verifying behavioral correctness [references/articles.md:40-40](). While structural correctness (linting) is solved, ensuring the AI actually solved the business problem remains the primary research frontier.

For details, see [Chinese Interpretation and Cross-Article Synthesis](#3.4).

**Sources:** [works/harness-engineering-chinese-interpretation.md:53-82](), [references/articles.md:38-40]()

---

## Mapping Research to Code Entities

The following diagram illustrates how the theoretical "Control Matrix" maps to specific implementation patterns and file structures within this repository.

### Theory-to-Code Mapping: The Control Loop
```mermaid
graph TD
    subgraph "Natural Language Space (Theory)"
        A["Ashby's Law (Variety Reduction)"]
        B["Feed-forward (Guides)"]
        C["Feedback (Sensors)"]
    end

    subgraph "Code Entity Space (Implementation)"
        D["AGENTS.md (Context Map)"]
        E["custom-linters/ (Invariants)"]
        F["ralph.yml (Orchestration)"]
        G["pytest / ArchUnit (Back-pressure)"]
    end

    A -->|Enforced by| D
    B -->|Implemented as| D
    B -->|Configured in| F
    C -->|Automated via| E
    C -->|Validated by| G
    
    D -.->|Searchable Symbol| AGENTS_MD["AGENTS.md"]
    E -.->|Searchable Symbol| LINTER_PATH["scripts/linters/"]
    F -.->|Searchable Symbol| RALPH_CONFIG["practice/01-ralph-demo/ralph.yml"]
```
**Sources:** [references/articles.md:22-28](), [references/articles.md:175-185](), [practice/01-ralph-demo/README.md:1-20]()

### The Meta-Harness Execution Model
This diagram shows the relationship between the Anthropic research on "Managed Agents" and the structural organization of a project.

```mermaid
graph LR
    subgraph "Brain (Model)"
        M["LLM (Sonnet/Opus)"]
    end

    subgraph "Harness (The Logic)"
        H["getEvents() Context Hook"]
        P["MCP Proxy / Tools"]
        R["Ralph Loop Controller"]
    end

    subgraph "Hands (Sandbox)"
        S["Ephemeral Git Worktree"]
        T["CLI / Shell Execution"]
    end

    M <-->|Tool Call / Response| H
    H -->|Manages| P
    P -->|Executes in| S
    S -->|Provides| T
    T -->|Triggers| R
    R -->|Feedback to| M

    style H stroke-dasharray: 5 5
```
**Sources:** [references/articles.md:124-131](), [references/articles.md:109-111](), [works/anthropic-managed-agents-translation.md:1-19]()

---

# Page: Fowler/Böckeler: Guides, Sensors, and Harnessability

# Fowler/Böckeler: Guides, Sensors, and Harnessability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinking/cross-article-insights.md](thinking/cross-article-insights.md)
- [thinking/harnessability-and-java.md](thinking/harnessability-and-java.md)
- [works/fowler-encoding-team-standards-translation.md](works/fowler-encoding-team-standards-translation.md)
- [works/fowler-feedback-flywheel-translation.md](works/fowler-feedback-flywheel-translation.md)
- [works/fowler-harness-engineering-full-translation.md](works/fowler-harness-engineering-full-translation.md)
- [works/fowler-harness-engineering-memo-translation.md](works/fowler-harness-engineering-memo-translation.md)

</details>



This page details the cybernetic framework for Harness Engineering as defined by Birgitta Böckeler (Thoughtworks) and popularized through Martin Fowler’s platform. It explores the transition from manual coding to "steering" agents through a structured outer harness, utilizing the dual-control model of Guides and Sensors, and addressing the critical "Elephant in the Room"—behavioral verification.

## 1. The Cybernetic Framework: Guides and Sensors

The core of the Fowler/Böckeler model is a cybernetic governor system that regulates an agent's output through two distinct control vectors: **Guides** (Feed-forward) and **Sensors** (Feedback). This system aims to increase the probability of "right-first-time" code while providing a mechanism for autonomous self-correction.

### Control Matrix: Guides vs. Sensors

| Direction | Execution Type | Definition | Code Entity Examples |
| :--- | :--- | :--- | :--- |
| **Guides** (Feed-forward) | **Computational** | Deterministic tools that shape the solution space before action. | `OpenRewrite` recipes, LSP, Project Templates. |
| **Guides** (Feed-forward) | **Inferential** | Semantic instructions and context that prime the agent's "judgment." | `AGENTS.md`, `PROMPT.md`, Skill definitions. |
| **Sensors** (Feedback) | **Computational** | Fast, deterministic observers that detect violations after action. | `ArchUnit` tests, `eslint`, `pytest`, `semgrep`. |
| **Sensors** (Feedback) | **Inferential** | Semantic observers (LLM-as-judge) that review intent and quality. | `/code-review` skills, AI-driven architecture audits. |

### The Outer Harness Architecture
Fowler describes the harness as three concentric circles:
1.  **Core**: The Model (e.g., Claude, GPT-4).
2.  **Inner Harness**: Built-in agent capabilities (e.g., tool-use protocols, retrieval mechanisms).
3.  **Outer Harness**: The user-defined layer (The focus of this repo) which includes project-specific `AGENTS.md` files, custom linters, and structural tests.

**Sources:**
- [works/fowler-harness-engineering-full-translation.md:18-57]()
- [works/fowler-harness-engineering-memo-translation.md:18-24]()

---

## 2. Ashby’s Law and Requisite Variety

The framework invokes **Ashby’s Law of Requisite Variety**, which states that "only variety can destroy variety." In the context of Harness Engineering:
- **The Problem**: An LLM can generate an infinite variety of code structures (high variety), many of which are undesirable.
- **The Solution**: By enforcing a specific **Topology** (e.g., a standard Spring Boot CRUD service), the harness reduces the "Variety" of the system.
- **Implementation**: Harness Templates act as a "diversity reduction" move, making the system small enough to be fully governed by deterministic sensors.

### Data Flow: Variety Reduction
1.  **Input**: Human Requirement (`PROMPT.md`).
2.  **Constraint**: Harness Template (defines allowed libraries, folder structures).
3.  **Execution**: Agent generates code within the "Golden Path."
4.  **Verification**: Computational Sensors (Linters/Tests) confirm the output matches the constrained variety.

**Sources:**
- [works/fowler-harness-engineering-full-translation.md:142-147]()
- [thinking/harnessability-and-java.md:44-45]()

---

## 3. Harnessability: Java/Spring vs. Dynamic Languages

Not all codebases are equally "harnessable." The effectiveness of a harness depends on the **Ambient Affordances** of the underlying technology stack.

### Comparison Table: Structural Sensing Density

| Feature | Java/Spring Boot (High Harnessability) | Python/JS (Lower Harnessability) |
| :--- | :--- | :--- |
| **Type System** | Strong, static (Free Sensor) | Dynamic/Optional (Brittle Sensor) |
| **Architecture** | `ArchUnit` enforces package boundaries | Relies on manual `import` linting |
| **Standardization** | Spring Starters define the Topology | Fragmented ecosystem (High Variety) |
| **Boilerplate** | High (but Agents handle this easily) | Low (Humans prefer, but less for Agents to "grip") |

### The "Java Advantage" in Agent-First Teams
Java and Spring Boot provide a high "baseline" harness. A developer only needs to add inferential guides (like `AGENTS.md`) because the computational sensors (compiler, `ArchUnit`) and structural guides (Spring conventions) are already present.

**Sources:**
- [works/fowler-harness-engineering-full-translation.md:126-135]()
- [thinking/harnessability-and-java.md:22-55]()

---

## 4. The Three Maturity Levels of Regulation

Böckeler categorizes harness regulation into three levels of increasing difficulty:

1.  **Maintainability Harness (Level 1)**: Regulates internal quality (complexity, naming, style). Most mature, using tools like `eslint` or `Checkstyle`.
2.  **Architecture Fitness Harness (Level 2)**: Regulates system characteristics (performance, observability, modularity). Uses "Fitness Functions" like `ArchUnit` or performance regression tests.
3.  **Behavioral Harness (Level 3)**: Regulates functional correctness. This is the **"Elephant in the Room."**

### The Behavioral Verification Problem
Current harnesses rely heavily on agent-generated tests. However, if the agent misunderstands the requirement, it will generate tests that confirm its own misunderstanding. 
- **The Gap**: Linters and structural tests cannot catch "wrong behavior" if the code compiles and passes its own flawed tests.
- **Proposed Mitigation**: Mutation testing (expensive) or the **Feedback Flywheel** (human-in-the-loop refinement of the harness itself).

**Sources:**
- [works/fowler-harness-engineering-full-translation.md:87-124]()
- [thinking/cross-article-insights.md:75-94]()

---

## 5. Implementation Diagram: The Feedback Flywheel

This diagram bridges the natural language requirements to the code-level sensors and guides used in the `harness-engineering` repository.

**Diagram: Cybernetic Control Loop in Code**

```mermaid
graph TD
    subgraph "Natural Language Space (Human Intent)"
        A["PROMPT.md (Requirement)"]
    end

    subgraph "The Outer Harness (Code Entities)"
        B["AGENTS.md (Inferential Guide)"]
        C["Custom Linter / ArchUnit (Computational Sensor)"]
        D["Skill: /code-review (Inferential Sensor)"]
    end

    subgraph "The System (Target Code)"
        E["Agent Output (PR/Code)"]
    end

    A -->|"Inputs to"| B
    B -->|"Constrains"| E
    E -->|"Observed by"| C
    E -->|"Observed by"| D
    
    C -->|"Fails with Fix Instructions"| E
    D -->|"Suggests Refinement"| E

    E -->|"Successful Run"| F["Update AGENTS.md (Learning)"]
    F -.->|"Feedback Flywheel"| B
```

**Sources:**
- [works/fowler-feedback-flywheel-translation.md:23-29]()
- [works/fowler-encoding-team-standards-translation.md:44-52]()
- [practice/01-ralph-demo/README.md:20-45]()

---

## 6. The "Garbage Collection" Pattern

To combat **Entropy** (Concept 3), the Fowler framework suggests a "Garbage Collection" agent. This is a scheduled task that does not build new features but focuses on:
- Scanning for **Context Rot** (obsolete instructions in `AGENTS.md`).
- Identifying **Architecture Drift** (violations of boundaries defined in structural tests).
- Pruning dead code and fixing documentation inconsistencies.

### Implementation Logic
1.  **Trigger**: Cron job or `post-merge` hook.
2.  **Tool**: Agent runs `grep` or structural analysis.
3.  **Action**: Agent submits a "Cleanup PR" to restore the system to its "Golden State" defined in the harness.

**Sources:**
- [works/fowler-harness-engineering-full-translation.md:162-163]()
- [works/fowler-harness-engineering-memo-translation.md:23-25]()
- [thinking/cross-article-insights.md:20-23]()

---

# Page: Anthropic: Managed Agents and Meta-Harness Architecture

# Anthropic: Managed Agents and Meta-Harness Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinking/meta-harness-tensions.md](thinking/meta-harness-tensions.md)
- [works/anthropic-managed-agents-translation.md](works/anthropic-managed-agents-translation.md)
- [works/meta-harness-paper-translation.md](works/meta-harness-paper-translation.md)

</details>



This page details the architectural shift from tactical, model-specific harnesses to managed, decoupled agent services. It covers the transition from "monolithic" agent containers to a modular "Brain vs. Hands" separation, the implementation of persistent session logs for context engineering, and the emergence of "Meta-Harnesses" that automate the design of the harness itself.

## 1. The Managed Agents Translation: Decoupling Brain from Hands

The core philosophy of Anthropic's Managed Agents is the virtualization of agent components into stable interfaces that outlive specific model versions or hardware configurations [works/anthropic-managed-agents-translation.md:20-24](). This architecture addresses the "Context Anxiety" problem—where models prematurely end tasks due to perceived context limits—by moving the logic for managing these limits out of the model's immediate loop and into a managed service [works/anthropic-managed-agents-translation.md:14-18]().

### 1.1 Architectural Components
The system decouples the agent into three primary entities:
*   **Session:** An append-only log of every event that has occurred [works/anthropic-managed-agents-translation.md:24-24]().
*   **Harness:** The loop that calls the model (the "Brain") and routes tool calls [works/anthropic-managed-agents-translation.md:24-24]().
*   **Sandbox:** The execution environment (the "Hands") where code runs and files are edited [works/anthropic-managed-agents-translation.md:24-24]().

### 1.2 From "Pets" to "Cattle"
Earlier iterations bundled the session, harness, and sandbox into a single container, creating "Pet" infrastructure that was difficult to debug and prone to state loss upon failure [works/anthropic-managed-agents-translation.md:26-33](). The decoupled architecture treats both the Harness and the Sandbox as "Cattle":
*   **Stateless Harness:** Since the session log is external, a crashed harness can be replaced by a new one using `wake(sessionId)` and `getSession(id)` [works/anthropic-managed-agents-translation.md:42-43]().
*   **Ephemeral Sandbox:** If a sandbox fails, the harness captures it as a tool error and can re-initialize a new one via `provision({resources})` [works/anthropic-managed-agents-translation.md:40-41]().

### 1.3 Security Model: MCP Proxy and Vault
To prevent prompt injection attacks from accessing sensitive credentials, Managed Agents remove tokens from the sandbox environment [works/anthropic-managed-agents-translation.md:44-45]().
*   **Git Auth:** Access tokens are used during initialization to clone repos, but the agent only interacts with local remotes [works/anthropic-managed-agents-translation.md:46-46]().
*   **Custom Tools:** Uses a **Model Context Protocol (MCP) Proxy**. The harness calls the proxy, which retrieves credentials from a secure **Vault** to call external services. The harness and sandbox never touch the raw credentials [works/anthropic-managed-agents-translation.md:46-47]().

**Sources:** [works/anthropic-managed-agents-translation.md:1-81]()

---

## 2. Context Engineering via getEvents()

Managed Agents treat the session as a "Context Object" existing outside the model's immediate context window [works/anthropic-managed-agents-translation.md:48-54](). This prevents irreversible decisions common in standard compaction or trimming.

### Data Flow: Session to Brain
The `getEvents()` interface allows the harness to query the event stream and transform it before presenting it to the model.

| Function | Role | Impact |
| :--- | :--- | :--- |
| `emitEvent(id, event)` | Writes to the persistent session log. | Ensures durability across harness restarts [works/anthropic-managed-agents-translation.md:42-43](). |
| `getEvents()` | Queries slices of the event stream. | Allows the "Brain" to re-read context or go back in time [works/anthropic-managed-agents-translation.md:54-54](). |
| `execute(name, input)` | Standardized tool execution interface. | Decouples the harness from the specific execution environment [works/anthropic-managed-agents-translation.md:40-40](). |

This decoupling improved Time-to-First-Token (TTFT) by **60% (p50)** and over **90% (p95)**, as inference can begin by pulling session logs before the sandbox container is fully provisioned [works/anthropic-managed-agents-translation.md:64-64]().

**Sources:** [works/anthropic-managed-agents-translation.md:48-65]()

---

## 3. Meta-Harness: The Optimization Loop

While Managed Agents provide the infrastructure, the **Meta-Harness** framework automates the discovery of the optimal harness code itself [works/meta-harness-paper-translation.md:10-12]().

### 3.1 The Proposer-Evaluator Cycle
The Meta-Harness acts as an "outer loop" that searches for the best task-specific harness by treating harness code as a searchable artifact [works/meta-harness-paper-translation.md:58-62]().

1.  **Proposer (Agentic):** A coding agent (e.g., Claude Code with Opus-4.6) that has filesystem access to all previous harness versions, scores, and execution traces [works/meta-harness-paper-translation.md:44-44]().
2.  **Filesystem (Memory):** Unlike text optimizers that use compressed summaries, Meta-Harness provides raw logs (prompts, tool calls, state updates) [works/meta-harness-paper-translation.md:72-72]().
3.  **Evaluator:** Runs the proposed harness against a search set to generate a reward signal $r(\tau,x)$ [works/meta-harness-paper-translation.md:64-67]().

### 3.2 Bridging NL Space to Code Entity Space
The following diagram illustrates how the Meta-Harness translates natural language requirements into specific code entities and execution flows.

**Diagram: Meta-Harness Search and Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language & Logic Space"
        A["Task Requirements"] --> B["Harness Design Strategy"]
        B --> C["Failure Analysis (Why did it fail?)"]
    end

    subgraph "Code Entity Space (Filesystem 𝒟)"
        D["candidate_harness.py"] 
        E["execution_traces/"]
        F["scores.json"]
    end

    subgraph "Execution & Optimization Loop"
        G["Proposer (Claude Code)"] -- "grep/cat" --> E
        G -- "analyzes" --> F
        G -- "edits" --> D
        D -- "run via" --> H["M (Fixed Model)"]
        H -- "generates" --> E
        H -- "evaluated by" --> I["r(τ,x) Reward Function"]
        I -- "updates" --> F
    end

    C -.-> G
    D -.-> B
```
**Sources:** [works/meta-harness-paper-translation.md:12-12](), [works/meta-harness-paper-translation.md:60-76]()

---

## 4. Architectural Tensions

The introduction of Meta-Harnesses creates five primary tensions with traditional tactical harness engineering [thinking/meta-harness-tensions.md:1-7]().

### 4.1 Tactical vs. Strategic Engineering
*   **Tactical:** High investment in `AGENTS.md`, custom linters, and model-specific prompts.
*   **Strategic (Meta):** Investing in the interfaces (`session`, `sandbox`) so that the harness becomes "cattle" that can be discarded when the model evolves [thinking/meta-harness-tensions.md:11-21]().

### 4.2 The Five Tensions Table

| Tension | Managed/Meta Approach | Tactical/Manual Approach | Risk |
| :--- | :--- | :--- | :--- |
| **ROI** | Harness is ephemeral; focus on interfaces [thinking/meta-harness-tensions.md:15-15](). | Harness is a handcrafted asset [thinking/meta-harness-tensions.md:13-13](). | Tactical debt vs. Strategic overhead. |
| **Context** | `getEvents()`: Keep everything, slice later [thinking/meta-harness-tensions.md:27-28](). | Deterministic compaction and trimming [thinking/meta-harness-tensions.md:25-25](). | "Storage for Intelligence" swap; potential noise [thinking/meta-harness-tensions.md:29-30](). |
| **Cognitive** | Multi-brain/Multi-hands orchestration [thinking/meta-harness-tensions.md:40-43](). | Single environment focus [thinking/meta-harness-tensions.md:49-49](). | Orchestration overhead may exceed model capability [thinking/meta-harness-tensions.md:49-51](). |
| **Security** | Shift boundary to MCP Proxy/Vault [thinking/meta-harness-tensions.md:57-57](). | Sandbox-level environment isolation. | Moving the attack surface to the harness router [thinking/meta-harness-tensions.md:59-60](). |
| **Cost** | High infra/token cost for meta-search [thinking/meta-harness-tensions.md:78-79](). | Lean, human-optimized loops. | Over-engineering for small teams [thinking/meta-harness-tensions.md:80-80](). |

**Sources:** [thinking/meta-harness-tensions.md:1-83]()

---

## 5. System Interaction Diagram

This diagram maps the high-level components to the specific function calls and data structures defined in the Anthropic Managed Agents model.

**Diagram: Decoupled Agent System Interaction**
```mermaid
sequenceDiagram
    participant B as Brain (Claude Model)
    participant H as Harness (wake/getSession)
    participant S as Session Log (emitEvent/getEvents)
    participant P as MCP Proxy (execute)
    participant V as Vault (Credentials)
    participant X as Sandbox (provision)

    Note over H,S: Harness Recovery
    H->>S: getEvents(sessionId)
    S-->>H: Event Stream (Log)
    
    Note over B,H: Tool Execution Flow
    B->>H: tool_use: execute_code
    H->>X: execute(input)
    X-->>H: result_string
    H->>S: emitEvent(tool_result)

    Note over B,H: Secure Tool Flow
    B->>H: tool_use: call_external_api
    H->>P: execute(proxy_tool, input)
    P->>V: fetch_token(sessionId)
    V-->>P: OAuth Token
    P->>P: call_external_service()
    P-->>H: result_string
    H->>S: emitEvent(api_result)
```
**Sources:** [works/anthropic-managed-agents-translation.md:37-47](), [works/anthropic-managed-agents-translation.md:54-56]()

---

# Page: LangChain, GitHub, and Other Source Translations

# LangChain, GitHub, and Other Source Translations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [works/github-agent-driven-development-translation.md](works/github-agent-driven-development-translation.md)
- [works/inside-the-scaffold-paper-translation.md](works/inside-the-scaffold-paper-translation.md)
- [works/langchain-agent-evaluation-checklist-translation.md](works/langchain-agent-evaluation-checklist-translation.md)
- [works/langchain-continual-learning-translation.md](works/langchain-continual-learning-translation.md)
- [works/maganti-eight-years-building-ai-translation.md](works/maganti-eight-years-building-ai-translation.md)

</details>



This page covers the technical implementation and theoretical frameworks derived from translated engineering research, specifically focusing on LangChain's continual learning models, GitHub's agent-driven development (ADD) patterns, the "Inside the Scaffold" taxonomy of 13 open-source agents, and practical lessons from building AI-native developer tools.

## 1. LangChain: The Three-Layer Continual Learning Model

LangChain defines a three-layer architecture for agentic systems to facilitate continual learning. Unlike traditional ML which focuses solely on model weights, agentic learning is distributed across the Model, the Harness, and the Context [works/langchain-continual-learning-translation.md:26-33]().

### 1.1. Architectural Layers
| Layer | Definition | Examples |
| :--- | :--- | :--- |
| **Model** | The underlying LLM weights. | Claude 3.5 Sonnet, GPT-4o [works/langchain-continual-learning-translation.md:38]() |
| **Harness** | The code driving the agent, including built-in instructions and tools. | `Claude Code`, `OpenHands` [works/langchain-continual-learning-translation.md:39-45]() |
| **Context** | External information (Skills, memory) used to configure the harness. | `CLAUDE.md`, `mcp.json`, `SOUL.md` [works/langchain-continual-learning-translation.md:40-46]() |

### 1.2. Learning Mechanisms
Learning occurs through the analysis of **Traces** (execution trajectories) [works/langchain-continual-learning-translation.md:99-101]().
*   **Harness Optimization**: A meta-agent analyzes run logs and proposes code improvements to the harness itself [works/langchain-continual-learning-translation.md:68-70]().
*   **Context Learning**: Known as "Dreaming" in some systems, where traces are processed offline to extract insights and update persistent memory [works/langchain-continual-learning-translation.md:88-91]().

**Sources:** [works/langchain-continual-learning-translation.md:26-110]()

---

## 2. GitHub: Agent-Driven Development (ADD)

GitHub's Copilot Applied Science team formalizes "Agent-Driven Development," shifting the human role from "Pilot" to "Harness Designer" and "Process Guardian" [works/github-agent-driven-development-translation.md:143-145]().

### 2.1. The ADD Development Cycle
The workflow relies on four distinct modes/roles [works/github-agent-driven-development-translation.md:121-130]():
1.  **`/plan` Mode**: Collaborative reasoning to define the feature, test plan, and documentation.
2.  **`/autopilot` Mode**: Implementation of the plan by the agent.
3.  **Agent Review**: Utilizing a secondary agent (e.g., Copilot Code Review) for an initial critique loop.
4.  **Human Audit**: Final verification focusing on architecture and long-term maintainability.

### 2.2. Core Principles
*   **Blameless Process**: When an agent fails, the engineer "blames the process, not the agent," resulting in new mechanical guardrails (linters, strict typing, or contract tests) [works/github-agent-driven-development-translation.md:109-113]().
*   **Architecture for Agents**: Prioritizing "boring" stable technologies, frequent refactoring, and "Agent-Readability" (file structure and naming) to reduce the agent's cognitive load [works/github-agent-driven-development-translation.md:93-99]().

**Sources:** [works/github-agent-driven-development-translation.md:63-147]()

---

## 3. Inside the Scaffold: A 13-Agent Taxonomy

The "Inside the Scaffold" paper analyzes 13 open-source coding agents (including `Aider`, `SWE-agent`, and `OpenHands`) at the source-code level to define a taxonomy of scaffold architectures [works/inside-the-scaffold-paper-translation.md:15-25]().

### 3.1. The Three Levels of Scaffolding
The taxonomy categorizes agent implementation into three tiers [works/inside-the-scaffold-paper-translation.md:25]():
1.  **Control Architecture**: How the agent decides the next action (e.g., ReAct, Plan-and-Execute, MCTS).
2.  **Tool & Environment Interface**: How the agent interacts with code (Search, Edit, Execute).
3.  **Resource Management**: Context compression, state persistence, and model routing.

### 3.2. Control Primitives
The research identifies five "Loop Primitives" that are often composed rather than used in isolation [works/inside-the-scaffold-paper-translation.md:15-27]():
*   **ReAct**: Thought-Action-Observation cycles.
*   **Generate-Test-Fix**: Iterative debugging based on execution feedback.
*   **Plan-Execute**: Decoupling reasoning from implementation.
*   **Multi-Retry**: Simple repetition on failure.
*   **Tree Search**: Exploring multiple solution paths (e.g., Monte Carlo Tree Search).

**Sources:** [works/inside-the-scaffold-paper-translation.md:1-35]()

---

## 4. Syntaqlite: Lessons from 8 Years of Building

Lalit Maganti’s experience building `syntaqlite` (a SQLite devtool) highlights the transition from "Vibe-Coding" to "Harness-Driven Engineering" [works/maganti-eight-years-building-ai-translation.md:34-78]().

### 4.1. The Vibe-Coding Failure
Initial attempts to build the project via "vibe-coding" (delegating all design and implementation to an agent without strict constraints) resulted in "Spaghetti Code" that was fragile and unmaintainable [works/maganti-eight-years-building-ai-translation.md:72-74]().

### 4.2. The Harness Pivot
The project succeeded only after the developer took back architectural control and implemented a "Mechanical Harness" [works/maganti-eight-years-building-ai-translation.md:78-98]():
*   **Design-First**: Human defines the architecture; agent implements the "obvious" logic.
*   **Aggressive Refactoring**: Using the agent's speed to constantly clean up the code it generates.
*   **Scaffolding as Guardian**: Implementing custom validators and deep testing to automatically check agent output.

**Sources:** [works/maganti-eight-years-building-ai-translation.md:30-104]()

---

## 5. Technical Mapping: From Theory to Code

The following diagram bridges the theoretical concepts from these translations to the code entities found in the `harness-engineering` repository, specifically the `ralph-cli` experiment.

### Data Flow: Translation Principles in Practice
This diagram shows how GitHub's ADD and LangChain's Traces are implemented in the `ralph-cli` demo.

```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        A["PROMPT.md"] -->|Human Input| B["User Intent"]
    end

    subgraph "Code Entity Space (The Harness)"
        B --> C["ralph-cli (Orchestrator)"]
        C --> D["ralph.yml (Config)"]
        
        subgraph "GitHub ADD Pattern: The Hat Cycle"
            E["Planner"] --> F["Builder"]
            F --> G["Critic"]
            G --> H["Finalizer"]
        end
        
        C --> E
        
        subgraph "LangChain Trace & Context"
            I["scratchpad.md (Persistent Memory)"]
            J["pytest (Sensor/Feedback)"]
        end
        
        F --> J
        J -->|Feedback Loop| G
        H --> I
    end

    subgraph "Output Space"
        H --> K["Pull Request / Code Change"]
    end
```
**Sources:** [practice/01-ralph-demo/README.md](), [works/github-agent-driven-development-translation.md:121-130](), [works/langchain-continual-learning-translation.md:76-78]()

### Taxonomy of Scaffold Entities
Mapping the "Inside the Scaffold" taxonomy to the `ralph-cli` implementation.

```mermaid
classDiagram
    class ControlArchitecture {
        <<Interface>>
        +execute_cycle()
    }
    class RalphOrchestrator {
        +HatCycle : List[Role]
        +run_iteration()
    }
    class ResourceManagement {
        +context_window
        +scratchpad_file
    }
    class ToolInterface {
        +execute_shell()
        +read_file()
    }

    ControlArchitecture <|-- RalphOrchestrator : "Implements Hat Cycle"
    RalphOrchestrator *-- ResourceManagement : "Uses scratchpad.md"
    RalphOrchestrator *-- ToolInterface : "Uses ralph.yml tools"
    
    note for RalphOrchestrator "Maps to 'Plan-Execute' + 'ReAct' \n taxonomy primitives"
```
**Sources:** [practice/01-ralph-demo/README.md](), [works/inside-the-scaffold-paper-translation.md:25-27]()

---

## 6. Evaluation Checklist for Agents

LangChain provides a readiness checklist for moving from "vibe-based" testing to systematic evaluation [works/langchain-agent-evaluation-checklist-translation.md:1-12]().

### 6.1. Evaluation Levels
| Level | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Single-Step** | `Run` | Did the agent pick the right tool? [works/langchain-agent-evaluation-checklist-translation.md:104-106]() |
| **Full-Turn** | `Trace` | Was the execution path and final output correct? [works/langchain-agent-evaluation-checklist-translation.md:108-114]() |
| **Multi-Turn** | `Thread` | Does the agent maintain state across dialogue? [works/langchain-agent-evaluation-checklist-translation.md:118-120]() |

### 6.2. Key Metrics
*   **Pass Rate**: Percentage of tasks successfully completed [works/langchain-agent-evaluation-checklist-translation.md:60-62]().
*   **Execution Path Accuracy**: Did the agent follow a reasonable sequence of tool calls? [works/langchain-agent-evaluation-checklist-translation.md:113]()
*   **State Change Verification**: Did the agent actually modify the database or file system as claimed? [works/langchain-agent-evaluation-checklist-translation.md:114-116]()

**Sources:** [works/langchain-agent-evaluation-checklist-translation.md:88-215]()

---

# Page: Chinese Interpretation and Cross-Article Synthesis

# Chinese Interpretation and Cross-Article Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/cross-article-insights.md](thinking/cross-article-insights.md)
- [thinking/harnessability-and-java.md](thinking/harnessability-and-java.md)
- [works/AGENTS.md](works/AGENTS.md)
- [works/fowler-harness-engineering-full-translation.md](works/fowler-harness-engineering-full-translation.md)
- [works/harness-engineering-chinese-interpretation.md](works/harness-engineering-chinese-interpretation.md)

</details>



This page provides a technical deep dive into the synthesis of the Harness Engineering framework, drawing from the comprehensive Chinese interpretation of 15 core research articles and the cross-article analytical insights. It explores the evolving definition of a "Harness," the four competing schools of thought, the lifecycle of harness components, and the critical "Evaluation Elephant" in AI-driven development.

## 1. The Three Stages of Harness Evolution

The definition of "Harness" has transitioned from a collection of engineering intuitions to a formal cybernetic control system. This evolution is mapped across the core literature as follows:

| Stage | Source | Definition | Core Logic |
|:---|:---|:---|:---|
| **Metaphorical** | OpenAI | Six Concepts (Repo as SoR, Map-not-Manual, etc.) | Engineering Intuition [works/harness-engineering-chinese-interpretation.md:33-33]() |
| **Anatomical** | LangChain | Agent = Model + Harness | Component Decoupling [works/harness-engineering-chinese-interpretation.md:34-34]() |
| **Systemic** | Fowler/Böckeler | Guides × Sensors (2x2 Matrix) | Cybernetic Control [works/harness-engineering-chinese-interpretation.md:35-35]() |

### Technical Definition: Agent = Model + Harness
As defined in the synthesis, the **Harness** encompasses everything external to the model: system prompts, tools, MCP servers, sandboxes, and orchestration logic [works/fowler-harness-engineering-full-translation.md:18-18]().

### The Cybernetic Control Matrix
The synthesis adopts the Fowler/Böckeler framework to categorize harness components based on their temporal execution and computational nature.

**Harness Control Flow Diagram**
```mermaid
graph TD
    subgraph "Pre-Action (Forward Control)"
        A["Guides (引导器)"] --> B["Computational: AGENTS.md, LSP"]
        A --> C["Inferential: System Prompts, Skills"]
    end

    subgraph "Post-Action (Feedback Control)"
        D["Sensors (传感器)"] --> E["Computational: Linters, Unit Tests, ArchUnit"]
        D --> F["Inferential: AI Code Review, LLM-as-Judge"]
    end

    B --> G["Model Execution"]
    C --> G
    G --> E
    G --> F
    E -- "Self-Correction" --> G
    F -- "Refinement" --> G
```
*Sources: [works/fowler-harness-engineering-full-translation.md:28-48](), [works/harness-engineering-chinese-interpretation.md:43-43]()*

---

## 2. The Four Schools of Harness Engineering

Cross-article analysis reveals four distinct philosophical approaches to solving the reliability bottleneck in AI agents.

| School | Primary Representative | Core Thesis | Primary Bottleneck |
|:---|:---|:---|:---|
| **Constraint (约束派)** | OpenAI, HumanLayer | More constraints = More autonomy | State space is too large [thinking/cross-article-insights.md:30-30]() |
| **Cybernetic (控制论派)** | Fowler/Böckeler | Balanced feed-forward/feedback loops | Control loop imbalance [thinking/cross-article-insights.md:32-32]() |
| **Architectural (架构派)** | Anthropic | Scalable, decoupled agent structures | Monolithic design [thinking/cross-article-insights.md:31-31]() |
| **Skeptic (怀疑派)** | YDD (GitClear) | Coding is not the bottleneck | Delivery pipeline friction [thinking/cross-article-insights.md:33-33]() |

### The "Ashby's Law" Application
The **Cybernetic School** applies Ashby's Law of Requisite Variety: the harness (regulator) must have as much variety as the system it regulates. By defining a specific "Topology" (e.g., a REST API template), the harness reduces the model's output variety, making verification feasible [works/fowler-harness-engineering-full-translation.md:142-147](), [works/harness-engineering-chinese-interpretation.md:46-47]().

---

## 3. Harness Lifecycle and "Gardening"

Harnesses are not static artifacts; they possess a lifecycle that often mirrors the model's generational cycle (approx. 3-6 months) [thinking/cross-article-insights.md:20-20]().

### Lifecycle Stages
1.  **Birth:** Designing `AGENTS.md` and custom linters for a specific task [thinking/cross-article-insights.md:14-14]().
2.  **Growth:** Adding complex orchestration (e.g., Anthropic's "Sprint" contract) [thinking/cross-article-insights.md:15-15]().
3.  **Pruning:** Removing obsolete constraints as model capabilities improve (e.g., removing "context reset" logic for newer models) [thinking/cross-article-insights.md:16-17]().
4.  **Obsolescence:** The harness becomes "dead weight" or is replaced by a platform-native "Meta-Harness" [thinking/cross-article-insights.md:18-18]().

**Harness Gardening Workflow**
```mermaid
stateDiagram-v2
    [*] --> Observation: Monitor Failures
    Observation --> Diagnosis: Root Cause Analysis
    Diagnosis --> Refinement: Update AGENTS.md / Linters
    Refinement --> Measurement: Validate Improvement
    Measurement --> Observation: Next Iteration
    Measurement --> Pruning: Remove Obsolete Rules
    Pruning --> Observation
```
*Sources: [works/harness-engineering-chinese-interpretation.md:102-104](), [thinking/cross-article-insights.md:22-22]()*

---

## 4. Cross-Cutting Insights: The Supply Chain Metaphor

The synthesis introduces a "Supply Chain" metaphor to explain why individual coding efficiency (PR volume) does not always translate to organizational throughput (DORA metrics).

| Manufacturing Supply Chain | AI Code Supply Chain | Harness Role |
|:---|:---|:---|
| Factory | Model | Production |
| Quality Control | Back-pressure (Lint/Tests) | Intercepting defects |
| Warehouse | Session/Context | Intermediate state persistence |
| Logistics | Orchestration (Harness) | Routing and task decomposition |
| Retail | Delivery (Merge/Deploy) | Final value realization |

**Insight:** Optimizing the "Factory" (coding speed) increases the burden on "Quality Control" (Review) and "Retail" (Integration). If PR volume increases by 98% but review time increases by 91%, the harness has merely moved the bottleneck [thinking/cross-article-insights.md:153-173]().

---

## 5. The Evaluation Achilles' Heel

Behavioral verification remains the "Elephant in the Room." While harnesses excel at structural and architectural enforcement, they struggle with functional correctness.

### The Three Dimensions of Regulation
1.  **Maintainability (High Maturity):** Linters, type checks, and style guides. Computationally cheap and deterministic [works/fowler-harness-engineering-full-translation.md:90-92]().
2.  **Architectural Fitness (Medium Maturity):** `ArchUnit` and dependency rules. Prevents structural drift [works/fowler-harness-engineering-full-translation.md:102-104]().
3.  **Behavioral Correctness (Low Maturity):** Verification of logic. Currently relies on AI-generated tests, which are often unreliable [works/fowler-harness-engineering-full-translation.md:110-122](), [thinking/cross-article-insights.md:88-90]().

**Model-Harness Co-evolution Loop**
```mermaid
graph LR
    subgraph "Loop of Dependency"
        M["Model Training"] -- "Adapts to" --> H["Specific Harness"]
        H -- "Designed for" --> M
        M -- "Upgrade" --> H_Old["Harness Obsolescence"]
        H_Old -- "Requires" --> H_New["Harness Redesign"]
        H_New -- "Re-aligns with" --> M_New["New Model"]
    end
```
*Sources: [thinking/cross-article-insights.md:60-64](), [works/harness-engineering-chinese-interpretation.md:116-120]()*

---

## 6. Implementation Strategy: Harnessability

Technical stack selection now involves "Harnessability"—how easily a system can be regulated by an agent.

### Case Study: Java/Spring Boot
Java provides a high "Harnessability Baseline" due to its dense computational sensors:
*   **Strong Typing:** Provides free, zero-cost sensors via the compiler [thinking/harnessability-and-java.md:26-26]().
*   **Convention over Configuration:** Spring Boot's "Starters" act as pre-defined "Harness Templates," reducing the variety the model must handle [thinking/harnessability-and-java.md:38-44]().
*   **Structural Enforcement:** `ArchUnit` allows for deterministic architectural sensors that are difficult to implement in dynamic languages like Python or JavaScript [thinking/harnessability-and-java.md:27-28]().

**Harnessability Stack Comparison**
```mermaid
quadrantChart
    title "Technology Selection for Agent-First Teams"
    x-axis "Low Computational Sensing" --> "High Computational Sensing"
    y-axis "Low Structural Guidance" --> "High Structural Guidance"
    quadrant-1 "Ideal for Autonomous Agents"
    quadrant-2 "Requires Heavy Custom Harness"
    quadrant-3 "High Risk / Human-Heavy"
    quadrant-4 "Strong Feedback / Weak Guidance"
    "Java / Spring Boot": [0.85, 0.80]
    "TypeScript / NestJS": [0.70, 0.60]
    "Python / FastAPI": [0.40, 0.50]
    "Vanilla JS": [0.20, 0.20]
```
*Sources: [thinking/harnessability-and-java.md:48-56](), [works/harness-engineering-chinese-interpretation.md:187-187]()*

---
**Sources:**
*   [works/harness-engineering-chinese-interpretation.md]()
*   [thinking/cross-article-insights.md]()
*   [works/fowler-harness-engineering-full-translation.md]()
*   [thinking/harnessability-and-java.md]()

---

# Page: Independent Analysis and Critical Thinking

# Independent Analysis and Critical Thinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/cross-article-insights.md](thinking/cross-article-insights.md)
- [thinking/harnessability-and-java.md](thinking/harnessability-and-java.md)
- [works/fowler-harness-engineering-full-translation.md](works/fowler-harness-engineering-full-translation.md)

</details>



The `thinking/` directory serves as the analytical and critical layer of the repository, moving beyond the "how-to" of Harness Engineering into the "why," the "what-if," and the "what's broken." While the `concepts/` and `works/` sections provide the foundational theory and translated research, this section hosts independent evaluations of the field's current state, identifies structural tensions, and explores language-specific advantages.

This page introduces the key open questions and critical frameworks explored in the thinking files, bridging the gap between theoretical ideals and practical engineering trade-offs.

### The Analytical Framework

The independent analysis in this repository categorizes the current state of the art into four distinct schools of thought, each identifying a different bottleneck in the agent-led development lifecycle.

| School | Core Claim | Primary Bottleneck |
| :--- | :--- | :--- |
| **Constraint School** | Better constraints lead to better outcomes. | Model unreliability in large solution spaces. |
| **Architectural School** | Decoupled, multi-agent architectures are the answer. | Monolithic design limiting scalability. |
| **Cybernetic School** | Systemic feedback loops (Guides + Sensors) are required. | Imbalance between pre-action guidance and post-action sensing. |
| **Skeptic School** | We might be solving the wrong problem. | Delivery bottlenecks exist outside of the coding phase. |

Sources: [thinking/cross-article-insights.md:26-49](), [works/fowler-harness-engineering-full-translation.md:86-89]()

---

### Key Explorations and Child Pages

#### 4.1 The Evaluation Problem: Behavioral Verification as the Achilles' Heel
This analysis addresses "the elephant in the room": while we can mechanically enforce code structure and style, verifying that an agent actually solved the business problem remains difficult. It explores why LLM self-evaluation often fails and why "back-pressure" mechanisms like linters only catch structural errors, not logic flaws.
*   **Key Concept:** The reliability gap between Maintainability Harnesses (strong) and Behavioral Harnesses (weak).
*   **For details, see [The Evaluation Problem: Behavioral Verification as the Achilles' Heel](#4.1).**
*   Sources: [thinking/evaluation-elephant-in-the-room.md:1-20](), [thinking/cross-article-insights.md:75-94]()

#### 4.2 Harnessability and Java: Language-Specific Harness Design
This section argues that technology selection should shift from "developer preference" to "Harnessability." It highlights why the Java/Spring Boot ecosystem offers a superior baseline for agents due to strong typing (free sensors) and "Convention over Configuration" (reduced variety).
*   **Key Concept:** Using Ashby's Law of Requisite Variety to evaluate why certain languages are easier for agents to navigate.
*   **For details, see [Harnessability and Java: Language-Specific Harness Design](#4.2).**
*   Sources: [thinking/harnessability-and-java.md:8-56](), [works/fowler-harness-engineering-full-translation.md:126-147]()

#### 4.3 Harness Engineering for Solo Developers
Harness Engineering is often framed as a strategy for elite teams (like OpenAI or Anthropic). This analysis scales these concepts down for the individual developer, contrasting "Vibe Coding" with a disciplined "Harness Mode" and defining the Minimum Viable Harness (MVH).
*   **Key Concept:** The transition from human-as-pilot to human-as-harness-designer in a solo context.
*   **For details, see [Harness Engineering for Solo Developers](#4.3).**
*   Sources: [thinking/harness-for-solo-developers.md:1-20](), [thinking/AGENTS.md:20-27]()

#### 4.4 Meta-Harness Tensions and Architectural Trade-offs
As managed agent services (like Claude Code or GitHub Copilot Workspace) emerge, a tension arises between local, repo-specific harnesses and global, vendor-provided "Meta-Harnesses." This section explores the trade-offs in cost, flexibility, and trust boundaries.
*   **Key Concept:** The Session/Harness/Sandbox architecture and the risk of "Digital Monoculture."
*   **For details, see [Meta-Harness Tensions and Architectural Trade-offs](#4.4).**
*   Sources: [thinking/meta-harness-tensions.md:1-18](), [thinking/cross-article-insights.md:135-151]()

---

### Bridging Theory and Code

The following diagrams illustrate how the abstract concepts of "Harnessability" and "Feedback Loops" manifest in the physical structure of the repository and the execution of agent tasks.

**Diagram 1: The Cybernetic Feedback Loop in Code**
This diagram maps the `Böckeler` framework (Guides/Sensors) to specific code entities used in the `practice/` demo.

```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        "PROMPT.md" --> "Human Intent"
    end

    subgraph "Code Entity Space (The Harness)"
        direction TB
        subgraph "Guides (Forward Control)"
            "AGENTS.md"["AGENTS.md (Context Map)"]
            "ralph.yml"["ralph.yml (Orchestration)"]
        end

        subgraph "Sensors (Feedback Control)"
            "pytest"["pytest (Behavioral Sensor)"]
            "ruff"["ruff (Structural Sensor)"]
        end
    end

    "Human Intent" -- "Input" --> "ralph.yml"
    "ralph.yml" -- "Injects" --> "AGENTS.md"
    "AGENTS.md" -- "Constrains" --> "Agent Action"
    "Agent Action" -- "Triggers" --> "ruff"
    "Agent Action" -- "Triggers" --> "pytest"
    "ruff" -- "Self-Correction Signal" --> "Agent Action"
    "pytest" -- "Back-pressure" --> "ralph.yml"
```
Sources: [works/fowler-harness-engineering-full-translation.md:28-48](), [thinking/harnessability-and-java.md:22-45]()

**Diagram 2: Harnessability Baseline Comparison**
This diagram shows how different language choices provide "free" harness components versus those that must be manually built.

```mermaid
graph LR
    subgraph "Java/Spring Stack"
        "J_Compiler"["Java Compiler (Type Sensor)"]
        "ArchUnit"["ArchUnit (Structural Sensor)"]
        "Spring_Conv"["Spring Conventions (Variety Reducer)"]
    end

    subgraph "Python/JS Stack"
        "P_Lint"["Ruff/ESLint (Optional Sensor)"]
        "P_Manual"["Manual AGENTS.md (Required Guide)"]
    end

    subgraph "Agent Success Rate"
        "High_Baseline"["High Harnessability"]
        "Low_Baseline"["Low Harnessability"]
    end

    "J_Compiler" --> "High_Baseline"
    "ArchUnit" --> "High_Baseline"
    "Spring_Conv" --> "High_Baseline"

    "P_Lint" --> "Low_Baseline"
    "P_Manual" --> "Low_Baseline"
```
Sources: [thinking/harnessability-and-java.md:48-56](), [works/fowler-harness-engineering-full-translation.md:126-129]()

### The Lifecycle of a Harness
Analysis reveals that a Harness is not a static artifact but a living entity with a lifecycle. As models evolve (e.g., moving from GPT-4 to GPT-4o), specific parts of a harness may become "dead weight" (redundant instructions) or require new "sensors" to handle new failure modes. This repository advocates for **Harness Gardening**—the continuous pruning and updating of the harness to match the underlying model's capabilities.

Sources: [thinking/cross-article-insights.md:8-23](), [thinking/AGENTS.md:16-19]()

---

# Page: The Evaluation Problem: Behavioral Verification as the Achilles' Heel

# The Evaluation Problem: Behavioral Verification as the Achilles' Heel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/evaluation-elephant-in-the-room.md](thinking/evaluation-elephant-in-the-room.md)
- [thinking/meta-harness-tensions.md](thinking/meta-harness-tensions.md)
- [works/anthropic-managed-agents-translation.md](works/anthropic-managed-agents-translation.md)

</details>



This page provides a technical deep dive into the "evaluation elephant in the room" within Harness Engineering. While mechanical enforcement can effectively guard code structure and style, verifying that an agent has actually solved a user's problem—behavioral correctness—remains the most significant challenge in the field. We explore the limitations of current sensor categories, the failure modes of LLM self-evaluation, and the pragmatic transition toward a Feedback Flywheel approach.

## The Three-Layer Verification Framework

Evaluation maturity in Harness Engineering is divided into three distinct layers, with reliability decreasing as we move from structural invariants to behavioral intent. This framework, popularized by Böckeler, categorizes sensors based on their computational vs. inferential nature.

| Layer | Focus | Reliability | Tools/Methods |
| :--- | :--- | :--- | :--- |
| **1. Maintainability** | Code structure, linting, types | **High** | Linter, Type Checkers, `ArchUnit` |
| **2. Architecture Fitness** | Dependency boundaries, SLOs | **Medium** | Fitness Functions, `OpenRewrite` |
| **3. Behavioral Correctness** | Logic, intent, user value | **Low** | LLM-as-Judge, Human Review, Unit Tests |

### Structural vs. Behavioral Tension
Mechanical enforcement (Concept 3) excels at Layer 1. For instance, using custom linters to embed fix instructions allows agents to self-correct structural errors [thinking/evaluation-elephant-in-the-room.md:42-46](). However, Layer 3 is "the elephant in the room" because structural success (compilation, passing tests) does not guarantee functional correctness [thinking/evaluation-elephant-in-the-room.md:10-16]().

Sources: [thinking/evaluation-elephant-in-the-room.md:38-60](), [thinking/AGENTS.md:12-20]()

## The Failure of Self-Evaluation and Separated Evaluators

A core tenet of Harness Engineering is the use of sensors to provide feedback. However, when the sensor is another LLM (Inferential Sensor), several failure modes emerge.

### 1. The Self-Adulation Bias
Agents tend to over-praise their own work, even when quality is mediocre [thinking/evaluation-elephant-in-the-room.md:65-66](). This necessitates a "Separated Evaluator" pattern.

### 2. The Separated Evaluator Pattern (Anthropic Model)
In the Anthropic managed agents' research, a `Generator` and an `Evaluator` negotiate a "Sprint Contract" (definition of done) [thinking/evaluation-elephant-in-the-room.md:75-78]().
*   **Mechanism:** The `Evaluator` uses tools like the Playwright MCP to interact with the running application to verify behavior [thinking/evaluation-elephant-in-the-room.md:77-78]().
*   **Limitation:** This is effective for interactive UIs but struggles with internal data pipelines or complex algorithmic logic [thinking/evaluation-elephant-in-the-room.md:80-81]().

### 3. The "Test Pass" Fallacy
As demonstrated in the `lalitm` case study, an agent can produce 500+ passing tests while the underlying architectural design remains fundamentally flawed [thinking/evaluation-elephant-in-the-room.md:63-64](). Tests verify "what the agent thinks is right," not necessarily "what the user needs" [thinking/evaluation-elephant-in-the-room.md:67-68]().

### Evaluation Data Flow: Generator vs. Evaluator
The following diagram illustrates the separation of concerns between the Brain (Generator) and the Hands (Sandbox/Tools) mediated by a Session Log.

**Title: Decoupled Evaluation Architecture**
```mermaid
graph TD
  subgraph "Harness_Environment"
    A["Brain_Generator"] -- "emitEvent(id, event)" --> B["Session_Log_Store"]
    C["Evaluator_Agent"] -- "getEvents(id)" --> B
  end

  subgraph "Execution_Sandbox"
    D["execute(name, input)"] -- "Tool Output" --> A
    D -- "State Changes" --> E["App_Runtime"]
  end

  C -- "Playwright_MCP_Call" --> E
  C -- "Score/Feedback" --> A
  
  style B stroke-dasharray: 5 5
```
Sources: [works/anthropic-managed-agents-translation.md:37-43](), [thinking/evaluation-elephant-in-the-room.md:75-84]()

## Pragmatic Solutions: Mutation Testing and the Feedback Flywheel

Since perfect pre-evaluation is impossible due to Ashby’s Law (a regulator must have as much variety as the system it regulates), two pragmatic approaches emerge.

### Mutation Testing
Böckeler suggests mutation testing to verify the quality of the sensors themselves [thinking/evaluation-elephant-in-the-room.md:85-87](). By randomly modifying code, we can see if the existing test suite (the sensors) actually catches the "bugs." If the tests still pass, the harness is blind [thinking/evaluation-elephant-in-the-room.md:87-89]().

### The Feedback Flywheel
The most reliable path is the "Feedback Flywheel":
1.  **Observe Failure:** Capture real-world agent errors.
2.  **Diagnose Root Cause:** Determine if the failure was a Guide (prompt) or Sensor (test) issue.
3.  **Systemic Fix:** Update the harness (e.g., add a new linter rule or update `AGENTS.md`).
4.  **Verify & Iterate:** Measure the improvement in subsequent runs.

This approach accepts that failures will happen but ensures the system "recovers" into a more robust state [thinking/evaluation-elephant-in-the-room.md:91-95]().

Sources: [thinking/evaluation-elephant-in-the-room.md:85-98](), [thinking/meta-harness-tensions.md:23-38]()

## Reliability Framework for Harness Engineering

The effectiveness of a harness is directly proportional to the clarity of requirements and the "testability" of the output.

| Requirement Clarity | Testability | Harness Reliability | Typical Scenario |
| :--- | :--- | :--- | :--- |
| Clear | High | **High** | CRUD APIs, Data Transformation |
| Clear | Low | **Medium** | Visual UI Design, UX Flow |
| Vague | High | **Medium** | Exploratory Prototyping |
| Vague | Low | **Low** | High-level Architecture, Security Audits |

In low-reliability scenarios, the "Human-in-the-loop" remains the only viable sensor for behavioral correctness [thinking/evaluation-elephant-in-the-room.md:119-126]().

### Bridging Natural Language Intent to Code Sensors
This diagram maps how human intent (Natural Language Space) is translated into mechanical constraints (Code Entity Space) and where the "Evaluation Gap" exists.

**Title: Intent Translation and the Evaluation Gap**
```mermaid
graph LR
  subgraph "Natural_Language_Space"
    Intent["User Requirement"]
    Contract["Sprint Contract/DONE"]
  end

  subgraph "Code_Entity_Space"
    AGENTS_MD["AGENTS.md (Guides)"]
    Tests["pytest/Unit Tests"]
    Linter["Custom Linter (Sensors)"]
    ArchUnit["ArchUnit Rules"]
  end

  Intent -- "Refinement" --> Contract
  Contract -- "Codification" --> AGENTS_MD
  AGENTS_MD -- "Mechanical Enforcement" --> Linter
  AGENTS_MD -- "Structural Sensing" --> ArchUnit
  
  Intent -. "The Evaluation Gap" .-> Tests
  
  style Intent stroke-width:4px
```
Sources: [thinking/evaluation-elephant-in-the-room.md:115-128](), [thinking/meta-harness-tensions.md:11-21](), [thinking/AGENTS.md:1-10]()

---

# Page: Harnessability and Java: Language-Specific Harness Design

# Harnessability and Java: Language-Specific Harness Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/cross-article-insights.md](thinking/cross-article-insights.md)
- [thinking/harnessability-and-java.md](thinking/harnessability-and-java.md)
- [works/fowler-harness-engineering-full-translation.md](works/fowler-harness-engineering-full-translation.md)

</details>



This page explores the concept of **Harnessability**—the structural suitability of a codebase to be governed by an AI agent—with a specific focus on why the Java and Spring Boot ecosystem provides a high-performance baseline for Harness Engineering. It synthesizes insights from Birgitta Böckeler’s cybernetic framework and cross-article analysis to explain how language choice impacts agent reliability and autonomy.

## Purpose and Scope

As teams shift from "Human-as-Pilot" to "Human-as-Harness-Designer," the selection of technology stacks is no longer just about developer preference; it is about **Harnessability**. This page analyzes the "Computational Sensors" and "Structural Guides" inherent in Java/Spring, compares them to dynamic languages like Python/TypeScript, and discusses the implications for agent-first development teams.

---

## The Concept of Harnessability

Harnessability is the degree to which a system's environment provides "Ambient Affordances"—structural properties that make the system readable, navigable, and processable for an agent [works/fowler-harness-engineering-full-translation.md:130-133](). Not all codebases are equally steerable; a system with weak typing and blurry boundaries lacks the "hooks" necessary to attach mechanical sensors.

### The Cybernetic Governor Model
In Harness Engineering, the harness acts as a **Cybernetic Governor**, regulating the codebase toward a desired state using two primary mechanisms:

1.  **Guides (Feed-forward):** Anticipate unwanted behavior and guide the agent before it acts (e.g., `AGENTS.md`, Project Templates).
2.  **Sensors (Feedback):** Observe the agent's output and trigger self-correction (e.g., Linters, Unit Tests, ArchUnit).

Sources: [works/fowler-harness-engineering-full-translation.md:30-36](), [works/fowler-harness-engineering-full-translation.md:87-88]()

---

## Java/Spring: The High-Harnessability Baseline

Java and Spring Boot provide a dense layer of "free" computational controls that must be manually constructed in other ecosystems. This reduces the "Variety" (per Ashby's Law) that the harness must manage.

### Structural Comparison: Java vs. Dynamic Languages

| Category | Java/Spring Affordance | Impact on Agent | Python/JS Equivalent |
| :--- | :--- | :--- | :--- |
| **Type Safety** | Strong, Static Typing [thinking/harnessability-and-java.md:26]() | Immediate feedback on interface mismatches. | Optional (mypy/TS), often bypassed. |
| **Architecture** | ArchUnit [thinking/harnessability-and-java.md:27]() | Enforces layer boundaries mechanically. | No direct equivalent. |
| **Abstraction** | Spring Starters [thinking/harnessability-and-java.md:39]() | Removes boilerplate; agent focuses on logic. | Manual dependency selection. |
| **Consistency** | Convention over Configuration [thinking/harnessability-and-java.md:40]() | Reduces the search space for the agent. | High variety of patterns. |
| **Observability** | Spring Actuator [thinking/harnessability-and-java.md:42]() | Built-in runtime sensors for feedback. | Manual instrumentation. |

### Diagram: Java Harnessability Stack
The following diagram illustrates how Java's native features serve as the foundation for a multi-layered harness.

```mermaid
graph TD
    subgraph "User Harness (Custom)"
        A["AGENTS.md (Inferential Guide)"]
        B["AI Code Review (Inferential Sensor)"]
        C["Mutation Testing (Behavioral Sensor)"]
    end

    subgraph "Java/Spring Baseline (Computational)"
        D["Java Compiler (Type Sensor)"]
        E["ArchUnit (Structural Sensor)"]
        F["Spring Starters (Structural Guide)"]
        G["Spring Security (Security Guide)"]
    end

    subgraph "System of Record"
        H["Source Code (Java/Spring)"]
    end

    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
```
Sources: [thinking/harnessability-and-java.md:48-56](), [works/fowler-harness-engineering-full-translation.md:22]()

---

## Implementation Detail: Sensors and Guides

### Computational Sensors: ArchUnit and Typing
Java's greatest harnessability asset is the density of its **Computational Sensors**. These are deterministic, fast, and reliable [works/fowler-harness-engineering-full-translation.md:42](). 

- **Type Checking:** Acts as a 24/7 sensor that prevents an entire class of "hallucinated" API calls.
- **ArchUnit:** Allows the harness designer to write tests that fail if an agent attempts to call a `Controller` from a `Repository`, enforcing architectural integrity without human intervention [thinking/harnessability-and-java.md:27-28]().

### Structural Guides: Convention over Configuration
Spring Boot utilizes "Convention over Configuration" to implement **Variety Reduction** (Ashby's Law). By limiting the ways a web service can be structured, the harness reduces the "search space" the agent must navigate [works/fowler-harness-engineering-full-translation.md:142-145]().

- **Spring Initializr:** Functions as a primitive **Harness Template**, providing a standardized topology (API, Event Processor, etc.) that the agent recognizes [thinking/harnessability-and-java.md:38-40]().

### Data Flow: The Feedback Loop
When an agent (e.g., `Claude Code`) modifies a Java file, the harness executes a feedback loop:

```mermaid
sequenceDiagram
    participant Agent as "Coding Agent (e.g. Claude)"
    participant FS as "File System (.java)"
    participant Sensor as "Computational Sensors (javac, ArchUnit, JUnit)"
    participant Human as "Human Designer"

    Agent->>FS: Writes code change
    FS->>Sensor: Triggers Build/Test
    alt Failure
        Sensor->>Agent: Returns Error + Fix Instructions
        Agent->>FS: Self-corrects and retries
    else Success
        Sensor->>Human: PR Ready for Review
    end
```
Sources: [works/fowler-harness-engineering-full-translation.md:30-36](), [thinking/cross-article-insights.md:90]()

---

## Challenges and Counter-Arguments

While Java offers high harnessability, it introduces specific "Agent Friction":
1.  **Verbosity:** Java's boilerplate can consume significant context window space, though agents are generally more patient with verbosity than humans [thinking/harnessability-and-java.md:73]().
2.  **Annotation Magic:** Features like `@Transactional` are behaviorally opaque; an agent might see the code but not understand the runtime proxy behavior [thinking/harnessability-and-java.md:75]().
3.  **Legacy Gravity:** Java is often associated with high technical debt. The "Harness Paradox" states that the systems most in need of a harness are often the hardest to build one for [works/fowler-harness-engineering-full-translation.md:134](), [thinking/harnessability-and-java.md:77]().

---

## Strategic Implications for Technology Selection

The emergence of Harness Engineering suggests a shift in how teams select their tech stacks:

- **From Developer Preference to Agent-First:** Teams may choose Java/Spring not because humans love the syntax, but because the **Harnessability Baseline** is higher, allowing for more autonomous agent operation [thinking/harnessability-and-java.md:83-85]().
- **Harness Templates as the New Service Templates:** Organizations will likely move from simple "Service Templates" to "Harness Templates"—pre-configured sets of Guides and Sensors that constrain agents to a specific, safe topology [works/fowler-harness-engineering-full-translation.md:138-140]().
- **Efficiency Paradox:** High harnessability allows teams to use "weaker" (cheaper) models to achieve results that would require "stronger" (expensive) models in a low-harnessability environment like vanilla Python [thinking/harnessability-and-java.md:89]().

Sources: [thinking/harnessability-and-java.md:81-90](), [works/fowler-harness-engineering-full-translation.md:138-145]()

---

# Page: Harness Engineering for Solo Developers

# Harness Engineering for Solo Developers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/harness-for-solo-developers.md](thinking/harness-for-solo-developers.md)

</details>



This page examines the application of Harness Engineering principles specifically for individual developers. While the original OpenAI framework was developed within an elite team context (3 to 7 people, ~1,500 PRs), solo developers face unique constraints in feedback loops, cognitive load, and budget. This analysis explores how the six core concepts must be adapted, downgraded, or emphasized to create a "Minimum Viable Harness" for the independent engineer.

## The Core Tension: Elite Teams vs. Solo Reality

The original OpenAI experiment assumed a "greenfield" environment with top-tier internal models (Codex) and zero manual coding as a strict constraint [thinking/harness-for-solo-developers.md:10-15](). For a solo developer, the primary bottleneck is not agent throughput, but the human's ability to review and maintain a mental model of the generated code [thinking/harness-for-solo-developers.md:31-32]().

| Dimension | OpenAI Elite Team | Solo Developer Reality |
| :--- | :--- | :--- |
| **Feedback** | Team members provide peer review and safety nets | Only the developer (often fatigued) provides feedback |
| **Concurrency** | High; multiple agents working in parallel | Low; usually single-threaded execution |
| **Legacy Code** | None (started from empty repo) | Often exists; must integrate with upstream/legacy |
| **Budget** | Virtually unlimited | Fixed (e.g., $200/month for commercial APIs) |

Sources: [thinking/harness-for-solo-developers.md:20-30]()

## Adaptation of the Six Core Concepts

For the solo developer, the six concepts of Harness Engineering fall into three categories: directly applicable, requiring "downgrades" (simplification), or requiring a complete rethink.

### 1. Directly Applicable (High Priority)
*   **Repo as System of Record (Concept 1):** Even more critical for individuals. Without team members to talk to, the repository is the only way to bridge the "context gap" when returning to a project after a break [thinking/harness-for-solo-developers.md:41-43]().
*   **Map Not Manual (Concept 2):** Using `AGENTS.md` for progressive disclosure remains the most efficient way to guide agents without blowing the context window [thinking/harness-for-solo-developers.md:49-52]().

### 2. Requiring Downgrades (Simplification)
*   **Entropy Management (Concept 3):** Instead of automated "Garbage Collection Agents" scanning for deviations, the solo developer uses a **Refactoring Discipline**—manually asking "is this code ugly?" after every major generation batch [thinking/harness-for-solo-developers.md:73-75]().
*   **Throughput Changes Merge (Concept 5):** Speed of merging is less important than quality. The "downgrade" here is to prioritize **rapid iteration over perfection** while maintaining strict manual review [thinking/harness-for-solo-developers.md:67-70]().

### 3. Requiring a Rethink
*   **Agent Readability (Concept 4):** For a solo dev, technology choice isn't just about "boring" AI-friendly tech; it's about the developer's own needs (e.g., choosing Rust for performance). The strategy shifts to using **standard idioms** within that tech stack so the AI stays within its high-confidence training data [thinking/harness-for-solo-developers.md:86-91]().

Sources: [thinking/harness-for-solo-developers.md:35-92](), [README.md:32-81]()

## Case Study: Syntaqlite (lalitm)

Lalit Maganti's work on `syntaqlite` provides a practical case study of transitioning from "Vibe-Coding" to "Harness Mode" as a solo developer [thinking/harness-for-solo-developers.md:105-108]().

### The Vibe-Coding vs. Harness-Mode Contrast

The following diagram illustrates the data flow and control shift between the failed "Vibe" approach and the successful "Harness" approach.

**Transition from Vibe-Coding to Harness Engineering**
```mermaid
graph TD
    subgraph VibeCoding ["Vibe-Coding (Month 1: Failure)"]
        V_Human["Human (Vibe)"] -- "High-level Intent" --> V_Agent["AI Agent"]
        V_Agent -- "Writes Implementation" --> V_Repo["Spaghetti Codebase"]
        V_Agent -- "Makes Design Decisions" --> V_Repo
        V_Repo -- "Loss of Mental Model" --> V_Human
    end

    subgraph HarnessMode ["Harness Mode (Month 2: Success)"]
        H_Human["Human (Designer)"] -- "Design Decisions (AGENTS.md)" --> H_Harness["The Harness"]
        H_Harness -- "Mechanical Constraints" --> H_Agent["AI Agent"]
        H_Agent -- "Implementation" --> H_Repo["Clean Codebase"]
        H_Repo -- "Linter/Tests" --> H_Harness
        H_Human -- "Review & Refactor" --> H_Repo
    end
```
Sources: [thinking/harness-for-solo-developers.md:94-111]()

### Key Implementation Entities in Solo Harnessing

Lalitm's success relied on reclaiming decision-making power and using specific files as "sensors" and "guides."

| Code Entity / Practice | Role in Harness | Purpose |
| :--- | :--- | :--- |
| `AGENTS.md` | **Guide** | Defines project structure and "No-Go" zones [thinking/harness-for-solo-developers.md:120]() |
| `CLAUDE.md` | **Context** | Runtime memory for the specific agent session [thinking/harness-for-solo-developers.md:80]() |
| `DECISIONS.md` | **Record** | Log of why Choice A was picked over Choice B [thinking/harness-for-solo-developers.md:127]() |
| `Custom Linters` | **Sensor** | Automated enforcement of architectural boundaries [README.md:53-55]() |

Sources: [thinking/harness-for-solo-developers.md:98-103](), [thinking/harness-for-solo-developers.md:120-130]()

## Minimum Viable Harness (MVH)

For an individual, a full multi-agent orchestration is often overhead. The MVH focuses on the human-agent interface.

### MVH Architectural Flow
This diagram maps the interaction between the human designer and the agent using the minimal set of required files.

**Solo Developer MVH Data Flow**
```mermaid
flowchart LR
    subgraph HumanSpace ["Natural Language Space"]
        Intent["Human Intent"]
        Design["Design Decisions"]
    end

    subgraph HarnessSpace ["The Harness (Code Entity Space)"]
        AM["AGENTS.md (Guide)"]
        Tests["pytest/cargo test (Sensor)"]
        Lints["clippy/eslint (Sensor)"]
    end

    subgraph AgentSpace ["Execution Space"]
        Agent["AI Agent (e.g. Claude Code)"]
    end

    Intent --> Design
    Design --> AM
    AM --> Agent
    Agent --> Code["Source Code"]
    Code --> Tests
    Code --> Lints
    Tests -- "Failure Signal" --> Agent
    Lints -- "Lint Error" --> Agent
    Code -- "Readability" --> HumanSpace
```

### Required Components for MVH
1.  **AGENTS.md (≤ 60 lines):** Defines the "Map" of the repository [thinking/harness-for-solo-developers.md:49-51]().
2.  **Design-First Rhythm:** Thinking through the architecture before prompting [thinking/harness-for-solo-developers.md:122-123]().
3.  **Mechanical Feedback:** Basic test suites and linters that provide "error-to-fix" instructions [README.md:53-55]().
4.  **Refactoring Discipline:** A scheduled "manual entropy check" to prevent the codebase from becoming unreadable [thinking/harness-for-solo-developers.md:73-75]().

Sources: [thinking/harness-for-solo-developers.md:114-130](), [README.md:43-47]()

---

# Page: Meta-Harness Tensions and Architectural Trade-offs

# Meta-Harness Tensions and Architectural Trade-offs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/meta-harness-tensions.md](thinking/meta-harness-tensions.md)
- [works/anthropic-managed-agents-translation.md](works/anthropic-managed-agents-translation.md)

</details>



This page explores the architectural evolution from tactical, granular harness design to the "Meta-Harness" paradigm introduced by managed agent services. It analyzes the five core tensions between self-hosted, hand-tuned harnesses and managed black-box infrastructures, focusing on how decoupling components shifts the engineering burden from implementation to interface design.

## The Meta-Harness Shift: Decoupling Brain, Hands, and Session

The Meta-Harness architecture, as proposed in managed service models, moves away from monolithic agent containers. Instead, it virtualizes the agent's components into three distinct interfaces: the **Session** (event log), the **Harness** (orchestration loop), and the **Sandbox** (execution environment) [works/anthropic-managed-agents-translation.md:22-25]().

### Architectural Decoupling Data Flow

The following diagram illustrates the transition from "Pet" containers (where harness and sandbox are coupled) to "Cattle" infrastructure (where they are decoupled and stateless).

**Diagram: Decoupled Agent Architecture (Brain vs. Hands)**

```mermaid
graph TD
    subgraph "Managed_Meta_Harness_Environment"
        A["Harness_Service (The Brain)"] 
        B["Session_Log (Event Store)"]
        C["Sandbox_Pool (The Hands)"]
        D["MCP_Proxy (Security Boundary)"]
    end

    subgraph "External_Resources"
        E["VPC_Resources"]
        F["Git_Remote"]
    end

    A -- "1. wake(sessionId)" --> B
    A -- "2. getEvents(id)" --> B
    A -- "3. execute(name, input)" --> C
    C -- "4. tool_result" --> A
    A -- "5. emitEvent(id, event)" --> B
    
    A -- "6. OAuth_Token_Request" --> D
    D -- "7. Secure_API_Call" --> E
    C -- "8. Clone/Push (Local_Remote)" --> F

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```
Sources: [works/anthropic-managed-agents-translation.md:36-47](), [works/anthropic-managed-agents-translation.md:52-57]()

## The Five Strategic Tensions

The transition to a Meta-Harness introduces five critical tensions that challenge established Harness Engineering practices.

### 1. Tactical Optimization vs. Strategic Obsolescence
Traditional Harness Engineering emphasizes granular control via files like `AGENTS.md` and custom linters [thinking/meta-harness-tensions.md:13-14](). However, as models improve, specific harness features (like manual context resets) can become "dead weight" [works/anthropic-managed-agents-translation.md:16-17]().
*   **Tension:** Does investing in complex, model-specific harnesses yield a high enough ROI if the next model update renders those optimizations obsolete? [thinking/meta-harness-tensions.md:17-19]()

### 2. Context Trimming vs. Infinite Session Logs
Frameworks like LangChain use deterministic "compaction" and "trimming" to manage context rot [thinking/meta-harness-tensions.md:25-26](). Meta-Harnesses instead store everything in a `Session_Log` and use `getEvents()` to slice context [works/anthropic-managed-agents-translation.md:54-55]().
*   **Tension:** Slicing context relies on the model's ability to identify relevant history. If the model fails to select correctly, the "infinite log" approach degrades into a "dump everything" strategy that increases noise [thinking/meta-harness-tensions.md:29-30]().

### 3. Cognitive Load in Multi-Environment "Hands"
Managed agents aim to control "multiple hands" (multiple sandboxes/tools) simultaneously [works/anthropic-managed-agents-translation.md:66-68]().
*   **Tension:** While infrastructure performance (TTFT) improves by ~60-90% through decoupling [works/anthropic-managed-agents-translation.md:64-64](), the cognitive burden on the model increases. Maintaining mental models for multiple environments may trigger "context anxiety" even if the physical infrastructure is ready [thinking/meta-harness-tensions.md:49-51]().

### 4. Security Boundary Shifts
By moving tokens out of the sandbox and into a `vault` or `MCP_Proxy`, the attack surface shifts [works/anthropic-managed-agents-translation.md:46-47]().
*   **Tension:** Security is no longer about preventing sandbox escapes, but about auditing the `execute(name, input)` interface. If an agent is tricked into a malicious `provision({resources})` call, the isolation of the sandbox becomes irrelevant [thinking/meta-harness-tensions.md:59-64]().

### 5. Cost vs. Flexibility
Managed architectures require significant infrastructure: persistent logs, proxies, and vaulting services [thinking/meta-harness-tensions.md:78-79]().
*   **Tension:** For small teams, a Meta-Harness may be "over-engineering." The cost of maintaining a multi-brain/multi-hands architecture might exceed the savings in developer time [thinking/meta-harness-tensions.md:80-82]().

## Implementation Comparison: Granular vs. Meta

| Feature | Granular Harness (Tactical) | Meta-Harness (Strategic) |
| :--- | :--- | :--- |
| **Context Management** | Heuristic (Compaction/Trimming) | Retrieval (`getEvents()` Slicing) |
| **Persistence** | In-container state (Pet) | External Session Log (Cattle) |
| **Security** | Scoped Env Vars in Sandbox | MCP Proxy + Vault Isolation |
| **Scaling** | One Container per Session | Stateless Harness + JIT Sandbox |
| **Philosophy** | Model + Specific Harness | Harness as Replaceable Infrastructure |

Sources: [works/anthropic-managed-agents-translation.md:24-30](), [thinking/meta-harness-tensions.md:13-16](), [thinking/meta-harness-tensions.md:25-28]()

## Trust Boundaries and Interface Contracts

In the Meta-Harness model, the primary engineering artifact is no longer the prompt, but the **Interface Contract**. The harness becomes a stateless orchestrator that must survive crashes by re-reading the session log via `wake(sessionId)` [works/anthropic-managed-agents-translation.md:42-43]().

**Diagram: Interface Contracts in Meta-Harness Engineering**

```mermaid
classDiagram
    class SessionService {
        +getSession(id)
        +emitEvent(id, event)
        +getEvents(id, slice_params)
    }
    class HarnessOrchestrator {
        +wake(sessionId)
        +runLoop()
        +handleFailure()
    }
    class SandboxEnvironment {
        +provision(resources)
        +execute(tool_name, input)
    }
    class SecurityProxy {
        +authorize(sessionId, tool_call)
        +fetchCredentials(vault_id)
    }

    HarnessOrchestrator --> SessionService : "State Recovery"
    HarnessOrchestrator --> SandboxEnvironment : "Execution"
    HarnessOrchestrator --> SecurityProxy : "Credential Resolution"
```
Sources: [works/anthropic-managed-agents-translation.md:40-47](), [works/anthropic-managed-agents-translation.md:54-56]()

## Summary of Trade-offs

The Meta-Harness represents a shift from "designing a harness" to "designing a system that accommodates many harnesses" [works/anthropic-managed-agents-translation.md:74-76](). While it solves infrastructure problems like TTFT and state persistence, it leaves open the "Evaluation Elephant" [thinking/AGENTS.md:19-19](): whether the model's cognitive ability can actually manage the increased complexity of decoupled, multi-environment tasks [thinking/meta-harness-tensions.md:94-95]().

Sources: [thinking/meta-harness-tensions.md:86-87](), [works/anthropic-managed-agents-translation.md:74-78]()

---

# Page: Practice: The Ralph Demo

# Practice: The Ralph Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [practice/01-ralph-demo/README.md](practice/01-ralph-demo/README.md)
- [practice/AGENTS.md](practice/AGENTS.md)

</details>



This section covers the practical application of Harness Engineering principles through hands-on experiments. It focuses on validating theoretical concepts—such as the **Feedback Flywheel**, **Mechanical Enforcement**, and **Agent Readability**—within real-world development workflows.

The primary case study features the **Ralph Orchestrator**, an open-source implementation of the Harness Engineering methodology, used to automate the end-to-end lifecycle of a software task.

## The practice/ Directory Structure

The `practice/` directory serves as a laboratory for testing agent-centric development patterns. Each experiment is designed to minimize human intervention, shifting the human role from "pilot" (writing code) to "harness designer" (writing constraints and prompts).

| File/Directory | Purpose |
|:---|:---|
| `practice/AGENTS.md` | Navigation map and guidance for agents operating within the practice directory. [practice/AGENTS.md:1-22]() |
| `practice/01-ralph-demo/` | Contains the Ralph Orchestrator experiment, including configuration and generated outputs. [practice/01-ralph-demo/README.md:1-184]() |

Sources: [practice/AGENTS.md:1-22](), [practice/01-ralph-demo/README.md:1-184]()

## Ralph Orchestrator Experiment

The Ralph experiment demonstrates a complete orchestration loop where a human provides only a high-level task description in `PROMPT.md`, and the agent system executes the plan through a multi-stage "Hat" system.

### The "Hat" System Logic
The experiment utilizes four distinct agent roles (Hats) to ensure separation of concerns and mechanical validation:

1.  **Planner**: Decomposes `PROMPT.md` into actionable tasks and writes them to a `scratchpad.md`. [practice/01-ralph-demo/README.md:72-72]()
2.  **Builder**: Implements the logic (e.g., `wc.py`) and the corresponding tests (`test_wc.py`) using a TDD approach. [practice/01-ralph-demo/README.md:73-73]()
3.  **Critic**: Independently re-runs tests and performs manual CLI verification to ensure the Builder's output meets the requirements. [practice/01-ralph-demo/README.md:74-74]()
4.  **Finalizer**: Confirms all objectives are met and emits the `LOOP_COMPLETE` signal to terminate the process. [practice/01-ralph-demo/README.md:75-75]()

### Mapping Code Entities to Harness Concepts

The following diagram illustrates how the files and signals in the Ralph demo bridge the gap between human intent and autonomous execution.

**Diagram: Ralph Orchestration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Human Input)"
        A["PROMPT.md"] -- "Defines Task" --> B["ralph.yml"]
    end

    subgraph "Code Entity Space (The Harness)"
        B -- "Configures Loop" --> C["Ralph CLI"]
        C -- "Iteration 1: Planner" --> D["scratchpad.md"]
        D -- "Iteration 2: Builder" --> E["wc.py"]
        D -- "Iteration 2: Builder" --> F["test_wc.py"]
        F -- "Backpressure (pytest)" --> G["Critic"]
        G -- "Iteration 4: Finalizer" --> H["LOOP_COMPLETE"]
    end

    subgraph "Harness Engineering Concept"
        A -.-> I["Repo as System of Record"]
        F -.-> J["Mechanical Enforcement"]
        D -.-> K["Persistent Memory"]
        H -.-> L["Humans Steer, Agents Execute"]
    end
```
Sources: [practice/01-ralph-demo/README.md:32-58](), [practice/01-ralph-demo/README.md:154-171](), [practice/01-ralph-demo/README.md:175-184]()

For a detailed breakdown of the installation, configuration, and step-by-step iteration logs, see **[Ralph Orchestrator Experiment: End-to-End Walkthrough](#5.1)**.

## Non-Code Practice: Translation as Harness

Harness Engineering principles are not limited to software development. The repository includes a case study on applying these concepts to a complex translation project involving 11 technical articles.

*   **EXTEND.md as AGENTS.md**: Using directory-level instructions to guide translation agents.
*   **Glossary as Linter**: Implementing a terminology check to ensure consistency across articles, acting as a "sensor" for linguistic quality.
*   **Multi-Agent Coordination**: Using a five-stage pipeline (Chunking → Translation → Review → Polish → Assembly) to manage entropy in long-form content.

For details on the lessons learned regarding cross-model critique and format post-processing, see **[Translation as Harness: A Non-Code Practice Case](#5.2)**.

## Summary of Practice Outcomes

The practice sessions validate that a well-designed harness significantly reduces the cognitive load on the human operator while increasing the reliability of agentic output.

| Concept Validated | Code Entity / Mechanism | Result |
|:---|:---|:---|
| **Backpressure Gating** | `pytest` in `test_wc.py` | Builder was forced to fix a character count bug before the Critic would accept the PR. [practice/01-ralph-demo/README.md:158-161]() |
| **Persistent Memory** | `scratchpad.md` | Enabled the Finalizer to verify requirements without re-reading the entire chat history. [practice/01-ralph-demo/README.md:149-151]() |
| **System of Record** | `PROMPT.md` | Eliminated "hallucinated requirements" by anchoring the agent to a versioned file. [practice/01-ralph-demo/README.md:45-58]() |

Sources: [practice/01-ralph-demo/README.md:149-184]()

---

# Page: Ralph Orchestrator Experiment: End-to-End Walkthrough

# Ralph Orchestrator Experiment: End-to-End Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concepts/04-agent-readability.md](concepts/04-agent-readability.md)
- [concepts/05-throughput-changes-merge.md](concepts/05-throughput-changes-merge.md)
- [practice/01-ralph-demo/README.md](practice/01-ralph-demo/README.md)

</details>



This page provides a detailed technical walkthrough of a controlled experiment using the Ralph Orchestrator to implement a CLI tool. It demonstrates the practical application of Harness Engineering principles, specifically the "Hat System" (multi-agent role-playing), persistent memory via disk-based state, and backpressure gating through automated testing.

## Overview and Setup

The experiment aims to validate the "Ralph Wiggum Loop" — a high-throughput orchestration cycle where agents plan, build, and critique code until a defined completion signal is emitted. The task is to create a Python-based CLI word counter (`wc.py`) with a corresponding test suite (`test_wc.py`).

### Environment Configuration
The orchestration environment is defined by `ralph.yml`, which establishes the "System of Record" for the agent's runtime parameters.

| Component | Specification |
| :--- | :--- |
| **Orchestrator** | Ralph Orchestrator v2.8.1 |
| **Model (Backend)** | Claude Opus (via `claude-opus-4-6`) |
| **Hat Collection** | `builtin:code-assist` |
| **Gating Mechanism** | Pytest + Regex-based Loop Termination |

### The Human Role: PROMPT.md
In this harness-driven workflow, the human does not write code. The sole human input is the `PROMPT.md` file, which defines the objective and the success criteria.

**Key Requirements from PROMPT.md:**
1. **Functionality**: Count lines, words, and characters.
2. **Interface**: Formatted table output.
3. **Verification**: Include `test_wc.py` using `pytest`.
4. **Termination**: Emit `LOOP_COMPLETE` only when all tests pass.

Sources: [practice/01-ralph-demo/README.md:1-58]()

## The Four-Iteration Hat Cycle

The Ralph Orchestrator executes a state-machine loop where the agent assumes different "Hats" (roles) in each iteration. This prevents "context rot" and ensures that the agent focuses on specific engineering constraints (e.g., planning vs. implementation vs. quality assurance).

### Orchestration Data Flow
The following diagram illustrates how the `ralph run` command orchestrates the transition between different agent states and the file system.

**Diagram: Ralph Orchestration State Machine**
```mermaid
graph TD
    subgraph "Natural Language Space (Human Input)"
        P["PROMPT.md"]
    end

    subgraph "Code Entity Space (The Harness)"
        RY["ralph.yml"]
        SP[".ralph/agent/scratchpad.md"]
        WC["wc.py"]
        TWC["test_wc.py"]
    end

    subgraph "Agent Hat Cycle (The Loop)"
        Planner["Planner Hat"]
        Builder["Builder Hat"]
        Critic["Critic Hat"]
        Finalizer["Finalizer Hat"]
    end

    P --> Planner
    RY --> Planner
    Planner -- "Decomposes Task" --> SP
    SP --> Builder
    Builder -- "Writes Code" --> WC
    Builder -- "Writes Tests" --> TWC
    TWC -- "Pytest (Backpressure)" --> Builder
    Builder -- "Success" --> Critic
    Critic -- "Independent Verification" --> SP
    SP --> Finalizer
    Finalizer -- "LOOP_COMPLETE" --> Exit["Exit Loop"]
```
Sources: [practice/01-ralph-demo/README.md:60-75](), [concepts/05-throughput-changes-merge.md:23-28]()

### Iteration Details

| Iteration | Hat | Implementation Details |
| :--- | :--- | :--- |
| **1** | **Planner** | Analyzes `PROMPT.md`, breaks down the CLI requirements into two steps (implementation and manual verification), and initializes the `scratchpad.md`. |
| **2** | **Builder** | Follows TDD (Test-Driven Development). It writes `test_wc.py` first, observes failures, implements `wc.py`, identifies a character count bug (off-by-one), and iterates until 7/7 tests pass. |
| **3** | **Critic** | Performs "Fresh-Eyes" review. It independently re-runs `pytest` and manually executes CLI paths for edge cases: missing files, empty files, and no arguments. |
| **4** | **Finalizer** | Conducts a final audit against the original `PROMPT.md`. Once satisfied, it emits the `LOOP_COMPLETE` token to terminate the process. |

Sources: [practice/01-ralph-demo/README.md:70-75](), [practice/01-ralph-demo/README.md:154-171]()

## Persistent Memory: scratchpad.md

A core concept of Harness Engineering is that "the Repo is the System of Record." Ralph uses `.ralph/agent/scratchpad.md` as a persistent cross-iteration memory. This prevents the agent from forgetting the plan or repeating mistakes when the context window is refreshed between "Hats."

**Observed Scratchpad Content:**
* **Iteration 1**: Task decomposition (Steps 1 & 2).
* **Iteration 2**: TDD log, including the specific fix for the character count (changing expected value from 23 to 24).
* **Iteration 3**: Independent verification results (7/7 pass).
* **Iteration 4**: Final verdict and exit signal.

Sources: [practice/01-ralph-demo/README.md:149-171](), [concepts/05-throughput-changes-merge.md:38-44]()

## Mechanical Enforcement and Backpressure

The experiment demonstrates **Backpressure Gating** [practice/01-ralph-demo/README.md:179](). The Builder is not allowed to signal completion until the `pytest` suite passes. This shifts the focus from "Human as Pilot" (reviewing every line) to "Human as Harness Designer" (defining the tests that the agent must satisfy).

### The Produced Harness (test_wc.py)
The agent generated a robust suite of 7 tests covering:
* **Functional Correctness**: `counts_lines_words_chars`
* **Output Formatting**: `output_is_formatted_table`
* **Edge Cases**: `empty_file_all_zeros`, `no_args_exits_nonzero`, `missing_file_prints_error`

Sources: [practice/01-ralph-demo/README.md:125-136]()

## Mapping to Harness Engineering Concepts

The behaviors observed during the Ralph demo map directly to the six core concepts of the repository.

| Observed Behavior | Core Concept |
| :--- | :--- |
| `PROMPT.md` as sole input | **Repo as System of Record**: Knowledge must be in the repo, not the human's head. |
| Planner/Builder/Critic separation | **The Hat System**: Specialized roles reduce cognitive load and prevent "hallucination drift." |
| Mandatory test passing | **Backpressure Gating**: The harness rejects low-quality output automatically. |
| Critic re-running `pytest` | **Mechanical Enforcement**: Trusting code (tests) over agent self-assessment. |
| `scratchpad.md` persistence | **Agent Readability/Memory**: Using the file system as a stable long-term memory. |
| `LOOP_COMPLETE` signal | **Humans Steer, Agents Execute**: Clear exit criteria defined by the human harness designer. |

Sources: [practice/01-ralph-demo/README.md:173-184](), [concepts/04-agent-readability.md:1-5](), [concepts/05-throughput-changes-merge.md:50-59]()

---

# Page: Translation as Harness: A Non-Code Practice Case

# Translation as Harness: A Non-Code Practice Case

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [feedback/2026-04-14-translation-as-harness.md](feedback/2026-04-14-translation-as-harness.md)
- [feedback/AGENTS.md](feedback/AGENTS.md)

</details>



This page details how the Harness Engineering principles, typically applied to software development, were successfully adapted to a high-volume technical translation project. By treating the translation of 11 articles (over 50,000 words) as a managed engineering pipeline rather than a simple prompting task, the project demonstrated the universality of harness concepts across different domains.

## Mapping Translation Workflow to Harness Principles

The translation process was structured to mirror the core tenets of Harness Engineering. The "domain" shifted from source code to natural language text, but the underlying control mechanisms remained identical.

### 1. Constraints as System of Record (AGENTS.md)
In the translation harness, the `EXTEND.md` file functioned as the `AGENTS.md` equivalent. It provided a high-level "Map" for the AI agents, defining the operational boundaries in under 60 lines of configuration [feedback/2026-04-14-translation-as-harness.md:20-33]().

| Translation Component | Harness Engineering Equivalent | Function |
| :--- | :--- | :--- |
| `EXTEND.md` | `AGENTS.md` | Defines target language, audience, style, and chunking thresholds. |
| Glossary (40+ terms) | Custom Linter / Invariants | Enforces naming conventions (e.g., "Harness" must remain English). |
| `refined` mode | Five-Stage Pipeline | Implements the Feedback Flywheel for quality assurance. |

### 2. The Feedback Flywheel: Five-Stage Pipeline
The translation used a structured sequence of files to move from raw input to polished output. This sequence mirrors the **Ralph Wiggum Loop** and the **Feedback Flywheel** concepts [feedback/2026-04-14-translation-as-harness.md:47-62]().

1.  **`01-analysis.md`**: Contextual analysis (tone, difficulty).
2.  **`02-prompt.md`**: Instruction assembly (glossary + style + context).
3.  **`03-draft.md`**: Initial generation.
4.  **`04-critique.md`**: Diagnostic review (checking for "translationese" and accuracy).
5.  **`05-revision.md`**: Targeted fixes based on critique.
6.  **`translation.md`**: Final output.

**Key Architectural Decision:** The `04-critique` stage only diagnoses issues; it does not perform fixes. This maintains the **Separation of Evaluator and Executor**, preventing the "self-deception" common in LLM self-correction [feedback/2026-04-14-translation-as-harness.md:62-63]().

### 3. Multi-Agent Coordination via Parallel Chunking
For long-form content (e.g., the 19,000-word "Inside the Scaffold" paper), a single-agent approach would exceed the quality threshold. The harness implemented a "Multi-Brain" architecture [feedback/2026-04-14-translation-as-harness.md:64-73]().

#### Data Flow: Parallel Translation Harness
The following diagram illustrates how the `scripts/main.ts` orchestrator manages multiple translation agents using a shared context file.

**Title: Multi-Agent Translation Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        "Raw_Article"["Raw Article (.md)"]
    end

    subgraph "Orchestrator: scripts/main.ts"
        "Chunker"["Chunker (--max-words 5000)"]
        "Context_Gen"["Context Generator (02-prompt.md)"]
    end

    subgraph "Agent Harness Layer"
        "Agent_1"["Agent 1 (Chunk 1)"]
        "Agent_2"["Agent 2 (Chunk 2)"]
        "Agent_N"["Agent N (Chunk N)"]
    end

    subgraph "System of Record"
        "Glossary"["Glossary (Invariants)"]
        "Style_Guide"["EXTEND.md (Rules)"]
    end

    "Raw_Article" --> "Chunker"
    "Chunker" --> "Agent_1"
    "Chunker" --> "Agent_2"
    "Chunker" --> "Agent_N"
    
    "Glossary" --> "Context_Gen"
    "Style_Guide" --> "Context_Gen"
    "Context_Gen" --> "Agent_1"
    "Context_Gen" --> "Agent_2"
    "Context_Gen" --> "Agent_N"

    "Agent_1" --> "Merger"
    "Agent_2" --> "Merger"
    "Agent_N" --> "Merger"

    subgraph "Output Space"
        "Merger" --> "Final_Translation"["translation.md"]
    end
```
Sources: [feedback/2026-04-14-translation-as-harness.md:64-79]()

## Implementation Gaps and Sensors

The practice case revealed specific "Entropy" issues that current harness sensors failed to catch automatically [feedback/2026-04-14-translation-as-harness.md:95-102]():

*   **Format Post-processing Gaps**: Residual LaTeX symbols (e.g., `$\rightarrow$`) and HTML tags (e.g., `<sup>`) required manual `sed` commands for cleanup. This indicates a missing **Format Validation Sensor** in the harness.
*   **Critique Bias**: Using the same model for `04-critique` and `03-draft` led to self-evaluation bias.
*   **Cold-Start Glossary**: The glossary was empty for the first article, leading to lower consistency in early translations compared to later ones.

### Improved Harness Architecture (Proposed)
To resolve these gaps, the harness requires additional automated sensors and cross-model validation.

**Title: Enhanced Translation Harness with Sensors**
```mermaid
graph LR
    subgraph "Executor"
        "Draft_Gen"["Draft Generator"]
    end

    subgraph "Harness Sensors"
        "Glossary_Linter"["Glossary Linter"]
        "Format_Checker"["Format Checker (Regex/HTML)"]
        "Cross_Model_Critique"["Cross-Model Evaluator (GPT-4o)"]
    end

    subgraph "Feedback Loop"
        "Revision_Agent"["Revision Agent"]
    end

    "Draft_Gen" --> "Glossary_Linter"
    "Draft_Gen" --> "Format_Checker"
    "Draft_Gen" --> "Cross_Model_Critique"

    "Glossary_Linter" -- "Violations" --> "Revision_Agent"
    "Format_Checker" -- "Format Errors" --> "Revision_Agent"
    "Cross_Model_Critique" -- "Diagnostic" --> "Revision_Agent"

    "Revision_Agent" --> "Draft_Gen"
```
Sources: [feedback/2026-04-14-translation-as-harness.md:115-121]()

## Lessons Learned: The Universality of Harnessing

1.  **Harness Engineering is Domain-Agnostic**: The principles of **Constraint + Feedback + Decomposition + Persistence** apply to any task where AI reliability is required [feedback/2026-04-14-translation-as-harness.md:126-131]().
2.  **Glossary as High-Leverage Linter**: Just as code linters prevent architectural drift, a 40-term glossary eliminated the vast majority of consistency issues across 11 articles [feedback/2026-04-14-translation-as-harness.md:132-135]().
3.  **Intermediate Artifacts > Final Output**: The `analysis`, `critique`, and `revision` files are more valuable than the final text because they record the **decision-making process**. This allows for retroactive auditing of AI logic [feedback/2026-04-14-translation-as-harness.md:136-139]().
4.  **The "Moving Target" of Quality**: As models improve, the value of the early stages (analysis) may decrease, but the value of the final stages (polishing) increases as the baseline quality rises [feedback/2026-04-14-translation-as-harness.md:140-148]().

Sources:
- [feedback/2026-04-14-translation-as-harness.md:1-148]()
- [feedback/AGENTS.md:1-14]()

---

# Page: Prompts Library

# Prompts Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/AGENTS.md](prompts/AGENTS.md)

</details>



The `prompts/` directory serves as a validated repository of prompt engineering assets within the Harness Engineering ecosystem. Unlike general-purpose prompt collections, this library is a structured accumulation system designed to support the **Agent = Model + Harness** formula by providing the "Guides" (instructions) necessary for agents to operate effectively within specific architectural constraints.

This library treats prompts as first-class engineering artifacts that must be versioned, categorized, and continuously refined based on empirical performance in the development lifecycle.

## Purpose and Scope

The primary purpose of the `prompts/` directory is to move beyond "vibe-based" prompting and toward a predictable, repeatable system of record for agent instructions [prompts/AGENTS.md:1-3](). By maintaining these prompts within the repository, they become part of the **Map Not Manual** philosophy, ensuring that both human engineers and autonomous agents have access to the same validated interaction patterns.

The scope of this library is strictly limited to **personally validated** prompts. To maintain high signal-to-noise ratios, the repository enforces a policy where unverified or theoretical prompts are excluded in favor of those with documented effectiveness [prompts/AGENTS.md:9-9]().

## Validated Prompt Accumulation System

The library functions as a feedback loop for prompt performance. Each entry in the library is expected to follow a standardized structure to ensure maintainability and clarity for the "Harness Designer" (the human role in the loop).

### File and Content Conventions
To ensure the library remains navigable as it grows, the following conventions are applied:
*   **Naming Pattern:** Files are named according to their specific scenario (e.g., `{scenario}.md`) [prompts/AGENTS.md:7-7]().
*   **Metadata Requirements:** Every prompt entry must include its specific purpose, the full prompt body, an effectiveness rating (Good/Fair/Poor), and a log of improvements made over time [prompts/AGENTS.md:8-8]().

### Scenario Categories
The library organizes prompts into five core functional categories that mirror the typical software development lifecycle under a Harness Engineering approach:

| Scenario | Description |
| :--- | :--- |
| **Project Initialization** | Generating repository skeletons, `AGENTS.md` maps, and CI configurations [prompts/AGENTS.md:15-15](). |
| **Code Generation** | Producing business logic while adhering to predefined architectural constraints [prompts/AGENTS.md:16-16](). |
| **Code Review** | Scenarios where one agent critiques the output of another agent to ensure quality [prompts/AGENTS.md:17-17](). |
| **Refactoring/Entropy** | "Garbage collection" tasks and managing technical debt/entropy [prompts/AGENTS.md:18-18](). |
| **Doc Maintenance** | Prompts for "doc-gardening" agents to keep documentation in sync with code [prompts/AGENTS.md:19-19](). |

**Sources:**
* [prompts/AGENTS.md:1-20]()

## From Natural Language to Code Entity Space

The Prompts Library bridges the gap between high-level human intent (Natural Language) and concrete repository structures (Code Entity Space). The following diagrams illustrate how prompts act as the interface between these two domains.

### Prompt-to-Entity Mapping
This diagram shows how specific prompt categories in the `prompts/` directory target specific file types and structural entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space (prompts/)"
        P1["project-initialization.md"]
        P2["code-generation.md"]
        P3["refactoring-entropy.md"]
    end

    subgraph "Code Entity Space (Root & Source)"
        E1["AGENTS.md (Navigation Map)"]
        E2["src/ (Business Logic)"]
        E3["tests/ (Mechanical Sensors)"]
        E4[".github/workflows/ (CI/CD)"]
    end

    P1 -->|"Generates"| E1
    P1 -->|"Configures"| E4
    P2 -->|"Implements"| E2
    P3 -->|"Refactors"| E2
    P3 -->|"Validates against"| E3
```

### The Feedback Flywheel for Prompts
This diagram illustrates the "Harness Designer" workflow, where prompt effectiveness is measured by its ability to satisfy mechanical sensors (tests/linters) in the codebase.

```mermaid
graph LR
    subgraph "Harness Design"
        HD["Human Designer"]
        PL["prompts/ Library"]
    end

    subgraph "Execution & Validation"
        M["Model (LLM)"]
        S["Sensors (pytest / ArchUnit)"]
    end

    HD -->|"Refines"| PL
    PL -->|"Guides"| M
    M -->|"Produces Code"| S
    S -->|"Feedback (Effectiveness Rating)"| HD
```

**Sources:**
* [prompts/AGENTS.md:5-9]()
* [prompts/AGENTS.md:13-20]()

## Contribution Guidelines

To maintain the integrity of the `prompts/` directory, contributors must adhere to the validation policy. A prompt is only eligible for inclusion if it has been successfully used to drive a specific outcome in a real-world scenario (such as the **Ralph Demo** or documentation gardening).

For detailed instructions on the required fields and category examples, see **[Prompt Scenarios and Conventions](#6.1)**.

**Sources:**
* [prompts/AGENTS.md:9-9]()

---

# Page: Prompt Scenarios and Conventions

# Prompt Scenarios and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [concepts/02-mechanical-enforcement.md](concepts/02-mechanical-enforcement.md)
- [prompts/AGENTS.md](prompts/AGENTS.md)

</details>



This page details the organizational standards and operational policies for the `prompts/` directory. In Harness Engineering, prompts are treated as versioned assets that undergo the same lifecycle management as code. The library serves as a repository of validated interaction patterns between humans and agents, categorized by specific engineering phases.

## 1. Organizational Conventions

The `prompts/` directory follows a strict structural convention to ensure that prompts are discoverable by both humans and agents. Each entry must adhere to specific naming and content requirements to maintain the "Repo as System of Record" principle.

### Filename Patterns
Files must be named according to the pattern `{scenario}.md`. This allows for programmatic discovery and clear mapping to the engineering lifecycle [prompts/AGENTS.md:7-7](). Examples include `code-generation.md` and `code-review.md`.

### Required Fields per Prompt
Every prompt entry within a file must include the following four metadata fields to provide context and quality control [prompts/AGENTS.md:8-8]():

| Field | Description |
| :--- | :--- |
| **Purpose** | A clear description of what the prompt is intended to achieve. |
| **Prompt Body** | The exact markdown-formatted text used to instruct the agent. |
| **Effectiveness Rating** | A subjective but honest evaluation (Good / Medium / Poor). |
| **Improvement Log** | A history of adjustments made to the prompt based on agent output. |

### Validation Policy
The library maintains a "Verified Only" policy. Only prompts that have been personally validated in a real-world or simulation workflow are included; unverified or "hallucinated" prompt templates are prohibited [prompts/AGENTS.md:9-9]().

Sources: [prompts/AGENTS.md:1-11]()

---

## 2. Scenario Categories

The library is organized into five primary scenario categories, reflecting the Harness Engineering lifecycle from initialization to maintenance [prompts/AGENTS.md:13-20]().

### 2.1 Project Initialization
Focuses on bootstrapping the "Harness" itself. This includes generating the repository skeleton, initial `AGENTS.md` navigation maps, and CI configurations [prompts/AGENTS.md:15-15]().

### 2.2 Code Generation
Instructions for generating business logic within the boundaries of defined architectural constraints. These prompts often emphasize "Agent Readability" and adherence to the domain layering (Types → Config → Repo → Service → Runtime → UI) [prompts/AGENTS.md:16-16](), [concepts/02-mechanical-enforcement.md:12-12]().

### 2.3 Code Review
Prompts designed for "Agent-critiques-Agent" workflows. These focus on identifying violations of invariants and ensuring that the generated code meets the "Correct + Maintainable + Agent-Readable" standard [prompts/AGENTS.md:17-17](), [concepts/02-mechanical-enforcement.md:44-44]().

### 2.4 Refactoring and Entropy Management
Used for "Garbage Collection" tasks. These prompts help manage technical debt and prevent "Context Rot" by restructuring files that exceed size limits or violate dependency directions [prompts/AGENTS.md:18-18](), [concepts/02-mechanical-enforcement.md:30-32]().

### 2.5 Documentation Maintenance
Prompts for "Doc-Gardening" agents. These ensure that documentation does not "rot" by synchronizing code changes with wiki pages and `AGENTS.md` files [prompts/AGENTS.md:19-19](), [concepts/02-mechanical-enforcement.md:7-7]().

Sources: [prompts/AGENTS.md:12-20](), [concepts/02-mechanical-enforcement.md:7-44]()

---

## 3. Implementation and Data Flow

The following diagrams illustrate how prompts interact with the mechanical enforcement layer of the repository.

### Prompt-to-Enforcement Workflow
This diagram shows how a prompt in the `prompts/` library leads to code generation, which is then validated by the harness sensors defined in `concepts/02-mechanical-enforcement.md`.

```mermaid
graph TD
    subgraph "Natural Language Space (prompts/)"
        P1["Prompt: {scenario}.md"]
        P1 -->|Contains| P_Body["Prompt Body"]
        P1 -->|Contains| P_Log["Improvement Log"]
    end

    subgraph "Code Entity Space (System of Record)"
        Agent["LLM Agent"]
        Code["Generated Code"]
        Linter["Mechanical Enforcement (CI)"]
        Fix["Fix Instructions"]
    end

    P_Body -->|Input| Agent
    Agent -->|Execute| Code
    Code -->|Validate| Linter
    Linter -->|Violation| Fix
    Fix -->|Feedback Loop| Agent
    Fix -.->|Manual Update| P_Log
```
Sources: [prompts/AGENTS.md:7-9](), [concepts/02-mechanical-enforcement.md:23-35]()

### Self-Correction Loop via Prompting
In Harness Engineering, the prompt is not just the initial instruction; the "Mechanical Enforcement" layer provides a secondary prompt (the Fix Instruction) when invariants are broken.

```mermaid
sequenceDiagram
    participant H as Human (Harness Designer)
    participant P as prompts/refactoring.md
    participant A as Agent
    participant C as concepts/02-mechanical-enforcement.md
    
    H->>P: Selects validated prompt
    P->>A: Executes Refactoring Task
    A->>A: Generates code exceeding 500 lines
    Note over A,C: Mechanical Enforcement Triggered
    C->>A: Error: File exceeds 500 lines. Fix: Split into modules...
    A->>A: Self-Corrects based on Fix Instruction
    A->>H: Returns compliant code
```
Sources: [concepts/02-mechanical-enforcement.md:25-35](), [prompts/AGENTS.md:18-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [concepts/06-harness-definition.md](concepts/06-harness-definition.md)
- [practice/01-ralph-demo/README.md](practice/01-ralph-demo/README.md)
- [references/articles.md](references/articles.md)
- [thinking/AGENTS.md](thinking/AGENTS.md)
- [thinking/cross-article-insights.md](thinking/cross-article-insights.md)
- [thinking/harnessability-and-java.md](thinking/harnessability-and-java.md)
- [thinking/meta-harness-tensions.md](thinking/meta-harness-tensions.md)
- [works/AGENTS.md](works/AGENTS.md)
- [works/anthropic-managed-agents-translation.md](works/anthropic-managed-agents-translation.md)
- [works/fowler-harness-engineering-full-translation.md](works/fowler-harness-engineering-full-translation.md)
- [works/harness-engineering-chinese-interpretation.md](works/harness-engineering-chinese-interpretation.md)

</details>



This page provides technical definitions for terms, jargon, and domain-specific concepts used within the Harness Engineering repository. It serves as the authoritative reference for understanding the shift from manual coding to the design of constraint-based environments for AI agents.

## Core Definition

The foundational formula for this repository, as defined by LangChain and synthesized in the theoretical foundations, is:

**Agent = Model + Harness**
[concepts/06-harness-definition.md:7-9]()

*   **Model**: The Large Language Model (LLM) which acts as the "Brain." It provides reasoning, text generation, and pattern recognition but lacks state, tools, or environmental awareness [works/anthropic-managed-agents-translation.md:37-38]().
*   **Harness**: Everything outside the model—code, configuration, and execution logic—that provides the "Hands" and "Sensors" required for the model to function reliably as an agent [concepts/06-harness-definition.md:9-11]().

---

## Technical Terms & Concepts

### A
*   **AGENTS.md**: A repository-level entry point file (usually <100 lines) that serves as a "Map, Not a Manual" for AI agents. It directs agents to deeper documentation rather than overwhelming the context window [README.md:43-48]().
*   **Ambient Affordances**: Structural properties of a codebase (e.g., strong typing, clear boundaries) that make it naturally easier for an agent to read, navigate, and manipulate [works/fowler-harness-engineering-full-translation.md:132-133]().
*   **Ashby’s Law of Requisite Variety**: A cybernetic principle stating that a regulator must have at least as much variety as the system it regulates. In Harness Engineering, reducing the agent's "action space" (variety) through templates makes regulation feasible [concepts/06-harness-definition.md:92-97]().

### B
*   **Backpressure**: A mechanism where the harness rejects low-quality output from an agent through automated gates (linters, tests, type-checks), forcing the agent into a self-correction loop [concepts/02-mechanical-enforcement.md:53-56]().
*   **Behavioral Harness**: The most difficult layer of regulation, focused on verifying if the application actually performs its intended function. Currently considered the "Elephant in the Room" due to the unreliability of AI-generated tests [works/fowler-harness-engineering-full-translation.md:112-122]().

### C
*   **Compaction**: A harness-level process of summarizing or truncating a conversation history to prevent performance degradation as the context window fills up [references/articles.md:107-109]().
*   **Computational Controls**: Deterministic, fast, and cheap checks (CPU-bound) like linters or compilers that should run on every agent iteration [works/fowler-harness-engineering-full-translation.md:42-43]().
*   **Context Anxiety**: A phenomenon where a model prematurely ends a task or provides lower-quality output as it perceives its context window limit approaching [works/anthropic-managed-agents-translation.md:16-17]().

### E
*   **Entropy Management**: The practice of using agents to perform "Garbage Collection" on a codebase—scanning for architectural drift, dead code, or pattern violations and issuing refactoring PRs [README.md:75-80]().

### F
*   **Feedback Flywheel**: A continuous improvement loop for the harness: Observe failure → Diagnose root cause → Fix systemically → Measure improvement [works/harness-engineering-chinese-interpretation.md:104-105]().

### G
*   **Guides (Forward Control)**: Harness components that provide instructions *before* an agent acts to increase the probability of a "correct-by-construction" result (e.g., `AGENTS.md`, boilerplate templates) [works/fowler-harness-engineering-full-translation.md:32-33]().

### H
*   **Harnessability**: A measure of how suitable a codebase or technology stack is for agent-driven development. Java/Spring is cited as having high harnessability due to its strong typing and "Convention over Configuration" [thinking/harnessability-and-java.md:8-17]().
*   **Hat System**: A multi-agent coordination pattern (used in the Ralph Orchestrator) where the agent assumes distinct roles—Planner, Builder, Critic, Finalizer—to maintain focus and prevent self-evaluation bias [practice/01-ralph-demo/README.md:68-76]().

### I
*   **Inferential Controls**: Probabilistic and expensive checks (GPU-bound) like LLM-as-judge or AI code reviews that provide semantic analysis but are non-deterministic [works/fowler-harness-engineering-full-translation.md:44-46]().

### M
*   **Managed Agents**: An architectural shift that decouples the **Session** (event log), **Harness** (logic loop), and **Sandbox** (execution environment) to treat them as replaceable "cattle" rather than "pets" [works/anthropic-managed-agents-translation.md:22-25]().
*   **Mechanical Enforcement**: The use of automated, non-negotiable tools (custom linters, structural tests) to guard system invariants [README.md:51-56]().

### R
*   **Ralph Wiggum Loop**: The core execution pattern of Harness Engineering: an agent works in a loop, self-correcting via backpressure, until a human-defined intent is met [README.md:171-172]().

### S
*   **Sensors (Feedback Control)**: Harness components that observe the agent's output *after* action to provide error signals for correction (e.g., unit tests, linters) [works/fowler-harness-engineering-full-translation.md:34-35]().
*   **System of Record**: The principle that the Git repository must contain all plans, decisions, and constraints. If it isn't in the repo, it doesn't exist to the agent [README.md:35-40]().

---

## Architectural Diagrams

### Mapping Natural Language Intent to Code Entities
The following diagram bridges the gap between high-level Harness Engineering concepts and the specific code entities/files that implement them.

**Title: Conceptual-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Map, Not Manual'"]
        B["'Mechanical Enforcement'"]
        C["'Agent Readability'"]
        D["'Entropy Management'"]
    end

    subgraph "Code Entity Space"
        A1["AGENTS.md (Progressive Disclosure)"]
        B1["custom-linters/ (Invariant Guardians)"]
        B2["pytest / ArchUnit (Backpressure Gates)"]
        C1["'Boring' Tech (Stable API selection)"]
        D1["GC_AGENT.md (Refactoring Instructions)"]
    end

    A -.-> A1
    B -.-> B1
    B -.-> B2
    C -.-> C1
    D -.-> D1
```
**Sources**: [README.md:32-80](), [concepts/00-overview.md:43-48](), [concepts/02-mechanical-enforcement.md:53-56]().

---

### The Ralph Orchestrator Execution Flow
This diagram shows the data flow and role transitions within the `ralph-orchestrator` practice experiment.

**Title: Ralph Orchestrator Hat Cycle**
```mermaid
sequenceDiagram
    participant H as Human (PROMPT.md)
    participant P as "Planner Hat"
    participant B as "Builder Hat"
    participant C as "Critic Hat"
    participant F as "Finalizer Hat"
    participant S as "scratchpad.md (Disk State)"

    H->>P: Provides intent via PROMPT.md
    P->>S: Writes task decomposition
    S->>B: Reads plan
    B->>B: Executes TDD Loop (Write tests -> Write code)
    B-->>B: Self-corrects via Backpressure (pytest)
    B->>S: Logs completion of implementation
    S->>C: Reads implementation
    C->>C: Independent Verification (Fresh-Eyes)
    C->>S: Logs Verdict (PASSED/FAILED)
    S->>F: Final check
    F->>H: Emits LOOP_COMPLETE
```
**Sources**: [practice/01-ralph-demo/README.md:68-76](), [practice/01-ralph-demo/README.md:149-172]().

---

## Harness Component Matrix
This table synthesizes the "Guides vs Sensors" framework with specific implementation examples found in the repository.

| Category | Computational (Deterministic/CPU) | Inferential (Semantic/LLM) |
| :--- | :--- | :--- |
| **Guides (Pre-action)** | `bootstrap` scripts, OpenRewrite, LSP, Maven/Gradle configs | `AGENTS.md`, `Skills`, `architecture.md`, `PROMPT.md` |
| **Sensors (Post-action)** | `linter`, `ArchUnit`, `pytest`, `coverage` | AI Code Review, `Evaluator` agent, `LLM-as-judge` |

**Sources**: [works/fowler-harness-engineering-full-translation.md:50-57](), [concepts/06-harness-definition.md:62-73]().