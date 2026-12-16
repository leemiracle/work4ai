<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-cert/Yagi · page 8 Output and Display · fetched 2026-11-16 -->

# Output and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yagi/src/print.cc](yagi/src/print.cc)

</details>



This document covers Yagi's sophisticated output formatting and display system that renders decompiled C code with syntax highlighting in IDA Pro. The system translates Ghidra's decompilation output into color-coded text that integrates seamlessly with IDA's user interface conventions.

For information about the core decompilation process that generates the code being formatted, see [Core Decompilation Engine](#3). For details about user interface integration, see [User Interface and Interaction](#4.1).

## Color-Coded C Code Generation

Yagi implements a comprehensive color-coding system that applies IDA Pro's standard color scheme to decompiled C code. The system uses escape sequences to embed color information directly into the output text, allowing IDA to render syntax-highlighted code that matches user expectations.

### IDA Color Code Integration

The color system maps Ghidra's syntax highlighting categories to IDA Pro's predefined color constants. These constants follow IDA's internal color scheme conventions:

| Color Constant | Purpose | IDA Usage |
|---|---|---|
| `COLOR_KEYWORD` | C keywords, operators, punctuation | Reserved words like `if`, `while`, braces |
| `COLOR_IMPNAME` | Imported function names | External library functions |
| `COLOR_DSTR` | String constants | String literals in code |
| `COLOR_DREF` | Variable references | Local and global variable names |
| `COLOR_RPTCMT` | Comments and type information | Code comments and type annotations |

The escape sequence protocol uses special characters to delimit color regions:
- `COLOR_ON` (\1) followed by color code starts coloring
- `COLOR_OFF` (\2) followed by color code ends coloring  
- `COLOR_ESC` (\3) escapes literal \1 and \2 characters
- `COLOR_INV` (\4) inverts foreground/background colors

Sources: [yagi/src/print.cc:7-58]()

### Print Architecture Overview

```mermaid
graph TB
    subgraph "Ghidra Decompiler Output"
        FuncData["Funcdata"]
        PcodeOp["PcodeOp"]
        Varnode["Varnode"]
        Datatype["Datatype"]
    end
    
    subgraph "Yagi Print System"
        IdaPrintCapability["IdaPrintCapability"]
        IdaPrint["IdaPrint"]
        IdaEmit["IdaEmit"]
        EmitColorGuard["EmitColorGuard"]
    end
    
    subgraph "IDA Pro Display"
        ColoredText["Colored C Code"]
        IdaViewer["IDA Custom Viewer"]
    end
    
    FuncData --> IdaPrint
    PcodeOp --> IdaEmit
    Varnode --> IdaEmit
    Datatype --> IdaEmit
    
    IdaPrintCapability --> IdaPrint
    IdaPrint --> IdaEmit
    IdaEmit --> EmitColorGuard
    
    EmitColorGuard --> ColoredText
    ColoredText --> IdaViewer
    
    style IdaPrint fill:#e1f5fe
    style IdaEmit fill:#f3e5f5
    style EmitColorGuard fill:#e8f5e8
```

The print architecture follows a layered design where `IdaPrintCapability` registers the print language, `IdaPrint` serves as the main interface extending Ghidra's `PrintC`, and `IdaEmit` handles the low-level text emission with color codes.

Sources: [yagi/src/print.cc:64-91]()

## Print Language Implementation

### IdaPrintCapability Registration

The `IdaPrintCapability` class registers Yagi's custom C language printer with Ghidra's architecture system. This singleton instance automatically registers itself during static initialization:

```mermaid
graph LR
    StaticInit["Static Initialization"]
    IdaPrintCapability["IdaPrintCapability::inst"]
    ArchRegister["Architecture Registration"]
    BuildLanguage["buildLanguage()"]
    IdaPrint["IdaPrint Instance"]
    
    StaticInit --> IdaPrintCapability
    IdaPrintCapability --> ArchRegister
    ArchRegister --> BuildLanguage
    BuildLanguage --> IdaPrint
    
    style IdaPrintCapability fill:#e1f5fe
```

The capability uses the identifier `"yagi-c-language"` and is not set as the default language, allowing it to coexist with other print languages in the Ghidra ecosystem.

Sources: [yagi/src/print.cc:64-77]()

### IdaPrint Class Structure

The `IdaPrint` class extends Ghidra's `PrintC` to provide IDA-specific formatting. It instantiates an `IdaEmit` object as its emission engine and configures it with appropriate formatting parameters:

| Configuration | Value | Purpose |
|---|---|---|
| Max Line Size | 400 characters | Prevents overly long lines in IDA's display |
| Emission Engine | `IdaEmit` | Handles color-coded text output |
| Language Name | `"yagi-c-language"` | Identifies the print language |

Sources: [yagi/src/print.cc:80-91]()

## Color Application System

### EmitColorGuard RAII Pattern

The color application system uses the RAII (Resource Acquisition Is Initialization) pattern through the `EmitColorGuard` class. This ensures that color codes are properly paired and prevents color bleeding between different syntax elements:

```mermaid
sequenceDiagram
    participant Code as "Calling Code"
    participant Guard as "EmitColorGuard"
    participant Emitter as "IdaEmit"
    participant Output as "Text Output"
    
    Code->>Guard: "EmitColorGuard(emitter, COLOR_KEYWORD)"
    Guard->>Emitter: "startColorTag(COLOR_KEYWORD)"
    Emitter->>Output: "\\1\\x20" 
    Note over Output: Color ON + Keyword Color
    
    Code->>Emitter: "print('if')"
    Emitter->>Output: "if"
    
    Code->>Guard: "~EmitColorGuard()"
    Guard->>Emitter: "endColorTag(COLOR_KEYWORD)"
    Emitter->>Output: "\\2\\x20"
    Note over Output: Color OFF + Keyword Color
```

This pattern guarantees that every color start tag has a corresponding end tag, even if exceptions occur during text emission.

Sources: [yagi/src/print.cc:243-294]()

### Syntax Element Color Mapping

The `EmitColorGuard` constructor maps Ghidra's generic syntax highlighting categories to specific IDA color codes:

```mermaid
graph TB
    subgraph "Ghidra Syntax Categories"
        KeywordColor["keyword_color"]
        CommentColor["comment_color"]
        TypeColor["type_color"]
        FuncnameColor["funcname_color"]
        VarColor["var_color"]
        ConstColor["const_color"]
        ParamColor["param_color"]
        GlobalColor["global_color"]
        NoColor["no_color"]
    end
    
    subgraph "IDA Color Constants"
        ColorKeyword["COLOR_KEYWORD"]
        ColorRptcmt["COLOR_RPTCMT"]
        ColorDefault["COLOR_DEFAULT"]
        ColorDref["COLOR_DREF"]
    end
    
    KeywordColor --> ColorKeyword
    CommentColor --> ColorRptcmt
    TypeColor --> ColorRptcmt
    FuncnameColor --> ColorDefault
    VarColor --> ColorDref
    ConstColor --> ColorKeyword
    ParamColor --> ColorDefault
    GlobalColor --> ColorDefault
    NoColor --> ColorDefault
```

This mapping ensures consistent visual representation across different types of code elements while maintaining compatibility with IDA's color scheme.

Sources: [yagi/src/print.cc:250-288]()

## Specialized Syntax Handling

### Variable and Function Name Processing

The system provides specialized handling for different types of identifiers, particularly imported symbols and string literals:

| Element Type | Detection Method | Color Applied |
|---|---|---|
| Imported Functions | Prefix with `SymbolInfo::IMPORT_PREFIX` | `COLOR_IMPNAME` |
| String Literals | Starts with `"` or `'` | `COLOR_DSTR` |
| Unicode Strings | Starts with `L"` or `L'` | `COLOR_DSTR` |
| Regular Variables | Default case | Based on syntax highlight category |

The import prefix detection strips the prefix before display while applying the appropriate import color, allowing users to distinguish between local and external symbols.

Sources: [yagi/src/print.cc:140-201]()

### C Syntax Token Handling

The `print` method includes special handling for common C syntax tokens, automatically applying keyword coloring to structural elements:

```mermaid
graph LR
    Token["Input Token"]
    Check["Check First Character"]
    Brace1["{"]
    Brace2["}"]
    Semicolon[";"]
    Comma[","]
    Keyword["Apply COLOR_KEYWORD"]
    Default["Use Provided Color"]
    
    Token --> Check
    Check --> Brace1
    Check --> Brace2
    Check --> Semicolon
    Check --> Comma
    Check --> Default
    
    Brace1 --> Keyword
    Brace2 --> Keyword
    Semicolon --> Keyword
    Comma --> Keyword
```

This automatic categorization ensures consistent formatting of structural C elements without requiring explicit classification from the decompiler.

Sources: [yagi/src/print.cc:217-233]()

### Output Integration Flow

```mermaid
sequenceDiagram
    participant Decompiler as "GhidraDecompiler"
    participant PrintLang as "IdaPrint"
    participant Emitter as "IdaEmit"
    participant Guard as "EmitColorGuard"
    participant IDA as "IDA Pro Viewer"
    
    Decompiler->>PrintLang: "Generate C code"
    PrintLang->>Emitter: "tagVariable('myvar', var_color, vn, op)"
    Emitter->>Guard: "EmitColorGuard(COLOR_DREF)"
    Guard->>Emitter: "startColorTag(COLOR_DREF)"
    Emitter->>Emitter: "EmitPrettyPrint::tagVariable()"
    Guard->>Emitter: "endColorTag(COLOR_DREF)"
    Emitter-->>IDA: "\\1\\x0Fmyvar\\2\\x0F"
    IDA->>IDA: "Render colored text"
```

The complete flow demonstrates how decompiled elements flow through the print system to produce color-coded output that IDA Pro can directly display to users.

Sources: [yagi/src/print.cc:137-176](), [yagi/src/print.cc:180-201]()

---

