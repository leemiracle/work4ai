<!-- source: DeepWiki mcp.deepwiki.com · repo HKUSTDial/Supervisor-Skills · page 4 Reference Files & Knowledge Base · fetched 2026-11-19 -->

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

