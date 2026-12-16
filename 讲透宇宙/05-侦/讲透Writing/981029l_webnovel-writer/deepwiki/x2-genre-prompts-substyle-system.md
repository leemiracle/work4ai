<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · extra page Genre Prompts & Substyle System · fetched 2026-11-12 -->

# Genre Prompts & Substyle System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/skills/webnovel-write/prompts/genres/dark/writer.md
- .claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md
- .claude/skills/webnovel-write/prompts/genres/period-drama/writer.md
- .claude/skills/webnovel-write/prompts/genres/realistic/writer.md
- .claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md
- .claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md
- .claude/skills/webnovel-write/prompts/genres/zhihu-short/writer.md
- backend/services/project_prompt_store.py

</details>



The **Genre Prompts & Substyle System** is a core component of the `webnovel-write` pipeline. It ensures that the LLM adopts the specific narrative voice, pacing, and thematic constraints of a chosen genre (e.g., Xuanhuan, Rules-Mystery, Dog-blood Romance). The system uses a snapshot mechanism to lock these prompts into a project-specific directory, preventing global updates from unexpectedly changing the writing style of an ongoing novel.

## 1. System Architecture & Data Flow

The system bridges high-level genre definitions in `genre_catalog.py` with low-level Markdown prompt templates. When a project is initialized or a chapter is written, the system resolves the genre "bucket" and substyle to inject the correct writing protocol.

### 2.1.1 Logical to Physical Mapping
The following diagram illustrates how natural language genre selections are mapped to specific code entities and file paths.

**Diagram: Genre Resolution and Injection**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserChoice["User Genre Selection (e.g. '凡人流')"]
    end

    subgraph "Code Entity Space (Logic)"
        Catalog["genre_catalog.py"]
        Store["ProjectPromptStore (project_prompt_store.py)"]
        CanonicalID["canonical_substyle_id()"]
        BucketID["get_genre_bucket()"]
    end

    subgraph "Physical Storage (Templates)"
        GlobalPrompts[".claude/skills/webnovel-write/prompts/genres/"]
        XuanhuanDir["xuanhuan/writer.md"]
        SubstyleFile["xuanhuan/substyles/fanren.md"]
        ProjectSnapshot[".webnovel/prompts/genre-writer.md"]
    end

    UserChoice --> Catalog
    Catalog --> CanonicalID
    Catalog --> BucketID
    BucketID --> GlobalPrompts
    GlobalPrompts --> Store
    Store --> ProjectSnapshot
    ProjectSnapshot --> WritingPipeline["webnovel-write Pipeline"]
```
**Sources:** `backend/services/genre_catalog.py:1-50`(), `backend/services/project_prompt_store.py:152-175`()

## 2. Genre Catalog & Normalization

The `genre_catalog.py` file acts as the single source of truth for all supported genres and their associated "buckets" (folders). It provides normalization functions to handle various aliases for the same genre.

### Key Functions
*   **`canonical_genre_id(name)`**: Maps various user inputs (e.g., "玄幻", "xuanhuan", "修炼") to a standardized genre ID `[backend/services/genre_catalog.py:14-14]()`.
*   **`get_genre_bucket(genre_id)`**: Returns the physical directory name in the `.claude` prompts folder associated with that genre `[backend/services/project_prompt_store.py:155-155]()`.
*   **`canonical_substyle_id(genre, substyle)`**: Validates and normalizes the substyle (e.g., mapping "凡人流" to `fanren`) `[backend/services/project_prompt_store.py:154-154]()`.

**Sources:** `backend/services/genre_catalog.py:1-14`(), `backend/services/project_prompt_store.py:14-15`()

## 3. Project Prompt Store (Snapshot Mechanism)

The `ProjectPromptStore` class manages the lifecycle of prompts within a specific project. Instead of reading from the global `.claude` directory during every write operation, the system "snapshots" the templates into the project's local storage.

### Prompt Slots
Prompts are organized into "slots," each with a specific role in the writing pipeline:

| Slot ID | Filename | Purpose |
| :--- | :--- | :--- |
| `writer_base` | `writer-base.md` | General structural constraints for all chapters `[backend/services/project_prompt_store.py:25-31]()`. |
| `genre_writer` | `genre-writer.md` | Genre-specific writing protocols (e.g., how to write "Dark" vs "Romance") `[backend/services/project_prompt_store.py:33-39]()`. |
| `substyle_writer` | `substyle-writer.md` | Finer-grained style adjustments (e.g., "Gou-dao" vs "Upgrade-flow" in Xuanhuan) `[backend/services/project_prompt_store.py:41-47]()`. |
| `chapter_hard_constraints` | `chapter-hard-constraints.md` | Enforces word counts and outline adherence `[backend/services/project_prompt_store.py:65-74]()`. |

### Implementation Details
*   **Storage Location**: Project prompts are stored in `[project_root]/.webnovel/prompts/` `[backend/services/project_prompt_store.py:19-19]()`.
*   **Meta Tracking**: A `meta.json` file tracks the version, genre, and substyle associated with the current snapshots `[backend/services/project_prompt_store.py:20-20]()`.
*   **Initialization**: The `ensure_project_prompts` function is called during project setup to copy global templates to the project directory `[backend/services/project_prompt_store.py:187-210]()`.

**Sources:** `backend/services/project_prompt_store.py:17-103`(), `backend/services/project_prompt_store.py:187-210`()

## 4. Genre Writing Protocols

Each genre has a dedicated `writer.md` file that defines its core reading experience, forbidden elements, and "Cool-Point" mechanics.

### 4.1 Xuanhuan (Cultivation)
Focuses on the "Upward Trajectory" (昂扬向上). It mandates "Hard Anchors" like cultivation levels and resource acquisition in every chapter `[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:5-15]()`.
*   **Key Constraint**: Must include at least 3 categories of cultivation elements (e.g., meridians, pills, realm gaps) `[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:59-69]()`.

### 4.2 Rules-Mystery (规则怪谈)
Focuses on "Cognitive Pressure" (认知压迫). It emphasizes precise, cold descriptions and the discovery/verification of contradictory rules `[.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:5-17]()`.
*   **Forbidden**: "Cheap" jump scares or supernatural horror without a rule-based logic `[.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:129-135]()`.

### 4.3 Dog-Blood Romance (狗血言情)
Focuses on "Emotional Tug-of-War" (情绪拉扯). It prioritizes subtext in dialogue and physical reactions (micro-expressions) over external plot `[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:5-15]()`.
*   **Key Mechanic**: The "Emotional Temperature Scale" (Cold to Boiling) `[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:32-40]()`.

### 4.4 Dark (黑暗题材)
Focuses on the "Law of the Jungle" (丛林法则). Every victory must come with a clear cost, and alliances are always transactional `[.claude/skills/webnovel-write/prompts/genres/dark/writer.md:5-14]()`.

**Sources:** `[.claude/skills/webnovel-write/prompts/genres/xuanhuan/writer.md:1-192]()`, `[.claude/skills/webnovel-write/prompts/genres/rules-mystery/writer.md:1-136]()`, `[.claude/skills/webnovel-write/prompts/genres/dog-blood-romance/writer.md:1-166]()`, `[.claude/skills/webnovel-write/prompts/genres/dark/writer.md:1-112]()`

## 5. Pipeline Injection

During the `webnovel-write` process, the `Context Agent` assembles the final prompt by reading from the project's prompt store.

**Diagram: Prompt Assembly for LLM**
```mermaid
graph LR
    subgraph "Prompt Assembly"
        Base["writer_base"]
        Genre["genre_writer"]
        Substyle["substyle_writer"]
        HardCons["chapter_hard_constraints"]
    end

    subgraph "Pipeline Execution"
        Assemble["PromptBuilder.assemble()"]
        LLM["Claude-3.5-Sonnet"]
    end

    Base --> Assemble
    Genre --> Assemble
    Substyle --> Assemble
    HardCons --> Assemble
    Assemble --> LLM
```

The system ensures that `genre_writer_prompt` and `substyle_writer_prompt` are injected into the `polish` and `writing_user_prompt` slots to maintain consistency during both initial generation and the subsequent refinement phase `[backend/services/project_prompt_store.py:90-101]()`.

**Sources:** `backend/services/project_prompt_store.py:76-103`()

---

