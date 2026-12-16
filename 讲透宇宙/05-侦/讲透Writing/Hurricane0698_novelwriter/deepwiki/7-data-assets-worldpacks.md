<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 7 Data Assets & Worldpacks · fetched 2026-11-12 -->

# Data Assets & Worldpacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- app/core/seed_demo.py
- data/worldpacks/journey-to-the-west.json
- scripts/generate_demo_window_index_artifact.py
- tests/test_seed_demo.py

</details>



This page documents the bundled data assets and the standardized formats used for initializing novel environments, tokenization, and demo experiences. These assets are critical for the "out-of-the-box" experience and provide the ground truth for the system's world-building capabilities.

## Worldpack v1 Schema

Worldpacks are JSON-based interchange formats used to define pre-constructed world models. They allow for the bulk import of entities, relationships, and systems into a novel's world model.

### Schema Structure
The `worldpack.v1` schema is designed to support both "surface" information (what is known by characters) and "truth" information (the actual underlying facts), which the AI uses to manage dramatic irony and plot consistency.

| Field | Type | Description |
| :--- | :--- | :--- |
| `schema_version` | String | Must be `worldpack.v1`. |
| `pack_id` | String | Unique identifier for the pack. |
| `entities` | Array | List of entity objects containing `key`, `name`, `entity_type`, `aliases`, and `attributes`. |
| `attributes` | Array | Nested in entities. Includes `surface`, `truth`, and `visibility`. |

### Attribute Visibility Levels
Attributes within a Worldpack use a visibility system to control how they are injected into the LLM context:
*   **active**: The attribute is currently relevant and should be prioritized in context.
*   **reference**: The attribute is for background reference only.
*   **hidden**: The attribute is "secret" (e.g., a character's true identity) and is handled specifically by the backend logic.

**Sources:**
*   [data/worldpacks/journey-to-the-west.json:1-10]() (Schema metadata)
*   [data/worldpacks/journey-to-the-west.json:12-45]() (Entity and attribute structure)
*   [app/core/world/worldpack_import.py:37-37]() (Import logic reference)

---

## Bundled Assets & Data Flow

The codebase includes several static assets used for bootstrapping and demoing. These are explicitly preserved during Docker builds and deployment.

### 1. Tokenization Stop-words
Located in `data/common_words/`, these files (`en.txt`, `zh.txt`) contain newline-separated lists of common words (stop-words). The bootstrap pipeline uses these to filter out non-informative tokens during entity extraction and co-occurrence analysis.

### 2. Journey to the West Demo
The primary demo asset is a 27-chapter excerpt of *Journey to the West* (`西游记`).
*   **Text Source**: `data/demo/西游记_前27回.txt`
*   **Worldpack**: `data/worldpacks/journey-to-the-west.json`
*   **Window Index**: `data/demo/西游记_前27回.window_index.v1.msgpack`

### Data Flow: Seeding the Demo Novel
When a new user is registered or invited, the system executes `seed_demo_novel` to create a functional environment without requiring an immediate LLM-intensive bootstrap run.

**Seeding Process Diagram**
```mermaid
graph TD
    subgraph "Storage Space"
        TXT["西游记_前27回.txt"]
        WP["journey-to-the-west.json"]
        IDX["window_index.v1.msgpack"]
    end

    subgraph "Logic: app/core/seed_demo.py"
        SDN["seed_demo_novel()"]
        IWP["import_worldpack_payload()"]
        MAT["materialize()"]
    end

    subgraph "Database Entities (SQLAlchemy)"
        N["Novel Model"]
        C["Chapter Model"]
        WE["WorldEntity Model"]
        WR["WorldRelationship Model"]
    end

    TXT --> SDN
    SDN --> N
    SDN --> C
    
    WP --> IWP
    IWP --> WE
    IWP --> WR
    
    IDX --> MAT
    MAT --> N
    
    style N stroke-width:2px
    style SDN stroke-dasharray: 5 5
```

**Sources:**
*   [app/core/seed_demo.py:10-14]() (Asset requirements)
*   [app/core/seed_demo.py:47-52]() (File path definitions)
*   [.dockerignore:7-14]() (Persistence rules for data assets)

---

## Demo Window Index Artifact

The Window Index Artifact is a pre-computed search index. It allows the demo novel to support context-aware AI features (like the Copilot) immediately upon creation, bypassing the need for a background `DerivedAssetJob`.

### Implementation: `DemoWindowIndexArtifact`
The class `DemoWindowIndexArtifact` in `app/core/seed_demo.py` handles the serialization and materialization of this index.

*   **Format**: Msgpack (preferred) or JSON.
*   **Validation**: The artifact includes a `source_txt_sha256` and `settings_signature`. If the source text or the system's windowing settings change, the artifact is considered invalid and must be rebuilt using `scripts/generate_demo_window_index_artifact.py`.

### Artifact Mapping to Code Entities
This diagram illustrates how the static artifact is transformed into live database-linked objects.

```mermaid
graph LR
    subgraph "Static Artifact (PackagedWindowRef)"
        PWR["chapter_number: 5<br/>start_pos: 100<br/>end_pos: 500"]
    end

    subgraph "Materialization Logic"
        MAP["chapter_id_by_number Map"]
        MAT_FUNC["PackagedWindowRef.materialize()"]
    end

    subgraph "Runtime Entity (NovelIndex)"
        WREF["window_id: 1<br/>chapter_id: 882 (DB ID)<br/>entity_count: 3"]
    end

    PWR --> MAT_FUNC
    MAP --> MAT_FUNC
    MAT_FUNC --> WREF
```

**Sources:**
*   [app/core/seed_demo.py:60-93]() (`PackagedWindowRef` definition and materialization)
*   [app/core/seed_demo.py:97-155]() (`DemoWindowIndexArtifact` schema and loading)
*   [app/core/seed_demo.py:175-199]() (`materialize` method for `NovelIndex`)
*   [scripts/generate_demo_window_index_artifact.py:14-26]() (Generation script)

---

## Technical Maintenance

### Updating the Demo
If the text in `data/demo/` is modified, or if the logic in `app/core/indexing.py` changes, the window index must be refreshed:
1.  Run `python scripts/generate_demo_window_index_artifact.py`.
2.  The script calls `write_demo_window_index_artifact()` which performs a fresh bootstrap on the demo text.
3.  The resulting `.msgpack` file is committed to the repository.

### Idempotency
The seeding logic is idempotent per user. It checks if a novel with the title "西游记" already exists for the `owner_id` before attempting to create chapters or import the Worldpack.

**Sources:**
*   [app/core/seed_demo.py:4-8]() (Idempotency documentation)
*   [tests/test_seed_demo.py:129-144]() (Idempotency test case)
*   [tests/test_seed_demo.py:64-70]() (Validation test case)

---

