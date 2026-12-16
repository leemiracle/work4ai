<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Music3 · page 3 Genre Reference Library · fetched 2026-12-14 -->

# Genre Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/references/genre-router.md](skills/music-caption-rewriter/references/genre-router.md)
- [skills/music-caption-rewriter/references/index-general-pop-ballad.md](skills/music-caption-rewriter/references/index-general-pop-ballad.md)

</details>



The **Genre Reference Library** is a static, text-based repository that powers the `music-caption-rewriter` skill. It provides the structured knowledge required to transform natural language music descriptions into precise **Music 3.0 Structured Captions**. 

The library is designed around a **Progressive Disclosure Architecture**. Rather than loading all data at once, the agent navigates three distinct layers of increasing detail. This ensures efficiency and high-fidelity mapping while remaining 100% text-based—avoiding the need for external databases or embeddings [skills/README.md:91-93]().

### The Three-Layer Architecture

The library organizes musical knowledge into a hierarchy that moves from broad genre categories to specific arrangement templates.

| Layer | Component | Scope | Primary File(s) |
| :--- | :--- | :--- | :--- |
| **1: Entry** | **Genre Router** | 18 Style Families & Routing Logic | `references/genre-router.md` |
| **2: Index** | **Family Indexes** | ~1,000 Style Cards across 18 files | `references/index-*.md` |
| **3: Template** | **Caption Library** | 1,000 Full-length Structured Captions | `templates/*.txt` |

### System Logic Flow

The following diagram illustrates how the skill traverses the reference library from a user's initial "Music Brief" to the final selection of code-like templates.

**Diagram: Reference Disclosure Pipeline**
```mermaid
graph TD
    UserBrief["User Music Brief (NL)"] --> Router["genre-router.md (Logic Layer)"]
    
    subgraph "Layer 1: Routing"
    Router --> |"Normalize Aliases"| FamilySelect{"Select Style Family"}
    end

    subgraph "Layer 2: Indexing"
    FamilySelect --> |"Primary Route"| IndexFile["index-[family].md"]
    IndexFile --> |"Match Attributes"| StyleCard["Style Card (ID, Tempo, Palette)"]
    end

    subgraph "Layer 3: Templates"
    StyleCard --> |"Fetch ID"| FinalTemplate["templates/[style-id].txt"]
    end

    FinalTemplate --> |"Synthesize"| Output["Music 3.0 Structured Caption"]
```
**Sources:** [skills/README.md:64-77](), [skills/music-caption-rewriter/references/genre-router.md:1-12]()

---

### 3.1 Genre Router
The `genre-router.md` serves as the entry point for all requests. It contains a mapping table that links natural language keywords (e.g., "Mandopop," "Trap," "Lo-fi") to one of the 18 style families. It also provides critical disambiguation rules to prevent the agent from misidentifying genres based on vague mood adjectives like "epic" or "emotional" [skills/music-caption-rewriter/references/genre-router.md:12-16]().

For details on alias normalization and fusion rules, see **[Genre Router](#3.1)**.

### 3.2 Style Family Indexes
Once a family is selected, the agent opens the corresponding `index-[family].md` file. Each index contains a collection of **Style Cards**. These cards act as metadata summaries, allowing the agent to compare the user's requested tempo, mood, and instrumentation against available templates without opening every full text file [skills/music-caption-rewriter/references/index-general-pop-ballad.md:3-5]().

For details on the 18 families and the structure of Style Cards, see **[Style Family Indexes](#3.2)**.

### 3.3 Caption Template Library
The final layer consists of 1,000 `.txt` files located in the `templates/` directory. Each template is a complete, high-quality Music 3.0 caption. The agent uses these as "ground truth" references to synthesize a unique output for the user. Templates are named following a strict `style-subgenre_NNNN.txt` convention to ensure maintainability [skills/README.md:94-96]().

For details on template internal structure and the maintenance protocol, see **[Caption Template Library](#3.3)**.

---

### Mapping Natural Language to Code Entities

The library acts as a bridge between the user's creative intent and the specific IDs used by the generation system. The diagram below shows how natural language inputs are resolved into specific file entities within the repository.

**Diagram: Entity Resolution Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input1["'C-Pop Ballad'"]
        Input2["'120 BPM'"]
    end

    subgraph "Code Entity Space (Skill Library)"
        RouterEnt["references/genre-router.md"]
        IndexEnt["references/index-east-asian-ballad-heritage.md"]
        TemplateEnt["templates/east-asian-ballad_0001.txt"]
    end

    Input1 --> RouterEnt
    RouterEnt --> IndexEnt
    Input2 -.-> IndexEnt
    IndexEnt --> |"Matches ID"| TemplateEnt
```
**Sources:** [skills/README.md:81-89](), [skills/music-caption-rewriter/references/genre-router.md:18-19](), [skills/music-caption-rewriter/references/index-general-pop-ballad.md:7-12]()

---

