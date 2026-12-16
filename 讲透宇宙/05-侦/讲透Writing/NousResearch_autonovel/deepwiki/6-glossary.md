<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/autonovel · page 6 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- ANTI-PATTERNS.md
- ANTI-SLOP.md
- CRAFT.md
- PIPELINE.md
- README.md
- adversarial_edit.py
- evaluate.py
- reader_panel.py
- run_pipeline.py
- state.json

</details>



This page defines the technical terms, domain-specific concepts, and codebase-specific jargon used throughout the **autonovel** framework. It serves as a reference for engineers onboarding to the codebase to understand how natural language narrative concepts are mapped to executable code and evaluation logic.

## 1. Pipeline & State Management

The core lifecycle of a novel's production is managed through a stateful orchestration layer.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Phase** | One of four major stages of the novel lifecycle: `foundation`, `drafting`, `revision`, or `export`. | [run_pipeline.py:47-47]() |
| **State** | A JSON object tracking the current phase, iteration, scores, and "debts" (inconsistencies to fix). | [state.json:1-11]() |
| **Orchestrator** | The `run_pipeline.py` script that manages the transition between phases and handles retries. | [run_pipeline.py:1-16]() |
| **Debt** | A list of inconsistencies or lore gaps identified during drafting that must be resolved in `revision`. | [run_pipeline.py:73-73]() |
| **Results Log** | A TSV file recording every iteration, including commit hashes, scores, and status. | [run_pipeline.py:87-96]() |

**Sources:** [run_pipeline.py:47-96](), [state.json:1-11]()

---

## 2. Narrative Foundation Entities

The "Foundation" phase produces the structural "DNA" of the novel.

### Key Documents
*   **World Bible (`world.md`):** Defines geography, magic systems, and factions. [PIPELINE.md:125-125]()
*   **Character Registry (`characters.md`):** Detailed profiles using the Wound/Want/Need/Lie framework. [PIPELINE.md:126-126]()
*   **Foreshadowing Ledger:** Part 2 of the `outline.md`, tracking setups and payoffs. [PIPELINE.md:128-128]()
*   **Canon (`背canon.md`):** A database of "hard facts" (names, dates, distances) to ensure consistency. [PIPELINE.md:132-132]()
*   **Voice Fingerprint (`voice.md`):** A document containing trial passages and stylistic guardrails. [PIPELINE.md:129-130]()

### Foundation Data Flow
The diagram below illustrates how a single seed concept expands into the foundational document set.

**Foundation Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Seed["seed.txt"]
    end

    subgraph "Code Entity Space"
        GenWorld["gen_world.py"]
        GenChars["gen_characters.py"]
        GenOutline["gen_outline.py"]
        GenCanon["gen_canon.py"]
        
        WorldMD["world.md"]
        CharsMD["characters.md"]
        OutlineMD["outline.md"]
        CanonMD["canon.md"]
    end

    Seed --> GenWorld
    GenWorld --> WorldMD
    WorldMD --> GenChars
    GenChars --> CharsMD
    WorldMD & CharsMD --> GenOutline
    GenOutline --> OutlineMD
    WorldMD & CharsMD --> GenCanon
    GenCanon --> CanonMD
```
**Sources:** [PIPELINE.md:38-45](), [PIPELINE.md:117-132]()

---

## 3. Evaluation & Quality Terms

The framework uses a dual-layered "immune system" to maintain prose quality.

### Mechanical Scorer
A non-LLM based evaluation that uses regex and statistical analysis to detect "Slop."
*   **Tier 1 Banned:** "Kill on sight" words (e.g., *delve*, *tapestry*). [evaluate.py:47-52]()
*   **Tier 2 Suspicious:** Words that are fine in isolation but indicate AI origin in clusters (e.g., *robust*, *pivotal*). [evaluate.py:54-60]()
*   **Sentence CV:** Coefficient of Variation for sentence lengths; low variation indicates robotic "uniformity." [evaluate.py:169-177]()
*   **Em-dash Density:** A metric tracking the overuse of em-dashes, a common LLM tic. [evaluate.py:165-168]()

### LLM Judge
A high-parameter model (Claude Opus) used to score content against narrative rubrics.
*   **Foundation Score:** A weighted score (threshold 7.5) measuring lore interconnection. [run_pipeline.py:39-39]()
*   **Chapter Score:** A quality score (threshold 6.0) required to "keep" a drafted chapter. [run_pipeline.py:40-40]()
*   **Lore Score:** Measures how well magic, geography, and politics are integrated. [run_pipeline.py:68-68]()

**Sources:** [evaluate.py:45-120](), [run_pipeline.py:39-42]()

---

## 4. Revision & Review Concepts

### Adversarial Editing
A process where the `adversarial_edit.py` script asks a judge to cut 500 words from a chapter. The text the judge chooses to cut is classified into types like **FAT**, **REDUNDANT**, or **OVER-EXPLAIN**.
[adversarial_edit.py:101-108]()

### Reader Panel
A multi-persona evaluation involving four distinct AI agents:
1.  **The Editor:** Focuses on prose texture and subtext. [reader_panel.py:25-37]()
2.  **The Genre Reader:** Focuses on pacing and worldbuilding payoff. [reader_panel.py:38-50]()
3.  **The Writer:** Focuses on structural beats and foreshadowing. [reader_panel.py:51-63]()
4.  **The First Reader:** Focuses on emotional experience and confusion. [reader_panel.py:64-77]()

### Revision Workflow
The transition from raw draft to polished prose via feedback loops.

**Revision Feedback Loop**
```mermaid
graph LR
    subgraph "Evaluation Logic"
        AdvEdit["adversarial_edit.py"]
        Panel["reader_panel.py"]
    end

    subgraph "Revision Logic"
        GenBrief["gen_brief.py"]
        GenRev["gen_revision.py"]
    end

    subgraph "Filesystem"
        Chapters["chapters/ch_*.md"]
        Briefs["briefs/*.md"]
    end

    Chapters --> AdvEdit
    Chapters --> Panel
    AdvEdit & Panel --> GenBrief
    GenBrief --> Briefs
    Briefs --> GenRev
    GenRev --> Chapters
```
**Sources:** [adversarial_edit.py:90-130](), [reader_panel.py:24-77](), [README.md:85-95]()

---

## 5. Domain Concepts (CRAFT.md)

These are narrative frameworks operationalized within the prompts.

*   **Save the Cat:** A percentage-based beat sheet used for pacing (e.g., "Midpoint" at 50%). [CRAFT.md:10-28]()
*   **The Three Sliders:** A 0-10 scale for characters: **Proactivity**, **Likability**, and **Competence**. [CRAFT.md:93-103]()
*   **Wound/Want/Need/Lie:** A causal chain for character development where a backstory "Ghost" leads to a "Lie" the character believes. [CRAFT.md:110-118]()
*   **MICE Quotient:** A method for categorizing story threads into **Milieu**, **Inquiry**, **Character**, or **Event**. [CRAFT.md:78-84]()
*   **Stability Trap:** A failure mode where the revision loop stops improving the score because the model has reached its local maximum. [run_pipeline.py:45-45]()

**Sources:** [CRAFT.md:8-118](), [run_pipeline.py:45-45]()