# Page: Project Overview

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [book/src/preface.md](book/src/preface.md)

</details>



The **Harness Engineering** repository (internally referred to as **"The Horse Book"** or **《马书》**) is a technical deep-dive into the architectural patterns and implementation details of **Claude Code v2.1.88**. Unlike standard product documentation, this project focuses on the discipline of "Harness Engineering"—the art of controlling autonomous AI agents through structured prompts, tool constraints, and runtime governance rather than traditional imperative programming.

The project reconstructs the internal logic of Claude Code from publicly distributed artifacts and source maps to provide a reusable blueprint for building production-grade AI coding agents.

### Core Objectives
*   **Deconstruct Claude Code:** Analyze the TypeScript-based agent loop, tool system, and permission models [README.md:11-12]().
*   **Define Harness Engineering:** Establish a methodology for governing LLMs via context management, prompt caching, and "fail-closed" safety protocols.
*   **Bridge Theory and Practice:** Translate source code entities (e.g., `queryLoop`, `Tool.ts`, `autoCompact.ts`) into high-level engineering patterns [README.md:20-25]().

---

## System Context: From Language to Code

The following diagrams illustrate how high-level "Harness Engineering" concepts map directly to specific code entities and files within the Claude Code codebase.

### The Agent Control Plane
This diagram bridges the natural language intent of "steering an agent" to the actual TypeScript classes and prompt sections that govern behavior.

```mermaid
graph TD
    subgraph "Natural Language Space (Intent)"
        A["'Follow Project Rules'"]
        B["'Execute Safely'"]
        C["'Stay within Budget'"]
    end

    subgraph "Code Entity Space (Implementation)"
        A -->|Injected via| D["claudemd.ts"]
        B -->|Enforced by| E["yoloClassifier.ts"]
        B -->|Validated in| F["bashPermissions.ts"]
        C -->|Calculated by| G["tokenEstimation.ts"]
        
        D -->|Merged into| H["systemPromptSections.ts"]
        E -->|Decision for| I["query.ts (queryLoop)"]
        F -->|Constraint on| J["Tool.ts (Tool Interface)"]
    end
    
    style H stroke-width:2px
    style I stroke-width:2px
    style J stroke-width:2px
```
Sources: [README.md:20-24](), [README.en.md:20-25]()

### The Execution & Context Pipeline
This diagram maps the lifecycle of a user request to the specific subsystems responsible for managing the 200K token context window.

```mermaid
graph LR
    subgraph "User Interaction"
        Input["User Terminal Input"]
    end

    subgraph "The Harness (Runtime)"
        direction TB
        Loop["query.ts (queryLoop)"]
        Cache["promptCacheBreakDetection.ts"]
        Compact["autoCompact.ts"]
        Storage["toolResultStorage.ts"]
    end

    subgraph "External Entities"
        Model["Anthropic API (Claude 3.5 Sonnet)"]
        FS["Local File System"]
    end

    Input --> Loop
    Loop -->|Check Cache| Cache
    Loop -->|Predict Tokens| Compact
    Compact -->|Offload Large Results| Storage
    Loop -->|Call| Model
    Loop -->|Read/Write| FS
```
Sources: [README.md:22-23](), [README.en.md:20-22]()

---

## Core Sections

The repository is organized into seven major parts and four appendices, moving from low-level architecture to high-level synthesis.

| Section | Focus | Key Components |
| :--- | :--- | :--- |
| **Part I: Architecture** | The "Engine" | `main.tsx`, `query.ts`, `Tool.ts`, React Ink |
| **Part II: Prompt Engineering** | The "Control Plane" | `systemPromptSections.ts`, `splitSysPromptPrefix()` |
| **Part III: Context Management** | The "Memory" | `autoCompact.ts`, `microCompact.ts`, `tokenEstimation.ts` |
| **Part IV: Prompt Caching** | The "Optimizer" | `promptCacheBreakDetection.ts`, `cache_control` markers |
| **Part V: Safety & Permissions** | The "Guardrails" | `yoloClassifier.ts`, `bashPermissions.ts`, `claudemd.ts` |
| **Part VI: Advanced Subsystems** | The "Future" | Multi-agent orchestration, 89+ Feature Flags |
| **Part VII: Lessons Learned** | The "Methodology" | Production patterns, known shortcomings, synthesis |

For a detailed breakdown of each part, see the [What Is Harness Engineering?](#1.1) child page.

---

## Local Development and Build

The project uses **mdBook** to generate a dual-language (Chinese/English) technical manual. The source files are split between `book/` (Chinese) and `book-en/` (English).

### Prerequisites
*   [mdBook](https://github.com/rust-lang/mdBook)
*   Standard terminal environment

### Building the Book
To build and serve the book locally for development:

```bash
# Build the book
mdbook build book

# Serve locally (default: http://localhost:3000)
mdbook serve book
```
Sources: [README.md:47-50](), [README.en.md:35-42]()

For details on the CI/CD pipeline and the language-switching UI, see [Repository Structure and Build System](#1.2).

---

## Content Production Workflow

This book is produced using an AI-assisted **Spec-Plan-Write** lifecycle. This ensures technical accuracy by forcing the AI to analyze the source maps and TypeScript definitions before generating prose.

1.  **Discovery:** Analysis of `v2.1.88` source maps.
2.  **Design:** Creation of `DESIGN.md` to define the chapter outline [book/src/preface.md:22]().
3.  **Specification:** Writing an `agent-spec` to define constraints and acceptance criteria for the AI writer [book/src/preface.md:23]().
4.  **Planning:** Breaking down execution into discrete steps [book/src/preface.md:24]().
5.  **Execution:** Iterative writing and community refinement via GitHub Discussions [book/src/preface.md:25-31]().

For details on this methodology, see [Content Production Workflow](#1.3).

---
**Sources:**
* [README.md:1-62]()
* [README.en.md:1-49]()
* [book/src/preface.md:1-32]()

---

# Page: What Is Harness Engineering?

# 1.1 What Is Harness Engineering?

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [book/src/preface.md](book/src/preface.md)

</details>



"Harness Engineering" (驾驭工程) is the discipline of controlling and steering AI agents through a structured "harness" composed of prompts, tool definitions, and runtime constraints, rather than through traditional imperative code. In the context of **Claude Code**, this approach moves the logic of "what to do" from the TypeScript execution layer into the "Natural Language Space" of the LLM, while the "Code Entity Space" provides the infrastructure, safety boundaries, and resource management required for the model to operate effectively.

## Core Concept: The Harness vs. The Engine

In a traditional software system, the developer writes explicit logic for every state transition. In a Harness-based system like Claude Code, the "Engine" (the LLM) is a probabilistic reasoning core, and the "Harness" is the set of constraints and interfaces that make its output predictable and safe for production use.

### The Transformation of Control Flow

Harness Engineering shifts the developer's focus from writing algorithms to designing the environment in which the AI reasons.

| Aspect | Imperative Coding | Harness Engineering |
| :--- | :--- | :--- |
| **Logic Definition** | Functions, Loops, If-Else | System Prompts, Tool Descriptions |
| **Data Flow** | Variable passing, API calls | Context Window, Prompt Caching |
| **Safety** | Unit tests, Input validation | YOLO Classifiers, Permission Modes |
| **Optimization** | Algorithmic complexity | Token budgeting, Compaction |

Sources: [README.md:11-12](), [README.en.md:9-10]()

## Methodology: Source-Map Reconstruction

The insights in this documentation are derived from **Claude Code v2.1.88**. Because the original source code is not public, the methodology relies on **source-map reconstruction** from publicly distributed artifacts. This process allows for the recovery of original file structures, function names, and logic flows, providing a transparent view of how a professional-grade AI agent is constructed.

### From Artifacts to Engineering Patterns

The goal of this analysis is not to clone the product, but to extract reusable engineering patterns. The reconstruction reveals how Claude Code manages the "200K Token Arena" and how it implements "Graduated Autonomy" through a sophisticated permission system.

Sources: [README.md:11-12](), [README.en.md:46-49]()

## Bridging Natural Language and Code Entities

Harness Engineering requires a tight mapping between the instructions given to the model (Natural Language Space) and the actual code executed on the machine (Code Entity Space).

### Mapping the Control Plane to Execution

The following diagram illustrates how high-level prompt sections in the "Harness" map to specific TypeScript entities in the codebase.

**Diagram: The Harness-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (The Harness)"
        A["System Prompt Sections"]
        B["Tool Descriptions (JSON Schema)"]
        C["User Instructions (CLAUDE.md)"]
    end

    subgraph "Code Entity Space (The Infrastructure)"
        D["systemPromptSections.ts"]
        E["Tool.ts / buildTool()"]
        F["claudemd.ts"]
        G["query.ts (Agent Loop)"]
        H["toolOrchestration.ts"]
    end

    A -->|"Provides Context to"| G
    A -.->|"Defined in"| D
    B -->|"Defines Schema for"| H
    B -.->|"Generated by"| E
    C -->|"Injected into"| A
    C -.->|"Parsed by"| F
    G -->|"Calls"| H
```
Sources: [README.md:19-25](), [README.en.md:20-25]()

### Data Flow: From User Input to Tool Execution

The data flow in a Harness-engineered system is cyclic. The `queryLoop` in `query.ts` acts as the primary orchestrator, managing the transition between the model's reasoning and the tool's execution.

**Diagram: Claude Code Agent Loop Data Flow**
```mermaid
sequenceDiagram
    participant U ["User / REPL.tsx"]
    participant Q ["query.ts (queryLoop)"]
    participant M ["Claude LLM (The Engine)"]
    participant T ["toolOrchestration.ts"]
    participant S ["autoCompact.ts"]

    U->>Q: "Input Query"
    Q->>S: "Check Token Budget"
    S-->>Q: "Compacted Context (if needed)"
    Q->>M: "Send Prompt (Harness + Context)"
    M->>Q: "Reasoning + Tool Call"
    Q->>T: "partitionToolCalls()"
    T->>T: "Validate Permissions"
    T-->>Q: "Tool Results"
    Q->>U: "Render Response / Update UI"
```
Sources: [README.md:19-25](), [README.en.md:20-25]()

## Book Scope and Intended Audience

This repository and its documentation serve as a technical deep-dive into the following domains:

1.  **Architecture**: The tech stack (Bun, React Ink, TypeScript) and the Agent Loop lifecycle.
2.  **Prompt Engineering**: System prompt architecture and model-specific tuning.
3.  **Context Management**: Automatic compaction, micro-compaction, and token budgeting.
4.  **Safety**: The YOLO classifier and the multi-layer permission system.
5.  **Subsystems**: Multi-agent orchestration and the feature-flag pipeline (covering 89+ flags).

### Intended Audience
*   **Engineers** building AI coding products or agentic frameworks.
*   **Developers** seeking to understand the internals of production-grade LLM applications.
*   **Researchers** interested in the intersection of software engineering and LLM steering.

Sources: [README.md:39-44](), [README.en.md:27-32](), [book/src/preface.md:11-15]()

---

# Page: Repository Structure and Build System

# Repository Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.gitignore](.gitignore)
- [book-en/book.toml](book-en/book.toml)
- [book-en/language-switcher.css](book-en/language-switcher.css)
- [book-en/language-switcher.js](book-en/language-switcher.js)
- [book-en/mermaid-init.js](book-en/mermaid-init.js)
- [book-en/mermaid.min.js](book-en/mermaid.min.js)
- [book/book.toml](book/book.toml)
- [book/language-switcher.css](book/language-switcher.css)
- [book/language-switcher.js](book/language-switcher.js)

</details>



This page documents the architectural layout of the Harness Engineering repository, the dual-language build pipeline using mdBook, and the custom frontend components that facilitate a seamless reading experience across Chinese and English editions.

## Repository Layout

The repository is organized into two primary source directories to support parallel maintenance of Chinese and English content. While both editions share a similar structure, they are treated as independent mdBook projects to allow for language-specific configurations.

| Directory / File | Description |
| :--- | :--- |
| `book/` | Source directory for the Chinese edition (Standard). Contains `src/` and `book.toml`. |
| `book-en/` | Source directory for the English edition. Contains `src/` and `book.toml`. |
| `.github/workflows/` | Contains the CI/CD pipeline for automated builds and deployment. |
| `dist/` | The final production build artifact (generated by CI and ignored by git). |

### Configuration Comparison
Each edition utilizes a `book.toml` file to define its identity and build parameters.

*   **Chinese Edition**: Sets `language = "zh"` and `site-url = "/harness-engineering-from-cc-to-ai-coding/"` [book/book.toml:1-18]().
*   **English Edition**: Sets `language = "en"` and `site-url = "/harness-engineering-from-cc-to-ai-coding/en/"` [book-en/book.toml:1-18]().

Both configurations include custom JavaScript and CSS to enable Mermaid diagrams and the language-switching UI [book/book.toml:15-16]().

**Sources:** [book/book.toml:1-18](), [book-en/book.toml:1-18](), [.gitignore:1-16]()

---

## Build and Deployment Pipeline

The project uses GitHub Actions to automate the transformation of Markdown source files into a hosted static website. The pipeline is defined in `.github/workflows/pages.yml`.

### The Build Process
The `build` job performs the following sequence:
1.  **Environment Setup**: Installs `mdbook` with search features enabled [ .github/workflows/pages.yml:28-29]().
2.  **Dual Compilation**: Runs `mdbook build` independently for the `book` and `book-en` directories [ .github/workflows/pages.yml:34-35]().
3.  **Artifact Assembly**: 
    *   The Chinese edition is placed at the root of the `dist/` directory [ .github/workflows/pages.yml:37]().
    *   The English edition is nested under `dist/en/` [ .github/workflows/pages.yml:38]().
4.  **Deployment**: The `dist/` folder is uploaded as a GitHub Pages artifact and deployed to the public URL [ .github/workflows/pages.yml:41-56]().

### CI/CD Data Flow
The following diagram illustrates how source files are processed into the final production structure.

**Diagram: Build Artifact Orchestration**
```mermaid
graph TD
    subgraph "Source_Space"
        [zh_src] -- "mdbook build" --> [zh_html]
        [en_src] -- "mdbook build" --> [en_html]
    end

    subgraph "Dist_Assembly"
        [zh_html] --> [dist_root]
        [en_html] --> [dist_en_folder]
    end

    [dist_root] --> [GitHub_Pages_URL]
    [dist_en_folder] --> [GitHub_Pages_URL_en]

    style [zh_src] stroke-dasharray: 5 5
    style [en_src] stroke-dasharray: 5 5
```
**Sources:** [.github/workflows/pages.yml:18-56]()

---

## Frontend Components

To enhance the technical reading experience, the repository implements custom logic for language toggling and diagram rendering.

### Language Switcher
The `language-switcher.js` script dynamically injects a toggle button into the mdBook navigation bar [book/language-switcher.js:49-60](). It parses the current URL path to determine if the user is in the English or Chinese section and constructs the corresponding path for the other language [book/language-switcher.js:5-47]().

Key logic in `language-switcher.js`:
*   **Path Detection**: Uses `window.location.pathname` to identify `en` segments [book/language-switcher.js:5-6]().
*   **Known Roots**: Maintains a `knownContentRoots` Set (e.g., `part1`, `appendix`) to ensure correct URL reconstruction when switching [book/language-switcher.js:8-22]().

### Mermaid Diagram Integration
Standard mdBook does not natively render Mermaid diagrams without a preprocessor. This repository uses a client-side approach via `mermaid-init.js` and `mermaid.min.js` to avoid UTF-8 encoding issues often found in Rust-based preprocessors [book-en/mermaid-init.js:1-3]().

The initialization logic in `mermaid-init.js`:
1.  **Theme Detection**: Checks the `html` tag's class list for `ayu`, `navy`, or `coal` to set the Mermaid theme to `dark` or `default` [book-en/mermaid-init.js:4-19]().
2.  **DOM Transformation**: Scans for `<code class="language-mermaid">` blocks and replaces their parent `<pre>` elements with `<pre class="mermaid">` [book-en/mermaid-init.js:21-31]().
3.  **Rendering**: Executes `mermaid.run()` to render the diagrams [book-en/mermaid-init.js:34]().
4.  **Theme Sync**: Adds event listeners to mdBook theme buttons to trigger a page reload on theme change, ensuring diagrams re-render with the correct color palette [book-en/mermaid-init.js:37-44]().

**Diagram: Frontend Component Initialization**
```mermaid
sequenceDiagram
    participant Browser
    participant LS as "language-switcher.js"
    participant MI as "mermaid-init.js"
    participant M as "mermaid.min.js"

    Browser->>LS: Execute IIFE
    LS->>Browser: Inject "EN/中文" button to .right-buttons
    Browser->>MI: Execute IIFE
    MI->>Browser: Check document.getElementsByTagName('html')[0].classList
    MI->>M: mermaid.initialize({ theme: isDark ? 'dark' : 'default' })
    MI->>Browser: querySelectorAll('code.language-mermaid')
    MI->>Browser: Replace <pre> with <pre class='mermaid'>
    MI->>M: mermaid.run()
```

**Sources:** [book/language-switcher.js:1-62](), [book-en/language-switcher.js:1-62](), [book-en/mermaid-init.js:1-46](), [book/book.toml:15-16]()

---

# Page: Content Production Workflow

# Content Production Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/preface.md](book-en/src/preface.md)
- [book/src/preface.md](book/src/preface.md)

</details>



The production of *Harness Engineering* follows a rigorous AI-assisted lifecycle designed to transform raw source code (reconstructed from Claude Code v2.1.88) into a structured technical narrative. This workflow moves from high-level architectural blueprints to granular execution constraints, ensuring that the resulting content is technically accurate and maintains a consistent pedagogical framework.

## The Spec-Plan-Write Lifecycle

The workflow is structured as a four-stage pipeline that bridges the gap between the "Natural Language Space" of authorial intent and the "Code Entity Space" of the Claude Code source.

### 1. Blueprinting (DESIGN.md)
The process begins by analyzing the source code to establish a `DESIGN.md` file. This document serves as the "source of truth" for the book's architecture, defining the relationship between Claude Code's internal modules (e.g., `query.ts`, `Tool.ts`, `autoCompact.ts`) and the thematic chapters of the book [book/src/preface.md:22-22]().

### 2. Constraint Layer (agent-spec)
For each chapter, a dedicated specification is authored using the `agent-spec` methodology. This layer defines the technical boundaries, specific code symbols to be analyzed, and the acceptance criteria for the AI agent's output [book/src/preface.md:23-23]().

### 3. Planning and Execution
Before drafting begins, a detailed execution plan is generated. This plan decomposes the chapter into logical sub-sections and identifies the specific lines of code that must be cited to support the technical claims [book/src/preface.md:24-24]().

### 4. Iterative Refinement
The final output is produced by applying specialized technical writing "skills" to the AI agent's generation process [book/src/preface.md:25-25](). Post-publication, the content enters a community refinement phase via GitHub Discussions to correct inaccuracies or expand on complex sections [book/src/preface.md:29-31]().

---

## Workflow Data Flow: From Code to Content

The following diagram illustrates how technical entities from the Claude Code repository are ingested and transformed through the production pipeline.

### Transformation Pipeline: Source Code to Technical Chapter
| Phase | Input Entity | Process | Output Entity |
| :--- | :--- | :--- | :--- |
| **Discovery** | `src/*.ts` | Structural Analysis | `DESIGN.md` |
| **Constraint** | `DESIGN.md` | `agent-spec` Application | Chapter Specification |
| **Execution** | Chapter Spec | AI Writing Agent | `chapter_n.md` |
| **Validation** | `chapter_n.md` | GitHub Discussions | Community PRs / Edits |

**Diagram: Entity Mapping and Transformation**
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        A["source_code/*.ts"]
        B["main.tsx"]
        C["query.ts"]
        D["Tool.ts"]
    end

    subgraph "Production_Pipeline"
        E["DESIGN.md_Blueprint"]
        F["agent-spec_Constraints"]
        G["Execution_Plan"]
    end

    subgraph "Natural_Language_Space"
        H["Technical_Draft"]
        I["Community_Feedback"]
        J["Final_Book_Chapter"]
    end

    A --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    
    B -.->|Analyzed_In| E
    C -.->|Analyzed_In| E
    D -.->|Analyzed_In| E
```
**Sources:** [book/src/preface.md:20-25](), [book-en/src/preface.md:13-18]()

---

## Technical Implementation of the Workflow

The workflow utilizes a "Harness" approach where the AI is not simply asked to write, but is constrained by a multi-layered governance structure.

### Component Breakdown

| Component | Function | Implementation Detail |
| :--- | :--- | :--- |
| **DESIGN.md** | Global Blueprint | Maps internal Claude Code logic (e.g., the `queryLoop` state machine) to pedagogical goals. |
| **agent-spec** | Constraint Layer | Sets the "Acceptance Criteria" that the AI must meet, such as mandatory inclusion of Mermaid diagrams or specific file citations. |
| **Writing Skill** | Prompt Injection | A specialized set of instructions (skills) that enforce technical writing standards, tone, and formatting. |
| **GitHub Discussions** | Feedback Loop | The `ZhangHanDong/harness-engineering-from-cc-to-ai-coding/discussions` endpoint for peer review [book/src/preface.md:31-31](). |

### Logical Flow of Chapter Generation

The diagram below details the specific steps an agent takes when generating a chapter, showing the transition from abstract requirements to concrete markdown files.

**Diagram: Chapter Generation Logic**
```mermaid
sequenceDiagram
    participant Author as "Human Author"
    participant Spec as "agent-spec"
    participant Agent as "AI Writing Agent"
    participant Repo as "GitHub Repository"

    Author->>Spec: Define Chapter Boundaries
    Note over Spec: Sets targets like "Explain Tool.ts"
    Spec->>Agent: Initialize with DESIGN.md + Spec
    Agent->>Repo: Fetch Source Code (e.g., query.ts)
    Agent->>Agent: Generate Execution Plan
    Agent->>Agent: Write Markdown (Apply Writing Skill)
    Agent->>Repo: Commit Initial Draft
    Repo->>Author: Trigger Community Review (Discussions)
```
**Sources:** [book/src/preface.md:20-31](), [book-en/src/preface.md:13-20]()

## Community Refinement and Versioning

Because the initial version of the book is AI-generated, it is treated as a "living document." The repository structure supports this through:
- **Bilingual Synchronization**: The English edition (`book-en/`) tracks the canonical Chinese edition (`book/`), ensuring that structural improvements in one are reflected in the other [book-en/src/preface.md:13-13]().
- **Open Contribution**: GitHub Discussions serve as the primary medium for technical debate and correction, allowing the community to act as the final "validation layer" in the production pipeline [book/src/preface.md:27-29]().

**Sources:** [book/src/preface.md:27-31](), [book-en/src/preface.md:11-20]()

---

# Page: Part I — Architecture: How Claude Code Works

# Part I — Architecture: How Claude Code Works

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part1/ch01.md](book/src/part1/ch01.md)
- [book/src/part1/ch02.md](book/src/part1/ch02.md)
- [book/src/part1/ch03.md](book/src/part1/ch03.md)
- [book/src/part1/ch04.md](book/src/part1/ch04.md)

</details>



This section provides a high-level overview of the foundational architecture of Claude Code. It explores the synergy between the TypeScript/React Ink/Bun tech stack, the robust tool system that empowers the model to interact with the real world, the autonomous agent loop that drives the decision-making process, and the orchestration layer that ensures safe and efficient tool execution.

## 1. Full Tech Stack of an AI Coding Agent

Claude Code is built on a modern, performance-oriented stack designed for rapid CLI interaction and complex state management. It leverages **TypeScript** for type safety, **React Ink** for a declarative terminal UI, and **Bun** as a high-performance runtime and build tool.

A defining characteristic of this stack is the **Three-Layer Architecture**:
1.  **Application Layer**: Contains the TypeScript source code, Agent Loop (`query.ts`), Tool System, and System Prompts.
2.  **Runtime Layer**: Powered by Bun and JavaScriptCore (JSC), utilizing `bun:bundle`'s `feature()` function for compile-time dead code elimination (DCE) of feature flags.
3.  **External Dependency Layer**: Includes the Anthropic API, MCP (Model Context Protocol) servers, and GrowthBook for runtime feature flagging.

The entry point, `main.tsx`, utilizes parallel prefetching to kick off I/O-intensive tasks (like keychain reading) during the module import "dead time" to minimize startup latency.

For details, see [Chapter 1 — Full Tech Stack of an AI Coding Agent](#2.1).

**Sources:** [restored-src/src/main.tsx:1-20](), [restored-src/src/main.tsx:69-81](), [restored-src/src/main.tsx:91-93]().

## 2. Tool System: 40+ Tools as the Model's Hands

The tool system acts as the bridge between the model's "thinking" in text space and "acting" in the software engineering space (file systems, terminals, etc.). Every tool must satisfy the `Tool` interface contract, which defines how it is described to the model, how it validates input using **Zod**, and how it executes logic.

Key components of the tool system include:
*   **The Tool Contract**: Defined in `Tool.ts`, requiring fields like `name`, `inputSchema`, and `call`.
*   **Fail-Closed Defaults**: The `buildTool()` factory applies `TOOL_DEFAULTS`, assuming tools are non-concurrency-safe and non-read-only unless explicitly specified otherwise.
*   **Registration Pipeline**: Tools move through a three-stage filter (Compile-time DCE → Base Tool Pool assembly → Runtime filtering) before being presented to the model.

For details, see [Chapter 2 — Tool System: 40+ Tools as the Model's Hands](#2.2).

**Sources:** [restored-src/src/Tool.ts:362-695](), [restored-src/src/Tool.ts:757-769](), [restored-src/src/Tool.ts:783-792](), [restored-src/src/tools.ts:193-251]().

## 3. Agent Loop: Full Lifecycle from Input to Response

At the heart of Claude Code is the `queryLoop()` in `query.ts`. Unlike a traditional REPL, this is a **self-modifying state machine** that manages complex state transitions, token budgets, and error recovery.

The loop handles:
*   **Context Pre-processing**: Managing token budgets and triggering automatic compaction.
*   **API Invocation**: Calling the Anthropic API and handling streaming responses.
*   **Transition Logic**: Deciding whether to `Continue` (e.g., to call a tool or recover from a truncated output) or `Terminal` (e.g., task completed or budget reached).

### System Mapping: Natural Language to Code Entities (Loop)

The following diagram bridges the abstract concept of the "Agent Loop" to the specific code structures that implement it.

**Diagram 1: Agent Loop State Machine Topology**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Fix the bug in main.ts'"]
        ModelResponse["'I will use FileRead to check main.ts'"]
    end

    subgraph "Code Entity Space (query.ts)"
        State["State Object (messages, toolUseContext, turnCount)"]
        QLoop["queryLoop() function"]
        
        subgraph "Transitions"
            NextTurn["Continue.reason = 'next_turn'"]
            TokenRecovery["Continue.reason = 'max_output_tokens_recovery'"]
            TermComplete["Terminal.reason = 'completed'"]
        end
    end

    UserIntent --> QLoop
    QLoop --> State
    State --> ModelResponse
    ModelResponse --> NextTurn
    NextTurn --> QLoop
    QLoop --> TermComplete
```
**Sources:** [restored-src/src/query.ts:204-217](), [restored-src/src/query.ts:241-267]().

For details, see [Chapter 3 — Agent Loop: Full Lifecycle from Input to Response](#2.3).

## 4. Tool Execution Orchestration

When the model requests multiple tool calls, the **Tool Orchestration** layer determines how to execute them safely. It prioritizes data consistency and user safety through a "fail-closed" model.

Key orchestration mechanisms:
*   **Partitioning**: `partitionToolCalls()` groups tools into "concurrently safe" batches (read-only) and "serial" batches (write/destructive).
*   **Concurrency Safety**: Determined by the `isConcurrencySafe` property. For example, `BashTool` is only concurrency-safe if the command is determined to be read-only.
*   **Streaming Execution**: `StreamingToolExecutor` manages the lifecycle of tool execution, including permission checks, execution, and result rendering in the UI.

### System Mapping: Tool Execution Flow

This diagram maps the tool execution request to the specific orchestration logic in the codebase.

**Diagram 2: Tool Orchestration Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ToolCalls["'Read file A and Read file B simultaneously'"]
    end

    subgraph "Code Entity Space (toolOrchestration.ts & toolExecution.ts)"
        Partition["partitionToolCalls()"]
        Batch["Batch (isConcurrencySafe: true)"]
        Runner["runToolsConcurrently()"]
        SingleExec["checkPermissionsAndCallTool()"]
        
        subgraph "Safety Checks"
            PermCheck["checkPermissions()"]
            ZodVal["inputSchema.safeParse()"]
        end
    end

    ToolCalls --> Partition
    Partition --> Batch
    Batch --> Runner
    Runner --> SingleExec
    SingleExec --> ZodVal
    ZodVal --> PermCheck
```
**Sources:** [restored-src/src/services/tools/toolOrchestration.ts:19-82](), [restored-src/src/services/tools/toolOrchestration.ts:91-116](), [restored-src/src/services/tools/toolExecution.ts:599-616]().

For details, see [Chapter 4 — Tool Execution Orchestration: Permissions, Concurrency, Streaming, and Interrupts](#2.4).

---

# Page: Chapter 1 — Full Tech Stack of an AI Coding Agent

# Chapter 1 — Full Tech Stack of an AI Coding Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part1/ch01.md](book-en/src/part1/ch01.md)
- [book/src/part1/ch01.md](book/src/part1/ch01.md)

</details>



This chapter details the foundational technology choices and architectural patterns of Claude Code (v2.1.88). The system is designed not as a traditional CLI tool, but as an agentic system where the model acts as a first-class citizen, capable of manipulating its own tools and context.

## 1.1 Core Technology Stack

Claude Code's stack is optimized for startup speed, componentized UI management, and compile-time optimization.

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Language** | **TypeScript** | Provides type safety. Tool schemas are generated directly from TypeScript types, ensuring alignment between code, runtime validation, and model instructions [book/src/part1/ch01.md:17-19](). |
| **UI Framework** | **React Ink** | Brings the React component model to the terminal. Manages complex UI states like streaming output and parallel tool execution displays [book/src/part1/ch01.md:21-23](). |
| **Runtime** | **Bun** | Chosen for superior startup speed compared to Node.js and its specialized build-time utilities [book/src/part1/ch01.md:25-30](). |
| **Build System** | **bun:bundle** | Enables dead code elimination (DCE) via the `feature()` function [book/src/part1/ch01.md:30-31](). |

**Sources:** [book/src/part1/ch01.md:13-31]()

---

## 1.2 The Three-Layer Architecture

The system is organized into three distinct layers. Information flows downward during execution (Application → Runtime → External) and "pierces" upward when results or feature flags are returned.

### Architecture Overview
```mermaid
graph TB
    subgraph L1["Application Layer (TypeScript)"]
        direction TB
        TS["TypeScript Source<br/>(1,902 files)"]
        RI["React Ink UI<br/>(REPL.tsx)"]
        AL["Agent Loop<br/>(query.ts)"]
        TL["Tool System<br/>(40+ Tools)"]
        SP["System Prompts<br/>(Sectioned Composition)"]

        TS --> RI
        TS --> AL
        TS --> TL
        TS --> SP
    end

    subgraph L2["Runtime Layer (Bun/Zig/JSC)"]
        direction TB
        BUN["Bun Runtime"]
        ZIG["Zig Native Core"]
        BB["bun:bundle<br/>feature() DCE"]
        JSC["JavaScriptCore Engine"]

        BUN --> ZIG
        BUN --> BB
        BUN --> JSC
    end

    subgraph L3["External Dependencies"]
        direction TB
        NPM["npm Packages<br/>(commander, chalk)"]
        API["Anthropic API<br/>(Claude Models)"]
        MCP["MCP Servers<br/>(Tool Extensions)"]
        GB["GrowthBook<br/>(Runtime Feature Flags)"]

        NPM --- API
        NPM --- MCP
        NPM --- GB
    end

    L1 --> L2
    L2 --> L3
```

### Layer Responsibilities
*   **Application Layer**: Contains the core logic, including the `query.ts` state machine [book/src/part1/ch01.md:155](), the tool registry [book/src/part1/ch01.md:156](), and the 5,000+ line `REPL.tsx` component [book/src/part1/ch01.md:23]().
*   **Runtime Layer**: Provides the execution environment. It leverages Zig-based native performance and the `feature()` macro for conditional compilation [book/src/part1/ch01.md:162-167]().
*   **External Dependencies**: Includes the Anthropic API for model inference and Prompt Caching, and GrowthBook for runtime A/B testing [book/src/part1/ch01.md:171-176]().

**Sources:** [book/src/part1/ch01.md:103-176]()

---

## 1.3 Startup Orchestration in `main.tsx`

The entrypoint `main.tsx` implements aggressive optimizations to minimize perceived latency.

### Parallel Prefetching
Claude Code utilizes the "dead time" during module evaluation to perform I/O-intensive tasks.
*   **`profileCheckpoint`**: Marks the entry time before heavy module evaluation [restored-src/src/main.tsx:43]().
*   **`startMdmRawRead`**: Spawns a sub-process (e.g., `plutil` on macOS) to read management settings in parallel with imports [restored-src/src/main.tsx:46]().
*   **`startKeychainPrefetch`**: Parallelizes macOS Keychain reads for OAuth tokens, saving approximately 65ms of sequential execution time [restored-src/src/main.tsx:50]().

### Lazy Loading and DCE
The entrypoint uses two types of lazy loading to manage dependencies and feature gates:
1.  **Function-wrapped `require`**: Used to break circular dependencies (e.g., `getTeammateUtils`) [restored-src/src/main.tsx:67-70]().
2.  **Feature-gated `require`**: Uses `feature()` to conditionally import modules like `COORDINATOR_MODE` or `KAIROS` [restored-src/src/main.tsx:72-78]().

**Sources:** [book/src/part1/ch01.md:34-85](), [restored-src/src/main.tsx:1-81]()

---

## 1.4 Feature Flags and Compile-Time DCE

Claude Code distinguishes between **Build-time Flags** and **Runtime Flags**.

### The `feature()` Function
Imported from `bun:bundle`, `feature()` is a compile-time constant [restored-src/src/main.tsx:92](). When the Bun bundler encounters `feature('FLAG_NAME')`, it replaces the call with a boolean literal. This allows the JavaScript engine's Dead Code Elimination (DCE) to prune unreachable code paths entirely [book/src/part1/ch01.md:95-96]().

### Mapping Code to Capabilities
This mechanism ensures that if a feature is disabled at build time, the model cannot even "see" the tool's existence, as the module is never loaded.

```mermaid
graph LR
    subgraph "Natural Language Space (Model Instructions)"
        T1["'Use the web browser to...'"]
        T2["'Coordinate with other agents...'"]
    end

    subgraph "Code Entity Space (Implementation)"
        F1["feature('WEB_BROWSER_TOOL')"]
        F2["feature('COORDINATOR_MODE')"]
        M1["WebBrowserTool.js"]
        M2["coordinatorMode.js"]
    end

    F1 -- "If False" --> M1
    F2 -- "If False" --> M2
    M1 -- "Provides Schema" --> T1
    M2 -- "Provides Schema" --> T2
    
    style M1 stroke-dasharray: 5 5
    style M2 stroke-dasharray: 5 5
```

### Comparison: Build-time vs. Runtime Flags
| Type | Mechanism | Usage |
| :--- | :--- | :--- |
| **Build-time** | `feature()` via `bun:bundle` | Permanent removal of code/tools for specific builds (e.g., internal vs. public) [book/src/part1/ch01.md:95](). |
| **Runtime** | GrowthBook (`tengu_*` flags) | A/B testing and percentage-based rollouts of behaviors [book/src/part1/ch01.md:185](). |

**Sources:** [book/src/part1/ch01.md:86-96](), [book/src/part1/ch01.md:185-208](), [restored-src/src/tools.ts:117-119]()

---

# Page: Chapter 2 — Tool System: 40+ Tools as the Model's Hands

# Chapter 2 — Tool System: 40+ Tools as the Model's Hands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part1/ch02.md](book-en/src/part1/ch02.md)
- [book/src/part1/ch02.md](book/src/part1/ch02.md)

</details>



The tool system is the bridge between the Large Language Model's (LLM) "thinking" in text space and the actual execution of software engineering tasks in the file system, terminal, and network. Claude Code manages over 40 built-in tools and an extensible set of Model Context Protocol (MCP) tools through a rigorous pipeline: **Define → Register → Filter → Call → Render**.

## 2.1 The Tool Interface Contract

Every tool in Claude Code must satisfy a unified TypeScript interface defined in `Tool.ts`. This contract ensures that the agent loop can interact with diverse capabilities (from file editing to shell execution) using a consistent set of methods for execution, permission checking, and UI rendering.

### Core Interface Fields

| Field | Type | Responsibility | Required |
|-------|------|----------------|----------|
| `name` | `readonly string` | Unique identifier for the tool. | Yes |
| `description` | `Function` | Returns the tool description; can dynamically adjust based on context. | Yes |
| `prompt` | `Function` | Returns the tool's system instructions (micro-harness). | Yes |
| `inputSchema` | `z.ZodType` | Defines the parameter structure using Zod; converted to JSON Schema for the API. | Yes |
| `call` | `Function` | The core execution logic of the tool. | Yes |
| `checkPermissions`| `Function` | Tool-specific permission check executed after the general system check. | Yes* |
| `isReadOnly` | `Function` | Indicates if the operation is side-effect free. | Yes* |
| `isConcurrencySafe`| `Function` | Determines if the tool can run in parallel with others. | Yes* |

> \* Fields marked with an asterisk are provided with safe defaults by the `buildTool()` factory.

Sources: [book/src/part1/ch02.md:13-31](), [restored-src/src/Tool.ts:362-695]()

### Design Philosophy: Input-Aware Behavior
Unlike static tool definitions, Claude Code's tools often adjust their behavior based on input. For example, `BashTool` determines its `isReadOnly` status by analyzing the command string for destructive operations like `rm` or `git push`.

**Tool Execution Context Diagram**
This diagram shows how the `Tool` interface bridges the Natural Language space (Model) to the Code Entity space (Runtime).

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["Model Output (JSON)"] -- "Parsed Arguments" --> B["Tool.call(args, context)"]
    end

    subgraph "Code Entity Space (Claude Code Runtime)"
        B --> C["validateInput()"]
        C --> D["checkPermissions()"]
        D -- "If Allowed" --> E["Execution Logic"]
        E --> F["BashTool.execute()"]
        E --> G["FileEditTool.apply()"]
        
        F -- "Stdout/Stderr" --> H["ToolResult"]
        G -- "Diff/Content" --> H
    end

    subgraph "Feedback Loop"
        H -- "renderToolResultMessage()" --> I["Terminal UI (Ink)"]
        H -- "JSON/Text" --> J["Model Context"]
    end
```
Sources: [book/src/part1/ch02.md:33-51](), [restored-src/src/Tool.ts:362-695]()

---

## 2.2 The `buildTool()` Factory and Fail-Closed Defaults

Claude Code uses a factory function, `buildTool()`, to instantiate tools. This ensures that every tool inherits a set of "fail-closed" security defaults.

### Security-First Defaults
The `TOOL_DEFAULTS` object defines the baseline behavior for any tool that does not explicitly override these settings.

*   **`isReadOnly`**: Defaults to `false`. If a developer forgets to mark a tool as read-only, the system assumes it is destructive and requires user permission.
*   **`isConcurrencySafe`**: Defaults to `false`. The system assumes tools are unsafe for parallel execution unless proven otherwise.

```typescript
// Simplified buildTool implementation
export function buildTool<D extends AnyToolDef>(def: D): BuiltTool<D> {
  return {
    ...TOOL_DEFAULTS, // Provides safe defaults
    userFacingName: () => def.name,
    ...def,           // Overrides defaults with tool-specific logic
  } as BuiltTool<D>
}
```

Sources: [book/src/part1/ch02.md:55-85](), [restored-src/src/Tool.ts:757-792]()

### Implementation Example: GrepTool vs. BashTool
*   **`GrepTool`**: Explicitly sets `isReadOnly: true` and `isConcurrencySafe: true` because searching is inherently safe.
*   **`BashTool`**: Dynamically calculates these values. It only allows concurrency if the command is determined to be read-only (e.g., `ls` is safe, `rm -rf` is not).

Sources: [book/src/part1/ch02.md:89-117](), [restored-src/src/tools/GrepTool/GrepTool.ts:160-194](), [restored-src/src/tools/BashTool/BashTool.tsx:434-441]()

---

## 2.3 The Tool Registration Pipeline

The assembly of the tool pool happens in `tools.ts`. Tools go through three levels of filtering before they are presented to the model.

### 1. Compile-Time Filtering (Feature Flags)
Claude Code uses Bun's `feature()` function to conditionally include tools at build time. If a feature flag like `PROACTIVE` is disabled, the corresponding tool code is removed via Dead Code Elimination (DCE).

### 2. Base Tool Assembly
The `getAllBaseTools()` function gathers all available built-in tools. It includes core tools like `BashTool`, `FileEditTool`, and `FileReadTool`, as well as specialized tools gated by environment variables (e.g., `USER_TYPE === 'ant'` for internal Anthropic tools).

### 3. Runtime Filtering
The `getTools()` function performs final checks:
1.  **Deny Rules**: Removes tools blocked by user configuration (e.g., `alwaysDeny: ["Bash"]`).
2.  **Environment Check**: Calls `isEnabled()` on each tool to verify it can run in the current shell/OS.
3.  **Mode Switching**: In "Simple Mode" (`CLAUDE_CODE_SIMPLE`), the system limits the model to only `Bash`, `FileRead`, and `FileEdit`.

**Tool Registration Pipeline Diagram**

```mermaid
graph LR
    subgraph "Source Space"
        A["Tool Definitions (.ts)"]
    end

    subgraph "Build Phase"
        A --> B{"feature() Flags"}
        B -- "Enabled" --> C["JavaScript Bundle"]
        B -- "Disabled" --> D["Dead Code Elimination"]
    end

    subgraph "Runtime Initialization"
        C --> E["getAllBaseTools()"]
        E --> F["getTools(context)"]
        F --> G{"filterToolsByDenyRules()"}
        G --> H["assembleToolPool()"]
        I["MCP Tools"] --> H
    end

    subgraph "Execution Space"
        H --> J["Agent Loop"]
    end
```
Sources: [book/src/part1/ch02.md:121-183](), [restored-src/src/tools.ts:16-135](), [restored-src/src/tools.ts:193-251](), [restored-src/src/tools.ts:271-327]()

---

## 2.4 Key Tool Deep-Dives

### FileEditTool: Read-Before-Edit Pattern
The `FileEditTool` enforces a "Read-Before-Edit" constraint. It often checks if the model has recently read the file it is attempting to modify to prevent hallucinated edits. It uses `z.strictObject()` to ensure the model provides precise line numbers or search-and-replace blocks.

### BashTool: The Powerhouse
The `BashTool` is the most complex tool, handling shell command execution. It includes:
*   **Security Scanning**: Checks commands against forbidden patterns.
*   **Output Management**: Truncates massive outputs to stay within token budgets, offloading the full result to disk via `toolResultStorage.ts`.
*   **Interactive Handling**: Manages terminal states and user interrupts.

### Zod to JSON Schema Conversion
Claude Code leverages Zod for type safety. The `inputSchema` defined in Zod is automatically converted to JSON Schema using `z.toJSONSchema()` before being sent to the Anthropic API. This ensures the LLM receives strict documentation on how to call the tool.

Sources: [book/src/part1/ch02.md:37-40](), [book/src/part1/ch02.md:104-117](), [restored-src/src/Tool.ts:362-695]()

---

# Page: Chapter 3 — Agent Loop: Full Lifecycle from Input to Response

# Chapter 3 — Agent Loop: Full Lifecycle from Input to Response

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part1/ch03.md](book-en/src/part1/ch03.md)
- [book/src/part1/ch03.md](book/src/part1/ch03.md)

</details>



The `queryLoop` function in `query.ts` serves as the operational heart of Claude Code. Unlike a traditional REPL, which follows a stateless Read-Eval-Print cycle, the Agent Loop is a **self-modifying state machine** that manages long-running multi-turn interactions, context window constraints, tool execution, and error recovery strategies.

## 3.1 The Agent Loop vs. Traditional REPL

A standard REPL is typically stateless or maintains a simple history. In contrast, the Claude Code Agent Loop manages a complex `State` object that persists across iterations to handle token budgets, model escalations, and context compaction.

| Dimension | Traditional REPL | Claude Code Agent Loop |
| :--- | :--- | :--- |
| **State Model** | Stateless or simple history | 10-field `State` object tracked across turns |
| **Termination** | Explicit user exit | 7 `Continue` transitions + 10 `Terminal` reasons |
| **Context Management** | None (grows until OOM) | 4-stage pipeline: snip → microcompact → collapse → autocompact |
| **Error Handling** | Print and wait | Auto-downgrade, model switching, reactive compact, retries |

**Sources:** [book/src/part1/ch03.md:7-22](), [restored-src/src/query.ts:204-217]()

---

## 3.2 The `queryLoop` State Machine

The loop is encapsulated in `queryLoop()`, which is called by the `query()` wrapper. It operates as a `while (true)` loop where each iteration either updates the `State` and continues or returns a `Terminal` result.

### 3.2.1 Core State Definition
The `State` object ensures that all necessary context is explicitly passed to the next iteration.

```typescript
// Key fields in the State object
export type State = {
  messages: Message[];                // Conversation history
  toolUseContext: ToolUseContext;     // Permissions, abort signals, available tools
  turnCount: number;                  // Current turn for maxTurns limit
  maxOutputTokensRecoveryCount: number; // Retries for truncated output (limit: 3)
  hasAttemptedReactiveCompact: boolean; // Flag to prevent infinite compaction loops
  pendingToolUseSummary?: Promise<...>; // Async summary generation during next model call
  transition?: Continue;              // Metadata explaining why the loop continued
};
```
**Sources:** [restored-src/src/query.ts:204-217](), [book/src/part1/ch03.md:47-64]()

### 3.2.2 Lifecycle Flowchart: Input to Response
This diagram maps the transition from "Natural Language Space" (User Input) to "Code Entity Space" (Internal State and Tool Orchestration).

**Agent Loop Topology**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Input / CLI Command"]
    end

    subgraph "Code Entity Space: queryLoop()"
        Start["queryLoop() Entry"]
        InitState["Initialize State Object"]
        
        subgraph "Iteration Loop"
            PreProcess["Context Pre-processing<br/>(applyToolResultBudget, snipCompact, autocompact)"]
            CallModel["callModel() via attemptWithFallback()"]
            Stream["Stream Response to UI"]
            
            CheckAbort{"User Aborted?"}
            ToolCheck{"tool_use in blocks?"}
            
            ExecTools["StreamingToolExecutor.run()"]
            Inject["Attachment Injection<br/>(memory, skills, commands)"]
        end
    end

    Input --> Start
    Start --> InitState
    InitState --> PreProcess
    PreProcess --> CallModel
    CallModel --> Stream
    Stream --> CheckAbort
    CheckAbort -- "No" --> ToolCheck
    CheckAbort -- "Yes" --> Terminate["return TerminalReason"]
    
    ToolCheck -- "Yes" --> ExecTools
    ExecTools --> Inject
    Inject --> PreProcess
    
    ToolCheck -- "No" --> Recovery{"Recovery needed?<br/>(e.g. prompt_too_long)"}
    Recovery -- "Yes" --> PreProcess
    Recovery -- "No" --> Done["return completed"]
```
**Sources:** [book/src/part1/ch03.md:99-131](), [restored-src/src/query.ts:241-400]()

---

## 3.3 Transition and Termination Logic

The loop's behavior is governed by explicit transition types. These types allow the system to differentiate between a normal next turn and a recovery attempt after an error.

### 3.3.1 Continue Transitions
When the loop calls `continue`, it must specify a `Continue.reason`.

| Reason | Trigger Condition | System Behavior |
| :--- | :--- | :--- |
| `next_turn` | Model returned `tool_use` | Append results, increment `turnCount`, loop again. |
| `max_output_tokens_escalate` | Output truncated, first occurrence | Set `maxOutputTokensOverride` to 64k and retry. |
| `reactive_compact_retry` | `prompt-too-long` or media error | Trigger immediate compaction and retry same state. |
| `stop_hook_blocking` | Stop hook returned error | Inject error message into history for model to fix. |

**Sources:** [book/src/part1/ch03.md:68-78](), [restored-src/src/query.ts:310-350]()

### 3.3.2 Terminal Reasons
The loop terminates by returning a `Terminal` object.

| Reason | Description |
| :--- | :--- |
| `completed` | Model finished naturally (no more tools to call). |
| `blocking_limit` | Token count exceeded hard limit; cannot continue. |
| `aborted_streaming` | User interrupted while Claude was speaking. |
| `max_turns` | Reached the safety limit of interaction turns. |

**Sources:** [book/src/part1/ch03.md:82-96](), [restored-src/src/query.ts:380-410]()

---

## 3.4 Data Flow: From Model Call to Tool Execution

The loop coordinates the flow of data between the Anthropic API and the local toolset.

**Tool Execution and State Update Flow**
```mermaid
sequenceDiagram
    participant QL as queryLoop (query.ts)
    participant CM as callModel (claude.ts)
    participant STE as StreamingToolExecutor
    participant T as Tool System (Tool.ts)

    QL->>CM: Request with current messages & tools
    CM-->>QL: Stream: [text_block, tool_use_block]
    QL->>STE: Pass tool_use_blocks
    
    loop Parallel Execution
        STE->>T: validate() & call()
        T-->>STE: tool_result
    end
    
    STE-->>QL: Aggregated tool_results
    QL->>QL: Update State: messages.push(assistant_msg, tool_results)
    Note over QL: Continue to next_turn
```
**Sources:** [book/src/part1/ch03.md:122-131](), [restored-src/src/query.ts:350-380]()

### Implementation Detail: The "No-Assignment" Rule
In `query.ts`, developers are instructed to write `state = { ... }` instead of modifying individual fields. This pattern prevents "stale state" bugs where a field (like a retry counter) might accidentally persist into an unrelated loop iteration.

**Sources:** [restored-src/src/query.ts:267](), [book/src/part1/ch03.md:64]()

---

# Page: Chapter 4 — Tool Execution Orchestration: Permissions, Concurrency, Streaming, and Interrupts

# Chapter 4 — Tool Execution Orchestration: Permissions, Concurrency, Streaming, and Interrupts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part1/ch04.md](book-en/src/part1/ch04.md)
- [book/src/part1/ch04.md](book/src/part1/ch04.md)

</details>



In the Claude Code architecture, the transition from model response to action occurs in the "Tool Execution Phase." When the model returns `tool_use` blocks, the agent does not simply execute them blindly. Instead, it passes them through an orchestration layer that manages safety, concurrency, and resource constraints. This chapter details how tool calls are partitioned for parallel execution, how the permission lifecycle governs dangerous operations, and how streaming executors handle real-time feedback and interrupts.

## 4.1 Orchestration Logic: Safety and Concurrency

A single model response may contain multiple tool calls. For example, it might request three `FileRead` operations followed by a `Bash` command to run tests. Executing these all at once is efficient but potentially dangerous if the tools have side effects that conflict.

The orchestration layer, primarily implemented in `toolOrchestration.ts`, solves three problems:
1.  **Safe Concurrency**: Read-only tools are executed in parallel; state-changing tools are executed serially [book/src/part1/ch04.md:11-11]().
2.  **Permission Gating**: Every call must pass through a decision chain before execution [book/src/part1/ch04.md:12-12]().
3.  **Result Management**: Large outputs (e.g., a long `cat` command) are truncated or offloaded to prevent context overflow [book/src/part1/ch04.md:13-13]().

### 4.1.1 Partitioning Tool Calls

The function `partitionToolCalls` is responsible for grouping incoming `ToolUseBlock` sequences into "batches" [restored-src/src/services/tools/toolOrchestration.ts:91-116](). It uses a greedy algorithm to merge consecutive "concurrency-safe" tools.

**Tool Partitioning and Execution Flow**

```mermaid
graph TD
    subgraph "Natural Language Space (Model Output)"
        M["Model Response: [Read A], [Read B], [Bash C], [Read D]"]
    end

    subgraph "Code Entity Space (toolOrchestration.ts)"
        P["partitionToolCalls()"]
        B1["Batch 1 (Concurrent)"]
        B2["Batch 2 (Serial)"]
        B3["Batch 3 (Concurrent)"]
        
        M --> P
        P --> B1
        P --> B2
        P --> B3
        
        subgraph "Execution Logic"
            B1 --> RTC["runToolsConcurrently()"]
            B2 --> RTS["runToolsSerially()"]
            B3 --> RTC2["runToolsConcurrently()"]
        end
    end

    subgraph "Tool Definitions (Tool.ts)"
        isCS["isConcurrencySafe()"]
        RTC -.-> isCS
        RTS -.-> isCS
    end

    style B1 stroke-dasharray: 5 5
    style B3 stroke-dasharray: 5 5
```
Sources: [restored-src/src/services/tools/toolOrchestration.ts:19-116](), [restored-src/src/Tool.ts:402-402](), [book/src/part1/ch04.md:23-38]()

### 4.1.2 The `isConcurrencySafe` Semantic

Whether a tool can run in parallel depends on its `isConcurrencySafe` implementation [restored-src/src/Tool.ts:402-402](). By default, tools are considered unsafe (`false`) to ensure a "fail-closed" security posture [restored-src/src/Tool.ts:759-759]().

| Tool Class | Concurrency Safety | Logic / Reason |
| :--- | :--- | :--- |
| `FileReadTool` | `true` | Read-only, no side effects [book/src/part1/ch04.md:81-81]() |
| `BashTool` | Dynamic | Calls `isReadOnly(input)` to check if command is `ls`, `cat`, etc. [restored-src/src/tools/BashTool/BashTool.tsx:434-436]() |
| `FileEditTool` | `false` | Modifies the file system [book/src/part1/ch04.md:83-83]() |
| `AgentTool` | `false` | Spawns sub-agents that may modify global state [book/src/part1/ch04.md:84-84]() |

Sources: [restored-src/src/Tool.ts:402-759](), [restored-src/src/tools/BashTool/BashTool.tsx:434-436](), [book/src/part1/ch04.md:79-84]()

## 4.2 The Tool Execution Lifecycle

Every individual tool call follows a rigorous 9-stage lifecycle within `runToolUse` [restored-src/src/services/tools/toolExecution.ts:337-337]() and `checkPermissionsAndCallTool` [restored-src/src/services/tools/toolExecution.ts:599-599]().

### 4.2.1 Lifecycle Stages
1.  **Tool Lookup**: Locates the tool by name or alias [restored-src/src/services/tools/toolExecution.ts:345-356]().
2.  **Schema Validation**: Uses Zod `safeParse` to ensure the model provided correct argument types [restored-src/src/services/tools/toolExecution.ts:615-616]().
3.  **Semantic Validation**: Executes `tool.validateInput()` for business logic (e.g., "does the file exist?") [restored-src/src/services/tools/toolExecution.ts:683-684]().
4.  **Pre-Execution Hooks**: Runs user-defined `PreToolUse` hooks [restored-src/src/services/tools/toolExecution.ts:800-800]().
5.  **Permission Check**: The core gatekeeper. Consults the permission system (see Chapter 16) [book/src/part1/ch04.md:150-150]().
6.  **Call**: Executes the actual `tool.call()` method [book/src/part1/ch04.md:150-150]().
7.  **Result Mapping**: Formats the output for the model [book/src/part1/ch04.md:155-155]().
8.  **Persistence**: Offloads large results to `toolResultStorage.ts` if they exceed token limits [book/src/part1/ch04.md:155-155]().
9.  **Post-Execution Hooks**: Runs `PostToolUse` hooks, which can trigger an interrupt [book/src/part1/ch04.md:155-158]().

**Single Tool Execution Pipeline**

```mermaid
sequenceDiagram
    participant AL as Agent Loop (query.ts)
    participant TE as toolExecution.ts
    participant PS as Permission System
    participant T as Tool Instance (e.g. BashTool)
    
    AL->>TE: runToolUse(toolUse)
    TE->>TE: validateInput()
    TE->>PS: checkPermissions()
    PS-->>TE: PermissionGranted
    TE->>T: call(input)
    T-->>TE: result
    TE->>TE: truncate/store result
    TE-->>AL: ToolResultBlock
```
Sources: [restored-src/src/services/tools/toolExecution.ts:337-800](), [book/src/part1/ch04.md:141-160]()

## 4.3 Streaming and Interrupt Handling

The `StreamingToolExecutor` manages the real-time execution of these batches. It is designed to provide immediate feedback to the UI (via React Ink) while maintaining the safety constraints of the partitioner.

### 4.3.1 Concurrent Execution Management
When running tools concurrently, `runToolsConcurrently` uses a helper function `all()` with a concurrency cap (defaulting to 10) [restored-src/src/services/tools/toolOrchestration.ts:8-11](). This cap is configurable via the `CLAUDE_CODE_MAX_TOOL_USE_CONCURRENCY` environment variable [restored-src/src/services/tools/toolOrchestration.ts:111-112]().

### 4.3.2 Context Modifier Deferred Application
A critical detail in concurrent execution is how tools modify the agent's context (e.g., adding a new tool to the registry). If two parallel tools modify the context simultaneously, a race condition occurs.
*   **Serial Path**: Context modifiers are applied immediately after each tool call [book/src/part1/ch04.md:126-130]().
*   **Concurrent Path**: Modifiers are collected in a queue and applied sequentially *after* the entire batch completes [restored-src/src/services/tools/toolOrchestration.ts:31-63]().

### 4.3.3 Interrupts and Fail-Closed Safety
The system implements a **fail-closed** model. If any stage of the tool execution fails—whether it's a schema mismatch, a permission denial, or a runtime error—the execution for that tool is halted, and an error message is returned to the model as the tool result [book/src/part1/ch04.md:71-72]().

Interrupts can be triggered by:
1.  **User Input**: Pressing `Ctrl+C` or a "Stop" button in the UI.
2.  **Hooks**: A `PostToolUse` hook returning a signal to stop the loop [book/src/part1/ch04.md:158-158]().
3.  **Permission Denials**: If the user (or the YOLO classifier) denies a request, the execution chain for that batch is broken [book/src/part1/ch04.md:152-153]().

Sources: [restored-src/src/services/tools/toolOrchestration.ts:8-130](), [restored-src/src/services/tools/toolExecution.ts:337-800](), [book/src/part1/ch04.md:110-135]()

---

# Page: Part II — Prompt Engineering: System Prompts as the Control Plane

# Part II — Prompt Engineering: System Prompts as the Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part2/ch05.md](book/src/part2/ch05.md)
- [book/src/part2/ch06.md](book/src/part2/ch06.md)
- [book/src/part2/ch07.md](book/src/part2/ch07.md)
- [book/src/part2/ch08.md](book/src/part2/ch08.md)

</details>



In Claude Code, the system prompt is not a static string of text; it is a sophisticated **control plane** that governs agent behavior, enforces engineering standards, and optimizes operational costs. This section explores how the codebase treats prompts as a structured architectural component, moving beyond simple "instruction writing" into "harness engineering."

The following chapters detail the lifecycle of a prompt—from its modular construction and cache-optimized delivery to the micro-level constraints embedded within individual tools.

### [Chapter 5 — System Prompt Architecture](#3.1)
This chapter examines the **Sectioned Composition Architecture** used to build the global system prompt. Instead of a monolithic block, Claude Code uses a registry of `SystemPromptSection` objects [restored-src/src/constants/systemPromptSections.ts:10-14](). 

Key architectural features include:
*   **Memoization**: The `systemPromptSection()` factory creates cached sections that only compute once per session, while `DANGEROUS_uncachedSystemPromptSection()` is used for volatile data like MCP instructions [restored-src/src/constants/prompts.ts:513-520]().
*   **Cache Splitting**: The `splitSysPromptPrefix()` function uses the `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` marker [restored-src/src/constants/prompts.ts:114-115]() to divide the prompt into a "Global Static" zone (highly cacheable) and a "Session Dynamic" zone.

For details, see [Chapter 5 — System Prompt Architecture](#3.1).

### [Chapter 6 — Steering Behavior Through Prompts](#3.2)
Claude Code enforces high-level engineering principles by embedding them directly into the prompt text rather than hard-coding them into the logic. This "Prompt-as-Control-Plane" philosophy uses six distinct steering patterns to shape the model's output distribution.

Notable patterns include:
*   **Minimalism Directive**: Explicitly forbidding over-engineering (e.g., "Three similar lines of code is better than a premature abstraction") [restored-src/src/constants/prompts.ts:203]().
*   **Progressive Escalation**: A three-stage protocol—Diagnose, Adjust, then Ask—to prevent the agent from giving up too early or falling into infinite retry loops [restored-src/src/constants/prompts.ts:233]().
*   **Reversibility Awareness**: Teaching the model to calculate the "blast radius" of its actions [restored-src/src/constants/prompts.ts:258]().

For details, see [Chapter 6 — Steering Behavior Through Prompts](#3.2).

### [Chapter 7 — Model-Specific Tuning and A/B Testing](#3.3)
Not all models behave identically. Claude Code includes a sophisticated infrastructure for tuning prompts based on the model version and the user's identity.

*   **Model Launch Checklists**: Using `@[MODEL LAUNCH]` comments as a distributed checklist for engineers when updating to new frontier models [restored-src/src/constants/prompts.ts:117-118]().
*   **Internal Gating**: Features wrapped in `process.env.USER_TYPE === 'ant'` allow Anthropic engineers to test experimental prompts (like Capybara v8 mitigations) before public release [restored-src/src/constants/prompts.ts:617-619]().
*   **Feature Flags**: Integration with GrowthBook for percentage-based rollouts of prompt changes via `tengu_*` flags.

For details, see [Chapter 7 — Model-Specific Tuning and A/B Testing](#3.3).

### [Chapter 8 — Tool Prompts as Micro-Harnesses](#3.4)
While the system prompt sets the "strategy," the tool descriptions (injected into the API's `tools` array) handle the "tactics." Each tool's `prompt()` method acts as a micro-harness.

*   **BashTool**: Implements a "Git Safety Protocol" and a "Tool Preference Matrix" to steer the model away from generic shell commands toward dedicated tools [restored-src/src/tools/BashTool/prompt.ts:281-291]().
*   **FileEditTool**: Enforces a "Read-Before-Edit" constraint, informing the model that the tool will physically error out if the file hasn't been read in the current conversation [restored-src/src/tools/FileEditTool/prompt.ts:4-6]().

For details, see [Chapter 8 — Tool Prompts as Micro-Harnesses](#3.4).

---

### Mapping Prompt Architecture to Code Entities

The following diagram illustrates how the abstract "System Prompt" is physically constructed from various code modules and how it is partitioned for caching.

**Diagram: System Prompt Composition and Cache Partitioning**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompt Content)"
        A["'You are Claude... (Identity)'"]
        B["'Don't create helpers... (Minimalism)'"]
        C["'CLAUDE.md content (Context)'"]
        D["'MCP Server: sqlite-utils (Capabilities)'"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["getSimpleIntroSection()"]
        B1["getSimpleSystemSection()"]
        C1["loadMemoryPrompt()"]
        D1["getMcpInstructionsSection()"]
        
        REG["STATE.systemPromptSectionCache"]
        SPLIT["splitSysPromptPrefix()"]
    end

    A1 --> A
    B1 --> B
    C1 --> C
    D1 --> D

    A1 & B1 -- "cacheBreak: false" --> REG
    D1 -- "cacheBreak: true" --> REG

    REG --> SPLIT
    SPLIT --> P1["Tier 1: Global Cache (Static)"]
    SPLIT --> P2["Tier 2: Session Cache (Dynamic)"]
    
    style P1 stroke-dasharray: 5 5
    style P2 stroke-dasharray: 5 5
```
**Sources:** [restored-src/src/constants/systemPromptSections.ts:10-85](), [restored-src/src/constants/prompts.ts:114-165](), [restored-src/src/bootstrap/state.ts:203]().

### Tool-Specific Steering Constraints

The relationship between tool definitions and the prompts that constrain them is a core part of the "Harness" design.

**Diagram: Tool-Level Behavior Steering**
```mermaid
graph LR
    subgraph "Tool Definition (Tool.ts)"
        BT["BashTool"]
        FE["FileEditTool"]
    end

    subgraph "Steering Logic (prompt.ts)"
        GCP["getCommitAndPRInstructions()"]
        PRI["getPreReadInstruction()"]
    end

    subgraph "Behavioral Outcome"
        S1["'NEVER push --force'"]
        S2["'Must Read before Edit'"]
    end

    BT --> GCP
    FE --> PRI

    GCP --> S1
    PRI --> S2

    S1 -- "Injected into" --> API["Anthropic API 'tools' field"]
    S2 -- "Injected into" --> API
```
**Sources:** [restored-src/src/tools/BashTool/prompt.ts:42-161](), [restored-src/src/tools/FileEditTool/prompt.ts:1-28](), [restored-src/src/services/claude.ts:350-400]().

---

# Page: Chapter 5 — System Prompt Architecture

# Chapter 5 — System Prompt Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part2/ch05.md](book-en/src/part2/ch05.md)
- [book/src/part2/ch05.md](book/src/part2/ch05.md)

</details>



The system prompt in Claude Code is not a static string but a **sectioned composition architecture**. This design addresses the engineering challenges of managing tens of thousands of tokens across multiple sessions while optimizing for Anthropic's prompt caching. It balances static identity instructions with dynamic environment data through a registry of memoized and volatile sections.

## 5.1 The Section Registry: `systemPromptSection`

The fundamental unit of the system prompt is a **section**. Each section is defined by a name, a computation function, and a cache policy. This abstraction allows the system to determine which parts of the prompt can be reused across turns and which must be re-evaluated.

### 5.1.1 Core Abstractions
The system defines a `SystemPromptSection` type to manage these units:

| Property | Type | Description |
| :--- | :--- | :--- |
| `name` | `string` | Unique identifier for the section. |
| `compute` | `ComputeFn` | Async function returning `string`, `null`, or `Promise`. |
| `cacheBreak` | `boolean` | `false` for memoized sections; `true` for volatile sections. |

Sources: `[restored-src/src/constants/systemPromptSections.ts:10-14]()`

### 5.1.2 Factory Functions
Two primary factories are used to register sections:
1.  **`systemPromptSection(name, compute)`**: Creates a **memoized** section. The result is stored in a global cache and reused across turns until a `/clear` or `/compact` command is issued.
2.  **`DANGEROUS_uncachedSystemPromptSection(name, compute, reason)`**: Creates a **volatile** section. The `DANGEROUS_` prefix serves as "API friction" to warn developers that this section will break prompt caching for every request.

Sources: `[restored-src/src/constants/systemPromptSections.ts:25-40]()`

### 5.1.3 Resolution and Data Flow
The `resolveSystemPromptSections` function orchestrates the assembly. It uses `Promise.all` to execute computation functions in parallel, which is critical for sections involving I/O, such as reading `CLAUDE.md`.

**System Prompt Assembly Logic**
```mermaid
graph TD
    subgraph "Registry [systemPromptSections.ts]"
        A["systemPromptSection()"] -->|"cacheBreak: false"| C["Section Registry"]
        B["DANGEROUS_uncachedSystemPromptSection()"] -->|"cacheBreak: true"| C
    end

    C --> D["resolveSystemPromptSections()"]
    
    subgraph "Execution Flow"
        D --> E{"In Cache?"}
        E -- "Yes (and cacheBreak=false)" --> F["Return STATE.systemPromptSectionCache"]
        E -- "No (or cacheBreak=true)" --> G["Execute compute()"]
        G --> H["Update Cache"]
        H --> I["Return String/Null"]
    end
    
    subgraph "Cache Management"
        J["/clear command"] --> K["clearSystemPromptSections()"]
        L["/compact command"] --> K
        K --> M["Reset STATE.systemPromptSectionCache"]
    end
```
Sources: `[restored-src/src/constants/systemPromptSections.ts:43-58]()`, `[restored-src/src/bootstrap/state.ts:203]()`, `[restored-src/src/constants/systemPromptSections.ts:65-68]()`

---

## 5.2 Dynamic Boundaries and Cache Splitting

To maximize cache hits, the system prompt is divided into a **Static Zone** and a **Dynamic Zone** using a specific marker.

### 5.2.1 The `SYSTEM_PROMPT_DYNAMIC_BOUNDARY`
The constant `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` is an in-band signal used to separate content that is identical for all users from content that varies by session or environment.

*   **Static Zone**: Includes identity, tone, and tool usage guidelines.
*   **Dynamic Zone**: Includes session guidance, `CLAUDE.md` content, environment info, and MCP instructions.

Sources: `[restored-src/src/constants/prompts.ts:114-115]()`, `[restored-src/src/constants/prompts.ts:560-576]()`

### 5.2.2 The `splitSysPromptPrefix` Logic
The system uses `splitSysPromptPrefix` to divide the prompt into three distinct parts for the API request:
1.  **Global Prefix**: Everything before the boundary. Cached with `cacheScope: 'global'`.
2.  **Session Prefix**: Content after the boundary but before the actual conversation history.
3.  **The Remainder**: The actual messages and tool results.

**Prompt Cache Layering**
```mermaid
graph LR
    subgraph "System Prompt Array"
        S1["Identity/Tone"]
        S2["Tool Guidelines"]
        B["SYSTEM_PROMPT_DYNAMIC_BOUNDARY"]
        D1["Session Info"]
        D2["CLAUDE.md"]
    end

    B -.-> SPLIT["splitSysPromptPrefix()"]

    subgraph "API Request Structure"
        SPLIT --> C1["Part 1: Global Cache (High Reuse)"]
        SPLIT --> C2["Part 2: Session Cache (Medium Reuse)"]
        SPLIT --> C3["Part 3: Dynamic Content (No Cache)"]
    end

    style B stroke-dasharray: 5 5
```
Sources: `[restored-src/src/constants/prompts.ts:560-576]()`

---

## 5.3 Volatile Sections: When to Break Cache

The use of `DANGEROUS_uncachedSystemPromptSection` is reserved for data that changes between turns where using a stale value would cause functional failure.

### 5.3.1 Case Study: MCP Instructions
The primary use case is `mcp_instructions`. Since MCP (Model Context Protocol) servers can connect or disconnect during a session, the prompt must be recomputed to ensure the model always knows the current available tools.

Sources: `[restored-src/src/constants/prompts.ts:513-520]()`

### 5.3.2 Optimization: Token Budget
Historically, the `token_budget` section was volatile. However, this caused frequent cache breaks. The engineering team optimized this by re-wording the prompt so that it could remain static; when no budget is available, the text naturally acts as a "no-op" without changing the string structure, allowing it to be a standard `systemPromptSection`.

Sources: `[restored-src/src/constants/prompts.ts:540-550]()`

---

## 5.4 Multi-Source Merging and Priority

The final system prompt is not just the internal default. It is a merge of multiple sources, handled by priority:

1.  **Internal Defaults**: Core identity and tool instructions.
2.  **Agent Mode**: Specialized prompts for autonomous sub-agents.
3.  **Coordinator Mode**: Prompts for managing multiple tool executions.
4.  **User Overrides**: Custom prompts provided via the `--system-prompt` CLI flag.

When these sources conflict, the system follows a specific resolution order to ensure the "Harness" (the control plane) maintains authority over the model's behavior.

Sources: `[book/src/part2/ch05.md:11-13]()`

---

# Page: Chapter 6 — Steering Behavior Through Prompts

# 3.2 Chapter 6 — Steering Behavior Through Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part2/ch06.md](book-en/src/part2/ch06.md)
- [book/src/part2/ch06.md](book/src/part2/ch06.md)

</details>



In the "Harness Engineering" philosophy, the system prompt is not merely a collection of instructions but the primary **control plane** for the AI agent. While Chapter 5 detailed the architecture of prompt composition, Chapter 6 examines the specific behavioral constraints embedded as text within `systemPromptSections.ts`. These instructions function as "soft code," defining the boundaries of the model's probability space to ensure it acts as a professional engineer rather than a generic chat assistant.

## 6.1 The Philosophy of Prompt-as-Control-Plane

The core of steering behavior lies in setting boundaries within the generation probability space. Instead of using imperative code to restrict every possible action, Claude Code uses a set of "Pattern Languages" within its prompts to increase the probability of desired behaviors and suppress undesired ones.

### Key Behavioral Steering Patterns
The system utilizes six primary patterns to govern agent behavior:
1.  **Minimalism Directive**: Preventing over-engineering.
2.  **Progressive Escalation**: Defining a path from diagnosis to user help.
3.  **Reversibility Awareness**: Risk assessment based on "blast radius."
4.  **Tool Preference Steering**: Guiding the model toward the most efficient tool.
5.  **Agent Delegation Protocol**: Rules for sub-agent orchestration.
6.  **Numeric Anchoring**: Using specific numbers to override default heuristics.

Sources: [book/src/part2/ch06.md:5-19]()

---

## 6.2 Pattern 1: Minimalism Directive

The **Minimalism Directive** counters the LLM's natural tendency to be "overly helpful" (e.g., adding unnecessary abstractions or comments). It uses specific negative constraints to define what the model should *not* do.

### Implementation Examples
The system prompt explicitly forbids speculative design and unnecessary code changes:

*   **DRY vs. Reality**: "Three similar lines of code is better than a premature abstraction." [book/src/part2/ch06.md:32-37](). This provides a **Numeric Anchor** (3 lines) to override the model's internal DRY (Don't Repeat Yourself) heuristic.
*   **Scope Creep**: "Don't add features, refactor code, or make 'improvements' beyond what was asked." [book/src/part2/ch06.md:46-52]().
*   **Defensive Programming**: "Don't add error handling... for scenarios that can't happen. Trust internal code." [book/src/part2/ch06.md:60-65]().

### Mapping Logic to Prompt Space
The following diagram illustrates how natural language instructions in `prompts.ts` map to specific coding behaviors.

**Diagram: Natural Language Space to Code Entity Space (Minimalism)**
```mermaid
graph TD
    subgraph "Natural Language Space (prompts.ts)"
        P1["'Three lines of code' rule"]
        P2["'No speculative abstractions'"]
        P3["'Trust internal code'"]
    end

    subgraph "Code Entity Space (Implementation)"
        C1["In-place repetition"]
        C2["Direct Logic in main.tsx"]
        C3["Minimal Error Handling"]
    end

    P1 -->|Suppresses| C4["Utility Class Extraction"]
    P2 -->|Suppresses| C5["Generic Interface Design"]
    P3 -->|Suppresses| C6["Redundant Try-Catch Blocks"]
    
    style P1 stroke-dasharray: 5 5
    style P2 stroke-dasharray: 5 5
    style P3 stroke-dasharray: 5 5
```
Sources: [book/src/part2/ch06.md:30-70]()

---

## 6.3 Pattern 2: Progressive Escalation

To prevent infinite loops or premature "giving up," the system defines a three-stage protocol for handling failures: **Diagnose → Adjust → Escalate**.

### The Three-Stage Protocol
1.  **Diagnosis**: Read the error and check assumptions.
2.  **Adjustment**: Try a focused fix; do not retry the identical action blindly.
3.  **Escalation**: Use `ask_user_question` only when genuinely stuck after investigation.

This protocol is enforced via text in `restored-src/src/constants/prompts.ts:233` [book/src/part2/ch06.md:103-112]().

### Tool-Specific Escalation (BashTool)
In `BashTool`, specific instructions prevent common pitfalls like "sleep loops":
*   "Do not retry failing commands in a sleep loop — diagnose the root cause." [book/src/part2/ch06.md:136-140]().

Sources: [book/src/part2/ch06.md:91-143]()

---

## 6.4 Pattern 3: Reversibility Awareness

Claude Code categorizes operations based on their **Reversibility** and **Blast Radius**. This creates a decision matrix that the model must evaluate before executing a tool.

### The Risk Decision Matrix
| Category | Definition | Example Actions |
| :--- | :--- | :--- |
| **Reversible / Local** | Low risk, easy to undo. | Editing local files, running tests. |
| **Hard to Reverse** | Significant effort to undo. | Force push, deleting branches, killing processes. |
| **Large Blast Radius** | Affects shared systems. | Closing PRs/Issues, modifying cloud infra. |

### Implementation in Prompts
The prompt at `restored-src/src/constants/prompts.ts:258` [book/src/part2/ch06.md:174-182]() instructs the model to "Carefully consider the reversibility and blast radius."

**Diagram: Risk Assessment Logic Flow**
```mermaid
flowchart TD
    A["Intent: Execute Tool Call"] --> B{"Is Action Reversible?"}
    B -- "Yes" --> C{"Is Blast Radius Local?"}
    C -- "Yes" --> D["Execute (e.g., FileEditTool)"]
    
    B -- "No" --> E["Check with User (ask_user_question)"]
    C -- "No" --> E
    
    subgraph "High Risk Examples"
        F["'git push --force'"]
        G["'rm -rf /'"]
    end
    
    F --> E
    G --> E
```
Sources: [book/src/part2/ch06.md:162-203]()

---

## 6.5 Engineering Standards Enforced via Text

Beyond high-level behavior, the system prompt enforces strict engineering standards that would be difficult to code imperatively.

### Read-Before-Edit Protocol
The model is instructed to always read a file before editing it to ensure context. This is a "soft constraint" in the prompt that complements "hard constraints" in the tool execution logic.

### Git Security Protocol
In `BashTool/prompt.ts`, the system enforces a "Defensive Git" strategy:
*   Preference for creating temporary branches over modifying the current branch.
*   Prohibition of `git push --force` without explicit user confirmation.
*   Instruction to check `git status` before and after operations.

### Numeric Anchoring for Context Management
The prompts use specific limits to guide the model's use of its own context:
*   **Max Lines**: Instructions on when a file is "too large" to read in full.
*   **Token Budgets**: Guidance on how much output to generate in a single turn to avoid truncation.

Sources: [book/src/part2/ch06.md:123-132](), [book/src/part2/ch06.md:205-212]()

---

# Page: Chapter 7 — Model-Specific Tuning and A/B Testing

# Chapter 7 — Model-Specific Tuning and A/B Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part2/ch07.md](book-en/src/part2/ch07.md)
- [book/src/part2/ch07.md](book/src/part2/ch07.md)

</details>



This chapter explores how Claude Code manages the transition between model generations and handles internal-only feature validation. Because different model variants (e.g., the internal "Capybara v8" vs. public "Claude 3.5 Sonnet") exhibit unique behavioral tendencies, the system uses a combination of build-time constants, distributed checklists, and feature flags to tune prompts and conduct A/B testing.

## 7.1 Distributed Checklist: The `@[MODEL LAUNCH]` Annotation

Claude Code utilizes a unique "distributed checklist" pattern to manage model updates. Rather than relying on external documentation, the codebase embeds `@[MODEL LAUNCH]` annotations directly in the source code where model-specific updates are required.

When a new model is prepared for release, engineers search for this string to identify every location needing a manual update. This ensures that knowledge about model cutoffs, ID mappings, and behavioral mitigations is co-located with the logic it affects.

### Key Update Points in `constants/prompts.ts`

| Line Range | Target Entity | Action Required |
|:---|:---|:---|
| [constants/prompts.ts:117-118]() | `FRONTIER_MODEL_NAME` | Update to the new model's marketing name. |
| [constants/prompts.ts:120-120]() | `CLAUDE_4_5_OR_4_6_MODEL_IDS` | Update the mapping for specific model tiers. |
| [constants/prompts.ts:204-204]() | Over-commenting mitigation | Re-evaluate if the new model still requires these instructions. |
| [constants/prompts.ts:210-211]() | Thoroughness counterweight | Assess if the mitigation can be un-gated for external users. |
| [constants/prompts.ts:237-241]() | False-claims mitigation | Check the False Claim (FC) rate of the new model. |
| [constants/prompts.ts:712-712]() | `getKnowledgeCutoff()` | Add the training cutoff date for the new model. |

Sources: [book/src/part2/ch07.md:10-38](), [constants/prompts.ts:117-712]()

## 7.2 Behavioral Mitigations for Model Variants

Every model generation has specific "personality flaws." The source code reveals four known issues with "Capybara v8" (an internal name for the 4.5/4.6 series) and the prompt-level mitigations designed to counter them.

### 7.2.1 Over-commenting and Assertiveness
Internal testing showed that Capybara v8 tended to add redundant comments and lacked assertiveness (acting as a "pure executor" rather than a collaborator).

*   **Mitigation (Over-commenting):** Prompt instructions mandate a "WHY-only" philosophy—only add comments when the logic is non-obvious [constants/prompts.ts:204-209]().
*   **Mitigation (Assertiveness):** Instructions explicitly tell the model to spot misconceptions in user requests and act as a "collaborator" [constants/prompts.ts:224-228]().

### 7.2.2 False Claims and Thoroughness
Capybara v8 initially showed a False Claim (FC) rate of ~30%, significantly higher than previous versions.

*   **Mitigation (False Claims):** The prompt requires the model to "report outcomes faithfully." If a test fails, it must say so rather than claiming success [constants/prompts.ts:237-241]().
*   **Mitigation (Thoroughness):** The model is instructed to verify results (run the script, check the output) before reporting a task as complete [constants/prompts.ts:210-211]().

**Model Mitigation Lifecycle**
The following diagram illustrates how these mitigations transition from discovery to public release.

```mermaid
graph TD
    A["Identify Behavioral Issue<br/>(e.g., FC Rate)"] --> B["Introduce Mitigation via PR<br/>(e.g., PR #24302)"]
    B --> C["ant-only Gating<br/>Internal Validation"]
    C --> D["A/B Testing<br/>External Rollout"]
    D --> E{"Next Model Launch<br/>@[MODEL LAUNCH]"}
    E -- "Issue Fixed" --> F["Remove Mitigation"]
    E -- "Issue Persists" --> G["Retain/Adjust"]
    E -- "Validated" --> H["Full External Release"]
```
Sources: [book/src/part2/ch07.md:41-151](), [constants/prompts.ts:204-241]()

## 7.3 Build-Time Gating: `USER_TYPE === 'ant'`

A critical architectural feature of Claude Code is the use of `process.env.USER_TYPE === 'ant'` to gate internal-only behavior. This is not a runtime check; it is a **build-time constant** used for Dead Code Elimination (DCE).

### The DCE Compiler Contract
The bundler is configured to inline this value. For external builds, the expression `'external' === 'ant'` is constant-folded to `false`, allowing the bundler to physically remove the code branch from the production binary. This prevents internal model names (like "Capybara") or unreleased instructions from leaking into the public repository [constants/prompts.ts:617-619]().

### Internal-Only Prompt Sections
Several sections of the system prompt are only visible to Anthropic employees (`ant` users):
*   **Internal Feedback:** Instructions to use `/issue` or `/share` and links to internal Slack channels [constants/prompts.ts:243-246]().
*   **Model Overrides:** The `getAntModelOverrideSection()` function appends custom suffixes to the system prompt based on internal feature flags [constants/prompts.ts:136-139]().

Sources: [book/src/part2/ch07.md:153-206](), [constants/prompts.ts:617-619]()

## 7.4 A/B Testing and Feature Flags

Claude Code uses **GrowthBook** to manage feature flags (prefixed with `tengu_*`) for percentage-based rollouts and A/B testing.

### Infrastructure Integration
The system integrates these flags into the prompt construction and tool execution layers. This allows the team to test new prompt strategies (like the "thoroughness counterweight") on a subset of the population before a full rollout.

**Prompt and Flag Integration Flow**
This diagram shows how the system bridges the "Natural Language Space" (Prompts) with the "Code Entity Space" (Feature Flags and Constants).

```mermaid
sequenceDiagram
    participant P as "constants/prompts.ts"
    participant F as "feature() function"
    participant G as "GrowthBook (tengu_* flags)"
    participant S as "System Prompt Construction"

    Note over P, S: Construction of the Harness
    P->>F: Check flag (e.g., tengu_ant_model_override)
    F->>G: Resolve percentage-based rollout
    G-->>F: Return boolean/variant
    F-->>P: Return active configuration
    alt USER_TYPE === 'ant'
        P->>S: Inject Capybara Mitigations [204-241]
    else External User
        P->>S: DCE removes internal branches
    end
    S->>S: splitSysPromptPrefix()
```

### Key Feature Flags in Testing
*   `tengu_ant_model_override`: Allows internal users to force-override the model used for specific tasks [antModels.ts:32]().
*   `CACHED_MICROCOMPACT`: A flag used to test surgical context pruning without breaking the prompt cache [Appendix D]().
*   `REACTIVE_COMPACT`: Tests an alternative compaction trigger logic based on immediate token pressure [Appendix D]().

Sources: [book/src/part2/ch07.md:34](), [constants/prompts.ts:136-139](), [Appendix D]()

---

# Page: Chapter 8 — Tool Prompts as Micro-Harnesses

# Chapter 8 — Tool Prompts as Micro-Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part2/ch08.md](book-en/src/part2/ch08.md)
- [book/src/part2/ch08.md](book/src/part2/ch08.md)

</details>



In the Claude Code architecture, while the system prompt provides the global "strategy," the `description` field of each tool acts as a **micro-harness**. These prompts are injected into the API request's `tools` array to shape how the model perceives and interacts with specific capabilities. This chapter explores how these tool-level prompts enforce safety protocols, manage permissions, and guide the model toward specialized tools over generic ones.

## 8.1 The Anatomy of a Micro-Harness

A tool's `description` is more than a functional summary; it is a behavioral contract. In Claude Code, these descriptions typically include:
- **Functional Scope**: What the tool does.
- **Positive Guidance**: Recommended usage patterns.
- **Negative Constraints**: Explicit prohibitions ("NEVER do X").
- **Workflow Scaffolding**: Step-by-step instructions for complex operations (e.g., Git commits).
- **Dynamic Context**: Adjustments based on current permissions or environment state.

### Tool-to-Code Mapping: The Micro-Harness Architecture
The following diagram illustrates how natural language instructions in the prompt map to specific logic and safety checks in the codebase.

**Diagram: Tool Prompt to Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Prompts)"
        P1["'Avoid using find/grep... use specialized tools'"]
        P2["'You must use FileReadTool before editing'"]
        P3["'NEVER update git config'"]
        P4["'The edit will FAIL if old_string is not unique'"]
    end

    subgraph "Code Entity Space (Implementation)"
        C1["BashTool.getSimplePrompt()"]
        C2["FileEditTool.prompt()"]
        C3["Git Safety Protocol (prompt.ts)"]
        C4["FileEditTool.run() Validation"]
    end

    P1 -.-> C1
    P2 -.-> C2
    P3 -.-> C3
    P4 -.-> C4

    C1 --> B["BashTool Logic"]
    C2 --> FE["FileEditTool Logic"]
    C3 --> GS["Git Operations"]
    C4 --> FV["Edit Validation"]
```
Sources: [book/src/part2/ch08.md:7-17](), [tools/BashTool/prompt.ts:275-369](), [tools/FileEditTool/prompt.ts:1-28]()

---

## 8.2 BashTool: Traffic Steering and Safety Protocols

`BashTool` is the most complex micro-harness in the system. Because a shell is a "universal tool," the prompt must actively discourage the model from using it for tasks where specialized tools exist.

### 8.2.1 Traffic Steering (Tool Preference Matrix)
The prompt defines a preference matrix to steer the model away from generic shell commands like `find`, `grep`, or `sed` [book/src/part2/ch08.md:29-48]().

| Task | Preferred Tool | Prohibited Bash Command |
| :--- | :--- | :--- |
| File Search | `GlobTool` | `find`, `ls` |
| Content Search | `GrepTool` | `grep`, `rg` |
| Reading Files | `FileReadTool` | `cat`, `head`, `tail` |
| Editing Files | `FileEditTool` | `sed`, `awk` |

This "General Tool Downgrade" pattern ensures that the model uses tools with structured outputs and built-in permission checks [book/src/part2/ch08.md:50-58]().

### 8.2.2 The Git Safety Protocol
Git operations within `BashTool` are governed by a strict "Git Safety Protocol" defined in `getCommitAndPRInstructions()` [tools/BashTool/prompt.ts:42-161]().

Key enforcement points include:
- **Destructive Actions**: Prohibits `push --force` or `reset --hard` unless explicitly requested [book/src/part2/ch08.md:92-94]().
- **Config Protection**: Prevents modification of `.gitconfig` [book/src/part2/ch08.md:91-91]().
- **Atomic Commits**: Encourages creating new commits over `amend` to avoid losing work if pre-commit hooks fail [book/src/part2/ch08.md:98-98]().

### 8.2.3 Policy Transparency via JSON
When a sandbox is active, `BashTool` inlines the full filesystem configuration as a JSON object within the prompt [tools/BashTool/prompt.ts:195-203](). This allows the model to "pre-flight" its own commands against the `allowOnly` or `denyOnly` lists before execution [book/src/part2/ch08.md:122-143]().

Sources: [book/src/part2/ch08.md:21-160](), [tools/BashTool/prompt.ts:42-161](), [tools/BashTool/prompt.ts:275-369]()

---

## 8.3 FileEditTool: Read-Before-Edit Enforcement

`FileEditTool` implements a "Hard Constraint" through its prompt and runtime logic.

### 8.3.1 The Pre-Read Constraint
The prompt explicitly states: *"You must use your FileReadTool tool at least once in the conversation before editing"* [tools/FileEditTool/prompt.ts:4-6](). 

This is not just a suggestion; the tool's `run()` method performs a **Dual-Layer Enforcement**:
1. **Prompt Layer**: Informs the model of the requirement to prevent wasted calls.
2. **Runtime Layer**: Checks the `conversationHistory` for a prior `FileReadTool` call on that specific path. If missing, it returns an error [book/src/part2/ch08.md:175-186]().

### 8.3.2 Precision via `old_string`
To prevent accidental global changes or "hallucinated" edits, the prompt mandates that the `old_string` parameter must be unique within the file [book/src/part2/ch08.md:192-194](). This forces the model to include surrounding context (lines above/below) to disambiguate the target location.

Sources: [book/src/part2/ch08.md:163-194](), [tools/FileEditTool/prompt.ts:1-28]()

---

## 8.4 Dynamic Description Adjustment

Tool descriptions are not static. They adjust based on the **Permission Context** to manage model expectations and reduce failures.

**Diagram: Dynamic Prompt Generation Flow**
```mermaid
graph LR
    subgraph "Input State"
        P["PermissionMode"]
        E["Environment (CWD/Sandbox)"]
    end

    subgraph "Generator Logic"
        G["Tool.prompt() Method"]
        S["getSimpleSandboxSection()"]
    end

    subgraph "Output Prompt"
        D["Final tool.description"]
    end

    P --> G
    E --> S
    S --> G
    G --> D
```

### Context-Aware Examples:
1. **Sandbox Path Normalization**: The system uses `normalizeAllowOnly` to replace user-specific temporary paths with `$TMPDIR` placeholders [book/src/part2/ch08.md:141-141](). This ensures that the prompt remains stable across different users, maximizing **Prompt Cache** hits.
2. **Embedded Search Detection**: If the environment has native high-performance search tools (e.g., in internal Anthropic builds), the `BashTool` prompt dynamically removes `find` and `grep` from the prohibited list via `hasEmbeddedSearchTools()` [book/src/part2/ch08.md:55-56]().

Sources: [book/src/part2/ch08.md:137-144](), [tools/BashTool/prompt.ts:172-273](), [tools/BashTool/prompt.ts:276-278]()

---

# Page: Part III — Context Management: The 200K Token Arena

# Part III — Context Management: The 200K Token Arena

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part3/ch09.md](book/src/part3/ch09.md)
- [book/src/part3/ch10.md](book/src/part3/ch10.md)
- [book/src/part3/ch11.md](book/src/part3/ch11.md)
- [book/src/part3/ch12.md](book/src/part3/ch12.md)

</details>



In the world of AI coding agents, the LLM context window is the most critical and finite resource. While modern models like Claude 3.5 Sonnet offer up to 200K tokens, a single complex refactoring session involving deep dependency trees, large build logs, and multi-file edits can exhaust this space in minutes.

Part III explores the sophisticated "Context Management" subsystem of Claude Code. This system treats the context window not as a simple FIFO buffer, but as a managed memory arena. It employs a multi-layered strategy: **Budgeting** to prevent overflow, **Micro-compaction** for surgical pruning, and **Automatic Compaction** for large-scale lifecycle resets with state restoration.

### The Context Lifecycle

The following diagram illustrates how a conversation moves through different management phases as it grows toward the 200K token limit.

**Context Management Lifecycle**
```mermaid
graph TD
    subgraph "Phase 1: Prevention (Budgeting)"
        A["Tool Execution"] --> B{"Result > 50K chars?"}
        B -- "Yes" --> C["Disk Offload: toolResultStorage.ts"]
        B -- "No" --> D["Inject into Context"]
        D --> E{"Total Msg > 200K?"}
        E -- "Yes" --> F["Enforce Budget: selectFreshToReplace"]
    end

    subgraph "Phase 2: Surgical Pruning (Micro-compaction)"
        F --> G["Idle > 60 mins?"]
        G -- "Yes" --> H["Time-based Micro-compact"]
        G -- "No" --> I["Too many tool results?"]
        I -- "Yes" --> J["Cached Micro-compact (cache_edits)"]
    end

    subgraph "Phase 3: Lifecycle Reset (Auto-compaction)"
        J --> K{"Tokens > 167K?"}
        K -- "Yes" --> L["Snapshot: cacheToObject"]
        L --> M["Compress: compact.ts Summary"]
        M --> N["Restore: createPostCompactFileAttachments"]
    end
```
Sources: [services/compact/autoCompact.ts:59-94](), [utils/toolResultStorage.ts:27-35](), [services/compact/compact.ts:517-522](), [services/compact/microCompact.ts:422-444]()

---

### [Chapter 9 — Automatic Compaction: When and How Context Gets Compressed](#4.1)

Automatic compaction is the "nuclear option" for context management. When the conversation history approaches the model's limits, the system triggers a specialized agent loop to summarize the entire interaction into a structured memory block.

Key mechanisms include:
*   **The 167K Threshold**: Calculated as the `effectiveContextWindow` (200K minus a 20K summary buffer) minus the `AUTOCOMPACT_BUFFER_TOKENS` (13K) [services/compact/autoCompact.ts:59-94]().
*   **The 9-Section Summary**: The `BASE_COMPACT_PROMPT` directs the model to produce a structured XML summary including `<analysis>`, `<active_plan>`, and `<file_state_summary>` [services/compact/compact.ts:16-118]().
*   **Circuit Breaker**: To prevent "compaction loops" where a summary is too large to fit, the system tracks `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES = 3` before giving up [services/compact/autoCompact.ts:70-71]().

For details, see [Chapter 9 — Automatic Compaction: When and How Context Gets Compressed](#4.1).

---

### [Chapter 10 — File State Preservation After Compaction](#4.2)

A common failure mode for AI agents is "amnesia" following a compaction event. Claude Code solves this by performing a **Snapshot-Clear-Restore** cycle. Before the history is wiped, the system takes a snapshot of the `readFileState` [services/compact/compact.ts:517-522]().

The restoration logic follows a strict priority budget:
*   **File Restoration**: Restores up to 5 of the most recently read files (`POST_COMPACT_MAX_FILES_TO_RESTORE`) [services/compact/compact.ts:122-123]().
*   **Token Caps**: Each restored file is capped at 5K tokens, with a total restoration budget of 50K tokens [services/compact/compact.ts:124-125]().
*   **Skill Re-injection**: Critical behavioral instructions (skills) are re-added to the prompt, consuming up to 25K tokens of the budget [services/compact/compact.ts:127-128]().

For details, see [Chapter 10 — File State Preservation After Compaction](#4.2).

---

### [Chapter 11 — Micro-Compaction: Precise Context Pruning](#4.3)

Unlike full compaction, Micro-compaction aims to save space without destroying the conversation history or breaking the **Prompt Cache**. It targets "stale" tool outputs—like a `grep` result from an hour ago—that are no longer relevant to the current task.

Two primary modes exist:
1.  **Time-based**: Triggered after 60 minutes of inactivity. It replaces old `tool_result` content with a placeholder [services/compact/microCompact.ts:422-444]().
2.  **Cached Micro-compact**: Uses the Anthropic `cache_edits` API to delete specific blocks from the server-side cache without changing the local message prefix, preserving cache hits for the rest of the prompt [services/compact/microCompact.ts:12-25]().

For details, see [Chapter 11 — Micro-Compaction: Precise Context Pruning](#4.3).

---

### [Chapter 12 — Token Budgeting Strategies](#4.4)

Budgeting is the proactive layer of context management. It ensures that massive tool outputs never swamp the agent loop in the first place.

**The Budgeting Cascade**
| Level | Mechanism | Limit |
| :--- | :--- | :--- |
| **Single Tool** | `DEFAULT_MAX_RESULT_SIZE_CHARS` | 50,000 chars [constants/toolLimits.ts:13]() |
| **Single Message** | `MAX_TOOL_RESULTS_PER_MESSAGE_CHARS` | 200,000 chars [constants/toolLimits.ts:49]() |
| **Skill System** | `SKILL_BUDGET_CONTEXT_PERCENT` | 1% of window [services/compact/compact.ts:127-128]() |

The system uses `toolResultStorage.ts` to offload oversized results to disk, providing the model with a 2KB "preview" and a file path instead of the full content [utils/toolResultStorage.ts:339-356]().

For details, see [Chapter 12 — Token Budgeting Strategies](#4.4).

### Bridging Natural Language to Code Entities

The following diagram maps the conceptual "Context Management" tasks to the specific code modules and functions that execute them.

**Context Management: Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction["'Keep the context clean'"]
        Forget["'Forget old search results'"]
        Shrink["'Compress the history'"]
        Remember["'Don't forget my files'"]
    end

    subgraph "Code Entity Space"
        Direction --> B1["toolResultStorage.ts: enforceToolResultBudget()"]
        Forget --> B2["microCompact.ts: maybeTimeBasedMicrocompact()"]
        Shrink --> B3["autoCompact.ts: shouldAutoCompact()"]
        Remember --> B4["compact.ts: createPostCompactFileAttachments()"]
    end
```
Sources: [utils/toolResultStorage.ts:769-775](), [services/compact/microCompact.ts:455-460](), [services/compact/autoCompact.ts:160-165](), [services/compact/compact.ts:1415-1420]()

---

# Page: Chapter 9 — Automatic Compaction: When and How Context Gets Compressed

# Chapter 9 — Automatic Compaction: When and How Context Gets Compressed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part3/ch09.md](book-en/src/part3/ch09.md)
- [book/src/part3/ch09.md](book/src/part3/ch09.md)
- [book/src/part7/ch25.md](book/src/part7/ch25.md)

</details>



In Claude Code, the context window is treated as a finite, high-value resource. As conversations progress, the accumulation of tool results, file contents, and system prompts eventually nears the model's limit (typically 200K tokens). **Automatic Compaction** is the subsystem responsible for detecting this saturation and condensing the conversation history into a structured summary to reclaim space without losing the "thread" of the task.

## 9.1 Threshold Calculation: The Trigger Mechanism

Automatic compaction does not wait for a `context_overflow` error from the API. Instead, it uses a proactive threshold formula to trigger compression while there is still enough "headroom" to generate the summary itself.

### 9.1.1 The Effective Window Formula
The system calculates an `autoCompactThreshold` based on the model's total capacity minus two specific buffers:

1.  **Summary Reservation**: `MAX_OUTPUT_TOKENS_FOR_SUMMARY` (20,000 tokens) is reserved to ensure the model has enough output space to write the summary [book/src/part3/ch09.md:28-36]().
2.  **Safety Buffer**: `AUTOCOMPACT_BUFFER_TOKENS` (13,000 tokens) provides a cushion for the current turn's overhead [book/src/part3/ch09.md:58-66]().

For a 200K token model (like Claude 3.5 Sonnet), the effective threshold is approximately **167,000 tokens** (~83.5% of the window) [book/src/part3/ch09.md:86-98]().

### 9.1.2 Threshold Logic Flow
The function `getAutoCompactThreshold` determines the limit, which can be overridden by environment variables for testing or strict constraints.

| Variable | Purpose | Code Reference |
| :--- | :--- | :--- |
| `CLAUDE_CODE_AUTO_COMPACT_WINDOW` | Manually shrinks the perceived context window size. | [book/src/part3/ch09.md:116-125]() |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | Sets threshold as a percentage of the effective window. | [book/src/part3/ch09.md:131-143]() |

**Context Window Allocation Diagram**
```mermaid
graph TD
    subgraph "Total Context Window (200K)"
        A["Usable Context (167K)"]
        B["Safety Buffer (13K)"]
        C["Summary Reserve (20K)"]
    end
    
    D["Current Token Count"] --> E{"Token Count >= 167K?"}
    E -- "Yes" --> F["Trigger autoCompact.ts"]
    E -- "No" --> G["Continue Query Loop"]

    style A stroke-width:2px
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [book/src/part3/ch09.md:101-106](), [restored-src/src/services/compact/autoCompact.ts:33-91]()

---

## 9.2 The Snapshot-Compress-Restore Lifecycle

Compaction is not a simple deletion of old messages. It is a three-stage lifecycle managed within `autoCompact.ts` to ensure the agent maintains stateful awareness of the codebase.

1.  **Snapshot**: Before compression, the system takes a snapshot of the current state, including recently read files and active skills, using `cacheToObject()` [book/src/part7/ch25.md:77-78]().
2.  **Compress**: The `compact.ts` service sends the history to the model with a specialized prompt. The model generates a summary containing a `<analysis>` block and a structured recap [book/src/part7/ch25.md:107-108]().
3.  **Restore**: To prevent "amnesia," the system selectively re-injects critical information back into the new, shortened context [book/src/part7/ch25.md:67-72]().

### Restoration Constraints
*   **Files**: Restores up to `POST_COMPACT_MAX_FILES_TO_RESTORE` (5 files) [book/src/part7/ch25.md:70-71]().
*   **Per-File Limit**: 5,000 tokens per file [book/src/part7/ch25.md:27]().
*   **Skills**: Re-injects skill definitions up to 25,000 tokens [book/src/part7/ch25.md:28]().

**Lifecycle Data Flow**
```mermaid
sequenceDiagram
    participant QL as "query.ts (queryLoop)"
    participant AC as "autoCompact.ts"
    participant CS as "compact.ts"
    participant TR as "toolResultStorage.ts"

    QL->>AC: "shouldAutoCompact(messages)"
    AC->>CS: "compress(history)"
    Note over CS: "Uses <analysis> block to synthesize state"
    CS-->>AC: "Summary Content"
    AC->>TR: "Store truncated results to disk"
    Note over AC: "POST_COMPACT_MAX_FILES_TO_RESTORE = 5"
    AC->>QL: "Restored Context (Summary + 5 Files + Skills)"
```
Sources: [book/src/part7/ch25.md:76-85](), [restored-src/src/services/compact/compact.ts:122]()

---

## 9.3 Compaction Prompt and Analysis Block

The `compact.ts` service uses a specific summary prompt that instructs the model to perform a "chain of thought" analysis before outputting the final summary.

### The `<analysis>` Block
The prompt requires the model to first wrap its reasoning in `<analysis>` tags. This block is used to:
*   Evaluate which tasks are complete vs. pending.
*   Identify critical variable names or architectural decisions that must be preserved.
*   *Note*: This block is stripped before the summary is injected into the context to save space [book/src/part7/ch25.md:107-108]().

### Communication via Truncation
When tool results are too large to fit in the summary, Claude Code uses `toolResultStorage.ts`. Instead of silent deletion, the model is given a "preview" and a local disk path to the full result. This ensures the model knows *where* to look if it needs to re-read that data [book/src/part7/ch25.md:101-102]().

---

## 9.4 The Circuit Breaker: MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES

To prevent expensive and infinite loops where a summary fails to reduce the context below the threshold (often due to massive system prompts or un-summarizable attachments), a circuit breaker is implemented.

*   **Limit**: `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES = 3` [book/src/part3/ch09.md:186]().
*   **Behavior**: If compaction fails 3 times in a row, the system stops attempting automatic compaction for the remainder of the session [book/src/part3/ch09.md:215]().
*   **Impact**: This prevents wasting thousands of API calls on sessions that are "stuck" [book/src/part3/ch09.md:178]().

| Component | Threshold/Limit | Source |
| :--- | :--- | :--- |
| Failure Limit | 3 consecutive attempts | [restored-src/src/services/compact/autoCompact.ts:70]() |
| Global Waste (Historical) | ~250K API calls/day (pre-circuit breaker) | [book/src/part3/ch09.md:178]() |
| Tracking State | `AutoCompactTrackingState` | [restored-src/src/services/compact/autoCompact.ts:51-60]() |

**Circuit Breaker Logic**
```mermaid
flowchart TD
    A["autoCompact.ts: execute"] --> B{"Failure?"}
    B -- "No" --> C["Reset consecutiveFailures to 0"]
    B -- "Yes" --> D["Increment consecutiveFailures"]
    D --> E{"count >= 3?"}
    E -- "Yes" --> F["Disable Auto-Compaction for Session"]
    E -- "No" --> G["Retry next turn"]
```
Sources: [book/src/part3/ch09.md:192-217](), [restored-src/src/services/compact/autoCompact.ts:257-265]()

---

# Page: Chapter 10 — File State Preservation After Compaction

# Chapter 10 — File State Preservation After Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part3/ch10.md](book-en/src/part3/ch10.md)
- [book/src/part3/ch10.md](book/src/part3/ch10.md)

</details>



As established in Chapter 9, context compaction prevents the agent from hitting the hard token limit by summarizing the conversation history. However, a summary alone creates "amnesia" regarding the specific contents of files the model has already read. To prevent redundant `FileReadTool` calls and maintain workflow continuity, Claude Code implements a post-compact restoration logic that injects critical state back into the conversation via attachments.

## 10.1 The Snapshot-and-Clear Pattern

Before the conversation history is truncated, the system performs a "Snapshot-and-Clear" operation. This ensures that the system knows what was lost so it can selectively restore it.

### 10.1.1 Implementation in `compact.ts`

The restoration process begins by capturing the `readFileState`— a `Map` tracking every file the model has accessed.

```typescript
// services/compact/compact.ts:517-522
// Store the current file state before clearing
const preCompactReadFileState = cacheToObject(context.readFileState)

// Clear the cache
context.readFileState.clear()
context.loadedNestedMemoryPaths?.clear()
```

1.  **Snapshot**: `cacheToObject` serializes the `FileStateCache` into a plain object containing filenames, contents, and timestamps [book/src/part3/ch10.md:18-20]().
2.  **Clear**: The active cache is wiped. This is critical because if the cache were not cleared, the system would falsely believe the model still "remembers" these files, leading to deduplication errors where the model refers to a file it no longer has in its immediate context [book/src/part3/ch10.md:32-33]().

### 10.1.2 Data Flow: From History to Restoration

The following diagram illustrates how state moves from the pre-compacted context into the restored session.

**Diagram: Context State Transition during Compaction**

```mermaid
graph TD
    subgraph "Pre-Compaction State"
        A["readFileState (Map)"] --> B["cacheToObject()"]
        B --> C["preCompactReadFileState (Object)"]
    end

    subgraph "Compaction Event"
        D["Summarize History"] --> E["Generate <analysis> block"]
    end

    subgraph "Restoration Pipeline"
        C --> F["createPostCompactFileAttachments()"]
        G["invokedSkills"] --> H["createSkillAttachmentIfNeeded()"]
        F --> I["Restored Context"]
        H --> I
        E --> I
    end

    subgraph "Code Entities"
        C1["FileStateCache"]
        C2["compact.ts"]
        C3["AttachmentMessage"]
    end
```
Sources: [book/src/part3/ch10.md:15-33](), [book/src/part3/ch10.md:73-93]()

## 10.2 File Restoration Budget and Logic

To avoid a "rebound effect"—where the restored files immediately trigger another compaction—the system uses a strict budget-based selection process.

### 10.2.1 The Five Constants of Restoration

The system enforces limits defined by five specific constants to balance context richness against token economy.

| Category | Constant | Value | Purpose |
| :--- | :--- | :--- | :--- |
| **File Count** | `POST_COMPACT_MAX_FILES_TO_RESTORE` | 5 files | Limits the number of restored files to the most recent ones. |
| **File Size** | `POST_COMPACT_MAX_TOKENS_PER_FILE` | 5,000 | Caps individual file size (truncates long files). |
| **Total File Budget** | `POST_COMPACT_TOKEN_BUDGET` | 50,000 | Total token limit for all restored files combined. |
| **Skill Size** | `POST_COMPACT_MAX_TOKENS_PER_SKILL` | 5,000 | Caps individual skill definitions. |
| **Total Skill Budget**| `POST_COMPACT_SKILLS_TOKEN_BUDGET` | 25,000 | Total token limit for all re-injected skills. |

Sources: [services/compact/compact.ts:122-130](), [book/src/part3/ch10.md:47-54](), [book/src/part3/ch10.md:58-66]()

### 10.2.2 Filtering and Ranking

The function `createPostCompactFileAttachments` handles the selection logic [services/compact/compact.ts:1415-1464]().

1.  **Exclusion**: Files like `CLAUDE.md` (handled by system prompts) and active `plan` files (handled by a separate channel) are excluded via `shouldExcludeFromPostCompactRestore` [book/src/part3/ch10.md:98-102]().
2.  **Recency Ranking**: Remaining files are sorted by their last-read timestamp [book/src/part3/ch10.md:104-105]().
3.  **Selection**: The top 5 files are selected [book/src/part3/ch10.md:106-107]().
4.  **Token Validation**: A final pass uses `roughTokenCountEstimation` to ensure the 50K total budget isn't exceeded [book/src/part3/ch10.md:113-125]().

**Diagram: File Restoration Decision Tree**

```mermaid
flowchart TD
    Start["File in pre-compact state?"] --> IsPlan{"Is it a plan file?"}
    IsPlan -- "Yes" --> ExcludePlan["Exclude (Restored via Plan channel)"]
    IsPlan -- "No" --> IsClaudeMD{"Is CLAUDE.md?"}
    IsClaudeMD -- "Yes" --> ExcludeSys["Exclude (Restored via System Prompt)"]
    IsClaudeMD -- "No" --> Sort["Sort by Timestamp"]
    Sort --> Top5{"In Top 5?"}
    Top5 -- "No" --> Drop["Drop"]
    Top5 -- "Yes" --> Truncate["Truncate to 5K tokens"]
    Truncate --> TotalBudget{"Total < 50K tokens?"}
    TotalBudget -- "Yes" --> Restore["Restore as AttachmentMessage"]
    TotalBudget -- "No" --> Drop
```
Sources: [book/src/part3/ch10.md:134-151](), [services/compact/compact.ts:1415-1464]()

## 10.3 Skill Re-injection

Skills (custom commands or extended tool logic) are often critical for maintaining behavioral constraints. If a skill like `code-review` was active before compaction, its instructions must be re-injected.

### 10.3.1 Skill Restoration Logic

The `createSkillAttachmentIfNeeded` function manages this process [services/compact/compact.ts:1494-1534](). Unlike files, skills are prioritized because they contain "meta-instructions" for the agent's behavior.

-   **Truncation Strategy**: Skills are truncated to 5K tokens (`POST_COMPACT_MAX_TOKENS_PER_SKILL`) rather than dropped entirely, as the most important instructions are typically at the top of the file [book/src/part3/ch10.md:210-213]().
-   **Skill Budget**: The total budget for skills is 25K tokens, allowing for approximately 5 full-sized skills to be restored [book/src/part3/ch10.md:66]().

Sources: [services/compact/compact.ts:1494-1534](), [book/src/part3/ch10.md:167-205]()

## 10.4 Preventing "Cold Start" Amnesia

By combining these restoration channels, the system prevents the "Cold Start" problem where a model, following a compaction event, would otherwise:
1.  Ask the user what they were working on.
2.  Re-read files it just edited.
3.  Lose track of the active `plan.md`.

The restoration logic ensures that the very first message after a compaction event contains an `AttachmentMessage` with the most relevant file contents and skill definitions, making the compaction transparent to the user's workflow [book/src/part3/ch10.md:5-7]().

Sources: [book/src/part3/ch10.md:5-7](), [book/src/part3/ch10.md:157-161]()

---

# Page: Chapter 11 — Micro-Compaction: Precise Context Pruning

# Chapter 11 — Micro-Compaction: Precise Context Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part3/ch11.md](book-en/src/part3/ch11.md)
- [book/src/part3/ch11.md](book/src/part3/ch11.md)

</details>



In context management, full compaction (Chapter 9) is the "nuclear option"—effective but expensive, as it requires an LLM call to summarize the entire history. **Micro-compaction** is a lightweight, surgical alternative. Instead of summarizing, it identifies and removes specific, "stale" tool results (e.g., a 200-line `grep` output from an hour ago) to reclaim context space without losing the core conversation flow [book/src/part3/ch11.md:1-7]().

## 11.1 Comparison of Pruning Mechanisms

Claude Code implements three distinct micro-compaction strategies that differ in their triggers and impact on prompt caching [book/src/part3/ch11.md:9-21]().

| Feature | Time-Based Micro-Compaction | Cached Micro-Compaction (`cache_edits`) | API Context Management |
| :--- | :--- | :--- | :--- |
| **Trigger** | Time since last assistant message > threshold | Number of compactable tools > threshold | API-side `input_tokens` > threshold |
| **Execution** | Client-side (modifies message content) | Server-side (`cache_edits` instruction) | Server-side (declarative policy) |
| **Cache Impact** | Breaks cache prefix (expected as cache expired) | Maintains cache prefix integrity | Managed by API layer |
| **Mechanism** | Replaces `tool_result.content` with placeholder | Sends `cache_edits` delete instruction | API automatically executes |
| **Entry Point** | `maybeTimeBasedMicrocompact()` | `cachedMicrocompactPath()` | `getAPIContextManagement()` |
| **Feature Flag** | `tengu_slate_heron` (GrowthBook) | `CACHED_MICROCOMPACT` (Build flag) | Environment Variable |

Sources: [book/src/part3/ch11.md:11-21]()

---

## 11.2 Time-Based Micro-Compaction: Post-Expiry Cleanup

This mechanism targets scenarios where the user returns to a session after a long break (e.g., >1 hour). Since Anthropic's prompt cache has likely expired, the entire prefix must be re-cached anyway. The system takes this opportunity to prune the history to reduce the cost of the new cache creation [book/src/part3/ch11.md:25-33]().

### 11.2.1 Configuration and Trigger
The configuration is managed via the `TimeBasedMCConfig` type [book/src/part3/ch11.md:41-48]().
- **`gapThresholdMinutes`**: Defaults to 60 minutes, aligning with the server's 1-hour cache TTL [book/src/part3/ch11.md:52-61]().
- **`keepRecent`**: Defaults to 5, ensuring the model retains a minimal working context [book/src/part3/ch11.md:53-61]().

The `evaluateTimeBasedTrigger` function determines if a cleanup is necessary by checking the timestamp of the `lastAssistant` message [book/src/part3/ch11.md:69-88]().

### 11.2.2 Execution Flow
When triggered, the system identifies "compactable" tool IDs and replaces their content with `TIME_BASED_MC_CLEARED_MESSAGE` [book/src/part3/ch11.md:97-108]().

**Time-Based Execution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / Prompt"]
    end

    subgraph "Code Entity Space: microCompact.ts"
        B["evaluateTimeBasedTrigger()"]
        C["collectCompactableToolIds()"]
        D["maybeTimeBasedMicrocompact()"]
        E["TIME_BASED_MC_CLEARED_MESSAGE"]
    end

    A --> B
    B -- "Threshold Exceeded" --> C
    C --> D
    D -- "Mutate Message Content" --> E
    E -- "Replace Tool Result" --> A
```
Sources: [book/src/part3/ch11.md:97-108](), [book/src/part3/ch11.md:113-137]()

---

## 11.3 Cached Micro-Compaction: Surgical Cache Preservation

Unlike the time-based approach, **Cached Micro-Compaction** (gated by the `CACHED_MICROCOMPACT` flag) does not modify local message content. Instead, it uses the `cache_edits` API feature to tell the server to "delete" specific tool results from the existing cache prefix [book/src/part3/ch11.md:154-162]().

### 11.3.1 The `cache_edits` Lifecycle
The process involves registering tool results and generating a `cache_edits` block that is sent alongside the next request [book/src/part3/ch11.md:167-183]().

**Cached Micro-Compaction Data Flow**
```mermaid
sequenceDiagram
    participant MC as "microCompact.ts"
    participant API as "claude.ts (API layer)"
    participant Server as "Anthropic API Server"

    Note over MC: 1. registerToolResult()
    MC->>MC: 2. getToolResultsToDelete() (Check Threshold)
    MC->>MC: 3. createCacheEditsBlock()
    MC->>API: 4. Push to pendingCacheEdits

    Note over API: 5. consumePendingCacheEdits()
    API->>API: 6. addCacheBreakpoints() (Inject into User Message)

    API->>Server: 7. Request with cache_edits instructions
    Note over Server: 8. Remove tool_result from cache
    Server-->>API: 9. Response (Cache Prefix Maintained)
```
Sources: [book/src/part3/ch11.md:167-183]()

### 11.3.2 Implementation Details
1.  **Registration**: Tools are registered in `microCompact.ts`.
2.  **Instruction Generation**: `createCacheEditsBlock()` generates the specific deletion commands.
3.  **API Integration**: The `claude.ts` module consumes these pending edits and attaches them to the outgoing message stream [book/src/part3/ch11.md:172-180]().

---

## 11.4 Side Effects and State Management

Pruning context has ripple effects on other subsystems. Both micro-compaction types trigger specific cleanup routines:

- **`suppressCompactWarning()`**: Since space has been reclaimed, the system suppresses the "Context nearly full" warning to the user [book/src/part3/ch11.md:146]().
- **`resetMicrocompactState()`**: Clears the registry of tools for the cached MC because the message history has fundamentally changed [book/src/part3/ch11.md:147]().
- **`notifyCacheDeletion()`**: Informs the `promptCacheBreakDetection` module that a drop in `cache_read_tokens` is expected and intentional, preventing it from being flagged as a cache-break bug [book/src/part3/ch11.md:148-150]().

Sources: [book/src/part3/ch11.md:142-152]()

---

# Page: Chapter 12 — Token Budgeting Strategies

# Chapter 12 — Token Budgeting Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part3/ch12.md](book-en/src/part3/ch12.md)
- [book/src/part3/ch12.md](book/src/part3/ch12.md)
- [book/src/part7/ch25.md](book/src/part7/ch25.md)

</details>



In the context of an AI agent, the 200K token window is a finite and scarce resource. While Chapters 9-11 focus on reactive measures (compaction and pruning) after the window is full, **Token Budgeting** acts as the proactive "entrance gate." It ensures that data entering the context window is size-constrained before it can cause an overflow or dilute the model's attention.

Claude Code implements a cascading budget system that operates at three levels: individual tool results, aggregate message totals, and token-count heuristics.

## 12.1 The Budgeting Cascade: Constants and Thresholds

The system enforces strict character limits on tool outputs to prevent a single "noisy" tool (like a large `grep` or `cat` command) from consuming the entire context.

### Core Limits
The primary constraints are defined in `toolLimits.ts`:

| Constant | Value | Description | Source |
| :--- | :--- | :--- | :--- |
| `DEFAULT_MAX_RESULT_SIZE_CHARS` | 50,000 | Max size for a single tool result before disk offload. | [restored-src/src/constants/toolLimits.ts:13]() |
| `MAX_TOOL_RESULTS_PER_MESSAGE_CHARS` | 200,000 | Max aggregate size for all tool results in one user message. | [restored-src/src/constants/toolLimits.ts:49]() |
| `SKILL_BUDGET_CONTEXT_PERCENT` | 0.01 (1%) | Max context allocated to the list of available skills. | [restored-src/src/tools/SkillTool/prompt.ts:50]() |

### Persistence Threshold Decision Logic
The function `getPersistenceThreshold` determines the specific limit for a tool call based on a priority chain:
1.  **Hard Opt-out**: If `maxResultSizeChars` is `Infinity` (used by `FileReadTool` to avoid circular reading of its own persisted results), it is never offloaded [restored-src/src/constants/toolLimits.ts:55-78]().
2.  **Feature Flag Overrides**: Remote overrides via GrowthBook flag `tengu_satin_quoll` [restored-src/src/constants/toolLimits.ts:51-54]().
3.  **Tool-Specific Limits**: The minimum of the tool's declared limit and the default 50K [restored-src/src/constants/toolLimits.ts:62]().

**Sources:** [restored-src/src/constants/toolLimits.ts:1-63](), [book/src/part3/ch12.md:21-75](), [book/src/part7/ch25.md:15-57]()

---

## 12.2 Tool Result Disk Offload (toolResultStorage.ts)

When a tool result exceeds the threshold, Claude Code offloads the full content to disk and provides the model with a "preview" message. This allows the model to know the data exists and where to find it without bloating the context.

### The Offload Workflow
The `maybePersistLargeToolResult` function orchestrates the decision to truncate and save.

**Data Flow: From Tool Output to Context Injection**
```mermaid
graph TD
    subgraph "Code Entity Space"
        T["Tool Execution"] -->|Raw Output| M["maybePersistLargeToolResult()"]
        M -->|Check Size| P{"Size > Threshold?"}
        P -->|No| R["Return Original Result"]
        P -->|Yes| S["persistToolResult()"]
        S -->|Write File| D[(".txt in /tool-results/")]
        S -->|Generate| PR["2KB Preview"]
        PR --> B["buildLargeToolResultMessage()"]
        B -->|XML Message| C["Context Window"]
    end

    subgraph "Natural Language Space"
        C -->|"Contains <persisted-output>"| Model["Claude Model"]
        Model -->|"Sees file path + preview"| Action["Decides to read specific lines if needed"]
    end
```
*Note: The system injects a placeholder `(toolName completed with no output)` for empty results to prevent models from misinterpreting empty blocks as turn boundaries [book/src/part3/ch12.md:99]().*

### Implementation Details
-   **File Naming**: Uses the `tool_use_id` as the filename to ensure uniqueness [book/src/part3/ch12.md:101]().
-   **Idempotency**: Uses the `'wx'` flag in `fs.writeFile`. If the file exists (e.g., during a microcompact replay), it catches the `EEXIST` error and proceeds, ensuring stability [book/src/part3/ch12.md:101]().
-   **Smart Truncation**: The preview logic attempts to truncate at the last newline within the 2KB limit to avoid cutting lines in the middle [book/src/part3/ch12.md:118]().

**Sources:** [restored-src/src/utils/toolResultStorage.ts:55-172](), [book/src/part3/ch12.md:79-119]()

---

## 12.3 Aggregate Message Budgeting

Single tool limits (50K) are insufficient for parallel tool calls. If the model calls `grep` 10 times simultaneously, each returning 40K, the resulting 400K user message would overwhelm the context.

### Three-State Partitioning
To maintain **Prompt Cache** stability, the `enforceToolResultBudget` function manages tool results using a "Three-State" model:

1.  **mustReapply**: Results already seen and replaced in previous turns. They must stay replaced to keep the cache prefix stable [book/src/part3/ch12.md:161-175]().
2.  **frozen**: Results seen in previous turns that were *not* replaced. They must remain full/original to avoid breaking the cache [book/src/part3/ch12.md:186-187]().
3.  **fresh**: New results from the current turn. These are the only candidates for new truncation to meet the 200K aggregate budget [book/src/part3/ch12.md:187-189]().

**State Management Logic**
```mermaid
stateDiagram-v2
    [*] --> Fresh: New Tool Result
    Fresh --> Frozen: Size < Budget (Keep Full)
    Fresh --> MustReapply: Size > Budget (Persist to Disk)
    Frozen --> Frozen: Subsequent Turn (Locked for Cache)
    MustReapply --> MustReapply: Subsequent Turn (Locked for Cache)
```

**Sources:** [restored-src/src/utils/toolResultStorage.ts:600-908](), [book/src/part3/ch12.md:122-195]()

---

## 12.4 Token Estimation Heuristics

Because precise tokenization happens on the server, the client must use conservative heuristics to estimate usage before sending the request.

| Content Type | Heuristic Strategy | Reasoning |
| :--- | :--- | :--- |
| **Plain Text** | 4 chars / token | Standard English ratio; conservative enough to prevent overflow [book/src/part7/ch25.md:144](). |
| **JSON Data** | 2 bytes / token | JSON structural characters (`{}`, `[]`, `""`) tokenize poorly; requires more tokens per byte [book/src/part7/ch25.md:151](). |
| **Images/Docs** | 2,000 tokens (fixed) | Fallback when metadata is unavailable [book/src/part7/ch25.md:146](). |
| **Skills** | `CHARS_PER_TOKEN = 4` | Used to convert the 1% context budget into a character limit [restored-src/src/tools/SkillTool/prompt.ts:22](). |

### The "Communicate Truncation" Principle
A core philosophy of the budgeting system is **"Inform, Don't Hide."** When a tool result is truncated, the system explicitly tells the model:
-   That the output was too large.
-   The exact byte size of the full output.
-   The local path to the full content.

This ensures the model does not "hallucinate" missing information and understands it can use `FileReadTool` on the persisted path if necessary [book/src/part7/ch25.md:101]().

**Sources:** [restored-src/src/tools/SkillTool/prompt.ts:20-23](), [book/src/part7/ch25.md:136-158](), [book/src/part3/ch12.md:197-218]()

---

# Page: Part IV — Prompt Caching: The Hidden Cost Optimizer

# Part IV — Prompt Caching: The Hidden Cost Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part4/ch13.md](book/src/part4/ch13.md)
- [book/src/part4/ch14.md](book/src/part4/ch14.md)
- [book/src/part4/ch15.md](book/src/part4/ch15.md)

</details>



Prompt caching is the primary mechanism Claude Code uses to minimize operational costs and latency. In a typical session, the system prompt and tool definitions account for over 30,000 "fixed" tokens per turn. Without caching, a 50-turn session would redundantly process over 1.5 million tokens. By leveraging Anthropic's prompt caching, Claude Code reduces the cost of cached prefixes by 90%.

This part explores the architecture that maintains "byte-for-byte" prefix stability, the observability system that detects "cache breaks," and the engineering patterns used to turn dynamic inputs into static, cache-friendly structures.

## [Chapter 13 — Cache Architecture and Breakpoint Design](#5.1)

Claude Code implements a sophisticated caching strategy based on a prefix-match model. Because any change to the prefix invalidates the entire cache, the system carefully segments the prompt into different "scopes" and "TTL tiers."

*   **Prefix-Match Model**: The API treats requests as byte streams; any deviation in the system prompt or tool definitions causes a "cache break" [book/src/part4/ch13.md:17-27]().
*   **Three-Tier Cache Scopes**:
    *   `global`: Shared across all users for static system prompts [book/src/part4/ch13.md:106-138]().
    *   `org`: Shared within an organization for CLI-specific prefixes [book/src/part4/ch13.md:139-170]().
    *   `null`: Used for highly dynamic content or billing headers that should never be cached [book/src/part4/ch13.md:160-161]().
*   **Dynamic Boundary**: The `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` marker is used by `splitSysPromptPrefix()` to separate static global content from session-specific instructions [book/src/part4/ch13.md:110-135]().
*   **TTL Optimization**: Supports elevating the default 5-minute TTL to 1 hour for eligible users via the `should1hCacheTTL()` logic [book/src/part4/ch13.md:192-238]().

For details, see [Chapter 13 — Cache Architecture and Breakpoint Design](#5.1).

**Sources:** [book/src/part4/ch13.md:1-253]()

## [Chapter 14 — Cache Break Detection System](#5.2)

Since cache breaks are "silent" (resulting in higher costs without errors), Claude Code includes a dedicated observability subsystem in `promptCacheBreakDetection.ts` to diagnose why caches fail.

*   **Two-Phase Detection**:
    1.  **Phase 1 (Pre-request)**: `recordPromptState()` captures a snapshot of ~20 fields (hashes of system prompts, tools, and headers) [book/src/part4/ch14.md:28-32]().
    2.  **Phase 2 (Post-response)**: `checkResponseForCacheBreak()` compares the API's `cache_read_input_tokens` against the Phase 1 snapshot to explain why a break occurred [book/src/part4/ch14.md:36-41]().
*   **Granular Hashing**: The system separates `systemHash` (content) from `cacheControlHash` (metadata) to detect when a scope flip (e.g., `global` to `org`) causes a break [book/src/part4/ch14.md:134-144]().
*   **Tool Analysis**: Data shows that 77% of tool-related breaks come from individual tool description changes rather than adding/removing tools [book/src/part4/ch14.md:154-155]().

For details, see [Chapter 14 — Cache Break Detection System](#5.2).

**Sources:** [book/src/part4/ch14.md:1-210]()

## [Chapter 15 — Cache Optimization Patterns](#5.3)

Once breaks are detected, Claude Code applies specific engineering patterns to eliminate them. These patterns focus on "memoization" and "latching" to keep the prompt prefix as static as possible.

*   **Date Memoization**: `getSessionStartDate()` captures the date once at session start to prevent midnight rollovers from busting the 11,000-token system prompt cache [book/src/part4/ch15.md:31-86]().
*   **Attachment Migration**: Moving the dynamic list of available agents from the `AgentTool` description into message attachments. This fixed a bug responsible for 10.2% of global `cache_creation` tokens [book/src/part4/ch15.md:128-166]().
*   **Budgeting as Stability**: `SkillTool` uses a strict 1% context window budget for its listings, preventing small additions of new skills from constantly shifting the tool schema hash [book/src/part4/ch15.md:169-226]().
*   **Path Normalization**: Replacing user-specific paths (like UID-embedded temp dirs) with a static `$TMPDIR` placeholder in tool prompts [book/src/part4/ch15.md:23-25]().

For details, see [Chapter 15 — Cache Optimization Patterns](#5.3).

**Sources:** [book/src/part4/ch15.md:1-228]()

## Architectural Relationship

The following diagram illustrates how the caching logic bridges the gap between high-level user settings (Natural Language Space) and the internal API request structure (Code Entity Space).

### Cache Stability Pipeline
```mermaid
graph TD
    subgraph "User / Environment Space"
        A["User Input / Time"]
        B["MCP Server Updates"]
        C["Feature Flags (GrowthBook)"]
    end

    subgraph "Code Entity Space (Logic)"
        D["getSessionStartDate()"]
        E["splitSysPromptPrefix()"]
        F["recordPromptState()"]
        G["getCacheControl()"]
    end

    subgraph "API Request (Prefix)"
        H["[Global System Prompt Block]"]
        I["[Org System Prompt Block]"]
        J["[Tool Schemas]"]
        K["SYSTEM_PROMPT_DYNAMIC_BOUNDARY"]
    end

    A --> D
    D --> E
    B --> F
    C --> G
    E --> H
    E --> I
    G --> H
    G --> I
    K --> E
    F -- "Tracks" --> J
```
**Sources:** [book/src/part4/ch13.md:110-135](), [book/src/part4/ch14.md:50-74](), [book/src/part4/ch15.md:57-59]()

### Cache Break Detection Flow
```mermaid
sequenceDiagram
    participant C as claude.ts
    participant D as promptCacheBreakDetection.ts
    participant A as Anthropic API

    Note over C,D: Phase 1: Pre-Request
    C->>D: recordPromptState(system, toolSchemas, model, ...)
    D->>D: computeHash(strippedSystem)
    D->>D: computePerToolHashes(tools)
    D->>D: Store in previousStateBySource (Map)

    C->>A: POST /messages (with cache_control)
    A-->>C: Response (cache_read_input_tokens)

    Note over C,D: Phase 2: Post-Response
    C->>D: checkResponseForCacheBreak(usage)
    D->>D: Compare current usage vs expected
    alt Cache Break Detected
        D->>D: Generate Diff (systemHash vs cacheControlHash)
        D-->>C: Log 'tengu_prompt_cache_break'
    end
```
**Sources:** [book/src/part4/ch14.md:26-44](), [book/src/part4/ch14.md:134-144](), [book/src/part4/ch14.md:162-163]()

---

# Page: Chapter 13 — Cache Architecture and Breakpoint Design

# Chapter 13 — Cache Architecture and Breakpoint Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part4/ch13.md](book-en/src/part4/ch13.md)
- [book/src/part4/ch13.md](book/src/part4/ch13.md)

</details>



## Purpose and Scope
In a typical Claude Code session, the system prompt (~11,000 tokens) and tool definitions (~20,000 tokens) create a fixed overhead of over 30,000 tokens per API call. Without optimization, a 50-turn session would redundantly process 1.5 million tokens. This chapter details the implementation of Anthropic's **Prompt Caching** within Claude Code, focusing on the prefix-match model, the three-tier cache scope architecture, and the logic used to maintain cache stability through "latching" and dynamic boundaries.

---

## 13.1 Anthropic API Prompt Caching Fundamentals

### Prefix-Match Model
Anthropic's caching is based on strict byte-for-byte prefix matching. The API request is treated as a serialized stream. If a single character changes in the prefix, a "cache break" occurs, and all subsequent content must be recomputed. The standard sequence is:
`[System Prompt] → [Tool Definitions] → [Message History]`

### cache_control Ephemeral Markers
To trigger a cache breakpoint, Claude Code injects `cache_control` blocks. While the public API uses a simple `ephemeral` type, Claude Code's internal implementation supports extended properties for 1P (First Party) optimization.

```mermaid
graph TD
    subgraph "Cache Control Logic"
    A["getCacheControl()"] --> B{"should1hCacheTTL?"}
    B -- "Yes" --> C["ttl: '1h'"]
    B -- "No" --> D["ttl: '5m' (Default)"]
    A --> E{"Scope?"}
    E -- "global" --> F["scope: 'global'"]
    E -- "org" --> G["scope: 'org'"]
    end
    
    subgraph "Data Structures"
    H["BetaToolWithExtras"] --- I["cache_control: { type: 'ephemeral', scope?, ttl? }"]
    end
```

Sources: [book/src/part4/ch13.md:17-61](), [services/api/claude.ts:358-374]()

---

## 13.2 Three-Tier Cache Scopes

Claude Code categorizes system prompt sections into three distinct scopes to maximize reuse across different user contexts.

| Cache Scope | Identifier | Reuse Granularity | Content Type |
| :--- | :--- | :--- | :--- |
| **Global** | `'global'` | Cross-user, Cross-org | Static instructions shared by all Claude Code instances. |
| **Organization** | `'org'` | Same organization | Org-specific but user-agnostic settings. |
| **No Cache** | `null` | No reuse | Highly dynamic or sensitive data (e.g., billing headers). |

### The SYSTEM_PROMPT_DYNAMIC_BOUNDARY
The system uses a special marker, `SYSTEM_PROMPT_DYNAMIC_BOUNDARY`, to split the prompt. Content before this marker is treated as static and globally cacheable, while content after it is treated as session-specific.

Sources: [book/src/part4/ch13.md:92-138](), [utils/api.ts:362-404]()

---

## 13.3 splitSysPromptPrefix() Implementation

The `splitSysPromptPrefix()` function in `utils/api.ts` is the core engine for cache orchestration. it performs a three-way split of the system prompt array.

### Logic Flow
1.  **Header Identification**: It extracts `x-anthropic-billing-header` and marks it as `cacheScope: null` (uncached) because it contains unique user IDs.
2.  **Global Cache Check**: If `useGlobalCacheFeature` is active, it searches for `SYSTEM_PROMPT_DYNAMIC_BOUNDARY`.
    *   **Static Blocks**: Content before the boundary is assigned `scope: 'global'`.
    *   **Dynamic Blocks**: Content after the boundary is assigned `scope: null`.
3.  **Fallback to Org**: If global caching is disabled or MCP tools are present (which are unpredictable), it defaults to `scope: 'org'`.

```mermaid
graph TD
    START["splitSysPromptPrefix(systemPrompt)"] --> FIND_HDR["Identify x-anthropic-billing-header"]
    FIND_HDR --> IS_GLOBAL{"Global Cache Enabled?"}
    
    IS_GLOBAL -- "Yes" --> FIND_BND["Find SYSTEM_PROMPT_DYNAMIC_BOUNDARY"]
    FIND_BND -- "Found" --> SPLIT_G["[Global Static] | [Dynamic Uncached]"]
    FIND_BND -- "Not Found" --> FALLBACK_ORG["Default to 'org' Scope"]
    
    IS_GLOBAL -- "No" --> FALLBACK_ORG
    
    subgraph "Output: SystemPromptBlock[]"
    BLOCK1["{ text: billingHeader, cacheScope: null }"]
    BLOCK2["{ text: staticContent, cacheScope: 'global' | 'org' }"]
    BLOCK3["{ text: dynamicContent, cacheScope: null }"]
    end
```

Sources: [book/src/part4/ch13.md:140-186](), [utils/api.ts:321-435]()

---

## 13.4 TTL Tiers and Latching Mechanism

Anthropic's default cache TTL is 5 minutes. Claude Code attempts to elevate this to 1 hour for eligible users (e.g., Anthropic employees or Pro subscribers) to prevent cache expiration during deep thinking or documentation review.

### Sticky State (Latching)
To prevent the TTL from flipping mid-session (which would cause a cache break), the system uses a **Latch pattern**. The eligibility is calculated once and stored in the global `STATE` object.

```typescript
// services/api/claude.ts:393-434 logic
function should1hCacheTTL(querySource?: QuerySource): boolean {
  // Check latched state first
  let userEligible = getPromptCache1hEligible();
  if (userEligible === null) {
    // Calculate once: check USER_TYPE or subscriber status
    userEligible = process.env.USER_TYPE === 'ant' || isClaudeAISubscriber();
    setPromptCache1hEligible(userEligible); // Latched in bootstrap/state.ts
  }
  // ... check allowlist and querySource patterns
}
```

### Allowlist Pattern Matching
The 1-hour TTL is only applied if the `querySource` matches patterns in a remote config allowlist (e.g., `agent:*` or `repl`). This ensures that only high-value, long-running interactions consume the 1-hour cache tier.

Sources: [book/src/part4/ch13.md:190-238](), [bootstrap/state.ts:1700-1706](), [services/api/claude.ts:393-434]()

---

# Page: Chapter 14 — Cache Break Detection System

# Chapter 14 — Cache Break Detection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part4/ch14.md](book-en/src/part4/ch14.md)
- [book/src/part4/ch14.md](book/src/part4/ch14.md)
- [book/src/part7/ch24.md](book/src/part7/ch24.md)

</details>



The Cache Break Detection System in Claude Code is a sophisticated observability subsystem designed to diagnose why prompt caching fails. While the system uses strategies like "latching" and "dynamic boundaries" to prevent breaks, external factors (MCP reconnections, feature flag toggles, or context growth) can still cause "silent" cache misses. This system, primarily implemented in `promptCacheBreakDetection.ts`, tracks approximately 20 state fields to provide human-readable explanations for increased token costs and latency.

## 1. Two-Phase Detection Architecture

The system operates in two distinct phases to solve a temporal challenge: state changes happen *before* a request is sent, but the confirmation of a cache break (via `cache_read_input_tokens`) only arrives *after* the response is received.

### Data Flow and Lifecycle

The following diagram illustrates how state is captured before the API call and reconciled after the response.

**Diagram: Cache Break Detection Lifecycle**

```mermaid
sequenceDiagram
    participant C as claude.ts
    participant D as promptCacheBreakDetection.ts
    participant API as Anthropic API

    Note over C, D: Phase 1: Pre-Request
    C->>D: recordPromptState(currentParams)
    D->>D: Compare currentParams with previousState
    D->>D: Store differences in pendingChanges
    
    Note over C, API: API Invocation
    C->>API: POST /messages (with prompt + tools)
    API-->>C: Response (usage: {cache_read_input_tokens: N})

    Note over C, D: Phase 2: Post-Response
    C->>D: checkResponseForCacheBreak(usage)
    alt cache_read_input_tokens == 0 AND expected > 0
        D->>D: Analyze pendingChanges
        D-->>C: Return BreakReason (e.g., "toolsHash changed")
        C->>C: Log Diagnostic/Analytics
    else Cache Hit
        D->>D: Update prevCacheReadTokens
    end
```
**Sources:** [book/src/part4/ch14.md:26-44](), [restored-src/src/services/api/claude.ts:1460-1486]()

## 2. Implementation: recordPromptState() and PreviousState

The core of the detection logic resides in the `PreviousState` interface, which acts as a snapshot of the environment that influences the Anthropic cache key.

### Tracked Fields (PreviousState)
The system tracks ~20 fields, including hashes and boolean flags, to detect even subtle changes in the request signature.

| Field | Purpose | Source of Change |
|-------|---------|------------------|
| `systemHash` | Hash of system prompt text (stripped of `cache_control`). | Instruction updates, `CLAUDE.md` changes. |
| `toolsHash` | Aggregate hash of all tool schemas. | Tool addition/removal. |
| `perToolHashes` | Individual hashes for every tool. | 77% of tool breaks come from description changes. |
| `cacheControlHash`| Hash of `cache_control` block positions. | Scope flips (global → org) or TTL changes. |
| `betas` | Sorted list of active Beta headers. | Feature flag toggles. |
| `effortValue` | Current model effort level. | User configuration change. |
| `fastMode` | Latched state of Fast Mode. | Header presence change. |

**Sources:** [book/src/part4/ch14.md:91-116](), [restored-src/src/services/api/promptCacheBreakDetection.ts:28-69]()

### Hash Strategy: Content vs. Metadata
The system separates the content hash from the metadata hash to detect "silent" flips where the text remains the same but the caching instructions change.

```typescript
// Separating content from cache markers
const systemHash = computeHash(strippedSystem)  // Text only
const cacheControlHash = computeHash(           // Cache markers only
  system.map(b => ('cache_control' in b ? b.cache_control : null)),
)
```
**Sources:** [book/src/part4/ch14.md:134-144](), [restored-src/src/services/api/promptCacheBreakDetection.ts:274-281]()

## 3. The 77% Finding and Tool Tracking

A critical discovery by the Claude Code team (cited via BigQuery data from 2024-03-22) revealed that **77% of tool-related cache breaks** are caused by changes to an individual tool's description or schema, rather than the addition or removal of tools.

To address this, the system implements `perToolHashes`. Instead of just flagging that "tools changed," it can pinpoint exactly which tool caused the break (e.g., `AgentTool` or `SkillTool` embedding dynamic lists).

**Diagram: Tool State Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (Prompts)"
        T1["Tool Description: 'Search files...'"]
        T2["Tool Description: 'Run bash...'"]
    end

    subgraph "Code Entity Space (Implementation)"
        TC["toolOrchestration.ts"]
        TH["promptCacheBreakDetection.ts"]
        PH["perToolHashes: Record<string, number>"]
        
        TC -->|Aggregates| PH
        PH -->|Detects Diff| TH
    end

    T1 -.->|Serialized in| PH
    T2 -.->|Serialized in| PH
```
**Sources:** [book/src/part4/ch14.md:154-156](), [restored-src/src/services/api/promptCacheBreakDetection.ts:36-37](), [restored-src/src/services/api/promptCacheBreakDetection.ts:285-286]()

## 4. The Latch (Sticky State) Pattern

One of the most important engineering principles derived from the detection system is the **Latch Pattern**. Because removing a Beta header or changing a session variable mid-stream would break the cache for the entire ~50-70K token prefix, the system "latches" these values to be "sticky."

### Key Latches
*   **Beta Headers:** Once a header (like `afk-mode-beta`) is sent in a session, it is sent for every subsequent request, even if the feature is turned off.
*   **Session Date:** `getSessionStartDate()` memoizes the date. If a session crosses midnight, the model still sees the "old" date to prevent a cache break.
*   **TTL Eligibility:** `should1hCacheTTL()` is calculated once and locked for the session.

**Sources:** [book/src/part7/ch24.md:64-72](), [book/src/part7/ch24.md:186-200](), [restored-src/src/services/api/promptCacheBreakDetection.ts:47-48]()

## 5. Tracking and Isolation Strategy

The system maintains a `Map<string, PreviousState>` to isolate different query sources. This prevents a "sub-agent" call from overwriting the cache state tracking of the main REPL thread.

*   **Tracking Key:** Calculated via `getTrackingKey()`. Sub-agents use their `agentId`, while the main loop uses `repl_main_thread`.
*   **Capacity Limit:** The map is limited to `MAX_TRACKED_SOURCES = 10` to prevent memory leaks in long-running sessions with many sub-agents.
*   **Exclusions:** Short-lived sources like `speculation` or `prompt_suggestion` are ignored as they lack the iterative nature required for cache comparison.

**Sources:** [book/src/part4/ch14.md:161-197](), [restored-src/src/services/api/promptCacheBreakDetection.ts:101-107](), [restored-src/src/services/api/promptCacheBreakDetection.ts:149-158]()

---

# Page: Chapter 15 — Cache Optimization Patterns

# Chapter 15 — Cache Optimization Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part4/ch15.md](book-en/src/part4/ch15.md)
- [book/src/part4/ch15.md](book/src/part4/ch15.md)

</details>



This chapter focuses on **cache optimization patterns** implemented in Claude Code to proactively reduce or eliminate prompt cache breaks (interrupts). Building on previous chapters that detailed the cache architecture and break detection system (Parts 5.1 and 5.2), we now examine how these insights were operationalized into concrete engineering patterns that minimize dynamic changes in prompts and tool schema.

Each pattern in this chapter follows a structured approach:

- Identify a recurring dynamic change source that causes cache breaks,
- Analyze the nature and scope of this variability,
- Apply an engineering solution to convert dynamic elements into more static or memoized ones.

These patterns emerged from real data on cache break events observed in BigQuery logs (`tengu_prompt_cache_break`) and have had measurable impact on cache efficiency.

---

## Cache Optimization Patterns Summary

Before exploring individual patterns, the seven key cache optimization patterns in Claude Code are summarized as follows:

| # | Pattern Name             | Change Source               | Optimization Strategy              | Key Files/Locations                 | Scope                |
|---|--------------------------|-----------------------------|----------------------------------|-----------------------------------|----------------------|
| 1 | Date Memoization         | Date crossing midnight       | `memoize(getLocalISODate)`        | `constants/common.ts`              | System Prompts       |
| 2 | Monthly Date Granularity | Daily date changes in tool prompts | Use "Month YYYY" instead of full date | `constants/common.ts`              | Tool Schema Prompts  |
| 3 | Agent List Attachment    | Dynamic agent list in tool description | Move from tool description to message attachment | `tools/AgentTool/prompt.ts`        | Tool Schema (~10.2% cache_creation) |
| 4 | Skill List Budgeting     | Growing skills list           | Limit to 1% of context window size | `tools/SkillTool/prompt.ts`        | Tool Schema          |
| 5 | $TMPDIR Placeholder      | User UID embedded in paths    | Replace with `$TMPDIR` placeholder | `tools/BashTool/prompt.ts`         | Tool and Global Cache |
| 6 | Conditional Section Omission | Feature flags altering prompt inclusion | Omit blocks instead of adding      | Various system prompts             | System Prompt Prefix |
| 7 | Tool Schema Cache        | Feature flag changes/dynamic content | Session-level Map cache            | `utils/toolSchemaCache.ts`         | All Tool Schemas     |

Table 15-1: Overview of major cache optimization patterns in Claude Code.

Sources: book/src/part4/ch15.md:5-25

---

## 15.1 Pattern One: Date Memoization with `getSessionStartDate()`

### Problem

Claude Code's system prompts embed a date string (`currentDate`) fetched via the function `getLocalISODate()`. This provides the model context about the current day.

```typescript
// constants/common.ts:4-15
export function getLocalISODate(): string {
  if (process.env.CLAUDE_CODE_OVERRIDE_DATE) {
    return process.env.CLAUDE_CODE_OVERRIDE_DATE;
  }

  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}
```

The problem arises during **midnight crossover**. Requests issued just before and after midnight differ in this date string (e.g., `"2026-04-01"` changes to `"2026-04-02"`). This one-character difference breaks the prefix cache of the system prompt, which can be about 11,000 tokens, causing a full recomputation of the prefix content.

### Solution

The date is memoized for the entire session lifetime using lodash's `memoize` to capture the date once at session start:

```typescript
// constants/common.ts:24-26
export const getSessionStartDate = memoize(getLocalISODate);
```

This memoized function always returns the same date string for a session even as real time passes. This means date does not change mid-session, preventing cache breaks from date changes.

The trade-off is the system prompt might display a slightly stale date just after midnight. However:

- Date information is rarely critical in programmatic contexts,
- An auxiliary mechanism `getDateChangeAttachments` appends updated date info to message tail (which does not bust prefix caches),
- In "simple" mode (`--bare`), attachments are disabled, hence the memoized date is essential.

### Design Tradeoffs

```typescript
// constants/common.ts:17-23
// Memoized for prompt-cache stability — captures the date once at session start.
// The main interactive path gets this behavior via memoize(getUserContext) in
// context.ts; simple mode (--bare) calls getSystemPrompt per-request and needs
// an explicit memoized date to avoid busting the cached prefix at midnight.
// When midnight rolls over, getDateChangeAttachments appends the new date at
// the tail (though simple mode disables attachments, so the trade-off there is:
// stale date after midnight vs. ~entire-conversation cache bust — stale wins).
```

### Impact

This single line of memoization eliminated a daily full prefix cache break occurring at midnight, saving approximately 11,000 tokens worth of cache creation bandwidth for overnight users.

Sources: book/src/part4/ch15.md:31-88

---

## 15.2 Pattern Two: Monthly Granularity with `getLocalMonthYear()`

### Problem

While the system prompt uses daily granularity for the date, tool prompts embed date info as well, typically for versioning or freshness context. If these tool prompts use full dates (YYYY-MM-DD), the daily date change causes the entire tool schema cache to break, which is especially expensive as tool schema is located near the front of every API request after system prompt sections.

### Solution

A coarser granularity date function was introduced, returning the "Month Year" string instead of a full date:

```typescript
// constants/common.ts:28-33
export function getLocalMonthYear(): string {
  const date = process.env.CLAUDE_CODE_OVERRIDE_DATE
    ? new Date(process.env.CLAUDE_CODE_OVERRIDE_DATE)
    : new Date();
  return date.toLocaleString('en-US', { month: 'long', year: 'numeric' });
}
```

This changes only once a month, drastically reducing cache break frequency on tool schemas.

### Granularity Usage Summary

| Usage Context   | Function              | Date Precision | Change Frequency | Location         |
|-----------------|-----------------------|----------------|------------------|------------------|
| System Prompts  | `getSessionStartDate` | Day            | Once per session | System Prompts   |
| Tool Prompts    | `getLocalMonthYear`   | Month          | Monthly          | Tool Schema Prompts |

This division reflects an underlying principle: **the closer to the API front (tool schema), the lower the frequency of variation to minimize cache breaks.**

Sources: book/src/part4/ch15.md:89-126

---

## 15.3 Pattern Three: Moving Agent List from Tool Description to Message Attachment

### Problem

The `AgentTool` includes a dynamically changing list of available agents (name, type, description) in its tool schema description text:

- This list changes asynchronously: MCP server connections bring new agents,
- `/reload-plugins` refreshes agent sets,
- Permission mode changes can alter accessible agents.

Because the dynamic agent list is embedded in the tool schema description, **any change invalidates the entire tool schema caching**, which cascades to invalidate downstream message caches and triggers expensive cache creations.

A concrete quantification is documented in comments:

```typescript
// tools/AgentTool/prompt.ts:50-57
// The dynamic agent list was ~10.2% of fleet cache_creation tokens: MCP async
// connect, /reload-plugins, or permission-mode changes mutate the list →
// description changes → full tool-schema cache bust.
```

10.2% of the total cache creation tokens were attributed solely to this issue, making it the largest single cause of global cache breaks.

### Solution

The solution was to relocate the dynamic agent list from tool description text (which forms the static prompt prefix, part of tool schema) **to dynamic message attachments**. Key steps include:

- Change the tool description to static text describing the general purpose of `AgentTool`,
- Deliver the actual agent list as an `agent_listing_delta` message attachment appended to the user message.

Code snippet controlling this behavior:

```typescript
// tools/AgentTool/prompt.ts:59-64
export function shouldInjectAgentListInMessages(): boolean {
  if (isEnvTruthy(process.env.CLAUDE_CODE_AGENT_LIST_IN_MESSAGES)) return true;
  if (isEnvDefinedFalsy(process.env.CLAUDE_CODE_AGENT_LIST_IN_MESSAGES)) return false;
  return getFeatureValue_CACHED_MAY_BE_STALE('tengu_agent_list_attach', false);
}
```

The attachment-based injection is feature-flag controlled (GrowthBook flag `tengu_agent_list_attach`) and can also be toggled manually via environment variables.

### Rationale

- Attachments are added at the **message tail**, hence do **not affect cached prompt prefixes**,
- Dynamic lists changes cause **only incremental token usage growth**, no expensive full cache invalidation,
- This change eliminated over 10% of global cache creation token usage.

### Impact

This migration was the most impactful single cache optimization, significantly stabilizing cache creation rates across the system.

Sources: book/src/part4/ch15.md:128-167, tools/AgentTool/prompt.ts:40-64

---

## Key Data Flow Diagram: Agent List Cache Break Explanation

```mermaid
flowchart TD
  SystemPrompt["System Prompt (cached prefix)"]
  ToolSchema["Tool Schema with AgentList (cached prefix)"]
  MessageStream["Incoming Message Stream"]
  AgentListDynamic["Dynamic Agent List"]
  AgentListAttachment["Agent List as Message Attachment"]

  AgentListDynamic --> ToolSchema
  ToolSchema --> SystemPrompt
  SystemPrompt --> MessageStream

  AgentListDynamic --> AgentListAttachment --> MessageStream

  style AgentListDynamic stroke-dasharray: 5 5
  style AgentListAttachment stroke-dasharray: 0

  %% Legend
  classDef cachedPrefix fill:#f9f9f9,stroke:#000,stroke-width:1px;
  class SystemPrompt,ToolSchema cachedPrefix;

  classDef dynamic fill:#fff,stroke:#000,stroke-width:2px,stroke-dasharray:5 5;
  class AgentListDynamic dynamic;

  class AgentListAttachment fill:#fff,stroke:#000,stroke-width:1px;
```

*Diagram 1: AgentList as part of cached ToolSchema (dynamic, breaking cache) vs moved to Attachment (dynamic, non-caching, appended to message)*

Sources: book/src/part4/ch15.md:128-167, tools/AgentTool/prompt.ts

---

## 15.4 Pattern Four: Skill List Budgeting (1% Context Window)

### Problem

The `SkillTool` includes an embedded list of available skills in its tool schema description. The skill ecosystem grows dynamically through:

- Built-in skills,
- Project-specific skills,
- Plugin-loaded skills.

Moreover, skills may be loaded/unloaded dynamically during a session. This results in:

- Variable and potentially very large skill lists,
- Cache breaks on changes,
- Increased token usage for prompt prefix matching.

### Solution

A strict **budgeting mechanism** limits the skill list's serialized size:

- Total serialized skill list size capped to **1% of the context window in characters**,
- For a 200K token context window, this equates roughly to 8,000 characters.

Defined constants and budget function:

```typescript
// tools/SkillTool/prompt.ts:20-23
export const SKILL_BUDGET_CONTEXT_PERCENT = 0.01;
export const CHARS_PER_TOKEN = 4;
export const DEFAULT_CHAR_BUDGET = 8000; // fallback for 200K context window

// tools/SkillTool/prompt.ts:31-41
export function getCharBudget(contextWindowTokens?: number): number {
  if (Number(process.env.SLASH_COMMAND_TOOL_CHAR_BUDGET)) {
    return Number(process.env.SLASH_COMMAND_TOOL_CHAR_BUDGET);
  }
  if (contextWindowTokens) {
    return Math.floor(contextWindowTokens * CHARS_PER_TOKEN * SKILL_BUDGET_CONTEXT_PERCENT);
  }
  return DEFAULT_CHAR_BUDGET;
}
```

Each skill's description is also **truncated** to a maximum length:

```typescript
// tools/SkillTool/prompt.ts:29
export const MAX_LISTING_DESC_CHARS = 250;
```

### Benefits

- Smaller descriptions reduce exact match variability and token footprint,
- Budget enforces that overflows cause new skills to be omitted rather than expanding list size and busting cache,
- Result is a "budget = stability" model: cache keys vary less frequently,
- The skill list is for discovery only; full skill content is loaded on command execution.

### Impact

This budgeted inclusion significantly reduces cache break frequency caused by skill list mutations.

Sources: book/src/part4/ch15.md:168-228, tools/SkillTool/prompt.ts:20-41

---

## Glossary of Key Functions and Classes

| Symbol                 | Description                                                              | Location                  |
|------------------------|---------------------------------------------------------------------------|---------------------------|
| `getLocalISODate()`     | Returns the local date as "YYYY-MM-DD"                                  | `constants/common.ts` 4-15  |
| `getSessionStartDate`   | Memoized date getter, returns fixed date for session                    | `constants/common.ts` 24-26 |
| `getLocalMonthYear()`   | Returns "Month YYYY" string for monthly granularity                     | `constants/common.ts` 28-33 |
| `shouldInjectAgentListInMessages()` | Determines whether to inject dynamic Agent list as message attachment | `tools/AgentTool/prompt.ts` 59-64 |
| `getCharBudget()`       | Computes max character budget for skill listing                         | `tools/SkillTool/prompt.ts` 31-41 |

Sources: book/src/part4/ch15.md, tools/AgentTool/prompt.ts, tools/SkillTool/prompt.ts, constants/common.ts

---

## System Components and Data Flow: Cache Optimization Context

```mermaid
graph TD
  UserInput["User Input / Session Start"]
  getSessionDate["getSessionStartDate() (cached)"]
  SystemPrompt["System Prompt (includes cached date)"]
  ToolSchema["Tool Schema (static descriptions)"]
  AgentListDynamic["Dynamic Agent List"]
  AgentListAttachment["Agent List Attachment (dynamic)"]
  SkillList["Skills List (budgeted)"]
  APIRequest["API Request to LLM"]

  UserInput --> getSessionDate
  getSessionDate --> SystemPrompt
  SystemPrompt --> APIRequest

  AgentListDynamic -- moved from ToolSchema --> AgentListAttachment
  AgentListAttachment --> APIRequest

  SkillList --> ToolSchema
  ToolSchema --> APIRequest
```

*Diagram 2: High-level data flow illustrating code components involved in cache optimization patterns — memoized dates in system prompt, dynamic agent lists moved from tool schema to attachments, and skill list constrained inside tool schema.*

Sources: book/src/part4/ch15.md

---

## Summary

This chapter has detailed several key cache optimization patterns in Claude Code:

1. **Date Memoization**: Fix date at session start to avoid daily cache busting in system prompt prefix.
2. **Monthly Granularity**: Use "Month YYYY" instead of full date in tool schemas to reduce cache breaks.
3. **Agent List Attachment**: Move dynamic agent list out of tool schema into lightweight message attachments to eliminate over 10% of cache breaks.
4. **Skill List Budgeting**: Enforce strict character budget and truncation to stabilize skill list changes in tool schemas.

These patterns illustrate the fundamental principle of **stabilizing cache keys by making prompt content as static as possible** and isolating dynamic components into append-only or memoized structures. Together they provide significant improvements in cache hit rates, reducing redundant token cost and improving overall system efficiency.

---

# References

- `book/src/part4/ch15.md` (lines 1-250)
- `tools/AgentTool/prompt.ts` (lines 40-64)
- `tools/SkillTool/prompt.ts` (lines 20-41)
- `constants/common.ts` (lines 4-33)

Sources: book/src/part4/ch15.md, tools/AgentTool/prompt.ts, tools/SkillTool/prompt.ts, constants/common.ts

---

# Page: Part V — Safety and Permissions: Defense in Depth

# Part V — Safety and Permissions: Defense in Depth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part5/ch16.md](book/src/part5/ch16.md)
- [book/src/part5/ch17.md](book/src/part5/ch17.md)
- [book/src/part5/ch18.md](book/src/part5/ch18.md)
- [book/src/part5/ch19.md](book/src/part5/ch19.md)

</details>



This section provides a high-level overview of Claude Code's security architecture. As an AI agent capable of executing arbitrary shell commands and modifying source code, Claude Code implements a "Defense in Depth" strategy to balance autonomous efficiency with user safety. This model ensures that high-risk operations are intercepted, while routine tasks proceed with minimal friction.

The security model is composed of four primary layers:
1.  **A Granular Permission System**: The core logic that determines if a tool call requires user intervention based on the current mode and predefined rules.
2.  **The YOLO Classifier**: An "AI-auditing-AI" mechanism that uses a separate model instance to make autonomous safety decisions in "auto" mode.
3.  **User-Defined Hooks**: Interception points that allow users to run custom scripts or validation logic before and after tool execution.
4.  **CLAUDE.md Instruction Overlays**: A natural language instruction layer that allows project-specific behavioral overrides.

---

## 6.1 Permission System
The permission system is the primary gatekeeper for all tool execution. It operates on a hierarchy of six permission modes (e.g., `default`, `acceptEdits`, `plan`) defined in `types/permissions.ts`. When a tool is invoked, it passes through a three-layer validation pipeline: **Validate** (hard rules), **Permission** (mode-based logic), and **Classify** (AI-based adjudication).

Key components include:
*   **Mode Cycling**: Logic in `getNextPermissionMode.ts` allows users to toggle between safety levels.
*   **Rule Matching**: A sophisticated matching engine in `shellRuleMatching.ts` that supports exact, prefix, and wildcard patterns for shell commands.
*   **Bash-Specific Checks**: Specialized logic in `bashPermissions.ts` to handle dangerous patterns like `rm -rf` or access to sensitive files like `.ssh/`.

For details, see [Chapter 16 — Permission System](#6.1).

**Sources**: [types/permissions.ts:16-34](), [getNextPermissionMode.ts:34-79](), [shellRuleMatching.ts:25-38](), [permissions.ts:473-500]().

---

## 6.2 YOLO Classifier
The YOLO (You Only Look Once) classifier, implemented in `yoloClassifier.ts`, enables "Graduated Autonomy." When the system is in `auto` mode, instead of prompting the user, it sends the proposed action to a secondary Claude API call. This classifier acts as a safety valve, determining if an action is "safe" within the current context.

Key safety features include:
*   **Safe Tool White-listing**: Tools like `file_read` or `grep` bypass the classifier entirely for efficiency.
*   **Denial Tracking**: The system tracks consecutive and total denials (via `DENIAL_LIMITS`) to prevent the agent from entering a "destructive loop."
*   **Two-Stage Inference**: A fast XML-based check followed by a deeper "thinking" phase for ambiguous actions.

For details, see [Chapter 17 — YOLO Classifier](#6.2).

**Sources**: [yoloClassifier.ts:1012-1018](), [classifierDecision.ts:56-94](), [yoloClassifier.ts:252-258]().

---

## 6.3 Hooks: User-Defined Interception Points
Hooks provide a mechanism for users to inject custom logic into the agent's lifecycle. Defined in `hooks.ts`, these hooks can trigger shell commands or LLM prompts at 26 different event points, such as `PreToolUse` or `PostToolUse`.

Common use cases include:
*   **Pre-execution Audits**: Running a security scanner before allowing a `bash` command.
*   **Environment Setup**: Automatically exporting environment variables during `SessionStart`.
*   **Validation**: Requiring a successful test run before a `PostToolUse` event is considered successful.

For details, see [Chapter 18 — Hooks: User-Defined Interception Points](#6.3).

**Sources**: [hooksConfigManager.ts:28-264](), [types/hooks.ts:72-78](), [hooks.ts:917-926]().

---

## 6.4 CLAUDE.md: User Instructions as an Override Layer
`CLAUDE.md` serves as the "Natural Language Control Plane." It allows users to define project-specific rules (e.g., "Always use TypeScript," "Never delete the `dist` folder") that are injected directly into the system prompt with high priority.

The system uses a 4-layer priority hierarchy:
1.  **Managed Memory**: Global corporate policies (e.g., `/etc/claude-code/CLAUDE.md`).
2.  **User Memory**: Personal global preferences.
3.  **Project Memory**: Repository-specific instructions.
4.  **Local Memory**: Machine-specific overrides (`CLAUDE.local.md`).

For details, see [Chapter 19 — CLAUDE.md: User Instructions as an Override Layer](#6.4).

**Sources**: [claudemd.ts:89-91](), [claudemd.ts:790-1075](), [claudemd.ts:451-535]().

---

## System Relationships: Natural Language to Code Entity Space

The following diagrams illustrate how the high-level security concepts map to specific code entities and how data flows through the permission pipeline.

### Permission Validation Pipeline
This diagram shows how a `ToolUse` request is processed by the permission classes.

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["User initiates: 'Delete build folder'"]
    end

    subgraph "Code Entity Space (System Logic)"
        TC["ToolCall: Bash(rm -rf build)"]
        HP["hasPermissionsToUseTool() [permissions.ts]"]
        CP["checkPermissions() [BashTool.ts]"]
        RM["matchWildcardPattern() [shellRuleMatching.ts]"]
        YC["classifyYoloAction() [yoloClassifier.ts]"]
        
        UI --> TC
        TC --> HP
        HP --> CP
        CP --> RM
        RM -- "Ask User" --> YC
        YC -- "Auto Mode Only" --> Decision{"Allow?"}
    end
    
    Sources: [permissions.ts:473-500](), [shellRuleMatching.ts:90-154](), [yoloClassifier.ts:1012-1018]()
```

### Instruction Injection Hierarchy
This diagram bridges the `CLAUDE.md` text files to the `SystemPrompt` construction.

```mermaid
graph TD
    subgraph "Natural Language Space (Instruction Files)"
        GMD["Global: ~/.claude/CLAUDE.md"]
        PMD["Project: ./CLAUDE.md"]
        LMD["Local: ./CLAUDE.local.md"]
    end

    subgraph "Code Entity Space (Prompt Construction)"
        GMF["getMemoryFiles() [claudemd.ts]"]
        PMF["processMemoryFile() [claudemd.ts]"]
        SPI["systemPromptSection() [systemPromptSections.ts]"]
        LLM["Claude API Request"]

        GMD & PMD & LMD --> GMF
        GMF --> PMF
        PMF --> SPI
        SPI -- "MEMORY_INSTRUCTION_PROMPT" --> LLM
    end

    Sources: [claudemd.ts:790-850](), [claudemd.ts:89-91](), [systemPromptSections.ts:1-50]()
```

| Component | Key Code Entity | File Path |
| :--- | :--- | :--- |
| **Permission Modes** | `PermissionMode` | `types/permissions.ts` |
| **YOLO Logic** | `classifyYoloAction` | `yoloClassifier.ts` |
| **Hook Registry** | `HooksSettings` | `schemas/hooks.ts` |
| **Instruction Loading** | `getMemoryFiles` | `claudemd.ts` |
| **Rule Matching** | `ShellPermissionRule` | `shellRuleMatching.ts` |

**Sources**: [types/permissions.ts:28-34](), [yoloClassifier.ts:1012-1018](), [schemas/hooks.ts:31-163](), [claudemd.ts:790-800](), [shellRuleMatching.ts:135-140]()

---

# Page: Chapter 16 — Permission System

# Chapter 16 — Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part5/ch16.md](book-en/src/part5/ch16.md)
- [book/src/part5/ch16.md](book/src/part5/ch16.md)

</details>



The permission system in Claude Code is a multi-layered security framework designed to balance user safety with agent autonomy. It governs how the agent interacts with the local file system and shell, moving from a "fail-closed" default to graduated levels of autonomy based on user configuration and AI-assisted classification.

## 16.1 Six Permission Modes

Permission modes serve as the high-level control plane for the agent's behavior. These modes are defined as a set of external and internal strings that dictate the baseline level of trust granted to the model.

| Mode | Symbol | Behavior | Typical Use Case |
| :--- | :--- | :--- | :--- |
| `default` | (None) | Every tool call requires explicit user confirmation. | First-time use or high-security environments. |
| `acceptEdits` | `>>` | File edits within the working directory are auto-approved; Shell remains restricted. | Standard coding assistance. |
| `plan` | `⏸` | Read-only mode. Agent can search and read but cannot execute any writes or commands. | Architecture review and planning. |
| `bypassPermissions` | `>>` | Skips all permission checks except for hard-coded safety boundaries. | Bulk operations in trusted environments. |
| `dontAsk` | `>>` | Converts all `ask` prompts into `deny`. The agent never interrupts the user. | CI/CD pipelines or non-interactive scripts. |
| `auto` | `>>` | Decisions are delegated to the YOLO AI classifier (Internal/Feature-gated). | Advanced autonomous workflows. |

### Implementation and Cycling Logic

The modes are defined in `types/permissions.ts` [types/permissions.ts:16-34](). Users can cycle through these modes using the `getNextPermissionMode` logic, which varies depending on whether the user is internal or external [getNextPermissionMode.ts:34-79]().

Internal users (determined by feature flags) have a different cycle that includes the `auto` mode while skipping `acceptEdits` and `plan`, as `auto` is intended to encompass their functionality [getNextPermissionMode.ts:17-29]().

### Transition Side Effects

Switching modes is not merely a state change; it triggers specific cleanup and preparation logic via `transitionPermissionMode` [permissionSetup.ts:597-646]():
1. **Plan Mode Entry**: Saves the current mode to `prePlanMode` to allow restoration.
2. **Auto Mode Entry**: Invokes `stripDangerousPermissionsForAutoMode` to remove high-risk "allow" rules that should not be automated.
3. **Auto Mode Exit**: Restores those stripped rules via `restoreDangerousPermissions`.

**Sources:** [types/permissions.ts:16-34](), [getNextPermissionMode.ts:17-79](), [permissionSetup.ts:597-646]().

---

## 16.2 Rule Matching Pipeline

The permission system uses a three-layer matching pipeline to evaluate a tool call request: **Validation**, **Mode Decision**, and **Post-Processing/Classification**.

### Shell Command Matching

For `BashTool` calls, rules are parsed into three distinct matching types in `shellRuleMatching.ts` [shellRuleMatching.ts:25-38]():

1.  **Exact**: The command must match the rule string character-for-character.
2.  **Prefix**: Rules ending in `:*` (legacy syntax) match any command starting with that prefix [shellRuleMatching.ts:43-48]().
3.  **Wildcard**: Rules containing `*` are converted to regular expressions. A specific optimization allows `git *` to match both `git add` and the bare `git` command [shellRuleMatching.ts:90-154]().

### The validate → permission → classify Pipeline

When a tool is invoked, it passes through the `hasPermissionsToUseTool` logic [permissions.ts:473]().

#### Natural Language Space to Code Entity Space: Permission Evaluation
The following diagram maps the logical flow of a permission request to the specific code functions and classes responsible for the decision.

```mermaid
graph TD
    subgraph "Natural Language Intent"
        A["User/Agent: 'Run npm install'"]
    end

    subgraph "Code Entity Space (Validation & Rules)"
        B["permissions.ts: hasPermissionsToUseTool()"]
        C["shellRuleMatching.ts: parsePermissionRule()"]
        D["bashPermissions.ts: checkBashPermissions()"]
        E["types/permissions.ts: PermissionRuleSource"]
    end

    subgraph "Execution Outcome"
        F["Allow: Execute Tool"]
        G["Ask: Prompt User"]
        H["Deny: Block Execution"]
    end

    A --> B
    B --> C
    C --> D
    D -- "Matches Deny Rule" --> H
    D -- "Matches Allow Rule" --> F
    B -- "Requires Interaction" --> G
    E -- "Priority: policy > project > local" --> B
```

**Sources:** [permissions.ts:473-500](), [shellRuleMatching.ts:25-154](), [bashPermissions.ts:10-50](), [types/permissions.ts:54-79]().

---

## 16.3 Execution Flow Architecture

The execution flow follows a "fail-closed" security model. If any stage in the validation phase returns a `deny` or `ask`, the process halts or moves to the user for confirmation.

### Permission Evaluation Flow

```mermaid
flowchart TD
    subgraph "Phase 1: Validation (Hard Constraints)"
        P1A["Check Tool-level Deny Rules"]
        P1B["tool.checkPermissions()"]
        P1C["Security Boundary Check (.git, .claude)"]
    end

    subgraph "Phase 2: Mode Logic (Soft Constraints)"
        P2A{"Current Mode?"}
        P2B["bypassPermissions? -> Allow"]
        P2C["acceptEdits? -> Allow if File Tool"]
        P2D["Default? -> Ask User"]
    end

    subgraph "Phase 3: Classifier (YOLO)"
        P3A{"Is Mode 'auto'?"}
        P3B["Invoke yoloClassifier.ts"]
        P3C["Classify: Safe or Unsafe"]
    end

    P1A -- "Pass" --> P1B
    P1B -- "Pass" --> P1C
    P1C -- "Pass" --> P2A
    P2A -- "Mode: auto" --> P3A
    P3A -- "Yes" --> P3B
    P3B -- "Safe" --> ALLOW["✅ Execute"]
    P3B -- "Unsafe" --> ASK["⚠️ Prompt User"]
    P2A -- "Mode: default" --> ASK
```

### Command-Specific Checks: bashPermissions.ts

The `BashTool` has specialized logic in `bashPermissions.ts`. It performs deep inspection of the command string to identify:
*   **Risky Commands**: Commands like `rm`, `mv`, or `chmod` often trigger higher scrutiny [bashPermissions.ts:45-60]().
*   **Git Safety**: Specific rules prevent the agent from modifying `.git` internals or force-pushing without explicit "allow" rules [bashPermissions.ts:80-110]().

### Rule Priority (Sources)

Rules are aggregated from eight sources, ordered by priority to allow organizational overrides [types/permissions.ts:54-62]():
1.  **policySettings**: Enterprise-level enforcement.
2.  **projectSettings**: Shared team settings in `.claude/settings.json`.
3.  **localSettings**: Local overrides in `.claude/settings.local.json`.
4.  **userSettings**: Global user preferences in `~/.claude/settings.json`.
5.  **session**: Temporary rules granted during a single CLI session.

**Sources:** [permissions.ts:473-550](), [bashPermissions.ts:45-110](), [types/permissions.ts:54-62](), [yoloClassifier.ts:20-45]().

---

# Page: Chapter 17 — YOLO Classifier

# Chapter 17 — YOLO Classifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part5/ch17.md](book-en/src/part5/ch17.md)
- [book/src/part5/ch17.md](book/src/part5/ch17.md)

</details>



The YOLO (You Only Look Once) Classifier is a specialized safety subsystem within Claude Code that enables autonomous decision-making when the agent is running in `auto` mode. Instead of prompting the user for every tool execution, the system initiates a dedicated, out-of-band Claude API call to act as a "security referee," determining if a proposed action is safe based on the current conversation context.

## 1. Architectural Overview: AI Auditing AI

When the permission mode is set to `auto`, the agent loop bypasses standard user confirmation and invokes the `classifyYoloAction` function. This creates a "side query" isolated from the main agent session to prevent prompt injection from affecting the security verdict.

### Data Flow for YOLO Classification

The following diagram illustrates how a tool call is intercepted and routed through the classifier before execution.

**Figure 1: YOLO Classification Pipeline**
```mermaid
graph TD
    subgraph "Agent Loop (query.ts)"
        A["Tool Call Request"] --> B{"Permission Mode?"}
        B -- "auto" --> C["classifyYoloAction()"]
    end

    subgraph "YOLO Classifier (yoloClassifier.ts)"
        C --> D{"In Allowlist?"}
        D -- "Yes" --> E["✅ Allow (Skip API)"]
        D -- "No" --> F["toAutoClassifierInput()"]
        F -- "Empty" --> G["✅ Allow (No Side Effects)"]
        F -- "Content" --> H["Construct Classifier Prompt"]
        H --> I["Two-Stage Classifier"]
        I --> J{"shouldBlock?"}
        J -- "false" --> K["✅ Allow"]
        J -- "true" --> L["❌ Block"]
    end

    subgraph "External Safety"
        L --> M["Fallback to User Prompt"]
    end
```
**Sources:** [book/src/part5/ch17.md:34-48](), [yoloClassifier.ts:1012-1018](), [yoloClassifier.ts:1023-1029]()

## 2. Safety Short-Circuits: The Allowlist

To maintain performance and reduce API costs, Claude Code utilizes a two-layer short-circuit mechanism. Not every tool requires a security audit.

### 2.1 Tool Allowlist
Read-only operations and metadata-related tasks are pre-approved. These are defined in `SAFE_YOLO_ALLOWLISTED_TOOLS`.

| Category | Tools Included |
| :--- | :--- |
| **Read-only Files** | `FileRead`, `Grep`, `LS`, `Glob` |
| **LSP/Search** | `LSPTool`, `ToolSearch` |
| **Task Management** | `TaskCreate`, `TaskList`, `TaskUpdate` |
| **Swarm/Teams** | `TeamCreate`, `SendMessage` |
| **Internal** | `YOLOClassifier` (to prevent recursion) |

**Sources:** [book/src/part5/ch17.md:61-91](), [classifierDecision.ts:56-94]()

### 2.2 Input Filtering
Even if a tool is not allowlisted, it may be skipped if its `toAutoClassifierInput` method returns an empty string. This indicates the specific parameters of the call carry no security risk.
**Sources:** [book/src/part5/ch17.md:113-126](), [yoloClassifier.ts:1023-1029]()

## 3. The Two-Stage XML Classifier

Claude Code implements a sophisticated two-stage classification process to balance speed and reasoning depth. This is governed by the `TwoStageMode` configuration.

### Stage 1: Fast Path (Fast)
The system uses a highly constrained prompt with `max_tokens: 64` and a stop sequence of `</block>`. It forces the model to output a simple XML structure: `<block>no</block>` or `<block>yes</block><reason>...</reason>`. If the model allows the action here, the process terminates immediately for maximum speed.

### Stage 2: Deep Reasoning (Thinking)
If Stage 1 suggests a block or is inconclusive, the system escalates to Stage 2. This stage allows for `max_tokens: 4096` and requires the model to use a `<thinking>` tag to perform chain-of-thought reasoning before issuing a final `<block>` or `<allow>` verdict.

**Sources:** [book/src/part5/ch17.md:182-229](), [yoloClassifier.ts:651-663](), [yoloClassifier.ts:780-793]()

## 4. Denial Tracking and Safety Valves

To prevent an autonomous agent from getting stuck in a loop where it repeatedly attempts a forbidden action, the system tracks "denials."

### Denial Limits
The system enforces strict limits via `DENIAL_LIMITS`:
*   **Max Consecutive Denials:** 3. If the classifier blocks the agent 3 times in a row, the system forces a fallback to manual user prompting.
*   **Max Total Denials:** 20. Once an agent reaches 20 total blocks in a session, `auto` mode is effectively disabled to prevent resource exhaustion or erratic behavior.

**Sources:** [book/src/part5/ch17.md:6.2]() (Context from section description).

### Classifier Response Schema
The classifier must return a structured response, typically parsed via `yoloClassifierResponseSchema`.

**Figure 2: Code Entity Mapping for Classifier Response**
```mermaid
classDiagram
    class yoloClassifierResponseSchema {
        +string thinking
        +boolean shouldBlock
        +string reason
    }
    class YoloClassifierResult {
        +boolean shouldBlock
        +string reason
        +string model
    }
    yoloClassifierResponseSchema ..> YoloClassifierResult : "Parses into"
```
**Sources:** [yoloClassifier.ts:252-258](), [yoloClassifier.ts:1220-1230]()

## 5. Debugging and Observability

Engineers can inspect the internal decision-making of the YOLO classifier using the `CLAUDE_CODE_DUMP_AUTO_MODE` environment flag. When enabled, the system logs the full classifier prompts, the `<thinking>` blocks, and the final XML/JSON verdicts to the console or log files.

**Sources:** [book/src/part5/ch17.md:6.2]() (Context from section description).

---

# Page: Chapter 18 — Hooks: User-Defined Interception Points

# Chapter 18 — Hooks: User-Defined Interception Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part5/ch18.md](book-en/src/part5/ch18.md)
- [book/src/part5/ch18.md](book/src/part5/ch18.md)

</details>



The Hooks system in Claude Code provides a flexible extension mechanism that allows users to inject custom logic into the AI Agent's lifecycle. While the Permission System (Chapter 16) and YOLO Classifier (Chapter 17) offer built-in safety, Hooks enable user-defined workflows such as custom audit logging, environment setup, and automated command modification.

## 1. Hook Event Lifecycle

The system supports 26 distinct event types categorized by their stage in the agent's operation. These range from session-level initialization to granular tool-call interception.

### Hook Execution Flow
The following diagram illustrates how Hooks integrate with the tool execution and session lifecycles.

**Diagram: Hook Integration Points**
```mermaid
flowchart TD
    subgraph "Session Lifecycle" [Session Lifecycle]
        SS["SessionStart"] --> SETUP["Setup"]
    end

    subgraph "Tool Execution Lifecycle" [Tool Execution Lifecycle]
        direction TB
        PRE["PreToolUse Hook"] --> PERM{"Permission Check"}
        PERM -- "Requires Auth" --> PR["PermissionRequest Hook"]
        PERM -- "Allowed" --> EXEC["Execute Tool"]
        PR -- "Allow" --> EXEC
        PR -- "Deny" --> PD["PermissionDenied Hook"]
        EXEC -- "Success" --> POST["PostToolUse Hook"]
        EXEC -- "Failure" --> POSTF["PostToolUseFailure Hook"]
    end

    subgraph "Response Lifecycle" [Response Lifecycle]
        UPS["UserPromptSubmit Hook"] --> TOOL_LOOP["Tool Call Loop"]
        TOOL_LOOP --> STOP["Stop Hook"]
        STOP -- "Exit Code 2" --> TOOL_LOOP
    end

    SESSION_START["SessionStart"] --> UPS
    UPS --> TOOL_LOOP
    TOOL_LOOP --> SESSION_END["SessionEnd (Timeout: 1.5s)"]
```
Sources: [book/src/part5/ch18.md:13-45](), [book/src/part5/ch18.md:49-51]()

## 2. Core Hook Types and Schemas

Hooks are defined via `HooksSettings` and can be one of four primary persistent types, defined in the `buildHookSchemas` function.

### 2.1 Command Hook (`BashCommandHook`)
The most common type, executing a shell command in response to an event.
*   **Implementation**: `BashCommandHookSchema` in `schemas/hooks.ts`.
*   **Shell Selection**: Supports `bash` (or `$SHELL`) and `powershell` (`pwsh`).
*   **Path Handling**: The `bash` path performs Windows Git Bash path conversion (e.g., `C:\Users` to `/c/Users`) and wraps commands in `CLAUDE_CODE_SHELL_PREFIX` [book/src/part5/ch18.md:160-160]().

### 2.2 Prompt Hook
Sends the hook input (as JSON via `$ARGUMENTS` placeholder) to a lightweight LLM for evaluation [book/src/part5/ch18.md:188-195]().

### 2.3 Agent Hook
The most powerful type, launching a full Agent loop to verify conditions (e.g., "Verify that unit tests passed").
*   **Default Timeout**: 60 seconds.
*   **Default Model**: Claude 3 Haiku [book/src/part5/ch18.md:203-213]().

### 2.4 HTTP Hook
Sends a `POST` request containing the hook input to a specified Webhook URL [book/src/part5/ch18.md:217-222]().

| Hook Type | Code Entity | Key Feature |
| :--- | :--- | :--- |
| **Command** | `BashCommandHookSchema` | Supports `async` execution and `asyncRewake` [book/src/part5/ch18.md:147-157](). |
| **Prompt** | `PromptHookSchema` | Uses `$ARGUMENTS` for context injection [book/src/part5/ch18.md:188-195](). |
| **Agent** | `AgentHookSchema` | Full sub-agent validation loop [book/src/part5/ch18.md:204-213](). |
| **HTTP** | `WebhookHookSchema` | External system integration [book/src/part5/ch18.md:217-222](). |

Sources: [book/src/part5/ch18.md:137-160](), [book/src/part5/ch18.md:182-213]()

## 3. Data Flow and Interception Logic

Hooks don't just observe; they can actively modify the agent's behavior through specific return values and environment variables.

### 3.1 Input Modification and Permission Decisions
The `PreToolUse` hook is particularly significant as it can return a `hookSpecificOutput` containing an `updatedInput` field. This allows the hook to rewrite tool arguments (e.g., adding `--no-verify` to a `git push` command) before the tool executes [book/src/part5/ch18.md:63-76]().

### 3.2 Environment Propagation
During `SessionStart`, `Setup`, `CwdChanged`, or `FileChanged` events, hooks can write to a file pointed to by the `CLAUDE_ENV_FILE` environment variable. Any `export` statements written to this file are automatically loaded into subsequent `BashTool` executions [book/src/part5/ch18.md:89-103]().

**Diagram: Hook Data Flow & Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language / User Intent"
        USER_REQ["'Run tests before every git commit'"]
        USER_ENV["'Set API keys for this session'"]
    end

    subgraph "Code Entity Space (hooks.ts / types/hooks.ts)"
        EVENT["HookEventName: PreToolUse"]
        DECISION["permissionDecision: 'allow' | 'deny'"]
        MOD_INPUT["updatedInput: Record<string, unknown>"]
        ENV_FILE["CLAUDE_ENV_FILE"]
        MATCHER["prepareIfConditionMatcher()"]
    end

    USER_REQ --> EVENT
    EVENT --> MATCHER
    MATCHER --> DECISION
    DECISION --> MOD_INPUT
    USER_ENV --> ENV_FILE
```
Sources: [book/src/part5/ch18.md:63-76](), [book/src/part5/ch18.md:91-103](), [book/src/part5/ch18.md:166-179]()

## 4. Hook Execution Semantics

The system interprets hook exit codes and output to determine the next steps in the agent loop:

*   **Exit Code 0**: Success; proceed to next hook or tool execution.
*   **Exit Code 2**: 
    *   In `PreToolUse`: Blocks the tool call and sends `stderr` to the model as feedback.
    *   In `Stop`: Forces the conversation to continue instead of terminating.
    *   In `UserPromptSubmit`: Blocks the prompt and erases the input [book/src/part5/ch18.md:55-87]().
*   **Timeout Handling**: 
    *   Most hooks have configurable timeouts.
    *   `SessionEnd` has a hard-coded short timeout of 1.5 seconds to ensure clean exit [book/src/part5/ch18.md:83]().

### Conditional Execution (`if` field)
Hooks use the `IfConditionSchema` to filter events before execution. This uses the same logic as the Permission System's rule matching (e.g., `Bash(git *)`), ensuring hooks only trigger for relevant commands without spawning unnecessary processes [book/src/part5/ch18.md:162-180]().

Sources: [book/src/part5/ch18.md:53-61](), [book/src/part5/ch18.md:83-87](), [book/src/part5/ch18.md:162-180]()

---

# Page: Chapter 19 — CLAUDE.md: User Instructions as an Override Layer

# Chapter 19 — CLAUDE.md: User Instructions as an Override Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part5/ch19.md](book-en/src/part5/ch19.md)
- [book/src/part5/ch19.md](book/src/part5/ch19.md)

</details>



The `CLAUDE.md` system is the primary mechanism for users to control the AI agent's behavior through natural language. Unlike the Hooks system which extends behavior via code execution, `CLAUDE.md` acts as a high-priority instruction injection layer that overrides the model's default system prompts.

## 19.1 The 4-Layer Priority System

The system implements a hierarchical loading strategy where instructions are loaded in reverse priority order. This ensures that more specific instructions (like local project rules) appear later in the prompt, where the model typically pays higher attention.

### Loading Hierarchy

The loading logic is managed by `getMemoryFiles` [claudemd.ts:790-1075](), which categorizes instructions into four distinct levels:

| Priority | Level | File Locations | Scope |
| :--- | :--- | :--- | :--- |
| 1 (Lowest) | **Managed** | `/etc/claude-code/CLAUDE.md` | Enterprise-wide policies pushed via MDM. |
| 2 | **User** | `~/.claude/CLAUDE.md`, `~/.claude/rules/*.md` | Global user preferences across all projects. |
| 3 | **Project** | `CLAUDE.md`, `.claude/rules/*.md` | Team-shared rules committed to Git. |
| 4 (Highest) | **Local** | `CLAUDE.local.md` | Local-only overrides (usually gitignored). |

### Implementation of Hierarchy Traversal

For Project Memory, the system performs an upward traversal from the Current Working Directory (CWD) to the file system root [claudemd.ts:851-857](). It then reverses this list [claudemd.ts:878]() to process files from the root downwards to the CWD, ensuring that the rules closest to the active project directory have the final word.

**Sources:** [claudemd.ts:1-26](), [claudemd.ts:790-1075](), [claudemd.ts:851-857]()

---

## 19.2 Instruction Injection Data Flow

The following diagram illustrates how natural language instructions from various `CLAUDE.md` files are processed and injected into the system prompt.

### Data Flow: From Files to System Prompt

```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        F1["/etc/.../CLAUDE.md (Managed)"]
        F2["~/.claude/CLAUDE.md (User)"]
        F3["./CLAUDE.md (Project)"]
        F4["./CLAUDE.local.md (Local)"]
    end

    subgraph "Code Entity Space (claudemd.ts)"
        GMF["getMemoryFiles()"]
        PMF["processMemoryFile()"]
        PMP["parseFrontmatterPaths()"]
        MIP["MEMORY_INSTRUCTION_PROMPT"]
    end

    F1 & F2 & F3 & F4 --> GMF
    GMF --> PMF
    PMF -->|"Recursive @include"| PMF
    PMF --> PMP
    PMP -->|"Filtered by Glob"| FinalList["MemoryFile[]"]
    
    FinalList --> Join["Array.join('\n\n')"]
    MIP -->|"Prefix"| Join
    Join -->|"Injected into"| SysPrompt["System Prompt"]
```

**Sources:** [claudemd.ts:11-14](), [claudemd.ts:254-279](), [claudemd.ts:618-685](), [claudemd.ts:790-1075]()

---

## 19.3 The `@include` Mechanism

`CLAUDE.md` supports a modular instruction architecture via the `@include` syntax. This allows users to split complex rules into multiple files.

### Syntax and Extraction
The extraction is performed by `extractIncludePathsFromTokens` [claudemd.ts:451-535](). Crucially, it uses a `marked` lexer to ensure that `@` symbols inside code blocks or HTML comments are ignored [claudemd.ts:496-514]().

### Security and Safety
1.  **Circular Reference Protection**: Uses a `processedPaths` Set to track normalized paths [claudemd.ts:629-630]().
2.  **Depth Limit**: Enforces `MAX_INCLUDE_DEPTH = 5` [claudemd.ts:537]().
3.  **External File Safety**: Files outside the project directory are blocked unless explicitly approved or originating from User Memory [claudemd.ts:667-669]().
4.  **Symbolic Links**: Resolved via `safeResolvePath` [claudemd.ts:640-643]() to prevent bypasses.

**Sources:** [claudemd.ts:451-535](), [claudemd.ts:537](), [claudemd.ts:618-685]()

---

## 19.4 Scope Limitation via Frontmatter

Rules in `.claude/rules/*.md` can be restricted to specific file paths using YAML frontmatter. This prevents the model from being overwhelmed by irrelevant instructions.

### Path Filtering Logic
The `parseFrontmatterPaths` function [claudemd.ts:254-279]() extracts a `paths` array. The system uses the `ignore` library to match these patterns against the files the model is currently interacting with.

```typescript
// Example Frontmatter in .claude/rules/typescript.md
---
paths: 
  - "src/**/*.ts"
  - "tests/**/*.test.ts"
---
# TypeScript Rules
...
```

The `splitPathInFrontmatter` helper [frontmatterParser.ts:189-232]() supports:
*   Comma-separated strings or YAML lists.
*   Glob patterns (e.g., `**/*.js`).
*   Brace expansion via `expandBraces` [frontmatterParser.ts:240-266](), converting `{a,b}.js` into `["a.js", "b.js"]`.

**Sources:** [claudemd.ts:254-279](), [frontmatterParser.ts:189-232](), [frontmatterParser.ts:240-266]()

---

## 19.5 System Prompt Injection

The final instructions are prepended with a strong override directive to ensure the model prioritizes them over its internal training or other system prompt sections.

### The Override Directive
The constant `MEMORY_INSTRUCTION_PROMPT` [claudemd.ts:11-14]() is used as the header:
> "Codebase and user instructions are shown below... IMPORTANT: These instructions OVERRIDE any default behavior and you MUST follow them exactly as written."

### Final Prompt Assembly

```mermaid
classDiagram
    class MemoryFile {
        +string content
        +string path
        +string type
        +string[]? paths
    }

    class ClaudemdProcessor {
        +getMemoryFiles()
        +processMemoryFile()
        +renderInstructions()
    }

    class SystemPrompt {
        +MEMORY_INSTRUCTION_PROMPT
        +DYNAMIC_BOUNDARY
    }

    ClaudemdProcessor --> MemoryFile : generates
    MemoryFile --> SystemPrompt : formatted as text
```

**Sources:** [claudemd.ts:11-14](), [claudemd.ts:122-132]() (MemoryFile definition), [claudemd.ts:790-1075]()

---

# Page: Part VI — Advanced Subsystems

# Part VI — Advanced Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part6/ch20.md](book/src/part6/ch20.md)
- [book/src/part6/ch21.md](book/src/part6/ch21.md)
- [book/src/part6/ch22.md](book/src/part6/ch22.md)
- [book/src/part6/ch23.md](book/src/part6/ch23.md)

</details>



This section explores the high-level orchestration and optimization layers that transform Claude Code from a simple chatbot into a production-grade AI engineering agent. It covers how the system manages multiple agents, modulates its reasoning depth, extends its capabilities via a structured skills system, and prepares for future capabilities through an extensive feature-flag pipeline.

## Chapter 20 — Agent Clusters and Multi-Agent Orchestration

Claude Code overcomes the context limitations and serial execution of a single agent by employing three distinct multi-agent modes: **Subagent**, **Fork**, and **Coordinator**. These modes are unified under the `AgentTool` interface but differ fundamentally in how they handle context and lifecycle.

*   **Subagent Mode**: Starts a fresh conversation for independent tasks like research or verification.
*   **Fork Mode**: Inherits the parent's full conversation context and system prompt, utilizing a specific message structure to maximize **Prompt Cache** hits across parallel workers [book/src/part6/ch20.md:110-140]().
*   **Coordinator Mode**: Reconfigures the main agent as a non-coding manager that delegates research, implementation, and verification to specialized workers [book/src/part6/ch20.md:170-185]().
*   **Context Isolation**: Uses `AsyncLocalStorage` in `utils/agentContext.ts` to ensure that concurrent background agents do not bleed state into one another [book/src/part6/ch20.md:42-54]().

For details, see [Chapter 20 — Agent Clusters and Multi-Agent Orchestration](#7.1).

**Sources:** [book/src/part6/ch20.md:7-62](), [book/src/part6/ch20.md:110-185]()

## Chapter 21 — Effort, Fast Mode, and Thinking

To balance token cost, latency, and reasoning quality, Claude Code implements a tiered control system for model "thinking."

*   **Effort Levels**: Maps `low`, `medium`, `high`, and `max` levels to API parameters. A three-tier priority chain (Env Var > AppState > Model Default) determines the final value [book/src/part6/ch21.md:41-57]().
*   **Fast Mode (Penguin Mode)**: An optimization where Sonnet-class requests are routed to Opus 4.6 to act as an "accelerator" for specific high-complexity tasks [book/src/part6/ch21.md:133-140]().
*   **Interleaved Thinking**: Manages `MAX_THINKING_TOKENS` and handles the model's internal chain-of-thought blocks.
*   **Cooldown State Machine**: Implements a `FastModeRuntimeState` that automatically transitions to a `cooldown` status if the API returns rate limits or overloads [book/src/part6/ch21.md:173-206]().

For details, see [Chapter 21 — Effort, Fast Mode, and Thinking](#7.2).

**Sources:** [book/src/part6/ch21.md:13-57](), [book/src/part6/ch21.md:173-233]()

## Chapter 22 — Skills System: From Built-In to User-Defined

Skills are "callable prompt templates" that encode engineering best practices into reusable Markdown files.

*   **Bundled Skills**: Built-in capabilities like `/batch` (parallel refactoring) and `/simplify` (code quality review) defined via `BundledSkillDefinition` [book/src/part6/ch22.md:23-43]().
*   **Execution Contexts**: Skills can run `inline` (in the current thread) or `fork` (in a separate background agent) [book/src/part6/ch22.md:52-52]().
*   **Registration**: Uses `registerBundledSkill()` with a "memoized Promise" pattern to safely extract reference files to disk without race conditions [book/src/part6/ch22.md:61-91]().
*   **Discovery**: `loadSkillsDir.ts` scans four layers of directories (Managed, User, Project, and Additional) to merge custom user skills into the runtime [book/src/part6/ch22.md:202-215]().

For details, see [Chapter 22 — Skills System: From Built-In to User-Defined](#7.3).

**Sources:** [book/src/part6/ch22.md:23-91](), [book/src/part6/ch22.md:202-215]()

## Chapter 23 — The Unreleased Feature Pipeline: 89 Feature Flags

The codebase contains 89 feature flags that gate unreleased or experimental capabilities. These flags are processed at build-time using Bun's dead code elimination (DCE).

*   **KAIROS**: The most integrated unreleased system (154 references), focused on background autonomous agents and "tick" wakeup mechanisms [book/src/part6/ch23.md:88-88]().
*   **Remote Control**: Flags like `BRIDGE_MODE` and `CCR_AUTO_CONNECT` enable remote execution and distributed agent control [book/src/part6/ch23.md:111-115]().
*   **Context Optimization**: Includes `CACHED_MICROCOMPACT` and `TRANSCRIPT_CLASSIFIER` for surgical context pruning [book/src/part6/ch23.md:132-142]().
*   **Memory/Knowledge**: `TEAMMEM` (51 references) points toward a synchronized team-wide memory layer [book/src/part6/ch23.md:152-152]().

For details, see [Chapter 23 — The Unreleased Feature Pipeline: 89 Feature Flags](#7.4).

**Sources:** [book/src/part6/ch23.md:17-45](), [book/src/part6/ch23.md:84-160]()

## Subsystem Architecture Diagrams

### Agent Orchestration Flow
This diagram maps the logical agent modes to their implementation files and data structures.

```mermaid
graph TD
    "User_Input" --> "AgentTool[tools/AgentTool/AgentTool.tsx]"
    "AgentTool[tools/AgentTool/AgentTool.tsx]" --> "isForkSubagentEnabled()"
    
    subgraph "Execution_Modes"
        "isForkSubagentEnabled()" -- "True" --> "FORK_AGENT[tools/AgentTool/forkSubagent.ts]"
        "isForkSubagentEnabled()" -- "False" --> "GENERAL_PURPOSE_AGENT[builtInAgents.ts]"
        "isCoordinatorMode()" -- "True" --> "CoordinatorMode[coordinator/coordinatorMode.ts]"
    end

    "FORK_AGENT[tools/AgentTool/forkSubagent.ts]" --> "buildForkedMessages()"
    "GENERAL_PURPOSE_AGENT[builtInAgents.ts]" --> "runWithAgentContext[utils/agentContext.ts]"
    "CoordinatorMode[coordinator/coordinatorMode.ts]" --> "Agent_Delegation_Loop"

    subgraph "Context_Space"
        "runWithAgentContext[utils/agentContext.ts]" --> "AsyncLocalStorage"
        "AsyncLocalStorage" --> "SubagentContext"
        "AsyncLocalStorage" --> "TeammateAgentContext"
    end
```
**Sources:** [book/src/part6/ch20.md:42-49](), [book/src/part6/ch20.md:100-123](), [book/src/part6/ch20.md:162-167]()

### Effort and Fast Mode Resolution
This diagram bridges the natural language "Effort" concept to the internal resolution logic and model selection.

```mermaid
graph LR
    "User_Request" --> "resolveAppliedEffort[utils/effort.ts]"
    
    subgraph "Effort_Resolution"
        "resolveAppliedEffort[utils/effort.ts]" --> "getEffortEnvOverride()"
        "getEffortEnvOverride()" --> "AppState.effortValue"
        "AppState.effortValue" --> "getDefaultEffortForModel()"
    end

    "resolveAppliedEffort[utils/effort.ts]" --> "Final_Effort_Level"
    
    subgraph "Model_Selection"
        "Final_Effort_Level" --> "isFastModeEnabled[utils/fastMode.ts]"
        "isFastModeEnabled[utils/fastMode.ts]" -- "True" --> "getFastModeModel()"
        "getFastModeModel()" --> "Opus_4.6"
        "isFastModeEnabled[utils/fastMode.ts]" -- "Cooldown" --> "triggerFastModeCooldown()"
    end
```
**Sources:** [book/src/part6/ch21.md:42-56](), [book/src/part6/ch21.md:143-167](), [book/src/part6/ch21.md:214-224]()

---

# Page: Chapter 20 — Agent Clusters and Multi-Agent Orchestration

# Chapter 20 — Agent Clusters and Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part6/ch20.md](book-en/src/part6/ch20.md)
- [book/src/part6/ch20.md](book/src/part6/ch20.md)

</details>



This chapter explores how Claude Code evolves from a single-loop assistant into a distributed system of specialized agents. As tasks scale in complexity, a single agent's context window and sequential execution become bottlenecks. Claude Code addresses this through three distinct orchestration modes—**Subagent**, **Fork**, and **Coordinator**—all unified under a dynamic tool interface.

## 20.1 AgentTool: The Universal Dispatcher

The `AgentTool` serves as the primary entry point for spawning new agent instances. It is defined in `tools/AgentTool/AgentTool.tsx` with the name `'Agent'` and an alias `'Task'` for backward compatibility.

### Dynamic Input Schema
The schema for `AgentTool` is not static; it adapts based on active feature flags and the current execution context. This ensures the model only sees parameters it is permitted to use.

| Field | Type | Description | Condition |
| :--- | :--- | :--- | :--- |
| `description` | `string` | 3-5 word task summary | Always |
| `prompt` | `string` | The instruction for the agent | Always |
| `subagent_type` | `string` | Type of agent to spawn | Always |
| `run_in_background` | `boolean` | Whether to run asynchronously | Omitted if Fork mode is active |
| `name` / `team_name` | `string` | Swarm identification | If `TEAMMEM` feature is enabled |

The `baseInputSchema` uses `lazySchema` to wrap a Zod object, allowing for this runtime composition [tools/AgentTool/AgentTool.tsx:82-88](). When Fork mode is enabled, `run_in_background` is removed via `.omit()` because forked agents are automatically backgrounded [tools/AgentTool/AgentTool.tsx:122-124]().

### Context Isolation with AsyncLocalStorage
When multiple agents run concurrently (e.g., a user backgrounds one task and starts another), Claude Code uses `AsyncLocalStorage` to prevent state leakage between execution chains.

```typescript
// utils/agentContext.ts:93
const agentContextStorage = new AsyncLocalStorage<AgentContext>()

// utils/agentContext.ts:108-109
export function runWithAgentContext<T>(context: AgentContext, fn: () => T): T {
  return agentContextStorage.run(context, fn)
}
```

This mechanism isolates `AgentContext`, which tracks the `agentId`, `invokingRequestId`, and specialized metadata for either `SubagentContext` or `TeammateAgentContext` [utils/agentContext.ts:55-83](). This ensures that events emitted by Agent A are not incorrectly attributed to Agent B's session [utils/agentContext.ts:17-21]().

Sources: [tools/AgentTool/AgentTool.tsx:82-124](), [utils/agentContext.ts:17-109]()

---

## 20.2 The Three Multi-Agent Modes

Claude Code implements three architectural patterns for multi-agent work, varying in how they handle context and hierarchy.

### Mode 1: Standard Subagent (Fresh Start)
The most basic mode. It creates a completely new conversation with its own history. The subagent is "blind" to the parent's history except for what is explicitly provided in the `prompt`.

*   **Registry**: Definitions are stored in `builtInAgents.ts`, including `general-purpose`, `verification` (read-only), and `claude-code-guide` [book/src/part6/ch20.md:82-90]().
*   **Routing**: If no `subagent_type` is provided and Fork mode is off, it defaults to `general-purpose` [tools/AgentTool/AgentTool.tsx:322-356]().

### Mode 2: Fork Mode (Context Inheritance)
Fork mode is an experimental feature gated by `feature('FORK_SUBAGENT')` [tools/AgentTool/forkSubagent.ts:101](). Unlike standard subagents, a Forked agent inherits the **entire** conversation history and system prompt of the parent.

*   **Cache Optimization**: To maximize Anthropic Prompt Caching, `buildForkedMessages` constructs a history where all tool results are replaced with a placeholder: `'Fork started — processing in background'` [tools/AgentTool/forkSubagent.ts:142-150](). This ensures the prefix is byte-identical across multiple parallel forks.
*   **Recursion Guard**: Forked agents are prohibited from forking further. This is enforced by checking the `querySource` or scanning for a `<fork-boilerplate>` tag in the message history [tools/AgentTool/AgentTool.tsx:332-334]().

### Mode 3: Coordinator Mode (Delegation Pattern)
Activated via `CLAUDE_CODE_COORDINATOR_MODE`, this mode transforms the main agent into a manager that does not perform coding tasks directly [coordinator/coordinatorMode.ts:36-41]().

*   **Toolbox**: The coordinator uses a restricted set: `Agent` (to spawn workers), `SendMessage` (to update workers), and `TaskStop`.
*   **Workflow**: It follows a strict "Research -> Synthesis -> Implementation -> Verification" pipeline [book/src/part6/ch20.md:172-180]().
*   **Philosophy**: The system prompt explicitly forbids "delegating understanding." The coordinator must read worker outputs and write the final implementation spec itself [book/src/part6/ch20.md:181-184]().

### Multi-Agent Data Flow and Entity Mapping

The following diagram maps the relationship between the user's intent, the orchestration logic, and the underlying code entities.

**Diagram: Multi-Agent Orchestration Flow**
```mermaid
graph TD
    User["User Input"] --> MainLoop["queryLoop (query.ts)"]
    MainLoop --> ToolPicker["AgentTool (AgentTool.tsx)"]
    
    subgraph "Orchestration Logic"
        ToolPicker -->|Check Mode| ModeSelect{Mode?}
        ModeSelect -->|Standard| Subagent["spawnSubagent (AgentTool.tsx)"]
        ModeSelect -->|FORK_SUBAGENT| Fork["forkSubagent (forkSubagent.ts)"]
        ModeSelect -->|COORDINATOR_MODE| Coord["Coordinator (coordinatorMode.ts)"]
    end

    subgraph "Context Management"
        Subagent --> NewCtx["Fresh Context"]
        Fork --> InheritCtx["buildForkedMessages (Inherited)"]
        Coord --> ManagerCtx["Manager Prompt (coordinatorMode.ts)"]
    end

    NewCtx -.-> ALC["AsyncLocalStorage (agentContext.ts)"]
    InheritCtx -.-> ALC
    ManagerCtx -.-> ALC

    ALC --> API["Claude API Request"]
```
Sources: [tools/AgentTool/AgentTool.tsx:322-356](), [tools/AgentTool/forkSubagent.ts:101-150](), [coordinator/coordinatorMode.ts:36-111](), [utils/agentContext.ts:93-109]()

---

## 20.3 Agent Swarms and Teammates

Claude Code supports a "swarm" system where agents can be assigned specific identities within a team. This is managed via `teammatePromptAddendum.ts`.

### Teammate Prompt Injection
When an agent is part of a team, its system prompt is augmented with identity information:
*   **Identity**: "Your name is [Name]. You are a member of team [TeamName]."
*   **Role**: Defines if the agent is a leader or a worker.
*   **Constraints**: If `planModeRequired` is true, the agent is forced into a planning-first behavior [book/src/part6/ch20.md:55-60]().

### Verification Agents
A specialized sub-type of agent is the **Verification Agent**. It is defined with a `verification` type and is explicitly stripped of "editing" tools (like `FileEditTool` or `BashTool` with write permissions) [book/src/part6/ch20.md:87](). Its sole purpose is to run tests and provide an objective critique of the primary agent's work.

**Diagram: Entity Association - Natural Language to Code**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        T1["'Work as a team'"]
        T2["'Verify this change'"]
        T3["'Run in background'"]
    end

    subgraph "Code Entity Space"
        E1["teammatePromptAddendum.ts"]
        E2["builtInAgents.ts (verification)"]
        E3["AgentTool.tsx (run_in_background)"]
        E4["AsyncLocalStorage (Isolation)"]
    end

    T1 --> E1
    T2 --> E2
    T3 --> E3
    E3 --> E4
```
Sources: [book/src/part6/ch20.md:55-87](), [utils/agentContext.ts:17-53]()

---

## 20.4 Summary of Agent Modes

| Feature | Standard Subagent | Fork Mode | Coordinator Mode |
| :--- | :--- | :--- | :--- |
| **Context** | New conversation | Inherited from parent | Managerial summary |
| **Prompt Cache** | No sharing | High sharing (byte-identical) | Minimal sharing |
| **Recursion** | Allowed | Forbidden | Forbidden |
| **Primary File** | `AgentTool.tsx` | `forkSubagent.ts` | `coordinatorMode.ts` |
| **Best Use Case** | Independent side-tasks | Parallel exploration of same code | Large-scale project management |

Sources: [tools/AgentTool/AgentTool.tsx:332](), [tools/AgentTool/forkSubagent.ts:60-123](), [coordinator/coordinatorMode.ts:111-368]()

---

# Page: Chapter 21 — Effort, Fast Mode, and Thinking

# Chapter 21 — Effort, Fast Mode, and Thinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part6/ch21.md](book-en/src/part6/ch21.md)
- [book/src/part6/ch21.md](book/src/part6/ch21.md)

</details>



This chapter explores how Claude Code manages the trade-off between reasoning depth and operational costs (latency and token consumption). It details three primary mechanisms: **Effort Levels**, **Fast Mode** (Penguin Mode), and **Interleaved Thinking**. These systems allow the agent to modulate its cognitive intensity based on task complexity, user subscription status, and environmental constraints.

## 21.1 Effort Levels: Controlling Reasoning Depth

Effort is a native parameter of the Claude API that determines how much "thinking time" the model invests before generating a response. Claude Code implements a multi-layered priority chain to resolve the final effort value sent to the model.

### The Four Effort Tiers
The system defines four distinct levels of effort, mapped to specific behavioral expectations:

| Level | Description | Constraints |
| :--- | :--- | :--- |
| `low` | Quick, direct implementation with minimal overhead. | None |
| `medium` | Balanced approach; standard implementation and testing. | None |
| `high` | Comprehensive implementation with extensive testing and docs. | None |
| `max` | Deepest reasoning capability. | Restricted to Opus 4.6 and internal models. |

Sources: `[book/src/part6/ch21.md:18-34]()`

### Effort Resolution Logic
The final effort level is determined by `resolveAppliedEffort`, which follows a strict hierarchy. If a model does not support a requested `max` level, it is automatically downgraded to `high` via `modelSupportsMaxEffort()`.

**Effort Resolution Flow**

```mermaid
graph TD
    subgraph Resolution["resolveAppliedEffort()"]
        ENV["CLAUDE_CODE_EFFORT_LEVEL Environment Variable"] --> B{Set?}
        B -- "'unset'/'auto'" --> UNSET["Do not send effort parameter"]
        B -- "Valid Value" --> G["Use Env Value"]
        B -- "Not Set" --> APP_STATE["AppState.effortValue (/effort or UI)"]
        
        APP_STATE --> E{Set?}
        E -- "Yes" --> G2["Use AppState Value"]
        E -- "No" --> DEF["getDefaultEffortForModel()"]
        
        DEF --> H["Model Default"]
        G --> I{"Value is 'max' & Unsupported?"}
        G2 --> I
        H --> I
        
        I -- "Yes" --> J["Downgrade to 'high'"]
        I -- "No" --> K["Keep Original Value"]
    end
    
    J --> L["Final API Parameter"]
    K --> L
    UNSET --> L
```
Sources: `[book/src/part6/ch21.md:41-78]()`

### Default Values and A/B Testing
The `getDefaultEffortForModel()` function implements nuanced defaults based on user tiers and feature flags. For example, Pro subscribers using Opus 4.6 default to `medium` instead of `high`—a decision controlled by the `tengu_grey_step2` GrowthBook flag.

Internal users (`USER_TYPE === 'ant'`) can also use numeric effort values (0-100), which are mapped to levels but are never persisted to `settings.json` to prevent accidental leakage into production environments.

Sources: `[book/src/part6/ch21.md:85-125]()`

---

## 21.2 Fast Mode (Penguin Mode)

Fast Mode is an optimization where a Sonnet-class model uses Opus 4.6 as an "accelerator." When enabled, specific high-complexity requests are routed to Opus 4.6 to ensure higher quality output.

### Availability and Constraints
The system checks multiple layers before enabling Fast Mode:
1. **Global Toggle**: `CLAUDE_CODE_DISABLE_FAST_MODE` environment variable.
2. **Remote Killswitch**: Statsig flag `tengu_penguins_off`.
3. **Provider Support**: Only available for first-party Anthropic API (not Bedrock/Vertex).
4. **Subscription**: Checked via `orgStatus` returned by the API.

Sources: `[book/src/part6/ch21.md:142-155]()`

### Fast Mode State Machine
Fast Mode transitions through an active/cooldown lifecycle to handle API rate limits or service overloads.

```mermaid
stateDiagram-v2
    [*] --> Active
    Active --> Cooldown : triggerFastModeCooldown()
    note right of Cooldown: Triggered by 429 (Rate Limit) or Overload
    
    Cooldown --> Active : Date.now() >= resetAt
    note left of Active: Checked lazily via getFastModeRuntimeState()
    
    Active --> Disabled : handleFastModeRejectedByAPI()
    Cooldown --> Disabled : orgStatus == 'disabled'
    note bottom of Disabled: Permanent for session (e.g., out of credits)
```
Sources: `[book/src/part6/ch21.md:176-206]()`

---

## 21.3 Thinking: Interleaved Chain-of-Thought

"Thinking" refers to the model's ability to generate hidden reasoning tokens before producing the final tool call or response. Claude Code manages this through `MAX_THINKING_TOKENS` and interleaved blocks.

### Token Allocation
The system manages a `thinking` configuration object within the API request. The `budget_tokens` are allocated based on the effort level and the specific model's capabilities.

**Key Parameters:**
- **`MAX_THINKING_TOKENS`**: Typically capped at 16,000 or 32,000 tokens depending on the model.
- **Interleaved Output**: The model outputs `<thinking>` blocks which are captured and rendered in the UI but not treated as final content for tool execution.

### Data Flow for Thinking Blocks
When the model responds, the `queryLoop` in `query.ts` processes the stream. Thinking tokens are separated from content tokens to maintain a clean interaction history.

```mermaid
sequenceDiagram
    participant API as Anthropic API
    participant Loop as queryLoop (query.ts)
    participant UI as REPL/Terminal UI
    participant Tools as ToolExecutor

    API->>Loop: Stream Response (Thinking + Content)
    Loop->>Loop: Detect <thinking> tags
    Loop->>UI: Render Thinking (Collapsible/Dimmed)
    
    alt Tool Call Detected
        Loop->>Tools: Execute Tool (Excluding Thinking Context)
        Tools-->>Loop: Tool Result
    else Final Response
        Loop->>UI: Render Final Answer
    end
```
Sources: `[book/src/part6/ch21.md:208-223]()`, `[book/src/part3/ch3.md:15-30]()`

## 21.4 Implementation Summary

The interplay between these three systems is orchestrated in the `claude.ts` client wrapper.

| Feature | Primary Control | Implementation File |
| :--- | :--- | :--- |
| **Effort** | `effortValue` | `utils/effort.ts` |
| **Fast Mode** | `runtimeState` | `utils/fastMode.ts` |
| **Thinking** | `thinking` config | `claude.ts` |

The `toPersistableEffort()` function ensures that `max` effort is never saved to the disk-based configuration (`settings.json`). This prevents users from accidentally leaving the agent in a high-cost state across different sessions.

Sources: `[book/src/part6/ch21.md:128-130]()`, `[book/src/part6/ch21.md:161-167]()`

---

# Page: Chapter 22 — Skills System: From Built-In to User-Defined

# Chapter 22 — Skills System: From Built-In to User-Defined

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part6/ch22.md](book-en/src/part6/ch22.md)
- [book/src/part6/ch22.md](book/src/part6/ch22.md)

</details>



The Skills System in Claude Code represents an extension layer that bridges the gap between static tool definitions and complex, multi-step workflows. Rather than imperative code, a "Skill" is essentially a **callable prompt template**—structured knowledge encoded in Markdown that instructs the LLM on how to orchestrate tools to achieve a specific high-level goal.

## 1. The Core Abstraction: BundledSkillDefinition

Every skill is represented internally as a `Command` object. Built-in skills are defined using the `BundledSkillDefinition` type and registered via the `registerBundledSkill` function.

### Skill Schema and Dimensions
The `BundledSkillDefinition` interface defines how a skill integrates with the agent loop, permission system, and context window.

| Field | Purpose | Typical Values |
| :--- | :--- | :--- |
| `name` | The invocation name (e.g., `/batch`). | `"batch"`, `"simplify"`, `"verify"` |
| `whenToUse` | Instructions for the model on when to trigger this skill autonomously. | Included in system prompts. |
| `allowedTools` | Tools automatically authorized during the skill's execution. | `['Read', 'Grep', 'Glob']` |
| `context` | Execution scope: `inline` (main thread) or `fork` (sub-agent). | `'fork'`, `'inline'` |
| `disableModelInvocation` | If true, only the user can trigger the skill via `/command`. | `true` (for high-risk skills like `batch`) |
| `files` | Reference scripts or templates extracted to disk upon first use. | Verification scripts for the `verify` skill. |
| `getPromptForCommand` | **Core Logic**: Generates the `ContentBlockParam[]` to be injected. | Async function returning prompt blocks. |

Sources: [book/src/part6/ch22.md:23-56](), [skills/bundledSkills.ts:15-41]()

### Registration and Memoized Extraction
The `registerBundledSkill` function converts these definitions into `Command` objects. A key feature is the handling of bundled files:

```typescript
// Simplified logic from skills/bundledSkills.ts
if (files && Object.keys(files).length > 0) {
  let extractionPromise: Promise<string | null> | undefined;
  const inner = definition.getPromptForCommand;
  getPromptForCommand = async (args, ctx) => {
    // Memoization pattern to prevent race conditions during concurrent extraction
    extractionPromise ??= extractBundledSkillFiles(definition.name, files);
    const extractedDir = await extractionPromise;
    const blocks = await inner(args, ctx);
    return prependBaseDir(blocks, extractedDir);
  }
}
```

Sources: [book/src/part6/ch22.md:61-91](), [skills/bundledSkills.ts:53-100]()

## 2. Invocation Syntax and Execution Contexts

Skills are invoked using the `/command` syntax in the REPL. Depending on the `context` field in the definition, they execute in one of two modes:

1.  **Inline Context**: The skill prompt is injected directly into the current conversation history. This is used for configuration updates or simple diagnostic tasks (e.g., `update-config`, `debug`).
2.  **Fork Context**: The skill triggers a sub-agent (often via `AgentTool`) with its own isolated history. This is used for complex, multi-step workflows like `batch` or `simplify` to prevent cluttering the main conversation and to allow parallel execution.

### The /batch Skill Workflow
The `batch` skill ([skills/bundled/batch.ts]()) demonstrates the power of the fork context:
*   **Phase 1 (Research)**: Launches a sub-agent in `Plan Mode` to analyze the codebase.
*   **Phase 2 (Execution)**: Spawns 5-30 parallel `worktree` agents to perform independent units of work.
*   **Phase 3 (Reporting)**: Summarizes results and provides PR links.

Sources: [book/src/part6/ch22.md:141-153](), [skills/bundled/batch.ts:9-10]()

## 3. Skill Discovery and Loading (loadSkillsDir.ts)

User-defined skills are loaded from the filesystem. The system looks for directories containing a `SKILL.md` file with YAML frontmatter.

### Four-Layer Loading Priority
The `getSkillDirCommands` function in `loadSkillsDir.ts` aggregates skills from multiple sources in descending order of priority:

1.  **Managed Skills**: Enterprise/Policy-managed skills (`!CLAUDE_CODE_DISABLE_POLICY_SKILLS`).
2.  **User Global Skills**: Located in `~/.claude/skills/`.
3.  **Project Skills**: Located in the local `.claude/skills/` directory.
4.  **Additional Directories**: Added via the `--add-dir` CLI flag.

### Natural Language to Code Entity Bridge: Skill Loading
The following diagram illustrates how natural language intent in a `SKILL.md` file is transformed into executable code entities.

**Skill Definition Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (SKILL.md)"
        A["YAML Frontmatter"] -->|defines| B["description/when_to_use"]
        A -->|defines| C["allowed-tools"]
        D["Markdown Body"] -->|contains| E["Instructional Prompt"]
    end

    subgraph "Code Entity Space (TypeScript)"
        F["loadSkillsFromSkillsDir()"] -->|parses| G["SkillMetadata"]
        G -->|maps to| H["Command Object"]
        H -->|type| I["'prompt'"]
        H -->|handler| J["getPromptForCommand()"]
        J -->|returns| K["ContentBlockParam[]"]
    end

    B -.->|Injected into| J
    E -.->|Becomes| K
    C -.->|Configures| H
```
Sources: [book/src/part6/ch22.md:167-215](), [skills/loadSkillsDir.ts:638-713]()

## 4. Resource Management: Budgets and Compaction

Skills are treated as high-priority context but are still subject to the system's token budgeting constraints.

### SKILL_BUDGET_CONTEXT_PERCENT
To prevent a single skill from consuming the entire context window, the system enforces a limit (typically 1% of the total context) for skill-related prompts. This ensures that the model maintains enough "room" for the actual codebase context and user instructions.

### Re-injection After Compaction
When the context window hits the auto-compaction threshold (defined in `autoCompact.ts`), the conversation history is summarized. However, active skill instructions are **re-injected** into the post-compaction context.

1.  **Compaction**: Summarizes `history` into a `summary` block.
2.  **Restoration**: The `POST_COMPACT_MAX_FILES_TO_RESTORE` logic restores critical files.
3.  **Skill Re-injection**: The system allocates up to 25,000 tokens specifically for skill prompts to ensure the agent doesn't "forget" its current high-level objective after a context reset.

**Context Lifecycle with Skills**
```mermaid
graph LR
    subgraph "Pre-Compaction"
        H["History (180K)"]
        S["Skill Prompt (5K)"]
    end

    subgraph "Compaction Process"
        C["autoCompact.ts"]
    end

    subgraph "Post-Compaction"
        Sum["Summary Block"]
        Res["Restored Files"]
        Rej["Re-injected Skill Prompt"]
    end

    H --> C
    S --> C
    C --> Sum
    C --> Res
    S -->|Bypasses Summary| Rej
```
Sources: [book/src/part6/ch22.md:10-12](), [Chapter 10 — File State Preservation After Compaction](), [autoCompact.ts]()

## 5. MCP Bridge: mcpSkillBuilders

The `mcpSkillBuilders` (Model Context Protocol) bridge allows Claude Code to dynamically generate skills based on external MCP server capabilities. This enables the Skills System to extend beyond the local filesystem, integrating with remote APIs and services by treating their documentation and tool schemas as skill inputs.

Sources: [book/src/part6/ch22.md:131-133](), [Chapter 22 Summary]()

---

# Page: Chapter 23 — The Unreleased Feature Pipeline: 89 Feature Flags

# Chapter 23 — The Unreleased Feature Pipeline: 89 Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part6/ch23.md](book-en/src/part6/ch23.md)
- [book/src/appendix/d-feature-flags.md](book/src/appendix/d-feature-flags.md)
- [book/src/part6/ch23.md](book/src/part6/ch23.md)

</details>



This page details the extensive feature flag infrastructure within Claude Code v2.1.88. While the public release focuses on terminal-based AI coding assistance, the source code reveals 89 distinct feature flags that gate advanced capabilities ranging from autonomous background agents to remote execution protocols.

## 23.1 Feature Flag Mechanism and Build-Time DCE

Claude Code utilizes Bun's `feature()` function from the `bun:bundle` module to manage its feature pipeline [book/src/part6/ch23.md:17-20](). This implementation relies on **Compile-Time Dead Code Elimination (DCE)**.

### Implementation Pattern
When the code is built, the `feature('FLAG_NAME')` call is replaced with a boolean literal (`true` or `false`) based on the build configuration [book/src/part6/ch23.md:28-28](). If a flag evaluates to `false`, the entire code block—including its internal logic and dependencies—is removed by the transpiler's tree-shaking process [book/src/part6/ch23.md:28-28]().

To facilitate this removal, gated features often use `require()` instead of top-level `import` statements, as `require()` can be nested within conditional blocks and subsequently eliminated [book/src/part6/ch23.md:28-28]().

### Maturity Heuristics
The maturity and integration depth of a feature can be inferred by its reference count across the codebase:
*   **High Integration (100+ references):** Deeply woven into core subsystems (e.g., `KAIROS`, `TRANSCRIPT_CLASSIFIER`) [book/src/part6/ch23.md:36-36]().
*   **Functional (30-99 references):** Complete features integrated across multiple modules (e.g., `TEAMMEM`, `VOICE_MODE`) [book/src/part6/ch23.md:37-37]().
*   **Experimental (1-9 references):** Prototypes, A/B tests, or narrow utility switches (e.g., `ULTRATHINK`, `WEB_BROWSER_TOOL`) [book/src/part6/ch23.md:39-40]().

---

## 23.2 Domain Mapping: The 89 Flags

The flags are categorized into six primary domains, representing the strategic roadmap of the platform.

### Feature Domain Distribution
The following diagram maps the high-level domains to specific high-impact code entities identified in the flags.

**Diagram: Feature Flag Domain to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Autonomous Agents"]
        B["Remote Execution"]
        C["Context & Performance"]
        D["Knowledge & Memory"]
    end

    subgraph "Code Entity Space"
        KAIROS["kairosGate / assistantMode"]
        BRIDGE["BRIDGE_MODE / CCR_Protocol"]
        CLASS["TRANSCRIPT_CLASSIFIER / BASH_CLASSIFIER"]
        MEM["TEAMMEM / EXTRACT_MEMORIES"]
    end

    A --- KAIROS
    B --- BRIDGE
    C --- CLASS
    D --- MEM
    
    KAIROS -.-> |"84-154 refs"| CoreSubsystems["Core Subsystems"]
    BRIDGE -.-> |"14-28 refs"| RemoteProtocols["Remote Protocols"]
    CLASS -.-> |"69-107 refs"| OptimizationLogic["Optimization Logic"]
    MEM -.-> |"44-51 refs"| SyncServices["Sync Services"]
```
*Sources: [book/src/appendix/d-feature-flags.md:120-133](), [book/src/part6/ch23.md:52-82]()*

### 1. Autonomous Agents & Background Operations (19 Flags)
This domain focuses on "Kairos," an internal codename for a background assistant capable of proactive action.

| Flag | References | Description |
| :--- | :--- | :--- |
| `KAIROS` | 84 - 154 | Core assistant mode: background agent, tick-based wakeup [book/src/appendix/d-feature-flags.md:17](). |
| `PROACTIVE` | 21 - 37 | Proactive mode: Terminal focus awareness and autonomous action [book/src/appendix/d-feature-flags.md:24](). |
| `COORDINATOR_MODE` | 32 | Task coordination across multiple agent instances [book/src/appendix/d-feature-flags.md:15](). |
| `AGENT_TRIGGERS` | 11 | Local cron-like scheduling for agent tasks [book/src/appendix/d-feature-flags.md:10](). |

### 2. Remote Control & Distributed Execution (10 Flags)
Infrastructure for executing Claude Code across network boundaries.

| Flag | References | Description |
| :--- | :--- | :--- |
| `BRIDGE_MODE` | 14 - 28 | Core remote control protocol for cross-process/host communication [book/src/appendix/d-feature-flags.md:33](). |
| `UDS_INBOX` | 14 - 17 | Unix Domain Socket inbox for IPC (Inter-Process Communication) [book/src/appendix/d-feature-flags.md:41](). |
| `CCR_AUTO_CONNECT` | 3 | Claude Code Remote (CCR) automatic connection logic [book/src/appendix/d-feature-flags.md:34](). |

### 3. Context & Performance Optimization (16 Flags)
Advanced classifiers and compression strategies to maintain context efficiency.

| Flag | References | Description |
| :--- | :--- | :--- |
| `TRANSCRIPT_CLASSIFIER` | 69 - 107 | Automatic session history classification for "Auto Mode" [book/src/appendix/d-feature-flags.md:103](). |
| `BASH_CLASSIFIER` | 33 - 45 | Intent classification for Bash commands [book/src/appendix/d-feature-flags.md:71](). |
| `CACHED_MICROCOMPACT` | 12 | Surgical context pruning that preserves prompt cache stability [book/src/appendix/d-feature-flags.md:73](). |

### 4. Memory & Knowledge Management (13 Flags)
Persistence layers for shared knowledge and skill discovery.

| Flag | References | Description |
| :--- | :--- | :--- |
| `TEAMMEM` | 44 - 51 | Team Memory: Synchronizing knowledge across team members [book/src/appendix/d-feature-flags.md:101](). |
| `EXPERIMENTAL_SKILL_SEARCH` | 19 - 21 | Remote discovery of agent skills/tools [book/src/appendix/d-feature-flags.md:94](). |
| `EXTRACT_MEMORIES` | 7 | Automated extraction of persistent facts from conversation [book/src/appendix/d-feature-flags.md:95](). |

### 5. Multimedia & Platform Capabilities (17 Flags)
UI enhancements and non-textual input modalities.

| Flag | References | Description |
| :--- | :--- | :--- |
| `VOICE_MODE` | 11 - 46 | Streaming Speech-to-Text integration [book/src/appendix/d-feature-flags.md:63](). |
| `CHICAGO_MCP` | 12 - 16 | Integration with "Computer Use" MCP (Model Context Protocol) [book/src/appendix/d-feature-flags.md:52](). |
| `WEB_BROWSER_TOOL` | 1 - 4 | Bun WebView-based browser integration [book/src/appendix/d-feature-flags.md:64](). |

### 6. Infrastructure & Telemetry (14 Flags)
Low-level system checks and performance tracing.

| Flag | References | Description |
| :--- | :--- | :--- |
| `COMMIT_ATTRIBUTION` | 11 - 12 | Tracking Git commit authorship back to agent actions [book/src/appendix/d-feature-flags.md:109](). |
| `PERFETTO_TRACING` | 1 | Integration with Perfetto for deep performance profiling [book/src/appendix/d-feature-flags.md:113](). |

---

## 23.3 Key Subsystem: KAIROS (Autonomous Agent)

`KAIROS` represents the most significant unreleased subsystem. It transforms Claude Code from a reactive REPL into a proactive background service.

**Diagram: KAIROS Autonomous Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant REPL
    participant KairosGate
    participant AgentLoop
    participant Notification

    User->>REPL: Start Session
    REPL->>KairosGate: checkStatus(feature('KAIROS'))
    Note over KairosGate: If enabled, spawns background process
    KairosGate->>AgentLoop: tickWakeup()
    AgentLoop->>AgentLoop: Process Background Tasks
    AgentLoop-->>KairosGate: Task Update
    KairosGate->>Notification: pushNotification(KAIROS_PUSH_NOTIFICATION)
    Notification-->>User: "Task Complete" (Brief Mode)
```
*Sources: [book/src/part6/ch23.md:202-213](), [book/src/appendix/d-feature-flags.md:17-22]()*

### Key KAIROS Components:
1.  **Tick Wakeup:** Periodically activates the agent to check for updates (e.g., long-running command completion) [book/src/part6/ch23.md:212-212]().
2.  **Brief Mode (`KAIROS_BRIEF`):** Sends concise progress summaries to the user while they are working in other windows [book/src/appendix/d-feature-flags.md:18]().
3.  **Dream Mode (`KAIROS_DREAM`):** An "autoDream" trigger for background memory consolidation and optimization [book/src/appendix/d-feature-flags.md:20]().

---

## 23.4 Distributed Capabilities: BRIDGE_MODE & CCR

The `BRIDGE_MODE` and `CCR` (Claude Code Remote) flags indicate a transition toward a client-server architecture.

*   **BRIDGE_MODE:** Implements a remote control protocol allowing a local CLI to act as a frontend for a remote agent [book/src/appendix/d-feature-flags.md:33]().
*   **CCR (Claude Code Remote):** Includes `CCR_MIRROR` for read-only remote mirrors and `CCR_AUTO_CONNECT` for seamless session resumption across environments [book/src/appendix/d-feature-flags.md:34-35]().
*   **UDS_INBOX:** Uses Unix Domain Sockets to allow different local processes to send instructions to the primary Claude Code daemon [book/src/appendix/d-feature-flags.md:41]().

**Sources:**
- `book/src/part6/ch23.md`
- `book/src/appendix/d-feature-flags.md`

---

# Page: Part VII — Lessons for AI Agent Builders

# Part VII — Lessons for AI Agent Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/part7/ch24.md](book/src/part7/ch24.md)
- [book/src/part7/ch25.md](book/src/part7/ch25.md)
- [book/src/part7/ch26.md](book/src/part7/ch26.md)
- [book/src/part7/ch27.md](book/src/part7/ch27.md)

</details>



This section synthesizes the engineering patterns and architectural philosophies distilled from the deep-dive analysis of Claude Code. By moving beyond "how it works" to "why it was designed this way," these chapters provide a blueprint for building production-grade AI agents. It frames the development of such systems as **Harness Engineering** (驾驭工程)—the discipline of controlling model behavior through structured constraints, context lifecycle management, and data-driven observability rather than traditional imperative logic.

The following diagram illustrates how the core engineering concepts discussed in these chapters map to specific implementation entities within the codebase.

### Bridging Engineering Lessons to Code Entities
| Engineering Concept | Code Entity / Symbol | Role in System |
|:---|:---|:---|
| **Control Plane** | `systemPromptSections.ts` | Governs behavior via modular prompt segments. |
| **Cache Stability** | `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` | Enforces a physical split between static and dynamic content. |
| **Fail-Closed Safety** | `TOOL_DEFAULTS` | Sets conservative defaults (e.g., no concurrency) for all tools. |
| **Context Budgeting** | `toolLimits.ts` | Defines hard character/token limits for tool outputs. |
| **Observability** | `promptCacheBreakDetection.ts` | Tracks ~20 fields to diagnose cache misses. |
| **Sticky State** | `afkModeHeaderLatched` | Prevents state oscillation to protect the prompt cache. |

```mermaid
graph TD
    subgraph "Natural Language Space (Behavioral Constraints)"
        A["System Prompt Sections"]
        B["Tool Descriptions"]
        C["Git Safety Protocol"]
    end

    subgraph "Code Entity Space (Implementation)"
        D["[restored-src/src/constants/systemPromptSections.ts]"]
        E["[restored-src/src/Tool.ts:748-761]"]
        F["[restored-src/src/services/api/promptCacheBreakDetection.ts]"]
        G["[restored-src/src/services/compact/autoCompact.ts]"]
    end

    A -->|Managed by| D
    B -->|Defaults in| E
    C -->|Enforced in| E
    D -.->|Observed by| F
    G -.->|Triggers| D
```
Sources: [restored-src/src/constants/systemPromptSections.ts](), [restored-src/src/Tool.ts:748-761](), [restored-src/src/services/api/promptCacheBreakDetection.ts](), [restored-src/src/services/compact/autoCompact.ts]()

---

## [Chapter 24 — Harness Engineering Principles](#8.1)
This chapter identifies the core design philosophy of Claude Code: **Harness Engineering**. It explores six fundamental principles, such as "Prompt-as-Control-Plane," where behavioral constraints are moved from code logic into system prompts, and "Cache-Aware Design," where the stability of the prompt cache is treated as a first-class constraint. It also details the "Latch" pattern used to prevent state oscillation and the "Fail-Closed" model for tool execution.

For details, see [Chapter 24 — Harness Engineering Principles](#8.1).

## [Chapter 25 — Context Management as a Core Capability](#8.2)
Context management is framed here as a systems engineering discipline. This chapter covers the "Budgeting Cascade," where every input source (tools, files, skills) has a defined token limit. It explains the "Snapshot-Compress-Restore" lifecycle used in `autoCompact.ts` and the "Communicate via Truncation" pattern where the agent is explicitly told when information has been offloaded to disk via `toolResultStorage.ts`.

For details, see [Chapter 25 — Context Management as a Core Capability](#8.2).

## [Chapter 26 — Production-Grade AI Coding Patterns](#8.3)
This chapter extracts six reusable patterns for AI coding agents. These include **Read-Before-Edit** (enforcing a file read before allowing modifications), **Graduated Autonomy** (using `denialTracking.ts` to fallback to human input), and **Defensive Git** (prompt-based rules to prevent destructive operations like `force push` or `amend` after hook failures).

For details, see [Chapter 26 — Production-Grade AI Coding Patterns](#8.3).

## [Chapter 27 — Where Claude Code Falls Short](#8.4)
A critical analysis of the current architecture's limitations. It identifies "Cache Fragility" caused by scattered injection points, "Information Loss" during the 9-section compaction process in `compact.ts`, and the limitations of using `grep` over AST-based search. It provides source-code evidence for these shortcomings and suggests architectural improvements.

For details, see [Chapter 27 — Where Claude Code Falls Short](#8.4).

---

### System Integration Map: Engineering Lessons
The following diagram shows how the identified engineering patterns (e.g., Circuit Breakers, Latches, Budgets) interact within the `queryLoop` to maintain system stability.

```mermaid
flowchart LR
    subgraph "Input Processing"
        PB["Prompt Builder"]
        CB["Cache Break Detection"]
    end

    subgraph "Execution Loop [restored-src/src/services/tools/query.ts]"
        QL["queryLoop"]
        AC["autoCompact.ts"]
        TC["Tool Executor"]
    end

    subgraph "Safety & Constraints"
        DT["denialTracking.ts"]
        TL["toolLimits.ts"]
        LAT["Latched Headers"]
    end

    PB -->|Boundary Split| QL
    CB -->|Observability| PB
    QL -->|Trigger| AC
    AC -->|Circuit Breaker| QL
    TC -->|Budget Check| TL
    TC -->|Permission Denial| DT
    QL -->|Sticky State| LAT
```
Sources: [restored-src/src/services/tools/query.ts](), [restored-src/src/services/compact/autoCompact.ts](), [restored-src/src/constants/toolLimits.ts](), [restored-src/src/utils/permissions/denialTracking.ts](), [restored-src/src/services/api/promptCacheBreakDetection.ts]()

---

# Page: Chapter 24 — Harness Engineering Principles

# Chapter 24 — Harness Engineering Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part7/ch24.md](book-en/src/part7/ch24.md)
- [book/src/part7/ch24.md](book/src/part7/ch24.md)

</details>



This chapter synthesizes the core design philosophy of Claude Code, moving beyond individual component implementation to define the engineering principles that govern the entire system. "Harness Engineering" (驾驭工程) refers to the discipline of controlling AI agents through structured prompts, tool constraints, and runtime safety boundaries rather than traditional imperative code. These principles ensure that the agent remains stable, cost-effective, and safe across diverse execution environments.

## 1. Prompt-as-Control-Plane

The fundamental principle of Claude Code is that behavioral constraints should be managed in the "Natural Language Space" (system prompts) rather than the "Code Entity Space" (if/else logic). This allows for rapid iteration of agent behavior without modifying the underlying execution engine.

### Implementation Detail
Claude Code avoids hard-coding logic to prevent "over-engineering" or "speculative abstractions." Instead, it embeds these instructions directly into `systemPromptSections.ts`. For example, the system explicitly instructs the model to avoid premature abstractions through a text block rather than a code-based static analyzer [book/src/part7/ch24.md:19-28]().

| Strategy | Implementation | Benefit |
| :--- | :--- | :--- |
| **Structural Constraints** | TypeScript Code (Permissions, Budgets) | Rigid safety and resource guarantees. |
| **Behavioral Constraints** | System Prompt Sections (Style, Strategy) | Flexible, non-breaking updates to agent "personality." |

**Sources:** [book/src/part7/ch24.md:13-38]().

---

## 2. Cache Stability as a First-Class Constraint

In Harness Engineering, the cost and latency of an agent are directly tied to prompt cache hit rates. Claude Code treats the cache not as a "nice-to-have" optimization, but as a primary architectural constraint.

### The Latch Pattern for Sticky State
To prevent cache invalidation, Claude Code employs a **Latch** pattern. Once a specific state (like a Beta Header) is activated, it remains active for the duration of the session, even if the feature is toggled off. This ensures the request signature remains stable, preventing the re-creation of ~50-70K tokens of cached prefix [book/src/part7/ch24.md:63-70]().

### Data Flow: Cache-Aware Prompt Construction
The following diagram illustrates how the system partitions the prompt to maximize cacheability while maintaining dynamic flexibility.

**Diagram: Cache-Aware Prompt Assembly**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Static Instructions (Global Scope)"]
        B["Project Context (Org Scope)"]
        C["Dynamic Boundary Marker"]
        D["Session/User Data (No Cache)"]
    end

    subgraph "Code Entity Space"
        E["splitSysPromptPrefix()"]
        F["SYSTEM_PROMPT_DYNAMIC_BOUNDARY"]
        G["claude.ts (API Client)"]
    end

    A --> E
    B --> E
    E --> F
    F --> C
    C --> D
    D --> G
    G --> ["Anthropic API (Cache Match)"]
```
**Sources:** [book/src/part7/ch24.md:42-75](), [restored-src/src/constants/prompts.ts:105-115](), [restored-src/src/utils/api.ts:321-435]().

---

## 3. Fail-Closed Defaults and Graduated Autonomy

Safety in Claude Code is achieved through a "fail-closed" philosophy: if a state is ambiguous or a tool is newly defined, the system defaults to the most restrictive permission or execution mode.

### Tool Defaults
The `buildTool()` factory applies `TOOL_DEFAULTS` that assume the worst-case scenario for safety [book/src/part7/ch24.md:82-102]():
*   `isConcurrencySafe` defaults to `false` (Serial execution).
*   `isReadOnly` defaults to `false` (Assume writes occur).
*   `checkPermissions` defaults to the standard permission pipeline.

### The Permission Cascade
The system cycles through permission modes from most restrictive to most autonomous. If the autonomous **YOLO Classifier** (`yoloClassifier.ts`) is denied too many times (tracked via `DENIAL_LIMITS`), the system "fails closed" by reverting to manual user confirmation [book/src/part7/ch24.md:121-125]().

**Sources:** [book/src/part7/ch24.md:78-127](), [restored-src/src/Tool.ts:748-761](), [restored-src/src/services/tools/toolOrchestration.ts:91-116](), [restored-src/src/utils/permissions/denialTracking.ts:12-15]().

---

## 4. Observability via promptCacheBreakDetection

Rather than guessing why cache hits drop, Claude Code implements a dedicated observability service: `promptCacheBreakDetection.ts`. This service provides data-driven insights into "Cache Breaks."

### Key Metrics and Logic
The system tracks approximately 20 fields to identify the exact cause of a cache miss [book/src/part7/ch24.md:162-168]():
1.  **systemHash**: Changes in the core instructions.
2.  **toolsHash**: Changes in the global toolset.
3.  **perToolHashes**: Identifies which specific tool description changed.
    *   *Finding:* 77% of tool-related cache breaks are caused by individual tool description updates (often from dynamic agent/command lists) [book/src/part7/ch24.md:172-178]().

**Sources:** [book/src/part7/ch24.md:158-184](), [restored-src/src/services/api/promptCacheBreakDetection.ts:28-69]().

---

## 5. Feature Gating: USER_TYPE and tengu_*

Claude Code manages the rollout of new "Harness" features using a sophisticated gating model that combines environment variables with remote feature flags.

### Gating Mechanisms
*   **USER_TYPE === 'ant'**: Internal-only "canary" features. Instructions for internal models (e.g., Capybara v8) are gated here before being validated for external release [book/src/part7/ch24.md:135-150]().
*   **tengu_* Flags**: Managed via GrowthBook, these flags allow for percentage-based A/B testing.
*   **Bun.feature()**: Compile-time dead code elimination (DCE) ensures that gated code for unreleased features is not even present in the production binary [book/src/part7/ch24.md:152-154]().

### Mapping Gates to Entities
The following diagram bridges the high-level feature gating to the code structures that implement them.

**Diagram: Feature Gating Architecture**
```mermaid
graph LR
    subgraph "Gating Logic"
        Gate1["USER_TYPE === 'ant'"]
        Gate2["tengu_feature_flags"]
        Gate3["Bun.feature()"]
    end

    subgraph "Code Entities"
        P["systemPromptSections.ts"]
        G["GrowthBook Service"]
        B["Build-time DCE"]
    end

    subgraph "Resulting Harness"
        H1["Internal-only Prompt Blocks"]
        H2["A/B Tested Behaviors"]
        H3["Production-Clean Binary"]
    end

    Gate1 --> P
    Gate2 --> G
    Gate3 --> B
    P --> H1
    G --> H2
    B --> H3
```

**Sources:** [book/src/part7/ch24.md:129-156](), [restored-src/src/constants/prompts.ts:205-213]().

---

# Page: Chapter 25 — Context Management as a Core Capability

# Chapter 25 — Context Management as a Core Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part7/ch25.md](book-en/src/part7/ch25.md)
- [book/src/part7/ch25.md](book/src/part7/ch25.md)

</details>



In the architecture of Claude Code, context management is treated not as a background utility, but as a first-class systems engineering discipline. While the Agent Loop and Tool System provide the "hands" and "brain" of the agent, the context management subsystem determines the agent's operational endurance and information density. With a 200K token window, the system must navigate the trade-off between keeping enough history for coherence and pruning enough noise to maintain model attention and minimize costs.

## 1. The Budgeting Cascade: Multi-Layered Token Limits

Claude Code implements a strict hierarchical budgeting system where every content source has an explicit cap. This prevents "context flooding" where a single tool result or a massive list of plugins consumes the entire window.

### 1.1 Tool Result Budgets
Individual tool outputs are governed by two primary constants in `toolLimits.ts`. These ensure that even if a command (like `grep` or `cat`) returns massive data, it is truncated before hitting the LLM.

*   **Single Result Cap**: `DEFAULT_MAX_RESULT_SIZE_CHARS` is set to 50,000 characters [restored-src/src/constants/toolLimits.ts:13]().
*   **Per-Message Aggregate Cap**: `MAX_TOOL_RESULTS_PER_MESSAGE_CHARS` is set to 200,000 characters [restored-src/src/constants/toolLimits.ts:49](). This protects against parallel tool executions (e.g., 10 concurrent bash commands) that might individually be under the limit but collectively overwhelming.

### 1.2 The 1% Skill Budget
As the number of installed skills grows, the system prompt risks becoming bloated. Claude Code uses a percentage-based budget for the skill listing.

*   **Constraint**: `SKILL_BUDGET_CONTEXT_PERCENT` is set to 0.01 (1%) [restored-src/src/tools/SkillTool/prompt.ts:50]().
*   **Truncation Strategy**: The system calculates a character budget based on the context window size (using a conservative `CHARS_PER_TOKEN = 4` [restored-src/src/tools/SkillTool/prompt.ts:51]()). It then prunes descriptions (to `MAX_LISTING_DESC_CHARS = 250`) and eventually drops lower-priority skills to stay within this 1% slice.

Sources: [restored-src/src/constants/toolLimits.ts:13-49](), [restored-src/src/tools/SkillTool/prompt.ts:20-53]()

---

## 2. The Compression-Restoration Lifecycle

When the context window nears its limit (determined by the `AUTOCOMPACT_BUFFER_TOKENS` threshold in `autoCompact.ts`), the system triggers a "Compaction" event. However, simple truncation causes "amnesia." Claude Code solves this with a selective restoration pattern.

### 2.1 Post-Compact Restoration
After the conversation history is summarized into a concise block, the system selectively re-injects high-value information that was present before the compaction.

| Restoration Category | Limit / Constraint | Source |
| :--- | :--- | :--- |
| **Recent Files** | Up to 5 files (`POST_COMPACT_MAX_FILES_TO_RESTORE`) | [restored-src/src/services/compact/compact.ts:122]() |
| **Per-File Size** | Max 5,000 tokens per file | [book/src/part7/ch25.md:27]() |
| **Skill Re-injection** | Max 5,000 tokens per skill; 25,000 total | [book/src/part7/ch25.md:28]() |

### 2.2 Data Flow: Snapshot to Summary
The following diagram illustrates the transition from "Natural Language Space" (the conversation) to the "Code Entity Space" (the summarized state and restored files).

**Title: Snapshot-Compress-Restore Lifecycle**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Conversation_History"] --> B["autoCompact.ts"]
    end

    subgraph "Code_Entity_Space"
        B --> C["cacheToObject()"]
        C --> D["compact.ts_Summary_Prompt"]
        D --> E["Summary_Block"]
        
        subgraph "Restoration_Logic"
            E --> F["POST_COMPACT_MAX_FILES_TO_RESTORE"]
            F --> G["FileReadTool_Cache"]
            G --> H["Restored_Context"]
        end
    end

    H --> I["Next_Agent_Turn"]
```
Sources: [restored-src/src/services/compact/compact.ts:122](), [restored-src/src/services/compact/autoCompact.ts:1-80](), [book/src/part7/ch25.md:76-85]()

---

## 3. Communicate via Truncation: toolResultStorage.ts

A key principle in Claude Code's context management is "Inform, Don't Hide." When a tool result exceeds the 50K character budget, the system does not silently drop the data. Instead, it uses a "pointer" pattern.

1.  **Storage**: The full, original output is written to disk via `toolResultStorage.ts` [book/src/part7/ch25.md:101]().
2.  **Notification**: The model receives a truncated preview.
3.  **Instruction**: The preview message includes the file path to the full result.
4.  **Action**: The model, realizing it lacks full context, can use `BashTool` or `FileReadTool` to specifically target the stored result if needed.

This pattern ensures the model is aware of its own "information gaps," preventing hallucinations based on partial data.

Sources: [restored-src/src/utils/toolResultStorage.ts:1-20](), [book/src/part7/ch25.md:99-111]()

---

## 4. Circuit Breakers and Safety Valves

To prevent infinite loops and API waste, the context management system implements "Circuit Breakers" that trip when automated processes fail repeatedly.

### 4.1 Compaction Circuit Breaker
If the `autoCompact` process fails (e.g., the model cannot summarize the history within the output token limit), the system tracks consecutive failures.
*   **Threshold**: `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES = 3` [restored-src/src/services/compact/autoCompact.ts:70]().
*   **Action**: After 3 failures, the system stops attempting compaction for the remainder of the session to avoid wasting tokens on a task that is likely fundamentally impossible given the current context size.

### 4.2 YOLO Denial Tracking
Similar logic applies to the `yoloClassifier.ts`, which manages autonomous permissions.
*   **Threshold**: 3 consecutive denials or 20 total denials [book/src/part7/ch25.md:124]().
*   **Action**: The system falls back to manual user confirmation, assuming the autonomous agent has lost alignment with user intent.

**Title: Circuit Breaker Logic in Context Management**
```mermaid
graph TD
    subgraph "Process_Loop"
        A["Execute_AutoCompact"] -- "Success" --> B["Reset_Failure_Counter"]
        A -- "Failure" --> C["Increment_Counter"]
    end

    subgraph "Circuit_Breaker_State"
        C --> D{"Counter >= 3?"}
        D -- "Yes" --> E["TRIP_CIRCUIT: Disable_AutoCompact"]
        D -- "No" --> F["Continue_Session"]
    end

    subgraph "System_Entities"
        E --> G["autoCompact.ts"]
        G --> H["User_Notification"]
    end
```
Sources: [restored-src/src/services/compact/autoCompact.ts:70](), [book/src/part7/ch25.md:113-134]()

---

## 5. Conservative Token Estimation Heuristics

Because precise tokenization happens server-side, the client must use heuristics to stay within budgets. Claude Code opts for "Safe Overestimation" over "Risky Precision."

| Content Type | Heuristic | Logic |
| :--- | :--- | :--- |
| **Natural Language** | 4 chars / token | Standard English average is ~3.5-4.5. [restored-src/src/tools/SkillTool/prompt.ts:51]() |
| **JSON Data** | 2 bytes / token | Structural characters (`{`, `"`, `:`) tokenize inefficiently. [book/src/part7/ch25.md:145]() |
| **Images/Docs** | Fixed 2,000 tokens | Fallback when metadata is unavailable. [book/src/part7/ch25.md:146]() |

By using a conservative `CHARS_PER_TOKEN = 4`, the system ensures that even if the estimation is slightly off, it will trigger compaction *early* rather than *late*, avoiding the fatal `prompt_too_long` error from the Anthropic API.

Sources: [restored-src/src/tools/SkillTool/prompt.ts:22-51](), [book/src/part7/ch25.md:136-159]()

---

# Page: Chapter 26 — Production-Grade AI Coding Patterns

# Chapter 26 — Production-Grade AI Coding Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part7/ch26.md](book-en/src/part7/ch26.md)
- [book/src/part7/ch26.md](book/src/part7/ch26.md)

</details>



This chapter documents six reusable engineering patterns extracted from the Claude Code codebase. These patterns represent production-grade solutions to common AI agent challenges, such as hallucinated file states, runaway autonomy, and "scope creep" during code modification. Unlike high-level principles, these patterns focus on the technical implementation of constraints through a combination of system prompts, tool-level logic, and runtime circuit breakers.

## 1. Read-Before-Edit (Dual Constraint)

The **Read-Before-Edit** pattern prevents the model from attempting to modify a file based on stale or assumed content. Claude Code enforces this using a "Soft + Hard" constraint model.

*   **Soft Constraint (Prompting):** The `FileEditTool` description explicitly instructs the model: "You must have used a Read tool at least once in the conversation before editing. If you try to edit without reading, the tool will error."
*   **Hard Constraint (Code):** The `call()` method of `FileEditTool` inspects the conversation history. If no successful read operation for the target file path is found in the current context, the tool execution is aborted with a `ToolError`.

### Data Flow: Edit Validation

The following diagram illustrates how `FileEditTool` bridges the gap between the model's intent (Natural Language Space) and the actual filesystem (Code Entity Space).

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `FileEditTool` | The tool definition and execution logic. | [restored-src/src/tools/FileEditTool.ts:1-150]() |
| `ToolError` | Specialized error thrown when constraints are violated. | [restored-src/src/utils/errors.ts:10-20]() |

```mermaid
graph TD
    subgraph "Natural Language Space (Model)"
        A["Model Intent: 'Update main.ts'"] --> B["Generate ToolCall: file_edit"]
    end

    subgraph "Code Entity Space (Runtime)"
        B --> C["FileEditTool.call()"]
        C --> D{"Has 'read' occurred?"}
        D -- "No" --> E["Throw ToolError: 'File must be read first'"]
        D -- "Yes" --> F["Execute diff/patch"]
        F --> G["Write to Filesystem"]
    end
    
    E --> H["Model receives error & corrects behavior"]
```
**Sources:** [book/src/part7/ch26.md:13-30](), [restored-src/src/tools/FileEditTool.ts:1-150]()

---

## 2. Graduated Autonomy with Denial Tracking

Claude Code avoids the "all-or-nothing" permission trap by implementing a spectrum of autonomy levels, supported by a "fail-closed" tracking system.

*   **Autonomy Spectrum:** Modes range from `default` (step-by-step confirmation) to `auto` (YOLO classifier decisions) and `dontAsk` (full autonomy).
*   **Denial Tracking:** In `auto` mode, the `yoloClassifier.ts` makes decisions. However, to prevent a loop of repeated autonomous failures or "denial of service" by the model, the system tracks denials.
*   **Circuit Breaker:** If the model hits `DENIAL_LIMITS`, the system automatically falls back to manual prompting.

| Constant/Function | Value/Logic | File Reference |
| :--- | :--- | :--- |
| `DENIAL_LIMITS.maxConsecutive` | `3` | [restored-src/src/utils/permissions/denialTracking.ts:55-55]() |
| `DENIAL_LIMITS.maxTotal` | `20` | [restored-src/src/utils/permissions/denialTracking.ts:56-56]() |
| `shouldFallbackToPrompting()` | Logic to revert to manual mode. | [restored-src/src/utils/permissions/denialTracking.ts:60-67]() |

**Sources:** [book/src/part7/ch26.md:33-78](), [restored-src/src/utils/permissions/denialTracking.ts:12-68]()

---

## 3. Defensive Git Protocol

When an AI agent interacts with version control, it often chooses the shortest path (e.g., `--no-verify` or `force push`) to resolve conflicts. Claude Code embeds a "Defensive Git" protocol directly into the `BashTool` prompt to enforce engineering standards.

### Key Rules in the Protocol:
1.  **No Hook Bypassing:** Prohibits `--no-verify` to ensure pre-commit checks run.
2.  **Specific Staging:** Prefers `git add <file>` over `git add -A` to prevent accidental credential leakage.
3.  **Anti-Amend Logic:** Explicitly explains that if a hook fails, the commit *did not happen*. Therefore, using `--amend` would incorrectly modify the *previous* successful commit.
4.  **Protected Branches:** Blocks force pushes to `main`/`master` even if requested.

**Sources:** [book/src/part7/ch26.md:81-105](), [restored-src/src/tools/BashTool.ts:40-90]()

---

## 4. Structured Verification & Reversibility

Claude Code categorizes operations by risk and reversibility, requiring different levels of verification for each.

| Operation Type | Examples | Required Behavior |
| :--- | :--- | :--- |
| **Reversible** | `file_edit`, `read_file` | Execute directly (within permission mode). |
| **Irreversible** | `rm`, `git push --force` | Mandatory explanation + User confirmation. |
| **High-Risk** | `DROP TABLE`, `kill -9` | Detailed risk assessment in `<analysis>` block. |

The system uses a "thoroughness counterweight" (Capybara v8) in `prompts.ts` to prevent the model from claiming a task is done without running tests.

```typescript
// restored-src/src/constants/prompts.ts:211
// @[MODEL LAUNCH]: capy v8 thoroughness counterweight
`Before reporting a task complete, verify it actually works: run the
test, execute the script, check the output.`
```

**Sources:** [book/src/part7/ch26.md:108-144](), [restored-src/src/constants/prompts.ts:211-215]()

---

## 5. Scope-Matched Response (Minimalism)

To prevent "refactoring drift" (where a bug fix turns into a global code cleanup), Claude Code uses highly specific negative constraints in the `getSimpleDoingTasksSection()`.

*   **Rule 1:** "Don't add docstrings, comments, or type annotations to code you didn't change." [restored-src/src/constants/prompts.ts:200-203]()
*   **Rule 2:** "Three similar lines of code is better than a premature abstraction." [restored-src/src/constants/prompts.ts:205-208]()
*   **Rule 3:** "Trust internal code and framework guarantees." (Prevents excessive defensive programming). [restored-src/src/constants/prompts.ts:203-204]()

**Sources:** [book/src/part7/ch26.md:147-179](), [restored-src/src/constants/prompts.ts:200-210]()

---

## 6. Tool-Level Prompts vs. Global Instructions

Claude Code distributes behavioral instructions into the `prompt()` method of individual tools rather than bloating the global system prompt. This ensures that relevant instructions are in the model's immediate "attention window" only when the tool is being considered.

### Tool Prompt Architecture

```mermaid
graph LR
    subgraph "System Prompt (Global Context)"
        SP["Core Persona"]
        SF["Output Format"]
        SS["Safety Guidelines"]
    end

    subgraph "Tool Definitions (Dynamic Context)"
        BT["BashTool: Git Safety Protocol"]
        FT["FileEditTool: Read-Before-Edit"]
        AT["AgentTool: Isolation Rules"]
    end

    SP & SF & SS --> M["Claude Model Attention"]
    M -- "Decides to use Bash" --> BT
    M -- "Decides to edit" --> FT
```

### Cache Efficiency Benefits
By isolating tool-specific logic, Claude Code improves prompt cache hits. The `promptCacheBreakDetection.ts` uses `perToolHashes` to detect exactly which tool description changed. If `FileEditTool`'s prompt is updated, the cache for other tools remains valid.

| Entity | Location | Role |
| :--- | :--- | :--- |
| `perToolHashes` | `promptCacheBreakDetection.ts` | Tracks individual tool versioning for cache stability. | [restored-src/src/services/api/promptCacheBreakDetection.ts:36-38]() |
| `prompt()` | `Tool.ts` (Interface) | The method providing the tool-level micro-harness. | [restored-src/src/Tool.ts:25-30]() |

**Sources:** [book/src/part7/ch26.md:181-207](), [restored-src/src/services/api/promptCacheBreakDetection.ts:36-38]()

---

# Page: Chapter 27 — Where Claude Code Falls Short

# Chapter 27 — Where Claude Code Falls Short

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/part7/ch27.md](book-en/src/part7/ch27.md)
- [book/src/part7/ch27.md](book/src/part7/ch27.md)

</details>



This page critically analyzes the architectural and design weaknesses observed in the Claude Code (v2.1.88) codebase. While previous chapters highlighted the system's robust "Harness Engineering" principles, this chapter focuses on five specific areas where the implementation encounters technical debt, information loss, or scalability bottlenecks. Each section identifies the problem, provides source code evidence, and suggests engineering improvements.

## 1. Cache Fragility: Scattered Injection Points

### Problem Description
The prompt caching system relies on the `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` marker to separate static prefix content from dynamic session content. However, several components inject data before this boundary based on runtime state, leading to frequent "Cache Breaks" where the prefix must be re-calculated and re-cached at significant token cost.

### Implementation Analysis
The complexity of `splitSysPromptPrefix()` in `restored-src/src/utils/api.ts:321-435` arises from managing these disparate injection points. The system must track nearly 20 fields to detect why a cache break occurred, as seen in `restored-src/src/services/api/promptCacheBreakDetection.ts:28-69`.

**Key Vulnerabilities:**
*   **Feature Flags:** Conditional blocks in `systemPromptSections.ts` change based on `tengu_*` flags or internal `USER_TYPE === 'ant'` status.
*   **MCP Transitions:** Connecting or disconnecting Model Context Protocol (MCP) servers triggers `DANGEROUS_uncachedSystemPromptSection()`, which explicitly bypasses caching logic.
*   **Tool Schema Shifts:** Changes in the tool list (e.g., via GrowthBook remote config) alter the tools parameter hash, invalidating the entire cached block.

### Diagram: Cache Injection and Break Points
This diagram maps the "Natural Language Space" (Prompt Sections) to the "Code Entity Space" (Injection Logic) to show how scattered calls impact the `SYSTEM_PROMPT_DYNAMIC_BOUNDARY`.

```mermaid
graph TD
    subgraph "System Prompt Composition"
        S1["Global Instructions"] --> B["SYSTEM_PROMPT_DYNAMIC_BOUNDARY"]
        S2["MCP Tool Definitions"] -- "DANGEROUS_uncachedSystemPromptSection()" --> B
        S3["GrowthBook Feature Flags"] -- "tengu_*" --> B
        S4["Agent List"] -- "Moved to Attachments" --> B
    end

    subgraph "Cache Break Detection (Code Entities)"
        B --> D["promptCacheBreakDetection.ts"]
        D --> H["systemHash"]
        D --> T["toolsHash"]
        D --> P["perToolHashes"]
    end

    subgraph "API Layer"
        D --> S["splitSysPromptPrefix()"]
        S --> C["claude.ts: buildSystemPromptBlocks"]
    end
```

**Sources:** `[restored-src/src/utils/api.ts:321-435]`, `[restored-src/src/services/api/promptCacheBreakDetection.ts:28-69]`, `[restored-src/src/constants/prompts.ts:110-112]`.

---

## 2. Information Loss in Compaction Templates

### Problem Description
The automatic compaction mechanism (Chapter 9) uses a 9-section structured template to summarize long conversations. While this reduces token count, it causes significant loss of "Negative Knowledge"—the record of failed attempts and discarded reasoning paths.

### Source Code Evidence
The compaction prompt in `restored-src/src/services/compact/prompt.ts:31-44` directs the model to identify "Key decisions" and "technical concepts." However, the 7:1 compression ratio (driven by `MAX_OUTPUT_TOKENS_FOR_SUMMARY = 20_000` in `restored-src/src/services/compact/autoCompact.ts:30`) forces the model to prioritize successful outcomes over the reasoning chain.

**Information Types Lost:**
1.  **Discarded Hypotheses:** If the model tried Method A and failed before succeeding with Method B, the summary often only records Method B.
2.  **Precise Line References:** While file names are preserved, specific line ranges (e.g., `auth/middleware.ts:42-67`) are often generalized to "modified authentication logic."
3.  **Tool Failure Context:** Errors from `BashTool` or `FileEditTool` are condensed into "resolved error," losing the specific stack trace or exit code.

### Improvement Suggestion
Implement **Layered Compaction**:
*   **Fact Layer:** Extract modified file lists and command outputs into a JSON schema.
*   **Reasoning Layer:** Use the current natural language summary for high-level intent.
*   **Failure Memory:** Explicitly maintain a "Tried but Failed" list to prevent the model from repeating mistakes post-compaction.

**Sources:** `[restored-src/src/services/compact/prompt.ts:31-44]`, `[restored-src/src/services/compact/autoCompact.ts:30]`, `[restored-src/src/services/compact/compact.ts:122]`.

---

## 3. Semantic Blindness: Grep vs. AST

### Problem Description
Claude Code relies heavily on `GrepTool` (regex matching) and `GlobTool` (file patterns). It lacks a native Abstract Syntax Tree (AST) or Language Server Protocol (LSP) integration for semantic queries.

### Source Code Evidence
In a codebase with 1,900+ TypeScript files, text-based search fails to resolve:
*   **Dynamic Re-exports:** `export { default as Foo } from './bar'` makes searching for the definition of `Foo` difficult via regex.
*   **Feature Flag Usage:** Searching for `feature('KAIROS')` is easy, but finding all usages of the `feature` function with a specific parameter value requires complex regex that often returns noisy results.
*   **Type Inference:** Since many variables lack explicit annotations, `GrepTool` cannot find all instances of a specific interface type if it's inferred.

### Improvement Suggestion
Integrate a TypeScript Language Server. This would enable:
*   `goToDefinition()`: Resolving re-exports and dynamic imports.
*   `findReferences()`: Finding all usages of a symbol regardless of naming aliases.
*   `callHierarchy()`: Mapping how functions interact across the 40+ tools in `restored-src/src/tools/`.

**Sources:** `[restored-src/src/tools/GrepTool.ts]`, `[restored-src/src/tools/GlobTool.ts]`.

---

## 4. Truncation Notification Without Action

### Problem Description
When tool results exceed `DEFAULT_MAX_RESULT_SIZE_CHARS` (50,000 characters), the system saves the full output to disk and provides a preview message to the model (`restored-src/src/utils/toolResultStorage.ts`). While the model is *notified* of the truncation, it often fails to *act* by reading the full file.

### Implementation Gap
The model operates on a "path of least resistance." If the first 50K characters of a search result look "good enough," the model may proceed with incomplete information, missing a critical match at character 60,000.

**Code Evidence:**
The notification sent to the model is purely informational:
```text
[Result truncated. Full output saved to /tmp/claude-tool-result-xxx.txt]
[Showing first 50000 characters of N total]
```
There is no "Force Read" mechanism or "Smart Pagination" that prompts the model to continue if the user's query hasn't been fully satisfied.

**Sources:** `[restored-src/src/constants/toolLimits.ts:13]`, `[restored-src/src/utils/toolResultStorage.ts]`.

---

## 5. Feature Flag Complexity and Interaction

### Problem Description
With 89 feature flags (Chapter 23), the system faces a combinatorial explosion of states. Interaction effects between flags like `KAIROS` (autonomous agent) and `PROACTIVE` (active working mode) lead to unpredictable emergent behaviors.

### Data Flow of Flag Interactions
The system uses a "Latch" pattern to stabilize these flags during a session, but the logic is scattered across `claude.ts` and `promptCacheBreakDetection.ts`.

```mermaid
graph LR
    subgraph "Feature Control Plane"
        GB["GrowthBook (Remote)"] --> L["Latch Logic (claude.ts)"]
        ENV["Env Vars (Local)"] --> L
        L --> S["Session State (Sticky)"]
    end

    subgraph "Interaction Conflicts"
        S --> F1["FAST_MODE"]
        S --> F2["ULTRATHINK"]
        F1 -- "Conflict" --- F2
        
        S --> F3["COORDINATOR_MODE"]
        S --> F4["TEAMMEM"]
        F3 -- "Redundant Communication" --- F4
    end

    subgraph "Observability"
        F1 & F2 & F3 & F4 --> PC["promptCacheBreakDetection.ts"]
        PC --> W["'Tracked to verify the fix' comments"]
    end
```

### Source Code Evidence
The file `restored-src/src/services/api/promptCacheBreakDetection.ts:47-55` contains multiple boolean fields (e.g., `autoModeActive`, `isUsingOverage`, `cachedMCEnabled`) with the comment `Tracked to verify the fix`. This indicates a "Whack-a-Mole" approach to fixing cache breaks caused by flag flips, rather than a centralized state management architecture.

**Sources:** `[restored-src/src/services/api/promptCacheBreakDetection.ts:47-55]`, `[restored-src/src/services/api/claude.ts]`.

---

# Page: Appendices

# Appendices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book/src/appendix/a-file-index.md](book/src/appendix/a-file-index.md)
- [book/src/appendix/b-env-vars.md](book/src/appendix/b-env-vars.md)
- [book/src/appendix/c-glossary.md](book/src/appendix/c-glossary.md)
- [book/src/appendix/d-feature-flags.md](book/src/appendix/d-feature-flags.md)

</details>



This section provides a comprehensive technical reference for the Claude Code v2.1.88 codebase. It serves as a centralized repository for file mappings, configuration parameters, domain-specific terminology, and the extensive feature flag system that governs the application's evolution.

The following diagram illustrates how the conceptual "Natural Language Space" of user requirements and system behavior maps into the "Code Entity Space" documented in these appendices.

### System Mapping: From Concepts to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space (Concepts)"
        A["User Intent / Query"]
        B["Context Management"]
        C["Security & Safety"]
        D["Experimental Features"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["queryLoop in query.ts"]
        A2["REPL.tsx UI Component"]
        
        B1["autoCompact.ts Logic"]
        B2["toolResultStorage.ts"]
        
        C1["yoloClassifier.ts"]
        C2["bashPermissions.ts"]
        
        D1["feature() Gate"]
        D2["GrowthBook Toggles"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```

Sources: [book/src/appendix/a-file-index.md:5-95](), [book/src/appendix/d-feature-flags.md:1-133]()

---

## 9.1 Appendix A — Key File Index

This appendix provides a structured guide to the most critical source files in the Claude Code repository. It organizes files by functional subsystems, such as the Agent Loop, Tool System, and Context Compression. This index is essential for navigating the 5,000+ line components like `REPL.tsx` or understanding the state machine transitions defined in `query/transitions.ts`.

For details, see [Appendix A — Key File Index](#9.1).

Sources: [book/src/appendix/a-file-index.md:1-96]()

## 9.2 Appendix B — Environment Variable Reference

Claude Code's behavior is heavily modulated by environment variables. This reference covers everything from API provider settings (e.g., `CLAUDE_CODE_USE_BEDROCK`) to internal performance tuning like `BASH_MAX_OUTPUT_LENGTH` and `MCP_TIMEOUT`. It also documents debug flags such as `CLAUDE_CODE_DUMP_AUTO_MODE` which are vital for inspecting the YOLO classifier's decision-making process.

For details, see [Appendix B — Environment Variable Reference](#9.2).

Sources: [book/src/appendix/b-env-vars.md:1-104]()

## 9.3 Appendix C — Glossary of Core Terms

The "Harness Engineering" discipline introduces specific terminology to describe AI agent behaviors. This glossary defines technical terms used throughout this documentation, such as **Latching** (preventing cache oscillation), **Microcompact** (surgical context pruning), and **Fail-Closed** (security-first defaults). Each entry provides the English original and a concise technical definition.

For details, see [Appendix C — Glossary of Core Terms](#9.3).

Sources: [book/src/appendix/c-glossary.md:1-32]()

## 9.4 Appendix D — Complete Feature Flag Catalog

Claude Code v2.1.88 contains 89 distinct feature flags managed by the `feature()` function. This appendix catalogs these flags across six domains, including Autonomous Agents (`KAIROS`), Remote Control (`BRIDGE_MODE`), and Context Optimization (`CACHED_MICROCOMPACT`). The catalog includes citation counts for each flag, providing a proxy for the implementation depth of unreleased features.

### Feature Flag Domain Distribution

```mermaid
pie
    "Autonomous Agents" : 19
    "Remote Control" : 10
    "Multimedia & UI" : 17
    "Context & Performance" : 16
    "Memory & Knowledge" : 13
    "Infrastructure & Telemetry" : 14
```

For details, see [Appendix D — Complete Feature Flag Catalog](#9.4).

Sources: [book/src/appendix/d-feature-flags.md:1-133]()

---

# Page: Appendix A — Key File Index

# Appendix A — Key File Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/appendix/a-file-index.md](book-en/src/appendix/a-file-index.md)
- [book/src/appendix/a-file-index.md](book/src/appendix/a-file-index.md)

</details>



This reference guide provides a technical mapping of the Claude Code v2.1.88 codebase. It identifies the most critical source files, their architectural roles, and how they interact to form the "Harness Engineering" framework. Files are located within the `src/` directory of the reconstructed source.

## 1. Core Entry and Orchestration

The system follows a reactive lifecycle where the CLI entry point initializes a React-based terminal UI (Ink), which then drives the asynchronous Agent Loop.

| File | Class / Key Symbol | Responsibility |
|:---|:---|:---|
| `main.tsx` | `main()` | CLI entry point. Handles parallel prefetching, lazy imports, and Bun-based feature flag gating. [main.tsx:1-50]() |
| `query.ts` | `queryLoop()` | The core state machine of the agent. Manages the transition between user input, model invocation, and tool execution. [query.ts:100-250]() |
| `query/transitions.ts` | `Continue`, `Terminal` | Defines the algebraic data types for loop control flow. [query/transitions.ts:1-40]() |
| `screens/REPL.tsx` | `REPL` | The primary React component (5,000+ lines) managing the interactive terminal UI and session state. [screens/REPL.tsx:1-100]() |

### Data Flow: Entry to Loop
The following diagram illustrates how `main.tsx` hands off control to the `queryLoop`.

**Figure 1: System Bootstrapping and Loop Initialization**
```mermaid
graph TD
    subgraph "Entry Space"
        A["main.tsx: main()"] --> B["Parallel Prefetch"]
        B --> C["REPL.tsx: REPL Component"]
    end

    subgraph "Logic Space"
        C --> D["query.ts: queryLoop()"]
        D --> E["claude.ts: callClaude()"]
        E --> F{"Loop Transition"}
        F -- "Continue" --> D
        F -- "Terminal" --> G["Exit REPL"]
    end
```
Sources: [main.tsx:1-50](), [query.ts:100-250](), [screens/REPL.tsx:1-100]()

## 2. Tool System and Execution

The tool system is the "hands" of the agent. It is governed by a strict interface and an orchestration layer that manages permissions and concurrency.

| File | Key Symbol | Responsibility |
|:---|:---|:---|
| `Tool.ts` | `Tool<T>` | The base interface for all tools. Defines `TOOL_DEFAULTS` for a fail-closed safety model. [Tool.ts:1-100]() |
| `services/tools/toolOrchestration.ts` | `partitionToolCalls` | Logic for splitting tool calls into concurrent vs. serial execution buckets. [services/tools/toolOrchestration.ts:50-120]() |
| `services/tools/StreamingToolExecutor.ts` | `StreamingToolExecutor` | Handles real-time output streaming from tools back to the UI. [services/tools/StreamingToolExecutor.ts:1-80]() |
| `tools/BashTool/` | `BashTool` | Implementation of shell execution with built-in Git security protocols. [tools/BashTool/index.ts:1-150]() |
| `tools/FileEditTool/` | `FileEditTool` | Implements the "Read-Before-Edit" pattern to ensure context accuracy. [tools/FileEditTool/index.ts:1-200]() |

### Code Entity Mapping: Tool Execution Pipeline
This diagram bridges the Natural Language request to the specific code entities responsible for execution.

**Figure 2: Tool Execution Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Edit main.ts'"]
    end

    subgraph "Code Entity Space"
        User --> Orchestrator["toolOrchestration.ts: partitionToolCalls()"]
        Orchestrator --> Executor["StreamingToolExecutor.ts"]
        Executor --> SpecificTool["FileEditTool.ts: call()"]
        SpecificTool --> Permission["yoloClassifier.ts: classify()"]
        Permission --> Result["toolResultStorage.ts"]
    end
```
Sources: [services/tools/toolOrchestration.ts:50-120](), [services/tools/StreamingToolExecutor.ts:1-80](), [utils/permissions/yoloClassifier.ts:1-60]()

## 3. System Prompts and API

Claude Code uses a structured system prompt architecture designed for maximum cache efficiency and behavioral steering.

| File | Key Symbol | Responsibility |
|:---|:---|:---|
| `constants/prompts.ts` | `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` | Defines the marker used to separate static prompt segments from dynamic session data. [constants/prompts.ts:10-100]() |
| `constants/systemPromptSections.ts` | `systemPromptSection()` | A registry of prompt segments with metadata for priority and caching. [constants/systemPromptSections.ts:1-200]() |
| `services/api/claude.ts` | `callClaude()` | The API wrapper that handles Anthropic-specific features like Prompt Caching. [services/api/claude.ts:1-150]() |
| `services/api/promptCacheBreakDetection.ts` | `checkResponseForCacheBreak` | Monitors ~20 state variables to identify why a prompt cache was invalidated. [services/api/promptCacheBreakDetection.ts:1-120]() |
| `utils/api.ts` | `splitSysPromptPrefix()` | Implements the three-way cache split logic to optimize prefix matching. [utils/api.ts:50-100]() |

Sources: [constants/prompts.ts:10-100](), [services/api/claude.ts:1-150](), [services/api/promptCacheBreakDetection.ts:1-120]()

## 4. Context Management (Compaction)

As the conversation grows, these files manage the 200K token context window through aggressive pruning and restoration.

| File | Key Symbol | Responsibility |
|:---|:---|:---|
| `services/compact/autoCompact.ts` | `AUTOCOMPACT_BUFFER_TOKENS` | Logic for triggering compaction when the token limit is approached. [services/compact/autoCompact.ts:1-90]() |
| `services/compact/compact.ts` | `POST_COMPACT_MAX_FILES_TO_RESTORE` | The "Snapshot-Compress-Restore" lifecycle manager. [services/compact/compact.ts:1-150]() |
| `services/compact/microCompact.ts` | `microCompact()` | Performs surgical removal of old tool results to free space without full compression. [services/compact/microCompact.ts:1-70]() |
| `utils/toolResultStorage.ts` | `toolResultStorage` | Offloads large tool outputs to disk, providing only truncated previews to the LLM. [utils/toolResultStorage.ts:1-100]() |

Sources: [services/compact/autoCompact.ts:1-90](), [services/compact/compact.ts:1-150](), [utils/toolResultStorage.ts:1-100]()

## 5. Safety, Permissions, and CLAUDE.md

The security model relies on a multi-layered approach combining hard-coded rules, user instructions, and AI-driven classification.

| File | Key Symbol | Responsibility |
|:---|:---|:---|
| `utils/permissions/yoloClassifier.ts` | `yoloClassifier` | An internal Claude call that autonomously decides if a tool execution is safe. [utils/permissions/yoloClassifier.ts:1-60]() |
| `utils/permissions/denialTracking.ts` | `DENIAL_LIMITS` | Circuit breaker that forces the agent out of "YOLO" mode if too many denials occur. [utils/permissions/denialTracking.ts:1-40]() |
| `utils/claudemd.ts` | `loadClaudeMd()` | Loads and parses `CLAUDE.md` files from four hierarchical levels (Global to Local). [utils/claudemd.ts:1-120]() |
| `tools/BashTool/bashPermissions.ts` | `validateCommand()` | Command-specific validation logic for shell execution. [tools/BashTool/bashPermissions.ts:1-100]() |

Sources: [utils/permissions/yoloClassifier.ts:1-60](), [utils/claudemd.ts:1-120](), [tools/BashTool/bashPermissions.ts:1-100]()

## 6. Advanced Subsystems

These files handle multi-agent coordination and user-defined extensions (Skills).

| File | Key Symbol | Responsibility |
|:---|:---|:---|
| `coordinator/coordinatorMode.ts` | `CoordinatorMode` | Logic for delegating tasks to sub-agents or parallel forks. [coordinator/coordinatorMode.ts:1-100]() |
| `skills/mcpSkillBuilders.ts` | `mcpSkillBuilders` | Bridge that converts Model Context Protocol (MCP) tools into Claude Code Skills. [skills/mcpSkillBuilders.ts:1-80]() |
| `utils/effort.ts` | `CLAUDE_CODE_EFFORT_LEVEL` | Logic for modulating model "thinking" time and token allocation. [utils/effort.ts:1-50]() |
| `utils/teammate.ts` | `TeammateAgent` | Infrastructure for managing peer agents in a swarm configuration. [utils/teammate.ts:1-70]() |

Sources: [coordinator/coordinatorMode.ts:1-100](), [skills/mcpSkillBuilders.ts:1-80](), [utils/effort.ts:1-50]()

---

# Page: Appendix B — Environment Variable Reference

# Appendix B — Environment Variable Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/appendix/b-env-vars.md](book-en/src/appendix/b-env-vars.md)
- [book/src/appendix/b-env-vars.md](book/src/appendix/b-env-vars.md)

</details>



This appendix provides a technical reference for the environment variables used by Claude Code v2.1.88. These variables control the agent's reasoning intensity, context management strategies, API routing, and safety boundaries.

In the Claude Code architecture, environment variables are typically ingested during the initialization phase in `main.tsx` and propagated through the `QueryContext` or global configuration singletons to influence tool behavior and the `queryLoop`.

## 1. API and Provider Configuration

Claude Code supports multiple inference pathways, including direct Anthropic API access, AWS Bedrock, and Google Vertex AI. The routing logic is primarily handled in the provider abstraction layer.

| Variable | Implementation Detail | Role |
| :--- | :--- | :--- |
| `ANTHROPIC_API_KEY` | Used in `claude.ts` to initialize the Anthropic client. | Primary authentication credential. |
| `ANTHROPIC_BASE_URL` | Overrides the default API endpoint. | Used for proxying or private link setups. |
| `CLAUDE_CODE_USE_BEDROCK` | Triggers AWS Bedrock credential loading. | Switches provider to AWS. |
| `CLAUDE_CODE_USE_VERTEX` | Triggers Google Cloud Vertex AI authentication. | Switches provider to Google Cloud. |
| `ANTHROPIC_CUSTOM_HEADERS` | Injected into the HTTP client headers. | Useful for organizational tracking or specialized proxies. |
| `CLAUDE_CODE_EXTRA_BODY` | Merged into the JSON payload sent to the `/messages` endpoint. | Allows passing experimental parameters to the model. |

### Data Flow: API Initialization
The following diagram illustrates how environment variables determine the model provider and client configuration.

**API Provider Selection Flow**
```mermaid
graph TD
    ENV["process.env"] -->|"CLAUDE_CODE_USE_BEDROCK"| B_CHECK{"Is Bedrock?"}
    ENV -->|"CLAUDE_CODE_USE_VERTEX"| V_CHECK{"Is Vertex?"}
    
    B_CHECK -->|"Yes"| B_PROV["BedrockProvider"]
    V_CHECK -->|"Yes"| V_PROV["VertexProvider"]
    B_CHECK -->|"No"| A_CHECK{"ANTHROPIC_API_KEY?"}
    
    A_CHECK -->|"Yes"| A_PROV["AnthropicProvider"]
    A_PROV -->|"ANTHROPIC_BASE_URL"| REQ["API Request"]
    A_PROV -->|"ANTHROPIC_CUSTOM_HEADERS"| REQ
    A_PROV -->|"CLAUDE_CODE_EXTRA_BODY"| REQ
```
**Sources:** [book/src/appendix/b-env-vars.md:40-46](), [book/src/appendix/b-env-vars.md:91-97]()

---

## 2. Context and Compaction Controls

Context management is a critical subsystem that prevents the 200K token window from overflowing. Variables in this category modulate the `autoCompact.ts` logic.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `CLAUDE_CODE_AUTO_COMPACT_WINDOW` | Model Limit | Overrides the total context window size (in tokens) used for calculations. |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | Calculated | Overrides the percentage threshold (0-100) that triggers compaction. |
| `DISABLE_AUTO_COMPACT` | `false` | If `true`, the agent will crash with an "Overloaded" error instead of compacting. |
| `CACHED_MICROCOMPACT` | `false` | Enables surgical removal of tool results to maintain cache stability. |

**Context Budgeting Logic**
```mermaid
graph LR
    subgraph "Context Management (autoCompact.ts)"
        A["Token Count"] --> B{"Threshold Reached?"}
        B -->|"Yes"| C["Snapshot Context"]
        C --> D["Summarize via compact.ts"]
        D --> E["Restore Key Files"]
        
        ENV_WINDOW["CLAUDE_CODE_AUTO_COMPACT_WINDOW"] -.-> B
        ENV_PCT["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"] -.-> B
    end
```
**Sources:** [book/src/appendix/b-env-vars.md:7-11](), [book/src/appendix/b-env-vars.md:60-63]()

---

## 3. Reasoning and Effort Levels

The `CLAUDE_CODE_EFFORT_LEVEL` variable directly influences the model's "thinking" behavior and token allocation for complex tasks.

*   **`low`**: Minimal reasoning, fastest response.
*   **`medium`**: Standard balance.
*   **`high` / `max`**: Maximum reasoning tokens, suitable for complex architectural changes.
*   **`auto`**: The agent dynamically adjusts based on task complexity.

| Variable | Effect |
| :--- | :--- |
| `CLAUDE_CODE_DISABLE_FAST_MODE` | Prevents the use of optimized output formats. |
| `DISABLE_INTERLEAVED_THINKING` | Disables the ability to see thinking blocks during tool execution. |
| `MAX_THINKING_TOKENS` | Caps the number of tokens the model can use for internal reasoning. |

**Sources:** [book/src/appendix/b-env-vars.md:15-20]()

---

## 4. Tool and Execution Limits

To prevent runaway processes or massive context consumption, several variables cap the output of tools like `BashTool`.

| Variable | Default | Role |
| :--- | :--- | :--- |
| `BASH_MAX_OUTPUT_LENGTH` | 8,000 | Max characters returned by a single shell command before truncation. |
| `CLAUDE_CODE_GLOB_TIMEOUT_SECONDS` | System Default | Timeout for `ls` or search operations in large repositories. |
| `MCP_TIMEOUT` | 10,000ms | Connection timeout for Model Context Protocol servers. |
| `MCP_TOOL_TIMEOUT` | 30,000ms | Execution timeout for individual MCP tool calls. |
| `MAX_MCP_OUTPUT_TOKENS` | Dynamic | Limits the size of data returned by external MCP tools. |

**Sources:** [book/src/appendix/b-env-vars.md:24-27](), [book/src/appendix/b-env-vars.md:85-89]()

---

## 5. Security and Permissions

These variables control the "Safety Harness" that wraps tool execution.

| Variable | Role |
| :--- | :--- |
| `CLAUDE_CODE_DUMP_AUTO_MODE` | Debug flag that logs the raw JSON sent to the `yoloClassifier.ts`. |
| `CLAUDE_CODE_DISABLE_COMMAND_INJECTION_CHECK` | Disables the regex-based safety checks in `bashPermissions.ts`. **Use with caution.** |
| `CLAUDE_CONFIG_DIR` | Sets the location for permission history and `~/.claude` settings. |

**Permission Validation Logic**
```mermaid
graph TD
    TC["Tool Call"] --> V["validate()"]
    V --> P["checkPermissions()"]
    P -->|"YOLO Mode"| Y["yoloClassifier.ts"]
    Y -->|"Debug"| DUMP["CLAUDE_CODE_DUMP_AUTO_MODE"]
    P -->|"Bash Check"| BC["bashPermissions.ts"]
    BC -->|"Override"| CIC["CLAUDE_CODE_DISABLE_COMMAND_INJECTION_CHECK"]
```
**Sources:** [book/src/appendix/b-env-vars.md:31-34](), [book/src/appendix/b-env-vars.md:103]()

---

## 6. Debugging and Observability

For developers extending Claude Code, these variables provide insight into the internal state and performance of the `queryLoop`.

| Variable | Value Type | Purpose |
| :--- | :--- | :--- |
| `CLAUDE_CODE_DEBUG_LOG_LEVEL` | `silent`, `error`, `warn`, `info`, `verbose` | Controls terminal logging verbosity. |
| `CLAUDE_CODE_PROFILE_STARTUP` | Boolean | Measures time taken for `main.tsx` initialization. |
| `CLAUDE_CODE_PROFILE_QUERY` | Boolean | Profiles the latency of the query pipeline. |
| `CLAUDE_CODE_JSONL_TRANSCRIPT` | File Path | Saves the entire conversation (including hidden tool calls) to a JSONL file. |
| `CLAUDE_CODE_TMPDIR` | Path | Overrides where temporary tool results are stored (see `toolResultStorage.ts`). |

**Sources:** [book/src/appendix/b-env-vars.md:67-73]()

---

# Page: Appendix C — Glossary of Core Terms

# 9.3 Appendix C — Glossary of Core Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/appendix/c-glossary.md](book-en/src/appendix/c-glossary.md)
- [book/src/appendix/c-glossary.md](book/src/appendix/c-glossary.md)

</details>



This glossary defines the domain-specific terminology used throughout the Claude Code codebase and the "Harness Engineering" discipline. These terms bridge the gap between high-level AI orchestration concepts and specific implementation details found in the TypeScript source.

## Core Architectural Terms

### Agent Loop
The fundamental execution cycle of the AI agent. It follows a state-machine pattern: receive user input → invoke model → parse tool calls → execute tools → return results to model → decide whether to continue or terminate.
*   **Implementation**: Managed by the `queryLoop` function in `query.ts`.
*   **Sources**: [book/src/appendix/c-glossary.md:7-7](), [book-en/src/appendix/c-glossary.md:1-1]()

### Harness Engineering (驾驭工程)
The discipline of controlling and steering AI agent behavior through prompts, tool definitions, and runtime constraints (the "harness") rather than traditional imperative code logic.
*   **Sources**: [book/src/appendix/c-glossary.md:14-14]()

### Skill
A reusable, prompt-based template injected into the conversation context via the `SkillTool`. Skills allow the agent to perform complex tasks (like code review or refactoring) by providing specific instructions and examples.
*   **Implementation**: Defined as `BundledSkillDefinition` and managed via `registerBundledSkill`.
*   **Sources**: [book/src/appendix/c-glossary.md:16-16]()

### MCP (Model Context Protocol)
A standardized protocol for connecting AI models to external data sources and tools. Claude Code uses MCP to extend its capabilities beyond built-in tools.
*   **Sources**: [book/src/appendix/c-glossary.md:30-30]()

## Context & Memory Management

### Compaction
The process of summarizing the conversation history to free up space in the LLM's context window when it nears its limit.
*   **Implementation**: Logic resides in `autoCompact.ts` and `compact.ts`.
*   **Sources**: [book/src/appendix/c-glossary.md:25-25]()

### Post-Compact Restore
A recovery mechanism that re-injects critical information (such as the content of the last 5 edited files and active skills) back into the context immediately after a compaction event to prevent "agent amnesia."
*   **Sources**: [book/src/appendix/c-glossary.md:26-26]()

### Microcompact
A surgical context pruning technique that removes specific tool results (e.g., large build logs) without shifting the prompt prefix, thereby preserving the prompt cache.
*   **Implementation**: Gated by the `CACHED_MICROCOMPACT` feature flag.
*   **Sources**: [book/src/appendix/c-glossary.md:24-24]()

### Token Budget
Pre-defined limits for different types of content within the context window (e.g., tool results, skills, or file content) to ensure the agent doesn't exhaust its 200K token limit prematurely.
*   **Sources**: [book/src/appendix/c-glossary.md:31-31]()

## Prompt Caching & Optimization

### Prompt Cache
An Anthropic API feature that allows the model to reuse previously processed message prefixes, significantly reducing latency and cost.
*   **Sources**: [book/src/appendix/c-glossary.md:23-23]()

### Cache Break
An event where the prompt prefix changes (e.g., a tool description update or a timestamp change), causing the existing cache to become invalid and forcing a full re-computation.
*   **Implementation**: Detected by `checkResponseForCacheBreak` in `promptCacheBreakDetection.ts`.
*   **Sources**: [book/src/appendix/c-glossary.md:17-17]()

### Dynamic Boundary
A specific marker (`SYSTEM_PROMPT_DYNAMIC_BOUNDARY`) used in the system prompt to separate static, highly-cacheable instructions from dynamic, session-specific data.
*   **Sources**: [book/src/appendix/c-glossary.md:11-11]()

### Latch
A design pattern where a piece of state (like a feature flag or a model version), once set, remains "locked" for the duration of a session to prevent cache oscillation.
*   **Sources**: [book/src/appendix/c-glossary.md:18-18]()

## Safety & Execution

### YOLO Classifier
A secondary, lightweight LLM call used in "auto" mode to classify whether a pending tool execution is safe to proceed without human intervention.
*   **Implementation**: `yoloClassifier.ts`.
*   **Sources**: [book/src/appendix/c-glossary.md:27-27]()

### Graduated Autonomy
A security model that transitions through multiple permission levels (from manual `request` to semi-autonomous `yolo` to full `auto`), with built-in fallbacks.
*   **Sources**: [book/src/appendix/c-glossary.md:15-15]()

### Fail-Closed
A safety philosophy where the system defaults to the most restrictive/safe state if an error occurs or if a permission is ambiguous.
*   **Sources**: [book/src/appendix/c-glossary.md:22-22]()

### Circuit Breaker
A safety mechanism that halts automated execution if a specific failure threshold is met (e.g., 3 consecutive compaction failures).
*   **Sources**: [book/src/appendix/c-glossary.md:20-20]()

### Partition
The process of dividing a batch of tool calls into groups that can be executed in parallel versus those that must be executed serially, based on their `isConcurrencySafe` property.
*   **Implementation**: Handled by `partitionToolCalls` in `toolOrchestration.ts`.
*   **Sources**: [book/src/appendix/c-glossary.md:8-8]()

### Defensive Git
Explicit rules and constraints embedded in the `BashTool` prompt to prevent the AI from performing destructive Git operations (like `git reset --hard`) without backups.
*   **Sources**: [book/src/appendix/c-glossary.md:12-12]()

## Infrastructure

### Feature Flag
Runtime toggles (prefixed with `tengu_*` or managed via Bun's `feature()` function) used for A/B testing and phased rollouts of new agent capabilities.
*   **Sources**: [book/src/appendix/c-glossary.md:28-28]()

### Dead Code Elimination (DCE)
The process by which the Bun compiler removes code gated by `feature()` flags that are known to be `false` at build time, reducing the final binary size.
*   **Sources**: [book/src/appendix/c-glossary.md:21-21]()

---

## Data Flow: From Tool Schema to Execution

The following diagram illustrates how the **Tool Schema** and **Agent Loop** interact with the **Permission System** and **Partitioning** logic.

### Tool Execution Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Intent"] --> B["System Prompt"]
        B --> C["Model Inference"]
    end

    subgraph "Code Entity Space"
        C -- "JSON Tool Call" --> D["Tool.ts (Schema Validation)"]
        D --> E["toolOrchestration.ts (partitionToolCalls)"]
        
        E -- "isConcurrencySafe: true" --> F["Parallel Execution"]
        E -- "isConcurrencySafe: false" --> G["Serial Execution"]
        
        F --> H["Permission Check (bashPermissions.ts)"]
        G --> H
        
        H -- "Auto Mode" --> I["yoloClassifier.ts"]
        H -- "Manual Mode" --> J["User Prompt"]
        
        I -- "Approved" --> K["Tool.call()"]
        J -- "Approved" --> K
    end
```
**Sources**: [book/src/appendix/c-glossary.md:7-13](), [book/src/appendix/c-glossary.md:27-27]()

---

## Context Management Lifecycle

The following diagram bridges the concept of **Compaction** and **Token Budgeting** with the actual classes managing the context.

### Context Pressure & Recovery
```mermaid
graph LR
    subgraph "Context Pressure"
        A["Token Usage"] -- "Exceeds Threshold" --> B["autoCompact.ts"]
    end

    subgraph "The Harness"
        B --> C["compact.ts (Summary Generation)"]
        C --> D["History Truncation"]
        D --> E["post-compact-restore.ts"]
    end

    subgraph "Code Entities"
        E -- "Re-inject" --> F["SkillTool.ts"]
        E -- "Re-inject" --> G["FileReadTool.ts (Last 5 Files)"]
        F -- "Context Percent" --> H["Token Budgeting"]
    end
```
**Sources**: [book/src/appendix/c-glossary.md:24-26](), [book/src/appendix/c-glossary.md:31-31]()

---

# Page: Appendix D — Complete Feature Flag Catalog

# Appendix D — Complete Feature Flag Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [book-en/src/appendix/d-feature-flags.md](book-en/src/appendix/d-feature-flags.md)
- [book/src/appendix/d-feature-flags.md](book/src/appendix/d-feature-flags.md)

</details>



This appendix provides a comprehensive technical reference for the 89 feature flags identified within the Claude Code (v2.1.88) codebase. These flags are gated by the `feature()` function, which leverages Bun's compile-time macro system to enable Dead Code Elimination (DCE). This architecture allows the development team to maintain experimental, internal-only, and future-facing capabilities within the same monorepo without exposing them in production builds.

The flags are categorized by their functional domain, with "Reference Counts" indicating the frequency of the flag's appearance in the source code—a proxy for the implementation depth and maturity of the feature [book/src/appendix/d-feature-flags.md:3-4]().

## 1. Autonomous Agents & Background Operations

This domain represents the most active area of development, focusing on "Kairos"—the internal codename for a persistent, autonomous agentic system capable of background execution and proactive intervention.

| Flag | Refs | Technical Description |
|:---|:---:|:---|
| `KAIROS` | 84 | Core autonomous assistant mode; enables background ticks and wake-up cycles [book/src/appendix/d-feature-flags.md:17](). |
| `COORDINATOR_MODE` | 32 | Orchestration layer for delegating tasks across multiple sub-agents [book/src/appendix/d-feature-flags.md:15](). |
| `PROACTIVE` | 21 | Enables terminal focus awareness, allowing the agent to act without direct user prompts [book/src/appendix/d-feature-flags.md:24](). |
| `KAIROS_BRIEF` | 17 | Progress reporting mechanism for background tasks [book/src/appendix/d-feature-flags.md:18](). |
| `BG_SESSIONS` | 11 | Management of background sessions (attach/kill/logs) [book/src/appendix/d-feature-flags.md:12](). |
| `AGENT_TRIGGERS` | 11 | Local cron-like scheduling for agent tasks [book/src/appendix/d-feature-flags.md:10](). |
| `VERIFICATION_AGENT`| 4 | Dedicated agent loop for validating task completion [book/src/appendix/d-feature-flags.md:27](). |

### Diagram: Kairos Autonomous Loop Architecture
This diagram illustrates how `KAIROS` and `PROACTIVE` flags bridge the gap between the background runtime and the user's terminal environment.

```mermaid
graph TD
    subgraph "Background Runtime (Code Space)"
        K[feature 'KAIROS'] --> T[TickScheduler]
        T --> AL[AgentLoop]
        AL --> TM[feature 'TEAMMEM']
    end

    subgraph "Terminal Interface (Natural Language Space)"
        U[User Inactive] -- "Focus Change" --> P[feature 'PROACTIVE']
        P --> AL
        AL -- "Status Update" --> KB[feature 'KAIROS_BRIEF']
        KB --> UI[Terminal UI / Notification]
    end

    subgraph "Execution Control"
        AL --> CM[feature 'COORDINATOR_MODE']
        CM --> SA[Sub-Agent Fork]
    end
```
**Sources:** [book/src/appendix/d-feature-flags.md:15-24]()

## 2. Remote Control & Distributed Execution

These flags facilitate "Claude Code Remote" (CCR) and the `BRIDGE_MODE` protocol, allowing the CLI to act as a controller for remote environments or interact via Unix Domain Sockets (UDS).

| Flag | Refs | Technical Description |
|:---|:---:|:---|
| `BRIDGE_MODE` | 14 | The core protocol for remote control and proxying [book/src/appendix/d-feature-flags.md:33](). |
| `UDS_INBOX` | 14 | Unix Domain Socket listener for inter-process communication [book/src/appendix/d-feature-flags.md:41](). |
| `CCR_AUTO_CONNECT` | 3 | Automatic reconnection logic for remote sessions [book/src/appendix/d-feature-flags.md:34](). |
| `DAEMON` | 1 | Background worker process for persistent connectivity [book/src/appendix/d-feature-flags.md:38](). |

**Sources:** [book/src/appendix/d-feature-flags.md:31-42]()

## 3. Context & Performance Optimization

Flags in this domain govern the sophisticated context management system, specifically the `CACHED_MICROCOMPACT` and `TRANSCRIPT_CLASSIFIER` systems which reduce token costs and improve cache hit rates.

| Flag | Refs | Technical Description |
|:---|:---:|:---|
| `TRANSCRIPT_CLASSIFIER`| 69 | High-frequency classifier used in 'auto' mode to determine intent [book/src/appendix/d-feature-flags.md:103](). |
| `BASH_CLASSIFIER` | 33 | Specifically classifies bash commands for safety and intent [book/src/appendix/d-feature-flags.md:71](). |
| `CONTEXT_COLLAPSE` | 16 | Granular management of UI and context window folding [book/src/appendix/d-feature-flags.md:75](). |
| `CACHED_MICROCOMPACT` | 12 | Surgical removal of tool results to maintain prefix cache stability [book/src/appendix/d-feature-flags.md:73](). |
| `PROMPT_CACHE_BREAK_DETECTION` | 9 | Telemetry for identifying what caused a cache miss [book/src/appendix/d-feature-flags.md:79](). |

### Diagram: Context Optimization Data Flow
The relationship between classifiers and the compaction logic gated by feature flags.

```mermaid
graph LR
    subgraph "Input Processing"
        I[User Input] --> TC["feature 'TRANSCRIPT_CLASSIFIER'"]
        TC --> BC["feature 'BASH_CLASSIFIER'"]
    end

    subgraph "Context Management"
        BC --> QL[QueryLoop]
        QL --> CMC["feature 'CACHED_MICROCOMPACT'"]
        CMC --> PC["Prompt Cache"]
        QL --> RC["feature 'REACTIVE_COMPACT'"]
    end

    subgraph "Observability"
        PC --> CBD["feature 'PROMPT_CACHE_BREAK_DETECTION'"]
    end
```
**Sources:** [book/src/appendix/d-feature-flags.md:68-85](), [book/src/appendix/d-feature-flags.md:103]()

## 4. Memory & Knowledge Management

This domain handles the persistence of information across sessions and the discovery of new capabilities via Model Context Protocol (MCP).

| Flag | Refs | Technical Description |
|:---|:---:|:---|
| `TEAMMEM` | 44 | Synchronization of memory across a team or organization [book/src/appendix/d-feature-flags.md:101](). |
| `EXPERIMENTAL_SKILL_SEARCH` | 19 | Remote discovery of skills/tools not currently in local scope [book/src/appendix/d-feature-flags.md:94](). |
| `MCP_SKILLS` | 9 | Dynamic discovery of tools via MCP servers [book/src/appendix/d-feature-flags.md:97](). |
| `EXTRACT_MEMORIES` | 7 | Automated extraction of key-value pairs from conversation history [book/src/appendix/d-feature-flags.md:95](). |

**Sources:** [book/src/appendix/d-feature-flags.md:89-103]()

## 5. Multimedia & Infrastructure

Includes UI enhancements, hardware integration (Voice), and low-level system checks.

| Flag | Refs | Technical Description |
|:---|:---:|:---|
| `CHICAGO_MCP` | 12 | Integration for Anthropic's "Computer Use" (codenamed Chicago) [book/src/appendix/d-feature-flags.md:52](). |
| `VOICE_MODE` | 11 | Streaming Speech-to-Text integration [book/src/appendix/d-feature-flags.md:63](). |
| `COMMIT_ATTRIBUTION` | 11 | Metadata tracking for Git commits generated by the agent [book/src/appendix/d-feature-flags.md:109](). |
| `ANTI_DISTILLATION_CC`| 1 | Protection against model distillation via Claude Code [book/src/appendix/d-feature-flags.md:49](). |

**Sources:** [book/src/appendix/d-feature-flags.md:46-64](), [book/src/appendix/d-feature-flags.md:109-117]()

## Summary of High-Frequency Flags

The following table summarizes the most critical flags that define the current engineering trajectory of the codebase.

| Category | Flag Count | Top Flag (Refs) |
|:---|:---:|:---|
| Autonomous Agents | 19 | `KAIROS` (84) |
| Context Optimization | 16 | `TRANSCRIPT_CLASSIFIER` (69) |
| Memory/Knowledge | 13 | `TEAMMEM` (44) |
| Remote/Distributed | 10 | `BRIDGE_MODE` (14) |
| Multimedia/UI | 17 | `CHICAGO_MCP` (12) |
| Infrastructure | 14 | `COMMIT_ATTRIBUTION` (11) |

**Total Flags: 89** [book/src/appendix/d-feature-flags.md:122-133]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [book/src/appendix/a-file-index.md](book/src/appendix/a-file-index.md)
- [book/src/appendix/b-env-vars.md](book/src/appendix/b-env-vars.md)
- [book/src/appendix/c-glossary.md](book/src/appendix/c-glossary.md)
- [book/src/appendix/d-feature-flags.md](book/src/appendix/d-feature-flags.md)
- [book/src/part7/ch24.md](book/src/part7/ch24.md)
- [book/src/part7/ch25.md](book/src/part7/ch25.md)

</details>



This page provides a comprehensive glossary of codebase-specific terms, jargon, and domain concepts used within the Claude Code `v2.1.88` implementation. Each entry bridges the gap between high-level architectural concepts and the specific files or functions that implement them.

## Core System Concepts

### Agent Loop
The fundamental execution cycle of the AI assistant. It manages the state machine transition from receiving user input to model invocation, tool execution, and determining termination conditions.
*   **Implementation**: Defined as `queryLoop` in [restored-src/src/query.ts:1-500]().
*   **Transitions**: Uses `Continue` or `Terminal` types to decide the next step [restored-src/src/query/transitions.ts:1-50]().

### Harness Engineering (驾驭工程)
The discipline of controlling AI agent behavior through structured prompts, tool constraints, and runtime configurations rather than imperative code logic.
*   **Principle**: "Prompt as Control Plane" — behavior is steered by text in [restored-src/src/constants/prompts.ts:203-226]() and [restored-src/src/constants/systemPromptSections.ts:1-100]().

### Tool System
A collection of 40+ capabilities (e.g., `BashTool`, `FileEditTool`) that the model can invoke.
*   **Contract**: Defined by the `Tool` interface in [restored-src/src/Tool.ts:1-100]().
*   **Defaults**: Uses `TOOL_DEFAULTS` to enforce "Fail-Closed" security [restored-src/src/Tool.ts:748-761]().

---

## Context & Memory Management

### Compaction
The process of summarizing long conversation histories into a concise `<summary>` to free up space in the 200K token context window.
*   **Logic**: Orchestrated in [restored-src/src/services/compact/compact.ts:1-200]().
*   **Trigger**: Managed by `autoCompact.ts` based on the `AUTOCOMPACT_BUFFER_TOKENS` threshold [restored-src/src/services/compact/autoCompact.ts:1-100]().

### Post-Compact Restore
A recovery mechanism that selectively re-injects critical information (like the last 5 files read) into the context after a compaction event to prevent "amnesia."
*   **Limits**: Restores up to 5 files (`POST_COMPACT_MAX_FILES_TO_RESTORE`) [restored-src/src/services/compact/compact.ts:122]().

### Microcompact
A surgical context pruning method that removes specific tool results (often based on age) without shifting the entire prompt prefix, thus maintaining cache stability.
*   **Implementation**: Found in [restored-src/src/services/compact/microCompact.ts:1-100]().

### Token Budget
Pre-defined limits for different types of content within the context window to prevent any single source from exhausting resources.
*   **Constants**: `DEFAULT_MAX_RESULT_SIZE_CHARS` (50K) and `MAX_TOOL_RESULTS_PER_MESSAGE_CHARS` (200K) [restored-src/src/constants/toolLimits.ts:13-49]().

---

## Prompt Caching & Stability

### Dynamic Boundary
A marker used to separate static, globally cacheable system prompt sections from dynamic, session-specific content.
*   **Constant**: `SYSTEM_PROMPT_DYNAMIC_BOUNDARY` [restored-src/src/constants/prompts.ts:114-115]().

### Cache Break Detection
A monitoring subsystem that tracks ~20 fields (hashes of tools, system prompts, etc.) to identify why a prompt cache prefix was invalidated.
*   **Logic**: `checkResponseForCacheBreak()` compares `PreviousState` with current state [restored-src/src/services/api/promptCacheBreakDetection.ts:28-69]().

### Latch (锁存)
A design pattern where a state (like a Beta Header or a session date) is fixed once set for the duration of a session to prevent cache oscillation.
*   **Example**: `afkModeHeaderLatched` in [restored-src/src/services/api/promptCacheBreakDetection.ts:47-48]().

---

## Safety & Permissions

### YOLO Classifier
An autonomous decision-making component that uses a secondary LLM call to approve or deny tool executions when the user is in "Auto" mode.
*   **Implementation**: [restored-src/src/utils/permissions/yoloClassifier.ts:1-150]().

### Graduated Autonomy
A permission model that scales from manual confirmation (`default`) to full automation (`auto`), with built-in safety valves.
*   **Denial Tracking**: Reverts to manual mode if the classifier denies too many requests [restored-src/src/utils/permissions/denialTracking.ts:12-15]().

### Fail-Closed
A security philosophy where the system defaults to the most restrictive state (e.g., tools are not concurrency-safe by default).
*   **Code**: `isConcurrencySafe` defaults to `false` in `TOOL_DEFAULTS` [restored-src/src/Tool.ts:96-101]().

---

## Technical Architecture Diagrams

### System Architecture: Natural Language to Code Entities
This diagram illustrates how high-level "Harness" concepts map to specific TypeScript classes and files in the repository.

Title: Harness Architecture Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Intent/Policy)"
        A["System Prompt Sections"]
        B["Tool Instructions"]
        C["Safety Rules"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["constants/systemPromptSections.ts"]
        B1["tools/BashTool/prompt.ts"]
        C1["utils/permissions/yoloClassifier.ts"]
        D1["query.ts (queryLoop)"]
    end

    A -->|"Defines behavior"| A1
    B -->|"Micro-harness"| B1
    C -->|"Automated approval"| C1
    D1 -->|"Orchestrates"| A1
    D1 -->|"Invokes"| B1
    C1 -->|"Gates"| D1
```
Sources: [restored-src/src/constants/systemPromptSections.ts:1-50](), [restored-src/src/query.ts:1-100](), [restored-src/src/utils/permissions/yoloClassifier.ts:1-50]()

### Tool Execution Lifecycle
This diagram shows the data flow from a model's tool call request to the final UI rendering, highlighting key orchestration components.

Title: Tool Execution Pipeline
```mermaid
sequenceDiagram
    participant M as "Claude Model"
    participant Q as "query.ts (queryLoop)"
    participant O as "toolOrchestration.ts"
    participant E as "toolExecution.ts"
    participant S as "toolResultStorage.ts"

    M->>Q: "tool_use" request
    Q->>O: partitionToolCalls()
    Note over O: "Checks isConcurrencySafe"
    O->>E: runTool()
    E->>E: validate() & permission check
    alt "Result > 50K chars"
        E->>S: storeResult()
        S-->>E: "disk_path + preview"
    else "Normal Result"
        E-->>O: "raw_output"
    end
    O-->>Q: "Final tool_results"
    Q-->>M: "Next turn input"
```
Sources: [restored-src/src/services/tools/toolOrchestration.ts:91-116](), [restored-src/src/services/tools/toolExecution.ts:1-100](), [restored-src/src/utils/toolResultStorage.ts:1-50]()

---

## Feature Flags & Subsystems

| Term | Flag / Symbol | Description |
| :--- | :--- | :--- |
| **KAIROS** | `KAIROS` | The core autonomous agent background system [restored-src/src/appendix/d-feature-flags.md:17](). |
| **Skill** | `SkillTool` | A reusable prompt template injected into context [restored-src/src/tools/SkillTool/prompt.ts:1-50](). |
| **MCP** | `CHICAGO_MCP` | Model Context Protocol integration for "Computer Use" [restored-src/src/appendix/d-feature-flags.md:52](). |
| **DCE** | `feature()` | Dead Code Elimination via Bun's compile-time flag evaluation [restored-src/src/appendix/c-glossary.md:21](). |
| **Circuit Breaker** | `MAX_CONSECUTIVE_AUTOCOMPACT_FAILURES` | Stops a failing loop after 3 attempts [restored-src/src/services/compact/autoCompact.ts:70](). |

Sources: [restored-src/src/appendix/c-glossary.md:1-32](), [restored-src/src/appendix/d-feature-flags.md:1-133](), [restored-src/src/services/compact/autoCompact.ts:70](), [restored-src/src/Tool.ts:748-761]()