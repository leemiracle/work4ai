<!-- source: DeepWiki mcp.deepwiki.com · repo oraios/serena · extra page Text Search and Replacement Utilities · fetched 2026-11-22 -->

# Text Search and Replacement Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-usage/070_security.md](docs/02-usage/070_security.md)
- [scripts/profile_search_text.py](scripts/profile_search_text.py)
- [src/serena/util/file_proxy.py](src/serena/util/file_proxy.py)
- [src/serena/util/file_system.py](src/serena/util/file_system.py)
- [src/serena/util/inspection.py](src/serena/util/inspection.py)
- [src/serena/util/text_utils.py](src/serena/util/text_utils.py)
- [src/solidlsp/language_servers/common.py](src/solidlsp/language_servers/common.py)
- [src/solidlsp/language_servers/devsense_php_language_server.py](src/solidlsp/language_servers/devsense_php_language_server.py)
- [src/solidlsp/ls_utils.py](src/solidlsp/ls_utils.py)
- [test/serena/test_code_editor_atomic_writes.py](test/serena/test_code_editor_atomic_writes.py)
- [test/serena/test_path_confinement.py](test/serena/test_path_confinement.py)
- [test/serena/test_text_utils.py](test/serena/test_text_utils.py)
- [test/serena/util/test_file_system.py](test/serena/util/test_file_system.py)
- [test/solidlsp/php/test_devsense_php_language_server.py](test/solidlsp/php/test_devsense_php_language_server.py)
- [test/solidlsp/test_text_coordinates.py](test/solidlsp/test_text_coordinates.py)
- [test/solidlsp/test_text_utils.py](test/solidlsp/test_text_utils.py)
- [test/solidlsp/util/test_ls_utils.py](test/solidlsp/util/test_ls_utils.py)

</details>



## Purpose and Scope
This page documents the text search, coordinate handling, file proxying, and content replacement utilities underpinning Serena's code search and editing capabilities. These utilities are implemented primarily in `src/serena/util/text_utils.py`, `src/solidlsp/ls_utils.py`, and `src/serena/util/file_proxy.py`. They provide high-performance regex search with context lines, robust LSP-compliant line-and-column coordinate tracking, glob pattern matching with brace expansion, abstract file representations, and multi-file transactional content replacement with diff generation.

Sources: [`src/serena/util/text_utils.py:1-24](), [`src/solidlsp/ls_utils.py:1-33](), [`src/serena/util/file_proxy.py:1-13]()

---

## 1. Text Search Engine (`search_text` & `search_files`)

The text search engine provides pattern matching over strings or source files using regular expressions or glob-like patterns. The core search function `search_text` scans content and returns structured match records containing surrounding context lines.

```mermaid
title "Text Search and Coordinate Resolution Pipeline"
graph TD
    Query["NaturalLanguageSearchQuery"] --> ST["serena.util.text_utils.search_text"]
    ST --> TCP["solidlsp.ls_utils.TextCoordinateProvider"]
    TCP --> TC["solidlsp.ls_utils.TextCoordinates"]
    TC --> MCL["serena.util.text_utils.MatchedConsecutiveLines"]
    MCL --> TL["serena.util.text_utils.TextLine"]
```
Sources: [`src/serena/util/text_utils.py:126-174](), [`src/solidlsp/ls_utils.py:184-196]()

### Core Search Components
- **`search_text`**: Located in `src/serena/util/text_utils.py`, this function accepts a `pattern`, optional `content`, `source_file_path`, context line counts, and a `multiline` flag [src/serena/util/text_utils.py:126-146](). It compiles regular expressions with `re.MULTILINE` and `re.DOTALL` flags when multiline mode is enabled [src/serena/util/text_utils.py:163-164]().
- **`TextLine` and `LineType`**: Matches break down individual lines via `TextLine`, classified using the `LineType` `StrEnum`: `MATCH`, `BEFORE_MATCH` (prefix), and `AFTER_MATCH` (postfix) [src/serena/util/text_utils.py:26-45]().
- **`MatchedConsecutiveLines`**: Groups a match with its surrounding context lines, exposing properties like `start_line`, `end_line`, and `num_matched_lines` [src/serena/util/text_utils.py:65-102]().

Sources: [`src/serena/util/text_utils.py:26-102](), [`src/serena/util/text_utils.py:126-174]()

---

## 2. Coordinate Handling and Text Manipulation (`TextUtils` & `TextStepper`)

Accurate text positioning is critical for language server integration and safe edits. Serena utilizes `TextStepper`, `TextCoordinateProvider`, and `TextUtils` to translate between absolute character indices and 0-based `(line, column)` coordinates.

### Coordinate and Stepper Classes
- **`TextStepper`**: Steps through text line-by-line while tracking 0-based `line`, `col`, and absolute `idx`. It correctly handles LSP-defined newline sequences (`\n`, `\r\n`, and `\r`) [src/solidlsp/ls_utils.py:44-87]().
- **`TextCoordinates`**: A simple dataclass holding `line` and `col` integer fields [src/solidlsp/ls_utils.py:184-196]().
- **`TextCoordinateProvider`**: Precomputes line start offsets over a text buffer so that match offsets can be resolved via binary search rather than linear scans [src/serena/util/text_utils.py:158-160]().

### `TextUtils` Operations
`TextUtils` provides methods for splitting lines (`split_lines`), mapping indices (`get_line_col_from_index`, `get_index_from_line_col`), inserting text (`insert_text_at_position`), and deleting regions (`delete_text_between_positions`), accounting for edge cases such as trailing newlines and carriage-return line-feed (`\r\n`) merging [test/solidlsp/test_text_utils.py:10-138]().

Sources: [`src/solidlsp/ls_utils.py:44-198](), [`test/solidlsp/test_text_utils.py:10-138]()

---

## 3. Pattern Matching and Globbing (`GlobMatcher`)

`GlobMatcher` provides filename and path pattern matching with support for file globbing conventions and brace expansions used when filtering file collections.

Sources: [`src/serena/util/text_utils.py:16-18](), [`src/serena/util/file_proxy.py:82-90]()

---

## 4. File Proxy Abstraction (`FileProxy` and `FileCollection`)

To decouple file operations from direct disk access (enabling external or virtual files, such as those from remote language backends or IDE plugins), Serena uses `FileProxy` and `FileCollection`.

```mermaid
title "File Abstraction and Filtering Architecture"
graph TD
    PF["ProjectFiles"] --> LFP["serena.util.file_proxy.LocalProjectFileProxy"]
    LFP --> FC["serena.util.file_proxy.FileCollection"]
    FC --> GM["serena.util.text_utils.GlobMatcher"]
    GM --> MCR["serena.util.text_utils.MultiFileContentReplacer"]
```
Sources: [`src/serena/util/file_proxy.py:15-105](), [`src/serena/util/text_utils.py:16-18]()

### Classes and Responsibilities
- **`FileProxy` (ABC)**: Abstract base class defining `get_contents()`, `get_relative_path()`, and `is_glob_supported()` [src/serena/util/file_proxy.py:15-29]().
- **`LocalProjectFileProxy`**: Concrete implementation reading local project files using the project's configured encoding [src/serena/util/file_proxy.py:42-57]().
- **`FileCollection`**: Wraps a list of `FileProxy` objects and provides `filter_glob()` to filter files via `GlobMatcher` instances [src/serena/util/file_proxy.py:59-104]().

Sources: [`src/serena/util/file_proxy.py:15-104]()

---

## 5. Content Replacement (`ContentReplacer` & `MultiFileContentReplacer`)

Content replacement utilities handle safe string and regex substitutions across single or multiple files, tracking occurrence identifiers and generating unified diffs.

- **`ContentReplacer`**: Manages search-and-replace transformations on text buffers.
- **`MultiFileContentReplacer`**: Coordinates edits across multiple `FileProxy` targets, assigning unique occurrence IDs to each match site and computing reliable diff previews prior to applying edits atomically via `write_file_atomic`.

Sources: [`src/serena/util/text_utils.py:6-18](), [`src/serena/util/file_system.py:22-61]()

---

