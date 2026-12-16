<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 8 Language Features · fetched 2026-11-12 -->

# Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- language-configuration.json
- src/extension.ts
- syntaxes/fountain.tmLanguage.json

</details>



This document provides an overview of the language intelligence features that BetterFountain provides for Fountain screenplay documents. These features integrate with VS Code's language service architecture to deliver syntax highlighting, smart autocomplete, code folding, document symbols, and editor behavior enhancements.

For detailed implementation specifics:
- Syntax highlighting patterns and TextMate grammar: see [8.1](#8.1)
- Character, scene, and title page autocomplete logic: see [8.2](#8.2)
- Folding ranges and document symbol generation: see [8.3](#8.3)

## Overview

BetterFountain implements VS Code's language feature provider interfaces to enhance the editing experience for Fountain documents. These features fall into four categories:

| Category | Features | VS Code Interface |
|----------|----------|-------------------|
| **Syntax Recognition** | Token coloring, semantic highlighting | TextMate grammar |
| **Code Intelligence** | Autocomplete, suggestions | `CompletionItemProvider` |
| **Navigation** | Folding, symbols, breadcrumbs | `FoldingRangeProvider`, `DocumentSymbolProvider` |
| **Editor Behavior** | Typing assistance, decorations | Custom command registration |

All language features operate on Fountain documents (files with `.fountain` extension and `languageId: "fountain"`).

**Sources:** [src/extension.ts:1-151](), [README.md:21-39]()

## Feature Registration Architecture

The extension registers all language features during the `activate()` function. The following diagram shows the registration flow and the VS Code APIs involved:

```mermaid
graph TD
    Activate["activate(context)"]
    
    subgraph "Language Feature Registration"
        RegFold["languages.registerFoldingRangeProvider()"]
        RegComp["languages.registerCompletionItemProvider()"]
        RegSymb["languages.registerDocumentSymbolProvider()"]
        RegType["commands.registerCommand('type')"]
    end
    
    subgraph "Provider Implementations"
        FoldProv["FountainFoldingRangeProvider"]
        CompProv["FountainCompletionProvider"]
        SymbProv["FountainSymbolProvider"]
        TypeHandler["Typing Handler<br/>(parenthetical helper)"]
    end
    
    subgraph "Language Configuration"
        Grammar["fountain.tmLanguage.json<br/>TextMate Grammar"]
        LangConfig["language-configuration.json<br/>Brackets & Pairs"]
    end
    
    subgraph "VS Code Language Service"
        SyntaxHL["Syntax Highlighting"]
        IntelliSense["IntelliSense"]
        Outline["Outline View"]
        Breadcrumb["Breadcrumb"]
        Folding["Code Folding"]
    end
    
    Activate --> RegFold
    Activate --> RegComp
    Activate --> RegSymb
    Activate --> RegType
    
    RegFold --> FoldProv
    RegComp --> CompProv
    RegSymb --> SymbProv
    RegType --> TypeHandler
    
    Grammar --> SyntaxHL
    LangConfig --> IntelliSense
    
    FoldProv --> Folding
    CompProv --> IntelliSense
    SymbProv --> Outline
    SymbProv --> Breadcrumb
    
    ParsedDocs["parsedDocuments Map"] -.->|"data source"| FoldProv
    ParsedDocs -.->|"data source"| CompProv
    ParsedDocs -.->|"data source"| SymbProv
```

The registration occurs in three locations within `extension.ts`:

1. **Line 110**: Folding provider registration with `{ language: 'fountain' }` selector
2. **Line 113**: Completion provider with trigger characters `'\n'`, `'\r'`, `'-'`, `' '`
3. **Line 116**: Symbol provider for outline and breadcrumb integration
4. **Line 154-195**: Optional typing command handler for parenthetical assistance

**Sources:** [src/extension.ts:108-116](), [src/extension.ts:154-195]()

## Syntax Highlighting

BetterFountain provides comprehensive syntax highlighting through a TextMate grammar definition. The grammar recognizes all Fountain elements and applies appropriate scopes for colorization.

### Recognized Elements

The TextMate grammar defines patterns for:

| Element Type | Pattern | Scope Name | Example |
|-------------|---------|------------|---------|
| **Scene Headings** | `INT.`, `EXT.`, `.SCENE` | `keyword.other.class` | `INT. COFFEE SHOP - DAY` |
| **Characters** | All-caps lines | `entity.name.type` | `SARAH` |
| **Dialogue** | Text under character | `string` | Character's spoken words |
| **Parentheticals** | `(wryly)` pattern | `constant.character.escape` | `(whispering)` |
| **Action** | Regular paragraphs | `meta.paragraph.text` | Scene descriptions |
| **Transitions** | `CUT TO:`, `FADE OUT.` | `constant.numeric` | `FADE OUT.` |
| **Sections** | `# Section`, `## Subsection` | `markup.section.fountain` | `# ACT ONE` |
| **Synopses** | `= Synopsis text` | `comment.block.fountain.synopses` | `= Sarah arrives` |
| **Notes** | `[[ note ]]` | `comment.block` | `[[ TODO: revise ]]` |
| **Comments** | `/* comment */` | `comment.block.fountain` | `/* Draft 2 */` |
| **Centered Text** | `>text<` | `markup.bold` | `>THE END<` |
| **Lyrics** | `~lyric line` | `markup.italic string` | `~Happy birthday` |
| **Page Breaks** | `===` or more | `entity.other.pagebreak.fountain` | `====` |
| **Title Page** | `Key: Value` | `string.other.title-page.fountain` | `Title: My Script` |

### Inline Markup

The grammar also recognizes inline formatting within dialogue and action:

| Markup | Pattern | Scope | Rendering |
|--------|---------|-------|-----------|
| **Bold** | `**text**` or `__text__` | `markup.bold.fountain` | **Bold** |
| **Italic** | `*text*` or `_text_` | `markup.italic.fountain` | *Italic* |
| **Underline** | `_text_` | `markup.underline.fountain` | Underlined |
| **Bold+Italic** | `***text***` | `markup.bolditalic.fountain` | ***Bold Italic*** |

**Sources:** [syntaxes/fountain.tmLanguage.json:1-353](), [README.md:23]()

## Autocomplete System

The `FountainCompletionProvider` provides context-aware autocomplete suggestions for three content types:

```mermaid
graph LR
    subgraph "Trigger Detection"
        NewLine["Newline triggers<br/>(\n or \r)"]
        Hyphen["Hyphen trigger<br/>(-)"]
        Space["Space trigger<br/>( )"]
    end
    
    subgraph "Context Analysis"
        ParsedDoc["parsedDocuments.get(uri)"]
        CharMap["properties.characters<br/>Map<string, number[]>"]
        SceneList["tokens with type='scene_heading'"]
        TitleKeys["properties.titleKeys<br/>string[]"]
    end
    
    subgraph "Completion Types"
        CharComp["Character Completions<br/>from character map"]
        SceneComp["Scene Completions<br/>from previous scenes"]
        TitleComp["Title Page Key Completions<br/>standard keys"]
    end
    
    NewLine --> ParsedDoc
    Hyphen --> ParsedDoc
    Space --> ParsedDoc
    
    ParsedDoc --> CharMap
    ParsedDoc --> SceneList
    ParsedDoc --> TitleKeys
    
    CharMap --> CharComp
    SceneList --> SceneComp
    TitleKeys --> TitleComp
```

### Trigger Characters

The completion provider is registered with four trigger characters [src/extension.ts:113]():

- `'\n'` - Newline (triggers character suggestions)
- `'\r'` - Carriage return (triggers character suggestions)
- `'-'` - Hyphen (triggers scene continuation suggestions)
- `' '` - Space (triggers title page key suggestions)

### Completion Categories

**Character Names**: When the cursor is positioned where a character name would appear (after a blank line in dialogue context), the provider suggests previously used character names from the `properties.characters` map.

**Scene Headings**: When typing a hyphen in a scene heading context, suggests previously used scene descriptions to maintain consistency.

**Title Page Keys**: At the beginning of the document, suggests standard title page keys like `Title`, `Credit`, `Author`, `Draft date`, `Contact`, `Copyright`, `Notes`, `Font`, etc.

The provider accesses the current document's parsed data through the `parsedDocuments` map [src/extension.ts:215-226]() to extract character lists, scene patterns, and existing title page keys.

**Sources:** [src/extension.ts:9](), [src/extension.ts:113](), [README.md:24]()

## Folding and Symbol Providers

Two providers work together to enable navigation and code organization:

### Folding Ranges

The `FountainFoldingRangeProvider` allows collapsing sections of the screenplay:

```mermaid
graph TD
    FoldReq["providesFoldingRanges(document)"]
    ParsedDoc["parsedDocuments.get(uri)"]
    Tokens["output.tokens[]"]
    
    subgraph "Foldable Elements"
        Scenes["Scene Headings<br/>type='scene_heading'"]
        Sections["Sections<br/>type='section'"]
    end
    
    FoldRanges["FoldingRange[]<br/>start, end, kind"]
    
    FoldReq --> ParsedDoc
    ParsedDoc --> Tokens
    Tokens --> Scenes
    Tokens --> Sections
    Scenes --> FoldRanges
    Sections --> FoldRanges
```

**Foldable regions** include:
- **Scenes**: From scene heading to the next scene heading or section
- **Sections**: From section marker (`#`, `##`, etc.) to the next section of equal or higher level

### Document Symbols

The `FountainSymbolProvider` generates the document structure for:
- **Outline view** in the Explorer sidebar
- **Breadcrumb navigation** at the top of the editor
- **Go to Symbol** functionality (`Ctrl+Shift+O`)

Symbol hierarchy:

```
DocumentSymbol (root)
├── Section (e.g., "# ACT ONE")
│   ├── Scene (e.g., "INT. HOUSE - DAY")
│   │   ├── Character (if tracked)
│   │   └── ...
│   └── Scene
└── Section
    └── ...
```

Each symbol includes:
- **Name**: The text content
- **Kind**: `SymbolKind.Struct` for sections, `SymbolKind.Method` for scenes
- **Range**: Full line range in the document
- **Selection Range**: The specific identifier portion

**Sources:** [src/extension.ts:8](), [src/extension.ts:10](), [src/extension.ts:110](), [src/extension.ts:116](), [README.md:28-30]()

## Editor Behavior Enhancements

Beyond standard language features, BetterFountain enhances editor behavior through custom implementations:

### Parenthetical Newline Helper

When enabled via configuration (`fountain.general.parentheticalNewLineHelper`), this feature intercepts the `type` command to modify newline behavior:

```mermaid
graph TD
    TypeCmd["'type' command<br/>args.text = '\n'"]
    CheckPos["Check cursor position"]
    LineText["Get current line text"]
    
    subgraph "Pattern Matching"
        ParenMatch["Match: ^\s*\(.*\)$"]
        CharMatch["Match: character name pattern"]
    end
    
    Decision{"Cursor at<br/>end of line?"}
    MovePos["Move cursor to line end"]
    DefaultType["Execute 'default:type'"]
    
    TypeCmd --> CheckPos
    CheckPos --> LineText
    LineText --> ParenMatch
    LineText --> CharMatch
    ParenMatch --> Decision
    CharMatch --> Decision
    Decision -->|"Yes"| MovePos
    Decision -->|"No"| DefaultType
    MovePos --> DefaultType
```

**Behavior**: When pressing Enter at the end of a parenthetical line like `(whispering)`, the cursor automatically moves to the end of the line before inserting the newline. This allows immediate dialogue entry without manual cursor repositioning.

**Implementation**: The `registerTyping()` function [src/extension.ts:154-195]() registers a custom handler for the `'type'` command, checking if:
1. The typed character is a newline (`\n`)
2. The cursor is near the end of a line
3. The line matches a parenthetical or character name pattern

If conditions match, it adjusts the cursor position before executing the default typing behavior.

**Conflict handling**: Since only one extension can register the `'type'` command, the implementation includes try-catch error handling [src/extension.ts:179-194]() to notify users of conflicts and provide resolution options.

### Decorations

The extension displays visual decorations in the editor through:
- `showDecorations(uri)` [src/extension.ts:11]() - Applied after parsing
- `clearDecorations()` [src/extension.ts:11]() - Removed before parsing

Decorations track document state and provide visual feedback for screenplay elements, though specific decoration types are managed by the decoration provider system (see [7.1](#7.1) for outline-related decorations).

**Sources:** [src/extension.ts:154-195](), [src/extension.ts:205-213](), [src/extension.ts:11](), [README.md:36-37]()

## Language Configuration

The `language-configuration.json` file defines basic language behaviors:

### Auto-Closing Pairs

Automatically inserts closing characters when opening characters are typed:

| Opening | Closing | Context |
|---------|---------|---------|
| `/*` | `*/` | Comments |
| `(` | `)` | Parentheticals |
| `*` | `*` | Bold/Italic |
| `_` | `_` | Underline/Italic |
| `[` | `]` | Notes |

### Surrounding Pairs

Characters that can surround selected text:

- `*` (Bold/Italic formatting)
- `_` (Underline/Italic formatting)  
- `(`, `)` (Parentheticals)
- `"`, `'` (Quotation marks)
- `[`, `]` (Notes)

### Comment Tokens

Defines block comment syntax:
- Start: `/*`
- End: `*/`

These configurations enable VS Code's built-in "Toggle Comment" command and auto-completion features.

**Sources:** [language-configuration.json:1-28]()

## Integration with Document Processing

All language features depend on the central `parsedDocuments` map [src/extension.ts:215]() which stores the output of the afterwriting-parser for each open Fountain document. The parsing pipeline ensures features always work with current data:

```mermaid
sequenceDiagram
    participant Doc as "Fountain Document"
    participant Parser as "afterwriting-parser"
    participant Map as "parsedDocuments Map"
    participant Features as "Language Features"
    
    Doc->>Parser: Document text changed
    Parser->>Parser: parse(text, config)
    Parser->>Map: set(uri, parseoutput)
    Map->>Features: provideFoldingRanges(doc)
    Map->>Features: provideCompletionItems(doc)
    Map->>Features: provideDocumentSymbols(doc)
    Features-->>Doc: Update UI (folding, autocomplete, outline)
```

Key integration points:

1. **Parse trigger**: `onDidChangeTextDocument` event [src/extension.ts:197-203]()
2. **Data access**: `activeParsedDocument()` function [src/extension.ts:218-226]()
3. **State management**: Cleanup via `onDidCloseTextDocument` [src/extension.ts:345-347]()

This architecture ensures all language features operate on consistent, up-to-date parse results.

**Sources:** [src/extension.ts:215-226](), [src/extension.ts:246-314](), [src/extension.ts:197-203](), [src/extension.ts:345-347]()

---

