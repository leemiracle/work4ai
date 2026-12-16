<!-- source: DeepWiki mcp.deepwiki.com · repo kangarooking/cangjie-skill · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [extractors/case-extractor.md](extractors/case-extractor.md)
- [extractors/counter-example-extractor.md](extractors/counter-example-extractor.md)
- [extractors/framework-extractor.md](extractors/framework-extractor.md)
- [methodology/00-overview.md](methodology/00-overview.md)
- [methodology/03-stage1.5-triple-verify.md](methodology/03-stage1.5-triple-verify.md)
- [methodology/04-stage2-ria-plus.md](methodology/04-stage2-ria-plus.md)
- [templates/SKILL.md.template](templates/SKILL.md.template)
- [templates/test-prompts.json.template](templates/test-prompts.json.template)

</details>



This page provides technical definitions for terms, acronyms, and domain concepts specific to the `cangjie-skill` codebase. It serves as a reference for onboarding engineers and AI practitioners to ensure consistent terminology when working with the **RIA-TV++** pipeline.

## Core Methodology Terms

### RIA-TV++
The foundational six-stage pipeline used to transform raw book text into structured AI skills. The name is a composite of three methodologies [methodology/00-overview.md:7-10]():
*   **RIA**: Reading, Interpretation, Appropriation (from Zhao Zhou).
*   **TV**: Triple Verification (from `nuwa-skill`).
*   **++**: Extensions for agent execution, specifically **E** (Execution) and **B** (Boundary).

### Adler Analysis
A Stage 0 process based on Mortimer Adler's *How to Read a Book*. It involves four steps: Structural (skeleton), Interpretive (terms), Critical (limitations), and Applicability (utility) [README.en.md:26](). The output is a `BOOK_OVERVIEW.md` file [SKILL.md:21]().

### Triple Verification (TV)
A quality gate (Stage 1.5) that every candidate methodology unit must pass before becoming a skill [methodology/03-stage1.5-triple-verify.md:9]():
*   **V1 (Cross-domain)**: Evidence exists in at least two independent contexts within the book [methodology/03-stage1.5-triple-verify.md:11-13]().
*   **V2 (Predictive Power)**: The unit can solve a novel problem not explicitly answered in the text [methodology/03-stage1.5-triple-verify.md:21-23]().
*   **V3 (Uniqueness)**: The insight is a unique perspective of the author, not general common sense [methodology/03-stage1.5-triple-verify.md:32-34]().

### RIA++ Dimensions
The six-section structure of a `SKILL.md` file [methodology/04-stage2-ria-plus.md:9-65]():
*   **R (Reading)**: Direct quotes from the source.
*   **I (Interpretation)**: The methodology rewritten in the agent's own words.
*   **A1 (Past Application)**: Real-world cases from the book.
*   **A2 (Future Trigger)**: Scenarios and linguistic signals that should activate the skill.
*   **E (Execution)**: Step-by-step instructions with completion standards.
*   **B (Boundary)**: Constraints, blind spots, and failure modes.

---

## Code Entity Mapping: Pipeline Stages

The following diagram maps the logical stages of the pipeline to the specific files and directories that handle them.

**Diagram: Pipeline to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Book Text"]
        Stage0["Stage 0: Adler Analysis"]
        Stage1["Stage 1: Parallel Extraction"]
        Stage1.5["Stage 1.5: Triple Verification"]
        Stage2["Stage 2: RIA++ Construction"]
        Stage4["Stage 4: Pressure Testing"]
    end

    subgraph "Code Entity Space"
        BOOK_OVERVIEW["templates/BOOK_OVERVIEW.md.template"]
        EXTRACTORS["extractors/"]
        FE["extractors/framework-extractor.md"]
        PE["extractors/principle-extractor.md"]
        CE["extractors/case-extractor.md"]
        CXE["extractors/counter-example-extractor.md"]
        GE["extractors/glossary-extractor.md"]
        VERIFY_LOGIC["methodology/03-stage1.5-triple-verify.md"]
        SKILL_TEMPLATE["templates/SKILL.md.template"]
        TEST_JSON["templates/test-prompts.json.template"]
    end

    Input --> Stage0
    Stage0 --> BOOK_OVERVIEW
    Stage1 --> EXTRACTORS
    EXTRACTORS --> FE
    EXTRACTORS --> PE
    EXTRACTORS --> CE
    EXTRACTORS --> CXE
    EXTRACTORS --> GE
    Stage1.5 --> VERIFY_LOGIC
    Stage2 --> SKILL_TEMPLATE
    Stage4 --> TEST_JSON
```
**Sources:** [SKILL.md:20-27](), [README.en.md:24-31](), [methodology/00-overview.md:37-65]().

---

## Extractor Modules

Extractors are specialized sub-agents that run in parallel during Stage 1 to populate the `candidates/` directory [SKILL.md:68-80]().

| Extractor | Target Concept | Key Field | Source |
| :--- | :--- | :--- | :--- |
| `framework-extractor` | Mental models, decision structures, reasoning paths. | `type: framework` | [extractors/framework-extractor.md:1-14]() |
| `principle-extractor` | Rules, checklists, assertions, heuristics. | `type: principle` | [SKILL.md:75]() |
| `case-extractor` | Real-world applications of methodologies. | `bound_to` | [extractors/case-extractor.md:48-50]() |
| `counter-example-extractor` | Failure modes, traps, and cognitive biases. | `mechanism` | [extractors/counter-example-extractor.md:49-51]() |
| `glossary-extractor` | Author-specific terminology and definitions. | `type: glossary` | [SKILL.md:78]() |

---

## Data Flow & Repository Structure

The `book2skill` meta-skill enforces a specific directory hierarchy for each distilled book to ensure auditability and compatibility with `darwin-skill` [SKILL.md:46-57]().

**Diagram: Repository Data Flow**
```mermaid
graph LR
    subgraph "Input"
        SOURCE["Source Text"]
    end

    subgraph "books/book-slug/"
        OVERVIEW["BOOK_OVERVIEW.md"]
        INDEX["INDEX.md"]
        
        subgraph "candidates/"
            CAND_YAML["*.md (YAML units)"]
        end
        
        subgraph "rejected/"
            REJ_UNITS["failed-v1-v3.md"]
        end
        
        subgraph "skill-slug/"
            SKILL_MD["SKILL.md"]
            TEST_PROM["test-prompts.json"]
        end
    end

    SOURCE --> OVERVIEW
    OVERVIEW --> CAND_YAML
    CAND_YAML --> REJ_UNITS
    CAND_YAML --> SKILL_MD
    SKILL_MD --> INDEX
    SKILL_MD --> TEST_PROM
```
**Sources:** [SKILL.md:46-57](), [methodology/00-overview.md:37-65]().

---

## Domain Concepts

### Darwin Compatibility
A requirement for `test-prompts.json` files to follow the schema expected by the `darwin-skill` repository. This allows for automated "evolution" (iterative improvement) of the skill based on test results [SKILL.md:134](), [templates/test-prompts.json.template:5]().

### Zettelkasten Linking
The process (Stage 3) of creating inter-skill relationships. Skills are linked via three specific relationship types defined in the `related_skills` frontmatter [methodology/05-stage3-zettelkasten.md]() (referenced in [SKILL.md:107-110]()):
*   **depends-on**: Skill A requires Skill B as a prerequisite.
*   **contrasts-with**: Skill A provides a different or opposing perspective to Skill B.
*   **composes-with**: Skill A and Skill B are often used together in a workflow.

### Trigger Signal
Specific linguistic patterns or user scenarios identified in the **A2** section and `description` field of a skill [methodology/04-stage2-ria-plus.md:32-41](). These signals are the primary mechanism used by the LLM (Claude) to decide when to activate a specific tool [templates/SKILL.md.template:3-7]().

### Bait Question (Should Not Trigger)
A negative test case in `test-prompts.json` designed to ensure a skill is NOT activated when the context is only superficially related but technically out of bounds [templates/test-prompts.json.template:29-34](). The system maintains a zero-tolerance policy for bait-triggered failures [templates/test-prompts.json.template:51]().

**Sources:** [SKILL.md:1-150](), [README.md:1-124](), [methodology/00-overview.md:1-78](), [extractors/framework-extractor.md:1-62](), [extractors/case-extractor.md:1-66](), [extractors/counter-example-extractor.md:1-68](), [methodology/03-stage1.5-triple-verify.md:1-84](), [methodology/04-stage2-ria-plus.md:1-87](), [templates/SKILL.md.template:1-116](), [templates/test-prompts.json.template:1-53]().