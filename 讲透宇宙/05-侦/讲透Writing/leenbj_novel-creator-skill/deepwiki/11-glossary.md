<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- SKILL.md
- plans/task_plan.md
- references/editorial-team-protocol.md
- scripts/anti_resolution_guard.py
- scripts/beat_sheet_generator.py
- scripts/chapter_gate_check.py
- scripts/chapter_synthesizer.py
- scripts/novel_chapter_writer.py
- scripts/novel_flow_executor.py
- scripts/pacing_tracker.py
- scripts/style_fingerprint.py
- scripts/test_novel_flow_executor.py

</details>



This page provides technical definitions, implementation details, and code pointers for the domain-specific terms, Chinese command names, and architectural concepts used in the `novel-creator-skill` codebase.

## 1. Core Command Glossary (Chinese to English)

These are the primary entry points for the system, mapping high-level user intentions to specific code execution paths.

| Chinese Command | CLI Equivalent | Primary Function | Implementation |
| :--- | :--- | :--- | :--- |
| `/一键开书` | `one-click` | Project initialization and directory seeding. | [scripts/novel_flow_executor.py:35-50]() |
| `/继续写` | `continue-write` | Orchestrates the RAG → Write → Gate loop. | [scripts/novel_flow_executor.py:64-107]() |
| `/修复本章` | `repair-chapter` | Automated recovery from Quality Gate failures. | [scripts/novel_flow_executor.py:198-230]() |
| `/改纲续写` | `revise-outline` | Cascade update of graph/anchors after plan change. | [plans/task_plan.md:60-61]() |
| `/脑洞建图` | `brainstorm` | Interactive ideation and graph seeding. | [plans/task_plan.md:50-51]() |
| `/校稿` | `humanize` | Two-pass de-AI and prose polishing. | [SKILL.md:92-93]() |

Sources: [scripts/novel_flow_executor.py:1-230](), [SKILL.md:1-225](), [plans/task_plan.md:1-67]()

## 2. Architectural Concepts

### 2.1 Quality Gate (质量门禁)
A five-step validation pipeline that every chapter must pass before being considered "published" (moved to a state where the next chapter can begin).
*   **Artifacts**: The gate produces sidecar files in `04_editing/gate_artifacts/` including `gate_result.json`, `pacing_review.md`, and `consistency_report.md`.
*   **Enforcement**: Controlled by `chapter_gate_check.py`. A `passed: true` value in `gate_result.json` is a hard requirement (Iron Law) to proceed.

### 2.2 Iron Law (铁律)
Hardcoded constraints that the AI agents and execution scripts must never violate.
*   **Constraint 1**: No skipping the Quality Gate.
*   **Constraint 2**: No mixing metadata (e.g., `[TODO]`) with novel prose.
*   **Constraint 3**: Anti-Resolution quota (max 1 major plot advancement per chapter).

### 2.3 Multi-Layer Consistency
The system ensures long-term coherence across millions of words using five distinct layers:
1.  **Gate Check**: Immediate per-chapter validation.
2.  **RAG**: Retrieval-Augmented Generation using BM25 and semantic ranking.
3.  **Story Graph**: A JSON-based knowledge graph of entities and relationships.
4.  **Outline Anchors**: A global progress tracker with "forbidden reveal" constraints.
5.  **Cross-Agent Review**: Independent verification by a secondary LLM.

**System Space to Code Space Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI1["'Continue writing the story'"]
        UI2["'Fix the quality issues'"]
        UI3["'Change the main plot'"]
    end

    subgraph "Code Entity Space (Implementation)"
        CF1["novel_flow_executor.py: continue-write"]
        CF2["novel_flow_executor.py: auto_fix_after_gate_failure"]
        CF3["novel_flow_executor.py: revise-outline"]
        
        PP1["beat_sheet_generator.py"]
        PP2["chapter_synthesizer.py"]
        PP3["text_humanizer.py"]
        
        GT1["chapter_gate_check.py"]
        GT2["anti_resolution_guard.py"]
    end

    UI1 --> CF1
    CF1 --> PP1
    PP1 --> PP2
    PP2 --> PP3
    PP3 --> GT1
    
    UI2 --> CF2
    CF2 --> GT1
    
    UI3 --> CF3
    CF3 --> GT2
```

Sources: [SKILL.md:8-23](), [SKILL.md:46-58](), [scripts/novel_flow_executor.py:125-146](), [scripts/chapter_gate_check.py:1-40]()

## 3. Writing Pipeline Terms

### Beat Sheet
A structured sequence of 3-5 "micro-scenes" (Beats) generated before the actual prose. It prevents the AI from rushing the plot by forcing it to expand on specific emotional or tactical moments.
*   **Types**: `conflict`, `bond`, `world_building`, `revelation`, `transition`.
*   **Implementation**: `beat_sheet_generator.py`.

### Anti-Resolution (反向刹车)
A mechanism to prevent the LLM's tendency to solve all problems too quickly.
*   **Pacing Tiers**: `fast`, `medium`, `slow`.
*   **A/B/C Quotas**:
    *   **A**: Main conflict advancement.
    *   **B**: Major relationship upgrade.
    *   **C**: Core secret reveal.
*   **Implementation**: `anti_resolution_guard.py`.

### Humanizer (去AI味)
A two-pass process to remove "AI-isms" (e.g., "嘴角微扬", "不禁", "意义深远").
*   **Pass 1**: Pattern detection and removal.
*   **Pass 2**: Self-reflection and stylistic polishing.
*   **Implementation**: `text_humanizer.py`.

**Writing Pipeline Data Flow**

```mermaid
sequenceDiagram
    participant Executor as novel_flow_executor.py
    participant BeatGen as beat_sheet_generator.py
    participant Writer as novel_chapter_writer.py
    participant Synth as chapter_synthesizer.py
    participant Human as text_humanizer.py

    Executor->>BeatGen: generate(chapter_goal)
    BeatGen-->>Executor: chXXXX_beat_sheet.json
    loop For each Beat
        Executor->>Writer: write_beat(beat_id)
        Writer-->>Executor: beat_expand.md
    end
    Executor->>Synth: synthesize(all_beats)
    Synth-->>Executor: synthesized_chapter.md
    Executor->>Human: humanize(synthesized_chapter)
    Human-->>Executor: final_prose.md
```

Sources: [scripts/beat_sheet_generator.py:29-60](), [scripts/chapter_synthesizer.py:30-53](), [scripts/anti_resolution_guard.py:52-71](), [scripts/novel_chapter_writer.py:72-97]()

## 4. Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ABC Quota** | Restriction limiting a chapter to only one major plot/relationship/secret milestone. | [scripts/anti_resolution_guard.py:129-153]() |
| **Anchor** | A synchronization point in `outline_anchors.json` used to track global progress. | [scripts/beat_sheet_generator.py:118-119]() |
| **Cascade** | A recursive update process that propagates changes through the Story Graph. | [plans/task_plan.md:59-60]() |
| **Draft Stub** | A placeholder file (e.g., `第5章-待写.md`) containing `<!-- NOVEL_FLOW_STUB -->`. | [scripts/novel_flow_executor.py:56-59]() |
| **P0 Error** | A fatal quality violation (e.g., AI metadata in prose) requiring immediate rewrite. | [references/editorial-team-protocol.md:129-138]() |
| **Skip Density** | Metric measuring the frequency of time-skip phrases (e.g., "days passed"). | [scripts/chapter_synthesizer.py:60-71]() |
| **Style Fingerprint** | A JSON profile of sentence length, dialogue ratio, and punctuation density. | [scripts/style_fingerprint.py:144-168]() |

Sources: [scripts/novel_flow_executor.py:56-80](), [scripts/chapter_synthesizer.py:30-71](), [scripts/anti_resolution_guard.py:129-153](), [scripts/style_fingerprint.py:1-210]()