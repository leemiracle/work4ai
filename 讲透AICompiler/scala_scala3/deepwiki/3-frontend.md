<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 3 Frontend · fetched 2026-11-17 -->

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/dotty/tools/dotc/ast/Desugar.scala](compiler/src/dotty/tools/dotc/ast/Desugar.scala)
- [compiler/src/dotty/tools/dotc/ast/DesugarEnums.scala](compiler/src/dotty/tools/dotc/ast/DesugarEnums.scala)
- [compiler/src/dotty/tools/dotc/ast/TreeInfo.scala](compiler/src/dotty/tools/dotc/ast/TreeInfo.scala)
- [compiler/src/dotty/tools/dotc/ast/Trees.scala](compiler/src/dotty/tools/dotc/ast/Trees.scala)
- [compiler/src/dotty/tools/dotc/ast/tpd.scala](compiler/src/dotty/tools/dotc/ast/tpd.scala)
- [compiler/src/dotty/tools/dotc/ast/untpd.scala](compiler/src/dotty/tools/dotc/ast/untpd.scala)
- [compiler/src/dotty/tools/dotc/cc/Capability.scala](compiler/src/dotty/tools/dotc/cc/Capability.scala)
- [compiler/src/dotty/tools/dotc/cc/CaptureOps.scala](compiler/src/dotty/tools/dotc/cc/CaptureOps.scala)
- [compiler/src/dotty/tools/dotc/cc/CaptureSet.scala](compiler/src/dotty/tools/dotc/cc/CaptureSet.scala)
- [compiler/src/dotty/tools/dotc/cc/CheckCaptures.scala](compiler/src/dotty/tools/dotc/cc/CheckCaptures.scala)
- [compiler/src/dotty/tools/dotc/cc/SepCheck.scala](compiler/src/dotty/tools/dotc/cc/SepCheck.scala)
- [compiler/src/dotty/tools/dotc/cc/Setup.scala](compiler/src/dotty/tools/dotc/cc/Setup.scala)
- [compiler/src/dotty/tools/dotc/config/Config.scala](compiler/src/dotty/tools/dotc/config/Config.scala)
- [compiler/src/dotty/tools/dotc/core/Constraint.scala](compiler/src/dotty/tools/dotc/core/Constraint.scala)
- [compiler/src/dotty/tools/dotc/core/ConstraintHandling.scala](compiler/src/dotty/tools/dotc/core/ConstraintHandling.scala)
- [compiler/src/dotty/tools/dotc/core/Contexts.scala](compiler/src/dotty/tools/dotc/core/Contexts.scala)
- [compiler/src/dotty/tools/dotc/core/Definitions.scala](compiler/src/dotty/tools/dotc/core/Definitions.scala)
- [compiler/src/dotty/tools/dotc/core/Denotations.scala](compiler/src/dotty/tools/dotc/core/Denotations.scala)
- [compiler/src/dotty/tools/dotc/core/Flags.scala](compiler/src/dotty/tools/dotc/core/Flags.scala)
- [compiler/src/dotty/tools/dotc/core/GadtConstraint.scala](compiler/src/dotty/tools/dotc/core/GadtConstraint.scala)
- [compiler/src/dotty/tools/dotc/core/OrderingConstraint.scala](compiler/src/dotty/tools/dotc/core/OrderingConstraint.scala)
- [compiler/src/dotty/tools/dotc/core/PatternTypeConstrainer.scala](compiler/src/dotty/tools/dotc/core/PatternTypeConstrainer.scala)
- [compiler/src/dotty/tools/dotc/core/StdNames.scala](compiler/src/dotty/tools/dotc/core/StdNames.scala)
- [compiler/src/dotty/tools/dotc/core/SymDenotations.scala](compiler/src/dotty/tools/dotc/core/SymDenotations.scala)
- [compiler/src/dotty/tools/dotc/core/Symbols.scala](compiler/src/dotty/tools/dotc/core/Symbols.scala)
- [compiler/src/dotty/tools/dotc/core/TypeApplications.scala](compiler/src/dotty/tools/dotc/core/TypeApplications.scala)
- [compiler/src/dotty/tools/dotc/core/TypeComparer.scala](compiler/src/dotty/tools/dotc/core/TypeComparer.scala)
- [compiler/src/dotty/tools/dotc/core/TypeOps.scala](compiler/src/dotty/tools/dotc/core/TypeOps.scala)
- [compiler/src/dotty/tools/dotc/core/TypeUtils.scala](compiler/src/dotty/tools/dotc/core/TypeUtils.scala)
- [compiler/src/dotty/tools/dotc/core/TyperState.scala](compiler/src/dotty/tools/dotc/core/TyperState.scala)
- [compiler/src/dotty/tools/dotc/core/Types.scala](compiler/src/dotty/tools/dotc/core/Types.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/TreePickler.scala](compiler/src/dotty/tools/dotc/core/tasty/TreePickler.scala)
- [compiler/src/dotty/tools/dotc/core/tasty/TreeUnpickler.scala](compiler/src/dotty/tools/dotc/core/tasty/TreeUnpickler.scala)
- [compiler/src/dotty/tools/dotc/core/unpickleScala2/Scala2Unpickler.scala](compiler/src/dotty/tools/dotc/core/unpickleScala2/Scala2Unpickler.scala)
- [compiler/src/dotty/tools/dotc/parsing/Parsers.scala](compiler/src/dotty/tools/dotc/parsing/Parsers.scala)
- [compiler/src/dotty/tools/dotc/parsing/Scanners.scala](compiler/src/dotty/tools/dotc/parsing/Scanners.scala)
- [compiler/src/dotty/tools/dotc/parsing/Tokens.scala](compiler/src/dotty/tools/dotc/parsing/Tokens.scala)
- [compiler/src/dotty/tools/dotc/printing/PlainPrinter.scala](compiler/src/dotty/tools/dotc/printing/PlainPrinter.scala)
- [compiler/src/dotty/tools/dotc/printing/Printer.scala](compiler/src/dotty/tools/dotc/printing/Printer.scala)
- [compiler/src/dotty/tools/dotc/printing/RefinedPrinter.scala](compiler/src/dotty/tools/dotc/printing/RefinedPrinter.scala)
- [compiler/src/dotty/tools/dotc/printing/Texts.scala](compiler/src/dotty/tools/dotc/printing/Texts.scala)
- [compiler/src/dotty/tools/dotc/reporting/ErrorMessageID.scala](compiler/src/dotty/tools/dotc/reporting/ErrorMessageID.scala)
- [compiler/src/dotty/tools/dotc/reporting/messages.scala](compiler/src/dotty/tools/dotc/reporting/messages.scala)
- [compiler/src/dotty/tools/dotc/transform/PostTyper.scala](compiler/src/dotty/tools/dotc/transform/PostTyper.scala)
- [compiler/src/dotty/tools/dotc/transform/Recheck.scala](compiler/src/dotty/tools/dotc/transform/Recheck.scala)
- [compiler/src/dotty/tools/dotc/transform/SyntheticMembers.scala](compiler/src/dotty/tools/dotc/transform/SyntheticMembers.scala)
- [compiler/src/dotty/tools/dotc/typer/Applications.scala](compiler/src/dotty/tools/dotc/typer/Applications.scala)
- [compiler/src/dotty/tools/dotc/typer/Checking.scala](compiler/src/dotty/tools/dotc/typer/Checking.scala)
- [compiler/src/dotty/tools/dotc/typer/ErrorReporting.scala](compiler/src/dotty/tools/dotc/typer/ErrorReporting.scala)
- [compiler/src/dotty/tools/dotc/typer/Implicits.scala](compiler/src/dotty/tools/dotc/typer/Implicits.scala)
- [compiler/src/dotty/tools/dotc/typer/Inferencing.scala](compiler/src/dotty/tools/dotc/typer/Inferencing.scala)
- [compiler/src/dotty/tools/dotc/typer/Namer.scala](compiler/src/dotty/tools/dotc/typer/Namer.scala)
- [compiler/src/dotty/tools/dotc/typer/ProtoTypes.scala](compiler/src/dotty/tools/dotc/typer/ProtoTypes.scala)
- [compiler/src/dotty/tools/dotc/typer/RefChecks.scala](compiler/src/dotty/tools/dotc/typer/RefChecks.scala)
- [compiler/src/dotty/tools/dotc/typer/Synthesizer.scala](compiler/src/dotty/tools/dotc/typer/Synthesizer.scala)
- [compiler/src/dotty/tools/dotc/typer/TypeAssigner.scala](compiler/src/dotty/tools/dotc/typer/TypeAssigner.scala)
- [compiler/src/dotty/tools/dotc/typer/Typer.scala](compiler/src/dotty/tools/dotc/typer/Typer.scala)
- [compiler/test/dotty/tools/dotc/reporting/CodeActionTest.scala](compiler/test/dotty/tools/dotc/reporting/CodeActionTest.scala)
- [tasty/src/dotty/tools/tasty/TastyFormat.scala](tasty/src/dotty/tools/tasty/TastyFormat.scala)
- [tests/neg-custom-args/i13026.check](tests/neg-custom-args/i13026.check)

</details>



The compiler frontend is responsible for transforming source code into untyped abstract syntax trees (ASTs) and creating symbols for all definitions. This phase encompasses lexical analysis, parsing, desugaring syntactic sugar, and initial symbol table population. The frontend does not perform type checking—that occurs in the [Type System](#2) phases. For error reporting infrastructure, see [Error Reporting](#3.3).

Sources: [compiler/src/dotty/tools/dotc/parsing/Parsers.scala:1-100](), [compiler/src/dotty/tools/dotc/typer/Namer.scala:1-54]()

## Frontend Pipeline

The frontend processes source files through sequential steps, transforming character streams into structured symbols and trees:

```mermaid
graph TB
    Source["Source Files<br/>.scala files"]
    Scanner["Scanner<br/>class Scanner"]
    Parser["Parser<br/>class Parser"]
    Desugar["Desugar<br/>object desugar"]
    Namer["Namer<br/>class Namer"]
    TyperInput["To Typer<br/>Typed AST"]
    
    Source -->|"read characters"| Scanner
    Scanner -->|"Token stream"| Parser
    Parser -->|"untpd.Tree<br/>(raw AST)"| Desugar
    Desugar -->|"untpd.Tree<br/>(expanded)"| Namer
    Namer -->|"Symbols + Scopes<br/>LazyType completers"| TyperInput
    
    subgraph "Scanner Output"
        Tokens["Token instances<br/>IDENTIFIER, LPAREN, etc"]
    end
    
    subgraph "Parser Output"
        UntpdTree["untpd.Tree nodes<br/>DefDef, ValDef, TypeDef"]
    end
    
    subgraph "Desugar Output"
        ExpandedTree["Expanded trees<br/>for-comprehensions → map/flatMap<br/>case classes → apply/unapply"]
    end
    
    subgraph "Namer Output"
        Symbols["Symbol instances<br/>ClassSymbol, TermSymbol"]
        Scopes["Scope instances<br/>MutableScope"]
        LazyTypes["LazyType completers"]
    end
    
    Scanner -.-> Tokens
    Parser -.-> UntpdTree
    Desugar -.-> ExpandedTree
    Namer -.-> Symbols
    Namer -.-> Scopes
    Namer -.-> LazyTypes
```

Sources: [compiler/src/dotty/tools/dotc/parsing/Parsers.scala:97-101](), [compiler/src/dotty/tools/dotc/typer/Namer.scala:54-100]()

## Parsing and Desugaring

The lexical analysis and parsing stage converts source text into an initial tree representation. The `Scanner` tokenizes input into `Tokens` (e.g., `IDENTIFIER`, `DEF`, `LPAREN`), while the `Parser` performs recursive descent to build `untpd.Tree` nodes.

Following parsing, the `desugar` object eliminates syntactic sugar. This includes expanding `enum` definitions into classes and companion objects, transforming `for` comprehensions into `map`/`flatMap` calls, and generating boilerplate for `case` classes.

For details, see [Parsing and Desugaring](#3.1).

**Key Components:**
- `Scanner`: Main class for tokenization [compiler/src/dotty/tools/dotc/parsing/Scanners.scala:200]().
- `Parser`: LL(1) recursive descent parser [compiler/src/dotty/tools/dotc/parsing/Parsers.scala:99]().
- `untpd.Tree`: The untyped AST hierarchy [compiler/src/dotty/tools/dotc/ast/untpd.scala:1]().
- `Desugar`: Object containing transformation logic [compiler/src/dotty/tools/dotc/ast/Desugar.scala:25]().

Sources: [compiler/src/dotty/tools/dotc/parsing/Parsers.scala:97-110](), [compiler/src/dotty/tools/dotc/ast/Desugar.scala:25-98]()

## Naming and Symbol Creation

The `Namer` phase populates the symbol table by creating `Symbol` instances for every definition (classes, methods, variables, etc.). Instead of computing full types immediately, it assigns `LazyType` completers to symbols. These completers defer type computation until the information is actually requested during type checking, which naturally handles recursive definitions and forward references.

For details, see [Naming and Symbol Creation](#3.2).

```mermaid
graph LR
    [Namer.enterSyms] --> [Namer.createSymbol]
    [Namer.createSymbol] --> [Namer.recordSym]
    [Namer.recordSym] --> SymOfTree["Attachment: SymOfTree"]
    [Namer.createSymbol] --> LazyType["LazyType completer"]
    LazyType -.-> [SymDenotation.completeFrom]
```

**Key Components:**
- `Namer`: Creates symbols and enters them into scopes [compiler/src/dotty/tools/dotc/typer/Namer.scala:55]().
- `Symbol`: Representation of a definition [compiler/src/dotty/tools/dotc/core/Symbols.scala:1]().
- `MutableScope`: Container for symbols within a specific visibility block [compiler/src/dotty/tools/dotc/typer/Typer.scala:184]().
- `LazyType`: A placeholder type that triggers completion on demand [compiler/src/dotty/tools/dotc/core/SymDenotations.scala:148-176]().

Sources: [compiler/src/dotty/tools/dotc/typer/Namer.scala:54-130](), [compiler/src/dotty/tools/dotc/core/SymDenotations.scala:140-177]()

## Error Reporting

The frontend is the primary source of syntax and naming diagnostics. The `Reporter` hierarchy handles the collection and formatting of `Diagnostic` messages. This system supports sophisticated features like error filtering via `@nowarn`, warning configuration (`Wconf`), and the generation of `CodeAction` rewrites for IDEs.

For details, see [Error Reporting](#3.3).

**Key Components:**
- `Reporter`: Abstract base for error collection [compiler/src/dotty/tools/dotc/reporting/Reporter.scala]().
- `Diagnostic`: Represents an individual error or warning [compiler/src/dotty/tools/dotc/reporting/Diagnostic.scala]().
- `syntaxError`: Method used by the parser to report lexical/structural issues [compiler/src/dotty/tools/dotc/parsing/Parsers.scala:174-185]().

Sources: [compiler/src/dotty/tools/dotc/parsing/Parsers.scala:166-185](), [compiler/src/dotty/tools/dotc/typer/ErrorReporting.scala:1]()

## Symbol and Tree Attachments

The frontend uses a property-based attachment system to maintain metadata on AST nodes. This allows the compiler to link different representations of the same code entity without bloating the class hierarchy.

| Attachment Key | Value Type | Purpose |
| :--- | :--- | :--- |
| `SymOfTree` | `Symbol` | Links an expanded definition tree to its created symbol [compiler/src/dotty/tools/dotc/typer/Namer.scala:63](). |
| `ExpandedTree` | `untpd.Tree` | Links a desugared tree back to its original source form [compiler/src/dotty/tools/dotc/typer/Namer.scala:60](). |
| `TypedAhead` | `tpd.Tree` | Stores a pre-typed version of a tree used during symbol completion [compiler/src/dotty/tools/dotc/typer/Namer.scala:59](). |
| `ForArtifact` | `Unit` | Marks trees generated specifically for `for` comprehension logic [compiler/src/dotty/tools/dotc/ast/Desugar.scala:56](). |

Sources: [compiler/src/dotty/tools/dotc/typer/Namer.scala:58-65](), [compiler/src/dotty/tools/dotc/ast/Desugar.scala:29-80]()

---

