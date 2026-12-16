<!-- source: DeepWiki mcp.deepwiki.com · repo ZhangHanDong/harness-engineering-from-cc-to-ai-coding · page 1 Project Overview · fetched 2026-11-13 -->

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

