<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · extra page Layout Analysis: Blocks, Columns & Classification · fetched 2026-11-19 -->

# Layout Analysis: Blocks, Columns & Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/__init__.py](pageindex/flash/__init__.py)
- [pageindex/flash/blocks/__init__.py](pageindex/flash/blocks/__init__.py)
- [pageindex/flash/blocks/build.py](pageindex/flash/blocks/build.py)
- [pageindex/flash/blocks/join_rules.py](pageindex/flash/blocks/join_rules.py)
- [pageindex/flash/classification/body_text.py](pageindex/flash/classification/body_text.py)
- [pageindex/flash/classification/header_footer.py](pageindex/flash/classification/header_footer.py)
- [pageindex/flash/classification/keyword_tables.py](pageindex/flash/classification/keyword_tables.py)
- [pageindex/flash/classification/toc_boilerplate.py](pageindex/flash/classification/toc_boilerplate.py)
- [pageindex/flash/clustering/merge_rules.py](pageindex/flash/clustering/merge_rules.py)
- [pageindex/flash/columns/gutters.py](pageindex/flash/columns/gutters.py)
- [pageindex/flash/labels/caption_regions.py](pageindex/flash/labels/caption_regions.py)
- [pageindex/flash/model/block.py](pageindex/flash/model/block.py)

</details>



## Purpose and Scope
This page details the layout analysis subsystem within the `pageindex.flash` pipeline [pageindex/flash/__init__.py:1-5](). It covers how parsed text lines are clustered into coherent text blocks [pageindex/flash/blocks/build.py:95-96](), how multi-column page layouts are detected using sweep-line gutter analysis [pageindex/flash/columns/gutters.py:78-87](), the programmatic merge rules governing block formation [pageindex/flash/blocks/join_rules.py:73-84](), and the downstream classification routines that identify body paragraphs [pageindex/flash/classification/body_text.py:89-90](), headers/footers [pageindex/flash/classification/header_footer.py:135-139](), TOC boilerplate [pageindex/flash/classification/toc_boilerplate.py:114-136](), and figure/table captions [pageindex/flash/labels/caption_regions.py:101-107]().

---

## 1. Block Building and Joining Mechanics

Once the character-level parser produces sorted lines of text, the flash indexing engine groups adjacent lines into logical blocks. This process occurs in two primary phases: an initial line-to-line spatial clustering pass and a subsequent heading-body splitting post-processor.

### Line Clustering via `cluster_lines_into_blocks`
The function `cluster_lines_into_blocks()` [pageindex/flash/blocks/build.py:95-96]() iterates through sorted page lines using a `SortedKeyList` [pageindex/flash/blocks/build.py:98]() keyed by left-edge coordinates (`left_edge_key`) [pageindex/flash/blocks/build.py:88](). For each incoming `Line`, the algorithm queries neighboring blocks using bidirectional bisect walks:
- **Predecessor Walk:** Inspects blocks whose right edge overlaps or is adjacent to the candidate line's left edge [pageindex/flash/blocks/build.py:116-124]().
- **Successor Walk:** Inspects blocks whose left edge overlaps or is adjacent to the candidate line's right edge [pageindex/flash/blocks/build.py:128-135]().

Candidates are sorted by vertical and horizontal positioning (`bottom`, `top`, `left`, `right`) [pageindex/flash/blocks/build.py:137-138]() and evaluated against joining rules [pageindex/flash/blocks/build.py:144-146](). If a compatible block is found, the line is appended, the block is removed from the sorted index, updated, and re-inserted [pageindex/flash/blocks/build.py:148-154](). Otherwise, the block is closed and emitted [pageindex/flash/blocks/build.py:156-158]().

### Heading-Body Splitting
Blocks that merge a short section heading with subsequent body text in a single vertical span are split by `split_heading_body_blocks()` [pageindex/flash/blocks/build.py:45-46](). Single-line blocks or blocks with identical span styles between the first line and last line bypass this check [pageindex/flash/blocks/build.py:55-61](). If tokenized prefixes match section heading trie structures (`SECTION_HEADING_TRIE`), the block is severed immediately after the first line [pageindex/flash/blocks/build.py:68-78]().

```mermaid
graph TD
    A["Raw Lines Input: Line"] --> B["cluster_lines_into_blocks(ctx: BlockClusterContext)"]
    B --> C["SortedKeyList Index Lookup: left_edge_key"]
    C --> D{"should_join_line_to_block()"}
    D -- "Yes" --> E["existing_block.add_line(candidate_line)"]
    D -- "No" --> F["Emit Closed Block"]
    E --> G["split_heading_body_blocks(input_blocks)"]
    F --> G
    G --> H{"SECTION_HEADING_TRIE Match?"}
    H -- "Yes" --> I["Split Heading Block & Body Block"]
    H -- "No" --> J["Keep Original Block"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** `pageindex/flash/blocks/build.py` [pageindex/flash/blocks/build.py:1-173](), `pageindex/flash/blocks/join_rules.py` [pageindex/flash/blocks/join_rules.py:1-48]()

---

## 2. Column Gutter Detection and Splitting

Multi-column documents require structural division prior to reading-order assembly. The column analysis module (`pageindex/flash/columns/gutters.py`) detects vertical and horizontal whitespace channels (gutters) using a sweep-line algorithm [pageindex/flash/columns/gutters.py:78-87]().

### Sweep Events and Column Context
Lines are translated into `SweepEvent` objects representing entry and exit boundaries along the sweep dimension [pageindex/flash/columns/gutters.py:26-33](). Page-level geometry thresholds are computed in `ColumnDetectionContext`, which establishes minimum gap tolerances and scaling factors based on page dimensions [pageindex/flash/columns/gutters.py:56-69]().

### Gutter Candidate Scoring
`collect_gutter_candidates()` scans intervals between overlapping line events where active line counts drop to zero [pageindex/flash/columns/gutters.py:78-103](). Each candidate gap is scored by `_score_gutter_gap()` [pageindex/flash/columns/gutters.py:105-116]() using several heuristics:
- Minimum gap size validation (`min_gap`) [pageindex/flash/columns/gutters.py:119-121]()
- Line weight and density distributions across the gap [pageindex/flash/columns/gutters.py:124-152]()
- Rejection of table-of-contents dot leaders (`DOT_LEADER_RE`) which might otherwise trigger false column splits [pageindex/flash/columns/gutters.py:70]()

| Component | Class / Function | Role |
| :--- | :--- | :--- |
| **Events** | `SweepEvent` [pageindex/flash/columns/gutters.py:26]() | Represents line bounding coordinate entry/exit points during sweeps. |
| **Candidates** | `SplitCandidate` [pageindex/flash/columns/gutters.py:41]() | Holds gutter start/end coordinates, sweep direction, and computed score. |
| **Context** | `ColumnDetectionContext` [pageindex/flash/columns/gutters.py:56]() | Computes page-relative width thresholds and constraints for valid gutters. |
| **Scorer** | `_score_gutter_gap()` [pageindex/flash/columns/gutters.py:105]() | Evaluates gap viability against typography, dot-leaders, and line spans. |

```mermaid
graph TD
    A["Page Lines Input"] --> B["ColumnDetectionContext(primary_item, secondary_item, candidate_item)"]
    B --> C["Generate SweepEvent objects"]
    C --> D["collect_gutter_candidates()"]
    D --> E["_score_gutter_gap()"]
    E --> F{"item_value >= min_gap & No DOT_LEADER_RE?"}
    F -- "Yes" --> G["SplitCandidate emitted"]
    F -- "No" --> H["Discard Gap"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Sources:** `pageindex/flash/columns/gutters.py` [pageindex/flash/columns/gutters.py:1-345]()

---

## 3. Clustering Merge Rules & Conditions

The block clustering engine enforces strict uniqueness and spatial constraints to avoid multiset duplication and incorrect text agglomeration.

### Sorted-Set Insertion Semantics
To prevent duplicate blocks with identical left-edge coordinates from entering the active pool, `_set_add()` performs a bisection lookup on the `SortedKeyList` [pageindex/flash/blocks/build.py:87-93](). If an existing block shares the identical `left_edge_key`, the incoming block is dropped [pageindex/flash/blocks/build.py:90-91]().

### Candidate Evaluation Criteria
During the neighborhood scan [pageindex/flash/blocks/build.py:114-135](), candidate blocks must satisfy:
1. **Horizontal Overlap:** Existing block right edges must meet or exceed the candidate line's left edge (and vice-versa for successors) [pageindex/flash/blocks/build.py:121,132]().
2. **Vertical Proximity:** Distance between adjacent lines must fall within font-height multipliers defined in join rules [pageindex/flash/blocks/join_rules.py:166-170]().
3. **Alignment Compatibility:** Indentation and justification flags must match to prevent merging distinct table cells or sidebar elements into main body text [pageindex/flash/blocks/join_rules.py:92-98]().

**Sources:** `pageindex/flash/blocks/build.py` [pageindex/flash/blocks/build.py:1-173](), `pageindex/flash/blocks/join_rules.py` [pageindex/flash/blocks/join_rules.py:1-326](), `pageindex/flash/clustering/merge_rules.py` [pageindex/flash/clustering/merge_rules.py:1-190]()

---

## 4. Layout Classification Subsystems

Once blocks are formed and columns are segmented, classification modules categorize each block into semantic categories: body text, headers/footers, boilerplate, and captions.

### Body Text Classification
The predicate `is_body_paragraph()` [pageindex/flash/classification/body_text.py:89-90]() determines if a block constitutes substantive body text by evaluating:
- **Weighted Character Ratios:** `block.weighted_ratio_primary >= 0.6` [pageindex/flash/classification/body_text.py:91]()
- **Width-Per-Line Ratios:** Rejects low-density lines, narrow sidebars, or isolated fragments based on IEEE-style density calculations [pageindex/flash/classification/body_text.py:102-112]()
- **Sentence Punctuation Density:** Checks minimum sentence punctuation frequency relative to line counts [pageindex/flash/classification/body_text.py:109,119]()
- **Boilerplate Suppression:** Strips copyright notices, acknowledgements, and procedural prefixes matched via `BOILERPLATE_TRIE` [pageindex/flash/classification/body_text.py:134-138]()

### Headers, Footers, and Recurring Text
- **Recurring Text Tracking:** `record_recurring_text()` hashes normalized string content using `jenkins_hash()` and tallies occurrences across the document to detect running headers/footers [pageindex/flash/classification/body_text.py:73-76]().
- **Page Number Extraction:** `span_page_number()` parses integer strings and Roman numerals (`_ROMAN_NUMERALS`) from potential footer/header spans [pageindex/flash/classification/body_text.py:173-190]().

### TOC and Boilerplate Suppression
- **Side-Rail Watermarks:** `mark_watermarks()` buckets skewed side-rail blocks by normalized text to flag repeating marginalia [pageindex/flash/classification/toc_boilerplate.py:79-101]().
- **Boilerplate Predicate:** `is_boilerplate_block()` checks institutional or thesis-specific terminology using `INSTITUTION_THESIS_TRIE` and `PROFESSOR_TITLES_TRIE` [pageindex/flash/classification/toc_boilerplate.py:108-136]().
- **TOC Range Extraction:** `detect_toc_range()` and `extract_number_column()` identify increasing page number runs and dot-leader rows [pageindex/flash/classification/toc_boilerplate.py:144-174]().

### Captions and Structural Numbering
The caption module (`pageindex/flash/labels/caption_text.py`) identifies figure, table, and equation captions using structural number regex patterns [pageindex/flash/labels/caption_regions.py:7-22]().
- **Region Growth:** `extend_caption_region()` accumulates blocks forward or backward from labeled entries until a boundary is reached [pageindex/flash/labels/caption_regions.py:101-108]().
- **Deduplication:** `dedupe_caption_entries()` retains the highest-ranking unique caption per label [pageindex/flash/labels/caption_regions.py:80-93]().

**Sources:** 
- `pageindex/flash/classification/body_text.py` [pageindex/flash/classification/body_text.py:1-209]()
- `pageindex/flash/classification/header_footer.py` [pageindex/flash/classification/header_footer.py:1-541]()
- `pageindex/flash/classification/toc_boilerplate.py` [pageindex/flash/classification/toc_boilerplate.py:1-416]()
- `pageindex/flash/labels/caption_regions.py` [pageindex/flash/labels/caption_regions.py:1-366]()

---

