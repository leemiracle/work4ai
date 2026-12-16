<!-- source: DeepWiki mcp.deepwiki.com · repo VectifyAI/PageIndex · extra page Heading Detection & Outline Assembly · fetched 2026-11-19 -->

# Heading Detection & Outline Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pageindex/flash/heading_detection/detectors.py](pageindex/flash/heading_detection/detectors.py)
- [pageindex/flash/heading_detection/neighbors.py](pageindex/flash/heading_detection/neighbors.py)
- [pageindex/flash/heading_detection/page_scan.py](pageindex/flash/heading_detection/page_scan.py)
- [pageindex/flash/heading_detection/style_detectors.py](pageindex/flash/heading_detection/style_detectors.py)
- [pageindex/flash/outline/filtering.py](pageindex/flash/outline/filtering.py)
- [pageindex/flash/outline_assembly/__init__.py](pageindex/flash/outline_assembly/__init__.py)
- [pageindex/flash/outline_assembly/assembly.py](pageindex/flash/outline_assembly/assembly.py)
- [pageindex/flash/outline_assembly/candidates.py](pageindex/flash/outline_assembly/candidates.py)
- [pageindex/flash/title/detect.py](pageindex/flash/title/detect.py)
- [pageindex/flash/title/scoring.py](pageindex/flash/title/scoring.py)

</details>



### Purpose and Scope
This page details the implementation of heading candidate generation, style and text detectors, neighbor and page-scan heuristics, title detection and scoring, and the clique/selection-based outline assembly pipeline within the `pageindex.flash` subsystem [pageindex/flash/outline_assembly/assembly.py:1-160](). It transforms parsed layout blocks into structured `HeadingCandidate` and `OutlineNode` instances, assembling them into a nested hierarchical tree index [pageindex/flash/outline_assembly/candidates.py:53-104]().

Sources: `pageindex/flash/outline_assembly/assembly.py:1-160()`, `pageindex/flash/outline_assembly/candidates.py:53-104()`

---

## 1. Heading Candidate Generation & Style/Text Detectors

The heading candidate pipeline converts layout blocks into structured `HeadingCandidate` instances by inspecting token streams, font characteristics, and structural numbering [pageindex/flash/outline_assembly/assembly.py:72-137]().

The core function `build_heading_from_block()` initializes a `HeadingCandidate` by tokenizing the input block via `tokenize_block()`, analyzing leading lines for numbering patterns (such as `1.2.3`) using `numbering_kind()` and `numbering_text()`, and assigning type markers and prominence flags [pageindex/flash/outline_assembly/assembly.py:72-137]().

Specialized detectors evaluate candidate prefix tokens for numbered headings (`detect_numbered_heading`), Roman numerals, CJK numbers, and letter-based outlines (`detect_labeled_heading`) [pageindex/flash/heading_detection/detectors.py:52-164](). Font-size and position fallbacks are handled by `detect_font_heading()` in style detectors [pageindex/flash/heading_detection/style_detectors.py:50-130]().

Diagram: Natural Language Heading Space to `HeadingCandidate` Code Entities
```mermaid
graph TD
    RawBlock["Raw Block Text"] --> Tokenizer["tokenize_block()"]
    Tokenizer --> NumCheck["numbering_kind() / numbering_text()"]
    NumCheck -->|Numbered Prefix| NumCand["detect_numbered_heading()"]
    NumCheck -->|Roman/CJK/Letter| LabCand["detect_labeled_heading()"]
    NumCheck -->|Font/Style Fallback| FontCand["detect_font_heading()"]
    NumCand --> HC["HeadingCandidate"]
    LabCand --> HC
    FontCand --> HC

    sub5["Sources: pageindex/flash/outline_assembly/assembly.py:72-137, pageindex/flash/heading_detection/detectors.py:52-164"]
```
Sources: `pageindex/flash/outline_assembly/assembly.py:72-137()`, `pageindex/flash/heading_detection/detectors.py:52-164()`, `pageindex/flash/heading_detection/style_detectors.py:50-130()`

---

## 2. Neighbor and Page-Scan Heuristics

Whole-page scans evaluate block sequences to identify valid headings using geometric and contextual neighbor checks [pageindex/flash/heading_detection/page_scan.py:63-145](). The `scan_page_headings()` function iterates through page blocks, skipping cover pages and already classified elements [pageindex/flash/heading_detection/page_scan.py:63-145]().

Spatial relationships are tracked via `PageNeighborMap`, which divides pages into horizontal buckets for constant-time lookups using helper functions like `neighbor_above()`, `body_neighbor_above()`, and `neighbor_right()` [pageindex/flash/heading_detection/neighbors.py:24-131](). Heuristics assess vertical spacing gaps relative to average font sizes, uppercase density (`is_caps_heavy`), and whether the preceding or succeeding blocks disrupt heading flow [pageindex/flash/heading_detection/page_scan.py:63-145]().

```mermaid
graph TD
    PageScan["scan_page_headings()"] --> CoverCheck["is_cover_page()"]
    CoverCheck -->|Not Cover| BlockIter["Iterate page.secondary_slot"]
    BlockIter --> NeighborMap["PageNeighborMap & neighbor_above()"]
    NeighborMap --> IsolateCheck["Isolated Heading & Gap Heuristics"]
    IsolateCheck -->|Valid| PushCand["push_candidate()"]

    sub6["Sources: pageindex/flash/heading_detection/page_scan.py:63-145, pageindex/flash/heading_detection/neighbors.py:24-131"]
```
Sources: `pageindex/flash/heading_detection/page_scan.py:63-145()`, `pageindex/flash/heading_detection/neighbors.py:24-131()`

---

## 3. Title Detection and Scoring

Document title detection is performed across early pages using `detect_title()`, which instantiates a `TitleSearchState` to inspect cover-like pages via `is_cover_like_page()` and early body blocks [pageindex/flash/title/detect.py:42-125]().

The scoring engine (`score_title_candidate`) accumulates statistics over candidate groups, evaluating alignment codes via `alignment_code()`, font size deltas, bracket counts, and email patterns to select the primary document title [pageindex/flash/title/scoring.py:101-177]().

Diagram: Title Extraction Space to `TitleSearchState` and `TitleCandidate` Entities
```mermaid
graph TD
    DocInput["Raw Document Pages"] --> TitleSearch["detect_title()"]
    TitleSearch --> StateInit["TitleSearchState"]
    StateInit --> CoverEval["is_cover_like_page()"]
    CoverEval -->|Cover or Early Page| BlockCandidate["is_title_candidate_block()"]
    BlockCandidate --> ScoreEngine["score_title_candidate()"]
    ScoreEngine --> BestTitle["TitleCandidate Object"]

    sub7["Sources: pageindex/flash/title/detect.py:42-125, pageindex/flash/title/scoring.py:40-177"]
```
Sources: `pageindex/flash/title/detect.py:42-125()`, `pageindex/flash/title/scoring.py:40-177()`

---

## 4. Clique and Selection-Based Outline Assembly

Once candidates are gathered, `assemble_outline()` merges general and labeled candidates, builds keyword cliques via `find_keyword_clique()`, and applies filters to construct the outline hierarchy [pageindex/flash/outline_assembly/assembly.py:74-160]().

Rejection rules implemented in `should_reject_heading()` filter out false positives by comparing font distances, numbering depths, and hierarchy constraints [pageindex/flash/outline_assembly/selection.py:34-103](). Level assignments and tree construction are coordinated via `OutlineState`, `HierarchyStack`, and `find_parent_heading()` [pageindex/flash/outline_assembly/selection.py:36-82](). Finally, outline blocks are marked with types via `mark_outline_block_types()` and serialized into dictionaries via `outline_to_dict_tree()` [pageindex/flash/outline_assembly/assembly.py:42-61]() [pageindex/flash/outline_assembly/__init__.py:85-94]().

```mermaid
graph TD
    Assemble["assemble_outline()"] --> Clique["find_keyword_clique()"]
    Clique --> Partition["partition_candidates()"]
    Partition --> RejectCheck["should_reject_heading()"]
    RejectCheck -->|Retained| StackPush["push_heading_to_state()"]
    StackPush --> Hierarchy["HierarchyStack & find_parent_heading()"]
    Hierarchy --> OutTree["OutlineNode Tree Structure"]

    sub8["Sources: pageindex/flash/outline_assembly/assembly.py:74-160", "pageindex/flash/outline_assembly/selection.py:34-82"]
```
Sources: `pageindex/flash/outline_assembly/assembly.py:42-160()`, `pageindex/flash/outline_assembly/selection.py:34-103()`, `pageindex/flash/outline_assembly/__init__.py:85-94()`

---

