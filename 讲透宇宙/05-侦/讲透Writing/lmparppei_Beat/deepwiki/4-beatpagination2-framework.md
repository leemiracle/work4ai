<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 4 BeatPagination2 Framework · fetched 2026-11-12 -->

# BeatPagination2 Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m

</details>



The BeatPagination2 framework transforms a linear screenplay (represented as `Line` objects from BeatParsing) into paginated content suitable for preview, print, and PDF export. It handles complex screenplay formatting conventions including dialogue block continuations, dual dialogue splitting, and action paragraph breaking. The framework supports both static pagination (for export) and live pagination (for real-time editor preview with caching optimization).

For information about how parsed content is created from text, see [BeatParsing Framework](#2). For rendering paginated blocks as attributed strings or PDFs, see [BeatCore Framework](#3).

---

## Architecture Overview

The framework consists of five primary classes organized in a hierarchical structure:

```mermaid
graph TB
    BeatPaginationManager["BeatPaginationManager<br/>(Swift)"]
    BeatPagination["BeatPagination<br/>(Objc)"]
    BeatPaginationPage["BeatPaginationPage<br/>(Objc)"]
    BeatPaginationBlock["BeatPaginationBlock<br/>(Objc)"]
    BeatPaginationBlockGroup["BeatPaginationBlockGroup<br/>(Objc)"]
    BeatPageBreak["BeatPageBreak<br/>(Objc)"]
    
    BeatPaginationManager -->|"creates & manages"| BeatPagination
    BeatPagination -->|"creates"| BeatPaginationPage
    BeatPaginationPage -->|"contains"| BeatPaginationBlock
    BeatPagination -->|"groups blocks"| BeatPaginationBlockGroup
    BeatPaginationBlockGroup -->|"contains"| BeatPaginationBlock
    BeatPaginationPage -->|"has"| BeatPageBreak
    
    BeatPagination -->|"passes to delegate"| BeatPaginationManager
    
    Line["Line objects<br/>(from BeatParsing)"]
    BeatExportSettings["BeatExportSettings<br/>(paper size, styles)"]
    BeatStylesheet["BeatStylesheet<br/>(formatting rules)"]
    
    Line -->|"input"| BeatPagination
    BeatExportSettings -->|"configures"| BeatPagination
    BeatStylesheet -->|"defines layout"| BeatPagination
    
    style BeatPaginationManager fill:#f9f9f9
    style BeatPagination fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:1-448](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:1-992](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:1-149]()

### Core Classes

| Class | Responsibility | Key Properties |
|-------|---------------|----------------|
| `BeatPaginationManager` | Coordinates pagination operations, manages queue, provides public API | `finishedPagination`, `operationQueue`, `livePagination` |
| `BeatPagination` | Executes pagination algorithm, transforms lines into pages | `pages`, `lines`, `cachedPages`, `settings` |
| `BeatPaginationPage` | Represents a single page with blocks and metadata | `blocks`, `pageBreak`, `maxHeight`, `remainingSpace` |
| `BeatPaginationBlock` | Represents a content unit (paragraph, dialogue block) | `lines`, `height`, `dualDialogueContainer` |
| `BeatPaginationBlockGroup` | Temporary container for related blocks during pagination | `blocks`, `height` |
| `BeatPageBreak` | Contains page break position and reason for debugging | `element`, `index`, `reason` |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:76-447](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:99-146](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h:41-76](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:25-276]()

### Protocol-Based Architecture

The framework uses protocols to decouple dependencies and enable testability:

```mermaid
graph LR
    BeatPaginationDelegate["BeatPaginationDelegate<br/>protocol"]
    BeatPageDelegate["BeatPageDelegate<br/>protocol"]
    
    BeatPagination -->|"calls back"| BeatPaginationDelegate
    BeatPaginationBlock -->|"requests data from"| BeatPageDelegate
    BeatPaginationPage -->|"requests data from"| BeatPageDelegate
    
    BeatPaginationManager -.->|"implements"| BeatPaginationDelegate
    BeatPagination -.->|"implements"| BeatPageDelegate
    
    BeatPaginationDelegate -->|"provides"| BeatExportSettings
    BeatPaginationDelegate -->|"provides"| BeatRenderer
    
    BeatPageDelegate -->|"provides"| BeatStylesheet
    BeatPageDelegate -->|"provides"| BeatFontSet
    BeatPageDelegate -->|"creates"| MoreContd["MORE/CONT'D lines"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:51-97]()

---

## Pagination Process

The pagination engine follows a sequential algorithm that consumes lines from a queue and distributes them across pages:

```mermaid
flowchart TD
    Start["paginate()"]
    Start --> CheckCache{"livePagination &&<br/>cachedPages?"}
    
    CheckCache -->|"Yes"| FindSafe["findSafePageAndLineForPosition()"]
    FindSafe --> ReusePage["Reuse pages before<br/>safe point"]
    ReusePage --> SetStart["Set startIndex to<br/>safe line"]
    
    CheckCache -->|"No"| SetStart
    SetStart --> InitQueue["Initialize lineQueue<br/>from startIndex"]
    
    InitQueue --> LoopStart{"lineQueue.count > 0?"}
    
    LoopStart -->|"Yes"| GetLine["Get first line<br/>from queue"]
    GetLine --> CheckOmitted{"Omitted, empty,<br/>or invisible?"}
    CheckOmitted -->|"Yes"| RemoveLine["Remove from queue"]
    RemoveLine --> LoopStart
    
    CheckOmitted -->|"No"| CheckPageBreak{"type == pageBreak?"}
    CheckPageBreak -->|"Yes"| AddPage["addPage() with<br/>forced break"]
    AddPage --> LoopStart
    
    CheckPageBreak -->|"No"| CreateBlocks["blocksForLineAt(0)"]
    CreateBlocks --> AddBlocks["addBlocks()"]
    AddBlocks --> TryCached{"Can reuse<br/>cached pages?"}
    
    TryCached -->|"Yes"| UseCached["useCachedPaginationFrom()"]
    UseCached --> Finish
    
    TryCached -->|"No"| LoopStart
    
    LoopStart -->|"No"| Finish["paginationFinished()"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:299-446]()

### Line to Block Conversion

Lines are grouped into blocks based on their type and relationship to adjacent lines:

```mermaid
flowchart TD
    Start["blocksForLineAt(idx)"]
    Start --> GetLine["line = lineQueue[idx]"]
    
    GetLine --> CheckChar{"line.isAnyCharacter?"}
    CheckChar -->|"Yes"| DialogueBlock["dialogueBlockForLineAt(idx)"]
    DialogueBlock --> Return["Return array<br/>with dialogue block"]
    
    CheckChar -->|"No"| CheckType{"line.type"}
    
    CheckType -->|"heading, shot,<br/>section"| SwallowNext["Get following blocks<br/>recursively"]
    SwallowNext --> Combine["Combine current line<br/>with following blocks"]
    Combine --> Return
    
    CheckType -->|"lyrics,<br/>centered"| BuildPara["Build paragraph<br/>until type changes"]
    BuildPara --> Return
    
    CheckType -->|"action,<br/>other"| SingleBlock["Create single-line block"]
    SingleBlock --> Return
    
    Return --> Done["Return blocks array"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:539-611]()

### Dialogue Block Assembly

Dialogue blocks require special handling to capture character cues, dialogue lines, and parentheticals:

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:614-635]()

---

## Block System

### Block Types and Characteristics

Blocks encapsulate content that must be treated as a unit during pagination. The framework recognizes several block patterns:

| Block Type | Composition | Splitting Behavior |
|------------|-------------|-------------------|
| **Action Paragraph** | Multiple action lines | Split at line boundaries or mid-line by sentence |
| **Dialogue Block** | Character + (Parenthetical) + Dialogue lines | Split between dialogue lines, requires MORE/CONT'D |
| **Dual Dialogue** | Two dialogue blocks side-by-side | Split each column independently |
| **Heading Group** | Heading + following block(s) | Keep heading with at least part of next block |
| **Shot Group** | Shot + following block(s) | Keep shot with at least part of next block |
| **Section** | Section heading + following content | Keep section with at least part of content |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:44-59](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:426-585]()

### Block Height Calculation

Block height is computed by measuring each line using `NSLayoutManager`:

```mermaid
flowchart LR
    Block["BeatPaginationBlock"]
    Block --> CheckCached{"lineHeights[uuid]<br/>cached?"}
    
    CheckCached -->|"Yes"| ReturnCached["Return cached value"]
    
    CheckCached -->|"No"| GetStyle["Get RenderStyle<br/>for line"]
    GetStyle --> CreatePara["Create NSParagraphStyle<br/>with indent, line height"]
    CreatePara --> CreateAttr["Create NSAttributedString<br/>with font, paragraph style"]
    CreateAttr --> Measure["Calculate height with<br/>containerWidth"]
    Measure --> AddMargin["Add top margin<br/>(if applicable)"]
    AddMargin --> Cache["Cache in<br/>lineHeights[uuid]"]
    Cache --> Return["Return height"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:96-178]()

The height calculation accounts for:
- Font family and size from `BeatFontSet`
- Paragraph indentation and line height from `BeatStylesheet`
- Container width based on paper size and element type
- Top margin for first element in block (unless overridden by `forcedMargin`)

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:128-177]()

### Dual Dialogue Blocks

Dual dialogue presents two dialogue blocks in parallel columns. The container block delegates height calculation to its left and right column sub-blocks:

```mermaid
graph TB
    Container["BeatPaginationBlock<br/>(dualDialogueContainer=true)"]
    
    Container --> Left["leftColumnBlock<br/>(dualDialogueElement=true)"]
    Container --> Right["rightColumnBlock<br/>(dualDialogueElement=true)"]
    
    Left --> LeftLines["Character<br/>Parenthetical<br/>Dialogue"]
    Right --> RightLines["Dual Character<br/>Dual Parenthetical<br/>Dual Dialogue"]
    
    Left --> LeftHeight["Calculate height"]
    Right --> RightHeight["Calculate height"]
    
    LeftHeight --> Max["max(leftHeight, rightHeight)"]
    RightHeight --> Max
    
    Max --> ContainerHeight["Container height"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:67-93](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:243-276]()

---

## Block Breaking Logic

When blocks don't fit on the current page, the framework applies type-specific splitting rules:

### Breaking Decision Tree

```mermaid
flowchart TD
    Start["Block doesn't fit<br/>in remainingSpace"]
    
    Start --> FindIndex["pageBreakIndexWithRemainingSpace()"]
    FindIndex --> CheckIndex{"pageBreakIndex<br/>found?"}
    
    CheckIndex -->|"No"| RollOver["Roll entire block<br/>to next page"]
    
    CheckIndex -->|"Yes"| CheckType{"Block type?"}
    
    CheckType -->|"Action, synopse,<br/>centered, lyrics"| SplitPara["splitParagraphWithRemainingSpace()"]
    
    CheckType -->|"Dialogue"| SplitDialogue["splitDialogueAt()"]
    
    CheckType -->|"Dual dialogue"| SplitDual["splitDualDialogueWithRemainingSpace()"]
    
    CheckType -->|"Other"| SplitAtIndex["Split at safe index"]
    
    SplitPara --> CreateBreak["Create BeatPageBreak<br/>with split position"]
    SplitDialogue --> CreateBreak
    SplitDual --> CreateBreak
    SplitAtIndex --> CreateBreak
    
    CreateBreak --> Return["Return [onThisPage,<br/>onNextPage,<br/>pageBreak]"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:337-378]()

### Paragraph Splitting

Action paragraphs can be split mid-paragraph based on the `BeatParagraphPaginationMode` setting:

| Mode | Behavior |
|------|----------|
| `BeatParagraphPaginationModeDefault` | Split freely at line boundaries |
| `BeatParagraphPaginationModeAvoid` | Keep paragraphs together unless larger than page |
| `BeatParagraphPaginationModeUnderFourLines` | Avoid splitting paragraphs with fewer than 4 lines |

The splitting algorithm uses `NSLayoutManager` to enumerate line fragments and determine the split position:

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:380-489](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:384-428]()

### Dialogue Block Splitting

Dialogue blocks follow strict screenplay conventions:

1. **Find split position**: Iterate through dialogue lines, calculating cumulative height
2. **Identify safe indices**: Parentheticals after character cue, dialogue lines
3. **Handle edge cases**:
   - Character cue longer than page → split character cue
   - Parenthetical longer than page → split parenthetical
   - Single dialogue line → split by sentence
4. **Add continuation markers**:
   - Append `(MORE)` to character cue on current page
   - Prepend `CHARACTER (CONT'D)` to next page

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:542-711]()

Example split result:
```
Page 1:
  EMMA
  I need to tell you something.
  (MORE)

Page 2:
  EMMA (CONT'D)
  Something important.
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:916-942]()

### Dual Dialogue Splitting

Dual dialogue splits each column independently, then determines the overall page break:

```mermaid
flowchart TD
    Start["splitDualDialogueWithRemainingSpace()"]
    
    Start --> GetColumns["leftBlock = left dialogue<br/>rightBlock = right dialogue"]
    
    GetColumns --> CheckLeft{"leftBlock.height ><br/>remainingSpace?"}
    CheckLeft -->|"Greater"| BreakLeft["Break left block"]
    CheckLeft -->|"Fits"| KeepLeft["Keep left on page"]
    
    BreakLeft --> LeftResult["leftResult = [onPage, onNext, break]"]
    KeepLeft --> LeftResult
    
    LeftResult --> CheckRight{"rightBlock.height ><br/>remainingSpace?"}
    CheckRight -->|"Greater"| BreakRight["Break right block"]
    CheckRight -->|"Fits"| KeepRight["Keep right on page"]
    
    BreakRight --> RightResult["rightResult = [onPage, onNext, break]"]
    KeepRight --> RightResult
    
    RightResult --> Combine["Combine results<br/>from both columns"]
    Combine --> Return["Return combined split"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:491-540]()

---

## Live Pagination and Caching

Live pagination optimizes performance during editing by reusing unchanged pages from previous operations:

### Caching Strategy

```mermaid
flowchart TD
    Start["Text changed at<br/>position X"]
    
    Start --> FindSafe["findSafePageAndLineForPosition(X)"]
    FindSafe --> SafeDesc["Returns [pageIndex, lineIndex]<br/>1 page before change"]
    
    SafeDesc --> Reuse["Reuse pages 0...pageIndex"]
    Reuse --> Clear["Clear current page<br/>until safe line"]
    Clear --> Paginate["Paginate from<br/>safe line forward"]
    
    Paginate --> CheckMatch{"Pages stabilized<br/>after change?"}
    
    CheckMatch -->|"Yes"| MatchUUID["Compare line UUIDs<br/>with cached pages"]
    MatchUUID --> Found{"Match found?"}
    
    Found -->|"Yes"| UseCached["useCachedPaginationFrom()<br/>reuse remaining pages"]
    Found -->|"No"| Continue["Continue paginating"]
    
    CheckMatch -->|"No"| Continue
    Continue --> CheckMatch
    
    UseCached --> Done["Pagination complete"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:304-356](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:739-765]()

### Finding Safe Pagination Points

A "safe" line is one that can serve as a starting point for pagination without affecting previous pages:

- Not mid-dialogue (must start at character cue)
- Not immediately after heading or shot (which "swallow" the next block)
- Not marked `unsafeForPageBreak` (e.g., `(MORE)`, `(CONT'D)` markers)

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:149-184]()

### UUID-Based Line Matching

The framework uses line UUIDs to match paginated lines with editor lines:

```mermaid
graph LR
    Parser["ContinuousFountainParser"]
    Parser --> UUIDMap["uuidsToLines<br/>NSMapTable<NSUUID*, Line*>"]
    
    UUIDMap --> Editor["Editor lines<br/>(mutable, current)"]
    
    PaginatedLine["Paginated line<br/>(snapshot, immutable)"]
    PaginatedLine --> UUID["line.uuid"]
    UUID --> Lookup["uuidsToLines[uuid]"]
    Lookup --> ActualLine["Actual editor line<br/>(current position)"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:767-783](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:329-365]()

This indirection is critical because:
- Paginated lines are snapshots with old positions
- Editor lines have current positions as text changes
- UUID lookup provides the current position for any paginated line

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:352-363]()

---

## Pagination Manager

`BeatPaginationManager` provides the primary public interface to the framework:

### Operation Queue

The manager serializes pagination operations to prevent race conditions:

```mermaid
sequenceDiagram
    participant Client
    participant Manager as BeatPaginationManager
    participant Queue as operationQueue
    participant Op1 as BeatPagination (op1)
    participant Op2 as BeatPagination (op2)
    
    Client->>Manager: newPagination()
    Manager->>Queue: Append op1
    Manager->>Op1: paginate()
    
    Client->>Manager: newPagination() (text changed again)
    Manager->>Queue: Append op2
    Manager->>Op1: canceled = true
    Note over Op1: Exits early
    
    Op1->>Manager: paginationFinished() (unsuccessful)
    Manager->>Queue: Remove op1
    Manager->>Op2: paginate()
    Op2->>Manager: paginationFinished() (success)
    Manager->>Queue: Remove op2
    Manager->>Client: delegate.paginationDidFinish()
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:143-180](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:238-261]()

### Public API

Key methods exposed to clients:

| Method | Purpose | Returns |
|--------|---------|---------|
| `newPagination(screenplay:settings:forEditor:changedRange:)` | Start pagination operation | `void` |
| `pages` | Get paginated pages | `[BeatPaginationPage]` |
| `numberOfPages` | Get page count | `Int` |
| `pageNumberAt(_:)` | Get page number at location | `Int` |
| `heightForScene(_:)` | Get relative scene height | `CGFloat` (0...1) |
| `heightForRange(_:_:)` | Get relative range height | `CGFloat` (0...1) |
| `lengthInEights` | Get document length in eights | `[Int, Int]` |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:18-68]()

---

## Height and Page Number Queries

The framework provides methods to query properties of the paginated screenplay:

### Scene Height Calculation

Scene height is computed by accumulating block heights within the scene's range:

```mermaid
flowchart TD
    Start["heightForRange(range)"]
    Start --> FindPage["findPageIndexInRange(range)"]
    FindPage --> FindBlock["Find starting block<br/>in page"]
    
    FindBlock --> Init["height = 0<br/>hasBegunNewPage = false"]
    Init --> Iterate["Iterate blocks"]
    
    Iterate --> CheckRange{"block in range?"}
    CheckRange -->|"Yes"| CheckPageBreak{"Page break<br/>since last block?"}
    
    CheckPageBreak -->|"Yes"| AddRemaining["height += previousRemainingSpace"]
    CheckPageBreak -->|"No"| AddHeight["height += block.height"]
    
    AddRemaining --> AddHeight
    AddHeight --> CheckLast{"Last block<br/>on page?"}
    
    CheckLast -->|"Yes"| NoteRemaining["Mark remaining space<br/>for potential addition"]
    CheckLast -->|"No"| Iterate
    
    NoteRemaining --> Iterate
    
    CheckRange -->|"No"| Return["Return height"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:816-887]()

### Page Number Modes

The framework supports multiple page numbering conventions:

| Mode | Description | Starts Numbering |
|------|-------------|------------------|
| `BeatPageNumberingModeDefault` | Number all pages | Page 1 |
| `BeatPageNumberingModeFirstScene` | Start numbering at first scene heading | First page with heading |
| `BeatPageNumberingModeFirstPageBreak` | Start after first forced page break | Page after first page break |
| `BeatPageNumberingModeForcedOnly` | Only number pages with forced page numbers | Pages with `page: X` syntax |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:37-42](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:152-168]()

---

## Integration Points

### Input: BeatParsing Framework

The pagination framework receives screenplay content as `Line` objects:

- Each `Line` has type, string content, position, and UUID
- Lines may be wrapped in `BeatScreenplay` container
- `BeatDocumentSettings` and `BeatExportSettings` configure pagination behavior

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:100-142]()

### Output: BeatRenderer

Pages can be rendered to `NSAttributedString` via `BeatRenderer` protocol:

```mermaid
graph LR
    Page["BeatPaginationPage"]
    Page --> GetAttr["attributedString property"]
    GetAttr --> CheckRenderer{"renderer != nil?"}
    
    CheckRenderer -->|"Yes"| RenderHeader["renderer.pageNumberBlockForPage()"]
    RenderHeader --> RenderBlocks["For each block:<br/>renderer.renderBlock()"]
    RenderBlocks --> Combine["Combine into<br/>NSAttributedString"]
    
    CheckRenderer -->|"No"| Empty["Return empty string"]
    
    Combine --> Cache["Cache in<br/>_renderedString"]
    Cache --> Return["Return result"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:70-106]()

### Editor Integration

For live pagination in the editor, the framework provides page breaks suitable for display:

```mermaid
graph TB
    Pagination["BeatPagination"]
    Pagination --> GetBreaks["editorPageBreaks()"]
    
    GetBreaks --> Iterate["For each page:"]
    Iterate --> Extract["pageBreak.element<br/>pageBreak.index"]
    Extract --> Position["Calculate position<br/>in editor text"]
    Position --> Create["Create dictionary entry:<br/>Line: [pageNumber, localIndex]"]
    
    Create --> Dict["Return<br/>NSValue: NSArray"]
    
    Dict --> LayoutMgr["BeatLayoutManager"]
    LayoutMgr --> Display["Display page break<br/>markers in editor"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:217-249]()

The `NSValue` key uses non-retained object references to avoid retain cycles between the layout manager and line objects.

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:243-245]()

---

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Full pagination | O(n) | Where n = number of lines |
| Live pagination (best case) | O(k) | Where k = lines after safe point |
| Live pagination (worst case) | O(n) | When change invalidates all pages |
| Height calculation per line | O(1) | With caching, O(m) without (m = line length) |
| Page lookup by position | O(p) | Where p = number of pages (typically < 200) |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:358-446](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:96-104]()

### Timeout Protection

Pagination operations include timeout protection to prevent infinite loops:

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:469-475]()

If pagination takes longer than 5 seconds, the operation is canceled with `timedOut = true` and `canceled = true`.

---

## Common Usage Patterns

### Static Pagination for Export

```
// Create manager
BeatPaginationManager *manager = [[BeatPaginationManager alloc] 
    initWithSettings:exportSettings 
    delegate:nil 
    renderer:renderer 
    livePagination:NO];

// Paginate screenplay
[manager newPaginationWithScreenplay:screenplay];

// Access results
NSArray<BeatPaginationPage*> *pages = manager.pages;
NSInteger pageCount = manager.numberOfPages;
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:109-125]()

### Live Pagination for Editor

```
// Create manager with live pagination enabled
BeatPaginationManager *manager = [[BeatPaginationManager alloc]
    initWithDelegate:editorDelegate
    renderer:nil
    livePagination:YES];

// Update on text change
[manager newPaginationWithScreenplay:screenplay
    settings:settings
    forEditor:YES
    changedRange:editedRange];

// Query page numbers
NSInteger pageNum = [manager pageNumberAt:caretPosition];
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:105-107](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:192-197]()

---

**Sources:** All files listed above in their respective sections.

---

