<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · extra page Paragraph Detection · fetched 2026-11-19 -->

# Paragraph Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/equationdetect.h](src/ccmain/equationdetect.h)
- [src/ccmain/paragraphs.cpp](src/ccmain/paragraphs.cpp)
- [src/ccmain/paragraphs.h](src/ccmain/paragraphs.h)
- [src/ccmain/paragraphs_internal.h](src/ccmain/paragraphs_internal.h)
- [unittest/paragraphs_test.cc](unittest/paragraphs_test.cc)

</details>



## Purpose and Scope
Paragraph detection in Tesseract OCR is responsible for analyzing sequenced text lines within a page block, determining reading order, classifying lines as paragraph starts or continuations, identifying list items, and fitting paragraph indentation models (such as left-aligned, right-aligned, centered, or indented). This stage bridges geometric page layout analysis and structured text output. The core implementation resides in `src/ccmain/paragraphs.cpp` [src/ccmain/paragraphs.cpp:1-17], supported by data structures defined in `src/ccmain/paragraphs.h` [src/ccmain/paragraphs.h:1-105] and internal evaluation helpers in `src/ccmain/paragraphs_internal.h` [src/ccmain/paragraphs_internal.h:1-307].

---

## Core Data Structures

Paragraph detection relies on lightweight abstractions that decouple text-line geometry and content from full Tesseract OCR block representations. This design facilitates testing independent of the recognition engine [unittest/paragraphs_test.cc:1-24].

### `RowInfo`
The `RowInfo` class captures all necessary information about a single text line required by the paragraph detector [src/ccmain/paragraphs.h:38-76].

```cpp
class RowInfo {
public:
  std::string text;
  bool ltr;
  bool has_leaders;
  bool has_drop_cap;
  int pix_ldistance;
  int pix_rdistance;
  float pix_xheight;
  int average_interword_space;
  int num_words;
  TBOX lword_box;
  TBOX rword_box;
  std::string lword_text;
  std::string rword_text;
  bool lword_indicates_list_item;
  bool lword_likely_starts_idea;
  bool lword_likely_ends_idea;
  // ... right word attributes ...
};
```

### `RowScratchRegisters` and `LineHypothesis`
During the detection process, each row is wrapped in a `RowScratchRegisters` instance [src/ccmain/paragraphs_internal.h:95-177] which tracks a collection of `LineHypothesis` objects [src/ccmain/paragraphs_internal.h:73-87]. A `LineHypothesis` combines a `LineType` enum with a pointer to a `ParagraphModel` [src/ccmain/paragraphs_internal.h:73-87].

* **`LineType` Enum**:
  * `LT_START` (`'S'`): First line of a paragraph [src/ccmain/paragraphs_internal.h:49].
  * `LT_BODY` (`'C'`): Continuation line of a paragraph [src/ccmain/paragraphs_internal.h:50].
  * `LT_UNKNOWN` (`'U'`): No strong structural clues [src/ccmain/paragraphs_internal.h:51].
  * `LT_MULTIPLE` (`'M'`): Matches both start and body criteria [src/ccmain/paragraphs_internal.h:52].

* **Special "Crown" Models**:
  Un-indented opening paragraphs in body text are tracked using special weak paragraph models (`kCrownLeft` and `kCrownRight`) to maintain continuity with subsequent indented paragraphs [src/ccmain/paragraphs_internal.h:66-67].

Sources: [src/ccmain/paragraphs.h:38-76](), [src/ccmain/paragraphs_internal.h:48-87](), [src/ccmain/paragraphs_internal.h:95-177]()

---

## Architectural Mapping: Natural Language Concepts to Code Entities

The following diagram maps high-level typographic and textual concepts (natural language space) to the corresponding Tesseract classes and functions (code entity space).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ParagraphStartLine"]
        B["ContinuationLine"]
        C["IndentationAndJustification"]
        D["ListItemBullet"]
    end

    subgraph "CodeEntitySpace"
        E["RowInfo::lword_likely_starts_idea"]
        F["LineType::LT_START"]
        G["RowScratchRegisters"]
        H["ParagraphModel"]
        I["AsciiLikelyListItem"]
        J["LeftWordAttributes"]
    end

    A --> E
    A --> F
    B --> G
    C --> H
    D --> I
    D --> J
```
Sources: [src/ccmain/paragraphs.h:38-76](), [src/ccmain/paragraphs_internal.h:33-87](), [src/ccmain/paragraphs_internal.h:95-177]()

---

## Algorithm Execution and Data Flow

The paragraph detection algorithm operates via public overloads of `DetectParagraphs` [src/ccmain/paragraphs.h:88-100]. The primary entry point accepts a block iterator, extracts row information into `RowInfo` structures, infers line attributes, forms hypotheses, selects the optimal paragraph layout, and commits the resulting `PARA` structures back to the page layout hierarchy.

```mermaid
graph TD
    subgraph "ExecutionFlow"
        S1["MutableIterator block_start"] --> S2["Extract RowInfo vector"]
        S2 --> S3["LeftWordAttributes & RightWordAttributes"]
        S3 --> S4["DetectParagraphs debug_level, row_infos, row_owners, paragraphs, models"]
        S4 --> S5["RowScratchRegisters Initialization"]
        S5 --> S6["Hypothesis Generation & Elimination"]
        S6 --> S7["Commit to ROW and BLOCK structures"]
    end
```
Sources: [src/ccmain/paragraphs.h:88-100](), [src/ccmain/paragraphs.cpp:1-100]()

---

## Key Functions and Methods

### Public API Overloads
* `DetectParagraphs(int debug_level, std::vector<RowInfo> *row_infos, std::vector<PARA *> *row_owners, PARA_LIST *paragraphs, std::vector<ParagraphModel *> *models)`: Core algorithmic engine taking raw row descriptions [src/ccmain/paragraphs.h:88-91].
* `DetectParagraphs(int debug_level, bool after_text_recognition, const MutableIterator *block_start, std::vector<ParagraphModel *> *models)`: Wrapper that extracts line data from a block iterator and persists paragraph assignments [src/ccmain/paragraphs.h:99-100].

### Attribute Helpers
* `LeftWordAttributes(...)`: Evaluates whether the leftmost word indicates a list item, starts an idea (e.g., capitalized or bulleted), or ends an idea [src/ccmain/paragraphs_internal.h:43-46].
* `RightWordAttributes(...)`: Evaluates right-side word attributes for right-to-left or right-aligned text blocks [src/ccmain/paragraphs_internal.h:39-41].
* `AsciiLikelyListItem(const std::string &word)`: Determines if an ASCII token represents a list bullet or numbering sequence [src/ccmain/paragraphs_internal.h:33-35].

Sources: [src/ccmain/paragraphs.h:88-100](), [src/ccmain/paragraphs_internal.h:33-46]()

---

## Testing Infrastructure

Paragraph detection correctness is rigorously verified via dedicated unit tests in `unittest/paragraphs_test.cc` [unittest/paragraphs_test.cc:1-174]. These tests convert monospace ASCII trial text into synthetic `RowInfo` objects using `AsciiToRowInfo` [unittest/paragraphs_test.cc:50-93] and evaluate breakpoint accuracy against ground truth using `EvaluateParagraphDetection` [unittest/paragraphs_test.cc:106-149].

Sources: [unittest/paragraphs_test.cc:1-174]()

---

