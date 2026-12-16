<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 7 Chunking System · fetched 2026-11-19 -->

# Chunking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_unstructured/chunking/test_base.py](test_unstructured/chunking/test_base.py)
- [test_unstructured/chunking/test_basic.py](test_unstructured/chunking/test_basic.py)
- [test_unstructured/chunking/test_table_isolation.py](test_unstructured/chunking/test_table_isolation.py)
- [test_unstructured/chunking/test_title.py](test_unstructured/chunking/test_title.py)
- [test_unstructured/common/test_html_table.py](test_unstructured/common/test_html_table.py)
- [unstructured/chunking/__init__.py](unstructured/chunking/__init__.py)
- [unstructured/chunking/base.py](unstructured/chunking/base.py)
- [unstructured/chunking/basic.py](unstructured/chunking/basic.py)
- [unstructured/chunking/dispatch.py](unstructured/chunking/dispatch.py)
- [unstructured/chunking/title.py](unstructured/chunking/title.py)
- [unstructured/common/html_table.py](unstructured/common/html_table.py)

</details>



The Chunking System divides document elements into sized segments suitable for downstream processing, such as LLM embedding and retrieval. The system combines sequential `Element` objects from partitioning into `CompositeElement`, `Table`, or `TableChunk` objects that respect size constraints (character or token counts) and optionally semantic boundaries like titles or page breaks.

## System Architecture

The chunking system operates in four phases:
1.  **Pre-chunking**: Groups elements into `PreChunk` objects respecting size and boundary constraints.
2.  **Combination**: Merges small adjacent pre-chunks (primarily in `by_title`) to reduce fragmentation.
3.  **Chunk formation**: Converts each `PreChunk` into final chunk elements (`CompositeElement` or `Table`).
4.  **Text splitting**: Divides oversized elements by text-splitting with optional overlap.

**Chunking Pipeline: Code Entity Flow**

```mermaid
flowchart TD
    Elements["Element[]"] --> EntryPoints["Entry Points"]
    
    EntryPoints --> chunk_by_title["chunk_by_title()<br/>unstructured/chunking/title.py:23"]
    EntryPoints --> chunk_elements["chunk_elements()<br/>unstructured/chunking/basic.py:24"]
    
    chunk_by_title --> _chunk_by_title["_chunk_by_title()<br/>unstructured/chunking/title.py:119"]
    chunk_elements --> _chunk_elements["_chunk_elements()<br/>unstructured/chunking/basic.py:112"]
    
    _chunk_by_title --> ByTitleOpts["_ByTitleChunkingOptions<br/>boundary_predicates: (is_title, is_on_next_page?)"]
    _chunk_elements --> BasicOpts["_BasicChunkingOptions<br/>boundary_predicates: ()"]
    
    ByTitleOpts --> PreChunkerClass["PreChunker<br/>unstructured/chunking/base.py:243"]
    BasicOpts --> PreChunkerClass
    
    PreChunkerClass --> iter_pre_chunks["PreChunker.iter_pre_chunks()<br/>unstructured/chunking/base.py:246"]
    iter_pre_chunks --> PreChunkBuilderClass["PreChunkBuilder<br/>unstructured/chunking/base.py:318"]
    
    PreChunkBuilderClass --> add_element["add_element()<br/>unstructured/chunking/base.py:350"]
    PreChunkBuilderClass --> will_fit["will_fit()<br/>unstructured/chunking/base.py:371"]
    PreChunkBuilderClass --> flush["flush()<br/>unstructured/chunking/base.py:392"]
    
    flush --> PreChunkObjects["PreChunk[]<br/>unstructured/chunking/base.py:429"]
    
    PreChunkObjects --> PreChunkCombinerClass["PreChunkCombiner<br/>unstructured/chunking/base.py:928"]
    PreChunkCombinerClass --> iter_combined["iter_combined_pre_chunks()<br/>unstructured/chunking/base.py:935"]
    
    iter_combined --> PreChunkCombined["Combined PreChunk[]"]
    
    PreChunkCombined --> PreChunkIterChunks["PreChunk.iter_chunks()<br/>unstructured/chunking/base.py:469"]
    PreChunkIterChunks --> CheckTable{"len(elements)==1<br/>isinstance(Table)?"}
    
    CheckTable -->|"Yes"| TableChunkerClass["_TableChunker<br/>unstructured/chunking/base.py:690"]
    CheckTable -->|"No"| ChunkerClass["_Chunker<br/>unstructured/chunking/base.py:526"]
    
    TableChunkerClass --> TableOut["Table | TableChunk[]"]
    ChunkerClass --> CompOut["CompositeElement[]"]
```

**Entry Points**

| Function | Location | Strategy | Use Case |
| :--- | :--- | :--- | :--- |
| `chunk_by_title()` | [unstructured/chunking/title.py:23-39]() | Semantic boundaries | Documents with section structure (Titles) |
| `chunk_elements()` | [unstructured/chunking/basic.py:24-38]() | Sequential filling | Generic chunking without structural rules |
| `add_chunking_strategy` | [unstructured/chunking/dispatch.py:43-101]() | Decorator | Automated chunking after partitioning |

**Core Classes**

| Class | Location | Responsibility |
| :--- | :--- | :--- |
| `ChunkingOptions` | [unstructured/chunking/base.py:85-147]() | Configuration, validation, and defaults |
| `PreChunker` | [unstructured/chunking/base.py:243-315]() | Orchestrates grouping elements into pre-chunks |
| `PreChunkBuilder` | [unstructured/chunking/base.py:318-422]() | Incremental accumulation of elements for a single pre-chunk |
| `PreChunk` | [unstructured/chunking/base.py:429-519]() | Immutable container for elements destined for one or more chunks |
| `PreChunkCombiner` | [unstructured/chunking/base.py:928-1011]() | Merges adjacent pre-chunks that are under size thresholds |
| `_Chunker` | [unstructured/chunking/base.py:526-688]() | Final conversion of text elements into `CompositeElement` |
| `_TableChunker` | [unstructured/chunking/base.py:690-873]() | Logic for splitting or passing through `Table` elements |
| `_TextSplitter` | [unstructured/chunking/base.py:876-925]() | Splits text on separators when an element exceeds `hard_max` |

Sources:
- [unstructured/chunking/title.py:23-116]()
- [unstructured/chunking/basic.py:24-109]()
- [unstructured/chunking/base.py:85-1011]()
- [unstructured/chunking/dispatch.py:43-143]()

## Core Chunking Process

### 1. Pre-Chunking: Initial Element Grouping

`PreChunker` [unstructured/chunking/base.py:243-315]() iterates through partitioned elements. It uses a `PreChunkBuilder` [unstructured/chunking/base.py:318-422]() to group elements that "belong" together.

**PreChunker.iter_pre_chunks() Algorithm**

```mermaid
flowchart TD
    Elements["Element[]"] --> PreChunkerClass["PreChunker(elements, opts)"]
    PreChunkerClass --> IterMethod["iter_pre_chunks()"]
    IterMethod --> BuilderInit["builder = PreChunkBuilder(opts)"]
    
    BuilderInit --> ForLoop["for element in elements:"]
    ForLoop --> BoundaryCheck{"_is_in_new_semantic_unit()?<br/>unstructured/chunking/base.py:284"}
    
    BoundaryCheck -->|"True"| FlushBuilder["builder.flush()"]
    BoundaryCheck -->|"False"| WillFitCheck{"builder.will_fit(element)?<br/>unstructured/chunking/base.py:371"}
    
    WillFitCheck -->|"False"| FlushBuilder2["builder.flush()"]
    WillFitCheck -->|"True"| AddElement["builder.add_element(element)"]
    
    FlushBuilder --> YieldPreChunk["yield PreChunk"]
    FlushBuilder2 --> YieldPreChunk2["yield PreChunk"]
    
    YieldPreChunk --> AddElement
    YieldPreChunk2 --> AddElement
    
    AddElement --> ForLoop
    
    ForLoop --> EndLoop["end of elements"]
    EndLoop --> FinalFlush["builder.flush()"]
    FinalFlush --> YieldFinal["yield final PreChunk"]
```

**PreChunkBuilder.will_fit() Logic**
Located at [unstructured/chunking/base.py:371-390](), this method determines if an element can be added to the current group:
1.  **Empty Builder**: Always accepts the first element [unstructured/chunking/base.py:373-374]().
2.  **Table Isolation**: If `isolate_table` is enabled, `Table` elements are rejected if the builder is not empty, and non-table elements are rejected if the builder contains a table [unstructured/chunking/base.py:376-381]().
3.  **Soft Max Check**: If the current text length already exceeds `opts.soft_max`, the builder is "full" and rejects the element [unstructured/chunking/base.py:383-384]().
4.  **Hard Max Check**: If adding the element's text (plus separators) would exceed `opts.hard_max`, it is rejected [unstructured/chunking/base.py:388-390]().

**Boundary Predicates**
`ChunkingOptions.boundary_predicates` [unstructured/chunking/base.py:145-152]() returns functions that trigger a flush even if the element would fit:
- `is_title`: Triggers a new chunk when a `Title` element is encountered [unstructured/chunking/base.py:1200-1205]().
- `is_on_next_page()`: Triggers a new chunk when the page number changes, if `multipage_sections` is `False` [unstructured/chunking/base.py:1173-1197]().

Sources:
- [unstructured/chunking/base.py:243-422]()
- [unstructured/chunking/base.py:1173-1205]()
- [test_unstructured/chunking/test_table_isolation.py:35-78]()

### 2. Pre-Chunk Combination

`PreChunkCombiner` [unstructured/chunking/base.py:928-1011]() is used primarily by the `by_title` strategy to mitigate over-chunking caused by frequent titles or small sections.

**PreChunk.can_combine() Logic**
Located at [unstructured/chunking/base.py:447-457](), combination occurs if:
1.  The current pre-chunk's text length is less than `combine_text_under_n_chars`.
2.  The combined length of the current and next pre-chunk does not exceed `hard_max`.
3.  Table isolation rules are respected: a table pre-chunk never combines with a non-table neighbor [unstructured/chunking/base.py:455-457]().

In `chunk_by_title`, `combine_text_under_n_chars` defaults to `max_characters`, meaning chunks are combined whenever they fit [unstructured/chunking/title.py:135-138](). In `chunk_elements` (basic), it defaults to `0`, effectively disabling combination [unstructured/chunking/base.py:108-116]().

Sources:
- [unstructured/chunking/base.py:928-1011]()
- [unstructured/chunking/base.py:447-467]()
- [unstructured/chunking/title.py:102-116]()
- [test_unstructured/chunking/test_table_isolation.py:116-133]()

### 3. Final Chunk Formation

`PreChunk.iter_chunks()` [unstructured/chunking/base.py:469-486]() converts the grouped elements into final chunk objects.

**Dispatch Logic**:
- If the pre-chunk contains exactly one `Table` element (and `isolate_table` is True), it uses `_TableChunker` [unstructured/chunking/base.py:690-873]().
- Otherwise, it uses `_Chunker` [unstructured/chunking/base.py:526-688]() to produce one or more `CompositeElement` objects.

**Metadata Consolidation**:
`_Chunker` consolidates metadata from all elements in the pre-chunk [unstructured/chunking/base.py:569-601]().
- **FIRST**: Uses the value from the first element (e.g., `filename`, `page_number`).
- **LIST_UNIQUE**: Combines unique values (e.g., `languages`).
- **STRING_CONCATENATE**: Joins strings like `text_as_html`.
- **DROP**: Fields like `coordinates` are dropped as they are invalid for combined text [unstructured/chunking/base.py:634-668]().
- **ORIG_ELEMENTS**: If `include_orig_elements` is True, the original elements are stored in the chunk's metadata [unstructured/chunking/base.py:598-601]().

Sources:
- [unstructured/chunking/base.py:469-486]()
- [unstructured/chunking/base.py:526-873]()
- [test_unstructured/chunking/test_basic.py:123-141]()

### 4. Text Splitting with Overlap

When a single element (or a pre-chunk text) exceeds `hard_max`, `_TextSplitter` [unstructured/chunking/base.py:876-925]() divides it.

**Splitting Algorithm**:
1.  It searches for the last occurrence of preferred separators (default: `"\n"`, then `" "`) within the `hard_max` window [unstructured/chunking/base.py:910-918]().
2.  If no separator is found, it performs a hard character split at `hard_max`.
3.  **Overlap**: If `overlap` is specified, the splitter takes a "tail" of the specified length from the end of the first chunk and prefixes it to the next chunk [unstructured/chunking/base.py:923-925]().

Sources:
- [unstructured/chunking/base.py:876-925]()
- [unstructured/chunking/base.py:117-124]()

## Strategies

### Basic Chunking (`chunk_elements`)
Implemented in [unstructured/chunking/basic.py](), this strategy fills chunks sequentially. It does not respect titles or page boundaries as semantic breaks.

### By-Title Chunking (`chunk_by_title`)
Implemented in [unstructured/chunking/title.py](), this strategy starts a new chunk whenever a `Title` element is detected. It is the preferred strategy for structured documents like reports or manuals.

**Key Options for By-Title**:
- `multipage_sections`: If `False`, page breaks force a new chunk [unstructured/chunking/title.py:139-142]().
- `combine_text_under_n_chars`: Mitigates "orphaned" titles by combining them with subsequent text if they are short [unstructured/chunking/title.py:135-138]().

Sources:
- [unstructured/chunking/basic.py:24-109]()
- [unstructured/chunking/title.py:23-167]()

## Table Chunking and Reconstruction

The system provides specialized handling for `Table` elements.

**Table Isolation**:
By default, `isolate_table=True` ensures that `Table` elements are not combined with adjacent `Text` or `Title` elements [unstructured/chunking/base.py:128-133](). This prevents "pollution" of table data with narrative text.

**Table Splitting**:
`_TableChunker` [unstructured/chunking/base.py:690-873]() splits large tables into `TableChunk` elements.
- **Repeat Headers**: If `repeat_table_headers=True`, the header rows of the original table are prepended to every `TableChunk` [unstructured/chunking/base.py:125-127]().
- **HTML Maintenance**: The `text_as_html` metadata is updated for each chunk to contain only the relevant rows plus the repeated headers [unstructured/chunking/base.py:726-735]().

**Reconstruction**:
`reconstruct_table_from_chunks()` [unstructured/chunking/dispatch.py:146-173]() can take a list of elements containing `TableChunk` objects and merge them back into their original `Table` forms based on `table_id` metadata.

Sources:
- [unstructured/chunking/base.py:690-873]()
- [unstructured/chunking/dispatch.py:146-173]()
- [test_unstructured/chunking/test_table_isolation.py:1-198]()
- [unstructured/common/html_table.py:51-147]()

## Configuration and Defaults

The `ChunkingOptions` class [unstructured/chunking/base.py:85-147]() manages all parameters.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `max_characters` | 500 | Hard maximum character length per chunk. |
| `new_after_n_chars` | `max_characters` | Soft maximum. Chunks won't expand beyond this if the next element doesn't fit. |
| `overlap` | 0 | Length of text to overlap between split chunks. |
| `overlap_all` | `False` | If `True`, applies overlap to all chunks, not just those created by splitting. |
| `max_tokens` | `None` | Hard maximum token count (mutually exclusive with `max_characters`). |
| `tokenizer` | `None` | Required if `max_tokens` is used. Supports `tiktoken` models/encodings. |
| `isolate_table` | `True` | Keep tables in their own chunks. |

**Token Counting**:
The `TokenCounter` class [unstructured/chunking/base.py:54-78]() lazily loads `tiktoken` to count tokens for model-specific chunking limits.

Sources:
- [unstructured/chunking/base.py:33-40]()
- [unstructured/chunking/base.py:54-236]()

---

