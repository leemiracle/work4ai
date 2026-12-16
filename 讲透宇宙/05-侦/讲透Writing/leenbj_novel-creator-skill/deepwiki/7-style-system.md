<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 7 Style System · fetched 2026-11-12 -->

# Style System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/style_library/style-dd66a72d.md
- plans/task_plan.md
- scripts/style_fingerprint.py

</details>



The **Style System** is a sophisticated linguistic analysis and enforcement framework designed to ensure that a 3-million-word novel maintains a consistent "human-like" voice. It moves beyond simple prompting by extracting quantitative metrics (fingerprints) from sample chapters and using them as hard constraints during the generation process.

The system addresses the "AI drift" problem—where long-form prose becomes increasingly formal, repetitive, or structurally identical over time—by implementing a recursive recalibration loop every 10 chapters.

### System Architecture

The Style System operates as a closed loop between analysis and generation. It bridges the gap between raw text (Natural Language Space) and structured constraints (Code Entity Space) by converting prose into a `style_profile` that the `NovelChapterWriter` can consume.

**Style Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sample Chapters (.md)"]
        B["New Chapter Prose"]
    end

    subgraph "Code Entity Space"
        C["style_fingerprint.py"]
        D["style_anchor.md"]
        E["Global Style Library"]
        F["novel_chapter_writer.py"]
    end

    A -->|"extract_metrics()"| C
    C -->|"upsert_section()"| D
    C -->|"save_to_library()"| E
    D -->|"inject_constraints()"| F
    E -.->|"reference_genre()"| F
    F -->|"generate"| B
    B -->|"recalibrate (every 10 chs)"| C
```
Sources: [scripts/style_fingerprint.py:1-8](), [plans/task_plan.md:23-26]()

---

### Style Fingerprinting

The core of the system is the **Style Fingerprint Engine**, which performs CJK-specific (Chinese-Japanese-Korean) linguistic analysis. Unlike standard tokenizers, it focuses on punctuation density, dialogue-to-narrative ratios, and sentence complexity to define a unique "writer's signature."

Key metrics extracted include:
*   **Sentence Stats**: Average and maximum character counts per sentence [scripts/style_fingerprint.py:55-64]().
*   **Dialogue Ratio**: The percentage of CJK characters contained within quotation marks [scripts/style_fingerprint.py:78-88]().
*   **Perspective Labeling**: Automatic detection of First-Person vs. Third-Person narrative bias [scripts/style_fingerprint.py:119-141]().
*   **Punctuation Density**: Frequency of commas, exclamation marks (emotional outburst), and question marks (tension) [scripts/style_fingerprint.py:90-96]().

For a deep dive into the extraction logic and automated recalibration, see **[Style Fingerprint Engine (#7.1)]**.

---

### Genre & Style Library

To provide a starting point for new projects, the system maintains a **Genre Style Matrix**. This reference allows the `NovelFlowExecutor` to seed a project with industry-standard metrics for specific genres (e.g., "Suspense" vs. "Wuxia").

**Style Profile to Generation Mapping**
| Code Entity | Role in Style Enforcement | Data Source |
| :--- | :--- | :--- |
| `StyleProfile` | Stores `avg_sentence_chars`, `dialogue_ratio`, and `style_tags`. | [assets/style_library/style-dd66a72d.md:9-31]() |
| `WritingAction` | Provides explicit instructions like "Maintain dialogue at 0.12". | [assets/style_library/style-dd66a72d.md:33-37]() |
| `NovelChapterWriter` | Injects these metrics into the LLM system prompt. | [plans/task_plan.md:42-42]() |

For details on the genre matrix and using the global library, see **[Genre Style Matrix & Style Library (#7.2)]**.

---

### Style Enforcement Loop

Style is not just set at the beginning; it is enforced and corrected throughout the project lifecycle.

1.  **Initialization**: During `/一键开书` (one-click), a base style is selected or extracted from a seed chapter [plans/task_plan.md:51-51]().
2.  **Constraint Injection**: The `NovelChapterWriter` uses the `style_anchor.md` to set hard boundaries on sentence length and dialogue frequency [plans/task_plan.md:42-42]().
3.  **Automated Recalibration**: Every 10 chapters, the `novel_flow_executor.py` triggers `style_fingerprint.py` to analyze the most recent output and update the `style_anchor.md`, ensuring the style evolves naturally rather than drifting into AI-typical patterns [plans/task_plan.md:26-26]().

**Style System Component Interaction**
```mermaid
sequenceDiagram
    participant FE as novel_flow_executor.py
    participant SF as style_fingerprint.py
    participant SA as style_anchor.md
    participant CW as novel_chapter_writer.py

    FE->>SF: Trigger analysis (Every 10 Chapters)
    SF->>SF: sentence_stats() & dialogue_ratio()
    SF->>SA: upsert_section("核心指标")
    Note over SA: Updates style_anchor.md
    FE->>CW: continue-write command
    CW->>SA: Read current style constraints
    CW->>CW: Generate Chapter with Style Prompt
```
Sources: [scripts/style_fingerprint.py:177-205](), [plans/task_plan.md:18-26]()

---

