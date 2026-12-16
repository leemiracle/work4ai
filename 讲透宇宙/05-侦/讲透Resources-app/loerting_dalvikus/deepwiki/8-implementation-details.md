<!-- source: DeepWiki mcp.deepwiki.com · repo loerting/dalvikus · page 8 Implementation Details · fetched 2026-11-16 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaLexer.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaLexer.java)
- [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java](composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java)
- [composeApp/src/jvmMain/kotlin/main.kt](composeApp/src/jvmMain/kotlin/main.kt)

</details>



This document covers the lower-level implementation details of Dalvikus, focusing on the application bootstrap process, error handling infrastructure, and language parsing systems. These foundational components enable the higher-level features documented elsewhere.

For information about user interface components, see [User Interface](#2). For details about the code editor system, see [Code Editor System](#3). For build and deployment configuration, see [Build System and Development](#7).

## Application Bootstrap and Initialization

The Dalvikus application follows a structured bootstrap process that initializes the runtime environment, configures system properties, and establishes the main application window.

### Main Application Entry Point

The application entry point is implemented in [composeApp/src/jvmMain/kotlin/main.kt:14-38](). The `main()` function orchestrates the startup sequence:

```mermaid
flowchart TD
    A["main()"] --> B["System Property Configuration"]
    B --> C["Look and Feel Setup"]
    C --> D["Exception Handler Registration"]
    D --> E["Window State Creation"]
    E --> F["Main Window Launch"]
    F --> G["App Component Initialization"]
    
    B --> B1["compose.interop.blending=true"]
    C --> C1["UIManager.setSystemLookAndFeel()"]
    D --> D1["handleUncaughtExceptions()"]
    E --> E1["rememberWindowState(1200dp, 800dp)"]
    F --> F1["Window with onCloseRequest handler"]
    G --> G1["App(showExitDialog, onExitConfirmed)"]
```

The bootstrap process configures essential system properties and establishes the Compose Multiplatform window with proper dimensions and event handling.

**Sources:** [composeApp/src/jvmMain/kotlin/main.kt:14-38]()

### Window Configuration and Event Handling

The main application window is configured with specific behavioral characteristics:

| Property | Value | Purpose |
|----------|-------|---------|
| Initial Size | 1200dp × 800dp | Optimal default layout |
| Minimum Size | 350px × 600px | Prevent unusable layouts |
| Close Behavior | Custom dialog | Prevent accidental exits |
| Key Events | `ctrlShortcuts(keyActionMap)` | Global keyboard shortcuts |

The window setup includes integrated keyboard shortcut handling and a confirmation dialog for application exit, implemented through the `showExitDialog` state management pattern.

**Sources:** [composeApp/src/jvmMain/kotlin/main.kt:25-38]()

## Error Handling and Reporting Infrastructure

Dalvikus implements a comprehensive error handling system that captures exceptions across different execution contexts and provides user-friendly reporting mechanisms.

### Global Exception Handling Architecture

```mermaid
flowchart LR
    subgraph "Exception Sources"
        A["Thread Exceptions"]
        B["Coroutine Exceptions"]
        C["UI Exceptions"]
    end
    
    subgraph "Handler Registration"
        D["handleUncaughtExceptions()"]
        E["crtExHandler"]
        F["Thread.setDefaultUncaughtExceptionHandler"]
    end
    
    subgraph "Error Processing"
        G["showErrorDialog()"]
        H["ErrorReportDialog"]
        I["AtomicReference<ErrorReportDialog>"]
    end
    
    subgraph "User Actions"
        J["Report Issue"]
        K["GitHub Issue Creation"]
        L["Close Dialog"]
    end
    
    A --> F
    B --> E
    C --> G
    F --> G
    E --> G
    G --> H
    H --> I
    H --> J
    H --> L
    J --> K
```

The system uses two primary exception handling mechanisms: a `CoroutineExceptionHandler` for coroutine contexts and a global `UncaughtExceptionHandler` for thread-based exceptions.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:45-64]()

### Error Dialog Management

The `ErrorReportDialog` class implements thread-safe singleton behavior using `AtomicReference<ErrorReportDialog>` to prevent multiple error dialogs from appearing simultaneously. The dialog provides:

- Stack trace display with monospaced formatting
- GitHub issue creation with pre-filled template
- Environment information collection
- Thread-safe dialog lifecycle management

The error reporting template includes system information such as app version, OS details, and Java runtime version, automatically extracted from system properties.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/errorreport/ErrorReportDialog.kt:66-187]()

### User Feedback System

The `SnackbarManager` provides non-blocking user feedback through Material Design snackbars:

```mermaid
classDiagram
    class SnackbarManager {
        +SnackbarHostState snackbarHostState
        +Clipboard clipboardManager
        +CoroutineScope coroutineScope
        +SnackbarResources snackbarResources
        +showError(throwable)
        +showMessage(message)
        +showSuccess()
        +showAssembleError(errorLines)
    }
    
    class SnackbarResources {
        +String copy
        +String snackFailed
        +String snackSuccess
        +String snackAssembleError
    }
    
    SnackbarManager --> SnackbarResources
```

Error snackbars include a "Copy" action that places the full stack trace on the system clipboard, enabling users to share detailed error information for debugging purposes.

**Sources:** [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/snackbar/Snackbar.kt:16-67]()

## Language Parser Infrastructure

Dalvikus integrates ANTLR-generated parsers for multiple programming languages, with comprehensive Java language support as a primary component of the decompilation pipeline.

### ANTLR Parser Architecture

The language parsing system is built on ANTLR 4.13.2 and provides structured parsing capabilities for Java source code analysis:

```mermaid
flowchart TD
    subgraph "Parser Generation"
        A["Java20Lexer.g4"]
        B["Java20Parser.g4"]
        C["ANTLR Generator"]
    end
    
    subgraph "Generated Components"
        D["Java20Lexer"]
        E["JavaParser"]
        F["JavaParserBase"]
    end
    
    subgraph "Runtime Components"
        G["CharStream"]
        H["TokenStream"]
        I["ParseTree"]
    end
    
    subgraph "Language Features"
        J["Java 20 Syntax"]
        K["Record Components"]
        L["Modern Java Constructs"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D --> H
    H --> E
    E --> I
    F --> E
    J --> K
    K --> L
    G --> D
```

The `JavaParserBase` class provides custom parsing logic, including specialized handling for Java record components through the `DoLastRecordComponent()` method.

**Sources:** [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java:7-31]()

### Java Language Token System

The Java lexer defines an extensive token vocabulary covering Java 20 language features:

| Token Category | Count | Examples |
|----------------|-------|----------|
| Keywords | 67 | `abstract`, `class`, `record`, `sealed` |
| Literals | 7 | `IntegerLiteral`, `StringLiteral`, `BooleanLiteral` |
| Operators | 45 | `ASSIGN`, `EQUAL`, `INSTANCEOF` |
| Delimiters | 15 | `LPAREN`, `RBRACE`, `SEMICOLON` |

The lexer supports modern Java constructs including sealed classes, records, pattern matching, and text blocks, ensuring comprehensive coverage of contemporary Java syntax.

**Sources:** [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:18-126]()

### Parser Integration Patterns

The language parser infrastructure integrates with the broader Dalvikus architecture through well-defined interfaces:

```mermaid
classDiagram
    class Lexer {
        <<ANTLR Generated>>
        +CharStream input
        +TokenStream getTokenStream()
        +ATN getATN()
    }
    
    class Parser {
        <<ANTLR Generated>>
        +TokenStream input
        +ParserRuleContext getContext()
        +ParseTree parse()
    }
    
    class JavaParserBase {
        +DoLastRecordComponent() boolean
        +getContext() ParserRuleContext
    }
    
    class Java20Lexer {
        +VOCABULARY Vocabulary
        +_ATN ATN
        +tokenNames String[]
    }
    
    Lexer <|-- Java20Lexer
    Parser <|-- JavaParserBase
    Java20Lexer --> Parser : "provides tokens"
```

The parser base classes provide extension points for custom parsing logic while maintaining compatibility with ANTLR's generated code patterns.

**Sources:** [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/JavaParserBase.java:7-31](), [composeApp/src/jvmMain/java/me/lkl/dalvikus/lexer/java/Java20Lexer.java:161-183]()

---

