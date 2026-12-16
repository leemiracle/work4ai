<!-- source: DeepWiki mcp.deepwiki.com · repo HKUSTDial/Supervisor-Skills · page 2 Handbook Curriculum · fetched 2026-11-19 -->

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

