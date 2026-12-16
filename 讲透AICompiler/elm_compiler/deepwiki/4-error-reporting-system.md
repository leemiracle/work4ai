<!-- source: DeepWiki mcp.deepwiki.com · repo elm/compiler · page 4 Error Reporting System · fetched 2026-11-17 -->

# Error Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [builder/src/Build.hs](builder/src/Build.hs)
- [builder/src/Deps/Bump.hs](builder/src/Deps/Bump.hs)
- [builder/src/Elm/Details.hs](builder/src/Elm/Details.hs)
- [builder/src/Elm/Outline.hs](builder/src/Elm/Outline.hs)
- [builder/src/Generate.hs](builder/src/Generate.hs)
- [builder/src/Reporting/Exit.hs](builder/src/Reporting/Exit.hs)
- [builder/src/Stuff.hs](builder/src/Stuff.hs)
- [compiler/src/Parse/Declaration.hs](compiler/src/Parse/Declaration.hs)
- [compiler/src/Parse/Expression.hs](compiler/src/Parse/Expression.hs)
- [compiler/src/Parse/Keyword.hs](compiler/src/Parse/Keyword.hs)
- [compiler/src/Parse/Module.hs](compiler/src/Parse/Module.hs)
- [compiler/src/Parse/Number.hs](compiler/src/Parse/Number.hs)
- [compiler/src/Parse/Shader.hs](compiler/src/Parse/Shader.hs)
- [compiler/src/Parse/Space.hs](compiler/src/Parse/Space.hs)
- [compiler/src/Parse/Symbol.hs](compiler/src/Parse/Symbol.hs)
- [compiler/src/Parse/Type.hs](compiler/src/Parse/Type.hs)
- [compiler/src/Reporting/Doc.hs](compiler/src/Reporting/Doc.hs)
- [compiler/src/Reporting/Error/Canonicalize.hs](compiler/src/Reporting/Error/Canonicalize.hs)
- [compiler/src/Reporting/Error/Docs.hs](compiler/src/Reporting/Error/Docs.hs)
- [compiler/src/Reporting/Error/Main.hs](compiler/src/Reporting/Error/Main.hs)
- [compiler/src/Reporting/Error/Pattern.hs](compiler/src/Reporting/Error/Pattern.hs)
- [compiler/src/Reporting/Error/Syntax.hs](compiler/src/Reporting/Error/Syntax.hs)
- [compiler/src/Reporting/Error/Type.hs](compiler/src/Reporting/Error/Type.hs)
- [compiler/src/Reporting/Render/Code.hs](compiler/src/Reporting/Render/Code.hs)
- [compiler/src/Reporting/Render/Type.hs](compiler/src/Reporting/Render/Type.hs)
- [compiler/src/Reporting/Warning.hs](compiler/src/Reporting/Warning.hs)
- [hints/comparing-custom-types.md](hints/comparing-custom-types.md)
- [hints/comparing-records.md](hints/comparing-records.md)
- [terminal/src/Bump.hs](terminal/src/Bump.hs)
- [terminal/src/Develop.hs](terminal/src/Develop.hs)
- [terminal/src/Develop/Generate/Help.hs](terminal/src/Develop/Generate/Help.hs)
- [terminal/src/Develop/Generate/Index.hs](terminal/src/Develop/Generate/Index.hs)
- [terminal/src/Develop/Socket.hs](terminal/src/Develop/Socket.hs)
- [terminal/src/Develop/StaticFiles.hs](terminal/src/Develop/StaticFiles.hs)
- [terminal/src/Develop/StaticFiles/Build.hs](terminal/src/Develop/StaticFiles/Build.hs)
- [terminal/src/Diff.hs](terminal/src/Diff.hs)
- [terminal/src/Install.hs](terminal/src/Install.hs)
- [terminal/src/Make.hs](terminal/src/Make.hs)
- [terminal/src/Publish.hs](terminal/src/Publish.hs)
- [terminal/src/Repl.hs](terminal/src/Repl.hs)

</details>



Elm is renowned for its helpful and user-friendly error messages. The error reporting system is responsible for detecting errors during compilation or command execution, transforming them into structured reports, and rendering them as human-readable messages with relevant code context. This system is a key differentiator for Elm, making the language more approachable and reducing debugging time.

## Purpose and Scope

This document covers:
- The structure of error reports
- The error reporting pipeline from detection to display
- Different types of errors handled by the system
- How code snippets are generated for error messages
- How errors are rendered for different outputs (terminal, JSON)
- How the error reporting system integrates with the build process

For information about specific compiler phases, see [Compilation Pipeline](#2).

## Error Report Structure

At the core of the error reporting system is the concept of a "Report" - a standardized representation of all errors before they're displayed to the user.

```mermaid
classDiagram
    class "Report" {
        title: String
        region: Region
        suggestions: [String]
        message: (Doc, Doc)
    }
    
    class "Region" {
        start: Position
        end: Position
    }
    
    class "Position" {
        row: Word16
        col: Word16
    }
    
    "Report" *-- "Region"
    "Region" *-- "Position": has start/end
```

A report consists of:
- A **title** that concisely describes the error type
- A **region** indicating the source code location of the error
- Optional **suggestions** for similar names in case of typos
- A **message** consisting of:
  - Problem description explaining what went wrong
  - Helpful hints suggesting how to fix the issue

This standardized format ensures consistency across all error types.

Sources: [compiler/src/Reporting/Report.hs]()

## Error Types

The Elm compiler handles various error types throughout its compilation pipeline:

```mermaid
flowchart TD
    "Errors" --> "Syntax.Error"
    "Errors" --> "Type.Error"
    "Errors" --> "Pattern.Error"
    "Errors" --> "Canonicalize.Error"
    "Errors" --> "Docs.Error"
    "Errors" --> "Exit.Error"
    
    "Syntax.Error" --> "ModuleNameUnspecified"
    "Syntax.Error" --> "ModuleNameMismatch"
    "Syntax.Error" --> "ParseError"
    
    "Type.Error" --> "BadExpr"
    "Type.Error" --> "BadPattern" 
    "Type.Error" --> "InfiniteType"
    
    "Exit.Error" --> "BuildProblem"
    "Exit.Error" --> "PublishProblem"
    "Exit.Error" --> "InstallProblem"
```

Key error modules include:

1. **Syntax Errors** (`Reporting.Error.Syntax`): Handles parsing and syntax errors
2. **Type Errors** (`Reporting.Error.Type`): Handles type checking errors
3. **Pattern Errors** (`Reporting.Error.Pattern`): Handles pattern matching errors
4. **Canonicalization Errors** (`Reporting.Error.Canonicalize`): Handles name resolution errors
5. **Documentation Errors** (`Reporting.Error.Docs`): Handles documentation errors
6. **Exit Errors** (`Reporting.Exit`): Handles build and command errors

Each module defines its own error types and provides `toReport` functions that convert these specialized errors into standardized reports.

Sources: 
- [compiler/src/Reporting/Error/Syntax.hs:67-76]()
- [compiler/src/Reporting/Error/Type.hs:43-47]()
- [builder/src/Reporting/Exit.hs:86-93]()

## Error Reporting Pipeline

The error reporting process follows a pipeline from error detection to user output:

```mermaid
flowchart LR
    "Detection" --> "SpecificError"
    "SpecificError" -->|"toReport"| "StandardReport"
    "StandardReport" -->|"toString"| "StringOutput"
    "StandardReport" -->|"toStderr"| "TerminalOutput"
    "StandardReport" -->|"toJson"| "JsonOutput"
```

1. **Error Detection**: Errors are detected at various stages of compilation
2. **Error Creation**: Specialized error types capture context-specific details
3. **Report Generation**: `toReport` functions convert errors to standardized reports
4. **Rendering**: Reports are rendered as terminal output, JSON, or plain strings

This pipeline ensures that all errors, regardless of their origin, are presented consistently to the user.

Sources:
- [compiler/src/Reporting/Error/Syntax.hs:491-642]()
- [compiler/src/Reporting/Error/Type.hs:169-419]()
- [builder/src/Reporting/Exit.hs:69-82]()

## Code Snippet Generation

A key feature of Elm's error messages is the inclusion of relevant code snippets with highlighted regions indicating where the error occurred:

```mermaid
flowchart TD
    "Report" --> "toSource"["Code.toSource"]
    "toSource" --> "toSnippet"["Code.toSnippet"]
    "toSnippet" --> "drawLines"
    "drawLines" --> "drawLine"
    "drawLine" --> "addLineNumber"
    "addLineNumber" --> "FinalSnippet"
```

The `Reporting.Render.Code` module handles this process:
- `toSource`: Converts source code into a format suitable for rendering
- `toSnippet`: Extracts the relevant code region and adds highlighting
- `drawLines`: Renders multiple lines of code with proper formatting
- `addLineNumber`: Adds line numbers and highlights error lines

This creates clear, contextual code snippets that help users quickly identify the source of the problem.

Sources:
- [compiler/src/Reporting/Render/Code.hs:51-58]()
- [compiler/src/Reporting/Render/Code.hs:93-132]()

## Error Detection in the Compilation Pipeline

Errors are detected at different stages of the compilation process:

```mermaid
sequenceDiagram
    participant "Source" as "Source Code"
    participant "Parse.Module" as "Parser"
    participant "Canonicalize" as "Canonicalizer"
    participant "Type" as "Type Checker"
    participant "Pattern" as "Pattern Checker" 
    participant "Build" as "Build System"
    participant "Report" as "Error Reporting"
    
    "Source"->"Parse.Module": Parse
    "Parse.Module"-->"Report": Syntax.Error
    "Parse.Module"->"Canonicalize": Valid AST
    "Canonicalize"-->"Report": Canonicalize.Error
    "Canonicalize"->"Type": Canonical AST
    "Type"-->"Report": Type.Error
    "Type"->"Pattern": Typed AST
    "Pattern"-->"Report": Pattern.Error
    "Pattern"->"Build": Valid Module
    "Build"-->"Report": Exit.Error
```

1. **Parsing**: `Parse.Module.fromByteString` detects syntax errors
2. **Canonicalization**: Name resolution and import validation errors
3. **Type Checking**: Type mismatch and inference errors
4. **Pattern Checking**: Redundant or missing pattern cases
5. **Build System**: Project structure and dependency errors

Each stage uses specialized error types that capture the context needed for meaningful error messages.

Sources:
- [compiler/src/Parse/Module.hs:34-38]()
- [builder/src/Build.hs:366-397]()

## Error Transformation

Error types are converted to standardized reports through `toReport` functions in each error module:

```mermaid
flowchart LR
    "Syntax.Error" -->|"Syntax.toReport"| "Report"
    "Type.Error" -->|"Type.toReport"| "Report"
    "Pattern.Error" -->|"Pattern.toReport"| "Report" 
    "Canonicalize.Error" -->|"Canonicalize.toReport"| "Report"
    "Docs.Error" -->|"Docs.toReport"| "Report"
    "Exit.Error" -->|"Exit.toReport"| "Report"
```

These functions typically take:
1. The original source code for context
2. Additional information (like type localizers) when needed
3. The specific error instance

They produce a standardized report with a title, region, and formatted message.

For example, the `toReport` function in `Reporting.Error.Type` transforms type errors:

```haskell
toReport :: Code.Source -> L.Localizer -> Error -> Report.Report
toReport source localizer err =
  case err of
    BadExpr region category actualType expected ->
      toExprReport source localizer region category actualType expected

    BadPattern region category tipe expected ->
      toPatternReport source localizer region category tipe expected

    InfiniteType region name overallType ->
      toInfiniteReport source localizer region name overallType
```

Sources:
- [compiler/src/Reporting/Error/Syntax.hs:491-492]()
- [compiler/src/Reporting/Error/Type.hs:169-179]()
- [builder/src/Reporting/Exit.hs:69-82]()

## Terminal Output Rendering

Terminal output is carefully designed for readability with colors and formatting:

```mermaid
flowchart TD
    "Report" -->|"reportToDoc"| "Doc"
    "Doc" -->|"toString"| "String"
    "Doc" -->|"toStderr"| "Terminal"
    "Doc" -->|"toAnsi"| "ANSITerminal"
```

Key components:
- `Reporting.Doc`: Provides document formatting primitives
- `Reporting.Render.Code.toSnippet`: Renders code snippets with highlighting
- `Reporting.Exit.Help`: Converts reports to terminal-friendly formats

The rendered output includes:
1. A bold error title
2. The relevant code snippet with line numbers
3. The error location highlighted with markers (^ or >)
4. A clear explanation of the problem
5. Hints and suggestions for fixing the error

For example, a syntax error might be rendered like this:

```
-- SYNTAX PROBLEM ---------------------------------------------------------------

I ran into a problem with indentation while parsing your code:

12|   case maybeFoo of
13|       Just foo ->
14|      let bar = foo + 1
   |      ^
   |      This part should be aligned with the pattern above it.
```

Sources:
- [compiler/src/Reporting/Doc.hs:97-109]()
- [compiler/src/Reporting/Render/Code.hs:51-58]()

## JSON Rendering for Tools

For editor integration and tooling, errors can be rendered as JSON:

```mermaid
flowchart LR
    "Report" -->|"toJson"| "Json.Value"
    "Json.Value" --> "EditorIntegration"
```

This is handled by:
- `Reporting.Exit.toJson`: Converts exit reports to JSON
- Helper functions in `Reporting.Exit.Help` that structure error data for external consumption

The JSON format includes all the information needed for IDEs and editors to display errors in context, enabling features like error highlighting in editor UIs.

Sources:
- [builder/src/Reporting/Exit.hs:79-81]()

## Integration with Build System

The error reporting system integrates with Elm's build process:

```mermaid
flowchart TD
    "Build.fromExposed" -->|"attempt build"| "Reporting.trackBuild"
    "Build.fromPaths" -->|"attempt build"| "Reporting.trackBuild"
    "Reporting.trackBuild" -->|"on error"| "toReport"
    "toReport" -->|"style specific"| "Report"
    "Report" -->|"render"| "Output"
```

Key integration points:
- `Build.fromExposed` and `Build.fromPaths`: Orchestrate the build process
- `Reporting.attempt`: Wraps operations that may produce errors
- `Reporting.trackBuild`: Tracks build progress and collects errors
- `Reporting.Style`: Determines how errors are presented (terminal, JSON)

This integration ensures that errors are consistently reported regardless of the command being executed.

Sources:
- [builder/src/Build.hs:137-163]()
- [builder/src/Build.hs:188-219]()
- [terminal/src/Make.hs:66-73]()

## Error Reporting for CLI Commands

CLI commands like `elm make`, `elm install`, and `elm publish` use the error reporting system to handle command-specific errors:

```mermaid
flowchart TD
    "Command" -->|"run"| "Task"
    "Task" -->|"attempt"| "Exit.Error" 
    "Exit.Error" -->|"commandToReport"| "Report"
    "Report" -->|"render"| "UserOutput"
```

Each command module defines its own error types in `Reporting.Exit` and provides conversion functions to standardized reports:

| Command | Error Type | Converter Function |
|---------|------------|-------------------|
| make    | Exit.Make  | makeToReport      |
| install | Exit.Install | installToReport |
| publish | Exit.Publish | publishToReport |
| diff    | Exit.Diff  | diffToReport      |
| bump    | Exit.Bump  | bumpToReport      |

Sources:
- [terminal/src/Make.hs:66-73]()
- [terminal/src/Install.hs:40-42]()
- [terminal/src/Publish.hs:55-56]()
- [builder/src/Reporting/Exit.hs:96-162]()

## Problem-Specific Help and Suggestions

A distinctive feature of Elm's error reporting is its ability to provide specific help and suggestions based on the exact error encountered:

```mermaid
flowchart TD
    "Error" --> "SpecificAnalysis"
    "SpecificAnalysis" --> "ProblemToHint"
    "ProblemToHint" --> "HelpfulMessage"
    "HelpfulMessage" --> "UserOutput"
```

For example, when encountering a type error related to implicit conversion between Int and Float, the system provides targeted help:

```haskell
problemToHint :: T.Problem -> [D.Doc]
problemToHint problem =
  case problem of
    T.IntFloat ->
      [ D.fancyLink "Note" ["Read"] "implicit-casts"
          ["to","learn","why","Elm","does","not","implicitly","convert"
          ,"Ints","to","Floats.","Use",D.green "toFloat","and"
          ,D.green "round","to","do","explicit","conversions."
          ]
      ]
```

This targeted help system makes Elm's error messages not just reports of problems, but educational tools that guide users toward solutions.

Sources:
- [compiler/src/Reporting/Error/Type.hs:372-432]()
- [compiler/src/Reporting/Doc.hs:175-187]()

## User Experience Design Principles

Elm's error messages are designed with several key principles in mind:

1. **Specificity**: Errors precisely identify the issue location and nature
2. **Context**: Include relevant code snippets and surrounding context
3. **Suggestions**: Offer possible fixes or alternatives when applicable
4. **Education**: Provide explanations that help users understand the error
5. **Consistency**: Maintain a consistent format across all error types

These principles help Elm achieve its goal of user-friendly error messages that guide developers toward solutions rather than just pointing out problems.

Sources:
- [compiler/src/Reporting/Error/Type.hs:432-516]()
- [compiler/src/Reporting/Error/Syntax.hs:624-642]()

## Summary

Elm's error reporting system is a critical component that differentiates the language from others. By providing clear, contextual, and helpful error messages, it significantly improves the developer experience and reduces debugging time. The system's consistent structure and careful integration with the build process ensure that all errors, regardless of their origin, are presented in a way that helps users quickly understand and fix issues.

Sources:
- [compiler/src/Reporting/Error/Syntax.hs]()
- [compiler/src/Reporting/Error/Type.hs]()
- [compiler/src/Reporting/Render/Code.hs]()
- [compiler/src/Reporting/Doc.hs]()
- [builder/src/Reporting/Exit.hs]()

---

