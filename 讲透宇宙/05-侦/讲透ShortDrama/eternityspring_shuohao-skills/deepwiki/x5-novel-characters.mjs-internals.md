<!-- source: DeepWiki mcp.deepwiki.com · repo eternityspring/shuohao-skills · extra page novel-characters.mjs Internals · fetched 2026-11-12 -->

# novel-characters.mjs Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-characters/scripts/novel-characters.mjs
- skills/novel-characters/scripts/selftest.mjs

</details>



The `novel-characters.mjs` script serves as the deterministic backbone of the `novel-characters` skill. Implemented with zero external dependencies to run natively on Node.js 18+ (`[skills/novel-characters/scripts/novel-characters.mjs:1-9]()`), it handles text chunking, cross-chunk roster merging, alias candidate generation, deterministic merge application, outline seeding, cast assembly, structural validation, graph generation, and final HTML/Markdown rendering.

---

## 1. Text Chunking & Boundary Guardrails (`chunkText`)

Long-form novels exceed single-prompt context or attention limits. To extract characters comprehensively without context degradation, `chunkText` segments source text into overlapping chunks partitioned along paragraph and sentence boundaries.

### Key Constants & Parameters
* `CHUNK_SIZE`: Set to `40,000` characters to maximize model context utilization while minimizing seam count (`[skills/novel-characters/scripts/novel-characters.mjs:18]()`).
* `CHUNK_OVERLAP`: Set to `1,200` characters to ensure characters introduced near chunk boundaries remain visible to adjacent extraction passes (`[skills/novel-characters/scripts/novel-characters.mjs:19]()`).
* `MAX_CHUNKS`: Capped at `24` chunks, establishing a hard safety ceiling (~93 million net characters after overlap adjustment) (`[skills/novel-characters/scripts/novel-characters.mjs:17-20]()`).

### Algorithm Implementation
`chunkText` scans up to `CHUNK_SIZE`, searching the final 20% of the window for paragraph breaks (`\n\n`) or sentence terminators (`。`, `！`, `？`, `. `) to avoid cutting mid-sentence.

```mermaid
graph TD
    A["RawInputText"] --> B["chunkText()"]
    B --> C["ParagraphBoundaryScan"]
    C --> D["Chunk1_0_to_40k"]
    C --> E["Chunk2_38.8k_to_78.8k"]
    D --> F["OverlapRegion_1200ch"]
    E --> F
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
```
*Sources: [skills/novel-characters/scripts/novel-characters.mjs:26-58](), [skills/novel-characters/scripts/selftest.mjs:56-75]()*

---

## 2. Roster Merging, Candidate Detection, and Merge Application

Extracting characters independently across chunks creates fragmented records where aliases (e.g., `陆行远`, `陆`, `姑娘`) exist as separate entities. Three core functions manage identity resolution.

### Functions and Data Flow
1. `mergeRoster(batches)`: Normalizes names and aliases into lowercase keys (`keyOf`), merging attributes (`notes`, `quotes`, `aliases`) onto a primary record. Characters are sorted descending by mention count (proxy for screen time) (`[skills/novel-characters/scripts/novel-characters.mjs:69-104]()`).
2. `mergeCandidates(cast)`: Scans the roster for substring inclusions (e.g., `陆` $\subset$ `陆行远`) that lack explicit cross-chunk alias linkage, flagging them as potential duplicates for model review (`[skills/novel-characters/scripts/novel-characters.mjs:113-136]()`).
3. `applyMerges(cast, merges)`: Executes structural consolidation based on verified merge instructions (`{ keep, absorb: [...] }`). Operates on deep copies, throwing detailed validation errors if a target or victim cannot be located, ensuring input data remains unpolluted on failure (`[skills/novel-characters/scripts/novel-characters.mjs:144-176]()`).

```mermaid
graph TD
    A["ChunkBatchesBatch1_N"] --> B["mergeRoster()"]
    B --> C["CollapsedCastRoster"]
    C --> D["mergeCandidates()"]
    D --> E["SuspectPairsList"]
    E --> F["ModelHumanReview"]
    F --> G["MergesJSONInstruction"]
    G --> H["applyMerges()"]
    H --> I["ValidatedUnifiedCast"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
    style H fill:#none
    style I fill:#none
```
*Sources: [skills/novel-characters/scripts/novel-characters.mjs:69-176](), [skills/novel-characters/scripts/selftest.mjs:79-205]()*

---

## 3. Seeding, Assembly, Validation, Graphing & Rendering

Beyond extraction and merging, `novel-characters.mjs` orchestrates the complete cast pipeline from outline data to final human-readable distribution formats.

### Pipeline Subsystem Mapping
* `seedFromOutline`: Extracts initial character mentions and structural hierarchy directly from `outline.json`.
* `assembleCast`: Integrates roster attributes, casting weights, and profile metadata into a unified `cast.json` structure.
* `validateCast`: Enforces schema compliance, tier limits, and mandatory attribute checks.
* `buildGraph`: Constructs relational networks linking characters by shared scene occurrences or narrative ties.
* `renderHtml` / `renderMarkdown`: Compiles the validated cast and graph into interactive HTML workbooks or Markdown documentation.

```mermaid
graph TD
    A["OutlineJSON"] --> B["seedFromOutline()"]
    B --> C["RawCastSeed"]
    C --> D["assembleCast()"]
    D --> E["validateCast()"]
    E --> F["buildGraph()"]
    F --> G["renderHtml()"]
    F --> H["renderMarkdown()"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
    style H fill:#none
```
*Sources: [skills/novel-characters/scripts/novel-characters.mjs:1-2003](), [skills/novel-characters/scripts/selftest.mjs:10-32]()*

---

