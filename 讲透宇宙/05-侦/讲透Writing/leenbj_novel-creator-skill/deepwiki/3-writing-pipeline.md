<!-- source: DeepWiki mcp.deepwiki.com · repo leenbj/novel-creator-skill · page 3 Writing Pipeline · fetched 2026-11-12 -->

# Writing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/beat_sheet_generator.py
- scripts/chapter_synthesizer.py
- scripts/novel_chapter_writer.py

</details>



The **Writing Pipeline** is the sequence of operations that transforms a high-level chapter objective into a finished, human-like prose manuscript. This pipeline is designed to prevent "AI compression"—the tendency for LLMs to rush through plot points—by decomposing a single chapter into granular "Beats" before synthesis.

The pipeline is orchestrated primarily by `novel_flow_executor.py` [scripts/novel_flow_executor.py:1-50](), which coordinates the transition from planning to drafting.

### Pipeline Architecture

The writing process follows a three-stage structural decomposition:

1.  **Beat Sheet Generation**: Breaking the chapter goal into 3-5 micro-scenes (Beats).
2.  **Beat Expansion**: Expanding each micro-scene into 600–1200 words of detailed prose.
3.  **Chapter Synthesis**: Stitching expanded beats into a coherent chapter with transitions and hooks.

The following diagram illustrates the flow from code entities to the generated manuscript:

**Writing Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Planning Space"
        NP["novel_plan.md"] --> BSG["beat_sheet_generator.py"]
        OA["outline_anchors.json"] --> BSG
    end

    subgraph "Code Entity Space (Generation)"
        BSG -- "cmd_generate()" --> BSS["chXXXX_beat_sheet.json"]
        BSS -- "cmd_expand()" --> BEP["chXXXX_beatXX_expand.md"]
        BEP -- "AI Provider (NCW)" --> BER["Expanded Beat Prose"]
    end

    subgraph "Synthesis & Refinement"
        BER --> CSY["chapter_synthesizer.py"]
        CSY -- "cmd_synthesize()" --> CSM["chXXXX_synthesized.md"]
        CSM --> TH["text_humanizer.py"]
        TH -- "detect_patterns()" --> Final["Final Manuscript (.md)"]
    end

    NCW["novel_chapter_writer.py"] -.-> |"Manages LLM Calls"| BER
```
**Sources:** [scripts/beat_sheet_generator.py:7-11](), [scripts/chapter_synthesizer.py:2-10](), [scripts/novel_chapter_writer.py:5-10]().

---

### 1. Beat Sheet & Pacing Control
The `beat_sheet_generator.py` defines the "DNA" of a chapter. It prevents repetitive structure by enforcing `BEAT_TYPES` (Conflict, Bond, World Building, Revelation, Transition) [scripts/beat_sheet_generator.py:29-35](). 

*   **Pacing Profiles**: The system uses `PACING_PROFILES` (Fast, Standard, Immersive) to set word count targets and expansion directives [scripts/beat_sheet_generator.py:38-60]().
*   **Anti-Resolution**: Conflict beats are tagged with `anti_resolution: true` to ensure the AI doesn't resolve a major tension too early in the chapter [scripts/beat_sheet_generator.py:122-133]().

For details on beat types and pacing logic, see **[Beat Sheet Generator & Chapter Synthesizer (#3.1)]**.

**Sources:** [scripts/beat_sheet_generator.py:38-60](), [scripts/beat_sheet_generator.py:136-174]().

---

### 2. The Novel Chapter Writer (NCW)
The `novel_chapter_writer.py` acts as the execution layer. It handles the heavy lifting of context injection and LLM communication.

*   **Novelist Personas**: To avoid stylistic stagnation, the system rotates between three personas (Scene-Immersive, Character-Psychology, and Tension-Master) every three chapters [scripts/novel_chapter_writer.py:72-102]().
*   **Context Extraction**: The `ContextExtractor` class pulls data from `00_memory` and `02_knowledge_base` to ensure the AI "remembers" the current world state and character status [scripts/novel_chapter_writer.py:176-210]().
*   **Multi-Provider Support**: Supports OpenAI, Anthropic (including extended thinking models), and local LLMs via a unified `AIProvider` interface [scripts/novel_chapter_writer.py:56-67]().

For details on prompt engineering and AI configuration, see **[Novel Chapter Writer & AI Providers (#3.2)]**.

**Sources:** [scripts/novel_chapter_writer.py:72-102](), [scripts/novel_chapter_writer.py:118-160]().

---

### 3. Synthesis and Quality Check
Once individual beats are written, `chapter_synthesizer.py` merges them.

*   **Validation**: The `validate` command checks for "Skip Density"—the frequency of phrases like "A few days later" or "After a fierce battle"—which signal low-quality AI summarization [scripts/chapter_synthesizer.py:48-71]().
*   **Hook Detection**: It scans the final 200 characters for "hooks" (suspenseful keywords or punctuation) to ensure the chapter ends on a cliffhanger [scripts/chapter_synthesizer.py:135-139]().

**Sources:** [scripts/chapter_synthesizer.py:29-46](), [scripts/chapter_synthesizer.py:142-174]().

---

### 4. Text Humanization (De-AI)
The final stage of the pipeline is the `text_humanizer.py`. This is not a simple synonym swapper but a pattern-matching engine that targets 7 specific "AI-isms," such as "Significance Inflation" (e.g., "This moment changed everything") and "Triple Parallelism" (sentences structured in groups of three) [scripts/novel_chapter_writer.py:78-96]().

The humanizer performs a two-pass polish to lower the "AI signature" of the prose before the chapter is submitted to the **Quality Gate**.

For details on the 7 AI pattern categories and the polishing flow, see **[Text Humanizer: De-AI Processing (#3.3)]**.

**Sources:** [scripts/novel_chapter_writer.py:25-34](), [scripts/novel_chapter_writer.py:78-80]().

---

### Code Entity Mapping

| System Role | Code Entity | Primary File |
| :--- | :--- | :--- |
| **Orchestrator** | `NovelFlowExecutor` | [scripts/novel_flow_executor.py]() |
| **Planner** | `BeatSheetGenerator` | [scripts/beat_sheet_generator.py]() |
| **Drafting Engine** | `NovelChapterWriter` | [scripts/novel_chapter_writer.py]() |
| **Context Manager** | `ContextExtractor` | [scripts/novel_chapter_writer.py]() |
| **Assembler** | `ChapterSynthesizer` | [scripts/chapter_synthesizer.py]() |
| **Polisher** | `TextHumanizer` | [scripts/text_humanizer.py]() |

**Sources:** [scripts/novel_chapter_writer.py:118-210](), [scripts/beat_sheet_generator.py:1-20](), [scripts/chapter_synthesizer.py:1-20]().

---

