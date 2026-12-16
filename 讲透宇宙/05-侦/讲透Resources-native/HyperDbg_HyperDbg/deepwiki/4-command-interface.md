<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 4 Command Interface · fetched 2026-11-16 -->

# Command Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hyperdbg/hyperdbg-cli/hyperdbg-cli.cpp](hyperdbg/hyperdbg-cli/hyperdbg-cli.cpp)
- [hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/attach.cpp](hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/attach.cpp)
- [hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/detach.cpp](hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/detach.cpp)
- [hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/switch.cpp](hyperdbg/libhyperdbg/code/debugger/commands/meta-commands/switch.cpp)
- [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp](hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp)
- [hyperdbg/libhyperdbg/header/commands.h](hyperdbg/libhyperdbg/header/commands.h)
- [hyperdbg/libhyperdbg/header/help.h](hyperdbg/libhyperdbg/header/help.h)
- [hyperdbg/libhyperdbg/libhyperdbg.vcxproj](hyperdbg/libhyperdbg/libhyperdbg.vcxproj)
- [hyperdbg/libhyperdbg/libhyperdbg.vcxproj.filters](hyperdbg/libhyperdbg/libhyperdbg.vcxproj.filters)
- [hyperdbg/libhyperdbg/pch.h](hyperdbg/libhyperdbg/pch.h)
- [hyperdbg/tests/command-parser/command-parser-failed-testcases.txt](hyperdbg/tests/command-parser/command-parser-failed-testcases.txt)
- [hyperdbg/tests/command-parser/command-parser-testcases.txt](hyperdbg/tests/command-parser/command-parser-testcases.txt)

</details>



The Command Interface is HyperDbg's primary user interaction layer, responsible for accepting user input, parsing commands, and dispatching them to appropriate handlers. This system handles command tokenization, syntax analysis, local vs. remote routing, and multi-line command support.

**Scope**: This page covers the overall command processing architecture, including parsing, tokenization, and dispatch mechanisms. For specific command categories, see [Meta Commands](#4.3), [Debugging Commands](#4.4), and [Extension Commands](#4.5). For the CLI application main loop, see [CLI Application (hyperdbg-cli)](#4.1). For detailed token processing, see [Command Processing Pipeline](#4.2).

---

## Architecture Overview

The command interface operates in three main stages: input reception, tokenization/parsing, and dispatch. The `hyperdbg-cli` executable provides a REPL (Read-Eval-Print Loop), while `libhyperdbg` contains the core parsing and interpretation logic.

### Command Processing Flow

```mermaid
graph TB
    UserInput["User Input<br/>(hyperdbg-cli)"]
    MultilineCheck["CheckMultilineCommand()<br/>Multi-line Detection"]
    Interpreter["HyperDbgInterpreter()<br/>Main Entry Point"]
    Parser["CommandParser::Parse()<br/>Tokenization"]
    TokenList["vector&lt;CommandToken&gt;<br/>Token List"]
    CommandMap["g_CommandsList<br/>CommandType Map"]
    AttributeCheck["GetCommandAttributes()<br/>Check Routing"]
    
    UserInput --> MultilineCheck
    MultilineCheck -->|"Complete"| Interpreter
    MultilineCheck -->|"Incomplete"| UserInput
    Interpreter --> Parser
    Parser --> TokenList
    TokenList --> CommandMap
    CommandMap --> AttributeCheck
    
    AttributeCheck -->|"Remote VMI"| RemoteVMI["RemoteConnectionSendCommand()"]
    AttributeCheck -->|"Remote Debugger"| RemoteDebugger["KdSendUserInputPacketToDebuggee()"]
    AttributeCheck -->|"Local"| LocalHandler["Iterator->second.CommandFunctionNewParser()"]
    
    RemoteVMI --> Output["Command Execution"]
    RemoteDebugger --> Output
    LocalHandler --> Output
```

**Sources**: [hyperdbg/hyperdbg-cli/hyperdbg-cli.cpp:36-173](), [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:804-1014]()

---

## Command Parser and Tokenization

The `CommandParser` class converts raw input strings into structured tokens, handling comments, string literals, nested brackets, and escaped characters.

### Token Types

Commands are tokenized into one of four types, defined in the `CommandParsingTokenType` enum:

| Token Type | Description | Example |
|------------|-------------|---------|
| `Num` | Hexadecimal or decimal number | `0x1234`, `5678` |
| `String` | Unquoted text (command names, flags) | `!monitor`, `-pid` |
| `StringLiteral` | Quoted strings (preserves spacing) | `"my string"` |
| `BracketString` | Script blocks enclosed in `{}` | `{printf("test");}` |

**Sources**: [hyperdbg/libhyperdbg/header/commands.h:165-177]()

### CommandToken Structure

Each token is represented as a 3-tuple:

```cpp
typedef std::tuple<CommandParsingTokenType, std::string, std::string> CommandToken;
// Element 0: Type (Num, String, StringLiteral, BracketString)
// Element 1: Case-sensitive original text
// Element 2: Lowercase version for case-insensitive matching
```

**Sources**: [hyperdbg/libhyperdbg/header/commands.h:177]()

### Parsing Pipeline

```mermaid
graph LR
    Input["Raw Input String"]
    Scanner["Character Scanner<br/>CommandParser::Parse()"]
    
    CommentRemoval["Comment Removal<br/>// and /* */"]
    QuoteDetection["Quote Detection<br/>Track InQuotes State"]
    BracketTracking["Bracket Tracking<br/>IdxBracket Counter"]
    EscapeHandling["Escape Handling<br/>Backslash Processing"]
    
    Input --> Scanner
    Scanner --> CommentRemoval
    CommentRemoval --> QuoteDetection
    QuoteDetection --> BracketTracking
    BracketTracking --> EscapeHandling
    
    EscapeHandling --> AddToken["AddToken()<br/>AddStringToken()<br/>AddBracketStringToken()"]
    AddToken --> TokenVector["vector&lt;CommandToken&gt;"]
```

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:49-466]()

### Comment Processing

The parser supports two comment styles:

- **Single-line comments**: `// comment text` (terminated by newline or `}`)
- **Multi-line comments**: `/* comment text */`

Comments within `{}` script blocks are preserved and passed to the script engine, while comments outside script blocks are stripped.

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:64-288]()

### Bracket and Quote Handling

The parser maintains state variables to track nesting:

- `InQuotes` (BOOLEAN): Tracks whether currently inside double quotes
- `IdxBracket` (int): Nesting depth of curly brackets `{}`

Escaped characters (`\"`, `\{`, `\}`) are handled by removing the backslash escape sequence.

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:53-55, 291-433]()

---

## Command Registry and Dispatch

Commands are registered in a global map structure that associates command names (lowercase) with their handlers and attributes.

### COMMAND_DETAIL Structure

```cpp
typedef struct _COMMAND_DETAIL {
    CommandFuncTypeParser CommandFunctionNewParser;  // Handler function
    CommandHelpFuncType   CommandHelpFunction;       // Help function
    UINT64                CommandAttrib;             // Routing attributes
} COMMAND_DETAIL;

typedef std::map<std::string, COMMAND_DETAIL> CommandType;
```

**Sources**: [hyperdbg/libhyperdbg/header/commands.h:195-207]()

### Command Attributes

Command attributes control routing and behavior:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `DEBUGGER_COMMAND_ATTRIBUTE_LOCAL_COMMAND_IN_DEBUGGER_MODE` | 0x1 | Execute locally even in debugger mode |
| `DEBUGGER_COMMAND_ATTRIBUTE_EVENT` | 0x2 | Event-related command |
| `DEBUGGER_COMMAND_ATTRIBUTE_LOCAL_COMMAND_IN_REMOTE_CONNECTION` | 0x4 | Execute locally even in VMI remote mode |
| `DEBUGGER_COMMAND_ATTRIBUTE_REPEAT_ON_ENTER` | 0x8 | Repeat when user presses Enter |
| `DEBUGGER_COMMAND_ATTRIBUTE_WONT_STOP_DEBUGGER_AGAIN` | 0x10 | Continue execution after command |
| `DEBUGGER_COMMAND_ATTRIBUTE_HWDBG` | 0x20 | Hardware debugger command |

**Sources**: [hyperdbg/libhyperdbg/header/commands.h:213-218]()

### Dispatch Decision Tree

```mermaid
graph TB
    Start["HyperDbgInterpreter()"]
    GetFirst["Get First Token<br/>FirstCommand = GetLowerStringFromCommandToken()"]
    CheckHelp["Check for .help/.hh<br/>HelpCommand Flag"]
    
    Start --> GetFirst
    GetFirst --> CheckHelp
    
    CheckHelp -->|"Help Request"| ExtractTarget["Extract Target Command<br/>FirstCommand = Tokens.at(1)"]
    CheckHelp -->|"Normal Command"| LookupCmd["g_CommandsList.find(FirstCommand)"]
    ExtractTarget --> LookupCmd
    
    LookupCmd -->|"Not Found"| Error["ShowMessages('couldn't resolve command')"]
    LookupCmd -->|"Found"| CheckRemote["Check Connection State"]
    
    CheckRemote --> IsVMIRemote{"g_IsConnectedToRemoteDebuggee<br/>&& !LOCAL_IN_REMOTE"}
    CheckRemote --> IsDebuggerRemote{"g_IsSerialConnectedToRemoteDebuggee<br/>&& !LOCAL_IN_DEBUGGER"}
    CheckRemote --> IsLocal{"Local Execution"}
    
    IsVMIRemote -->|"Yes"| VMISend["RemoteConnectionSendCommand()<br/>TCP/Named Pipe"]
    IsDebuggerRemote -->|"Yes"| CheckWontStop{"WONT_STOP_DEBUGGER_AGAIN?"}
    IsLocal -->|"Yes"| LocalExec["Iterator->second.CommandFunctionNewParser(Tokens, Command)"]
    
    CheckWontStop -->|"Yes"| KdSendContinue["KdSendUserInputPacketToDebuggee()<br/>TRUE (continue)"]
    CheckWontStop -->|"No"| KdSendPause["KdSendUserInputPacketToDebuggee()<br/>FALSE (pause)"]
    
    VMISend --> Done["Return 2<br/>(Sent to Target)"]
    KdSendContinue --> Done
    KdSendPause --> Done
    LocalExec --> DoneLocal["Return 0<br/>(Success)"]
    Error --> DoneLocal
```

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:859-1004]()

---

## Multi-line Command Support

HyperDbg supports multi-line commands for complex script blocks and long parameter lists. The `CheckMultilineCommand()` function tracks open brackets and quotes across multiple input lines.

### Multi-line State Tracking

Global state variables:
- `g_IsInterpreterOnString`: TRUE when inside a quoted string
- `g_IsInterpreterPreviousCharacterABackSlash`: TRUE after encountering `\`
- `g_InterpreterCountOfOpenCurlyBrackets`: Count of unclosed `{` brackets

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:1136-1221]()

### Multi-line Processing Flow

```mermaid
graph TB
    UserInput["User Presses Enter"]
    CheckML["CheckMultilineCommand(CurrentCommand, Reset)"]
    
    UserInput --> CheckML
    
    CheckML --> ScanChars["Scan Each Character"]
    ScanChars --> QuoteCheck{"Character == '\"'?"}
    QuoteCheck -->|"Yes"| ToggleQuote["Toggle g_IsInterpreterOnString"]
    QuoteCheck -->|"No"| BracketCheck{"Character == '{' or '}'?"}
    
    BracketCheck -->|"'{'"| IncBracket["g_InterpreterCountOfOpenCurlyBrackets++"]
    BracketCheck -->|"'}'"| DecBracket["g_InterpreterCountOfOpenCurlyBrackets--"]
    BracketCheck -->|"Neither"| Continue["Continue Scanning"]
    
    ToggleQuote --> Continue
    IncBracket --> Continue
    DecBracket --> Continue
    
    Continue --> CheckComplete{"Brackets == 0<br/>&& !InString?"}
    CheckComplete -->|"No"| ReturnTrue["Return TRUE<br/>(Need More Input)"]
    CheckComplete -->|"Yes"| ReturnFalse["Return FALSE<br/>(Command Complete)"]
    
    ReturnTrue --> ShowPrompt["Show '> ' Prompt"]
    ReturnFalse --> Execute["Execute Command"]
```

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:1136-1221](), [hyperdbg/hyperdbg-cli/hyperdbg-cli.cpp:82-137]()

---

## Command Initialization and Help System

### InitializeCommandsDictionary()

Commands are registered during debugger initialization by populating `g_CommandsList` with entries mapping command names to their handlers, help functions, and attributes.

**Sources**: Referenced in [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:821]()

### Help Command Processing

When a user enters `.help <command>` or `.hh <command>`, the interpreter:

1. Detects the help request (lines 949-967)
2. Extracts the target command name from `Tokens.at(1)`
3. Looks up the command in `g_CommandsList`
4. Calls `Iterator->second.CommandHelpFunction()` instead of the command handler

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:947-1004]()

---

## Remote vs. Local Execution Routing

### Routing Decision Logic

```mermaid
graph TB
    Command["Parsed Command"]
    GetAttr["CommandAttributes = GetCommandAttributes(FirstCommand)"]
    
    Command --> GetAttr
    
    GetAttr --> CheckVMI{"g_IsConnectedToRemoteDebuggee?"}
    CheckVMI -->|"Yes"| CheckVMILocal{"Attributes &<br/>LOCAL_IN_REMOTE?"}
    CheckVMI -->|"No"| CheckSerial
    
    CheckVMILocal -->|"Yes"| ExecuteLocal["Execute Locally"]
    CheckVMILocal -->|"No"| SendTCP["RemoteConnectionSendCommand()<br/>TCP Socket/Named Pipe"]
    
    CheckSerial{"g_IsSerialConnectedToRemoteDebuggee?"}
    CheckSerial -->|"Yes"| CheckSerialLocal{"Attributes &<br/>LOCAL_IN_DEBUGGER?"}
    CheckSerial -->|"No"| ExecuteLocal
    
    CheckSerialLocal -->|"Yes"| ExecuteLocal
    CheckSerialLocal -->|"No"| SendSerial["KdSendUserInputPacketToDebuggee()<br/>Serial/TCP Packets"]
```

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:886-944]()

### Connection State Variables

- `g_IsConnectedToRemoteDebuggee`: TRUE when connected to VMI mode target over TCP/named pipe
- `g_IsSerialConnectedToRemoteDebuggee`: TRUE when connected to debugger mode target over serial/TCP

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:25-26]()

---

## Command Signature Display

The debugger displays different prompts based on the current mode:

```cpp
HyperDbgShowSignature() {
    if (g_IsConnectedToRemoteDebuggee)
        // "[192.168.1.10:50000] HyperDbg> "
    else if (g_ActiveProcessDebuggingState.IsActive)
        // "1234:5678 (paused) u64HyperDbg> "
    else if (g_IsSerialConnectedToRemoteDebuggee)
        // "0: kHyperDbg> "
    else
        // "HyperDbg> "
}
```

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:1090-1126]()

---

## Testing Infrastructure

HyperDbg includes comprehensive command parser test infrastructure:

### Test Functions

- `HyperDbgTestCommandParser()`: Verifies token count and content match expected values
- `HyperDbgTestCommandParserShowTokens()`: Displays parsed tokens for debugging

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp:716-795]()

### Test Case Format

Test cases in [hyperdbg/tests/command-parser/command-parser-testcases.txt]() follow the format:

```
_____________________________________________________________
command input here
----------------------------------
expected_token_1
----------------------------------
expected_token_2
----------------------------------
...
```

The test suite validates complex scenarios including nested brackets, comments, string literals, and escaped characters.

**Sources**: [hyperdbg/tests/command-parser/command-parser-testcases.txt]()

---

## Key Code Entities Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `HyperDbgInterpreter()` | [interpreter.cpp:804]() | Main command interpretation entry point |
| `CommandParser::Parse()` | [interpreter.cpp:49]() | Tokenizes command string into vector |
| `g_CommandsList` | Global variable | Map of command names to handlers |
| `CommandToken` | [commands.h:177]() | Tuple: (type, original, lowercase) |
| `COMMAND_DETAIL` | [commands.h:195]() | Structure holding handler, help, attributes |
| `CheckMultilineCommand()` | [interpreter.cpp:1136]() | Detects incomplete multi-line commands |
| `GetCommandAttributes()` | Utility function | Retrieves routing attributes for command |
| `RemoteConnectionSendCommand()` | Communication module | Sends command to VMI mode target |
| `KdSendUserInputPacketToDebuggee()` | KD module | Sends command to debugger mode target |

**Sources**: [hyperdbg/libhyperdbg/code/debugger/core/interpreter.cpp](), [hyperdbg/libhyperdbg/header/commands.h]()

---

