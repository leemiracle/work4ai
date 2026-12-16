<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 6 Developer Tools · fetched 2026-11-17 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [completion/src/lib.rs](completion/src/lib.rs)
- [completion/tests/completion.rs](completion/tests/completion.rs)
- [completion/tests/suggest.rs](completion/tests/suggest.rs)
- [completion/tests/support/mod.rs](completion/tests/support/mod.rs)
- [repl/src/main.rs](repl/src/main.rs)
- [repl/src/repl.rs](repl/src/repl.rs)

</details>



## Purpose and Scope

This document provides an overview of the developer tools available in the Gluon programming language. These tools are designed to enhance the development experience by providing interactive code evaluation, intelligent code completion, and clear error reporting. For information about embedding Gluon in applications, see [API and Integration](#5).

The developer tools include:
- REPL (Read-Eval-Print Loop) for interactive development and testing
- Code completion system for editor integration and improved productivity
- Error reporting system for clear and actionable feedback

## REPL (Read-Eval-Print Loop)

The REPL enables developers to write and evaluate Gluon code in an interactive environment, explore the type system, and experiment with language features.

### REPL Architecture

```mermaid
graph TD
    UserInput["User Input"] --> Editor["rustyline::Editor"]
    Editor --> Completer["Completer"]
    Completer --> Complete["complete()"]
    Complete --> CompleteSuggest["completion::suggest()"]
    
    Editor --> Readline["readline()"]
    Readline --> EvalLine["eval_line()"]
    EvalLine --> ParseRepl["parse_partial_repl_line()"]
    ParseRepl --> ReplLine["ReplLine (Expr|Let)"]
    ReplLine --> TypeCheck["typecheck_expr()"]
    TypeCheck --> RunExpr["run_expr()"]
    RunExpr --> ExecuteValue["ExecuteValue"]
    ExecuteValue --> ValuePrinter["ValuePrinter"]
    ValuePrinter --> Output["Formatted Output"]
```

Sources: 
- [repl/src/repl.rs:242-259]() - Completer implementation
- [repl/src/repl.rs:346-361]() - readline function
- [repl/src/repl.rs:363-383]() - eval_line function
- [repl/src/repl.rs:385-486]() - eval_line_ function (main evaluation logic)

### REPL Commands

The REPL provides special commands that begin with a colon to access information and control behavior:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `:t <expr>` | Shows the type of an expression | `type_of_expr()` |
| `:i <name>` | Shows information about a name (type and documentation) | `find_info()` |
| `:k <type>` | Shows the kind of a type | `find_kind()` |
| `:d <level>` | Sets the debug level (none, low, high) | `switch_debug_level()` |

Sources:
- [repl/src/repl.rs:38-52]() - type_of_expr implementation
- [repl/src/repl.rs:54-66]() - find_kind implementation
- [repl/src/repl.rs:68-106]() - find_info implementation
- [repl/src/repl.rs:108-119]() - switch_debug_level implementation

### REPL Completion

The REPL integrates with the code completion system through the `rustyline` library to provide tab completion of identifiers, field names, and more:

```mermaid
graph TD
    RustyLine["rustyline::Editor"] --> Completer["Completer struct"]
    Completer --> Helper["rustyline::Helper trait"]
    Completer --> CompleteTrait["rustyline::completion::Completer trait"]
    Completer --> ValidatorTrait["rustyline::validate::Validator trait"]
    Completer --> HinterTrait["rustyline::hint::Hinter trait"]
    Completer --> HighlighterTrait["rustyline::highlight::Highlighter trait"]
    
    CompleteTrait --> CompleteFn["complete() function"]
    CompleteFn --> GluonComplete["complete() function"]
    GluonComplete --> CompletionSuggest["completion::suggest()"]
    
    ValidatorTrait --> ValidateFn["validate() function"]
    ValidateFn --> ParseCheck["parse_partial_repl_line()"]
```

Sources:
- [repl/src/repl.rs:159-163]() - Completer struct definition
- [repl/src/repl.rs:165-194]() - Validator implementation
- [repl/src/repl.rs:197-201]() - Hinter implementation
- [repl/src/repl.rs:203-240]() - Highlighter implementation
- [repl/src/repl.rs:242-259]() - Completer implementation
- [repl/src/repl.rs:121-157]() - complete function

## Code Completion

The code completion system analyzes Gluon code to provide contextually relevant suggestions for identifiers, field names, type names, and more. This system can be integrated into editors and IDEs or used by the REPL.

### Completion System Architecture

```mermaid
graph TD
    SuggestAPI["completion::suggest()"] --> Extract["Extract types/identifiers"]
    Extract --> Suggest["Suggest struct"]
    Suggest --> Stack["ScopedMap (stack, type_stack, patterns)"]
    
    CompletionAPI["completion::completion()"] --> FindVisitor["FindVisitor struct"]
    FindVisitor --> CompleteAt["complete_at()"]
    CompleteAt --> OnFound["OnFound trait"]
    OnFound --> ScopedVisit["Scoped visit of AST"]
    ScopedVisit --> MatchState["MatchState (Found|Empty|NotFound)"]
    MatchState --> Result["Found struct"]
    
    Result --> MatchValue["match_ (current match)"]
    Result --> EnclosingMatches["enclosing_matches (surrounding context)"]
    Result --> NearMatches["near_matches (nearby elements)"]
```

Sources:
- [completion/src/lib.rs:103-129]() - Suggest struct implementation
- [completion/src/lib.rs:212-218]() - MatchState enum
- [completion/src/lib.rs:31-42]() - Found struct
- [completion/src/lib.rs:44-60]() - Match enum
- [completion/src/lib.rs:759-792]() - complete_at function
- [completion/src/lib.rs:905-916]() - completion function

### Completion Types and Extraction

The completion system can find and extract different kinds of information based on the position in the code:

```mermaid
graph TD
    Extract["Extract trait"] --> TypeAt["TypeAt implementation"]
    Extract --> IdentAt["IdentAt implementation"]
    Extract --> SpanAt["SpanAt implementation"]
    
    TypeAt --> TypeOutput["Either<ArcKind, ArcType>"]
    IdentAt --> IdentOutput["&SymbolRef"]
    SpanAt --> SpanOutput["Span<BytePos>"]
    
    Match["Match enum"] --> ExprMatch["Expr variant"]
    Match --> PatternMatch["Pattern variant"]
    Match --> IdentMatch["Ident variant"]
    Match --> TypeMatch["Type variant"]
```

Sources:
- [completion/src/lib.rs:794-901]() - Extract trait and implementations
- [completion/src/lib.rs:44-60]() - Match enum definition
- [completion/src/lib.rs:917-929]() - find function

### Suggestion Generation

When generating completion suggestions, the system analyzes the current context to provide relevant options:

```mermaid
graph TD
    Suggest["suggest() function"] --> QueryConfig["SuggestionQuery"]
    QueryConfig --> Paths["paths (module search paths)"]
    QueryConfig --> Modules["modules (available modules)"]
    
    Suggest --> VisitAST["Visit AST at position"]
    VisitAST --> Context["Determine context"]
    Context -- "After dot (.)" --> FieldSuggestions["Suggest record fields"]
    Context -- "In pattern" --> PatternSuggestions["Suggest pattern matches"]
    Context -- "In type position" --> TypeSuggestions["Suggest types"]
    Context -- "In import" --> ImportSuggestions["Suggest modules"]
    Context -- "Default" --> IdentifierSuggestions["Suggest identifiers in scope"]
```

Sources:
- [completion/tests/suggest.rs:31-71]() - suggest_query implementation
- [completion/tests/suggest.rs:86-88]() - suggest function

### Supported Completion Scenarios

The completion system supports various completion scenarios:

1. **Identifier completion**:
   - Variables, functions, and type names
   - Scope-aware suggestions based on the current context

2. **Record field completion**:
   - Field names after dot notation (e.g., `record.`)
   - Field names in record construction (e.g., `{ f }`)
   - Field names in pattern matching (e.g., `let { f } = record`)

3. **Type-based completion**:
   - Type names in type annotations
   - Constructor names in match patterns
   - Type variables in generic functions

4. **Module-based completion**:
   - Module names in import statements
   - Nested modules in qualified paths

Sources:
- [completion/tests/suggest.rs:90-197]() - Identifier completion tests
- [completion/tests/suggest.rs:198-237]() - Field completion tests
- [completion/tests/suggest.rs:403-556]() - Module completion tests

## Error Reporting

Gluon provides detailed error reporting to help developers quickly identify and fix issues in their code.

### Error Representation

```mermaid
graph TD
    Error["Error"] --> VMError["VMError"]
    VMError --> MessageError["Message variant"]
    VMError --> StackTrace["stacktrace()"]
    
    Error --> ParserError["ParseErrors"]
    Error --> TypecheckError["TypeError"]
    
    Error --> Display["emit() method"]
    Display --> ColorOutput["ColorChoice configuration"]
    Display --> TerminalOutput["Terminal output"]
```

Sources:
- [repl/src/main.rs:40-54]() - Error type definition
- [repl/src/main.rs:307-327]() - Error handling in main

### Error Handling in the REPL

The REPL provides user-friendly error reporting, with different handling for different types of errors:

```mermaid
sequenceDiagram
    participant User
    participant REPL
    participant Compiler
    participant VM
    
    User->>REPL: Enter code with error
    REPL->>Compiler: Parse and typecheck
    Compiler-->>REPL: Return error
    alt VM Message Error
        REPL->>VM: Get stacktrace
        VM-->>REPL: Return stacktrace
        REPL->>User: Display error with stacktrace
    else Other Gluon Error
        REPL->>User: Display formatted error
    else Generic Error
        REPL->>User: Display simple error message
    end
```

Sources:
- [repl/src/repl.rs:363-383]() - Error handling in eval_line
- [repl/src/main.rs:307-327]() - Error handling in main

## Integration Examples

The developer tools in Gluon can be integrated into various workflows and environments.

### Editor Integration

```mermaid
graph TD
    Editor["Editor/IDE"] --> CompletionRequest["Completion Request"]
    Editor --> ErrorDisplay["Error Display"]
    
    CompletionRequest --> GluonCompletionAPI["completion::suggest()"]
    GluonCompletionAPI --> AST["AST Analysis"]
    AST --> TypeInformation["Type Information"]
    TypeInformation --> CompletionResults["Completion Results"]
    CompletionResults --> Editor
    
    ErrorDisplay --> GluonErrorAPI["Error.emit()"]
    GluonErrorAPI --> FormattedError["Formatted Error"]
    FormattedError --> Editor
```

Sources:
- [completion/src/lib.rs:987-1000]() - CompletionSymbol structure for editor integration
- [completion/src/lib.rs:1012-1024]() - all_symbols function for editor integration

### REPL Development Workflow

```mermaid
sequenceDiagram
    participant Developer
    participant REPL
    participant Completion
    participant TypeSystem
    
    Developer->>REPL: Enter ":t expr"
    REPL->>TypeSystem: Query type of expression
    TypeSystem-->>REPL: Return type
    REPL->>Developer: Display type
    
    Developer->>REPL: Press Tab for completion
    REPL->>Completion: Request completions
    Completion->>TypeSystem: Get type information
    TypeSystem-->>Completion: Return types
    Completion-->>REPL: Return suggestions
    REPL->>Developer: Display completion options
    
    Developer->>REPL: Enter expression with error
    REPL->>TypeSystem: Typecheck expression
    TypeSystem-->>REPL: Return error
    REPL->>Developer: Display formatted error
```

Sources:
- [repl/src/repl.rs:346-361]() - readline function with completion
- [repl/src/repl.rs:386-486]() - eval_line_ function handling execution

## Command-Line Interface

The REPL and other developer tools are accessible through a command-line interface defined in `repl/src/main.rs`.

### CLI Options

| Option | Description |
|--------|-------------|
| `-i, --interactive` | Starts the REPL |
| `--color` | Controls colored output (auto, always, always-ansi, never) |
| `--prompt` | Sets the REPL prompt string |
| `--debug` | Sets the debug level (none, low, high) |
| `--no-std` | Skips loading the standard library |
| `FILE` | Executes Gluon code from the specified file |

The CLI also supports subcommands:
- `fmt` - Formats Gluon source code
- `doc` - Generates documentation from Gluon code

Sources:
- [repl/src/main.rs:101-165]() - Command-line options definition
- [repl/src/main.rs:167-176]() - run_files function
- [repl/src/main.rs:239-294]() - run function

---

