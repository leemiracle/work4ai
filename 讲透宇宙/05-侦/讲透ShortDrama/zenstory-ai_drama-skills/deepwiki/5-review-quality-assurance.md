<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 5 Review & Quality Assurance · fetched 2026-11-12 -->

# Review & Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- evaluations/README.md
- evaluations/content-quality-config.json
- evaluations/content-quality-judge-prompt.md
- evaluations/content_quality_gate.py
- skills/short-drama-assets/scripts/asset_check.py
- skills/short-drama-image-prompts/scripts/image_prompt_check.py
- skills/short-drama-review/SKILL.md
- skills/short-drama-review/scripts/review_check.py
- tests/test_content_quality_gate.py

</details>



The **Review & Quality Assurance (QA)** layer provides a multi-stage validation framework designed to ensure that the short-drama production pipeline remains robust, deterministic, and creative. It separates objective structural validation (scripts) from subjective quality assessment (the review skill) and long-term creative health (the content quality gate).

## System Architecture Overview

The QA system operates at three distinct levels, ranging from automated syntax checks to blind A/B human-like evaluations.

### QA Entity Relationship
The following diagram illustrates how review entities and validators interact with the production artifacts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Reviewer Brief"] -- "defines rubrics" --> B["$short-drama-review"]
        B -- "outputs" --> C["Review Findings (.md)"]
    end

    subgraph "Code Entity Space"
        D["Structural Validators"] -- "validates" --> E["Production Artifacts (.jsonl / .md)"]
        F["content_quality_gate.py"] -- "aggregates" --> G["Blind A/B Reports"]
        
        subgraph "Scripts"
            S1["asset_check.py"]
            S2["image_prompt_check.py"]
            S3["review_check.py"]
        end
    end

    C -- "validated by" --> S3
    E -- "input for" --> B
    E -- "input for" --> S1
    E -- "input for" --> S2
    G -- "verified by" --> F
```
**Sources:** [skills/short-drama-review/SKILL.md:1-116](), [skills/short-drama-review/scripts/review_check.py:1-23](), [evaluations/content_quality_gate.py:1-80]()

---

## 5.1 Review Skill ($short-drama-review)

The `$short-drama-review` skill is a specialized agent role responsible for auditing the creative output of other skills. It focuses on identifying "Blockers" and "Major" issues that could derail production, such as continuity breaks or missing visual anchors.

*   **Scope Selection:** Reviewers select specific scopes like `source_analysis`, `story_script`, or `delivery_privacy` to limit the audit surface [skills/short-drama-review/SKILL.md:36-48]().
*   **Verdict Codes:** Every review concludes with a verdict: `APPROVE`, `APPROVE_WITH_NOTES`, `REVISE`, or `PROVISIONAL` [skills/short-drama-review/SKILL.md:91-96]().
*   **Severity Levels:** Findings are categorized from `note` (optional polish) to `blocker` (process-breaking) [skills/short-drama-review/SKILL.md:100-106]().

For details, see [Review Skill ($short-drama-review)](#5.1).

**Sources:** [skills/short-drama-review/SKILL.md:1-116](), [skills/short-drama-review/scripts/review_check.py:19-22]()

---

## 5.2 Structural Validators

Structural validators are deterministic Python scripts that enforce the "Stage Contract" by checking IDs, reference integrity, and data types without requiring an LLM.

*   **Reference Resolution:** A standardized `resolve_ref` mechanism is used across all scripts to verify that artifacts correctly point to their upstream sources using `record_id` and `artifact` fields [skills/short-drama-assets/scripts/asset_check.py:69-110](), [skills/short-drama-image-prompts/scripts/image_prompt_check.py:64-105]().
*   **Specific Checkers:**
    *   `asset_check.py`: Validates character IDs (`CHAR-`) and look variants [skills/short-drama-assets/scripts/asset_check.py:195-200]().
    *   `image_prompt_check.py`: Enforces engine-neutral syntax and treatment policies (e.g., `no_readable_text`) [skills/short-drama-image-prompts/scripts/image_prompt_check.py:108-170]().
    *   `review_check.py`: Ensures review findings are structurally sound and link to valid production records [skills/short-drama-review/scripts/review_check.py:189-198]().

For details, see [Structural Validators](#5.2).

**Sources:** [skills/short-drama-assets/scripts/asset_check.py:1-195](), [skills/short-drama-image-prompts/scripts/image_prompt_check.py:1-170](), [skills/short-drama-review/scripts/review_check.py:1-188]()

---

## 5.3 Content Quality Gate

The Content Quality Gate is a regression testing framework for the creative "writing" skill. It prevents "AI-isms" and template-like behavior by running blind A/B evaluations across a diverse 16-case corpus.

*   **Blind Evaluation:** Judges (e.g., Codex, Kimi) evaluate two versions of a script (A and B) without knowing which is the baseline and which is the candidate [evaluations/content_quality_gate.py:63-68](), [evaluations/content-quality-judge-prompt.md:1-21]().
*   **Workspace Isolation:** To prevent leakage, generation happens in a `source-bundle-only` environment, while judging happens in a `prompt-only` environment with no access to the file system [evaluations/content_quality_gate.py:64-65](), [evaluations/README.md:45-61]().
*   **Regression Thresholds:** The gate defines strict limits on performance drops, such as `MAX_CASE_REGRESSION` (2.0 points) and `MAX_AGGREGATE_SLICE_REGRESSION` (1.0 point) [evaluations/content_quality_gate.py:49-51]().

For details, see [Content Quality Gate](#5.3).

### Evaluation Flow
The logic for the content quality gate is centered around the `evaluate` function in `content_quality_gate.py`.

```mermaid
graph LR
    subgraph "Workspace Policies"
        P1["source-bundle-only"]
        P2["prompt-only"]
    end

    subgraph "Code Entities"
        CQG["content_quality_gate.py"]
        CR["content-quality-corpus.json"]
        RG["render_generation_prompt()"]
        RJ["render_judge_prompt()"]
    end

    CR -- "provides cases" --> CQG
    CQG -- "enforces P1" --> RG
    CQG -- "enforces P2" --> RJ
    RG -- "produces" --> A["Artifacts A/B"]
    RJ -- "produces" --> R["JSON Report"]
    R -- "aggregated by" --> CQG
```
**Sources:** [evaluations/content_quality_gate.py:17-80](), [evaluations/README.md:38-86](), [evaluations/content-quality-config.json:1-26]()

---

## QA Workflow Summary

| Level | Tool | Responsibility | Failure Result |
| :--- | :--- | :--- | :--- |
| **Structural** | `*_check.py` scripts | ID matching, syntax, JSON schema | Build/CI Failure |
| **Review** | `$short-drama-review` | Continuity, drama, production feasibility | `REVISE` verdict |
| **Quality** | `content_quality_gate.py` | Creative regression, genre fit, prompt fidelity | Gate Fail (Closed) |

**Sources:** [evaluations/README.md:87-126](), [skills/short-drama-review/SKILL.md:91-96]()

---

