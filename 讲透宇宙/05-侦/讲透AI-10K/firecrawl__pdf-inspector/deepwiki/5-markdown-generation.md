<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 5 Markdown Generation · fetched 2026-11-19 -->

# Markdown Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/markdown/convert.rs](src/markdown/convert.rs)
- [src/markdown/mod.rs](src/markdown/mod.rs)

</details>



The markdown generation subsystem is the final stage of the `pdf-inspector` pipeline. It transforms raw `TextItem` objects and detected table structures into clean, semantically structured Markdown. This process moves beyond simple text extraction by analyzing font statistics, layout patterns, and PDF structure tags to reconstruct headings, lists, code blocks, and multi-column flows.

## Overview of the Generation Pipeline

The generation process is orchestrated in `src/markdown/mod.rs` and follows a multi-stage transformation:

1.  **Layout Coordination**: Analyzing the page for side-by-side content or multi-column layouts using geometric gaps [src/markdown/mod.rs:173-200]().
2.  **Preprocessing**: Merging fragmented text (like drop caps or split headings) and stripping recurring headers/footers [src/markdown/preprocess.rs:1-10]().
3.  **Line Conversion**: Classifying individual lines into Markdown elements (headings, lists, etc.) based on visual and structural cues [src/markdown/convert.rs:468-520]().
4.  **Interleaving**: Inserting detected tables and images into the text flow at the correct reading order positions using `positioned_blocks_for_page` [src/markdown/convert.rs:133-157]() and `positioned_block_precedes_line` [src/markdown/convert.rs:90-102]().
5.  **Post-processing**: Cleaning up artifacts like hyphenation, dot leaders, and malformed URLs [src/markdown/postprocess.rs:1-15]().

### Data Flow and Entity Mapping

The following diagram maps the conceptual "Natural Language" structures to the specific code entities responsible for their generation.

**Diagram: Markdown Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Multi-column Layout"]
        B["Data Table"]
        C["Section Heading"]
        D["Bulleted List"]
        E["Code Snippet"]
    end

    subgraph "Code Entity Space (src/markdown/)"
        A1["split_side_by_side()"]
        B1["merge_continuation_tables()"]
        C1["calculate_font_stats_from_items()"]
        D1["is_list_item()"]
        E1["is_code_like()"]
    end

    A --> A1["src/markdown/mod.rs:173-173"]
    B --> B1["src/markdown/convert.rs:664-664"]
    C --> C1["src/markdown/analysis.rs:52-52"]
    D --> D1["src/markdown/classify.rs:11-11"]
    E --> E1["src/markdown/classify.rs:105-105"]
```
Sources: [src/markdown/mod.rs:173-173](), [src/markdown/convert.rs:664-664](), [src/markdown/analysis.rs:52-52](), [src/markdown/classify.rs:11-11](), [src/markdown/classify.rs:105-105]()

## Layout Coordination and Multi-Column Handling

Before text is converted, the system must determine the reading order. `pdf-inspector` identifies side-by-side layouts by looking for significant X-position gaps between groups of `TextItem` objects.

*   **Side-by-Side Detection**: The `split_side_by_side` function identifies vertical gutters (minimum 30pt) in the middle 60% of a page [src/markdown/mod.rs:173-200]().
*   **Table Protection**: It includes heuristics to prevent splitting a single wide table into two columns if the left side is text and the right side is numeric data with high Y-correlation [src/markdown/mod.rs:261-276]().
*   **Chart Region Filtering**: Items inside identified chart regions (complex vector graphics or dense line clusters) are filtered out using `items_outside_chart_regions` [src/markdown/mod.rs:85-94]() to avoid polluting the text flow with fragmented chart labels.

For more details on layout logic and band coordination, see [Layout Coordination and Multi-Column Handling](#5.1).

Sources: [src/markdown/mod.rs:72-276]()

## Line-to-Markdown Conversion

The core conversion logic resides in `convert.rs`. This module is responsible for the "intelligence" of the markdown output, determining whether a line of text is a paragraph, a heading, or a list.

### Heading Detection
Headings are detected using a combination of:
*   **Font Statistics**: `calculate_font_stats_from_items` analyzes the distribution of font sizes to identify outliers that represent titles [src/markdown/analysis.rs:52-80]().
*   **Structure Tree**: If the PDF is tagged, the system utilizes structural roles like `H1`-`H6`. However, it suppresses roles that appear too frequently to be true headings via `detect_overused_struct_heading_levels` [src/markdown/convert.rs:168-210]().
*   **Visual Cues**: The conversion loop checks for bold formatting and font size ratios relative to the body text [src/markdown/convert.rs:480-500]().

### Element Classification
*   **Lists**: `is_list_item` checks for common bullet characters or alphanumeric sequences (e.g., "1.", "a)", "•") [src/markdown/classify.rs:11-40]().
*   **Code Blocks**: `is_code_like` identifies code snippets using monospace font detection and syntax keywords [src/markdown/classify.rs:105-130]().
*   **Tables**: Tables detected in the extraction phase are merged across page breaks using `merge_continuation_tables` [src/markdown/convert.rs:664-700]().

For a deep dive into classification heuristics, see [Line-to-Markdown Conversion](#5.2).

Sources: [src/markdown/convert.rs:168-700](), [src/markdown/classify.rs:11-130](), [src/markdown/analysis.rs:52-80]()

## Pre- and Post-Processing

The final quality of the Markdown is refined through two specialized passes:

1.  **Preprocessing**: Performed in `preprocess.rs`, this stage merges "drop caps" (large initial letters) back into their parent paragraphs using `merge_drop_caps` [src/markdown/preprocess.rs:25-50]() and rejoins headings that were split across multiple lines in the PDF stream via `merge_heading_lines` [src/markdown/preprocess.rs:52-80]().
2.  **Post-processing**: Performed in `postprocess.rs`, this stage applies "polishing" logic such as rejoining words split by end-of-line hyphens, collapsing dot leaders (common in Tables of Contents), and ensuring URLs are properly formatted via `clean_markdown` [src/markdown/postprocess.rs:10-50]().

For details on the cleaning pipeline, see [Pre- and Post-Processing](#5.3).

Sources: [src/markdown/preprocess.rs:1-100](), [src/markdown/postprocess.rs:1-60]()

## System Assembly Pipeline

The following diagram illustrates how the various modules collaborate to produce the final output string.

**Diagram: Document Assembly Pipeline**
```mermaid
graph LR
    subgraph "Input"
        Items["TextItems & Tables"]
    end

    subgraph "markdown/mod.rs"
        Coord["split_side_by_side"]
    end

    subgraph "markdown/preprocess.rs"
        Pre["merge_drop_caps"]
    end

    subgraph "markdown/convert.rs"
        Conv["to_markdown_from_lines"]
        Stats["calculate_font_stats"]
    end

    subgraph "markdown/postprocess.rs"
        Post["clean_markdown"]
    end

    Items --> Coord["src/markdown/mod.rs:173-173"]
    Coord --> Pre["src/markdown/preprocess.rs:25-25"]
    Pre --> Stats["src/markdown/analysis.rs:52-52"]
    Stats --> Conv["src/markdown/convert.rs:468-468"]
    Conv --> Post["src/markdown/postprocess.rs:10-10"]
    Post --> Final["Markdown String"]
```
Sources: [src/markdown/mod.rs:173-173](), [src/markdown/preprocess.rs:25-25](), [src/markdown/analysis.rs:52-52](), [src/markdown/convert.rs:468-468](), [src/markdown/postprocess.rs:10-10]()

---

