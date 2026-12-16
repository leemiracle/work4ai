<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/file.ts](src/utils/file.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



OverPy is a high-level language and toolchain for creating Overwatch Workshop game modes. It features a Python-like syntax that enables modern development practices including multiple files, switches, dictionaries, macros, function macros, enums, and built-in JavaScript preprocessing. This overview provides a comprehensive introduction to the OverPy system architecture, key components, and workflow.

For specific information about installation and getting started, see [Installation](#1.1) and [Quick Start](#1.2). For language reference documentation, see [Language Reference](#6).

## System Architecture

OverPy is designed as a complete toolchain for Overwatch Workshop development, bridging the gap between high-level programming concepts and the Workshop's more limited scripting capabilities.

```mermaid
graph TD
    User["User"] --- IDE["VS Code Extension"]
    User --- WebUI["Web Interface"]
    
    IDE --> Compiler["Compiler"]
    IDE --> Decompiler["Decompiler"]
    WebUI --> Compiler
    WebUI --> Decompiler
    
    Compiler --> Workshop["Workshop Code"]
    Workshop --> Decompiler
    Decompiler --> OPYCode["OverPy Code"]
    OPYCode --> Compiler
    
    Compiler -.-> GameSettings["Custom Game Settings"]
    GameSettings -.-> Compiler
    
    Localization["Localization System"] -.-> Compiler
    Localization -.-> Decompiler
    
    subgraph "Core Components"
        Compiler
        Decompiler
        Workshop
        OPYCode
    end
```

Sources: [package.json:2-12](), [README.md:1-9](), [src/extension.ts:49-70]()

The architecture consists of four main components:

1. **Compiler**: Transforms OverPy code into Overwatch Workshop code
2. **Decompiler**: Converts Workshop code back to OverPy code
3. **VS Code Extension**: Provides an IDE with features like syntax highlighting, autocompletion, and documentation
4. **Web Interface**: A browser-based alternative for compilation and decompilation

These components work together to provide a seamless development experience for creating Overwatch Workshop game modes.

## Compilation Pipeline

The OverPy compiler transforms code in several distinct stages:

```mermaid
flowchart TD
    OPYCode["OverPy Source Code"] --> Tokenizer["Tokenizer"]
    Tokenizer --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree (AST)"]
    AST --> AstParser["AST Transformations"]
    AstParser --> AstToWorkshop["Code Generation"]
    AstToWorkshop --> Workshop["Workshop Code"]
    
    GlobalState["Global State"] -.-> Tokenizer
    GlobalState -.-> Parser
    GlobalState -.-> AstParser
    GlobalState -.-> AstToWorkshop
    
    Macros["Macro System"] -.-> Parser
    StringProc["String Processing"] -.-> AstParser
    
    CGSettings["Custom Game Settings"] -.-> AstToWorkshop
    TranslationSys["Translation System"] -.-> AstToWorkshop
```

Sources: [src/compiler/tokenizer.ts:74-228](), [src/compiler/parser.ts:65-484](), [src/compiler/astParser.ts:154-196](), [src/compiler/astToWorkshop.ts:35-93](), [src/compiler/compiler.ts:47-256]()

The compilation process involves:

1. **Tokenization**: Breaking source code into tokens ([`src/compiler/tokenizer.ts`]())
2. **Parsing**: Constructing a syntactical structure from tokens ([`src/compiler/parser.ts`]())
3. **AST Building**: Creating an Abstract Syntax Tree representation
4. **AST Transformation**: Applying optimizations and transformations ([`src/compiler/astParser.ts`]())
5. **Code Generation**: Converting the AST to Workshop code ([`src/compiler/astToWorkshop.ts`]())

The compiler also handles custom game settings, localization, and various optimizations to produce efficient Workshop code.

## Core Components

### Compiler

The compiler is the central component of OverPy, responsible for transforming OverPy code into Overwatch Workshop code. The main compilation entry point is the `compile` function in [`src/compiler/compiler.ts`]().

```mermaid
classDiagram
    class Compiler {
        +compile(content, language, rootPath, mainFileName)
        -tokenize()
        -parseLines()
        -parseAstRules()
        -astRulesToWs()
    }
    
    class Parser {
        +parseLines(lines)
        +parse(tokens)
    }
    
    class AstParser {
        +parseAstRules(rules)
        +parseAst(content)
    }
    
    class AstToWorkshop {
        +astRulesToWs(rules)
        -astRuleConditionToWs(condition)
        -astActionToWs(action, indentLevel)
    }
    
    Compiler --> Parser: uses
    Compiler --> AstParser: uses
    Compiler --> AstToWorkshop: uses
```

Sources: [src/compiler/compiler.ts:47-105](), [src/compiler/parser.ts:65-90](), [src/compiler/astParser.ts:154-196](), [src/compiler/astToWorkshop.ts:35-93]()

The compiler supports various features:

- **Macros**: Text-based and function-style macros for code reuse
- **Multi-file support**: Importing code from multiple files
- **Localization**: Multi-language support
- **Custom Game Settings**: Integration with Workshop game settings

### Decompiler

The decompiler performs the reverse operation, transforming Workshop code back into OverPy code. It parses the Workshop's rule-based structure, extracts variables, conditions, and actions, and reconstructs an equivalent OverPy representation.

The decompiler enables users to:

- Convert existing Workshop game modes to OverPy for further development
- Learn from existing game modes by examining their OverPy representation
- Migrate between Workshop and OverPy formats

### VS Code Extension

The VS Code extension provides a user-friendly interface for working with OverPy. It includes:

```mermaid
graph TD
    Extension["VS Code Extension"] --> Commands["Commands"]
    Extension --> Language["Language Features"]
    
    Commands --> Compile["overpy.compile"]
    Commands --> Decompile["overpy.decompile"]
    Commands --> InsertTemplate["overpy.insertTemplate"]
    
    Language --> Syntax["Syntax Highlighting"]
    Language --> Autocomplete["Autocompletion"]
    Language --> SignatureHelp["Signature Help"]
    Language --> Validation["Validation"]
```

Sources: [src/extension.ts:49-150](), [package.json:122-145]()

Key extension features include:

- **Compilation**: Converting OverPy to Workshop code
- **Decompilation**: Converting Workshop to OverPy code
- **Template Insertion**: Adding a starter template
- **Syntax Highlighting**: Colorizing OverPy code
- **Autocompletion**: Suggesting functions, variables, and keywords
- **Signature Help**: Displaying function parameters

### Web Interface

OverPy also offers a web-based interface for users who prefer a browser environment or don't use VS Code. The web interface provides:

- Online compilation and decompilation
- Easy sharing of code snippets
- Access to OverPy functionality without installation

## Language Features

OverPy provides numerous features that enhance Workshop development:

### Python-like Syntax

OverPy uses a syntax inspired by Python, featuring:

- Indentation-based code blocks
- Familiar control structures (if/elif/else, for, while)
- List comprehensions for array operations
- Intuitive operator syntax

### Modern Programming Constructs

```
# Variables and data structures
globalvar gameStatus = 2
playervar score

# Control flow
if eventPlayer.isHoldingButton(Button.INTERACT):
    eventPlayer.teleport(vect(10, 0, 10))
elif eventPlayer.isDead():
    wait(3)
    respawn()
else:
    createEffect(getAllPlayers(), Effect.SPHERE, Color.RED, eventPlayer.getPosition(), 1)

# Loops
for i in range(10):
    createText(getAllPlayers(), "{} seconds remaining".format(10-i), HudPosition.TOP, i)
    wait(1)
```

Sources: [README.md:79-161]()

OverPy provides structures not natively available in Workshop:

- **Dictionaries**: Key-value mappings
- **Switches**: Efficient value-based control flow
- **Enums**: Named constant groups
- **Macros**: Code reuse through text substitution or functional patterns

### Multi-File Support

OverPy supports importing code from multiple files, enabling:

- Modular code organization
- Code sharing across projects
- Breaking down complex game modes into manageable components

### Localization System

```mermaid
flowchart TD
    OverwatchFiles["Overwatch Game Files"] --> DataTool["Data Extraction"]
    DataTool --> StringsJSON["Localized Strings"]
    
    StringsJSON --> Compiler["OverPy Compiler"]
    StringsJSON --> Decompiler["Workshop Decompiler"]
    
    subgraph "Supported Languages"
        English["en-US"]
        German["de-DE"]
        Spanish["es-ES/es-MX"]
        French["fr-FR"]
        Japanese["ja-JP"]
        Chinese["zh-CN/zh-TW"]
        OtherLangs["...and more"]
    end
    
    Compiler --> SupportedLanguages
    Decompiler --> SupportedLanguages
```

Sources: [package.json:41-74](), [src/compiler/compiler.ts:121-227]()

OverPy supports all in-game languages, allowing developers to:

- Create game modes in their preferred language
- Automatically handle string translations
- Deploy games that work across all language regions

## Workflow

A typical OverPy workflow follows these steps:

```mermaid
graph LR
    CreateFile["Create .opy File"] --> EditCode["Edit OverPy Code"]
    EditCode --> Compile["Compile to Workshop"]
    Compile --> Test["Test in Overwatch"]
    Test --> EditCode
    
    WorkshopCode["Existing Workshop Code"] --> Decompile["Decompile to OverPy"]
    Decompile --> EditCode
```

Sources: [README.md:30-70](), [src/extension.ts:49-150]()

1. **Create**: Start a new .opy file or decompile existing Workshop code
2. **Develop**: Write game logic using OverPy's Python-like syntax
3. **Compile**: Convert OverPy code to Workshop format
4. **Test**: Copy the generated code into Overwatch and test the game mode
5. **Iterate**: Make improvements and repeat the process

## Integration with Overwatch Workshop

OverPy integrates closely with the Overwatch Workshop system, mapping OverPy constructs to Workshop equivalents:

| OverPy Feature | Workshop Equivalent |
| -------------- | ------------------- |
| Variables      | Global/Player Variables |
| Functions      | Workshop Actions/Values |
| Rules          | Workshop Rules |
| Subroutines    | Subroutines |
| Custom Game Settings | Workshop Settings |
| Enums          | Expanded as literal values |
| Switches/Dictionaries | Series of if/else conditions |
| Macros         | Expanded inline |

Sources: [README.md:79-161](), [README.md:331-352]()

This mapping allows OverPy to provide higher-level programming constructs while still generating valid Workshop code that runs efficiently in Overwatch.

## Conclusion

OverPy transforms Overwatch Workshop development through its high-level language features, robust toolchain, and user-friendly interfaces. By bridging the gap between modern programming practices and the Workshop environment, it enables developers to create more complex, maintainable, and feature-rich game modes.

The system's bidirectional transformation capability (OverPy ↔ Workshop) provides flexibility for different development approaches and ensures compatibility with the native Workshop format. The multi-interface support (VS Code and Web) caters to various user preferences and workflows.

For more detailed information about specific aspects of OverPy, refer to the other sections of this documentation.

---

