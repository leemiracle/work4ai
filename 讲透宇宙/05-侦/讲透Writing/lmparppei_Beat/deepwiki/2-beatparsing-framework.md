<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 2 BeatParsing Framework · fetched 2026-11-12 -->

# BeatParsing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib](Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib)
- [Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift](Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift)
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Line.m
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m

</details>



The BeatParsing framework is responsible for interpreting Fountain screenplay format text and maintaining a structured representation of the document. It provides continuous, incremental parsing of screenplay content, manages document and export settings, and maintains the hierarchical outline structure. This framework is 100% shared between macOS and iOS platforms and operates independently of the text editing layer.

For information about how parsed content is formatted and displayed in the editor, see [BeatCore Framework](#3). For pagination and page layout, see [BeatPagination2 Framework](#4).

---

## Overview

BeatParsing transforms raw Fountain-formatted text into structured `Line` objects, each classified by type (scene heading, action, dialogue, etc.) and annotated with formatting ranges. The parser operates continuously, tracking changes and updating only affected lines for efficiency. It also handles document metadata persistence through embedded JSON settings blocks in Fountain files.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1-50]()

---

## Architecture

### Framework Components

```mermaid
graph TB
    subgraph "BeatParsing Framework"
        Parser["ContinuousFountainParser<br/>Main parsing engine"]
        Line["Line<br/>Parsed line model"]
        OutlineScene["OutlineScene<br/>Hierarchical structure"]
        DocSettings["BeatDocumentSettings<br/>Embedded metadata"]
        ExportSettings["BeatExportSettings<br/>Export configuration"]
        ParsingRules["ParsingRule<br/>Type classification rules"]
        Macros["BeatMacroParser<br/>Macro resolution"]
    end
    
    subgraph "Input/Output"
        FountainText["Fountain Text<br/>Raw string"]
        TextChanges["Text Changes<br/>NSRange + replacement"]
        SettingsJSON["Settings JSON Block<br/>/* BEAT: {...} */"]
    end
    
    subgraph "Output Data"
        LinesArray["NSMutableArray&lt;Line*&gt;<br/>Ordered line objects"]
        OutlineArray["NSMutableArray&lt;OutlineScene*&gt;<br/>Scene hierarchy"]
        ChangedIndices["NSMutableIndexSet<br/>Modified lines"]
        TitlePage["Title Page Elements"]
        Storybeats["Story Beats<br/>Tagged storylines"]
    end
    
    subgraph "Delegate Interface"
        Delegate["ContinuousFountainParserDelegate<br/>Document controller"]
    end
    
    FountainText --> Parser
    TextChanges --> Parser
    SettingsJSON --> DocSettings
    
    Parser --> Line
    Parser --> ParsingRules
    Parser --> Macros
    
    Line --> LinesArray
    Parser --> OutlineArray
    Parser --> ChangedIndices
    Parser --> TitlePage
    Parser --> Storybeats
    
    OutlineArray --> OutlineScene
    
    Parser -.-> Delegate
    Delegate -.-> DocSettings
    
    ExportSettings --> DocSettings
    
    style Parser fill:#d4edda
    style Line fill:#fff3cd
    style DocSettings fill:#e1f5ff
```

**Diagram: BeatParsing Framework Component Architecture**

The framework centers on `ContinuousFountainParser`, which processes Fountain text into `Line` objects stored in an ordered array. Each line is classified using `ParsingRule` instances. The parser maintains an `OutlineScene` hierarchy for structural navigation and tracks changed line indices for incremental updates. `BeatDocumentSettings` handles metadata serialization, while `BeatExportSettings` configures export operations.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:70-179](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.h:1-50](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:1-100]()

---

## Core Classes

### ContinuousFountainParser

The parser is the framework's central component, managing the transformation of Fountain text into structured data.

| Property | Type | Purpose |
|----------|------|---------|
| `lines` | `NSMutableArray<Line*>*` | Ordered array of all parsed lines |
| `outline` | `NSMutableArray<OutlineScene*>*` | Hierarchical scene/section structure |
| `changedIndices` | `NSMutableIndexSet*` | Line indices requiring reformatting |
| `titlePage` | `NSMutableArray*` | Title page elements as key-value pairs |
| `delegate` | `id<ContinuousFountainParserDelegate>` | Document controller reference |
| `staticParser` | `bool` | `true` for non-continuous (export) parsing |
| `macrosNeedUpdate` | `bool` | Flag indicating macro resolution required |

**Key Methods:**

- `parseText:` - Performs initial bulk parsing of entire document
- `parseChangeInRange:withString:` - Incrementally parses edited text
- `correctParsesInLines:` - Re-parses specified line indices
- `screenplayForSaving` - Returns preprocessed text for file saving
- `updateMacros` - Resolves macro placeholders to values

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:72-179](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:60-183]()

### Line

Each line in the document is represented by a `Line` object containing the text, type, position, and formatting metadata.

| Property | Type | Purpose |
|----------|------|---------|
| `string` | `NSString*` | The line's text content |
| `type` | `LineType` | Enum: heading, action, character, dialogue, etc. |
| `position` | `NSInteger` | Character offset in document |
| `uuid` | `NSUUID*` | Unique identifier for tracking |
| `parser` | `id<LineDelegate>` | Back-reference to parser |
| `boldRanges` | `NSMutableIndexSet*` | Character indices for bold formatting |
| `italicRanges` | `NSMutableIndexSet*` | Character indices for italic formatting |
| `noteRanges` | `NSMutableIndexSet*` | Character indices for notes `[[...]]` |
| `omittedRanges` | `NSMutableIndexSet*` | Character indices for omissions `/*...*/` |
| `sceneNumber` | `NSString*` | Scene number if applicable |
| `color` | `NSString*` | Color tag for outline elements |

**Type Classification:**

The `LineType` enum defines all recognized Fountain elements:

```
empty, section, synopse, heading, action, character, parenthetical, 
dialogue, dualDialogueCharacter, dualDialogueParenthetical, dualDialogue,
transitionLine, lyrics, pageBreak, centered, shot, more, dualDialogueMore,
titlePageTitle, titlePageAuthor, titlePageCredit, titlePageSource, 
titlePageContact, titlePageDraftDate, titlePageUnknown
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:30-120](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.h:1-100]()

### OutlineScene

Represents a scene or section in the document hierarchy, forming a tree structure.

| Property | Type | Purpose |
|----------|------|---------|
| `line` | `Line*` | The heading or section line |
| `sceneNumber` | `NSString*` | Scene number (e.g., "1", "1A") |
| `string` | `NSString*` | Display text (stripped of formatting) |
| `children` | `NSMutableArray<OutlineScene*>*` | Nested sections/scenes |
| `type` | `LineType` | Either `heading` or `section` |
| `color` | `NSString*` | Color tag |
| `storylines` | `NSArray<NSString*>*` | Associated storyline tags |

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/OutlineScene.h:1-50]()

---

## Parsing Process

### Initial Parsing

```mermaid
flowchart TD
    Start["parseText:<br/>NSString input"] --> Split["Split by newline<br/>componentsSeparatedByString"]
    Split --> InitArray["Initialize _lines<br/>NSMutableArray"]
    
    subgraph "Line-by-Line Processing"
        CreateLine["Create Line object<br/>initWithString:position:parser:"] --> ParseType["parseTypeAndFormattingForLine:<br/>atIndex:"]
        ParseType --> RuleBasedParsing["ruleBasedParsingFor:<br/>Apply ParsingRule array"]
        RuleBasedParsing --> CheckDisabled["Check delegate.disabledTypes"]
        CheckDisabled --> ParseNotes["parseNotesFor:at:oldType:"]
        ParseNotes --> ParseInline["parseInlineFormattingFor:<br/>Bold, italic, underline"]
        ParseInline --> AssignColor["Assign color for outline elements"]
        AssignColor --> ParseMarker["markerForLine:<br/>Color/tag markers"]
    end
    
    InitArray --> CreateLine
    ParseMarker --> NextLine{More lines?}
    NextLine -->|Yes| CreateLine
    NextLine -->|No| UpdateOutline["updateOutline<br/>Build scene hierarchy"]
    
    UpdateOutline --> SetIdentifiers["setIdentifiersForOutlineElements:<br/>Restore UUIDs"]
    SetIdentifiers --> UpdateMacros["updateMacros<br/>Resolve macro placeholders"]
    UpdateMacros --> MarkAllChanged["Add all indices to<br/>changedIndices"]
    MarkAllChanged --> End["Complete"]
    
    style ParseType fill:#d4edda
    style RuleBasedParsing fill:#fff3cd
    style UpdateOutline fill:#e1f5ff
```

**Diagram: Initial Document Parsing Flow**

Initial parsing processes the entire document sequentially. Each line is created with its position offset, typed using rule-based classification, analyzed for notes and formatting, and added to the lines array. After all lines are processed, the outline hierarchy is constructed and macros are resolved.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:258-306]()

### Continuous Parsing

```mermaid
flowchart TD
    Change["parseChangeInRange:withString:<br/>User edits text"] --> CheckType{Change type?}
    
    CheckType -->|"length==0<br/>(addition)"| ParseAdd["parseAddition:atPosition:"]
    CheckType -->|"string.length==0<br/>(removal)"| ParseRemoval["parseRemovalAt:"]
    CheckType -->|"Both>0<br/>(replacement)"| ParseBoth["Parse removal<br/>then addition"]
    
    ParseAdd --> FindLine["lineIndexAtPosition:<br/>Binary search in lines array"]
    FindLine --> SplitString["Split added string<br/>by newline character"]
    SplitString --> InsertChars["Update line.string<br/>Insert characters"]
    InsertChars --> CheckLineBreaks{Contains<br/>line breaks?}
    
    CheckLineBreaks -->|Yes| AddLines["addLineWithString:atPosition:<br/>Insert new Line objects"]
    CheckLineBreaks -->|No| AdjustPos1["adjustLinePositionsFrom:<br/>Update subsequent positions"]
    AddLines --> AdjustPos1
    
    ParseRemoval --> FindRange["Find first & last<br/>affected line indices"]
    FindRange --> RemoveLoop["Iterate through<br/>affected lines"]
    RemoveLoop --> CheckCoverage{Range covers<br/>entire line?}
    CheckCoverage -->|Yes| RemoveLine["removeLineAtIndex:<br/>Delete line object"]
    CheckCoverage -->|No| ModifyString["Remove substring<br/>from line.string"]
    RemoveLine --> AdjustPos2["decrementLinePositionsFromIndex:<br/>Shift positions"]
    ModifyString --> AdjustPos2
    
    AdjustPos1 --> CollectIndices["Build changedIndices<br/>NSMutableIndexSet"]
    AdjustPos2 --> CollectIndices
    ParseBoth --> CollectIndices
    
    CollectIndices --> CorrectParses["correctParsesInLines:<br/>Re-classify affected lines"]
    
    CorrectParses --> End["Return to editor<br/>via delegate callbacks"]
    
    style FindLine fill:#d4edda
    style AddLines fill:#fff3cd
    style CorrectParses fill:#e1f5ff
```

**Diagram: Continuous Parsing Flow**

Continuous parsing handles incremental changes. Text additions insert characters into existing lines and create new line objects when line breaks are added. Removals delete characters or entire lines. All operations adjust the position offsets of subsequent lines. Changed line indices are collected and re-classified through `correctParsesInLines:`.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:332-569]()

### Rule-Based Type Classification

```mermaid
flowchart LR
    Line["Line object<br/>string + position"] --> Iterate["Iterate through<br/>parsingRules array"]
    
    Iterate --> Rule1["ParsingRule.validate:<br/>Check conditions"]
    
    subgraph "ParsingRule Conditions"
        Length["Minimum length<br/>minimumLength"]
        PrevEmpty["previousIsEmpty<br/>PreviousIsEmpty option"]
        Prefix["beginsWith<br/>Array of prefixes"]
        Suffix["endsWith<br/>Array of suffixes"]
        Caps["allCapsUntilParentheses<br/>ALL CAPS check"]
        PrevType["previousTypes<br/>NSIndexSet of allowed types"]
    end
    
    Rule1 --> Length
    Length --> PrevEmpty
    PrevEmpty --> Prefix
    Prefix --> Suffix
    Suffix --> Caps
    Caps --> PrevType
    
    PrevType --> Match{All conditions<br/>satisfied?}
    Match -->|Yes| Return["Return resultingType<br/>from rule"]
    Match -->|No| NextRule["Try next rule"]
    
    NextRule --> Rule1
    
    Return --> AssignType["line.type = resultingType"]
    
    style Rule1 fill:#d4edda
    style Match fill:#fff3cd
```

**Diagram: Rule-Based Type Classification Process**

Type classification uses an ordered array of `ParsingRule` objects. Each rule validates a line against multiple conditions: length requirements, preceding line state, prefix/suffix matching, capitalization, and previous line types. The first matching rule determines the line type.

**Rule Examples:**

| Rule | Resulting Type | Conditions |
|------|----------------|------------|
| `beginsWith: [".", "．"]` | `heading` | `PreviousIsEmpty`, excludes `excludedAfterPrefix: ["."]` |
| `beginsWith: ["int", "ext", "i/e"]` | `heading` | `PreviousIsEmpty`, requires `requiredAfterPrefix: [" ", "."]` |
| `beginsWith: ["@"]` | `character` | `PreviousIsEmpty`, `AllCapsUntilParentheses`, `minimumLength: 2` |
| `beginsWith: ["("]`, `previousTypes: [character, dialogue]` | `parenthetical` | `AllowsLeadingWhitespace`, `PreviousIsNotEmpty` |
| `previousTypes: [character, dialogue, parenthetical]` | `dialogue` | `AllowsLeadingWhitespace`, `PreviousIsNotEmpty`, `minimumLength: 0` |

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:139-176](), [Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m:139-263]()

---

## Inline Formatting

Lines contain character-level formatting encoded as index sets.

### Formatting Types

```mermaid
graph LR
    Line["Line.string"] --> Parse["parseInlineFormattingFor:"]
    
    Parse --> Bold["**bold**<br/>boldRanges"]
    Parse --> Italic["*italic*<br/>italicRanges"]
    Parse --> Underline["_underline_<br/>underlinedRanges"]
    Parse --> BoldItalic["***bold italic***<br/>boldItalicRanges"]
    Parse --> Strikeout["~~strikeout~~<br/>strikeoutRanges"]
    Parse --> Notes["[[note]]<br/>noteRanges"]
    Parse --> Omit["/*omit*/<br/>omittedRanges"]
    Parse --> Escape["\\escaped<br/>escapeRanges"]
    
    Bold --> IndexSet["NSMutableIndexSet<br/>Character indices"]
    Italic --> IndexSet
    Underline --> IndexSet
    BoldItalic --> IndexSet
    Strikeout --> IndexSet
    Notes --> IndexSet
    Omit --> IndexSet
    Escape --> IndexSet
    
    style Parse fill:#d4edda
    style IndexSet fill:#fff3cd
```

**Diagram: Inline Formatting Ranges**

Inline formatting is parsed by iterating through the character array and identifying delimiter pairs (e.g., `*...*` for italic). The ranges between delimiters are stored in `NSMutableIndexSet` properties. Escape characters (`\`) prevent formatting interpretation. Notes `[[...]]` and omissions `/*...*/` can span multiple lines.

**Processing:**

1. Convert `line.string` to `unichar` array for efficient iteration
2. Track open/close delimiters and nesting depth
3. Exclude omit asterisks from formatting detection (stored in `excluded` index set)
4. Handle multi-line notes/omits via `noteIn`/`omitIn` and `noteOut`/`omitOut` flags
5. Store resolved ranges in corresponding index set properties

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:879-950](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:915-1000]()

---

## Document Settings

### Settings Persistence

`BeatDocumentSettings` stores document-specific configuration as a JSON block embedded in Fountain files using comment syntax for compatibility.

**Format:**

```
/* If you're seeing this, you can remove the following stuff - BEAT:
{
  "Revision": ["generation1", "generation2"],
  "Revision Level": 0,
  "Scene Numbering Starts From": 1,
  "Tags": {...},
  "Caret Position": 1234,
  "Active Plugins": ["Plugin1", "Plugin2"],
  ...
}
END_BEAT */
```

**Key Settings:**

| Key | Type | Purpose |
|-----|------|---------|
| `DocSettingRevisions` | `NSArray` | Revision generation data |
| `DocSettingRevisionLevel` | `NSInteger` | Current revision color index |
| `DocSettingTags` | `NSDictionary` | Scene/character tags |
| `DocSettingCaretPosition` | `NSInteger` | Saved cursor position |
| `DocSettingActivePlugins` | `NSArray` | Plugins to auto-load |
| `DocSettingHeadingUUIDs` | `NSDictionary` | Scene UUID mappings |
| `DocSettingWindowWidth`/`Height` | `NSNumber` | Window size |
| `DocSettingStylesheet` | `NSString` | Style template name |
| `DocSettingPageSize` | `NSInteger` | Paper size enum |

**Operations:**

```objc
// Setting values
[settings setBool:@"key" as:YES];
[settings setInt:@"key" as:42];
[settings set:@"key" as:@"value"];

// Getting values
bool value = [settings getBool:@"key"];
NSInteger number = [settings getInt:@"key"];
id object = [settings get:@"key"];

// Serialization
NSString *json = [settings getSettingsString];
NSRange range = [settings readSettingsAndReturnRange:fileContent];
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:1-100](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:1-300]()

### Export Settings

`BeatExportSettings` configures operation-specific rendering options.

**Export Operations:**

| Operation | Purpose | Typical Use |
|-----------|---------|-------------|
| `ForPrint` | Final output | PDF generation for printing |
| `ForPreview` | Live preview | Quick Look, preview panel |
| `ForQuickLook` | macOS Quick Look | Finder preview |

**Configuration Options:**

```objc
// Create settings for print operation
BeatExportSettings *settings = [BeatExportSettings operation:ForPrint
                                                     delegate:self];

// Configure visibility
settings.printSceneNumbers = YES;
settings.printNotes = NO;
settings.hidePageNumbers = NO;

// Set paper size
settings.paperSize = BeatA4; // or BeatUSLetter

// Configure revision highlighting
settings.revisionHighlightMode = BeatExportRevisionHighlightColor;
settings.revisions = [NSIndexSet indexSetWithIndexesInRange:NSMakeRange(0, 8)];

// Custom styling
settings.customCSS = @"/* custom styles */";
settings.simpleSceneHeadings = NO;
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:1-124](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:1-178]()

---

## Outline Management

### Outline Structure

```mermaid
graph TB
    subgraph "Outline Hierarchy"
        Parser["ContinuousFountainParser<br/>outline array"] --> Root1["OutlineScene<br/>type: section<br/>depth: 1"]
        Parser --> Root2["OutlineScene<br/>type: heading<br/>sceneNumber: 1"]
        
        Root1 --> Section1Child1["OutlineScene<br/>type: section<br/>depth: 2"]
        Root1 --> Section1Child2["OutlineScene<br/>type: heading<br/>sceneNumber: 1A"]
        
        Section1Child1 --> NestedScene["OutlineScene<br/>type: heading<br/>sceneNumber: 2"]
        
        Root2 --> Scene1Line["Line<br/>type: heading<br/>string: 'INT. HOUSE'"]
        Section1Child2 --> Scene1ALine["Line<br/>type: heading"]
        NestedScene --> Scene2Line["Line<br/>type: heading"]
    end
    
    subgraph "Associated Data"
        Scene1Line --> Synopses["Synopsis lines<br/>Array&lt;Line*&gt;"]
        Scene1Line --> Beats["Story beats<br/>[[beat: PLOT]]"]
        Scene1Line --> Marker["Color marker<br/>@red"]
    end
    
    style Parser fill:#d4edda
    style Root1 fill:#fff3cd
    style Scene1Line fill:#e1f5ff
```

**Diagram: Outline Scene Hierarchy**

The outline is a tree structure where `OutlineScene` objects represent scenes (headings) and sections. Sections can nest arbitrarily deep (indicated by `#` count). Each scene references its `Line` object and can have associated synopsis lines, story beats, and color markers.

**Outline Updates:**

Changes to outline elements trigger updates tracked in `OutlineChanges`:

```objc
@property NSMutableArray* added;      // New scenes/sections
@property NSMutableArray* removed;    // Deleted scenes/sections
@property NSMutableArray* updated;    // Modified scenes/sections
```

The parser calls `addUpdateToOutlineAtLine:didChangeType:` when:
- A line's type changes to/from heading or section
- Notes are added/removed (may contain synopsis)
- Markers are modified
- Macros are updated

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:83-105](), [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Outline.h:1-50]()

---

## Delegate Protocol

The parser communicates with the document controller via `ContinuousFountainParserDelegate`.

**Protocol Methods:**

```objc
@protocol ContinuousFountainParserDelegate <NSObject>

// Required properties
@property (nonatomic, readonly) BeatDocumentSettings *documentSettings;
@property (nonatomic, readonly) Line* characterInputForLine;
@property (nonatomic, readonly) NSRange selectedRange;
@property (nonatomic, readonly) NSIndexSet* disabledTypes;

// Required methods
- (Line*)currentLine;
- (void)reformatLinesAtIndices:(NSMutableIndexSet*)indices;
- (void)applyFormatChanges;
- (void)lineWasRemoved:(Line*)line;

@end
```

**Usage Pattern:**

1. Document controller receives text change notification
2. Controller calls `parseChangeInRange:withString:`
3. Parser updates `lines` array and `changedIndices`
4. Parser calls `[delegate applyFormatChanges]`
5. Controller iterates `changedIndices` and reformats lines

**Thread Safety:**

- Parser access to `lines` is synchronized with `@synchronized`
- Use `safeLines` method to get thread-safe copy
- `selectedRange` should only be accessed on main thread

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:23-41]()

---

## Static vs. Continuous Parsing

The parser supports two modes:

| Mode | Usage | Characteristics |
|------|-------|-----------------|
| **Continuous** | Editor | Incremental updates, maintains `changedIndices`, connected to delegate |
| **Static** | Export/Analysis | One-time parse, no change tracking, no delegate |

**Static Parsing Initialization:**

```objc
// Create static parser with settings
BeatDocumentSettings *settings = [BeatDocumentSettings new];
ContinuousFountainParser *parser = [parser initStaticParsingWithString:text
                                                              settings:settings];

// Access parsed data
for (Line *line in parser.lines) {
    // Process each line
}
```

**Continuous Parsing Initialization:**

```objc
// Create continuous parser with delegate
ContinuousFountainParser *parser = [parser initWithString:text 
                                                 delegate:self];

// Handle edits
[parser parseChangeInRange:editRange withString:replacementText];

// Apply formatting for changed lines
[self.formatter formatLinesAtIndices:parser.changedIndices];
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:102-187]()

---

## Performance Optimizations

### Binary Search for Line Lookup

Finding a line at a given character position uses binary search:

```objc
- (NSUInteger)lineIndexAtPosition:(NSInteger)position {
    // Binary search in lines array
    NSUInteger low = 0;
    NSUInteger high = self.lines.count;
    
    while (low < high) {
        NSUInteger mid = (low + high) / 2;
        Line *line = self.lines[mid];
        
        if (position < line.position) high = mid;
        else if (position >= NSMaxRange(line.range)) low = mid + 1;
        else return mid;
    }
    
    return NSNotFound;
}
```

Time complexity: O(log n) vs. O(n) for linear search.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Lookup.m:1-100]()

### Changed Indices Tracking

Rather than reformatting the entire document on each change, the parser maintains an index set of modified lines:

```objc
@property (nonatomic) NSMutableIndexSet* changedIndices;
```

Only lines in this set are re-attributed and redrawn by the editor.

### Position Adjustment

When lines are added/removed, subsequent line positions must be updated:

```objc
// Efficient single-pass position adjustment
- (void)adjustLinePositionsFrom:(NSInteger)index {
    if (index >= self.lines.count) return;
    
    Line* line = self.lines[index];
    NSInteger delta = NSMaxRange(line.range);
    index++;
    
    for (; index < self.lines.count; index++) {
        Line* l = self.lines[index];
        l.position = delta;
        delta = NSMaxRange(l.range);
    }
}
```

This replaces separate increment/decrement operations with a single forward pass.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:800-832]()

---

## Macro System

Macros allow dynamic content insertion using `{{macro_name}}` syntax.

**Macro Types:**

| Macro | Output | Example |
|-------|--------|---------|
| `{{page}}` | Current page number | `3` |
| `{{scene}}` | Current scene number | `15` |
| `{{date}}` | Current date | `2024-01-15` |
| `{{time}}` | Current time | `14:30` |
| Custom | User-defined values | User-configurable |

**Resolution Process:**

```mermaid
flowchart LR
    Line["Line with macros<br/>{{page}} / {{scene}}"] --> Detect["macroRanges<br/>NSMutableIndexSet"]
    Detect --> Flag["Parser sets<br/>macrosNeedUpdate = true"]
    Flag --> Update["updateMacros called<br/>After parsing complete"]
    
    Update --> Parser["BeatMacroParser.new"]
    Parser --> Iterate["Iterate lines with<br/>macroRanges.count > 0"]
    Iterate --> Resolve["resolveMacrosOn:parser:<br/>Parse each macro"]
    
    Resolve --> Store["Store in<br/>line.resolvedMacros<br/>NSDictionary"]
    Store --> Render["Editor replaces macros<br/>when rendering"]
    
    style Detect fill:#d4edda
    style Resolve fill:#fff3cd
    style Store fill:#e1f5ff
```

**Diagram: Macro Resolution Flow**

Macros are detected during line parsing and their ranges stored. After parsing completes, `updateMacros` resolves each macro through `BeatMacroParser` and stores results in `line.resolvedMacros` dictionary (keyed by range). The editor replaces macros during text rendering.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m:1-54]()

---

## Integration with BeatCore

BeatParsing operates independently but integrates with BeatCore for editor functionality:

```mermaid
flowchart LR
    subgraph "BeatCore"
        TextStorage["NSTextStorage<br/>Attributed text"]
        TextView["BXTextView<br/>User edits"]
        Formatting["BeatEditorFormatting<br/>Apply attributes"]
    end
    
    subgraph "BeatParsing"
        Parser["ContinuousFountainParser"]
        Lines["Line objects"]
        Changed["changedIndices"]
    end
    
    TextView -->|"Text change"| TextStorage
    TextStorage -->|"shouldChangeText:"| Parser
    
    Parser -->|"Parse and classify"| Lines
    Lines -->|"Track modified"| Changed
    
    Parser -->|"applyFormatChanges"| Formatting
    Formatting -->|"Read changedIndices"| Changed
    Formatting -->|"Set attributes"| TextStorage
    
    style Parser fill:#d4edda
    style Formatting fill:#fff3cd
```

**Diagram: BeatCore Integration**

The document controller acts as the bridge, receiving text changes from `NSTextStorage` and forwarding them to the parser. After parsing, the controller reads `changedIndices` and instructs `BeatEditorFormatting` to apply visual attributes based on line types.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:23-41]()

---

