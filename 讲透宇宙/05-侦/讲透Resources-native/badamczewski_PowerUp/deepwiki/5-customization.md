<!-- source: DeepWiki mcp.deepwiki.com · repo badamczewski/PowerUp · page 5 Customization · fetched 2026-11-16 -->

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/PowerUp.Watcher/WatcherUtils.cs](src/PowerUp.Watcher/WatcherUtils.cs)

</details>



This document describes the various ways to customize PowerUp's behavior across all supported languages. PowerUp provides extensive customization options through comment directives, C# attributes, and command-line parameters. For language-specific implementations, see the respective language support pages ([C# Support](#3.1), [F# Support](#3.2), [Go Support](#3.3), [Rust Support](#3.4), and [C++ Support](#3.5)).

## Overview of Customization Methods

PowerUp offers three primary methods for customizing its behavior:

1. **Comment Directives**: Inline commands in source code prefixed with `//up:` that control PowerUp's behavior
2. **Custom Attributes** (C# only): Special attributes that can be applied to methods and classes
3. **Command Line Options**: Parameters passed when invoking PowerUp from the terminal

```mermaid
flowchart TD
    subgraph "Customization Methods"
        direction TB
        CD["Comment Directives\n//up:xxx"] --> CompOpt["CompilationOptions"]
        CA["Custom Attributes\n[AttributeName]"] --> CompOpt
        CMD["Command Line Options\n-parameter value"] --> CompOpt
    end
    
    CompOpt --> Watchers["Language Watchers"]
    Watchers --> Output["Output Generation"]
    
    subgraph "Output Features"
        direction TB
        ShowGuides["Jump Guides"]
        ASMDocs["Assembly Documentation"]
        SourceMaps["Source Code Maps"]
        Diff["Diff View"]
        Addr["Address Formatting"]
    end
    
    Output --> "Output Features"
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:92-106](), [README.md:47-68]()

## Comment Directives

Comment directives are the most universal customization method, supported by all languages in PowerUp. They use a simple syntax: `//up:commandName [argumentName = value]`.

### Common Comment Directives

The following comment directives are supported across most languages:

| Directive | Description | Arguments | Example |
|-----------|-------------|-----------|---------|
| `//up:showGuides` | Enables jump guides in ASM output | None | `//up:showGuides` |
| `//up:showASMDocs` | Turns on ASM code documentation | `offset` (optional) | `//up:showASMDocs offset = 40` |
| `//up:showCode` | Shows source code maps | None | `//up:showCode` |
| `//up:diff` | Creates side-by-side diff of methods | `source`, `target` | `//up:diff source=Method1, target=Method2` |
| `//up:shortAddr` | Uses short address lines in output | `by` (optional) | `//up:shortAddr by=3` |

```mermaid
classDiagram
    class "WatcherUtils" {
        +upCommands: UpCommand[]
        +SetCommandOptions(string, CompilationOptions): CompilationOptions
        +ProcessCommandOptions(string): CompilationOptions
        -ParseCommandArgument(List~Token~, ref int, string): string
    }
    
    class "UpCommand" {
        +Name: string
        +Description: string
        +Args: string[]
        +Create(string, string): UpCommand
        +Create(string, string, string[]): UpCommand
    }
    
    class "CompilationOptions" {
        +ShowGuides: bool
        +ShowASMDocumentation: bool
        +ASMDocumentationOffset: int
        +ShortAddresses: bool
        +AddressesCutByLength: int
        +OptimizationLevel: int
        +ShowSourceMaps: bool
        +SimpleNames: bool
        +RelativeAddresses: bool
        +Diff: bool
        +DiffSource: string
        +DiffTarget: string
    }
    
    "WatcherUtils" -- "UpCommand" : defines
    "WatcherUtils" --> "CompilationOptions" : configures
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:92-106](), [src/PowerUp.Watcher/WatcherUtils.cs:221-226]()

### Directive Processing Flow

Each language-specific watcher processes comment directives in source code and translates them into compilation options:

```mermaid
sequenceDiagram
    participant "Source Code" as SC
    participant "WatcherUtils" as WU
    participant "CompilationOptions" as CO
    participant "Language Watcher" as LW
    participant "Output" as Out
    
    SC->>WU: Contains //up: directives
    WU->>WU: Tokenize source code
    WU->>WU: Parse tokens for directives
    WU->>CO: Set appropriate options
    LW->>WU: Call SetCommandOptions
    WU->>LW: Return updated options
    LW->>LW: Apply options during processing
    LW->>Out: Generate customized output
```

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Language-Specific Directives

Different languages support various subsets of directives:

### C# and F# Directives

| Directive | Description |
|-----------|-------------|
| `//up:showGuides` | Enables jump guides in ASM outputs |
| `//up:showASMDocs` | Turns on ASM code documentation |
| `//up:showASMDocs offset = {X\|auto}` | Controls documentation position |
| `//up:simpleNames` | Simplifies compiler-generated names |
| `//up:showCode` | Shows source code maps |
| `//up:relativeAddr` | Makes instruction addresses start from zero |
| `//up:diff source={X}, target={Y}` | Creates side-by-side diff of methods |

### Rust-Specific Directives

Rust supports additional optimization controls:

| Directive | Description |
|-----------|-------------|
| `//up:optimization level = {X}` | Sets compilation optimization level |

Sources: [README.md:58-66](), [README.md:76-87](), [README.md:113-120]()

## Custom Attributes (C# Only)

C# provides additional customization through attributes. These attributes can be applied to methods and classes:

| Attribute | Target | Description |
|-----------|--------|-------------|
| `[Bench]` | Method | Benchmarks source code (method must have no arguments) |
| `[Run]` | Method | Runs source code (method must have no arguments) |
| `[ShowGuides]` | Any | Enables jump guides in ASM outputs |
| `[ShowASMDocs]` | Any | Turns on ASM code documentation |
| `[ShowASMDocs(offset=X)]` | Any | Controls position of documentation |
| `[ShortAddr]` | Any | Enables short address lines in output |
| `[ShortAddr(by=X)]` | Any | Controls address shortening level |

```mermaid
flowchart LR
    subgraph "C# Code"
        direction TB
        CA["[Bench]\npublic void MyBenchmark() {...}"]
        CA2["[ShowASMDocs]\npublic void MyMethod() {...}"]
        CA3["[Run]\npublic void Main() {...}"]
    end
    
    CA --> CW["CSharpWatcher"]
    CA2 --> CW
    CA3 --> CW
    
    subgraph "Processing"
        direction TB
        CW --> CR["Code Rewriter"]
        CR --> CC["CSharpCodeCompiler"]
        CC --> JD["JITDecompiler"]
    end
    
    subgraph "Results"
        direction TB
        JD --> BM["Benchmark Results"]
        JD --> EX["Execution Results"]
        JD --> AD["Assembly with Docs"]
    end
```

Sources: [README.md:47-57]()

## Using Helper Functions

When using the `[Run]` attribute, you can utilize the `Print(X)` function to output values:

```csharp
[Run]
public void TestMethod()
{
    int result = Calculate(42);
    Print(result); // Outputs the value to the console
}
```

Note that due to limitations with C# attributes, certain features remain exclusively available as comment-level directives.

Sources: [README.md:52]()

## Command Line Options

PowerUp's command-line interface allows for passing customization options when launching the watcher:

```mermaid
flowchart TD
    CMD["PowerUp.Watcher.exe"] --> CS["-cs inputFile outputASM outputIL"]
    CMD --> FS["-fs inputFile outputASM outputIL"]
    CMD --> GO["-go inputFile outputASM"]
    CMD --> RS["-rs inputFile outputASM"]
    CMD --> CPP["-cpp inputFile outputASM"]
    
    subgraph "Multi-compiler example"
        direction TB
        MC["PowerUp.Watcher.exe -rs file.rs out.asm -go file.go out.asm -cs file.cs out.asm out.il"]
    end
```

The command-line interface supports running multiple language watchers simultaneously, each with its own input and output files.

Sources: [README.md:24-32]()

## Customization Implementation Details

The `WatcherUtils` class is responsible for parsing and applying customization options from comment directives:

1. `ProcessCommandOptions(string code)` - Creates a new CompilationOptions instance and processes comment directives
2. `SetCommandOptions(string code, CompilationOptions options)` - Parses code for directives and updates options accordingly
3. `upCommands` - Array defining supported comment directives

The parsing process:
1. Tokenizes the source code
2. Searches for tokens matching `up:` directives
3. Processes arguments associated with directives
4. Updates the CompilationOptions instance

For diff functionality, `FindDiffMethods` locates methods specified in the diff directive to enable side-by-side comparison.

Sources: [src/PowerUp.Watcher/WatcherUtils.cs:92-132](), [src/PowerUp.Watcher/WatcherUtils.cs:221-359]()

## Notes on Compatibility

- Comment directives work across all supported languages
- C# attributes only work in C# code
- Some customization options may be language-specific
- Command line options work universally but with language-specific flags

The customization system is designed to be flexible and extensible, allowing for future additions of new directives and attributes as PowerUp evolves.

---

