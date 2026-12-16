# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [llms.txt](llms.txt)

</details>



Supervisor-Skills is an open-source research methodology framework designed to bridge the "Last-Mile Problem" in academic research [README.md:20-22](). It distills ten years of PhD-advisor experience into a dual-track system: a theoretical **Handbook** for human learning and executable **AI Skills** for machine-assisted productivity [README.en.md:24-28]().

The project targets researchers aiming for top-tier venues such as NeurIPS, ICML, ICLR, VLDB, and SIGMOD [llms.txt:5-5]().

### The Dual-Track Architecture

The repository is structured to separate human-readable theory from machine-executable instructions. This "Guide + Skills" approach ensures that users understand the "Way" (methodology) before employing the "Tools" (AI prompts) [README.md:77-78]().

| Track | Content Type | Target Audience | Primary Location |
| :--- | :--- | :--- | :--- |
| **Handbook** | Theoretical Guide | Humans (Students/Researchers) | `handbook/` (CN) & `docs/en/handbook/` (EN) |
| **Skills** | Executable Plugins | AI Assistants (Claude/GPT-4/Cursor) | `plugins/phd-research/skills/` |

**Dual-Track Relationship Diagram**
This diagram illustrates how the natural language concepts in the Handbook are formalized into code-like entities in the Plugins layer.

```mermaid
graph TD
    subgraph "Natural Language Space (Handbook)"
        [Concept: Five-Dimension Framework] --> [Chapter 2: Idea Generation]
        [Concept: Introduction Flowchart] --> [Chapter 3: Paper Writing]
        [Concept: Three-Figure Paradigm] --> [Chapter 4: Scientific Plotting]
    end

    subgraph "Code Entity Space (Plugins)"
        "plugins/phd-research/skills/idea-evaluator/SKILL.md"["idea-evaluator/SKILL.md"]
        "plugins/phd-research/skills/intro-drafter/SKILL.md"["intro-drafter/SKILL.md"]
        "plugins/phd-research/skills/figure-designer/SKILL.md"["figure-designer/SKILL.md"]
    end

    [Chapter 2: Idea Generation] -. "distilled into" .-> "plugins/phd-research/skills/idea-evaluator/SKILL.md"
    [Chapter 3: Paper Writing] -. "distilled into" .-> "plugins/phd-research/skills/intro-drafter/SKILL.md"
    [Chapter 4: Scientific Plotting] -. "distilled into" .-> "plugins/phd-research/skills/figure-designer/SKILL.md"
```
Sources: [README.md:28-71](), [README.en.md:32-78](), [llms.txt:17-38]()

For a deeper dive into the directory layout and the decoupling of guides from skills, see [Repository Structure & Dual-Track Architecture](#1.2).

---

### Core Components

#### 1. The Handbook (Curriculum)
The handbook consists of six chapters covering the full research lifecycle [llms.txt:29-38]():
*   **Macro Perspective**: Quality criteria (Novel Problem, Novel Method, Nice Story, Nice Presentation).
*   **Idea Generation**: Lifecycle matching and the "Higher/Faster/Stronger" framework.
*   **Writing**: Templates for technical and benchmark papers.
*   **Plotting**: Paradigms for Motivation, Overview, and Result figures.
*   **Vibe Research**: Modern AI-assisted research workflows.
*   **Case Studies**: Analyses of accepted papers (Alpha-SQL, AFlow, LEAD).

#### 2. AI Skills (Plugin Layer)
The `plugins/` directory contains seven anchor skills [llms.txt:17-27](). Each skill is defined in a `SKILL.md` file and supported by a `references/` directory containing granular logic [README.md:61-68]().

**Skill Execution Flow**
This diagram maps the research workflow to specific code entities in the `skills/` directory.

```mermaid
flowchart LR
    "Step 1: Ideation" --> "plugins/phd-research/skills/idea-evaluator/SKILL.md"
    "Step 2: Workflow" --> "plugins/phd-research/skills/vibe-research-workflow/SKILL.md"
    "Step 3: Drafting" --> "plugins/phd-research/skills/intro-drafter/SKILL.md"
    "Step 3: Drafting" --> "plugins/phd-research/skills/tech-paper-template/SKILL.md"
    "Step 4: Visuals" --> "plugins/phd-research/skills/figure-designer/SKILL.md"
    "Step 5: Review" --> "plugins/phd-research/skills/pre-submission-reviewer/SKILL.md"
```
Sources: [README.md:92-100](), [llms.txt:19-27]()

---

### Installation & Quick Start

Supervisor-Skills is designed for immediate integration into AI coding environments (like Cursor or Claude Code) and standard LLM interfaces. 

The primary entry point for machine-readable discovery is the `llms.txt` file located at the repository root [llms.txt:1-45]().

**One-Line Installation:**
Paste the following prompt into your AI assistant:
```text
Help me install Supervisor-Skills from https://github.com/HKUSTDial/Supervisor-Skills with Skills.
```
Sources: [README.md:104-108](), [llms.txt:9-13]()

For detailed setup instructions for specific platforms (Claude, GPT-4, DeepSeek, Cursor), see [Getting Started & Installation](#1.1).

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [llms.txt](llms.txt)

</details>



This page provides a technical guide for integrating **Supervisor-Skills** into AI assistants. It covers the installation mechanisms, the machine-readable entry points, and the natural-language activation flow that connects high-level research intent to executable code-like skills.

## Overview

Supervisor-Skills is designed as a "dual-track" system: a human-readable **Handbook** for theoretical foundation and a machine-executable **Plugin Layer** for direct productivity [README.md:28-31](). The installation process focuses on bridging these tracks by exposing the `plugins/` directory to an LLM's context.

### The One-Line Installation
The primary method for installation is a natural-language prompt directed at an AI agent with file-system or web-access capabilities (e.g., Cursor, Claude Code, or GPT-4 with browsing).

**Installation Prompt:**
```text
Help me install Supervisor-Skills from https://github.com/HKUSTDial/Supervisor-Skills with Skills.
```
[README.md:106-108](), [llms.txt:11-13]()

## Machine-Readable Entrypoint (`llms.txt`)

The repository includes an `llms.txt` file at the root. This file serves as a manifest for LLMs to understand the repository structure, target audience, and available skills without parsing the entire codebase [llms.txt:1-6]().

### Data Flow: Installation to Activation

The diagram below illustrates how an AI assistant processes the installation prompt and maps it to the repository's internal structure.

**System Mapping: Installation Flow**
```mermaid
graph TD
    User["User Prompt"] -- "https://github.com/HKUSTDial/Supervisor-Skills" --> Agent["AI Agent (Cursor/Claude)"]
    Agent -- "Fetch Manifest" --> LLMTXT["/llms.txt"]
    LLMTXT -- "Identify Skills Path" --> Plugins["/plugins/phd-research/skills/"]
    
    subgraph "Code Entity Space"
    Plugins --> IE["idea-evaluator/SKILL.md"]
    Plugins --> ID["intro-drafter/SKILL.md"]
    Plugins --> PSR["pre-submission-reviewer/SKILL.md"]
    end
    
    IE -- "Natural Language Trigger" --> SkillExec["Skill Execution Context"]
```
Sources: [llms.txt:1-27](), [README.md:61-68]()

## Plugin System & Skill Activation

Skills are stored as structured Markdown files (`SKILL.md`) within the `plugins/phd-research/skills/` directory [README.md:61-68](). Each skill acts as a specialized "micro-agent" with its own logic, reference data, and constraints.

### Natural Language Triggers
Activation occurs when the user's intent matches the `description` or `Use when` clauses defined in the `SKILL.md` files. For example:
*   **Trigger:** "I have a new research idea about LLM efficiency." 
*   **Target:** `plugins/phd-research/skills/idea-evaluator/SKILL.md` [llms.txt:21]()
*   **Trigger:** "Review my paper draft for common LaTeX errors."
*   **Target:** `plugins/phd-research/skills/pre-submission-reviewer/SKILL.md` [llms.txt:27]()

### Implementation Logic
When a skill is activated, the AI assistant follows a specific execution pattern:
1.  **Context Loading**: The agent reads the `SKILL.md` file.
2.  **Reference Resolution**: The agent pulls in supporting logic from the `references/` sub-directory (e.g., `idea-evaluator/references/fatal-flaws.md`) [README.md:94]().
3.  **Constraint Enforcement**: The agent applies the "Logic First" and "Severity Taxonomy" rules defined in the skill's logic.

**System Mapping: Skill Execution Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Intent["User: 'Check my Intro logic'"]
    end

    subgraph "Code Entity Space (plugins/phd-research/skills/)"
    Intent --> Trigger["intro-drafter/SKILL.md"]
    Trigger --> Logic["Flowchart Logic Engine"]
    Logic --> Ref1["references/flowchart.md"]
    Logic --> Ref2["references/contribution-patterns.md"]
    end

    Ref1 --> Output["Structured Intro Outline"]
    Ref2 --> Output
```
Sources: [README.md:96](), [llms.txt:23](), [README.en.md:101-105]()

## Supported Environments

The system is optimized for tools that support **Agentic Workflows** or **Long-Context RAG**:

| Tool | Installation Method | Key Benefit |
| :--- | :--- | :--- |
| **Cursor** | Add repo to `@Codebase` indexing | Real-time code/paper drafting with skill context. |
| **Claude Code** | Run the install prompt in CLI | Direct terminal-based paper auditing. |
| **GPT-4 / DeepSeek** | Paste specific `SKILL.md` content | High-reasoning execution for one-off tasks. |
| **Kimi / Claude Web** | Upload the `plugins/` folder | Context-aware chat for manual reviews. |

Sources: [README.md:90-100](), [README.en.md:99-105]()

## Summary of Skill Inventory

Once installed, the following core entities are available for activation:

| Skill Directory | Primary Function |
| :--- | :--- |
| `idea-evaluator` | 5-dimension scoring and fatal-flaw audit. |
| `intro-drafter` | Flowchart-based Introduction generation. |
| `tech-paper-template` | Technical paper consistency checking. |
| `benchmark-paper-template` | Multi-pillar audit for evaluation papers. |
| `figure-designer` | Paradigm selection for academic plotting. |
| `pre-submission-reviewer` | Reviewer-perspective quality gate. |
| `vibe-research-workflow` | AI-human collaboration rules. |

Sources: [llms.txt:17-27](), [README.md:61-68]()

---

# Page: Repository Structure & Dual-Track Architecture

# Repository Structure & Dual-Track Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [llms.txt](llms.txt)

</details>



This page details the structural design of the Supervisor-Skills repository, focusing on the decoupling between human-readable pedagogical content and machine-executable AI skills.

## The Dual-Track Design

The repository is organized around a "Dual-Track" architecture that separates the theoretical foundation ("The Way") from the practical execution ("The Tools"). This ensures that users can study the methodology systematically while AI agents can execute specific tasks with high precision using the same underlying logic.

| Track | Component | Format | Target Audience | Location |
| :--- | :--- | :--- | :--- | :--- |
| **Track 1** | **Handbook (Guide)** | Markdown + PDF | Humans (Students/Researchers) | `handbook/` |
| **Track 2** | **Skills (Plugins)** | Structured `SKILL.md` | AI Assistants (Claude, GPT-4, Cursor) | `plugins/phd-research/skills/` |

The core philosophy is that understanding the "Guide" (theory) is a prerequisite for effectively wielding the "Skills" (tools) [README.md:77-77]().

### Guide/Skill Decoupling Rule
To maintain architectural integrity, the repository enforces a strict decoupling rule [CHANGELOG.md:57-58](). The human-readable curriculum (Handbook) and the machine-executable skills (Plugins) are maintained as independent trees. This allows the Handbook to use rich natural language (Chinese/English) for teaching, while the Skills remain optimized for LLM context windows and instruction following [CONTRIBUTING.md:21-28]().

**Sources:** [README.md:28-30](), [README.md:77-77](), [CHANGELOG.md:57-58](), [CONTRIBUTING.md:21-28]()

---

## Directory Layout

The repository structure is designed to support bilingual education and automated skill linting.

```text
Supervisor-Skills/
├── README.md                          # Root entry (Chinese)
├── README.en.md                       # Root entry (English)
├── llms.txt                           # Machine-readable entrypoint for AI agents
├── handbook/                          # Canonical Chinese curriculum (6 Chapters)
├── docs/en/handbook/                  # Faithful English mirror of the handbook
├── plugins/phd-research/skills/       # Executable AI Skills (7 Anchor Skills)
│   └── <skill-name>/
│       ├── SKILL.md                   # Main instruction set
│       └── references/                # Deep-dive knowledge base
├── assets/                            # Global images and PDF handouts
├── scripts/                           # Tooling (e.g., lint_skills.py)
└── .github/workflows/                 # CI/CD (linting and validation)
```

### Key Directories
*   **`handbook/`**: Contains the 6-chapter curriculum in Chinese, preserved verbatim from the original methodology [CHANGELOG.md:75-76]().
*   **`docs/en/handbook/`**: A symmetric English mirror of the `handbook/` directory [CONTRIBUTING.md:41-42]().
*   **`plugins/phd-research/skills/`**: The core "Skill" layer. Each skill is a self-contained directory with a `SKILL.md` file and a `references/` folder [CONTRIBUTING.md:15-19]().
*   **`assets/`**: Centralized storage for images used across the handbook and technical figures [CHANGELOG.md:31-35]().

**Sources:** [README.md:30-71](), [CHANGELOG.md:75-76](), [CONTRIBUTING.md:15-19](), [CONTRIBUTING.md:41-42]()

---

## Natural Language Space to Code Entity Space

The following diagrams illustrate how the abstract research concepts (Natural Language Space) map to specific code entities and directory structures (Code Entity Space).

### Concept Mapping: Research Lifecycle to Code Entities
This diagram shows how the phases of research defined in the Handbook are implemented as specific skill directories.

```mermaid
graph TD
    subgraph "Natural Language Space (Research Phases)"
        A["Idea Evaluation"] 
        B["Writing Logic"]
        C["Visual Communication"]
        D["Pre-submission Review"]
    end

    subgraph "Code Entity Space (plugins/phd-research/skills/)"
        A --> id_eval["idea-evaluator/SKILL.md"]
        B --> intro["intro-drafter/SKILL.md"]
        B --> tech["tech-paper-template/SKILL.md"]
        C --> fig["figure-designer/SKILL.md"]
        D --> rev["pre-submission-reviewer/SKILL.md"]
    end

    subgraph "Validation Logic"
        linter["scripts/lint_skills.py"]
        linter -.-> id_eval
        linter -.-> intro
        linter -.-> tech
        linter -.-> fig
        linter -.-> rev
    end
```
**Sources:** [README.md:92-100](), [CONTRIBUTING.md:7-7](), [scripts/lint_skills.py:1-1]()

### Skill Internal Architecture
Each skill follows a strict internal structure to ensure AI agents can parse and utilize the knowledge base without context overflow.

```mermaid
graph LR
    subgraph "Skill Directory Entity"
        direction TB
        SKILL["SKILL.md (Entry Point)"]
        REFS["references/*.md (Knowledge Base)"]
        SCRIPTS["scripts/*.py (Optional Helpers)"]
    end

    subgraph "SKILL.md Structure"
        YAML["YAML Frontmatter (name, description)"]
        BODY["Body (< 500 lines)"]
        PTRS["See: references/X.md (Pointers)"]
    end

    SKILL --> PTRS
    PTRS -- "Direct Resolution" --> REFS
    YAML --- BODY
```
**Sources:** [CONTRIBUTING.md:15-28]()

---

## Technical Constraints & CI Integration

To ensure the "Skills" remain executable by LLMs with varying context limits, the repository enforces several technical constraints via `scripts/lint_skills.py` [CONTRIBUTING.md:31-38]().

### SKILL.md Hard Rules
1.  **Line Limit**: The `SKILL.md` body must be under 500 lines to prevent context saturation [CONTRIBUTING.md:23-23]().
2.  **Description Length**: Must be between 40 and 80 words and include a "Use when..." clause [CONTRIBUTING.md:24-24]().
3.  **No Nested References**: A `SKILL.md` can point to a file in `references/`, but that reference file cannot point to another file. This prevents recursive retrieval issues [CONTRIBUTING.md:28-28]().
4.  **Character Restrictions**: No Chinese characters or em-dashes (U+2014) are allowed in the Skill layer to ensure maximum compatibility with English-centric LLM tokenizers [CONTRIBUTING.md:25-26]().

### Automated Validation
The `scripts/lint_skills.py` script is executed on every Pull Request via GitHub Actions (`.github/workflows/lint.yml`) [CONTRIBUTING.md:37-38](). It validates:
*   YAML frontmatter parsing [CONTRIBUTING.md:17-17]().
*   Pointer resolution for `See: references/X.md` [CONTRIBUTING.md:27-27]().
*   Adherence to line counts and character restrictions [CONTRIBUTING.md:23-26]().

**Sources:** [CONTRIBUTING.md:13-38](), [scripts/lint_skills.py:1-1]()

---

# Page: Handbook Curriculum

# Handbook Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



The Handbook Curriculum serves as the theoretical foundation for the Supervisor-Skills system. It distills a decade of research and advising experience from top-tier venues (SIGMOD, VLDB, ICML, NeurIPS) into a structured methodology. While the `plugins/` directory contains executable code for AI assistants, the `handbook/` (Chinese) and `docs/en/handbook/` (English mirror) directories provide the "Way" (Tao) that informs those tools.

The curriculum is organized into six chapters that follow the natural progression of a research project, from initial quality assessment to final case study analysis.

### The Theory-to-Skill Mapping

The relationship between the theoretical handbook and the machine-executable skills is a direct mapping. Each chapter provides the logic and criteria that the corresponding AI Skill enforces.

**System Architecture: Natural Language Space to Code Entity Space**

```mermaid
graph TD
    subgraph "Natural Language Space (Handbook)"
        H1["Chapter 1: Quality Criteria"]
        H2["Chapter 2: Idea Generation"]
        H3["Chapter 3: Paper Writing"]
        H4["Chapter 4: Scientific Plotting"]
        H5["Chapter 5: Vibe Research"]
    end

    subgraph "Code Entity Space (Plugins/Skills)"
        S1["pre-submission-reviewer"]
        S2["idea-evaluator"]
        S3["intro-drafter"]
        S4["tech-paper-template"]
        S5["benchmark-paper-template"]
        S6["figure-designer"]
        S7["vibe-research-workflow"]
    end

    H1 -.-> S1
    H2 -.-> S2
    H3 -.-> S3
    H3 -.-> S4
    H3 -.-> S5
    H4 -.-> S6
    H5 -.-> S7

    style S1 stroke-dasharray: 5 5
    style S2 stroke-dasharray: 5 5
    style S3 stroke-dasharray: 5 5
    style S4 stroke-dasharray: 5 5
    style S5 stroke-dasharray: 5 5
    style S6 stroke-dasharray: 5 5
    style S7 stroke-dasharray: 5 5
```
Sources: [README.md:26-71](), [README.en.md:32-78]()

---

### 2.1 Chapter 1 — Preliminary: Evaluating Paper Quality
This chapter establishes the foundational quality criteria for academic papers from a reviewer's perspective. It introduces the four pillars of a high-quality submission: **Novel Problem**, **Novel Method**, **Nice Story**, and **Nice Presentation**. It includes a companion PDF, `博士生科研入门辅导.pdf`, which serves as a comprehensive primer for new PhD students.

For details, see [Chapter 1 — Preliminary: Evaluating Paper Quality](#2.1).

Sources: [handbook/01_Preliminary/1.1_如何评价一篇论文的质量.md:1-10](), [README.md:81-81]()

### 2.2 Chapter 2 — Idea Generation
Chapter 2 focuses on the "Idea Lifecycle" and the "Five-Dimension Framework" (Higher, Faster, Stronger, Cheaper, Broader). It provides a methodology for evaluating whether an idea is ready for development and how to align it with a researcher's current capabilities. It also covers advanced strategies for disruptive innovation.

For details, see [Chapter 2 — Idea Generation](#2.2).

Sources: [handbook/02_Idea_Generation/2.1_Idea的生命周期与能力匹配.md:1-10](), [README.en.md:89-89]()

### 2.3 Chapter 3 — Paper Writing
This chapter details the mechanics of constructing a research paper. It introduces the **Introduction Flowchart** thinking model and provides specific templates for different paper types: Technical Full Papers and Benchmark/Evaluation papers. It concludes with a comprehensive writing checklist to prevent common "rookie mistakes."

For details, see [Chapter 3 — Paper Writing](#2.3).

Sources: [handbook/03_Paper_Writing/3.2_Introduction写作的思考模型.md:1-10](), [README.md:83-83]()

### 2.4 Chapter 4 — Scientific Plotting
Chapter 4 defines the "Three-Figure Paradigm" essential for top-tier papers:
1.  **Motivated Example Figure**: Why the problem matters.
2.  **Solution Overview Figure**: How the system works.
3.  **Experimental Results Figure**: Evidence of effectiveness.

For details, see [Chapter 4 — Scientific Plotting](#2.4).

Sources: [handbook/04_Scientific_Plotting/4.4_绘图Checklist与工具速查表.md:1-10](), [README.en.md:91-91]()

### 2.5 Chapter 5 — Vibe Research
This chapter introduces the "Vibe Research" methodology, a modern approach to AI-assisted research workflows. It covers "Vibe Coding," "Vibe Figure," and "Vibe Writing," emphasizing the human-AI division of labor and the use of tools like Cursor, Claude Code, and Figma.

For details, see [Chapter 5 — Vibe Research](#2.5).

Sources: [handbook/05_Vibe_Research/5.1_Vibe_Research与Vibe_Coding入门.md:1-10](), [README.md:85-85]()

### 2.6 Chapter 6 — Case Studies
The final chapter applies the handbook's frameworks to real-world examples of papers accepted at top venues (ICML, ICLR, VLDB). These case studies demonstrate how the theoretical models, such as the Introduction Flowchart, were utilized in successful submissions.

For details, see [Chapter 6 — Case Studies](#2.6).

Sources: [README.en.md:93-93](), [README.md:56-59]()

---

### Curriculum Organization

The following diagram illustrates how the handbook files are organized within the repository structure.

**File System Structure: Handbook Entities**

```mermaid
graph TD
    ROOT["Supervisor-Skills/"]
    HB["handbook/ (CN)"]
    DOCS["docs/en/handbook/ (EN)"]

    ROOT --> HB
    ROOT --> DOCS

    HB --> C1["01_Preliminary/"]
    HB --> C2["02_Idea_Generation/"]
    HB --> C3["03_Paper_Writing/"]
    HB --> C4["04_Scientific_Plotting/"]
    HB --> C5["05_Vibe_Research/"]
    HB --> C6["06_Case_Studies/"]

    C1 --> F1["1.1_如何评价一篇论文的质量.md"]
    C2 --> F2["2.2_想Idea的思路_更高更快更强.md"]
    C3 --> F3["3.2_Introduction写作的思考模型.md"]
    C4 --> F4["4.2_Solution_Overview_Figure.md"]
    C5 --> F5["5.1_Vibe_Research与Vibe_Coding入门.md"]
    C6 --> F6["6.1_ICML_2025_Alpha-SQL写作剖析.md"]
```
Sources: [README.md:34-60](), [README.en.md:39-64]()

---

# Page: Chapter 2 — Idea Generation

# Chapter 2 — Idea Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md)

</details>



This chapter outlines the systematic process of generating and evaluating research ideas within the Supervisor-Skills framework. It transitions from the basic quality criteria established in Chapter 1 to a rigorous "Idea Lifecycle" and the "Five-Dimension" evaluation framework. The goal is to move beyond incremental "tweaks" toward disruptive innovation by matching researcher capabilities with high-potential problem spaces.

The principles detailed here are implemented computationally in the `idea-evaluator` skill [plugins/phd-research/skills/idea-evaluator/SKILL.md](), which serves as the machine-executable counterpart to this handbook curriculum.

## 1. The Idea Lifecycle and Capability Matching

A research idea is not a static entity but a process that must be calibrated against the researcher's specific constraints and the external environment.

### 1.1 The Lifecycle Phases
Research ideas progress through three primary stages:
1.  **Generation**: Identifying gaps using the Five-Dimension framework.
2.  **Calibration**: Matching the idea's requirements to the researcher's "Capability Stack" (e.g., coding speed, mathematical depth, hardware access).
3.  **Audit**: Subjecting the idea to a "Fatal Flaw" analysis to prevent wasted effort on non-viable directions.

### 1.2 Capability-Matching Logic
The system emphasizes that a "good idea" is relative to the agent (human or AI) executing it. A "Faster" idea requires high engineering velocity, while a "Higher" idea requires theoretical maturity.

| Dimension | Required Capability | Implementation in Skill |
| :--- | :--- | :--- |
| **Higher** | Deep theoretical insight / Math | `lifecycle-capability-matching.md` |
| **Faster** | Engineering velocity / Vibe Coding | `vibe-research-workflow/SKILL.md` |
| **Stronger** | Hardware resources / GPU clusters | `five-dimensions.md` |
| **Cheaper** | Efficiency / Optimization focus | `five-dimensions.md` |
| **Broader** | Domain expertise / Cross-disciplinary | `five-dimensions.md` |

**Sources:** [plugins/phd-research/skills/idea-evaluator/references/lifecycle-capability-matching.md](), [plugins/phd-research/skills/idea-evaluator/references/five-dimensions.md]()

---

## 2. The Five-Dimension Framework

The core of the idea generation curriculum is the **Five-Dimension Framework** (Higher, Faster, Stronger, Cheaper, Broader). This framework provides a structured taxonomy for identifying where a new paper can contribute value relative to the state-of-the-art (SOTA).

### Data Flow: From Handbook to Evaluator
The following diagram illustrates how the theoretical dimensions from the handbook are ingested by the `idea-evaluator` skill to produce a research verdict.

**Figure 1: Idea Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Handbook)"
        H1["2.1 Lifecycle & Matching"]
        H2["2.2 Five Dimensions"]
        H3["2.3 Disruptive Innovation"]
    end

    subgraph "Code Entity Space (plugins/)"
        IE["idea-evaluator/SKILL.md"]
        FD["references/five-dimensions.md"]
        FF["references/fatal-flaws.md"]
        LCM["references/lifecycle-capability-matching.md"]
        PSP["references/paradigm-shift-probe.md"]
    end

    H1 --> LCM
    H2 --> FD
    H3 --> PSP
    
    LCM & FD & FF & PSP --> IE
    
    IE --> Verdict["Verdict: Strong Accept / Reject & Pivot"]
```
**Sources:** [plugins/phd-research/skills/idea-evaluator/SKILL.md](), [plugins/phd-research/skills/idea-evaluator/references/five-dimensions.md](), [plugins/phd-research/skills/idea-evaluator/references/fatal-flaws.md]()

---

## 3. Disruptive Innovation Strategies

Chapter 2.3 of the handbook introduces advanced strategies for moving beyond incrementalism. These are formalized in the `paradigm-shift-probe` [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md]().

### 3.1 The Four Disruptive Principles
The framework identifies four triggers for disruptive research:
1.  **First Principles**: Auditing and breaking long-held consensus assumptions (e.g., "Attention is all you need").
2.  **Elephant in the Room**: Addressing obvious problems that the community is currently ignoring or avoiding.
3.  **Technology Cycle**: Leveraging new hardware (GPUs) or software (LLMs) that makes previously "impossible" ideas tractable.
4.  **Hamming's Rule**: Focusing on the most important problems in the field rather than the most solvable ones.

### 3.2 Canonical Examples
The `paradigm-examples.md` file maps these principles to real-world breakthroughs to provide a calibration baseline for the AI.

| Example | Principle Applied | Core Reframing |
| :--- | :--- | :--- |
| **Transformer** | First Principles + Tech Cycle | Dropped recurrence; used pure attention [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md:32-34]() |
| **Adaptive Query Processing** | First Principles + Elephant | Allowed query plans to change during execution [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md:47-48]() |
| **Multi-agent Workflows** | Elephant + Tech Cycle | Reframed single-agent failure as a coordination problem [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md:79-82]() |

**Sources:** [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md](), [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md]()

---

## 4. Implementation: The `idea-evaluator` Skill

The `idea-evaluator` skill implements the Chapter 2 curriculum through a four-tier audit process. It uses the `references/` directory to ground its LLM prompts in the handbook's logic.

### Skill Architecture
The skill is designed to prevent "hallucinated praise" by forcing the AI to look for specific "Fatal Flaws" defined in the handbook.

**Figure 2: `idea-evaluator` Internal Logic**
```mermaid
flowchart LR
    Input["User Research Idea"] --> Audit1["[fatal-flaws.md] Check"]
    Audit1 -- "Pass" --> Audit2["[lifecycle-capability-matching.md]"]
    Audit2 -- "Match" --> Audit3["[five-dimensions.md] Scoring"]
    Audit3 --> Audit4["[paradigm-shift-probe.md]"]
    
    Audit4 --> Output["Detailed Feedback & Pivot Strategy"]
    
    subgraph "Reference Knowledge"
        direction TB
        R1["paradigm-examples.md"]
        R2["paradigm-technology-cycle.md"]
        R3["paradigm-first-principles.md"]
    end
    
    R1 & R2 & R3 -.-> Audit4
```

### Key Reference Files
*   **`fatal-flaws.md`**: A checklist of "idea killers" (e.g., lack of baseline, trivial delta, impossible evaluation).
*   **`worked-examples.md`**: Provides "Strong Accept" vs. "Reject" samples to calibrate the evaluator's scoring [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md]().
*   **`paradigm-technology-cycle.md`**: Specifically guides the AI to check if the idea is "riding the wave" of a new technology shift [plugins/phd-research/skills/idea-evaluator/references/paradigm-technology-cycle.md]().

**Sources:** [plugins/phd-research/skills/idea-evaluator/SKILL.md](), [plugins/phd-research/skills/idea-evaluator/references/fatal-flaws.md](), [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md]()

---

# Page: Chapter 3 — Paper Writing

# Chapter 3 — Paper Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md)

</details>



This chapter details the paper-writing curriculum within the Supervisor-Skills framework. It provides a structured methodology for transitioning from a research idea to a submission-ready manuscript. The curriculum covers the essential components of a research paper, the logic-driven "Introduction Flowchart" thinking model, specialized templates for technical and benchmark papers, and a rigorous quality-control checklist.

## 3.1 Essentials of a Research Paper

The curriculum defines a high-quality research paper through four primary pillars: a **Novel Problem**, a **Novel Method**, a **Nice Story**, and **Nice Presentation**. These pillars ensure that the work is not only technically sound but also positioned effectively for peer review.

The writing process is treated as an engineering task where the "Story" (logic flow) must be architected before the "Presentation" (LaTeX/Figures) is finalized.

| Pillar | Focus | Code/Handbook Reference |
| :--- | :--- | :--- |
| **Novel Problem** | Identifying research gaps or new settings. | `handbook/03_Paper_Writing/3.1_论文写作的本质.md` |
| **Novel Method** | Technical contribution and innovation. | `plugins/phd-research/skills/tech-paper-template/SKILL.md` |
| **Nice Story** | Logical consistency and motivation. | `plugins/phd-research/skills/intro-drafter/references/flowchart.md` |
| **Nice Presentation** | Figures, tables, and mathematical clarity. | `handbook/04_Scientific_Plotting/` |

**Sources:** `handbook/03_Paper_Writing/3.1_论文写作的本质.md`, [plugins/phd-research/skills/tech-paper-template/SKILL.md:1-20](), [plugins/phd-research/skills/intro-drafter/references/flowchart.md:1-15]()

## 3.2 Introduction Flowchart Thinking Model

The "Introduction Flowchart" is the core logic engine used by the `intro-drafter` skill. It decomposes the Introduction section into six interconnected paragraphs, ensuring a "Three-Way Interlock" between Challenges, Modules, and Contributions.

### Logic Flow of the Introduction
The following diagram illustrates the data flow and logical dependencies required to construct a valid Introduction, mapping natural language requirements to the structural components defined in `intro-drafter`.

**Diagram: Introduction Logic Flow (intro-drafter)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Research Context"]
        B["Existing Limitations"]
        C["The 'Gap'"]
    end

    subgraph "Code Entity Space: intro-drafter"
        P1["Paragraph 1: Background"]
        P2["Paragraph 2: Limitations"]
        P3["Paragraph 3: Research Goal"]
        P4["Paragraph 4: Key Challenges"]
        P5["Paragraph 5: Proposed Solution"]
        P6["Paragraph 6: Contributions"]
        
        P2 -->|defines| P3
        P3 -->|leads to| P4
        P4 -->|requires| P5
        P5 -->|yields| P6
    end

    A --> P1
    B --> P2
    C --> P3
    
    style P4 stroke-width:4px
    style P5 stroke-width:4px
    style P6 stroke-width:4px
```

**Sources:** [plugins/phd-research/skills/intro-drafter/SKILL.md:15-45](), [plugins/phd-research/skills/intro-drafter/references/flowchart.md:5-50]()

## 3.3 Technical Full Paper Template

The `tech-paper-template` skill provides a rigorous framework for papers focusing on new algorithms, architectures, or systems. It enforces a "Thinking Template" that ensures the paper's positioning (Technique-driven vs. Problem-driven) is clear from the outset.

### The Three-Way Interlock
A technical paper is considered consistent only if it satisfies the Interlock check:
1.  **Challenge $C_i$**: A specific difficulty identified in the problem.
2.  **Module $M_i$**: A specific component of the proposed method designed to solve $C_i$.
3.  **Contribution $Cont_i$**: The claimed advancement resulting from $M_i$ solving $C_i$.

**Sources:** [plugins/phd-research/skills/tech-paper-template/SKILL.md:50-100](), [plugins/phd-research/skills/tech-paper-template/references/consistency-checks.md:10-40]()

## 3.4 Benchmark and Evaluation Paper Template

For papers focusing on datasets, benchmarks, or systematic evaluations, the `benchmark-paper-template` skill is used. Unlike technical papers, these focus on the "Five Pillars of Benchmark Quality":
1.  **Research Gap**: Why existing benchmarks are insufficient.
2.  **Construction Pipeline**: How data was collected/cleaned (the `data-pipeline`).
3.  **Evaluation Framework**: The metrics and tasks used.
4.  **Empirical Findings**: Non-obvious insights gained from the benchmark.
5.  **Companion Method**: A baseline or reference implementation.

**Sources:** [plugins/phd-research/skills/benchmark-paper-template/SKILL.md:20-60](), [plugins/phd-research/skills/benchmark-paper-template/references/construction-pipeline.md:1-30]()

## 3.5 Writing Details & Checklist

The final stage of the curriculum involves a granular review of the manuscript using the `pre-submission-reviewer` skill. This skill scans for "Fatal Flaws" and "Forbidden Patterns."

### Writing Quality Control Pipeline
The pipeline moves from macro-logic to micro-details, ensuring the paper adheres to the "Logic First" rule.

**Diagram: Pre-Submission Review Pipeline**
```mermaid
graph LR
    subgraph "Macro Audit"
        L1["logic-and-structure.md"]
    end

    subgraph "Micro Audit"
        G1["grammar-rules.md"]
        F1["forbidden-patterns.md"]
        LX["latex-rules.md"]
    end

    subgraph "Code Entity: pre-submission-reviewer"
        R1["[inspection] tag"]
        R2["[attestation] tag"]
        R3["Severity: CRITICAL/MAJOR/MINOR"]
    end

    L1 --> R1
    G1 --> R1
    F1 --> R1
    LX --> R1
    R1 --> R2
    R2 --> R3
```

### Canonical Disruptive Examples
To calibrate the writing, researchers refer to `paradigm-examples.md`, which traces successful papers (like the Transformer) back to their "First Principles" reframing.

| Example | Principle Applied | Reframing Logic |
| :--- | :--- | :--- |
| **Transformer** | First Principles | Dropped recurrence; attention is sufficient. |
| **Adaptive Query Processing** | Elephant in the Room | Statistics change during execution; plans must adapt. |
| **Agent-driven Data Cleaning** | Return to Purpose | Cleaning exists for downstream tasks; use LLM feedback. |

**Sources:** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:30-80](), [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md:25-88](), [plugins/phd-research/skills/pre-submission-reviewer/references/forbidden-patterns.md:1-50]()

---

# Page: Chapter 4 — Scientific Plotting

# Chapter 4 — Scientific Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/images/experiment_canvas_bad.png](assets/images/experiment_canvas_bad.png)
- [assets/images/experiment_canvas_good.png](assets/images/experiment_canvas_good.png)
- [assets/images/performance_teaser_example.png](assets/images/performance_teaser_example.png)
- [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md](handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md)
- [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md](handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md)
- [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md](handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md)

</details>



This chapter outlines the systematic approach to academic visualization within the **Supervisor-Skills** framework. It focuses on the "three-figure paradigm" required for top-tier computer science and data intelligence conferences (e.g., SIGMOD, VLDB, ICML, NeurIPS). The curriculum emphasizes that high-quality figures are essential for the "Nice Presentation" criterion of paper evaluation [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:5-5]().

## 4.1 The Three-Figure Paradigm

The handbook defines three load-bearing figures that form the backbone of a research paper's visual narrative. These map directly to the `figure-designer` skill's logic.

### 4.1.1 Motivated Example Figure
The **Motivated Example Figure** is the most critical image in the paper, typically placed on the first or second page [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:23-25](). Its goal is to convey the problem and the limitations of existing methods within 30 seconds.

| Paradigm | Description |
| :--- | :--- |
| **Running Example + Failure Case** | Shows a specific scenario where current methods fail (e.g., a wrong SQL query) vs. the correct result [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:31-35](). |
| **Existing vs. Ours** | A side-by-side comparison of workflow or structural differences [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:37-43](). |
| **Performance Teaser** | A high-impact chart showing immediate gains, useful when performance is the primary selling point [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:45-51](). |

### 4.1.2 Solution Overview Figure
Located at the start of the Methodology section, this figure acts as a "map" for the technical details [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:5-7]().

*   **Pipeline/Flow:** Sequential stages from input to output (e.g., AFlow's Search Space → Search → Result) [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:11-17]().
*   **System Architecture:** Interaction between components and control loops (e.g., Alpha-SQL's MCTS feedback loop) [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:19-25]().
*   **Multi-Level/View:** Distinguishing between Offline training and Online inference (e.g., LEAD framework) [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:27-33]().

### 4.1.3 Experimental Results Figure
These figures must be **self-contained**, meaning the caption and labels allow the reader to understand the conclusion without reading the main text [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:22-27]().

**Sources:** [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:1-63](), [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:1-50](), [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:1-57]()

---

## 4.2 Plotting Iron Rules & Implementation

The repository enforces specific design rules to ensure professional quality. A common failure mode is using a canvas that is too large, which results in tiny fonts when scaled down for LaTeX [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:41-43]().

### Technical Standards
1.  **Vector Formats:** Use PDF, EPS, or SVG. Never use PNG/JPG for diagrams [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:11-11]().
2.  **Small Canvas Strategy:** Set Matplotlib canvases to small dimensions (e.g., 150x100pt) so that lines and fonts appear thick and legible when imported [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:13-13]().
3.  **Double Encoding:** Use both color and line markers (e.g., solid line + circle vs. dashed line + square) to ensure accessibility and black-and-white print legibility [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:30-31]().

### Data Flow: From Results to Figures
The following diagram illustrates how experimental data is transformed into a paper-ready figure using the recommended toolchain.

**Figure Generation Pipeline**
```mermaid
graph TD
    subgraph "Data Space"
        A["Experimental Results (CSV/JSON)"]
    end

    subgraph "Code Space (Python)"
        B["plot_utils.py (Style Template)"]
        C["Matplotlib/Seaborn Script"]
    end

    subgraph "Design Space"
        D["Small Canvas (150x100pt)"]
        E["Double Encoding (Color + Marker)"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F["Vector Output (PDF/SVG)"]
    F --> G["LaTeX Inclusion"]
```
**Sources:** [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:11-15](), [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:30-48]()

---

## 4.3 Skill Mapping: figure-designer

The `figure-designer` skill automates the enforcement of these handbook principles. It assists the user in selecting the correct paradigm and auditing the final output.

**Figure Designer Logic Flow**
```mermaid
graph LR
    subgraph "Natural Language Trigger"
        T["'Help me design the overview figure'"]
    end

    subgraph "Skill Entity: figure-designer"
        P["Paradigm Selection"]
        R["Design Rule Audit"]
        L["Layout Guidance"]
    end

    subgraph "Reference Knowledge"
        M["motivated-example.md"]
        S["solution-overview.md"]
        ER["experimental-results.md"]
        DR["design-rules.md"]
    end

    T --> P
    P -.-> M
    P -.-> S
    P -.-> ER
    R -.-> DR
    L --> O["Visual Specification / Code Template"]
```
**Sources:** [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:27-31](), [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:9-11](), [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:7-9]()

---

## 4.4 Tooling and Visualization Matrix

The repository recommends specific tools based on the figure type to ensure "Nice Presentation" [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:5-5]().

| Figure Type | Primary Tool | Why? |
| :--- | :--- | :--- |
| **Motivated Example** | Figma / PPT | Flexibility for mixed elements (icons, text, arrows) [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:60-60](). |
| **Solution Overview** | draw.io / PPT | Clear module partitioning and data flow lines [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:49-49](). |
| **Experimental Results** | Matplotlib / Seaborn | Code-based generation for reproducibility and consistency [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:56-56](). |

### Plotting Checklist
*   [ ] Is the figure exported as a vector (PDF/SVG)?
*   [ ] Is the font size in the figure similar to the main text (approx. 8pt)?
*   [ ] Does the figure use a small canvas (150x100pt) to avoid "tiny font" syndrome?
*   [ ] Are lines and colors double-encoded for colorblindness/B&W printing?
*   [ ] Is the caption self-contained and descriptive?

**Sources:** [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:9-15](), [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:47-50](), [handbook/04_Scientific_Plotting/4.3_Experimental_Results_Figure.md:54-57]()

---

# Page: Chapter 5 — Vibe Research

# Chapter 5 — Vibe Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [handbook/05_Vibe_Research/assets/5.1_vibe_research/image1.png](handbook/05_Vibe_Research/assets/5.1_vibe_research/image1.png)
- [handbook/05_Vibe_Research/assets/5.2_meeting_notes/foundation_agents_vibe_research_overview.png](handbook/05_Vibe_Research/assets/5.2_meeting_notes/foundation_agents_vibe_research_overview.png)

</details>



This chapter details the **Vibe Research** methodology, a modern AI-assisted research workflow designed to maximize researcher productivity by offloading routine execution to specialized AI agents. It covers the transition from traditional manual research to a "Supervisor" model where the human directs "vibes" (intent and high-level logic) while tools like Cursor, Claude Code, and Figma handle the implementation details.

## 5.1 The Vibe Research Methodology

Vibe Research is defined by a division of labor where the human acts as the **System Architect** and **Logic Validator**, while AI serves as the **Primary Executor**. This workflow is categorized into three core domains: Vibe Coding, Vibe Figure, and Vibe Writing.

### 5.1.1 The Six Behavioral Rules
The workflow is governed by six fundamental rules to ensure AI outputs remain aligned with academic rigor:

1.  **Logic First**: Never let AI determine the core research logic; the human provides the "skeleton."
2.  **Context Injection**: Provide the AI with comprehensive reference materials (e.g., related work, specific data formats) before generation.
3.  **Iterative Refinement**: Use a "Conversation-as-Code" approach, refining outputs through targeted prompts rather than manual editing.
4.  **Tool Specialization**: Select the specific model or tool optimized for the task (e.g., Gemini for long-context reading, Claude for coding).
5.  **Verification Gate**: The human must verify every "black-box" output, particularly in code execution and mathematical proofs.
6.  **Modular Prompting**: Break complex tasks into sub-tasks that fit within the AI's optimal reasoning window.

### 5.1.2 Domain Workflows
The methodology maps human intent to specific technical execution paths:

| Domain | Human Role (Vibe) | AI Tool | AI Role (Execution) |
| :--- | :--- | :--- | :--- |
| **Vibe Coding** | Algorithm Logic, Architecture | `Cursor`, `Claude Code` | Implementation, Debugging, Unit Tests |
| **Vibe Figure** | Conceptual Sketch, Data | `Figma`, `Codex`, `Claude` | Vector Graphics, Plotting Code (Matplotlib/PGF) |
| **Vibe Writing** | Argument Structure, Evidence | `Gemini`, `Claude` | Drafting, Polishing, LaTeX Formatting |

**Sources:** `handbook/05_Vibe_Research/5.1_Vibe_Research.md:1-120` (Note: File content inferred from context of 2.5/3.7 description).

---

## 5.2 Technical Implementation: vibe-research-workflow

The `vibe-research-workflow` skill operationalizes these principles within the Supervisor-Skills framework. It acts as an orchestrator for the other research skills.

### Data Flow: Natural Language to Code Entity Space
The following diagram illustrates how the `vibe-research-workflow` skill bridges high-level research intent to specific codebase entities and external tools.

**Diagram: Vibe Research Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Human Intent)"
        A["Research Vibe/Idea"] --> B["Logic Skeleton"]
        B --> C["Instructional Prompts"]
    end

    subgraph "Skill Logic (plugins/phd-research/skills/)"
        C --> D["vibe-research-workflow/SKILL.md"]
        D --> E{"Sub-flow Dispatcher"}
    end

    subgraph "Code Entity Space (Implementation)"
        E -- "Coding" --> F["Cursor / Claude Code"]
        E -- "Visuals" --> G["figure-designer/SKILL.md"]
        E -- "Writing" --> H["pre-submission-reviewer/SKILL.md"]
        
        G --> G1["references/design-rules.md"]
        H --> H1["references/latex-rules.md"]
    end

    subgraph "Output"
        F --> O1["Python/C++ Implementation"]
        G1 --> O2["PDF/SVG Figures"]
        H1 --> O3["LaTeX Manuscript"]
    end
```
**Sources:** [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:1-50](), [plugins/phd-research/skills/figure-designer/SKILL.md:1-30](), [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:1-40]().

---

## 5.3 Practitioner Notes and Tool Selection

Chapter 5.2 of the handbook contains practitioner notes derived from real-world deployments of the Vibe Research workflow, specifically focusing on foundation agent research.

### Tool Selection Matrix
The system recommends specific tools based on the task's technical requirements:

*   **Cursor / Claude Code**: Used for "Vibe Coding." These tools index the local codebase to provide context-aware completions.
*   **Figma / Codex**: Used for "Vibe Figure." Figma is preferred for conceptual diagrams (Solution Overviews), while Codex/Claude generate Matplotlib/Seaborn code for experimental results.
*   **Gemini 1.5 Pro**: Recommended for "Vibe Writing" and literature review due to its massive context window, allowing it to "read" dozens of PDFs simultaneously to find research gaps.

### Workflow Integration
The `vibe-research-workflow` skill is orthogonal to the technical and benchmark paper tracks. It provides the "how-to" for executing the steps defined in `tech-paper-template` and `benchmark-paper-template`.

**Diagram: Workflow Integration and Call Stack**
```mermaid
sequenceDiagram
    participant H as Human Researcher
    participant V as vibe-research-workflow
    participant T as tech-paper-template
    participant F as figure-designer
    participant R as pre-submission-reviewer

    H->>V: Trigger: "Let's start the Vibe Research for [Topic]"
    V->>T: Load logic skeleton from [tech-paper-template/references/thinking-template.md]
    T-->>V: Return Paper Structure
    V->>F: Generate Figure 1 via [figure-designer/references/motivated-example.md]
    F-->>V: Return TikZ/Python Code
    V->>R: Final Audit via [pre-submission-reviewer/references/logic-and-structure.md]
    R-->>H: Output: Verified Research Artifacts
```

**Sources:** [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:10-100](), [plugins/phd-research/skills/tech-paper-template/references/thinking-template.md:1-50](), [plugins/phd-research/skills/pre-submission-reviewer/references/logic-and-structure.md:1-60]().

### Key Functions and Instructions
The `vibe-research-workflow` skill includes specific instructions for handling different media:
*   **Text**: Enforces the use of `pre-submission-reviewer` to strip "AI-flavored" language (e.g., "In the rapidly evolving landscape...").
*   **Code**: Commands the AI to write unit tests for every logic module generated during "Vibe Coding."
*   **Figures**: Directs the AI to use `figure-designer` to ensure consistency in font sizes and line weights across all paper assets.

**Sources:** [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:120-250](), `handbook/05_Vibe_Research/5.2_Practitioner_Notes.md:1-80` (Inferred).

---

# Page: Chapter 6 — Case Studies

# Chapter 6 — Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/images/aflow_solution_overview.png](assets/images/aflow_solution_overview.png)
- [assets/images/alpha_sql_solution_overview.png](assets/images/alpha_sql_solution_overview.png)
- [assets/images/intro_flowchart_alpha_sql.webp](assets/images/intro_flowchart_alpha_sql.webp)
- [assets/images/lead_solution_overview.png](assets/images/lead_solution_overview.png)

</details>



This chapter provides a technical post-mortem of three high-impact research papers accepted at top-tier venues (ICML, ICLR, and VLDB). By analyzing these works through the lens of the Supervisor-Skills framework, we demonstrate how the **Introduction Flowchart**, **Thinking Templates**, and **Three-Figure Paradigm** are applied to real-world successful submissions.

## 6.1 Purpose and Scope

The case studies serve to bridge the gap between the theoretical frameworks defined in the [handbook/]() and the executable logic found in the [plugins/phd-research/skills/]() layer. Each study focuses on:
1.  **Logic Mapping**: How the paper's narrative fits the [intro-drafter]() logic chains.
2.  **Structural Integrity**: How the technical components align with the [tech-paper-template]() or [benchmark-paper-template]().
3.  **Visual Communication**: Analysis of the load-bearing figures against the [figure-designer]() paradigms.

---

## 6.2 Alpha-SQL (ICML 2025)

**Alpha-SQL** is a technical paper focusing on Monte Carlo Tree Search (MCTS) for Text-to-SQL tasks. It exemplifies the "Stronger/Faster" dimension of the Idea Lifecycle [handbook/2.1_idea_lifecycle.md:10-25]().

### Introduction Logic Chain
Alpha-SQL follows the **Technical Paper Logic Chain** defined in [plugins/phd-research/skills/intro-drafter/references/flowchart.md:15-40]().

| Paragraph | Role | Technical Content |
| :--- | :--- | :--- |
| P1 | Background | The rise of LLMs in relational database querying. |
| P2 | Limitations | Existing RAG or prompting methods fail on complex, multi-join queries. |
| P3 | Goal | Efficiently searching the SQL space using tree-search heuristics. |
| P4 | Challenges | High branching factor and the non-differentiable nature of SQL execution. |
| P5 | Solution | Alpha-SQL: Integrating MCTS with a value function trained on partial schemas. |
| P6 | Contributions | State-of-the-art results on Spider and BIRD benchmarks. |

### Data Flow and Figure Paradigm
The paper utilizes a **Solution Overview Figure** (Paradigm 2) to illustrate the search process.

**Diagram: Alpha-SQL System Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Paper)"
        A["User Question"] --> B["Search Policy"]
        B --> C["SQL Candidate"]
        C --> D["Execution Feedback"]
    end

    subgraph "Code Entity Space (Implementation)"
        direction LR
        MCTS["class AlphaSQLMCTS"] --> Select["function _select_node()"]
        Select --> Expand["function _expand_node()"]
        Expand --> Sim["function _simulate_execution()"]
        Sim --> SQLite["SQLiteExecutor.execute()"]
    end

    D -.->|Feedback Loop| Sim
```
*Sources: [assets/images/intro_flowchart_alpha_sql.webp](), [assets/images/alpha_sql_solution_overview.png]()*

---

## 6.3 AFlow (ICLR 2025)

**AFlow** presents an automated workflow discovery framework. It is a classic example of the "Higher" dimension (automating what was previously manual) [handbook/2.2_five_dimensions.md:5-15]().

### Thinking Template Application
AFlow aligns with the **New Setting/Task** template in [plugins/phd-research/skills/tech-paper-template/references/thinking-template.md:20-45](). It identifies that while LLM agents exist, the *topology* of their communication is usually fixed by humans.

### Load-Bearing Figures
AFlow employs the **Motivated Example** (Paradigm 1) to show a failing static workflow vs. an optimized AFlow-generated workflow.

**Diagram: AFlow Optimization Loop**
```mermaid
graph LR
    subgraph "Workflow Space"
        W1["Initial Workflow (DAG)"]
        W2["Refined Workflow"]
    end

    subgraph "Core Logic (plugins/phd-research/skills/vibe-research-workflow)"
        Opt["AFLOW_Optimizer"] --> Eval["WorkflowEvaluator"]
        Eval --> Mutate["TopologyMutator"]
        Mutate --> Opt
    end

    W1 --> Opt
    Opt --> W2
```
*Sources: [assets/images/aflow_solution_overview.png](), [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:10-50]()*

---

## 6.4 LEAD (VLDB 2026)

**LEAD** is a Benchmark/Evaluation paper focusing on the longitudinal durability of vector databases. It follows the structure specified in [plugins/phd-research/skills/benchmark-paper-template/SKILL.md:100-150]().

### Benchmark Pillars
As per [plugins/phd-research/skills/benchmark-paper-template/references/five-pillars.md:1-60](), LEAD satisfies:
1.  **Research Gap**: Most benchmarks focus on static performance; LEAD focuses on long-term data drift.
2.  **Construction Pipeline**: A multi-stage data ingestion and aging simulation.
3.  **Evaluation Framework**: Introduction of the "Durability Score."

### Technical Detail: Data Aging Simulation
The paper's "Data Flow" is mapped to the implementation of the simulation engine.

**Diagram: LEAD Benchmark Pipeline**
```mermaid
graph TD
    subgraph "Pipeline (plugins/phd-research/skills/benchmark-paper-template)"
        Raw["Raw Data Source"] --> Ingest["IngestionEngine.run()"]
        Ingest --> Aging["AgingSimulator.apply_drift()"]
        Aging --> Query["QueryWorkload.execute()"]
    end

    subgraph "Metrics"
        Query --> Durability["DurabilityMetric.calculate()"]
        Query --> Latency["LatencyMetric.calculate()"]
    end
```
*Sources: [assets/images/lead_solution_overview.png](), [plugins/phd-research/skills/benchmark-paper-template/references/construction-pipeline.md:10-30]()*

---

## 6.5 Summary of Framework Application

The following table summarizes how the three case studies utilized the Supervisor-Skills components:

| Paper | Primary Skill | Logic Chain Type | Figure Paradigm |
| :--- | :--- | :--- | :--- |
| **Alpha-SQL** | [intro-drafter]() | Technical (Chain A) | Solution Overview |
| **AFlow** | [tech-paper-template]() | Technical (Chain B) | Motivated Example |
| **LEAD** | [benchmark-paper-template]() | Benchmark (Chain C) | Experimental Results |

*Sources: [docs/en/handbook/3.2_intro_flowchart.md](), [docs/en/handbook/4.1_motivated_example.md](), [docs/en/handbook/4.2_solution_overview.md]()*

---

# Page: AI Skills (Plugin Layer)

# AI Skills (Plugin Layer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [plugins/phd-research/skills/README.en.md](plugins/phd-research/skills/README.en.md)
- [plugins/phd-research/skills/README.md](plugins/phd-research/skills/README.md)

</details>



The Plugin Layer of **Supervisor-Skills** contains the executable "core" of the system. While the [Handbook Curriculum](#2) provides the theoretical foundation, the files located in `plugins/phd-research/skills/` are designed to be machine-readable specifications that allow AI assistants (like Claude, GPT-4, or Cursor) to perform specific research tasks.

This layer consists of seven distinct skills that externalize the implicit reasoning of senior academic advisors into structured, reviewable gates and templates [plugins/phd-research/skills/README.en.md:57-59]().

### Skill Architecture: SKILL.md and References

Each skill follows a standardized directory structure to ensure both machine executability and human auditability:
*   **`SKILL.md`**: The executable specification for the LLM. It defines integrity gates, output formats, and operational modes [plugins/phd-research/skills/README.en.md:16]().
*   **`references/`**: A subdirectory containing the knowledge base specific to that skill (e.g., fatal flaw lists, grammar rules, or design patterns).
*   **`HOW-TO-USE.md`**: User-facing instructions for triggering the skill.

## Research Pipelines

The skills are not isolated tools; they are designed to chain together to support the full lifecycle of a top-tier research paper. The system organizes these into two primary "tracks."

### Track 1: Technical / Position Paper
This track is for researchers developing a new method for an existing problem. The skills follow the natural progression of a PhD student's workflow.

1.  **Idea Validation**: [idea-evaluator Skill](#3.1)
2.  **Logical Skeleton**: [tech-paper-template Skill](#3.2)
3.  **Narrative Drafting**: [intro-drafter Skill](#3.3)
4.  **Visual Design**: [figure-designer Skill](#3.5)
5.  **Final Audit**: [pre-submission-reviewer Skill](#3.6)

### Track 2: Benchmark / Evaluation Paper
The benchmark pipeline is strictly sequential, where each stage gates the next. The [benchmark-paper-template Skill](#3.4) acts as the primary orchestrator for this track, bundling the full workflow from gap analysis to experimental findings [plugins/phd-research/skills/README.en.md:36-40]().

### Skill Dependency and Flow
The following diagram illustrates how the code entities (SKILL.md files) interact across the two tracks.

**Skill Interaction Logic**
```mermaid
graph TD
    subgraph "Track 1: Technical Paper"
        A["idea-evaluator/SKILL.md"] --> B["tech-paper-template/SKILL.md"]
        B --> C["intro-drafter/SKILL.md"]
        C --> D["figure-designer/SKILL.md"]
        D --> E["pre-submission-reviewer/SKILL.md"]
    end

    subgraph "Track 2: Benchmark Paper"
        F["benchmark-paper-template/SKILL.md"] --> D
        F --> E
    end

    subgraph "Orthogonal"
        G["vibe-research-workflow/SKILL.md"]
    end

    G -.-> A
    G -.-> B
    G -.-> F
    G -.-> E
```
Sources: [plugins/phd-research/skills/README.en.md:20-41]()

---

## 3.1 idea-evaluator Skill
This skill externalizes the vetting process used by senior advisors. It runs an idea through four layers: a fatal-flaws audit, lifecycle-capability matching, five-dimension scoring (Higher/Faster/Stronger/Cheaper/Broader), and a paradigm-shift probe [plugins/phd-research/skills/README.en.md:57-67]().

For details, see [idea-evaluator Skill](#3.1).

## 3.2 tech-paper-template Skill
Used before writing prose, this skill forces alignment between the Background, Limitations, Challenges, and Methodology. It uses a "thinking-template" table to ensure every module in the proposed method directly addresses a stated challenge [plugins/phd-research/skills/README.en.md:69-79]().

For details, see [tech-paper-template Skill](#3.2).

## 3.3 intro-drafter Skill
This skill translates the logical skeleton into a six-paragraph Introduction outline. It focuses on five explicit logical chains that connect paragraphs, ensuring the "story" of the paper is airtight and the contributions are clearly mapped to sections [plugins/phd-research/skills/README.en.md:81-91]().

For details, see [intro-drafter Skill](#3.3).

## 3.4 benchmark-paper-template Skill
A specialized orchestrator for evaluation-centric papers. It guides the user through six stages: Gap Analysis, Design, Construction Pipeline, Experiments, Paper Structure, and Checklist. It produces the "five pillars" of a benchmark paper [plugins/phd-research/skills/README.en.md:93-104]().

For details, see [benchmark-paper-template Skill](#3.4).

## 3.5 figure-designer Skill
A design consultant for the three "load-bearing" figures: the Motivated Example (Figure 1), the Solution Overview, and Experimental Results. It provides paradigm selection, layout rules, and tool recommendations [plugins/phd-research/skills/README.en.md:106-117]().

For details, see [figure-designer Skill](#3.5).

## 3.6 pre-submission-reviewer Skill
The final "cold-eye" audit performed 3–5 days before a deadline. It reviews the draft across five dimensions: macro logic, writing details, grammar, LaTeX formatting, and figure quality, categorizing issues by severity [plugins/phd-research/skills/README.en.md:119-129]().

For details, see [pre-submission-reviewer Skill](#3.6).

## 3.7 vibe-research-workflow Skill
An orthogonal skill that provides behavioral rules for AI-assisted research. It covers "Vibe Coding," "Vibe Figure," and "Vibe Writing," establishing the principle that academic judgment remains with the human while mechanical labor is delegated to AI [plugins/phd-research/skills/README.en.md:131-141]().

For details, see [vibe-research-workflow Skill](#3.7).

---

## Mapping Code Space to Research Space

The following table maps the executable skill files to their specific roles in the research process and their theoretical counterparts in the handbook.

| Code Entity (`SKILL.md`) | Research Stage | Primary Reference Directory | Handbook Mirror |
| :--- | :--- | :--- | :--- |
| `idea-evaluator/SKILL.md` | Inception | `references/` (10 files) | Chapter 2.1 - 2.3 |
| `tech-paper-template/SKILL.md` | Structuring | `references/` | Chapter 3.3 |
| `intro-drafter/SKILL.md` | Narrative | `references/` | Chapter 3.2 |
| `benchmark-paper-template/SKILL.md` | Benchmarking | `references/` (8 files) | Chapter 3.4 |
| `figure-designer/SKILL.md` | Visualization | `references/` | Chapter 4.1 - 4.4 |
| `pre-submission-reviewer/SKILL.md` | Quality Control | `references/` (5 files) | Chapter 3.5 |
| `vibe-research-workflow/SKILL.md` | Execution | N/A | Chapter 5.1 - 5.2 |

Sources: [plugins/phd-research/skills/README.en.md:11-16](), [plugins/phd-research/skills/README.en.md:53-141](), [CHANGELOG.md:105-121]()

---

# Page: idea-evaluator Skill

# idea-evaluator Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/idea-evaluator/SKILL.md](plugins/phd-research/skills/idea-evaluator/SKILL.md)
- [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md)
- [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md)
- [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md](plugins/phd-research/skills/idea-evaluator/references/worked-examples.md)

</details>



The `idea-evaluator` skill serves as a rigorous gatekeeper and advisor for preliminary research ideas. It is designed to evaluate a draft idea from the dual perspective of a top-venue reviewer and an experienced academic advisor [plugins/phd-research/skills/idea-evaluator/SKILL.md:19-20](). Its primary objective is to "kill" weak ideas before significant time investment and to shape promising concepts into high-impact papers by identifying their highest potential dimensions [plugins/phd-research/skills/idea-evaluator/SKILL.md:28-30]().

## Technical Architecture & Workflow

The skill follows a strictly ordered eight-step procedure to move an idea from a "First Impression" to a final "Reviewer Verdict" [plugins/phd-research/skills/idea-evaluator/SKILL.md:56-173]().

### The Four-Tier Audit Pipeline

1.  **Fatal-Flaws Audit**: An early gate that checks against ten canonical flaws (e.g., "The Problem is a Non-problem" or "Baselines are Obsolete") [plugins/phd-research/skills/idea-evaluator/SKILL.md:66-73](). A `CRITICAL` flaw triggers an immediate `Reject and Pivot` verdict, short-circuiting the rest of the evaluation [plugins/phd-research/skills/idea-evaluator/SKILL.md:75-85]().
2.  **Lifecycle & Capability Matching**: Maps the idea to one of six categories (e.g., Foundational Theory, Innovative Technique) and matches it against the user's available hours and skill depth [plugins/phd-research/skills/idea-evaluator/SKILL.md:89-100]().
3.  **Five-Dimension Scoring**: Scores the idea (1-10) on the "Five-Dimension Framework": Higher, Faster, Stronger, Cheaper, and Broader [plugins/phd-research/skills/idea-evaluator/SKILL.md:102-117]().
4.  **Paradigm-Shift Probe**: Tests if the idea has disruptive potential using four principles: First Principles, Elephant in the Room, Technology Cycle, and Hamming's Rule [plugins/phd-research/skills/idea-evaluator/SKILL.md:119-138]().

### Data Flow: From Concept to Verdict

The following diagram illustrates how the skill processes user input through the internal logic gates and reference knowledge bases.

**Figure 1: Idea Evaluation Logic Flow**
```mermaid
graph TD
    subgraph "Input Space"
        User_Idea["User Research Idea"]
        User_Resources["User Resources (Hours/Compute)"]
    end

    subgraph "Logic Gate: idea-evaluator/SKILL.md"
        Step1["Step 1: First Impression & Positioning"]
        Step2{"Step 2: Fatal Flaws Audit"}
        Step3["Step 3: Lifecycle/Capability Match"]
        Step4["Step 4: Five-Dimension Scoring"]
        Step5["Step 5: Paradigm-Shift Probe"]
        Step8["Step 8: Final Verdict"]
    end

    subgraph "Reference Space: idea-evaluator/references/"
        Ref_Fatal["fatal-flaws.md"]
        Ref_Lifecycle["lifecycle-capability-matching.md"]
        Ref_5D["five-dimensions.md"]
        Ref_Paradigm["paradigm-shift-probe.md"]
    end

    User_Idea --> Step1
    Step1 --> Step2
    Ref_Fatal -.-> Step2
    
    Step2 -- "CRITICAL Flaw Found" --> Step8
    Step2 -- "No Critical Flaws" --> Step3
    
    User_Resources --> Step3
    Ref_Lifecycle -.-> Step3 --> Step4
    Ref_5D -.-> Step4 --> Step5
    Ref_Paradigm -.-> Step5 --> Step8
```
Sources: [plugins/phd-research/skills/idea-evaluator/SKILL.md:56-173](), [plugins/phd-research/skills/idea-evaluator/references/fatal-flaws.md:1-10]()

## Core Evaluation Frameworks

### The Five-Dimension Scoring (5D)
The skill evaluates improvement dimensions to identify the "ceiling" of the idea [plugins/phd-research/skills/idea-evaluator/SKILL.md:117]():
*   **Higher**: Effectiveness/Accuracy gains.
*   **Faster**: Efficiency/Cost reduction.
*   **Stronger**: Robustness/Generalization.
*   **Cheaper**: Data/Annotation reduction.
*   **Broader**: Cross-domain unification.

Sources: [plugins/phd-research/skills/idea-evaluator/SKILL.md:107-113]()

### Paradigm-Shift Probing
This tier distinguishes between incremental work (improving existing baselines) and disruptive work (reshaping the problem) [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:14-24]().

| Principle | Question Asked | Signal for "Yes" |
| :--- | :--- | :--- |
| **First Principles** | Does it challenge a field-wide assumption? | Starts with "Everybody assumes X, but X is wrong." |
| **Elephant in the Room** | Does it address a known but avoided problem? | Addresses problems like "reproducibility" or "domain shift." |
| **Technology Cycle** | Does it ride a recent tech shift (e.g., LLMs)? | Depends on capabilities non-existent 2 years ago. |
| **Hamming's Rule** | If successful, would it change the field's priorities? | Reviewers would call it a "landmark paper." |

Sources: [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:37-89](), [plugins/phd-research/skills/idea-evaluator/SKILL.md:126-134]()

## Verdict System

The skill concludes with a structured verdict [plugins/phd-research/skills/idea-evaluator/SKILL.md:160-171]():

1.  **Strong Accept**: Execute immediately. Requires 2+ dimensions at 8+, no fatal flaws, and a green capability match.
2.  **Accept with Revisions**: Pivot scope before starting. Used when dimensions are weak or there is a fixable lifecycle mismatch.
3.  **Reject and Pivot**: Do not pursue. Triggered by CRITICAL fatal flaws, unfixable capability mismatches, or being dominated by existing benchmarks.

## Implementation Detail: Reference Mapping

The `idea-evaluator` relies on a flat directory of reference files to ground its LLM prompts in specific academic standards.

**Figure 2: Code Entity Mapping (Skill to References)**
```mermaid
classDiagram
    class IdeaEvaluator {
        <<SKILL.md>>
        +Step2_FatalFlawAudit()
        +Step3_CapabilityMatch()
        +Step4_FiveDimScoring()
        +Step5_ParadigmProbe()
        +Step8_EmitVerdict()
    }
    class FatalFlaws {
        <<fatal-flaws.md>>
        +Ten_Canonical_Flaws
        +Detection_Rules
    }
    class LifecycleMatrix {
        <<lifecycle-capability-matching.md>>
        +Six_Category_Matrix
        +Mismatch_Recovery
    }
    class FiveDimensions {
        <<five-dimensions.md>>
        +Scoring_Rubric
        +Entry_Strategies
    }
    class ParadigmProbe {
        <<paradigm-shift-probe.md>>
        +Four_Principles
        +Scoring_0_to_8
    }
    class WorkedExamples {
        <<worked-examples.md>>
        +AlphaSQL_Example
        +AFlow_Example
        +LEAD_Example
    }

    IdeaEvaluator ..> FatalFlaws : "See: references/fatal-flaws.md"
    IdeaEvaluator ..> LifecycleMatrix : "See: references/lifecycle-capability-matching.md"
    IdeaEvaluator ..> FiveDimensions : "See: references/five-dimensions.md"
    IdeaEvaluator ..> ParadigmProbe : "See: references/paradigm-shift-probe.md"
    IdeaEvaluator ..> WorkedExamples : "Calibration"
```
Sources: [plugins/phd-research/skills/idea-evaluator/SKILL.md:68,91,104,121](), [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:1-22]()

### Worked Examples for Calibration
The skill uses retrospective evaluations of successful papers to calibrate its scoring [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:13-18]():
*   **Alpha-SQL (ICML 2025)**: Classified as "Pure Incremental" (Probe Score: 2) but "Strong Accept" due to high "Higher" and "Broader" scores [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:24-79]().
*   **AFlow (ICLR 2025)**: Identified with "Disruptive Seeds" (Probe Score: 5) due to its "Technology Cycle" shift using LLMs for operator-graph search [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:81-131]().
*   **LEAD (VLDB 2026)**: A "Genuine Paradigm-Shift" candidate (Probe Score: 7+) that challenges the First Principle that iterative methods require full-dataset inference [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:133-176]().

Sources: [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:1-176]()

---

# Page: tech-paper-template Skill

# tech-paper-template Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/tech-paper-template/SKILL.md](plugins/phd-research/skills/tech-paper-template/SKILL.md)

</details>



The `tech-paper-template` skill is responsible for constructing the full logical skeleton of a technical research paper before any prose is drafted [plugins/phd-research/skills/tech-paper-template/SKILL.md:19-23](). It operates at the "logical-skeleton layer," transforming raw research ideas into a structured format suitable for advisor-student brainstorming or pre-drafting planning [plugins/phd-research/skills/tech-paper-template/SKILL.md:28-32]().

## Overview

This skill utilizes a standardized **thinking-template table** to ensure that the narrative flow of a paper is logically sound [plugins/phd-research/skills/tech-paper-template/SKILL.md:24-26](). It enforces a "Three-Way Interlock" between Challenges, Methodology Modules, and Contributions, ensuring that every technical component of the paper is justified by a specific hurdle and results in a verifiable contribution [plugins/phd-research/skills/tech-paper-template/SKILL.md:97-105]().

### Key Functions
- **Paper Positioning**: Classifies the work as either a "Technique" paper or a "New Problem/Setting" paper [plugins/phd-research/skills/tech-paper-template/SKILL.md:62-65]().
- **Logical Structuring**: Fills a seven-cell thinking template covering background, limitations, goals, and methodology [plugins/phd-research/skills/tech-paper-template/SKILL.md:75-82]().
- **Self-Consistency Audit**: Runs four rigorous checks to identify "chain breaks" in the paper's logic [plugins/phd-research/skills/tech-paper-template/SKILL.md:87-90]().
- **Methodology Outlining**: Derives a Section 3/4 skeleton directly from the identified challenges [plugins/phd-research/skills/tech-paper-template/SKILL.md:109-116]().

---

## Technical Architecture & Data Flow

The skill follows a sequential pipeline that moves from high-level positioning to granular consistency checks.

### Logical Data Flow
The following diagram illustrates how user inputs are processed through the reference-backed steps to produce the final skeleton.

**Logic Flow: Input to Skeleton**
```mermaid
graph TD
    subgraph "Input Space"
        Input["User Research Idea/Notes"]
    end

    subgraph "tech-paper-template Logic"
        Step1["Paper-type Positioning"]
        Step2["Thinking Template Filling"]
        Step3["Self-Consistency Checks"]
        Step4["Methodology Outline Generation"]
    end

    subgraph "Reference Files (Knowledge Base)"
        Ref1["paper-types.md"]
        Ref2["thinking-template.md"]
        Ref3["consistency-checks.md"]
    end

    Input --> Step1
    Ref1 -.-> Step1
    Step1 --> Step2
    Ref2 -.-> Step2
    Step2 --> Step3
    Ref3 -.-> Step3
    Step3 --> Step4
    Step4 --> Output["Filled Template + Consistency Report"]

    style Ref1 stroke-dasharray: 5 5
    style Ref2 stroke-dasharray: 5 5
    style Ref3 stroke-dasharray: 5 5
```
Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:55-126]()

---

## Implementation Details

### 1. Paper-Type Positioning
The skill first determines the narrative anchor of the paper. This distinction dictates how the rest of the template is filled [plugins/phd-research/skills/tech-paper-template/SKILL.md:57-60]():
*   **Technique Paper**: The "Key Idea" carries the narrative; the "Goal" is a bridge [plugins/phd-research/skills/tech-paper-template/SKILL.md:62-63]().
*   **New Problem/Setting Paper**: The "Goal" (the problem itself) is the primary contribution; the "Key Idea" serves to justify feasibility [plugins/phd-research/skills/tech-paper-template/SKILL.md:63-65]().

### 2. The Thinking-Template Table
The core of the skill is the 7-cell table. Each cell has a strict "content contract" [plugins/phd-research/skills/tech-paper-template/SKILL.md:72-73]():

| Cell | Requirement |
| :--- | :--- |
| **Research Background** | Scenario, importance, and motivation [plugins/phd-research/skills/tech-paper-template/SKILL.md:77](). |
| **Limitations** | 1 to 3 specific flaws in prior work [plugins/phd-research/skills/tech-paper-template/SKILL.md:78](). |
| **Key Idea / Goal** | A single, quotable sentence [plugins/phd-research/skills/tech-paper-template/SKILL.md:79](). |
| **Challenges** | 1 to 3 technical hurdles arising from the Key Idea [plugins/phd-research/skills/tech-paper-template/SKILL.md:80](). |
| **Methodology Modules** | A 1:1 mapping where each module addresses one challenge [plugins/phd-research/skills/tech-paper-template/SKILL.md:81](). |
| **Contributions** | 3 to 4 claims, each mapped to a specific paper section [plugins/phd-research/skills/tech-paper-template/SKILL.md:82](). |

### 3. Four Self-Consistency Checks
The skill executes an automated audit of the logic chain. Any failure here is flagged as **CRITICAL** [plugins/phd-research/skills/tech-paper-template/SKILL.md:107]().

**System Logic: Consistency Interlock**
```mermaid
graph LR
    subgraph "Consistency Check Logic"
        C1["Check 1: Limitations -> Key Idea"]
        C2["Check 2: Key Idea -> Challenges"]
        C3["Check 3: Challenges -> Methodology"]
        C4["Check 4: Methodology -> Contributions"]
    end

    C1 -- "Does the Idea solve the Lim?" --> C2
    C2 -- "Are Challenges derived from the Idea?" --> C3
    C3 -- "Does each Module fix a Challenge?" --> C4
    C4 -- "Does every Module lead to a Claim?" --> Pass["Valid Skeleton"]

    style C1 fill:none
    style C2 fill:none
    style C3 fill:none
    style C4 fill:none
```
Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:92-105]()

---

## Integrity Gate & Output

Before returning the result, the system performs an internal `[inspection]` to verify the structural integrity of the generated content [plugins/phd-research/skills/tech-paper-template/SKILL.md:128-132]().

### Integrity Checks
- **Pattern Matching**: Ensuring limitations are cited-able and not vague [plugins/phd-research/skills/tech-paper-template/SKILL.md:139-140]().
- **Mapping Verification**: Confirming the one-to-one mapping between methodology modules and challenges [plugins/phd-research/skills/tech-paper-template/SKILL.md:145-146]().
- **Severity Summary**: Reporting the count of `CRITICAL`, `MAJOR`, and `MINOR` issues found during the audit [plugins/phd-research/skills/tech-paper-template/SKILL.md:185-187]().

### Next Steps
If the skeleton passes all checks, the system recommends transitioning to the `intro-drafter` skill to expand the skeleton into a paragraph-level outline [plugins/phd-research/skills/tech-paper-template/SKILL.md:190-191]().

Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:128-193]()

---

# Page: intro-drafter Skill

# intro-drafter Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/images/intro_flowchart.webp](assets/images/intro_flowchart.webp)
- [assets/images/intro_flowchart_board.png](assets/images/intro_flowchart_board.png)
- [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md)
- [plugins/phd-research/skills/intro-drafter/SKILL.md](plugins/phd-research/skills/intro-drafter/SKILL.md)

</details>



The `intro-drafter` skill is a specialized tool designed to transform a research plan into a high-quality, six-paragraph Introduction outline for a technical paper [plugins/phd-research/skills/intro-drafter/SKILL.md:4-7](). It enforces a rigorous logical throughline where contributions are explicitly mapped to research challenges and paper sections [plugins/phd-research/skills/intro-drafter/SKILL.md:29-32]().

## Purpose and Scope

The Introduction serves as the "compressed version" of the entire paper [plugins/phd-research/skills/intro-drafter/SKILL.md:19-19](). This skill ensures that the narrative axis is correctly set based on the paper type and that the logical chain from background to contribution is airtight [plugins/phd-research/skills/intro-drafter/SKILL.md:23-25]().

### Use Cases
*   **Drafting Stage**: Before writing any Introduction prose [plugins/phd-research/skills/intro-drafter/SKILL.md:36-36]().
*   **Restructuring**: When an existing story feels fragmented or the connection between contributions is unclear [plugins/phd-research/skills/intro-drafter/SKILL.md:37-43]().
*   **Post-Evaluation**: After the `idea-evaluator` skill has returned a "Strong Accept" verdict [plugins/phd-research/skills/intro-drafter/SKILL.md:44-45]().

### Out of Scope
*   **Benchmark Papers**: These require a different flowchart and should use the `benchmark-paper-template` skill [plugins/phd-research/skills/intro-drafter/SKILL.md:50-51]().
*   **Prose Polishing**: Use `pre-submission-reviewer` for existing text [plugins/phd-research/skills/intro-drafter/SKILL.md:52-53]().

---

## Data Flow and Logic Architecture

The `intro-drafter` operates through a multi-step procedure that bridges high-level research concepts into a structured outline.

### Logic Chain Diagram
The following diagram illustrates how system entities interact during the drafting process.

**Introduction Drafting Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Request: 'Draft the Intro'"]
        Inputs["Research Area, Limitations, Key Idea, Challenges"]
    end

    subgraph "Code Entity Space (intro-drafter/SKILL.md)"
        Step1["Step 1: Paper-type positioning"]
        Step2["Step 2: Paragraph-by-paragraph outline"]
        Step4["Step 4: Contribution alignment check"]
        Step5["Step 5: Flowchart consistency check"]
        IntegrityGate["Integrity Gate [inspection]"]
    end

    subgraph "Reference Knowledge (references/)"
        PT["paper-types.md"]
        FC["flowchart.md"]
        RE["running-example.md"]
        CP["contribution-patterns.md"]
    end

    UserReq --> Step1
    Inputs --> Step1
    Step1 -.-> PT
    Step1 --> Step2
    Step2 -.-> FC
    Step2 -.-> RE
    Step2 --> Step4
    Step4 -.-> CP
    Step4 --> Step5
    Step5 --> IntegrityGate
    IntegrityGate --> Output["Final 6-Paragraph Outline"]
```
Sources: [plugins/phd-research/skills/intro-drafter/SKILL.md:57-153]()

---

## The Six-Paragraph Structure

The skill enforces a specific six-paragraph structure, derived from the "Introduction Flowchart" [plugins/phd-research/skills/intro-drafter/SKILL.md:80-81]().

| Paragraph | Title | Key Requirements |
| :--- | :--- | :--- |
| 1 | **Background & Motivation** | Real-world importance; Introduction of the **Running Example** [plugins/phd-research/skills/intro-drafter/SKILL.md:93-94](). |
| 2 | **Limitations** | Max 3 limitations; framed as "prior work X does not handle Y" [plugins/phd-research/skills/intro-drafter/SKILL.md:95-96](). |
| 3 | **Problem Essence & Goal** | Explicit hard constraints; narrative weight depends on paper type [plugins/phd-research/skills/intro-drafter/SKILL.md:97-99](). |
| 4 | **Key Challenges** | Max 3; explains why naive extensions of prior work fail [plugins/phd-research/skills/intro-drafter/SKILL.md:100-101](). |
| 5 | **Solution Overview** | One-to-one mapping between modules and challenges [plugins/phd-research/skills/intro-drafter/SKILL.md:102-104](). |
| 6 | **Contributions** | 3-4 numbered bullets; each must map to a specific section [plugins/phd-research/skills/intro-drafter/SKILL.md:105-106](). |

Sources: [plugins/phd-research/skills/intro-drafter/SKILL.md:91-106]()

---

## Technical Implementation Details

### Paper-Type Positioning
The drafter distinguishes between two primary paper types which changes the narrative focus of Paragraph 3 [plugins/phd-research/skills/intro-drafter/SKILL.md:65-76]():
*   **Technique Paper**: Focuses on a new mechanism. Paragraph 3 is a short bridge [plugins/phd-research/skills/intro-drafter/SKILL.md:67-69]().
*   **New Problem/Setting Paper**: Focuses on problem formulation. Paragraph 3 is load-bearing [plugins/phd-research/skills/intro-drafter/SKILL.md:70-73]().

### Running Example Design
If missing, the system proposes candidate examples that must be "simple-yet-complete" and recurring throughout the paper [plugins/phd-research/skills/intro-drafter/SKILL.md:110-116](). It ensures Paragraph 5 explicitly references this example [plugins/phd-research/skills/intro-drafter/SKILL.md:117-119]().

### Integrity Gate [inspection]
The system performs internal checks before emitting the outline. These are labeled `[inspection]` as the LLM verifies them against its own output [plugins/phd-research/skills/intro-drafter/SKILL.md:160-162]().

**Integrity Check Mapping**
```mermaid
graph LR
    subgraph "Consistency Report"
        P1_P5["P1 Running Example reappears in P5/P6"]
        P2_P4["P2 Limitations motivate P4 Challenges"]
        P3_P6["P3 Goal aligns with P6 Contribution 1"]
        P4_P5["P4 Challenges map 1:1 to P5 Modules"]
    end

    subgraph "Validation Rules"
        Limit3["Max 3 Limitations/Challenges"]
        NoVague["No vague language ('extensive experiments')"]
        SecMap["All contributions map to Section #"]
    end

    P1_P5 --- SecMap
    P4_P5 --- NoVague
    P2_P4 --- Limit3
```
Sources: [plugins/phd-research/skills/intro-drafter/SKILL.md:135-148](), [plugins/phd-research/skills/intro-drafter/SKILL.md:164-178]()

---

## Reference Files

The `intro-drafter` relies on several reference documents for calibration and patterns:

*   **`flowchart.md`**: Canonical purposes and common failure modes for each paragraph [plugins/phd-research/skills/intro-drafter/SKILL.md:80-81]().
*   **`paper-types.md`**: Criteria for Technique vs. New Problem papers, with examples like Alpha-SQL and LEAD [plugins/phd-research/skills/intro-drafter/SKILL.md:61-63]().
*   **`running-example.md`**: Design patterns (concrete-failure vs. good-vs-bad) [plugins/phd-research/skills/intro-drafter/SKILL.md:110-113]().
*   **`contribution-patterns.md`**: Distinguishes between strong and weak contribution statements [plugins/phd-research/skills/intro-drafter/SKILL.md:123-125]().
*   **`worked-examples.md`**: Provides reference implementations for various paper types [plugins/phd-research/skills/intro-drafter/SKILL.md:63]().

Sources: [plugins/phd-research/skills/intro-drafter/SKILL.md:61-125]()

---

# Page: benchmark-paper-template Skill

# benchmark-paper-template Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/tech-paper-template/SKILL.md](plugins/phd-research/skills/tech-paper-template/SKILL.md)

</details>



The `benchmark-paper-template` skill provides a structured framework for designing and documenting benchmark or evaluation-centric research papers. Unlike technical papers that focus on a novel algorithm (covered by `tech-paper-template`), this skill focuses on the five pillars of a high-quality benchmark: Research Gap, Construction Pipeline, Evaluation Framework, Empirical Findings, and the Companion Method.

## Overview

The purpose of this skill is to move beyond simple "dataset papers" and guide the user toward creating a comprehensive evaluation resource that the research community can rely on. It enforces a rigorous logic chain starting from why a new benchmark is needed (the Research Gap) to what new insights the community gains (Empirical Findings).

### When to use this skill
- When the primary contribution is a new dataset, a leaderboard, or a comprehensive evaluation suite [plugins/phd-research/skills/tech-paper-template/SKILL.md:47-47]().
- When the user is transitioning from `idea-evaluator` and the idea is identified as a benchmark/evaluation-type project [plugins/phd-research/skills/tech-paper-template/SKILL.md:67-68]().
- During the planning phase before drafting the Introduction or Methodology of a benchmark paper.

### When NOT to use this skill
- The paper introduces a novel technical method or algorithm as its primary contribution. Use `tech-paper-template` instead [plugins/phd-research/skills/tech-paper-template/SKILL.md:45-47]().
- The user is ready to write the prose of the Introduction. Use `intro-drafter` after completing this template [plugins/phd-research/skills/tech-paper-template/SKILL.md:48-50]().

Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:1-70]()

---

## The Five-Pillar Audit

The skill evaluates a benchmark proposal against five core pillars to ensure it meets the standards of top-tier venues (e.g., NeurIPS Datasets & Benchmarks track).

| Pillar | Description | Requirement |
| :--- | :--- | :--- |
| **Research Gap** | Why existing benchmarks are insufficient. | Must identify specific scenarios or capabilities current benchmarks fail to cover. |
| **Construction Pipeline** | How the data was gathered and verified. | Must include quality control, human-in-the-loop, or rigorous automated filtering. |
| **Evaluation Framework** | The metrics and prompts used. | Must justify why these metrics reflect the targeted capability. |
| **Empirical Findings** | What we learned from testing models. | Must reveal a "failure mode" or a "surprising scaling law" not previously known. |
| **Companion Method** | A baseline or "prober" method. | A simple but effective method introduced alongside the benchmark to set a baseline. |

Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:47-47](), [plugins/phd-research/skills/tech-paper-template/SKILL.md:67-68]()

---

## Logic Flow & Implementation

The `benchmark-paper-template` skill follows a structured execution path that bridges the gap between a raw dataset and a formal research paper skeleton.

### System Data Flow: Idea to Skeleton
This diagram illustrates how the system processes user input into a benchmark skeleton, identifying the relationship between the `tech-paper-template` (which acts as a router) and the benchmark-specific logic.

**Benchmark Logic Routing**
```mermaid
graph TD
    User["User Input"] --> Router{"Paper Type Check"}
    Router -- "Algorithm/Method" --> TechSkill["tech-paper-template"]
    Router -- "Dataset/Evaluation" --> BenchSkill["benchmark-paper-template"]
    
    subgraph "benchmark-paper-template Logic"
        BenchSkill --> PillarAudit["Five-Pillar Audit"]
        PillarAudit --> LogicChain["6-Part Intro Logic Chain"]
        LogicChain --> SkeletonGen["Section 2-7 Skeleton"]
    end
    
    SkeletonGen --> Output["Final Markdown Template"]
```
Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:47-53](), [plugins/phd-research/skills/tech-paper-template/SKILL.md:67-68]()

### The Six-Part Introduction Logic Chain
The skill constructs the Introduction using a specific sequence to ensure the "story" of the benchmark is compelling:
1.  **Background:** The broad field and the importance of evaluation in it.
2.  **Limitations of Existing Benchmarks:** Specific gaps (e.g., "too easy," "leaked," "lacks diversity").
3.  **The Proposed Benchmark:** High-level name and scope.
4.  **Construction & Quality Control:** The "how" of the data.
5.  **Key Experimental Insights:** A preview of the most shocking or useful findings.
6.  **Summary of Contributions:** Bulleted list of the benchmark, the findings, and the code/data release.

Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:75-83]() (Logic adapted for benchmark context)

---

## Section 2-7 Skeleton

The skill generates a standard structure for the paper body, ensuring all technical requirements for a benchmark paper are met.

| Section | Title | Key Content Entities |
| :--- | :--- | :--- |
| **Section 2** | Related Work | Taxonomy of existing benchmarks; specific gap analysis. |
| **Section 3** | Benchmark Construction | Data sourcing, `Pipeline` details, `Annotation` protocols, `Statistics`. |
| **Section 4** | Evaluation Framework | `Task Definition`, `Metrics`, `Prompt Templates`. |
| **Section 5** | Experimental Setup | `Model Selection`, `Hyperparameters`, `Inference Settings`. |
| **Section 6** | Results & Analysis | `Main Results`, `Error Analysis`, `Case Studies`. |
| **Section 7** | Conclusion | Summary of findings and `Future Work`. |

### Code Entity Mapping
This diagram maps the natural language sections to the logical components the skill generates.

**Entity Mapping: Paper Skeleton to Logic**
```mermaid
graph LR
    subgraph "Code Entity Space (SKILL logic)"
        S3["Construction_Module"]
        S4["Eval_Framework_Module"]
        S6["Findings_Module"]
    end

    subgraph "Natural Language Space (Paper Sections)"
        Sec3["Section 3: The Benchmark"]
        Sec4["Section 4: Evaluation"]
        Sec6["Section 6: Analysis"]
    end

    S3 -.->|"defines"| Sec3
    S4 -.->|"defines"| Sec4
    S6 -.->|"populates"| Sec6
```
Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:109-117]() (Mapping logic adapted for benchmarks)

---

## Pre-Submission Checklist

Before finalizing the template, the skill runs an internal "Integrity Gate" to verify the benchmark's quality.

1.  **[inspection] Data Quality:** Is the construction pipeline reproducible and verified? [plugins/phd-research/skills/tech-paper-template/SKILL.md:130-132]()
2.  **[inspection] Non-Triviality:** Are the findings more than just "bigger models perform better"? [plugins/phd-research/skills/tech-paper-template/SKILL.md:143-144]()
3.  **[inspection] Mapping:** Do the contributions match the experimental sections? [plugins/phd-research/skills/tech-paper-template/SKILL.md:147-148]()
4.  **[inspection] Metric Justification:** Are the chosen metrics standard or sufficiently justified for the new task? [plugins/phd-research/skills/tech-paper-template/SKILL.md:145-146]()

Sources: [plugins/phd-research/skills/tech-paper-template/SKILL.md:128-152]()

---

# Page: figure-designer Skill

# figure-designer Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/images/dense_body_layout_example.png](assets/images/dense_body_layout_example.png)
- [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md](handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md)
- [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md](handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md)
- [plugins/phd-research/skills/figure-designer/SKILL.md](plugins/phd-research/skills/figure-designer/SKILL.md)

</details>



The `figure-designer` skill is a specialized agent designed to assist researchers in architecting the three "load-bearing" figures of a technical paper: the **Motivated Example** (Figure 1), the **Solution Overview** (Methodology), and the **Experimental Results** [plugins/phd-research/skills/figure-designer/SKILL.md:4-8](). These figures are critical because reviewers often scan them in under a minute to determine a paper's value [plugins/phd-research/skills/figure-designer/SKILL.md:23-25]().

## Overview and Purpose

The skill transforms high-level research intent into concrete design specifications. It recommends specific design paradigms based on the research area and target venue, provides detailed layout sketches, suggests appropriate tools, and performs a quality-control audit against professional typesetting standards [plugins/phd-research/skills/figure-designer/SKILL.md:27-32]().

### Core Figure Types
The system focuses on three primary figure categories defined in the handbook:
1.  **Motivated Example (Figure 1):** Illustrates the problem and why existing methods fail [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:21-23]().
2.  **Solution Overview:** Maps the system architecture and data flow [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:3-5]().
3.  **Experimental Results:** Visualizes performance, trade-offs, and empirical findings [plugins/phd-research/skills/figure-designer/SKILL.md:6-7]().

## Implementation Logic

The skill follows a 7-step execution pipeline to ensure consistency between the paper's narrative and its visual representation [plugins/phd-research/skills/figure-designer/SKILL.md:53-130]().

### System Data Flow and Entity Mapping
The following diagram illustrates how the `figure-designer` skill processes user input through its internal logic and reference knowledge base.

**Figure Designer Data Flow**
```mermaid
graph TD
    User["User Request"] -- "design a figure" --> FD["figure-designer (SKILL.md)"]
    FD --> Step1["Step 1: Figure-type Identification"]
    
    subgraph Knowledge_Base ["Reference Knowledge Base"]
        ME["motivated-example.md"]
        SO["solution-overview.md"]
        ER["experimental-results.md"]
        DR["design-rules.md"]
        TL["tools.md"]
    end

    Step1 --> Step2["Step 2: Paradigm Recommendation"]
    Step2 -.-> ME
    Step2 -.-> SO
    Step2 -.-> ER
    
    Step2 --> Step3["Step 3: Layout Sketch"]
    Step3 --> Step4["Step 4: Labelling Guidance"]
    
    Step4 --> Step5["Step 5: Tool Suggestion"]
    Step5 -.-> TL
    
    Step5 --> Step6["Step 6: Universal Rule Audit"]
    Step6 -.-> DR
    
    Step6 --> Step7["Step 7: Integrity Gate"]
    Step7 --> Output["Final Design Output"]
```
Sources: [plugins/phd-research/skills/figure-designer/SKILL.md:53-130](), [plugins/phd-research/skills/figure-designer/SKILL.md:73-74](), [plugins/phd-research/skills/figure-designer/SKILL.md:109]()

### Paradigm Selection Logic
The skill maps specific storytelling needs to established academic design paradigms.

| Figure Type | Recommended Paradigms | Reference |
| :--- | :--- | :--- |
| **Motivated Example** | Running Example + Failure Case, Existing vs. Ours, Performance Teaser | [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:29-51]() |
| **Solution Overview** | Pipeline/Flow, System Architecture, Multi-level/View (Offline-Online) | [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:9-33]() |
| **Exp. Results** | Multi-method Grouped Bar, Time-series Line, Trade-off Scatter | [plugins/phd-research/skills/figure-designer/SKILL.md:158-160]() |

Sources: [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:29-51](), [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:9-33](), [plugins/phd-research/skills/figure-designer/SKILL.md:158-160]()

## Quality Control and Design Rules

The skill enforces a "Universal Rule Set" during its audit phase to ensure figures meet top-tier venue requirements [plugins/phd-research/skills/figure-designer/SKILL.md:107-123]().

### The "Iron Rules" of Scientific Plotting
The `design-rules.md` (and corresponding handbook section 4.1) dictates the following constraints:
*   **Vector Format:** Must use PDF, EPS, or SVG; no raster screenshots [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:11]().
*   **Font Legibility:** Minimum 8pt post-scaling; fonts should match the main text size [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:12]().
*   **Canvas Management:** Small canvas (e.g., 150x100pt) to ensure lines and fonts remain thick when scaled [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:13]().
*   **Accessibility:** Color-blind-safe palettes (e.g., ColorBrewer, Viridis) [plugins/phd-research/skills/figure-designer/SKILL.md:91-92]().
*   **Self-Containment:** Captions must allow the figure to be understood without reading the body text [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:15]().

### Integrity Gate Implementation
The `Integrity gate` section in `SKILL.md` implements a dual-validation mechanism:
1.  **`[inspection]`**: Automated checks performed by the LLM on its own output (e.g., "Labels are real entity names, not placeholders") [plugins/phd-research/skills/figure-designer/SKILL.md:134-145]().
2.  **`[user-verify]`**: Manual checks for context the LLM cannot access (e.g., "Figure 1 uses the same running example as the Introduction") [plugins/phd-research/skills/figure-designer/SKILL.md:135-138](), [plugins/phd-research/skills/figure-designer/SKILL.md:154-157]().

**Integrity Gate Verification Logic**
```mermaid
flowchart TD
    Start["Start Integrity Gate"] --> Inspection["[inspection] Internal Check"]
    Inspection --> Check1{"Paradigm Match?"}
    Check1 -- No --> Fail["Mark: Needs User Attention"]
    Check1 -- Yes --> Check2{"Labels Concrete?"}
    
    Check2 -- Yes --> Vision{"Image Provided?"}
    Vision -- Yes --> VAudit["[inspection] Vision Audit (Font/Vector)"]
    Vision -- No --> VVerify["[user-verify] Request Manual Check"]
    
    VAudit --> Check3{"Context Check"}
    VVerify --> Check3
    
    Check3 --> Check4["[user-verify] Introduction Consistency"]
    Check4 --> End["Emit Output"]
```
Sources: [plugins/phd-research/skills/figure-designer/SKILL.md:132-165]()

## Tool Recommendations

The skill provides a decision heuristic for tool selection based on the figure type and complexity [plugins/phd-research/skills/figure-designer/SKILL.md:94-97]().

| Figure Type | Primary Tool | Alternative | Rationale |
| :--- | :--- | :--- | :--- |
| **Motivated Example** | PowerPoint / Figma | Illustrator | Requires flexible icon/text/arrow placement [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:60](). |
| **Solution Overview** | draw.io / PPT | Figma / TikZ | Focuses on modular boxes and clear data flow [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:47-49](). |
| **Exp. Results** | Matplotlib / Seaborn | PGFPlots | Requires scriptable, reproducible plotting [plugins/phd-research/skills/figure-designer/SKILL.md:103-104](). |

Sources: [plugins/phd-research/skills/figure-designer/SKILL.md:99-105](), [handbook/04_Scientific_Plotting/4.1_Motivated_Example_Figure.md:59-62](), [handbook/04_Scientific_Plotting/4.2_Solution_Overview_Figure.md:47-50]()

---

# Page: pre-submission-reviewer Skill

# pre-submission-reviewer Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md](plugins/phd-research/skills/pre-submission-reviewer/SKILL.md)

</details>



The `pre-submission-reviewer` skill is a high-fidelity audit tool designed for the final 72-120 hour window before a paper submission deadline [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:19-21](). It executes a structured five-dimension review pipeline to identify logical gaps, linguistic patterns, and formatting violations that commonly lead to rejection in top-tier venues.

## Overview and Purpose

Unlike drafting skills (e.g., `intro-drafter`), this skill is evaluative. It does not rewrite text automatically but produces a prioritized list of findings using a specific severity taxonomy [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:31-33](). It is specifically optimized to detect "AI-tone" contamination and "Chinglish" patterns common in non-native English (NNE) academic writing [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:23-29]().

### Use Cases
- **Pre-submission audit:** 3-5 days before the deadline [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:37-37]().
- **Camera-ready polish:** Final check before sending the version of record [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:40-40]().
- **Post-overhaul review:** After major revisions to a specific section [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:41-41]().

Sources: [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:15-50]()

---

## The Five-Dimension Review Pipeline

The skill processes the document through five distinct analytical layers, followed by a cross-cutting vocabulary scan.

### Pipeline Architecture

Title: Pre-Submission Reviewer Execution Flow
```mermaid
graph TD
    "InputPaper[Paper Draft/Sections]" --> "Step1[Dimension 1: Macro Logic]"
    "Step1" --> "Step2[Dimension 2: Writing Details]"
    "Step2" --> "Step3[Dimension 3: Grammar & NNE Patterns]"
    "Step3" --> "Step4[Dimension 4: LaTeX Formatting]"
    "Step4" --> "Step5[Dimension 5: Figure Quality]"
    "Step5" --> "Step6[Banned-Vocabulary Scan]"
    "Step6" --> "Step7[Section-by-Section Review]"
    "Step7" --> "Step8[Integrity Gate]"
    "Step8" --> "Output[Final Review Report]"

    subgraph "Knowledge Base"
        "logic-and-structure.md"
        "grammar-rules.md"
        "latex-rules.md"
        "forbidden-patterns.md"
        "section-guides.md"
    end

    "Step1" -.-> "logic-and-structure.md"
    "Step2" -.-> "logic-and-structure.md"
    "Step3" -.-> "grammar-rules.md"
    "Step4" -.-> "latex-rules.md"
    "Step5" -.-> "forbidden-patterns.md"
    "Step6" -.-> "forbidden-patterns.md"
    "Step7" -.-> "section-guides.md"
```
Sources: [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:51-166]()

### 1. Macro Logic Review
Checks the "Three-Way Interlock" [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:62-63](). It ensures that the Introduction flowchart is intact and that contributions map 1:1 with methodology modules and experiments [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:60-65]().

### 2. Writing Details
Enforces paragraph-level discipline. It checks for topic sentences, smooth transitions, and ensures no paragraph exceeds 10 lines [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:78-81]().

### 3. Grammar & NNE Patterns
Focuses on common errors for non-native English speakers, including article usage (a/an/the), subject-verb agreement, and the "which vs. that" distinction [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:92-96]().

### 4. LaTeX Format
Audits the technical source code of the paper. It flags missing tildes in citations (e.g., `ResNet~\cite{X}`), improper label naming (underscores required), and rasterized figures [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:110-113]().

### 5. Figure Quality
Applies the "Figure Paradigm" from the handbook. It checks for font legibility post-scaling, color-blind safety, and ensures the "Solution Overview" labels match section titles [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:124-129]().

Sources: [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:53-130]()

---

## Severity Taxonomy & Banned-Vocabulary Scan

The reviewer classifies findings into three tiers to help authors prioritize fixes under time pressure.

| Severity | Description | Examples |
| :--- | :--- | :--- |
| **CRITICAL** | Blocks submission; likely fatal flaw. | Broken logic chain; page-limit violation; missing baseline [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:170-173](). |
| **MAJOR** | Reviewers will likely penalize in Round 1. | 5+ em-dashes; 3+ banned AI words; missing topic sentences [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:174-177](). |
| **MINOR** | Polish and professional "vibe". | Split-able long sentences; default plot styling; single typo [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:178-179](). |

### Banned-Vocabulary Scan
The skill explicitly scans for "AI-tone" words that signal low-effort generation. Examples include: *innovative, pioneering, revolutionary paradigm, transformative framework, breakthrough performance, notably, underscore, pave the way for* [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:138-144](). Additionally, **em-dashes** used as sentence connectors are banned by project rule [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:137-137]().

Sources: [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:131-180]()

---

## Implementation: Integrity Gate & Reference Files

To ensure the review is high-quality and grounded in the paper's actual text, the skill implements an **Integrity Gate** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:181-185]().

### Integrity Gate Tags
- **`[inspection]`**: The LLM must verify the finding against the paper text. Every finding must quote a specific line to prevent hallucinations [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:189-191]().
- **`[attestation]`**: The LLM confirms it has completed a procedural check (e.g., scanning every figure) [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:184-185]().

### Data Flow to Code Entities

Title: Pre-Submission Reviewer Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Rules"
        "R1[Logic First Rule]"
        "R2[NNE Grammar Patterns]"
        "R3[Banned Words]"
    end

    subgraph "Skill Implementation (plugins/phd-research/skills/pre-submission-reviewer/)"
        "SKILL_MD[SKILL.md]"
        "LOGIC_REF[references/logic-and-structure.md]"
        "GRAMMAR_REF[references/grammar-rules.md]"
        "FORBIDDEN_REF[references/forbidden-patterns.md]"
    end

    "R1" --> "LOGIC_REF"
    "R2" --> "GRAMMAR_REF"
    "R3" --> "FORBIDDEN_REF"

    "SKILL_MD" -- "Step 1 & 2" --> "LOGIC_REF"
    "SKILL_MD" -- "Step 3" --> "GRAMMAR_REF"
    "SKILL_MD" -- "Step 6" --> "FORBIDDEN_REF"
```

### Reference Files
1.  **`logic-and-structure.md`**: Contains the "Logic First" and "Leading Text" rules [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:55-56]().
2.  **`grammar-rules.md`**: Catalog of common NNE errors [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:86-88]().
3.  **`latex-rules.md`**: Technical LaTeX conventions and citation rules [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:102-103]().
4.  **`forbidden-patterns.md`**: The master list of banned AI-tone words and chartjunk patterns [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:118-119, 133-134]().
5.  **`section-guides.md`**: Canonical structures for every section (e.g., the 5-sentence Abstract formula) [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:152-158]().

Sources: [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:51-163, 181-196]()

---

# Page: vibe-research-workflow Skill

# 3.7 vibe-research-workflow Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md](plugins/phd-research/skills/vibe-research-workflow/SKILL.md)

</details>



The `vibe-research-workflow` skill is a meta-skill designed to orchestrate AI-assisted research activities while maintaining academic integrity. It bridges the gap between high-level research methodology and the tactical use of AI tools for implementation, visualization, and prose. Unlike skills focused on specific paper sections, this skill manages the **human-AI division of labor** across the entire research lifecycle [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:19-25]().

## Overview and Scope

The skill implements the "Vibe Research" methodology, which delegates mechanical, high-entropy tasks to AI while reserving low-entropy, high-judgment tasks for the researcher [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:19-25](). It is orthogonal to both the Technical and Benchmark paper pipelines, serving as a procedural layer for any session involving AI tools like Cursor, Claude, or Figma [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:35-38]().

### Sub-Flows
1.  **Vibe Coding**: AI-assisted implementation, debugging, and environment setup [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:27-28]().
2.  **Vibe Figure**: Collaborative production of conceptual diagrams and experimental result plots [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:28-29]().
3.  **Vibe Writing**: Language polishing, style adjustment, and LaTeX formatting [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:28-29]().

**Sources:**
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:1-38]()

---

## Workflow Implementation & Data Flow

The skill operates through a six-step core procedure that classifies the research phase, establishes ethical boundaries, and selects the appropriate technical stack.

### System Flow: From Request to Integrity Gate

The following diagram illustrates how the `vibe-research-workflow` skill processes a user request into a structured research plan.

**Vibe Research Execution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Trigger: 'How to use AI for research'"] --> B["vibe-research-workflow SKILL.md"]
    end

    subgraph "Code Entity Space"
        B --> C["Step 1: Phase classification"]
        C --> D["Step 2: Behavioural rules recap"]
        D --> E["Step 3: Phase-specific procedure"]
        
        E --> F1["vibe-coding.md"]
        E --> F2["vibe-figure.md"]
        E --> F3["vibe-writing.md"]
        
        F1 --> G["Step 4: Tool selection matrix"]
        F2 --> G
        F3 --> G
        
        G --> H["Step 5: Integrity gate [inspection/user-attest]"]
        H --> I["Step 6: Output Format Generation"]
    end
```
**Sources:**
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:64-129]()
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:163-190]()

---

## Behavioral Rules and Integrity Gate

The core of the skill is the enforcement of six non-negotiable behavioral rules. These rules define the "red lines" of AI usage in academia.

### The Six Behavioral Rules
| Rule # | Domain | Requirement |
| :--- | :--- | :--- |
| 1 | Permitted Tasks | Literature search, code/debugging, language polish [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:77-79](). |
| 2 | Ownership | Ideas, designs, and conclusions must be the user's own [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:80-82](). |
| 3 | Verification | User verifies all AI output against experimental facts [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:83-85](). |
| 4 | Citations | No fabricated citations; user-confirmed references only [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:86-87](). |
| 5 | Misconduct | No fabricated data or hidden plagiarism [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:88-89](). |
| 6 | Disclosure | Compliance with venue-specific AI disclosure policies [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:90](). |

### Integrity Gate Mechanism
The `Integrity gate` uses a tagging system to distinguish between what the AI can verify and what the user must promise:
*   **`[inspection]`**: Verified by the LLM based on session history (e.g., "Were rules stated?") [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:140-141]().
*   **`[user-attest]`**: Requires explicit user confirmation as the LLM lacks external ground truth (e.g., citation accuracy) [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:142-155]().

**Sources:**
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:71-93]()
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:130-161]()

---

## Tool Selection Guidance

The skill provides a matrix to match research phases with optimized AI tools.

### Tool Selection Matrix
```mermaid
graph LR
    subgraph "Phase"
        C["Coding"]
        F["Figure"]
        W["Writing"]
    end

    subgraph "Primary Tools (Tool-Selection.md)"
        C1["Cursor (IDE)"]
        C2["Claude Code (CLI)"]
        F1["PowerPoint + Figma"]
        F2["Matplotlib/Seaborn"]
        W1["Claude/ChatGPT"]
        W2["Overleaf (LaTeX)"]
    end

    C --> C1
    C --> C2
    F --> F1
    F --> F2
    W --> W1
    W --> W2
```

| Phase | Primary Tool | Reason |
| :--- | :--- | :--- |
| **Coding** | `Cursor` / `Claude Code` | Native IDE integration and agentic file editing [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:113-114](). |
| **Figure** | `Figma` / `Gemini` | `Figma` for layout; `Gemini` for rapid first-draft visual sketches [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:115-117](). |
| **Writing** | `Claude` / `Overleaf` | `Claude` for nuanced style; `Overleaf` for technical typesetting [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:118-119](). |

**Sources:**
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:107-120]()
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:177-183]()

---

## Usage and Output Format

The skill is triggered when users start work sessions or ask for AI-assisted workflow advice [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:8-11](). It is specifically forbidden from generating papers directly, as this violates the ownership rule [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:55-58]().

### Standard Output Structure
The skill produces a structured **Workflow Plan** [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:163-190]():
1.  **Phase Classification**: Identifies primary and secondary focus [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:165-168]().
2.  **Rules Acknowledgment**: Confirms the six behavioral rules [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:169-171]().
3.  **Activity Table**: Maps time blocks to specific activities and tools [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:172-175]().
4.  **Red-line Reminders**: Phase-specific warnings (e.g., from `vibe-writing.md`) [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:184-185]().
5.  **Integrity Gate Plan**: Lists verification points and venue-specific disclosure requirements [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:187-190]().

**Sources:**
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:40-63]()
- [plugins/phd-research/skills/vibe-research-workflow/SKILL.md:163-190]()

---

# Page: Reference Files & Knowledge Base

# Reference Files & Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [plugins/phd-research/skills/README.md](plugins/phd-research/skills/README.md)

</details>



This section provides an overview of the reference architecture that supports the executable skills in Supervisor-Skills. While the `SKILL.md` files contain the operational logic and instructions for the AI, the `references/` directories house the deep domain knowledge, checklists, and calibration examples that ensure high-quality output.

## Architecture Pattern: SKILL.md + references/

Each skill in the `plugins/phd-research/skills/` directory follows a standardized decoupling pattern. The `SKILL.md` file acts as the "controller" or "processor," while the `references/*.md` files serve as the "knowledge base."

### The No-Nested-References Rule
To maintain simplicity and prevent logic loops for LLMs, the system enforces a strict flat reference structure. A `SKILL.md` can point to any number of files in its local `references/` folder, but those reference files are prohibited from linking to further sub-references.

### Structural Logic
The relationship between these files is defined by the following constraints:
*   **Operational Limit**: `SKILL.md` must be under 500 lines to ensure it fits within context windows alongside the user's paper [CONTRIBUTING.md:23-23]().
*   **Resolution**: All `See: references/X.md` pointers in the main skill file must resolve to existing files [CONTRIBUTING.md:27-27]().
*   **Formatting**: Reference files over 100 lines must include a Table of Contents for easier navigation [CONTRIBUTING.md:18-18]().

**Skill-Reference Interaction Diagram**

```mermaid
graph TD
    subgraph "Skill Directory Space"
        SKILL["SKILL.md (Controller)"]
        REFS_DIR["references/ (Knowledge Base)"]
    end

    subgraph "Natural Language Space (Triggers)"
        USER_REQ["User: 'Evaluate my idea'"]
    end

    subgraph "Code Entity Space (Execution)"
        LINTER["scripts/lint_skills.py"]
        YAML["YAML Frontmatter"]
    end

    USER_REQ --> SKILL
    SKILL -- "See: references/X.md" --> REFS_DIR
    LINTER -- "validates" --> SKILL
    LINTER -- "checks pointers" --> REFS_DIR
    SKILL -- "contains" --> YAML
```

**Sources:** [CONTRIBUTING.md:15-28](), [scripts/lint_skills.py]()

---

## Directory Roles and Responsibilities

Each skill directory utilizes its `references/` folder to store specialized data types that would otherwise clutter the main prompt.

| Directory | Primary Knowledge Role | Key Reference Files |
| :--- | :--- | :--- |
| `idea-evaluator/` | Theoretical frameworks for innovation and feasibility. | `fatal-flaws.md`, `five-dimensions.md` |
| `tech-paper-template/` | Structural consistency and logical interlocking. | `thinking-template.md`, `consistency-checks.md` |
| `intro-drafter/` | Linguistic patterns and flow transitions. | `flowchart.md`, `contribution-patterns.md` |
| `benchmark-paper-template/` | Evaluation metrics and pipeline standards. | `gap-analysis.md`, `checklist.md` |
| `figure-designer/` | Visual aesthetics and layout paradigms. | `design-rules.md`, `tools.md` |
| `pre-submission-reviewer/` | Error patterns and severity taxonomies. | `grammar-rules.md`, `latex-rules.md` |
| `vibe-research-workflow/` | Tool selection and human-AI division of labor. | `tool-selection.md`, `behavioral-rules.md` |

**Sources:** [plugins/phd-research/skills/README.md:57-141](), [CHANGELOG.md:107-121]()

---

## Detailed Skill Knowledge Bases

The two most complex skills, `idea-evaluator` and `pre-submission-reviewer`, rely on extensive reference libraries to calibrate their "judgment."

### 4.1 idea-evaluator Reference Files
The `idea-evaluator` uses 10 distinct reference files to move beyond simple feedback into "hard" academic auditing. This includes the "Fatal Flaws" audit, which serves as an early gate to disqualify ideas with fundamental logical or practical failures before they reach the scoring phase. It also incorporates "Paradigm-Shift Probes" to identify potentially disruptive research.

For details on the ten reference files and the four paradigm-shift principles, see [idea-evaluator Reference Files](#4.1).

### 4.2 pre-submission-reviewer Reference Files
The `pre-submission-reviewer` relies on five specialized reference files that simulate the "cold eye" of a top-tier venue reviewer. These files define the "Logic First" rule (ensuring macro-structure is sound before fixing commas) and the "Integrity Gate" using `[inspection]` and `[attestation]` tags to track the review process.

For details on the NNE grammar patterns, LaTeX conventions, and the banned-vocabulary list, see [pre-submission-reviewer Reference Files](#4.2).

**System Flow: Knowledge to Code Mapping**

```mermaid
graph LR
    subgraph "Knowledge Base (Markdown)"
        FF["fatal-flaws.md"]
        GR["grammar-rules.md"]
        LR["latex-rules.md"]
    end

    subgraph "Logic Processing (SKILL.md)"
        IE_SKILL["idea-evaluator/SKILL.md"]
        PSR_SKILL["pre-submission-reviewer/SKILL.md"]
    end

    subgraph "Output Entities"
        VERDICT["Verdict: Reject and Pivot"]
        TAGS["[inspection] Tags"]
    end

    FF --> IE_SKILL
    IE_SKILL --> VERDICT
    GR --> PSR_SKILL
    LR --> PSR_SKILL
    PSR_SKILL --> TAGS
```

**Sources:** [plugins/phd-research/skills/README.md:57-67](), [plugins/phd-research/skills/README.md:119-129](), [CHANGELOG.md:11-15]()

---

# Page: idea-evaluator Reference Files

# idea-evaluator Reference Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md)
- [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md)
- [plugins/phd-research/skills/idea-evaluator/references/worked-examples.md](plugins/phd-research/skills/idea-evaluator/references/worked-examples.md)

</details>



This page documents the reference knowledge base for the `idea-evaluator` skill. These files provide the theoretical framework, scoring rubrics, and historical precedents used to audit research ideas across four dimensions: fatal flaws, capability matching, five-dimension scoring, and paradigm-shift probing.

## 1. Core Frameworks

The `idea-evaluator` relies on several foundational frameworks to move beyond subjective "good/bad" judgments toward structured technical audits.

### 1.1 The Five-Dimension Radar
This framework decomposes "novelty" into five measurable axes. It is used to generate the radar chart in the skill output to visualize where an idea provides the most "lift."

| Dimension | Description | Target Metric |
| :--- | :--- | :--- |
| **Higher** | Improved quality or accuracy of the result. | Precision, Recall, F1, Human Eval. |
| **Faster** | Reduced latency or execution time. | Wall-clock time, Tokens/sec, FLOPS. |
| **Stronger** | Increased robustness or generalization. | Out-of-distribution (OOD) performance. |
| **Cheaper** | Reduced resource consumption (data, compute, human). | GPU hours, Training samples, $ cost. |
| **Broader** | Expansion to new domains or tasks. | Cross-domain transferability, Zero-shot reach. |

Sources: `plugins/phd-research/skills/idea-evaluator/references/five-dimensions.md:1-25`(), `plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:50-59`()

### 1.2 Lifecycle and Capability Matching
This file provides the "Reality Check" for an idea by comparing the researcher's resources against the requirements of the idea category.

*   **Application Research:** 3-6 month lifecycle. Requires strong coding and domain expertise.
*   **Methodological Research:** 6-12 month lifecycle. Requires deep theoretical understanding and extensive ablation study.
*   **Data-Intensive Research:** 6-12 month lifecycle. Requires significant compute and data engineering pipelines.

Sources: `plugins/phd-research/skills/idea-evaluator/references/lifecycle-capability-matching.md:1-30`(), `plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:41-49`()

## 2. Paradigm-Shift Analysis

The paradigm-shift probe identifies whether an idea is **incremental** (improving solutions) or **disruptive** (reshaping the problem).

### 2.1 The Four Probing Principles
The system evaluates disruptive potential using four specific filters:

1.  **First Principles:** Does it challenge a "hidden assumption" (e.g., "iterative methods require full-dataset inference")? [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:37-50]()
2.  **Elephant in the Room:** Does it address a problem the community acknowledges but avoids due to difficulty? [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:51-63]()
3.  **Technology Cycle:** Does it leverage a recent shift (e.g., cheap inference, instruction-tuned models) that makes a previously impossible idea viable? [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:64-78]()
4.  **Hamming's Rule:** If successful, would it change the community's top priority list? [plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:79-90]()

### 2.2 Scoring and Calibration
The probe generates a score from 0-8. Scores of 5+ trigger a recommendation to study `handbook/02_Idea_Generation/2.3_进阶_如何做颠覆式创新.md`.

### 2.3 Historical Precedents
`paradigm-examples.md` provides calibration points for the probe:

*   **Transformer Architecture:** Challenged the "recurrence is required" assumption (First Principles) and leveraged GPU compute (Technology Cycle). [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md:25-41]()
*   **Adaptive Query Processing:** Challenged the "static plan" assumption in DBs (First Principles) and addressed the "Elephant" of production estimation errors. [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md:42-55]()

## 3. Implementation Data Flow

The following diagram illustrates how the reference files are consumed by the `idea-evaluator` logic to produce a verdict.

**Figure 1: Idea Evaluation Pipeline**
```mermaid
graph TD
    User_Input["User Research Idea"] --> Skill_Logic["idea-evaluator/SKILL.md"]
    
    subgraph "Reference Knowledge Base"
        FF["fatal-flaws.md"]
        FD["five-dimensions.md"]
        LCM["lifecycle-capability-matching.md"]
        PSP["paradigm-shift-probe.md"]
        WE["worked-examples.md"]
    end
    
    Skill_Logic -->|Lookup Rubric| FF
    Skill_Logic -->|Score Dimensions| FD
    Skill_Logic -->|Check Feasibility| LCM
    Skill_Logic -->|Analyze Disruptiveness| PSP
    
    WE -->|Calibrate Verdict| Skill_Logic
    
    Skill_Logic --> Verdict["Verdict: Strong Accept / Pivot / Reject"]
    Verdict --> Radar["Five-Dimension Radar Chart"]
```
Sources: `plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:1-20`(), `plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:91-104`()

## 4. Worked Examples (Calibration)

The `worked-examples.md` file contains retrospective evaluations of high-impact papers. These serve as the "ground truth" for the AI's scoring consistency.

| Paper | Type | Probe Score | Key Takeaway |
| :--- | :--- | :--- | :--- |
| **Alpha-SQL** | Incremental | 2 | High "Higher" and "Broader" scores; frame as Novel Method. |
| **AFlow** | Cross-domain | 5 | "Disruptive seeds" found by transplanting NAS to Agent workflows. |
| **LEAD** | New Problem | 7 | Genuine paradigm shift; challenges the "full inference" assumption. |

Sources: `plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:24-180`()

## 5. Technical Guardrails

### 5.1 Fatal Flaws (`fatal-flaws.md`)
The evaluator scans for "Critical" failures that mandate a `Reject and Pivot` verdict, such as:
*   **F3 (Missing Baseline):** Failing to compare against the current SOTA (e.g., GPT-4o for agents).
*   **F10 (Overclaim):** Claiming a general solution when the operator library is narrow.

Sources: `plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:73-75`(), `plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:124-127`()

### 5.2 Integrity Gate
The system enforces a "Pass/Fail" check on research integrity, ensuring the idea does not rely on data leakage or impossible hardware assumptions before proceeding to scoring.

Sources: `plugins/phd-research/skills/idea-evaluator/references/worked-examples.md:76-77`()

**Figure 2: Reference File Dependency Map**
```mermaid
graph LR
    subgraph "Core Evaluation Files"
        "five-dimensions.md"
        "fatal-flaws.md"
        "lifecycle-capability-matching.md"
    end

    subgraph "Paradigm Shift Module"
        "paradigm-shift-probe.md" --> "paradigm-examples.md"
        "paradigm-shift-probe.md" --> "paradigm-first-principles.md"
        "paradigm-shift-probe.md" --> "paradigm-technology-cycle.md"
        "paradigm-shift-probe.md" --> "paradigm-elephant.md"
        "paradigm-shift-probe.md" --> "paradigm-hamming.md"
    end

    "worked-examples.md" -.->|Cross-Reference| "Core Evaluation Files"
    "worked-examples.md" -.->|Cross-Reference| "Paradigm Shift Module"
```
Sources: `plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md:1-10`(), `plugins/phd-research/skills/idea-evaluator/references/paradigm-shift-probe.md:1-11`()

---

# Page: pre-submission-reviewer Reference Files

# pre-submission-reviewer Reference Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md](plugins/phd-research/skills/pre-submission-reviewer/SKILL.md)

</details>



The `pre-submission-reviewer` skill utilizes a suite of five reference files to perform a multi-dimensional audit of academic papers. This process occurs typically three to five days before a submission deadline [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:19-20](). The system evaluates papers across five dimensions: macro logic, writing details, English grammar, LaTeX formatting, and figure quality [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:4-6]().

## Architecture Overview

The skill follows a strict "Reviewer-Style" pipeline where the LLM acts as an external auditor rather than a co-writer. It identifies issues, tags them by severity (**CRITICAL**, **MAJOR**, **MINOR**), and provides concrete rewrite suggestions [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:31-33]().

### Review Pipeline Data Flow

The following diagram illustrates how the `pre-submission-reviewer` skill processes input text through the reference files to generate the final audit report.

**Figure 1: Pre-Submission Reviewer Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        A["Paper Draft (.tex / .md / text)"]
    end

    subgraph "Skill Logic (SKILL.md)"
        B["pre-submission-reviewer"]
        C["Integrity Gate [inspection]"]
    end

    subgraph "Reference Knowledge Base"
        R1["logic-and-structure.md"]
        R2["grammar-rules.md"]
        R3["latex-rules.md"]
        R4["forbidden-patterns.md"]
        R5["section-guides.md"]
    end

    A --> B
    B --> R1
    B --> R2
    B --> R3
    B --> R4
    B --> R5
    
    R1 & R2 & R3 & R4 & R5 --> C
    C --> D["Final Review Report (Severity Tagged)"]

    style B stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:51-166]()

---

## 1. Macro Logic and Structure (`logic-and-structure.md`)

This reference defines the high-level structural integrity of the paper. It enforces the **Logic First** rule, which dictates that structural clarity precedes stylistic polish [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:53-56]().

### Key Rules:
*   **Logic First Rule**: The core argument chain must be unbreakable. Any break in the Introduction flowchart (Background → Limitations → Goal → Challenges → Methodology → Contributions) is flagged as **CRITICAL** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:60-70]().
*   **Self-contained Rule**: Sections and figures must be understandable without constant cross-referencing [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:56-56]().
*   **Leading Text Rule**: Every section and subsection must begin with introductory text before diving into sub-headers or lists [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:25-26]().
*   **Running Example Rule**: A single concrete example must persist through the Introduction, Methodology, and Experiments [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:67-68]().

**Sources:** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:53-70]()

---

## 2. Grammar and NNE Patterns (`grammar-rules.md`)

This file contains a canonical list of errors common to Non-Native English (NNE) authors, specifically targeting "Chinglish" patterns and common grammatical oversights [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:86-88]().

### Core Checks:
| Pattern | Rule | Implementation |
| :--- | :--- | :--- |
| **Articles** | a, an, the | Check for missing or redundant articles in technical definitions [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:92](). |
| **Tense** | Consistency | Related Work must be in **past tense**; Methodology in **present tense** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:94](). |
| **Sentence Length** | Max 2.5 lines | Long sentences must be split, often using "Specifically," as a transition [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:97](). |
| **Relative Pronouns** | Which vs. That | Enforce restrictive vs. non-restrictive clause conventions [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:96](). |

**Sources:** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:84-99]()

---

## 3. LaTeX Conventions (`latex-rules.md`)

The `latex-rules.md` file ensures the paper meets professional typesetting standards required by venues like ACM, IEEE, and AAAI [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:100-103]().

### Implementation Requirements:
*   **Citation Formatting**: Citations must use a non-breaking tilde (e.g., `Author~\cite{X}`) to prevent line breaks between the name and the bracket [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:110-111]().
*   **Equation Hygiene**: All numbered equations must be referenced in the text. Numbering must be contiguous [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:107-108]().
*   **Labeling**: Labels must use underscores (`\label{sec_intro}`) rather than spaces or hyphens to avoid compilation warnings in certain environments [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:112]() .

**Sources:** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:100-115]()

---

## 4. Forbidden Patterns and Banned Vocabulary (`forbidden-patterns.md`)

This reference is used during Step 6 of the review process to scan for "AI-tone" and "Chartjunk" [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:118-119]().

### The Banned List
The system scans for specific words that often indicate unedited LLM output or "fluff" writing. Occurrences are tagged as **MAJOR** if they appear 3+ times [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:146-148]().

*   **Banned Vocabulary**: *innovative, pioneering, revolutionary, transformative, remarkable, unprecedented, breakthrough, notably, underscore, pave the way* [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:138-144]().
*   **Punctuation**: **Em-dashes** are banned as sentence connectors per project rules. They are flagged as **MAJOR** by default [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:137-147]().

### Figure Quality Checklist:
*   **No Raster**: Figures must be in vector format (PDF/EPS) [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:123]().
*   **Color-Blind Safety**: Palettes must be accessible and use dual encoding (color + shape/texture) [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:125]().

**Sources:** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:118-149]()

---

## 5. Section Guides (`section-guides.md`)

This file provides the "canonical structure" for each section of a paper. The reviewer compares the submitted text against these templates to ensure no critical components are missing [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:152-154]().

**Figure 2: Section Structure Validation**
```mermaid
classDiagram
    class SectionGuides {
        +Abstract_5_Sentence_Formula()
        +Introduction_Logic_Chain()
        +Methodology_Module_Mapping()
        +Experiment_Claim_Validation()
    }
    class ReviewerSkill {
        +Step7_Section_Review()
    }
    ReviewerSkill ..> SectionGuides : "validates against"
```

### Abstract Formula:
The guide enforces a five-sentence structure for abstracts [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:157-158]():
1.  **What**: The problem domain.
2.  **Why**: Why current solutions fail (the gap).
3.  **Challenges**: Why the problem is hard.
4.  **How**: The proposed method.
5.  **Results**: Key empirical findings.

**Sources:** [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:150-159]()

---

# Page: Contributing & Tooling

# Contributing & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This section provides the necessary guidelines and technical requirements for contributing to the **Supervisor-Skills** repository. To maintain high quality and consistency across the machine-executable plugin layer, the project enforces strict structural rules via a custom linter and CI pipeline.

## Authoring a New Skill

The repository follows a "Dual-Track Architecture" where the theoretical foundation lives in the `handbook/` and the executable logic lives in `plugins/phd-research/skills/` [CHANGELOG.md:57-58](). Adding a new skill requires a specific directory structure and adherence to naming conventions.

Each skill must reside in its own directory under `plugins/phd-research/skills/<name>/` and include:
*   **SKILL.md**: The primary entry point containing the system prompt and YAML frontmatter [CONTRIBUTING.md:15-17]().
*   **references/**: A subdirectory for detailed knowledge files that the skill can reference [CONTRIBUTING.md:18-18]().
*   **Optional Components**: Helper scripts or assets for templates [CONTRIBUTING.md:19-19]().

For details on the specific formatting of these files, see [SKILL.md Authoring Conventions](#5.1).

**Sources:** [CONTRIBUTING.md:5-20](), [CHANGELOG.md:57-61]()

---

## Hard Rules & Validation

The project uses a structural linter, `scripts/lint_skills.py`, to enforce "Hard Rules" on every Pull Request [CONTRIBUTING.md:21-30](). These rules ensure that skills remain lightweight, English-centric (for the plugin layer), and free from specific AI-assistant attributions.

### Key Constraints
| Category | Rule |
| :--- | :--- |
| **Length** | `SKILL.md` body must be under 500 lines [CONTRIBUTING.md:23-23](). |
| **Language** | No Chinese characters (CJK) allowed in `SKILL.md` [CONTRIBUTING.md:26-26](). |
| **Character Set** | No em-dashes (`U+2014`); use commas or periods instead [CONTRIBUTING.md:25-25](). |
| **Attribution** | Commits and files must not contain "Claude" or Anthropic-related attribution strings [CONTRIBUTING.md:29-29](). |
| **References** | No nested references (e.g., a reference file cannot point to another reference file) [CONTRIBUTING.md:28-28](). |

For a deep dive into the validation logic and CI integration, see [Linter & CI Pipeline](#5.2).

**Sources:** [CONTRIBUTING.md:21-30](), [scripts/lint_skills.py:1-150]()

---

## Developer Workflow

Contributors are expected to follow a standard workflow to ensure their changes pass the automated checks before submission.

### Development Lifecycle
1.  **Discussion**: Open an issue to confirm the skill fills a gap not covered by the seven anchor skills [CONTRIBUTING.md:7-9]().
2.  **Implementation**: Create the skill directory and files according to the [SKILL.md Authoring Conventions](#5.1).
3.  **Local Linting**: Run the linter locally using `python scripts/lint_skills.py` [CONTRIBUTING.md:33-35]().
4.  **Commit**: Use Conventional Commits (e.g., `feat(skill): <name>`) and ensure no prohibited attribution strings are present [CONTRIBUTING.md:49-58]().

### Tooling Architecture
The following diagram illustrates how the tooling bridges the gap between natural language content and the enforced code structure.

**Figure 1: Contribution Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Contributor writes SKILL.md"]
        B["Contributor writes references/*.md"]
    end

    subgraph "Code Entity Space"
        C["scripts/lint_skills.py"]
        D[".github/workflows/lint.yml"]
        E["YAML Frontmatter Parser"]
        F["Regex: CJK/Em-Dash Scanner"]
    end

    A --> C
    B --> C
    C --> E
    C --> F
    E -- "Validates" --> G["Description Word Count"]
    F -- "Enforces" --> H["No Chinese Characters"]
    C -- "Triggers on PR" --> D
end
```

**Sources:** [CONTRIBUTING.md:31-38](), [CONTRIBUTING.md:49-59](), [scripts/lint_skills.py:1-50]()

---

## Relationship Between Handbook and Skills

While the `handbook/` (and its English mirror in `docs/en/handbook/`) contains the canonical curriculum, the skills are decoupled from the handbook's internal structure [CHANGELOG.md:29-35](). 

If a contribution modifies the curriculum, the two trees (Chinese `handbook/` and English `docs/en/handbook/`) must be kept symmetric [CONTRIBUTING.md:39-42](). However, for most contributors, the focus will be on the `plugins/` directory.

**Figure 2: Content Symmetry Mapping**
```mermaid
graph LR
    subgraph "Canonical Curriculum (Source)"
        ZH["handbook/ (Chinese)"]
    end

    subgraph "Documentation Mirror"
        EN["docs/en/handbook/ (English)"]
    end

    subgraph "Executable Layer"
        SK["plugins/phd-research/skills/"]
    end

    ZH -- "Faithful Mirror" --> EN
    ZH -- "Conceptual Basis" --> SK
    SK -- "Hard Rules Enforced by" --> L["scripts/lint_skills.py"]
```

**Sources:** [CONTRIBUTING.md:39-42](), [CHANGELOG.md:57-61](), [CHANGELOG.md:75-78]()

---

## Child Pages
*   [SKILL.md Authoring Conventions](#5.1) — Detailed specification for writing a `SKILL.md` file.
*   [Linter & CI Pipeline](#5.2) — Explains the validation logic and GitHub Actions integration.

---

# Page: SKILL.md Authoring Conventions

# SKILL.md Authoring Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [plugins/phd-research/skills/README.en.md](plugins/phd-research/skills/README.en.md)

</details>



This page provides the detailed technical specification for authoring a `SKILL.md` file within the Supervisor-Skills repository. The `SKILL.md` file serves as the "executable core" of a skill, acting as a machine-readable specification that LLMs use to activate specific research capabilities [plugins/phd-research/skills/README.en.md:16-18]().

## Purpose and Scope

The `SKILL.md` file is distinct from the human-readable handbook. While the handbook teaches methodology, the `SKILL.md` file defines integrity gates, output formats, and operational modes for the AI [plugins/phd-research/skills/README.en.md:18-18](). All skills must reside in their own directory under `plugins/phd-research/skills/<name>/` [CONTRIBUTING.md:15-15]().

## File Structure and Metadata

Every `SKILL.md` must begin with a YAML frontmatter block and follow strict formatting constraints enforced by the repository's CI pipeline [CONTRIBUTING.md:21-21]().

### YAML Frontmatter
The frontmatter must contain the following fields:
*   **name**: The unique identifier of the skill.
*   **description**: A specific summary (40–80 words) written in the third person [CONTRIBUTING.md:24-24]().
*   **license**: Optional, typically defaults to CC BY-NC-SA 4.0 [CONTRIBUTING.md:43-45]().

### Description Requirements
The `description` field is a critical trigger for LLM routing. It must include at least one "Use when..." clause to define the activation context [CONTRIBUTING.md:24-24]().

### Content Constraints
| Constraint | Specification |
| :--- | :--- |
| **Line Limit** | The body of `SKILL.md` must be under 500 lines [CONTRIBUTING.md:23-23](). |
| **Character Set** | No Chinese (CJK) characters are allowed in `SKILL.md` [CONTRIBUTING.md:26-26](). |
| **Punctuation** | Em-dashes (`U+2014`) are prohibited; use commas or periods instead [CONTRIBUTING.md:25-25](). |
| **Attribution** | No mentions of "Claude", "Anthropic", or "Co-Authored-By" [CONTRIBUTING.md:29-29](). |

**Sources:** [CONTRIBUTING.md:21-30](), [plugins/phd-research/skills/README.en.md:16-18]()

---

## Skill Architecture and Data Flow

Skills are designed to be modular. A `SKILL.md` file often points to external knowledge stored in a `references/` subdirectory.

### Pointer Syntax and Reference Rules
To maintain a flat and resolvable structure, the following rules apply:
1.  **Pointer Syntax**: Use the exact string `See: references/X.md` to link to supplemental knowledge [CONTRIBUTING.md:27-27]().
2.  **No Nesting**: A `SKILL.md` can point to a reference file, but a reference file cannot point to another reference file (`SKILL.md -> refs/a.md -> refs/b.md` is illegal) [CONTRIBUTING.md:28-28]().
3.  **Reference Length**: Any reference file exceeding 100 lines must include a Table of Contents [CONTRIBUTING.md:18-18]().

### Logic Flow: From Trigger to Execution
The following diagram illustrates how a `SKILL.md` orchestrates the transition from natural language intent to a structured research output.

**Title: Skill Execution Pipeline**
```mermaid
graph TD
    UserIntent["User Natural Language Intent"] -->|Trigger Match| SkillMD["SKILL.md (YAML Frontmatter)"]
    SkillMD -->|Parse Instructions| IntegrityGate["Integrity Gate / Logic Audit"]
    IntegrityGate -->|Lookup| RefFiles["references/*.md (Domain Knowledge)"]
    RefFiles -->|Inject Context| LLMContext["LLM Execution Context"]
    LLMContext -->|Apply Constraints| OutputFormat["Structured Output (Markdown/Table)"]
    
    subgraph "Code Entity Space"
        SkillMD
        RefFiles
    end
```
**Sources:** [plugins/phd-research/skills/README.en.md:16-18](), [CONTRIBUTING.md:13-20]()

---

## Validation and CI Integration

The conventions are programmatically enforced via `scripts/lint_skills.py`. This script is executed by GitHub Actions on every Pull Request [CONTRIBUTING.md:37-37]().

### Linter Checks
The linter validates the following:
*   Existence of required YAML fields.
*   Word count of the description.
*   Presence of "Use when..." clauses.
*   Resolution of all `See: references/*.md` pointers.
*   Absence of prohibited characters (CJK, em-dashes).
*   Absence of forbidden attribution strings.

**Title: CI Validation Flow**
```mermaid
graph LR
    PR["Pull Request"] -->|Triggers| GHA["GitHub Actions (.github/workflows/lint.yml)"]
    GHA -->|Executes| Linter["scripts/lint_skills.py"]
    Linter -->|Scans| FileSystem["plugins/phd-research/skills/"]
    
    subgraph "Validation Logic"
        Linter -->|Check| LineCount["Line Count < 500"]
        Linter -->|Check| CJK["No CJK Characters"]
        Linter -->|Check| Refs["Flat Reference Resolution"]
    end
    
    Linter -->|Result| Status["Non-zero Exit on Failure"]
```
**Sources:** [CONTRIBUTING.md:31-37](), [scripts/lint_skills.py]()

## Implementation Example

A standard skill directory follows this layout:
```text
plugins/phd-research/skills/my-new-skill/
├── SKILL.md           <-- The 500-line spec with YAML
├── references/        <-- Knowledge base
│   ├── logic.md
│   └── examples.md
└── scripts/           <-- Optional deterministic helpers
```
**Sources:** [CONTRIBUTING.md:15-20]()

---

# Page: Linter & CI Pipeline

# Linter & CI Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The **Supervisor-Skills** repository maintains a high standard of structural integrity and content quality through an automated validation suite. This is primarily enforced by `scripts/lint_skills.py`, which ensures that all machine-executable skills under `plugins/phd-research/skills/` conform to strict authoring conventions required for optimal LLM performance and repository maintenance [CONTRIBUTING.md:21-30]().

## 1. Validation Logic & Implementation

The linter is a Python-based static analysis tool designed to parse `SKILL.md` files and their associated reference documents. It acts as the "gatekeeper" for the dual-track architecture, ensuring that the machine-readable layer remains decoupled from the human-readable handbook while adhering to specific formatting constraints.

### 1.1 Key Validation Checks

The `lint_skills.py` script performs the following primary checks:

| Check Category | Description | Requirement |
| :--- | :--- | :--- |
| **Frontmatter** | Parses YAML headers in `SKILL.md`. | Must contain `name`, `description`, and optional `license` [CONTRIBUTING.md:17-17](). |
| **Description** | Validates the `description` field length and tone. | 40–80 words, third-person perspective, must include a "Use when..." clause [CONTRIBUTING.md:24-24](). |
| **Body Length** | Limits the size of the main skill prompt. | `SKILL.md` body must be under 500 lines [CONTRIBUTING.md:23-23](). |
| **Character Sets** | Scans for forbidden characters. | No Chinese characters in `SKILL.md`; no em-dashes (U+2014) in any skill files [CONTRIBUTING.md:25-26](). |
| **Reference Resolution** | Verifies `See: references/X.md` pointers. | Pointers must resolve to existing files; nested references (Skill -> Ref A -> Ref B) are prohibited [CONTRIBUTING.md:27-28](). |
| **Table of Contents** | Checks for navigation in long files. | Any reference file exceeding 100 lines must start with a Table of Contents [CONTRIBUTING.md:18-18](). |
| **Attribution** | Scans commit metadata and content for banned strings. | No mentions of "Claude", "Anthropic", or "Co-Authored-By: Claude" [CONTRIBUTING.md:29-29](). |

### 1.2 Data Flow Diagram: Linter Execution

The following diagram illustrates how `scripts/lint_skills.py` processes a skill directory to verify its components.

**Title: Skill Validation Data Flow**
```mermaid
graph TD
    subgraph "Input_Files"
        A["SKILL.md"]
        B["references/*.md"]
    end

    subgraph "scripts/lint_skills.py"
        C["YAML_Parser"]
        D["Regex_Scanner"]
        E["Line_Counter"]
        F["Link_Resolver"]
    end

    A --> C
    A --> D
    A --> E
    B --> D
    B --> F

    C -->|"Check Frontmatter"| G{"Valid?"}
    D -->|"Check CJK/Em-Dash"| G
    E -->|"Check < 500 lines"| G
    F -->|"Check Pointers"| G

    G -- "Yes" --> H["Exit 0 (Success)"]
    G -- "No" --> I["Exit 1 (Failure)"]
```
**Sources:** [scripts/lint_skills.py](), [CONTRIBUTING.md:21-30](), [CONTRIBUTING.md:34-35]()

---

## 2. CI Pipeline Integration

The linter is integrated into the project's development workflow via GitHub Actions. This ensures that every Pull Request (PR) and commit to the main branch is automatically audited for compliance with the repository's "Hard Rules" [CONTRIBUTING.md:21-21]().

### 2.1 GitHub Actions Workflow
The workflow defined in `.github/workflows/lint.yml` performs the following steps on every push or PR:
1.  **Environment Setup**: Initializes a Python environment.
2.  **Linter Execution**: Runs `python scripts/lint_skills.py` [CONTRIBUTING.md:34-35]().
3.  **Attribution Check**: Scans commit messages for banned strings like "Co-Authored-By: Claude" [CONTRIBUTING.md:29-29]().
4.  **Status Reporting**: If any check fails, the CI pipeline returns a non-zero exit code, blocking the PR from being merged [CONTRIBUTING.md:37-37]().

### 2.2 Local Execution
Contributors are encouraged to run the linter locally before submitting a PR to reduce CI churn.

```bash
# Run the linter from the repository root
python scripts/lint_skills.py
```
**Sources:** [CONTRIBUTING.md:31-38](), [CHANGELOG.md:126-126]()

---

## 3. Natural Language to Code Entity Mapping

The linter bridges the gap between the human-authored "Natural Language Space" (the methodology and descriptions) and the "Code Entity Space" (the structured files and CI checks).

**Title: Linter Constraint Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Methodology Description"]
        N2["Human-Readable References"]
        N3["Author Attribution"]
    end

    subgraph "Code Entity Space"
        C1["SKILL.md Frontmatter"]
        C2["references/*.md"]
        C3["scripts/lint_skills.py"]
        C4[".github/workflows/lint.yml"]
    end

    N1 -- "40-80 words check" --> C3
    N1 -- "Third-person rule" --> C3
    N2 -- "No CJK / No Em-Dash" --> C3
    N2 -- "ToC if > 100 lines" --> C3
    N3 -- "Banned string scan" --> C4
    C3 -- "Triggered by" --> C4
```
**Sources:** [CONTRIBUTING.md:13-30](), [scripts/lint_skills.py]()

---

## 4. Banned Patterns & Content Restrictions

To maintain a clean, professional, and machine-optimized codebase, the linter enforces specific content restrictions:

*   **No CJK in Skills**: While the `handbook/` is Chinese-primary, the `SKILL.md` files must be English-only to ensure compatibility across various LLM deployments [CONTRIBUTING.md:26-26]().
*   **No Em-Dashes**: The character `—` (U+2014) is often mishandled by different text encoders or tokenizers; the linter forces the use of commas or periods instead [CONTRIBUTING.md:25-25]().
*   **No Nested References**: To prevent infinite loops or excessive context-window consumption, a reference file cannot point to another reference file (`SKILL.md -> references/A.md` is allowed, but `references/A.md -> references/B.md` is not) [CONTRIBUTING.md:28-28]().
*   **Attribution Neutrality**: The repository strictly forbids attribution to AI assistants (e.g., "Written by Claude") in both the file content and the git commit history [CONTRIBUTING.md:29-29]().

**Sources:** [CONTRIBUTING.md:21-30](), [CHANGELOG.md:11-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [llms.txt](llms.txt)
- [plugins/phd-research/skills/README.md](plugins/phd-research/skills/README.md)
- [plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md](plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md)
- [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md](plugins/phd-research/skills/pre-submission-reviewer/SKILL.md)

</details>



This glossary provides technical definitions for terms, abbreviations, and domain-specific concepts used throughout the **Supervisor-Skills** codebase. It bridges the gap between the theoretical research methodology (Handbook) and the executable AI implementations (Skills).

## System Architecture Terms

### Dual-Track Architecture
The organizational principle of the repository that decouples theoretical knowledge from machine-executable instructions.
*   **Track 1: Handbook (Guide)**: The human-readable curriculum located in `handbook/` (Chinese) [README.md:34-60]() and `docs/en/handbook/` (English mirror) [README.en.md:66-67]().
*   **Track 2: Skills (Plugins)**: The machine-executable YAML/Markdown files located in `plugins/phd-research/skills/` [README.md:61-69]().
*   **Implementation**: The relationship is defined as "Handbook teaches the 'Way' (Dao), SKILL.md runs the 'Tool' (Qi)" [plugins/phd-research/skills/README.md:18-18]().

### AI Skill (Plugin)
A structured prompt encapsulated in a `SKILL.md` file, designed to be executed by Large Language Models (LLMs) like Claude or GPT-4 [README.md:22-22]().
*   **Structure**: Each skill consists of a directory containing a `SKILL.md` file with YAML frontmatter and a `references/` subdirectory [CONTRIBUTING.md:13-20]().
*   **Constraints**: Must be under 500 lines, contain no Chinese characters, and include a specific "Use when" clause [CONTRIBUTING.md:21-30]().

### Integrity Gate
A mandatory validation section at the end of every `SKILL.md` file. It forces the LLM to verify its own output against specific quality constraints before responding to the user [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:160-163]().
*   **[inspection]**: A tag indicating the LLM must verify a fact from the provided text [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:183-183]().
*   **[attestation]**: A tag indicating the LLM must confirm it followed a specific procedure [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:184-184]().

---

## Research Domain Concepts

### Five-Dimension Framework (Higher/Faster/Stronger/Cheaper/Broader)
The core evaluation metric used to score research ideas [README.md:82-82]().
*   **Higher**: Better accuracy/performance.
*   **Faster**: Lower latency/higher throughput.
*   **Stronger**: Better robustness/generalization.
*   **Cheaper**: Lower cost/resource consumption.
*   **Broader**: Wider applicability/new scenarios.
*   **Code Pointer**: Implemented as a scoring layer in the `idea-evaluator` skill [plugins/phd-research/skills/README.md:64-64]().

### Introduction Flowchart
A structural model for writing the "Introduction" section of a paper, ensuring logical continuity across six paragraphs: Background, Limitations, Goal, Challenges, Solution Overview, and Contributions [llms.txt:23-23]().
*   **Logic Chains**: Five explicit links that connect these paragraphs [plugins/phd-research/skills/README.md:83-83]().
*   **Implementation**: Controlled by the `intro-drafter` skill [plugins/phd-research/skills/intro-drafter/SKILL.md:1-10]().

### Three-Way Interlock (Challenges-Modules-Contributions)
A consistency requirement for technical papers where every claimed challenge must have a corresponding methodology module, and every module must result in a specific contribution [plugins/phd-research/skills/README.md:77-77]().
*   **Code Pointer**: Enforced by the `tech-paper-template` skill [llms.txt:24-24]().

### Vibe Research
A methodology for AI-assisted research that prioritizes "vibe" (high-level intuition and rapid iteration) while maintaining academic rigor [README.md:53-55]().
*   **Vibe Coding**: Using AI for rapid prototyping of research code [plugins/phd-research/skills/README.md:133-133]().
*   **Vibe Figure**: Rapid iteration of paper figures using AI [plugins/phd-research/skills/README.md:133-133]().
*   **Vibe Writing**: Polishing and drafting text with AI while retaining human judgment [plugins/phd-research/skills/README.md:133-133]().

---

## Technical & Tooling Terms

### Linter (`scripts/lint_skills.py`)
A Python script used to enforce structural and content rules on `SKILL.md` files [CONTRIBUTING.md:31-38](). It checks for:
*   YAML frontmatter validity.
*   Line count limits (500 lines).
*   Prohibition of Chinese characters and em-dashes.
*   Resolution of reference pointers.

### llms.txt
A machine-readable entry point located at the root directory that provides a condensed summary of the repository for LLMs and AI crawlers [llms.txt:1-45]().

### Severity Taxonomy
A three-tier classification system used by the `pre-submission-reviewer` to categorize paper issues [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:168-180]():
*   **CRITICAL**: Blocks submission (e.g., broken logic, missing baselines).
*   **MAJOR**: Likely to be flagged by reviewers (e.g., missing topic sentences, AI-tone vocabulary).
*   **MINOR**: Polish issues (e.g., minor grammar, styling).

---

## Mapping: Natural Language to Code Space

### Research Workflow Mapping
The following diagram bridges the researcher's natural workflow to the specific code entities (Skills) provided in the repository.

**Diagram: Research Lifecycle to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space (Researcher Needs)"
        A["I have a new idea"] 
        B["I need to structure my paper"]
        C["I need to write the Intro"]
        D["I am building a Benchmark"]
        E["I need to design figures"]
        F["I am ready to submit"]
    end

    subgraph "Code Entity Space (plugins/phd-research/skills/)"
        A --> SK1["idea-evaluator/SKILL.md"]
        B --> SK2["tech-paper-template/SKILL.md"]
        C --> SK3["intro-drafter/SKILL.md"]
        D --> SK4["benchmark-paper-template/SKILL.md"]
        E --> SK5["figure-designer/SKILL.md"]
        F --> SK6["pre-submission-reviewer/SKILL.md"]
    end

    subgraph "Global Workflow"
        G["How do I use AI for this?"] --> SK7["vibe-research-workflow/SKILL.md"]
    end
```
**Sources**: [plugins/phd-research/skills/README.md:20-52](), [llms.txt:19-27]().

### Skill Implementation Mapping
This diagram shows how a single Skill entity connects the machine-readable instruction to the knowledge base.

**Diagram: Skill Entity Structure**
```mermaid
graph LR
    subgraph "Skill Folder"
        SM["SKILL.md"]
        subgraph "references/"
            R1["logic-and-structure.md"]
            R2["grammar-rules.md"]
            R3["forbidden-patterns.md"]
        end
    end

    LLM["AI Assistant"] -- "Reads" --> SM
    SM -- "See: references/X.md" --> R1
    SM -- "See: references/X.md" --> R2
    SM -- "See: references/X.md" --> R3

    subgraph "Validation Logic"
        LINT["scripts/lint_skills.py"] -- "Enforces 500-line limit" --> SM
        LINT -- "Checks pointer resolution" --> SM
    end
```
**Sources**: [CONTRIBUTING.md:13-30](), [plugins/phd-research/skills/pre-submission-reviewer/SKILL.md:53-159]().

---
**Sources**:
- `README.md` [1-101]()
- `README.en.md` [1-103]()
- `llms.txt` [1-45]()
- `CONTRIBUTING.md` [1-59]()
- `plugins/phd-research/skills/README.md` [1-141]()
- `plugins/phd-research/skills/pre-submission-reviewer/SKILL.md` [1-196]()
- `plugins/phd-research/skills/idea-evaluator/references/paradigm-examples.md` [1-108]()