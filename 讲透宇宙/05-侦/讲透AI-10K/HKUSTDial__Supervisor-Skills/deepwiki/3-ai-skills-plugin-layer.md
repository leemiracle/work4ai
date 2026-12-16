<!-- source: DeepWiki mcp.deepwiki.com · repo HKUSTDial/Supervisor-Skills · page 3 AI Skills (Plugin Layer) · fetched 2026-11-19 -->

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

