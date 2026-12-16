<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/autonovel · page 3 Evaluation System · fetched 2026-11-12 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- evaluate.py
- reader_panel.py
- results.tsv

</details>



The **Evaluation System** is the critical feedback loop of the `autonovel` pipeline, ensuring that machine-generated prose meets high literary standards. Rather than relying on a single metric, the system employs a multi-layered approach that combines deterministic "mechanical" checks, high-reasoning LLM "judges," and a panel of diverse simulated reader personas.

Quality is enforced through strict exit criteria (e.g., a chapter must score > 6.0 to proceed) and an iterative "evaluate-keep/discard" loop managed by the core orchestrator.

## Evaluation Architecture

The system transitions from low-level token analysis to high-level narrative arc critique. This process is primarily handled by two scripts: `evaluate.py` (for granular scoring) and `reader_panel.py` (for holistic review).

### The Three Tiers of Quality Control

| Tier | Method | Entity | Purpose |
| :--- | :--- | :--- | :--- |
| **Mechanical** | Regex & Heuristics | `evaluate.py` | Detects "AI slop," banned words, and structural tics. |
| **Analytical** | LLM Judge (Opus) | `evaluate.py` | Scores specific documents (World, Characters, Chapters) against rubrics. |
| **Holistic** | Persona Panel | `reader_panel.py` | Evaluates the full novel arc for momentum, emotional resonance, and "truth." |

### Evaluation Flow Diagram

The following diagram illustrates how a generated chapter moves through the evaluation entities within the `Code Entity Space`.

```mermaid
graph TD
    subgraph "Natural Language Space (Input/Output)"
        [Chapter_Prose] --> [Final_Score]
        [Final_Score] --> [Decision_Keep_Discard]
    end

    subgraph "Code Entity Space (Evaluation Logic)"
        [Chapter_Prose] --> SLOP["evaluate.py:slop_score()"]
        SLOP --> |"Deductions"| JUDGE["evaluate.py:call_judge()"]
        
        subgraph "Mechanical Checks"
            SLOP --> T1["TIER1_BANNED"]
            SLOP --> T2["TIER2_SUSPICIOUS"]
            SLOP --> CV["sentence_length_cv"]
        end

        JUDGE --> |"Uses"| MODEL["AUTONOVEL_JUDGE_MODEL"]
        JUDGE --> |"Logs to"| LOGS["eval_logs/"]
    end

    JUDGE --> [Final_Score]
```
**Sources:** [evaluate.py:123-133](), [evaluate.py:34-42](), [evaluate.py:47-60]()

## Core Components

### 1. Mechanical Scorer and LLM Judge
The primary gatekeeper for the pipeline is `evaluate.py`. It serves as a "black box" that the generation agents cannot see, preventing them from simply "gaming" the prompt. It performs two distinct roles:
*   **Mechanical Slop Detection**: Uses lists like `TIER1_BANNED` and `FICTION_AI_TELLS` to penalize prose that sounds "too much like an AI" (e.g., overuse of "delve," "tapestry," or "a sense of...") [evaluate.py:47-104]().
*   **LLM Judge**: Utilizes a high-reasoning model (typically Claude 3.5 Opus) to provide a numeric score and qualitative feedback based on the narrative frameworks in `CRAFT.md`.

For details on the specific regex patterns and scoring formulas, see [evaluate.py: Mechanical Scorer and LLM Judge](#3.1).

### 2. Reader Panel and Opus Review
While `evaluate.py` focuses on the "parts," the Reader Panel focuses on the "whole." 
*   **The Panel**: `reader_panel.py` instantiates four distinct personas—**The Editor**, **The Genre Reader**, **The Writer**, and **The First Reader**—to critique the full manuscript arc [reader_panel.py:24-77]().
*   **Consensus & Disagreement**: The system identifies "editorial decisions" by finding where these personas disagree (e.g., the Editor hates a scene that the Genre Reader loves) [reader_panel.py:155-161]().
*   **Opus Review**: A final, deep-dive review conducted by `review.py` to ensure the novel doesn't just "work" but is "alive."

For details on persona prompts and consensus extraction, see [Reader Panel and Opus Review](#3.2).

## Data Logging and Results

Every evaluation event is recorded to provide a historical view of the novel's improvement over time.
*   **`results.tsv`**: A tab-separated file tracking the `timestamp`, `phase`, `score`, and whether the output was `keep` or `discard` [results.tsv:1-2]().
*   **`eval_logs/`**: Detailed JSON exports of every LLM judge interaction, including the full prompt, the raw response, and the final parsed scores [evaluate.py:41-42]().

### Evaluation Data Relationship

```mermaid
erDiagram
    PIPELINE ||--o{ RESULTS_TSV : "logs"
    PIPELINE ||--o{ EVAL_LOGS : "writes"
    EVALUATE_PY ||--|| RESULTS_TSV : "updates"
    READER_PANEL_PY ||--o{ EVAL_LOGS : "contributes"

    RESULTS_TSV {
        string timestamp
        string phase
        float score
        string keep_discard
    }

    EVAL_LOGS {
        json raw_response
        string model_used
        list slop_hits
    }
```
**Sources:** [results.tsv:1-2](), [evaluate.py:10-14](), [evaluate.py:41-42]()

## Scoring Thresholds

The pipeline uses hard thresholds to determine if the agent should retry a generation or proceed to the next chapter.

| Phase | Target Metric | Threshold | Action on Failure |
| :--- | :--- | :--- | :--- |
| **Foundation** | `foundation_score` | > 7.5 | Re-generate World/Characters/Outline |
| **Foundation** | `lore_score` | > 7.0 | Re-generate World/Characters/Outline |
| **First Draft** | `chapter_score` | > 6.0 | Retry chapter (up to 5 times) |

**Sources:** [evaluate.py:12-14](), [evaluate.py:123-133]()

---

