<!-- source: DeepWiki mcp.deepwiki.com · repo MemPalace/mempalace · page 5 AAAK Dialect & Compression · fetched 2026-11-13 -->

# AAAK Dialect & Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mempalace/dialect.py](mempalace/dialect.py)
- [mempalace/i18n/be.json](mempalace/i18n/be.json)
- [mempalace/i18n/id.json](mempalace/i18n/id.json)
- [mempalace/i18n/it.json](mempalace/i18n/it.json)
- [tests/benchmarks/benchmark_dialect.py](tests/benchmarks/benchmark_dialect.py)
- [tests/test_encoding_hardening.py](tests/test_encoding_hardening.py)
- [tests/test_i18n.py](tests/test_i18n.py)

</details>



The **AAAK (Abbreviation/Acronym/Asynchronous/K-structure)** dialect is a structured, lossy symbolic summary format designed to pack high-density information into a compact, human-readable representation [mempalace/dialect.py:3-8](). While MemPalace defaults to **raw verbatim storage** to achieve its high recall benchmarks, AAAK serves as an optional compression layer (the "Closet" layer) that trades full fidelity for token efficiency [mempalace/dialect.py:12-15]().

AAAK is specifically designed for **repeated entities at scale** and is natively readable by any Large Language Model (LLM) without a dedicated decoder [mempalace/dialect.py:8-10]().

### Core Concepts & Role in L1

In the MemPalace architecture, AAAK occupies the **L1 (Closet)** memory layer. While the **L0 (Drawer)** layer stores raw text, the AAAK dialect extracts the "soul" of a memory—its participants, emotional weight, technical decisions, and core topics—into a structured string [mempalace/dialect.py:20-25]().

*   **Lossy by Design**: AAAK cannot be used to reconstruct original text. It is a structured summary layer that points to the original verbatim content (drawers) [mempalace/dialect.py:12-14]().
*   **Token Density**: It uses 3-character entity codes (e.g., `ALC` for Alice) and universal emotion codes (e.g., `vul` for vulnerability) to reduce the footprint of recurring context [mempalace/dialect.py:26-33](), [mempalace/dialect.py:53-94]().
*   **Heuristic Extraction**: The system uses keyword signals to detect technical architecture details, explicit decisions, and emotional turning points [mempalace/dialect.py:97-158]().
*   **Onboarding Integration**: The system seeds these entity codes during the initial `mempalace init` flow, creating a bootstrap for the dialect before mining begins [mempalace/onboarding.py:145-192](), [tests/test_onboarding.py:142-198]().

Sources: [mempalace/dialect.py:1-42](), [mempalace/onboarding.py:145-192]()

### From Natural Language to AAAK Symbols

The following diagram illustrates how raw conversation or code comments are transformed into the AAAK symbolic format by the `Dialect` class.

**Diagram: Natural Language to AAAK Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'We decided to use GraphQL instead of REST for the API layer.'"]
        B["'Alice felt really excited about the breakthrough.'"]
    end

    subgraph "Code Entity Space: Dialect Class"
        D["Dialect._detect_entities_in_text()"]
        E["Dialect._detect_emotions()"]
        F["Dialect._extract_topics()"]
        G["Dialect._extract_key_sentence()"]
    end

    subgraph "AAAK Symbolic Space"
        H["ZID:ALC|graphql_api|'chose GraphQL over REST'|0.9|excite|DECISION,TECHNICAL"]
    end

    A --> F
    A --> G
    B --> D
    B --> E
    D --> H
    E --> H
    F --> H
    G --> H
```
Sources: [mempalace/dialect.py:300-311](), [tests/test_dialect.py:12-105]()

### Format Components & Child Pages

The AAAK format consists of four primary structural elements defined in the `Dialect` class [mempalace/dialect.py:20-25]():

| Component | Format String | Purpose |
| :--- | :--- | :--- |
| **Header** | `FILE_NUM|PRIMARY_ENTITY|DATE|TITLE` | Global context for a collection of memories [mempalace/dialect.py:21](). |
| **Zettel** | `ZID:ENTITIES|topic_keywords|"key_quote"|WEIGHT|EMOTIONS|FLAGS` | The atomic unit of memory (the "note") [mempalace/dialect.py:22](). |
| **Tunnel** | `T:ZID<->ZID|label` | Cross-wing connections or asynchronous links [mempalace/dialect.py:23](). |
| **Arc** | `ARC:emotion->emotion->emotion` | The emotional trajectory or "story arc" of a session [mempalace/dialect.py:24](). |

*   For the complete header structure, Zettel encoding rules, and flag definitions, see **[AAAK Format Specification](#5.1)**.
*   For method signatures, compression pipelines, and multilingual i18n support, see **[Dialect Class API & Compression Pipeline](#5.2)**.

Sources: [mempalace/dialect.py:20-42](), [tests/test_i18n.py:1-46]()

### The Compression Pipeline

Compression is handled by the `Dialect` class in `mempalace/dialect.py`. The pipeline bridges natural text input to structured symbol outputs through discrete analytical phases.

**Diagram: Dialect Compression Pipeline**
```mermaid
graph LR
    Input["Raw Text Input"] --> Detect["Dialect._detect_entities_in_text()"]
    Detect --> Emote["Dialect._detect_emotions()"]
    Emote --> Topics["Dialect._extract_topics()"]
    Topics --> KeySent["Dialect._extract_key_sentence()"]
    KeySent --> Encode["Dialect.encode_zettel()"]
    Encode --> Output["AAAK Symbolic Output"]

    subgraph "Code Entity Space: mempalace/dialect.py"
        Detect
        Emote
        Topics
        KeySent
        Encode
    end
```
Sources: [mempalace/dialect.py:40-158](), [tests/test_dialect.py:133-161]()

1.  **Entity Detection**: Maps names to 3-letter codes using the provided entity dictionary or auto-generation [mempalace/dialect.py:40-56]().
2.  **Emotion & Flag Scoring**: Uses `_EMOTION_SIGNALS` and `_FLAG_SIGNALS` to tag the entry with metadata like `DECISION`, `PIVOT`, or `TECHNICAL` [mempalace/dialect.py:97-158]().
3.  **Topic Extraction**: Strips `_STOP_WORDS` and boosts technical terms to find the most relevant keywords [mempalace/dialect.py:161-297]().
4.  **Key Sentence Truncation**: Selects and truncates the most representative sentence to maintain compact size [tests/test_dialect.py:89-105]().

Sources: [mempalace/dialect.py:40-297](), [tests/test_dialect.py:89-131]()

### Performance & Trade-offs

*   **Size Reduction**: The `compression_stats()` method tracks the `size_ratio` between original text and the AAAK summary [tests/test_dialect.py:107-131]().
*   **Lossy Retrieval**: AAAK is intended for long-term archival where token costs for massive context windows become prohibitive. It acts as a structured "map" to the raw "territory" stored in drawers [mempalace/dialect.py:12-15]().
*   **LLM Native**: Because it uses pipe-separated values and clear headers, LLMs can parse and generate this format without custom code, making it ideal for LLM-enhanced workflows [mempalace/dialect.py:8-10]().
*   **Encoding Hardening**: The dialect system is hardened against non-UTF-8 locales, ensuring that symbolic summaries containing non-ASCII characters (e.g., umlauts or CJK) round-trip correctly even on systems with legacy default encodings [tests/test_encoding_hardening.py:1-17]().

Sources: [mempalace/dialect.py:1-42](), [tests/test_dialect.py:107-131](), [tests/test_encoding_hardening.py:55-83]()

---

