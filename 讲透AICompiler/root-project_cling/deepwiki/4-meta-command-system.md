<!-- source: DeepWiki mcp.deepwiki.com · repo root-project/cling · page 4 Meta Command System · fetched 2026-11-17 -->

# Meta Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/MetaProcessor/MetaProcessor.h](include/cling/MetaProcessor/MetaProcessor.h)
- [lib/MetaProcessor/MetaParser.cpp](lib/MetaProcessor/MetaParser.cpp)
- [lib/MetaProcessor/MetaProcessor.cpp](lib/MetaProcessor/MetaProcessor.cpp)
- [lib/MetaProcessor/MetaSema.cpp](lib/MetaProcessor/MetaSema.cpp)
- [lib/UserInterface/UserInterface.cpp](lib/UserInterface/UserInterface.cpp)
- [tools/driver/cling.cpp](tools/driver/cling.cpp)

</details>



**Purpose**: The Meta Command System provides an interactive command-line interface for the Cling interpreter. It processes special meta-commands (prefixed with `.` by default) that control interpreter behavior such as loading files, managing libraries, setting options, and introspecting the C++ environment, as distinct from C++ code that is compiled and executed. This system also handles input validation, multi-line continuation, and output redirection.

For information about symbol lookup and AST introspection capabilities used by meta commands, see [Symbol Lookup and Reflection](#4.1). For library loading mechanisms, see [Library Management](#5).

## System Architecture

The Meta Command System consists of four primary components that collaborate to process user input in the REPL:

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["UserInterface<br/>(runInteractively)"]
        TI["TextInput<br/>(readline-like)"]
    end
    
    subgraph "Meta Command Processing"
        MP["MetaProcessor<br/>(process method)"]
        IV["InputValidator<br/>(validate completion)"]
        MPar["MetaParser<br/>(isMetaCommand)"]
        MS["MetaSema<br/>(actOn* methods)"]
    end
    
    subgraph "Interpreter Integration"
        Interp["Interpreter<br/>(process C++ code)"]
        DLM["DynamicLibraryManager<br/>(loadLibrary)"]
    end
    
    UI --> TI
    TI --> MP
    MP --> IV
    MP --> MPar
    MPar --> MS
    MP --> Interp
    MS --> Interp
    MS --> DLM
    
    style MP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MS fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**MetaProcessor Component Relationships**

Sources: [lib/MetaProcessor/MetaProcessor.cpp:286-293](), [lib/UserInterface/UserInterface.cpp:113-116](), [include/cling/MetaProcessor/MetaProcessor.h:33-46]()

| Component | File | Primary Responsibility |
|-----------|------|------------------------|
| `MetaProcessor` | [lib/MetaProcessor/MetaProcessor.cpp]() | Orchestrates input processing, delegates to parser or interpreter |
| `MetaParser` | [lib/MetaProcessor/MetaParser.cpp]() | Lexical analysis and syntax checking of meta commands |
| `MetaSema` | [lib/MetaProcessor/MetaSema.cpp]() | Semantic actions for each meta command (execution logic) |
| `InputValidator` | (included by MetaProcessor) | Validates input completeness for multi-line continuation |
| `UserInterface` | [lib/UserInterface/UserInterface.cpp]() | Interactive REPL loop, history, tab completion |

## Input Processing Flow

The following state machine shows how user input flows through the system:

```mermaid
stateDiagram-v2
    [*] --> ReadInput: "User enters text"
    
    ReadInput --> CheckEmpty: "Got input line"
    CheckEmpty --> ReadInput: "Empty line + in continuation"
    CheckEmpty --> MetaCommandCheck: "Non-empty line"
    
    state "Meta Command Detection" as MetaCommandCheck {
        [*] --> IsMetaSymbol: "Check first char(s)"
        IsMetaSymbol --> ParseCommand: "Starts with '.'"
        IsMetaSymbol --> CppCode: "No meta prefix"
        
        ParseCommand --> DispatchAction: "MetaParser.isCommand"
        DispatchAction --> ExecuteAction: "MetaSema.actOn*"
    }
    
    ExecuteAction --> CheckQuit: "Command executed"
    CppCode --> ValidateInput: "Not a meta command"
    
    state "Input Validation" as ValidateInput {
        [*] --> CheckBalance: "InputValidator.validate"
        CheckBalance --> Complete: "Balanced braces/parens"
        CheckBalance --> Incomplete: "Unbalanced"
    }
    
    Complete --> CompileCode: "kComplete"
    Incomplete --> UpdatePrompt: "kIncomplete"
    UpdatePrompt --> ReadInput: "Add continuation prompt"
    
    CompileCode --> ExecuteCpp: "Interpreter.process"
    ExecuteCpp --> CheckQuit
    
    CheckQuit --> [*]: "Quit requested"
    CheckQuit --> ReadInput: "Continue REPL"
```

**Input Processing State Transitions**

Sources: [lib/MetaProcessor/MetaProcessor.cpp:295-345](), [lib/UserInterface/UserInterface.cpp:148-189](), [lib/MetaProcessor/MetaParser.cpp:95-131]()

## Meta Command Syntax

Meta commands use a configurable prefix (default `.`) followed by a command identifier and optional arguments. The `MetaLexer` tokenizes the input, and `MetaParser` validates syntax.

### Command Recognition Process

```mermaid
graph LR
    Input["Input Line"]
    CheckSymbol["Check Meta Symbol<br/>(default '.')"]
    Tokenize["MetaLexer<br/>(tokenize)"]
    Parse["MetaParser<br/>(parse tokens)"]
    Dispatch["Dispatch to<br/>MetaSema.actOn*"]
    
    Input --> CheckSymbol
    CheckSymbol -->|"Matches"| Tokenize
    CheckSymbol -->|"No match"| CppPath["Pass to Interpreter"]
    Tokenize --> Parse
    Parse --> Dispatch
    
    style CheckSymbol fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Parse fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Meta Symbol Detection and Parsing**

Sources: [lib/MetaProcessor/MetaParser.cpp:28-39](), [lib/MetaProcessor/MetaParser.cpp:104-111]()

The meta symbol is configurable via `InvocationOptions.MetaString` and defaults to `"."`. The `MetaParser` constructor caches tokens for this symbol.

## Available Meta Commands

The following table lists all meta commands implemented in `MetaSema`:

| Command | Syntax | Method | Description |
|---------|--------|--------|-------------|
| `.L` | `.L <file>` | `actOnLCommand` | Load file or library |
| `.x` | `.x <file>[(args)]` | `actOnxCommand` | Execute file as macro with optional arguments |
| `.U` | `.U <file>` | `actOnUCommand` | Unload previously loaded file |
| `.I` | `.I [path]` | `actOnICommand` | Show or add include path |
| `.O` | `.O [0-3]` | `actOnOCommand` | Set/show optimization level |
| `.undo` | `.undo [N]` | `actOnUndoCommand` | Unload last N transactions |
| `.q` | `.q` | `actOnqCommand` | Quit interpreter |
| `.@` | `.@` | `actOnAtCommand` | Cancel multi-line input |
| `.help` or `.?` | `.help` | `actOnhelpCommand` | Display help information |
| `.rawInput` | `.rawInput [0\|1]` | `actOnrawInputCommand` | Toggle raw input mode |
| `.debug` | `.debug [level]` | `actOndebugCommand` | Set debug symbol generation level |
| `.printDebug` | `.printDebug [0\|1]` | `actOnprintDebugCommand` | Toggle debug printing |
| `.dynamicExtensions` | `.dynamicExtensions [0\|1]` | `actOndynamicExtensionsCommand` | Toggle dynamic lookup |
| `.class` | `.class [name]` | `actOnClassCommand` | Show class information |
| `.g` | `.g [var]` | `actOngCommand` | Show global variable information |
| `.files` | `.files` | `actOnfilesCommand` | List included files |
| `.!` | `.! <command>` | `actOnShellCommand` | Execute shell command |
| `.>` | `.> <file>` | `actOnRedirectCommand` | Redirect stdout/stderr |

Sources: [lib/MetaProcessor/MetaSema.cpp:60-503](), [lib/MetaProcessor/MetaParser.cpp:113-131](), [lib/MetaProcessor/MetaSema.cpp:318-402]()

### Command Implementation Pattern

Each meta command follows a consistent pattern:

1. **Parsing** (`MetaParser::is*Command`): Tokenizes and validates command syntax
2. **Semantic Action** (`MetaSema::actOn*Command`): Executes the command logic
3. **Result** (`MetaSema::ActionResult`): Returns `AR_Success` or `AR_Failure`

Example from `.L` command:

```mermaid
sequenceDiagram
    participant MP as MetaParser
    participant MS as MetaSema
    participant I as Interpreter
    participant DLM as DynamicLibraryManager
    
    MP->>MP: isLCommand()
    MP->>MP: consumeAnyStringToken()
    MP->>MS: actOnLCommand(file)
    MS->>MS: actOnUCommand(file)
    Note over MS: Unload if already loaded
    MS->>I: lookupFileOrLibrary(file)
    MS->>I: loadFile(pathname)
    I->>DLM: loadLibrary() or parse file
    MS->>MS: registerUnloadPoint()
    MS-->>MP: AR_Success/AR_Failure
```

**Load Command Execution Sequence**

Sources: [lib/MetaProcessor/MetaParser.cpp:136-153](), [lib/MetaProcessor/MetaSema.cpp:60-85](), [lib/MetaProcessor/MetaSema.cpp:484-502]()

## Input Validation and Multi-Line Continuation

The `InputValidator` determines whether user input is complete or requires continuation by checking for:

- Balanced braces `{}`
- Balanced parentheses `()`
- Balanced brackets `[]`
- Block comments `/* */`
- Backslash-newline continuation `\`

```mermaid
stateDiagram-v2
    [*] --> Validate
    
    state "InputValidator::validate()" as Validate {
        [*] --> CountBraces
        CountBraces --> CountParens
        CountParens --> CheckComments
        CheckComments --> CheckBackslash
        
        CheckBackslash --> kComplete: "All balanced"
        CheckBackslash --> kIncomplete: "Unbalanced"
    }
    
    kComplete --> Reset: "InputValidator::reset()"
    kIncomplete --> UpdateIndent: "getExpectedIndent()"
    
    Reset --> [*]
    UpdateIndent --> [*]: "Return indent count"
```

**Input Validation State Machine**

Sources: [lib/MetaProcessor/MetaProcessor.cpp:302-333](), [lib/MetaProcessor/MetaProcessor.h:39-42]()

When `validate()` returns `InputValidator::kIncomplete`, the `MetaProcessor` returns a positive indent value, which the `UserInterface` uses to display a continuation prompt:

```
[cling]$ if (true) {
[cling]$ ?   int x = 5;
[cling]$ ? }
```

Sources: [lib/UserInterface/UserInterface.cpp:161-174]()

## File Execution: `.x` and `.L` Commands

### `.L` Command: Load File or Library

The `.L` command loads either a C++ source file or a shared library. The system attempts to determine the file type and handle it appropriately.

```mermaid
graph TB
    Start["'.L filename'"]
    Unload["actOnUCommand<br/>(unload if exists)"]
    SavePoint["Save unload point<br/>(getLastTransaction)"]
    Lookup["lookupFileOrLibrary<br/>(resolve path)"]
    Load["Interpreter.loadFile<br/>(allowSharedLib=true)"]
    Register["registerUnloadPoint<br/>(for .U command)"]
    
    Start --> Unload
    Unload --> SavePoint
    SavePoint --> Lookup
    Lookup --> Load
    Load --> Register
    
    Load --> IsSo{{"File type?"}}
    IsSo -->|"Shared library"| LoadLib["DynamicLibraryManager<br/>.loadLibrary()"]
    IsSo -->|"Source file"| ParseFile["Parse and compile"]
    
    style Load fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**File Loading Decision Flow**

Sources: [lib/MetaProcessor/MetaSema.cpp:60-85](), [lib/MetaProcessor/MetaSema.cpp:484-502]()

### `.x` Command: Execute Macro

The `.x` command loads a file and attempts to execute a function matching the filename stem. It supports optional arguments:

```
.x myMacro.C(arg1, arg2)
```

Execution flow:

1. Call `.L` to load the file (creates `Transaction* T`)
2. Generate function name from filename stem using `makeValidCXXIdentifier`
3. Try to call function via `Transaction::containsNamedDecl`
4. If found, execute via `Interpreter::echo` with wrapper call
5. Respect the transaction's optimization level

```mermaid
sequenceDiagram
    participant MP as MetaParser
    participant MS as MetaSema
    participant I as Interpreter
    participant T as Transaction
    
    MP->>MS: actOnxCommand(file, args)
    MS->>MS: actOnLCommand(file, &T)
    Note over MS: File loaded into Transaction T
    MS->>MS: makeValidCXXIdentifier(stem)
    Note over MS: e.g., "my-macro.C" -> "my_macro"
    MS->>T: containsNamedDecl(funcName)
    T-->>MS: found/not found
    alt Function found
        MS->>MS: Get T's OptLevel
        MS->>I: echo("funcName(args)")
        I-->>MS: result
    else Function not found
        MS->>MS: Issue warning
        Note over MS: Falls back to .L behavior
    end
```

**Macro Execution Sequence**

Sources: [lib/MetaProcessor/MetaSema.cpp:119-175](), [lib/MetaProcessor/MetaParser.cpp:269-326]()

The function name is derived from the file stem with these rules:
- If starts with digit, prepend `_`
- Replace non-alphanumeric characters (except `_`) with `_`

## Output Redirection

The `.>` command redirects stdout and/or stderr to files. The syntax supports:

- `.> file` or `.1> file` - redirect stdout
- `.2> file` - redirect stderr
- `.&> file` or `.2>&1` - redirect both streams
- `.>> file` - append mode
- `.>` (no file) - undo last redirection

```mermaid
graph TB
    Input["'.> file'<br/>or variants"]
    Parse["MetaParser<br/>isRedirectCommand"]
    
    Parse --> ParseFD{{"Parse FD"}}
    ParseFD -->|"'2>'"| StdErr["scope = kSTDERR"]
    ParseFD -->|"'1>' or '>'"| StdOut["scope = kSTDOUT"]
    ParseFD -->|"'&>'"| Both["scope = kSTDBOTH"]
    
    StdErr --> CheckAppend
    StdOut --> CheckAppend
    Both --> CheckAppend
    
    CheckAppend{{"'>>' ?"}}
    CheckAppend -->|"Yes"| SetAppend["append = true"]
    CheckAppend -->|"No"| SetTrunc["append = false"]
    
    SetAppend --> SpecialCheck
    SetTrunc --> SpecialCheck
    
    SpecialCheck{{"'&1' or '&2'?"}}
    SpecialCheck -->|"Yes"| SetStdStrm["Add kSTDSTRM flag"]
    SpecialCheck -->|"No"| ParseFile["Parse filename"]
    
    SetStdStrm --> ActOn
    ParseFile --> ActOn["actOnRedirectCommand"]
    
    ActOn --> SetStream["setStdStream"]
    SetStream --> Create["RedirectOutput<br/>.redirect()"]
    
    Create --> Dup["dup() backup FD"]
    Create --> Open["open() new file"]
    Create --> Dup2["dup2() redirect"]
    
    style Parse fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Create fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Output Redirection Processing**

Sources: [lib/MetaProcessor/MetaParser.cpp:179-263](), [lib/MetaProcessor/MetaProcessor.cpp:47-272]()

The `RedirectOutput` class maintains a stack of redirections and uses file descriptor operations:
- `dup()` to backup original stdout/stderr
- `open()` to create/open target file
- `dup2()` to redirect the stream
- `close()` to restore on unredirection

Example redirection stack for `.> out.txt` then `.2> err.txt`:

| Stack Entry | FD | Scope | File |
|-------------|-----|-------|------|
| 1 | 5 (backup of 1) | kSTDOUT | out.txt |
| 2 | 6 (backup of 2) | kSTDERR | err.txt |

Sources: [lib/MetaProcessor/MetaProcessor.cpp:102-272]()

## Unloading and Transaction Management

The `.U` and `.undo` commands support incremental unloading of previously loaded code:

### `.U` Command: Unload File

Unloads a specific file by reverting all transactions up to the unload point registered during `.L`:

```mermaid
graph TB
    Start["'.U filename'"]
    Lookup["lookupFileOrLibrary<br/>(resolve path)"]
    FindFE["FileManager.getFileRef"]
    LookupTx["m_FEToTransaction[FE]"]
    Check{{"Transaction<br/>still exists?"}}
    
    Start --> Lookup
    Lookup --> FindFE
    FindFE --> LookupTx
    LookupTx --> Check
    
    Check -->|"Yes"| RevertLoop["while (lastTx != unloadPoint)"]
    Check -->|"No"| Error["Print error"]
    
    RevertLoop --> Unload1["Interpreter.unload(1)"]
    Unload1 --> RemoveMap["Remove from maps"]
    RemoveMap --> NextTx{{"More to revert?"}}
    NextTx -->|"Yes"| RevertLoop
    NextTx -->|"No"| UnloadLib["DLM.unloadLibrary()"]
    
    style LookupTx fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**File Unloading Process**

The system maintains two maps:
- `m_FEToTransaction`: `FileEntry` → `Transaction*` (unload point)
- `m_TransactionToFE`: `Transaction*` → `FileEntry`

Sources: [lib/MetaProcessor/MetaSema.cpp:190-236](), [lib/MetaProcessor/MetaSema.cpp:484-502]()

### `.undo` Command: Unload Transactions

Unloads the last N transactions directly without file-based tracking:

```cpp
// From MetaSema::actOnUndoCommand
m_Interpreter.unload(N);
```

This delegates to `Interpreter::unload(unsigned)` which reverts AST changes and unloads JIT code.

Sources: [lib/MetaProcessor/MetaSema.cpp:185-188](), [lib/MetaProcessor/MetaParser.cpp:527-539]()

## Integration with Interpreter

The `MetaSema` class has direct access to the `Interpreter` instance and uses it for various operations:

```mermaid
graph LR
    subgraph "MetaSema Actions"
        L[".L command"]
        X[".x command"]
        I[".I command"]
        O[".O command"]
        Debug[".debug command"]
        Class[".class command"]
    end
    
    subgraph "Interpreter Operations"
        LoadFile["loadFile()"]
        Echo["echo()"]
        AddInclude["AddIncludePath()"]
        SetOpt["setDefaultOptLevel()"]
        GetCI["getCI()"]
        Dump["dump()"]
    end
    
    L --> LoadFile
    X --> Echo
    I --> AddInclude
    O --> SetOpt
    Debug --> GetCI
    Class --> Dump
    
    style L fill:#f9f9f9,stroke:#333,stroke-width:2px
    style X fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Meta Commands and Interpreter Methods**

Key integration points:

| Meta Command | Interpreter Method(s) | Purpose |
|--------------|----------------------|---------|
| `.L` | `loadFile()`, `lookupFileOrLibrary()` | Load source or library |
| `.x` | `echo()`, `loadFile()` | Execute macro function |
| `.U` | `unload()`, `getDynamicLibraryManager()` | Unload transactions/libraries |
| `.undo` | `unload(N)` | Revert N transactions |
| `.I` | `AddIncludePath()`, `DumpIncludePath()` | Manage include paths |
| `.O` | `setDefaultOptLevel()`, `getDefaultOptLevel()` | Control optimization |
| `.rawInput` | `enableRawInput()`, `isRawInputEnabled()` | Toggle raw mode |
| `.debug` | `getCI()->getCodeGenOpts()` | Set debug info level |
| `.dynamicExtensions` | `enableDynamicLookup()` | Toggle dynamic lookup |
| `.class` | Display functions via LookupHelper | Introspect classes |

Sources: [lib/MetaProcessor/MetaSema.cpp:60-462]()

## MetaProcessor Process Method

The central method `MetaProcessor::process()` orchestrates all input processing:

```mermaid
graph TB
    Start["process(input_line)"]
    CheckEmpty{{"Empty or<br/>blank line?"}}
    
    Start --> CheckEmpty
    CheckEmpty -->|"Yes"| ReturnIndent["Return expectedIndent"]
    CheckEmpty -->|"No"| CreateParser["MetaParser parser(input_line)"]
    
    CreateParser --> InBlock{{"In block<br/>comment?"}}
    InBlock -->|"Yes"| SkipMeta["Skip meta check"]
    InBlock -->|"No"| CheckMeta["parser.isMetaCommand()"]
    
    CheckMeta --> IsMeta{{"Is meta<br/>command?"}}
    IsMeta -->|"Yes"| ExecuteMeta["Execute via MetaSema"]
    IsMeta -->|"No"| ValidateInput["InputValidator.validate()"]
    
    ExecuteMeta --> CheckQuit{{"Quit<br/>requested?"}}
    CheckQuit -->|"Yes"| ReturnQuit["Return -1"]
    CheckQuit -->|"No"| ReturnIndent
    
    ValidateInput --> IsComplete{{"Complete?"}}
    IsComplete -->|"No"| SetIncomplete["compRes = kMoreInputExpected"]
    IsComplete -->|"Yes"| ProcessCpp["Interpreter.process()"]
    
    SetIncomplete --> ReturnIndent
    ProcessCpp --> ReturnZero["Return 0"]
    
    SkipMeta --> ValidateInput
    
    style CreateParser fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CheckMeta fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**MetaProcessor::process() Control Flow**

Return values:
- `-1`: Quit requested
- `0`: Complete input processed successfully
- `N > 0`: Continuation needed with N spaces of indent

Sources: [lib/MetaProcessor/MetaProcessor.cpp:295-345]()

## Summary

The Meta Command System provides a powerful interactive layer above the C++ interpreter core. It separates interpreter control operations (meta commands) from C++ code compilation, enabling a rich REPL experience with features like:

- File and library loading/unloading
- Optimization level control
- Debug symbol generation
- Output redirection
- Introspection of loaded declarations
- Shell command execution

The architecture cleanly separates concerns:
- **MetaProcessor**: Orchestration and state management
- **MetaParser**: Syntax analysis
- **MetaSema**: Semantic execution
- **InputValidator**: Completion checking
- **UserInterface**: Interactive loop and terminal management

This design enables extensibility (adding new commands requires implementing `is*Command` and `actOn*Command`) while maintaining a consistent user experience across all meta commands.

---

