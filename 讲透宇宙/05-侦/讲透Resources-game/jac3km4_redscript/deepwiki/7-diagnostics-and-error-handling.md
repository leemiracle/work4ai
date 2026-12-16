<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · page 7 Diagnostics and Error Handling · fetched 2026-11-16 -->

# Diagnostics and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/diagnostic.rs](crates/compiler/frontend/src/diagnostic.rs)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@expr-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@expr-checks.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@item-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@item-checks.reds.snap)
- [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@pattern-checks.reds.snap](crates/compiler/frontend/tests/snapshots/errors__compilation_errors@pattern-checks.reds.snap)

</details>



This document covers the comprehensive diagnostic and error handling system within the REDscript compiler toolchain. The system provides structured error reporting, classification, and user-friendly formatting for compilation issues across all stages of the compilation pipeline.

For information about the overall compiler architecture, see [Architecture](#2). For details about specific compilation stages that generate diagnostics, see [Compiler Frontend](#4.2) and [Compiler Backend](#4.3).

## Purpose and Scope

The diagnostic system serves as the central error reporting mechanism for the REDscript compiler, handling everything from syntax errors during parsing to semantic errors during type checking and code generation. It provides:

- Structured diagnostic classification with severity levels
- Source location tracking and context-aware error messages
- User-friendly error formatting with source code highlighting
- Comprehensive error collection and reporting infrastructure
- Integration with all compiler stages for consistent error handling

## Diagnostic System Architecture

### Core Components Diagram

```mermaid
graph TB
    subgraph "Diagnostic Core"
        Diagnostic["Diagnostic&lt;'ctx&gt;<br/>Main Error Type"]
        DiagnosticLevel["DiagnosticLevel<br/>Severity Classification"]
        Reporter["Reporter&lt;A&gt;<br/>Error Collection"]
    end
    
    subgraph "Error Sources"
        SyntaxError["parser::Error<br/>Parsing Failures"]
        TypeError["LowerError&lt;'ctx&gt;<br/>Type System Errors"]
        CoalesceError["CoalesceError&lt;'ctx&gt;<br/>Type Coalescing Issues"]
        SemanticErrors["Semantic Validation<br/>Various Rule Violations"]
    end
    
    subgraph "Error Classification"
        Pedantic["Pedantic<br/>Level 0"]
        Warning["Warning<br/>Level 1"] 
        ErrorRuntime["ErrorAllowedAtRuntime<br/>Level 2"]
        Error["Error<br/>Level 3"]
    end
    
    subgraph "Display System"
        DisplayFn["display() method<br/>Error Formatting"]
        SourceMap["ast::SourceMap<br/>Source Context"]
        UnknownSource["UnknownSource<br/>Span Resolution"]
    end
    
    SyntaxError --> Diagnostic
    TypeError --> Diagnostic
    CoalesceError --> Diagnostic
    SemanticErrors --> Diagnostic
    
    Diagnostic --> DiagnosticLevel
    Diagnostic --> Reporter
    
    DiagnosticLevel --> Pedantic
    DiagnosticLevel --> Warning
    DiagnosticLevel --> ErrorRuntime
    DiagnosticLevel --> Error
    
    Diagnostic --> DisplayFn
    DisplayFn --> SourceMap
    DisplayFn --> UnknownSource
    
    Reporter --> Collected["Vec&lt;A&gt;<br/>Collected Diagnostics"]
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:14-380]()

## Diagnostic Types and Classification

### Diagnostic Categories

The REDscript compiler categorizes diagnostics into several major types, each with specific error codes and handling:

| Category | Error Codes | Description |
|----------|------------|-------------|
| Syntax Errors | `SYNTAX_ERR` | Lexical and parsing failures |
| Type Errors | `TYPE_ERR` | Type system violations and mismatches |
| Symbol Errors | `SYM_REDEFINITION`, `UNRESOLVED_IMPORT` | Name resolution and scope issues |
| Annotation Errors | `INVALID_ANN_USE`, `DUP_FN_ANN` | Attribute and annotation misuse |
| Inheritance Errors | `INVALID_BASE`, `FINAL_FN_OVERRIDE` | Class hierarchy violations |
| Implementation Errors | `MISSING_IMPL`, `DUP_IMPL` | Interface implementation issues |

### Severity Levels

```mermaid
graph LR
    subgraph "DiagnosticLevel Hierarchy"
        Pedantic["Pedantic (0)<br/>DuplicateVariantValue<br/>FinalMethodOverride"]
        Warning["Warning (1)<br/>UnusedItemQualifiers<br/>DuplicateVariantName<br/>UnusedLocal<br/>AddFieldConflict"]
        ErrorRuntime["ErrorAllowedAtRuntime (2)<br/>Runtime-Safe Errors"]
        Error["Error (3)<br/>All Other Diagnostics"]
    end
    
    Pedantic --> Warning
    Warning --> ErrorRuntime  
    ErrorRuntime --> Error
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:260-265](), [crates/compiler/frontend/src/diagnostic.rs:107-120]()

## Error Reporting Pipeline

### Reporter System Flow

```mermaid
flowchart TD
    subgraph "Error Generation"
        ParsePhase["Parsing Phase<br/>parser::Error"]
        TypePhase["Type Checking<br/>LowerError"]
        SemanticPhase["Semantic Analysis<br/>Various Diagnostics"]
    end
    
    subgraph "Reporter Collection"
        ReporterA["Reporter&lt;Diagnostic&gt;<br/>unwrap_err() method"]
        ReportMethod["report() method<br/>Single Error"]
        ReportMany["report_many() method<br/>Batch Errors"]
    end
    
    subgraph "Error Processing"
        ErrorConversion["Into&lt;Diagnostic&gt;<br/>Type Conversion"]
        SpanAttachment["ErrorWithSpan trait<br/>Source Location"]
        LevelAssignment["level() method<br/>Severity Assignment"]
    end
    
    subgraph "Output Generation"
        ErrorCollection["into_reported()<br/>Vec&lt;Diagnostic&gt;"]
        DisplayFormatting["display() method<br/>User Output"]
        CodeGeneration["code() method<br/>Error Codes"]
    end
    
    ParsePhase --> ReporterA
    TypePhase --> ReporterA
    SemanticPhase --> ReporterA
    
    ReporterA --> ReportMethod
    ReporterA --> ReportMany
    
    ReportMethod --> ErrorConversion
    ReportMany --> ErrorConversion
    
    ErrorConversion --> SpanAttachment
    SpanAttachment --> LevelAssignment
    
    LevelAssignment --> ErrorCollection
    ErrorCollection --> DisplayFormatting
    ErrorCollection --> CodeGeneration
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:275-319](), [crates/compiler/frontend/src/diagnostic.rs:358-380]()

## Specific Diagnostic Types

### Comprehensive Error Catalog

The `Diagnostic<'ctx>` enum defines numerous specific error types with detailed messaging:

#### Symbol and Import Errors
- `ImportNotFound`: Unresolved import references
- `ImportIsPrivate`: Access to private symbols  
- `NameRedefinition`: Duplicate symbol definitions
- `UnknownIntrinsic`: Invalid intrinsic function references

#### Type System Errors
- `InvalidTypeArgCount`: Generic type argument mismatches
- `UnsastisfiedBound`: Type constraint violations
- `InvalidVariance`: Type variance rule violations
- `TypeError`: General type system failures

#### Class and Inheritance Errors
- `CircularInheritance`: Cyclic inheritance chains
- `MissingMethodImpls`: Incomplete interface implementations
- `FinalMethodOverride`: Attempts to override final methods
- `DuplicateMethod`: Multiple method definitions

#### Annotation and Attribute Errors
- `UnknownAnnotation`: Invalid annotation usage
- `InvalidAnnotationType`: Wrong annotation target types
- `UserSymbolAnnotation`: User symbol modification attempts
- `IncompatibleAnnotations`: Conflicting annotations

Sources: [crates/compiler/frontend/src/diagnostic.rs:14-104]()

## Diagnostic Display and Formatting

### Source Context Integration

The diagnostic display system provides rich source context through integration with the AST source mapping:

```mermaid
graph TB
    subgraph "Display Generation"
        DiagnosticSpan["Diagnostic.span()<br/>Source Location"]
        SourceMapLookup["sources.get(span.file)<br/>File Resolution"]
        LineContext["file.lookup(span.start)<br/>Position Calculation"]
    end
    
    subgraph "Formatting Components"
        ErrorCode["self.code()<br/>Error Identifier"]
        FileLocation["file.path().display()<br/>File Path"]
        LineNumber["start.line + 1<br/>Human-Readable Line"]
        ColumnNumber["start.col + 1<br/>Human-Readable Column"]
    end
    
    subgraph "Visual Highlighting"
        SourceLine["line.trim_end()<br/>Source Code Line"]
        UnderlineCalc["underline_len calculation<br/>Error Span Marking"]
        CaretDisplay["Caret Positioning<br/>Error Location"]
    end
    
    subgraph "Output Format"
        HeaderLine["[ERROR_CODE] At file:line:col"]
        SourceDisplay["Source code line"]
        CaretLine["       ^^^^ highlighting"]
        MessageLine["Error message text"]
    end
    
    DiagnosticSpan --> SourceMapLookup
    SourceMapLookup --> LineContext
    
    LineContext --> ErrorCode
    LineContext --> FileLocation
    LineContext --> LineNumber
    LineContext --> ColumnNumber
    
    LineContext --> SourceLine
    SourceLine --> UnderlineCalc
    UnderlineCalc --> CaretDisplay
    
    ErrorCode --> HeaderLine
    FileLocation --> HeaderLine
    SourceLine --> SourceDisplay
    CaretDisplay --> CaretLine
    DiagnosticSpan --> MessageLine
```

Sources: [crates/compiler/frontend/src/diagnostic.rs:225-257]()

### Error Code System

Each diagnostic type maps to a specific error code for programmatic handling:

| Error Code | Diagnostic Type | Purpose |
|------------|----------------|---------|
| `SYNTAX_ERR` | `SyntaxError` | Parser failures |
| `TYPE_ERR` | `TypeError` | Type system violations |
| `SYM_REDEFINITION` | `NameRedefinition` | Symbol conflicts |
| `INVALID_ANN_USE` | Annotation errors | Attribute misuse |
| `MISSING_IMPL` | `MissingMethodImpls` | Interface violations |
| `INVALID_BASE` | Inheritance errors | Class hierarchy issues |

Sources: [crates/compiler/frontend/src/diagnostic.rs:177-223]()

## Integration with Compilation Pipeline

### Compiler Stage Integration

The diagnostic system integrates with all major compilation stages:

1. **Parsing Stage**: Collects `parser::Error` instances via `SyntaxError` variant
2. **Frontend Analysis**: Reports type errors, symbol conflicts, and semantic violations  
3. **Backend Generation**: Handles code generation and optimization issues
4. **Validation Passes**: Runs specialized checks for language rules

### Error Recovery and Continuation

The `Reporter<A>` system enables error recovery by:
- Collecting multiple errors before termination
- Allowing compilation to continue after recoverable errors
- Providing batch error reporting for better user experience

Sources: [crates/compiler/frontend/src/diagnostic.rs:275-319](), [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap:1-132]()

## Example Error Output

The test snapshots demonstrate the diagnostic system's output format:

```
[SYM_REDEFINITION] At tests/data/class-checks.reds:23:7
class ClassDefinedTwice {}
      ^^^^^^^^^^^^^^^^^
this name is already defined in the scope

[INVALID_ANN_USE] At tests/data/class-checks.reds:19:1
@badAnnotation()
^^^^^^^^^^^^^^^^
`badAnnotation` is not a valid annotation in this context
```

This format provides:
- Clear error identification with bracketed codes
- Precise source location with file, line, and column
- Source code context with visual highlighting
- Human-readable error descriptions

Sources: [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@class-checks.reds.snap:6-14](), [crates/compiler/frontend/tests/snapshots/errors__compilation_errors@expr-checks.reds.snap:6-9]()

---

