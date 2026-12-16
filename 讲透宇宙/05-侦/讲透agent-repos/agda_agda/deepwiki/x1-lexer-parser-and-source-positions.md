<!-- source: DeepWiki mcp.deepwiki.com · repo agda/agda · extra page Lexer, Parser, and Source Positions · fetched 2026-11-19 -->

# Lexer, Parser, and Source Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fix-whitespace.yaml](fix-whitespace.yaml)
- [src/full/Agda/Compiler/Backend.hs](src/full/Agda/Compiler/Backend.hs)
- [src/full/Agda/Compiler/Common.hs](src/full/Agda/Compiler/Common.hs)
- [src/full/Agda/Interaction/CommandLine.hs](src/full/Agda/Interaction/CommandLine.hs)
- [src/full/Agda/Interaction/FindFile.hs](src/full/Agda/Interaction/FindFile.hs)
- [src/full/Agda/Interaction/Imports.hs](src/full/Agda/Interaction/Imports.hs)
- [src/full/Agda/Interaction/InteractionTop.hs](src/full/Agda/Interaction/InteractionTop.hs)
- [src/full/Agda/Interaction/Library.hs](src/full/Agda/Interaction/Library.hs)
- [src/full/Agda/Interaction/Library/Base.hs](src/full/Agda/Interaction/Library/Base.hs)
- [src/full/Agda/Interaction/Library/Parse.hs](src/full/Agda/Interaction/Library/Parse.hs)
- [src/full/Agda/Interaction/Options.hs](src/full/Agda/Interaction/Options.hs)
- [src/full/Agda/Main.hs](src/full/Agda/Main.hs)
- [src/full/Agda/Syntax/Concrete/Attribute.hs](src/full/Agda/Syntax/Concrete/Attribute.hs)
- [src/full/Agda/Syntax/Parser.hs](src/full/Agda/Syntax/Parser.hs)
- [src/full/Agda/Syntax/Parser/Alex.hs](src/full/Agda/Syntax/Parser/Alex.hs)
- [src/full/Agda/Syntax/Parser/Comments.hs](src/full/Agda/Syntax/Parser/Comments.hs)
- [src/full/Agda/Syntax/Parser/Helpers.hs](src/full/Agda/Syntax/Parser/Helpers.hs)
- [src/full/Agda/Syntax/Parser/Layout.hs](src/full/Agda/Syntax/Parser/Layout.hs)
- [src/full/Agda/Syntax/Parser/Layout.hs-boot](src/full/Agda/Syntax/Parser/Layout.hs-boot)
- [src/full/Agda/Syntax/Parser/LexActions.hs](src/full/Agda/Syntax/Parser/LexActions.hs)
- [src/full/Agda/Syntax/Parser/LexActions.hs-boot](src/full/Agda/Syntax/Parser/LexActions.hs-boot)
- [src/full/Agda/Syntax/Parser/Literate.hs](src/full/Agda/Syntax/Parser/Literate.hs)
- [src/full/Agda/Syntax/Parser/Monad.hs](src/full/Agda/Syntax/Parser/Monad.hs)
- [src/full/Agda/Syntax/Position.hs](src/full/Agda/Syntax/Position.hs)
- [src/full/Agda/TypeChecking/Monad/Options.hs](src/full/Agda/TypeChecking/Monad/Options.hs)
- [src/full/Agda/TypeChecking/Monad/State.hs](src/full/Agda/TypeChecking/Monad/State.hs)
- [src/full/Agda/Utils/FileName.hs](src/full/Agda/Utils/FileName.hs)
- [src/full/Agda/Utils/IO.hs](src/full/Agda/Utils/IO.hs)
- [test/Fail/Issue1145.agda](test/Fail/Issue1145.agda)
- [test/Fail/Issue1145.err](test/Fail/Issue1145.err)
- [test/Fail/Issue1145b.agda](test/Fail/Issue1145b.agda)
- [test/Fail/Issue1145b.err](test/Fail/Issue1145b.err)
- [test/Fail/issue5072.agda](test/Fail/issue5072.agda)
- [test/Fail/issue5072.err](test/Fail/issue5072.err)
- [test/Internal/Utils/FileName.hs](test/Internal/Utils/FileName.hs)
- [test/Succeed/Issue5236.agda](test/Succeed/Issue5236.agda)

</details>



## Purpose and Scope
This section documents Agda's front-end syntax ingestion machinery. This includes the Alex-based lexer, Happy-based parser, layout rule (offside rule) handling, support for literate programming modes (Markdown, LaTeX, reStructuredText, Org), the custom unboxed parser monad (`Parser`), and the precise position, range, and filename tracking infrastructure (`Position'`, `Range`, `AbsolutePath`) used for error reporting and source highlighting.

Sources: `[src/full/Agda/Syntax/Position.hs:1-238]`, `[src/full/Agda/Syntax/Parser/Monad.hs:1-190]`, `[src/full/Agda/Syntax/Parser.hs:1-212]`

---

## Source Positions, Intervals, and Ranges
Agda maintains a detailed source location system to pin down every concrete syntax element to a file, line, column, and absolute character offset. 

- **`Position'`**: Defined in `[src/full/Agda/Syntax/Position.hs:134-141]`, `Position'` is parameterized over the file type `a`. A `Position` uses `SrcFile` (`[src/full/Agda/Syntax/Position.hs:181-181]`), while `PositionWithoutFile` uses `()` (`[src/full/Agda/Syntax/Position.hs:230-230]`). It packs byte offset (`posPos`) and a combined 64-bit word (`posLineCol`) representing line and column numbers (`[src/full/Agda/Syntax/Position.hs:137-139]`).
- **`RangeFile`**: Holds the absolute path (`AbsolutePath`) via `[src/full/Agda/Syntax/Position.hs:185-191]` and an optional top-level module name.
- **`AbsolutePath`**: Encapsulates normalized absolute paths as `Text` to guarantee cross-platform consistency (`[src/full/Agda/Utils/FileName.hs:44-45]`).
- **`Interval` and `Range`**: An `Interval` bounds a continuous segment between two positions (`[src/full/Agda/Syntax/Position.hs:29-30]`), whereas a `Range` aggregates one or more intervals belonging to a file (`[src/full/Agda/Syntax/Position.hs:43-46]`).

### Diagram: Position and Range Architecture

```mermaid
graph TD
    AbsolutePath["AbsolutePath (Agda.Utils.FileName)"] --> RangeFile["RangeFile (Agda.Syntax.Position)"]
    RangeFile --> SrcFile["SrcFile (Strict.Maybe RangeFile)"]
    SrcFile --> Position_a["Position' a (Agda.Syntax.Position)"]
    Position_a -- "a = SrcFile" --> Position["Position"]
    Position_a -- "a = ()" --> PositionWithoutFile["PositionWithoutFile"]
    Position --> Interval["Interval (Interval' SrcFile)"]
    PositionWithoutFile --> IntervalWithoutFile["IntervalWithoutFile (Interval' ())"]
    Interval --> Range["Range (Range' SrcFile)"]
    IntervalWithoutFile --> RangeWithoutFile["RangeWithoutFile (Range' ())"]
    
    subgraph "Code Entity Space"
        Position_a
        RangeFile
        AbsolutePath
        SrcFile
        Interval
        Range
        Position
        PositionWithoutFile
        IntervalWithoutFile
        RangeWithoutFile
    end
```
*Sources: `[src/full/Agda/Syntax/Position.hs:134-230]`, `[src/full/Agda/Utils/FileName.hs:44-60]`*

Sources: `[src/full/Agda/Syntax/Position.hs:1-238]`, `[src/full/Agda/Utils/FileName.hs:1-170]`

---

## The Parser Monad and State
Parsing operations run within custom, highly optimized monads that avoid standard overhead by using unboxed sums and tuples (`#` syntax) for success and failure outcomes (`[src/full/Agda/Syntax/Parser/Monad.hs:77-84]`).

- **`Parser`**: A newtype wrapping `ParseState -> ParseRes a` (`[src/full/Agda/Syntax/Parser/Monad.hs:86-86]`). It provides instances for `Functor`, `Applicative`, `Monad`, `MonadState ParseState`, and `MonadError ParseError` (`[src/full/Agda/Syntax/Parser/Monad.hs:88-124]`).
- **`ParseState`**: Maintains parser input streams, positions (`parsePos`, `parseLastPos`), layout stacks (`parseLayout`), lexer state stacks (`parseLexState`), warning logs, bracket nesting, and attribute caches (`[src/full/Agda/Syntax/Parser/Monad.hs:127-143]`).
- **`PM`**: A higher-level IO monad (`[src/full/Agda/Syntax/Parser.hs:59-64]`) that combines `ExceptT ParseError` and `StateT [ParseWarning]` to handle file loading, literate preprocessors, and warning collection.

### Diagram: Parser Execution Flow

```mermaid
graph TD
    Input["File/String Input"] --> PM["PM Monad (Agda.Syntax.Parser)"]
    PM -- "readFilePM" --> LiterateProcessor["Literate Preprocessor (Agda.Syntax.Parser.Literate)"]
    LiterateProcessor -- "illiterate" --> MParse["M.parse / M.parseFromSrc (Agda.Syntax.Parser.Monad)"]
    MParse --> ParserMonad["Parser Monad (Agda.Syntax.Parser.Monad)"]
    ParserMonad -- "getLexInput, alexScanUser" --> AlexLexer["Alex Lexer (Agda.Syntax.Parser.LexActions)"]
    AlexLexer -- "TokEOF, AlexSkip, AlexToken, AlexError" --> HappyParser["Happy Parser (Agda.Syntax.Parser.Parser)"]
    HappyParser --> ParseResult["ParseResult (POk / PErr)"]

    subgraph "Code Entity Space"
        PM
        LiterateProcessor
        MParse
        ParserMonad
        AlexLexer
        HappyParser
        ParseResult
    end
```
*Sources: `[src/full/Agda/Syntax/Parser.hs:59-139]`, `[src/full/Agda/Syntax/Parser/Monad.hs:77-124]`*

Sources: `[src/full/Agda/Syntax/Parser/Monad.hs:1-190]`, `[src/full/Agda/Syntax/Parser.hs:1-212]`

---

## Lexing and Alex Integration
The lexer is built using Alex (`[src/full/Agda/Syntax/Parser/LexActions.hs:1-193]`). It translates raw character inputs into concrete tokens (`Token`).

- **`lexToken`**: The primary scanner function invoked by the parser (`[src/full/Agda/Syntax/Parser/LexActions.hs:77-94]`). It dispatches via `alexScanUser` using the current lex state and parse flags.
- **Unicode Post-Processing**: `postToken` (`[src/full/Agda/Syntax/Parser/LexActions.hs:101-111]`) normalizes mathematical symbols such as `\x03bb` ($\lambda$) to `TokSymbol SymLambda`, `\x2192` ($\to$) to `TokSymbol SymArrow`, and `\x2200` ($\forall$) to `TokKeyword KwForall`.
- **Lex Actions**: Combinators like `token`, `withInterval`, `begin`, `end`, and `withLayout` construct token actions inside the `Parser` monad (`[src/full/Agda/Syntax/Parser/LexActions.hs:118-193]`).

Sources: `[src/full/Agda/Syntax/Parser/LexActions.hs:1-326]`, `[src/full/Agda/Syntax/Parser/Lexer.hs:1-1]`

---

## Layout Handling (Offside Rule)
Agda relies on layout sensitivity (offside rule) to group declarations without explicit braces or semicolons.

- **`LayoutContext`**: A stack of `LayoutBlock` elements tracking indentation columns (`[src/full/Agda/Syntax/Parser/Monad.hs:152-157]`).
- **`LayoutBlock`**: Defined as `Layout Keyword LayoutStatus Column` (`[src/full/Agda/Syntax/Parser/Monad.hs:162-164]`).
- **`LayoutStatus`**: Columns are either `Tentative` (declared on the same line as the layout keyword before a newline) or `Confirmed` once a newline passes (`[src/full/Agda/Syntax/Parser/Monad.hs:178-184]`).

Sources: `[src/full/Agda/Syntax/Parser/Monad.hs:1-190]`, `[src/full/Agda/Syntax/Parser/Layout.hs:1-1]`

---

## Literate Programming Modes
Agda supports writing source code inside literate documents using preprocessors.

- **`Layer` and `LayerRole`**: Files are tokenized into contiguous chunks marked as `Markup`, `Comment`, or `Code` (`[src/full/Agda/Syntax/Parser/Literate.hs:41-50]`).
- **`literateProcessors`**: Maps file extensions (`.tex`, `.md`, `.org`, `.rst`, `.typ`, `.tree`) to specific preprocessors (`[src/full/Agda/Syntax/Parser/Literate.hs:98-110]`).
- **`illiterate`**: Blanks out non-code segments with spaces while preserving character positions, ensuring source ranges remain aligned with the raw file (`[src/full/Agda/Syntax/Parser/Literate.hs:133-138]`).

Sources: `[src/full/Agda/Syntax/Parser/Literate.hs:1-215]`, `[src/full/Agda/Syntax/Parser.hs:1-212]`

---

## Happy Parser and Helper Utilities
The grammar is processed by a Happy-generated parser (`[src/full/Agda/Syntax/Parser/Parser.hs:1-1]`) backed by helper routines in `Agda.Syntax.Parser.Helpers` (`[src/full/Agda/Syntax/Parser/Helpers.hs:1-164]`).

- **`figureOutTopLevelModule`**: Automatically wraps top-level declarations into an anonymous or named module if an explicit `module` header is omitted (`[src/full/Agda/Syntax/Parser/Helpers.hs:53-93]`).
- **`mkValidName` / `mkName'`**: Validates identifier strings, checks for alternating name parts and holes, and rejects reserved keywords or operators used in illegal positions (`[src/full/Agda/Syntax/Parser/Helpers.hs:109-152]`).

Sources: `[src/full/Agda/Syntax/Parser/Helpers.hs:1-164]`, `[src/full/Agda/Syntax/Parser/Parser.hs:1-1]`

---

