<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 7 Maintainer Guide · fetched 2026-11-12 -->

# Maintainer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CHANGELOG.md
- CONTRIBUTING.md
- README.md
- README_EN.md
- examples/README.md
- maintainers/skills/short-drama-knowhow/SKILL.md
- maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md
- maintainers/skills/short-drama-knowhow/references/synthesis-and-promotion.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama/SKILL.md
- skills/short-drama/references/knowhow-index.md
- tests/test_shipping_boundaries.py

</details>



This guide details the internal systems and protocols used by maintainers of the `drama-skills` repository to evolve the codebase, manage the knowledge promotion pipeline, and ensure the safety and quality of releases. Unlike the public skills, the maintainer subsystem is designed for qualitative research, de-identification of production data, and rigorous validation before any new "know-how" is promoted to the public reference set.

## Maintainer Subsystem Overview

The maintainer workflow is governed by the `short-drama-knowhow` skill, which is kept separate from the public `skills/` directory to prevent accidental exposure of private research tools or production data.

### The Maintainer Skill
The `short-drama-knowhow` skill [maintainers/skills/short-drama-knowhow/SKILL.md:1-5]() is the primary interface for:
*   **Qualitative Learning**: Analyzing full project chains (brief → script → prompts → reviews) to extract transferable knowledge [maintainers/skills/short-drama-knowhow/SKILL.md:46-51]().
*   **De-identification**: Stripping source-specific identifiers and wording to create anonymous public candidates [maintainers/skills/short-drama-knowhow/SKILL.md:74-78]().
*   **Lifecycle Governance**: Managing the promotion, narrowing, or retirement of rules based on evidence [maintainers/skills/short-drama-knowhow/SKILL.md:97-101]().

### Security & Privacy Boundaries
Maintainers must enforce strict isolation between private source material and public contributions:
*   **Local Terms Scanning**: The `test_shipping_boundaries.py` script checks for private vocabulary leaks using an external `local-terms.txt` file [tests/test_shipping_boundaries.py:106-109]().
*   **Fail-Closed Releases**: A protected release gate (`DRAMA_REQUIRE_PRIVATE_RELEASE_GATE`) must be active during final CI checks to ensure no maintainer-specific artifacts are included [CONTRIBUTING.md:24-33]().
*   **Ignored Workspaces**: Research data and blind-eval results are stored in `.omx/evals/` or `maintainers/evals/`, both of which are globally ignored by Git [.gitignore:6-13]().

Sources: [maintainers/skills/short-drama-knowhow/SKILL.md:1-116](), [tests/test_shipping_boundaries.py:1-183](), [CONTRIBUTING.md:24-55](), [.gitignore:1-21]()

---

## Know-How Learning & Promotion Pipeline

The core of maintainer work is the 11-step pipeline that converts raw production observations into structured, public-facing skills and references.

### Knowledge Entity Space
The following diagram bridges the qualitative research process to the code entities and schemas used in the maintainer workspace.

**Knowledge Promotion Flow**
```mermaid
graph TD
    subgraph "Private Research Space (.omx/evals/)"
        A["Source Project Chain"] -- "定性通读" --> B["Observation Card"]
        B -- "因果推断" --> C["Decision Card"]
        C -- "题材/机制对齐" --> D["Coverage Matrix"]
    end

    subgraph "Staging & Validation"
        D -- "De-identification & De-copy" --> E["Public Proposal"]
        E -- "Blind Forward Eval" --> F["Fresh Agent Verdict"]
        F -- "Independent Review" --> G["Maintainer Approval"]
    end

    subgraph "Public Skill Space (skills/)"
        G -- "Promotion" --> H["SKILL.md & references/"]
        H -- "Register ID" --> I["knowhow-index.md"]
    end

    style A stroke-dasharray: 5 5
    style B fill:none
    style C fill:none
    style E stroke-width:2px
```
Sources: [maintainers/skills/short-drama-knowhow/SKILL.md:30-102](), [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:34-193](), [skills/short-drama/references/knowhow-index.md:1-85]()

### Key Pipeline Stages
1.  **Observation & Decision Cards**: Maintainers record findings using YAML schemas that distinguish between direct text observations (`observation_card`) and the resulting heuristics (`decision_card`) [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:34-193]().
2.  **Coverage Matrix**: Knowledge is mapped across two axes: **Genre/Promise** (e.g., "Face-slapping") and **Mechanism** (e.g., "Information Reveal") [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:60-65]().
3.  **Fresh-Agent Blind Forward Eval**: A "fresh" agent, with no access to the private source, attempts a task using the new candidate rule. If the output shows no improvement or becomes "templated," the rule is rejected [maintainers/skills/short-drama-knowhow/SKILL.md:86-90]().
4.  **Promotion Ledger**: Every change to public rules is logged in a ledger, binding the public diff to anonymous evidence and rollback targets [maintainers/skills/short-drama-knowhow/SKILL.md:111-112]().

For a detailed walkthrough of the 11-step process, see [Know-How Learning & Promotion Pipeline](#7.2).

Sources: [maintainers/skills/short-drama-knowhow/SKILL.md:30-102](), [maintainers/skills/short-drama-knowhow/references/cards-and-coverage.md:1-250]()

---

## Contributing & Release Process

Maintaining the `drama-skills` repository requires adhering to the "Knowledge-First" principle and strict versioning standards.

### Rule Classification
All new rules must be categorized into one of four levels, which dictates their enforcement in the codebase [skills/short-drama/references/knowhow-index.md:64-72]():

| Level | Meaning | Enforcement |
| :--- | :--- | :--- |
| `structural_invariant` | Deterministic ID, reference, or arithmetic rules. | **Blocked by Validators** |
| `reviewed_invariant` | Semantic obligations requiring evidence. | **Blocked by Reviewer** |
| `craft_default` | Generally helpful practices. | **Creator can Override** |
| `taste_option` | Creative expression choices. | **Informational Only** |

### Release Gate & CI
The release process is protected by a multi-stage validation suite:
*   **Unit Tests & Ruff**: Standard linting and logic checks [CONTRIBUTING.md:57-62]().
*   **Python Floor Testing**: All scripts must remain compatible with the `MINIMUM_PYTHON` version (3.9+) [CONTRIBUTING.md:64-75]().
*   **Workflow Evaluation**: A full production run is simulated to detect "friction" that unit tests might miss [CONTRIBUTING.md:78-92]().
*   **CHANGELOG.md**: Follows [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) format. Any change to `structural_invariant` or `reviewed_invariant` rules must be marked as `Changed` as they may block existing projects [CHANGELOG.md:6-12]().

For full contribution requirements and commit conventions, see [Contributing & Release Process](#7.1).

Sources: [skills/short-drama/references/knowhow-index.md:64-72](), [CONTRIBUTING.md:1-107](), [CHANGELOG.md:1-13]()

---

## Maintenance Tooling

The following table maps maintenance tasks to their corresponding code entities.

| Task | Code Entity / Script |
| :--- | :--- |
| **Privacy Audit** | `tests/test_shipping_boundaries.py` [tests/test_shipping_boundaries.py:112-183]() |
| **Knowledge Indexing** | `skills/short-drama/references/knowhow-index.md` [skills/short-drama/references/knowhow-index.md:1-85]() |
| **Workflow Eval** | `tests/test_workflow_evaluation.py` [CONTRIBUTING.md:82-84]() |
| **Project Management** | `skills/short-drama/scripts/project_tool.py` [CHANGELOG.md:24-40]() |

Sources: [tests/test_shipping_boundaries.py:112-183](), [skills/short-drama/references/knowhow-index.md:1-85](), [CONTRIBUTING.md:82-84](), [CHANGELOG.md:24-40]()

---

