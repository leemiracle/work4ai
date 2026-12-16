<!-- source: DeepWiki mcp.deepwiki.com · repo HKUSTDial/Supervisor-Skills · page 6 Glossary · fetched 2026-11-19 -->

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