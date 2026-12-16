# Page: Overview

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

# Page: Installation

# Installation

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



This page provides detailed instructions for installing and configuring OverPy, a high-level language for the Overwatch Workshop with a Python-like syntax. OverPy helps you code game modes using modern development practices and includes both a compiler and decompiler for Workshop code. For information about how to use OverPy after installation, see [Quick Start](#1.2).

## Installation Methods

OverPy can be installed in two primary ways:

1. **VS Code Extension** (recommended) - Provides a complete development environment with syntax highlighting, autocompletion, and compiler integration
2. **Web Interface** - Allows quick conversion between OverPy and Workshop code without installation

```mermaid
flowchart LR
    User([User])

    subgraph "Installation Options"
        VSCode["VS Code Extension"]
        Web["Web Interface"]
    end

    User -->|"Install"| VSCode
    User -->|"No installation\nrequired"| Web

    VSCode -->|"Provides"| IDE["Complete IDE\n- Syntax highlighting\n- Autocompletion\n- Documentation\n- Compilation/Decompilation"]
    Web -->|"Provides"| Demo["Basic Functionality\n- Conversion between\n  OverPy and Workshop"]
```

Sources: [README.md:1-16](), [README.md:31-38]()

## VS Code Extension Installation

Follow these steps to install the VS Code extension:

1. **Download and install VS Code** from https://code.visualstudio.com/download if you don't have it already
2. **Install the OverPy extension** through the Extensions marketplace:
   - Click the Extensions button in the sidebar (or press `Ctrl+Shift+X`)
   - Search for "overpy"
   - Click the Install button

```mermaid
flowchart TD
    Start([Start]) --> InstallVSCode["Install Visual Studio Code"]
    InstallVSCode --> OpenExtensions["Open Extensions Marketplace\n(Ctrl+Shift+X)"]
    OpenExtensions --> SearchOverPy["Search for 'overpy'"]
    SearchOverPy --> InstallExt["Install OverPy Extension"]
    InstallExt --> End([End])
```

Sources: [README.md:31-38](), [extension.ts:1-47]()

### Windows Configuration

If you're using Windows, ensure file extensions are visible:

1. Configure Windows to [show file extensions](https://www.howtogeek.com/205086/beginner-how-to-make-windows-show-file-extensions/)
2. This ensures you can properly save files with the `.opy` extension

Sources: [README.md:38-39]()

## Creating Your First OverPy File

After installing the extension, you can create and save your first OverPy file:

1. Create a new file in VS Code (File -> New Text File or `Ctrl+N`)
2. Save the file with an `.opy` extension (File -> Save or `Ctrl+S`)
3. Insert a template (Press `Ctrl+Shift+P`, type "overpy", select "Insert Template")
4. Save the file again to compile the code to Workshop

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant Extension as "OverPy Extension"
    participant Compiler
    
    User->>VSCode: Create new file (Ctrl+N)
    User->>VSCode: Save file as .opy (Ctrl+S)
    User->>VSCode: Open Command Palette (Ctrl+Shift+P)
    User->>Extension: Run "Insert Template" command
    Extension->>VSCode: Insert template code
    User->>VSCode: Save file (Ctrl+S)
    VSCode->>Extension: Trigger "compileOnSave" event
    Extension->>Compiler: Compile .opy to Workshop code
    Compiler->>Extension: Return compiled code
    Extension->>User: Show success message & element count
```

Sources: [README.md:39-55](), [extension.ts:96-139]()

## Extension Configuration

The OverPy extension provides several configuration options:

| Setting | Description | Default |
|---------|-------------|---------|
| `overpy.workshopLanguage` | Language for compilation/decompilation | `en-US` |
| `overpy.compileOnSave` | Auto-compile when saving | `true` |
| `overpy.onlySaveOnMainFile` | Only compile when saving main file | `false` |
| `overpy.addTemplateOnNewFile` | Insert template on new file creation | `false` |
| `overpy.showElementCountOnCompile` | Show element count after compilation | `true` |

To change these settings:
1. Open VS Code settings (File -> Preferences -> Settings)
2. Search for "overpy"
3. Modify the settings as needed

```mermaid
graph TD
    Settings["VS Code Settings"] --> Language["workshopLanguage\nControls language used\nfor compilation/decompilation"]
    Settings --> CompileOnSave["compileOnSave\nEnables automatic\ncompilation when saving"]
    Settings --> MainFile["onlySaveOnMainFile\nOnly compile when\nsaving main file"]
    Settings --> Template["addTemplateOnNewFile\nAuto-insert template\non new file"]
    Settings --> ElementCount["showElementCountOnCompile\nShow element count\nafter compilation"]
```

Sources: [package.json:37-96](), [extension.ts:141-143]()

## Importing Existing Workshop Gamemodes

You can convert existing Workshop codes to OverPy:

1. Copy the Workshop code from Overwatch using the "copy settings" button
2. Create a new `.opy` file in VS Code
3. Open the Command Palette (`Ctrl+Shift+P`)
4. Type "overpy" and select "Decompile"
5. The decompiled code will be copied to your clipboard and can be pasted into the editor

```mermaid
flowchart LR
    subgraph "Overwatch"
        WorkshopGamemode["Workshop Gamemode"]
        CopyButton["Copy Settings Button"]
    end

    subgraph "VS Code"
        VSCodeFile[".opy File"]
        Decompile["Decompile Command"]
        OverPyCode["OverPy Code"]
    end

    WorkshopGamemode --> CopyButton
    CopyButton -->|"Copy code"| Decompile
    Decompile -->|"Convert"| OverPyCode
    OverPyCode -->|"Paste into"| VSCodeFile
```

Sources: [README.md:59-71](), [extension.ts:71-94]()

## Web Interface Usage

If you don't want to install anything, you can use the web interface:

1. Visit https://zezombye.github.io/overpy/demo
2. Use the web interface to compile or decompile code

This is useful for quick conversions but lacks the advanced features of the VS Code extension like syntax highlighting and autocompletion.

Sources: [README.md:16]()

## Installation for Developers

If you want to develop the OverPy extension or build it from source:

1. Clone the repository: `git clone https://github.com/Zezombye/overpy`
2. Install dependencies: `npm install`
3. Build in development mode: `npm run dev`
4. Build standalone version: `npm run package`
5. Build VS Code extension package: `vsce package`

```mermaid
flowchart TD
    Clone["git clone repository"] --> Install["npm install"]
    Install --> DevBuild["npm run dev\n(Development build)"]
    Install --> Package["npm run package\n(Build standalone library)"]
    Install --> VSIX["vsce package\n(Build VS Code extension)"]
```

Sources: [README.md:24-29](), [package.json:191-207]()

## Installation Components

The following diagram shows the core components of OverPy when installed:

```mermaid
graph TD
    User([User]) --- IDE[VS Code with OverPy Extension]
    
    subgraph "OverPy Environment"
        Extension["VS Code Extension\n(out/extension.js)"]
        StandaloneLib["OverPy Standalone Library\n(overpy_standalone.js)"]
        SyntaxHighlighting["Syntax Highlighting\n(syntaxes/overpy.tmLanguage.json)"]
        AutoCompletion["Autocompletion\n(Powered by astParser, keywords,\nfunctions, actions, values)"]
    end
    
    IDE --> Extension
    Extension --> StandaloneLib
    Extension --> SyntaxHighlighting
    Extension --> AutoCompletion
    
    StandaloneLib -->|"Provides"| Compiler[Compiler]
    StandaloneLib -->|"Provides"| Decompiler[Decompiler]
```

Sources: [package.json:29-36](), [package.json:97-161](), [autocomplete.ts:1-55]()

## System Requirements

- **VS Code**: Version 1.89.0 or higher
- **Operating Systems**: Windows, macOS, Linux
- **Supported Languages**: Multiple in-game languages (13 languages including English, Spanish, French, German, etc.)

Sources: [package.json:12-14](), [package.json:41-74]()

## Troubleshooting

If you encounter issues with the installation:

1. **Extension Not Working**: Make sure you have the correct VS Code version (1.89.0+)
2. **Language Issues**: If unable to paste code into Overwatch, check your workshop language setting
3. **File Extension Issues**: Ensure files have the `.opy` extension (not `.opy.txt`)
4. **Compilation Errors**: Review warnings which may indicate issues in your code

Sources: [README.md:57-58](), [README.md:73-74](), [extension.ts:131-138]()

By following these instructions, you should be able to successfully install and configure OverPy for Overwatch Workshop development.

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This guide provides instructions for getting started with OverPy, a high-level language for the Overwatch Workshop with Python-like syntax. It covers installation, basic usage, and the key workflows of compiling OverPy code to Workshop code and decompiling Workshop code to OverPy.

For more detailed information about the compiler architecture, see [Compiler Architecture](#2). For comprehensive language syntax, refer to [Language Reference](#6).

## Installation and Setup Workflow

```mermaid
flowchart TD
    Install["Install VS Code"] --> ExtInstall["Install OverPy Extension"]
    ExtInstall --> CreateFile["Create .opy file"]
    CreateFile --> InsertTemplate["Execute overpy.insertTemplate command"]
    InsertTemplate --> EditFile["Edit code"]
    EditFile --> SaveFile["Save file (triggers compile() function)"]
    SaveFile --> PasteCode["Paste Workshop code into Overwatch"]
```

Sources: [README.md:31-37](), [src/extension.ts:49-64]()

1. Download and install VS Code
2. Install the OverPy extension from the VS Code marketplace
3. Create a new file with a `.opy` extension
4. Press Ctrl+Shift+P, type "overpy", and select "Insert Template"
5. Edit the template code as needed
6. Save the file (Ctrl+S) to automatically compile it
7. Copy the generated Workshop code and paste it into Overwatch

## Core Components and System Architecture

```mermaid
graph TD
    subgraph "OverPy System"
        Compiler["Compiler\ncompile()"]
        Decompiler["Decompiler\ndecompileAllRules()"]
        VSCodeExt["VS Code Extension\nextension.ts"]
        WebDemo["Web Demo\ndemo.html"]
    end
    
    VSCodeExt --> Compiler
    VSCodeExt --> Decompiler
    WebDemo --> Compiler
    WebDemo --> Decompiler
    
    OPYCode["OverPy Code (.opy)"] --> Compiler
    Compiler --> WSCode["Workshop Code"]
    WSCode --> Decompiler
    Decompiler --> OPYCode
```

Sources: [src/extension.ts:7-10](), [demo.html:345-408]()

OverPy consists of four main components:
- **Compiler**: Converts OverPy code to Workshop code
- **Decompiler**: Converts Workshop code to OverPy code
- **VS Code Extension**: Provides IDE integration and user commands
- **Web Demo**: Browser-based interface for testing OverPy

## OverPy Code Structure

```mermaid
graph TD
    OPYFile["OverPy File (.opy)"] --> Directives["Compiler Directives\n#!include, #!define, etc."]
    OPYFile --> Settings["settings {...}"]
    OPYFile --> GlobalVars["globalvar declarations"]
    OPYFile --> PlayerVars["playervar declarations"]
    OPYFile --> Macros["macro definitions"]
    OPYFile --> Rules["rule declarations"]
    OPYFile --> Subroutines["def declarations"]
    
    Rules --> RuleAnnotations["@Event, @Condition, etc."]
    Rules --> RuleActions["Action statements"]
```

Sources: [README.md:75-149](), [src/extension.ts:13-47]()

A typical OverPy file can contain:

1. **Compiler Directives**: Commands that control the compiler behavior (e.g., `#!include`, `#!define`)
2. **Settings**: Custom game settings defined with the `settings` keyword
3. **Variables**: Global and player variables declared with `globalvar` and `playervar`
4. **Macros**: Custom functions or constants defined with `macro`
5. **Rules**: Game logic defined with the `rule` keyword and annotations
6. **Subroutines**: Reusable blocks of code defined with `def`

## Basic Rule Structure

Rules are the primary building blocks of OverPy code and consist of:
- Rule name in quotes
- Event annotation (`@Event`) defining when the rule activates
- Optional condition annotations (`@Condition`)
- Actions to execute when the rule is triggered

Example:

```
rule "Teleport player on pressing interact":
    @Event eachPlayer
    @Condition eventPlayer.isHoldingButton(Button.INTERACT)
    eventPlayer.teleport(eventPlayer.getEyePosition() + eventPlayer.getFacingDirection()*5)
    eventPlayer.startForcingPosition(eventPlayer.getPosition(), false)
    wait()
    eventPlayer.stopForcingPosition()
```

Sources: [src/extension.ts:35-42](), [README.md:84-101]()

## Basic Syntax Elements

### Variables

OverPy supports both global and player variables:

```
globalvar gameStatus 2  # Declare a global variable with index 2
playervar score         # Declare a player variable (index is automatic)

# You can also initialize variables directly
globalvar spawnLocation = vect(10, 0, 10)
```

Sources: [README.md:127-131](), [src/utils/varNames.ts:94-138]()

### Functions

OverPy functions follow these patterns:

```
# Standard functions (camelCased)
setMatchTime(3600)

# Member functions (functions that operate on a player)
eventPlayer.cancelPrimaryAction()

# Enums for constants
eventPlayer.startForcingHero(Hero.ANA)
```

Sources: [README.md:136-149](), [src/data/opy/keywords.ts:17-255]()

### Control Structures

```
# If statement
if A == 1:
    B = 2
elif A == 2:
    B = 3
else:
    B = 4

# While loop
while A == 1:
    B = 2
    wait()

# For loop
for i in range(1, 5, 2):
    B.append(i)
```

Sources: [README.md:379-419]()

## Compilation Pipeline

```mermaid
flowchart LR
    OPYCode["OverPy Code"] --> TokenizeFunc["tokenize()"]
    TokenizeFunc --> Tokens["Tokens"]
    Tokens --> ParseLinesFunc["parseLines()"]
    ParseLinesFunc --> AstLines["AST Lines"]
    AstLines --> ParseAstFunc["parseAst()"]
    ParseAstFunc --> ProcessedAst["Processed AST"]
    ProcessedAst --> AstToWSFunc["astToWS()"]
    AstToWSFunc --> WSCode["Workshop Code"]
```

Sources: [src/extension.ts:96-131](), [src/utils/compilation.ts:1-179]()

When you save an OverPy file, the extension:
1. Calls the `compile()` function from the compiler
2. Tokenizes the code with `tokenize()`
3. Parses tokens into an Abstract Syntax Tree (AST) with `parseLines()`
4. Processes the AST with `parseAst()`
5. Converts the processed AST to Workshop code with `astToWS()`
6. Copies the resulting code to your clipboard

## Decompilation Workflow

```mermaid
flowchart LR
    WSCode["Workshop Code"] --> DecompileFunc["decompileAllRules()"]
    DecompileFunc --> ParsedSettings["Parsed Settings"]
    DecompileFunc --> ParsedVariables["Parsed Variables"]
    DecompileFunc --> ParsedRules["Parsed Rules"]
    ParsedSettings --> AstToOPYFunc["astToOpy()"]
    ParsedVariables --> AstToOPYFunc
    ParsedRules --> AstToOPYFunc
    AstToOPYFunc --> OPYCode["OverPy Code"]
```

Sources: [src/extension.ts:71-94]()

To decompile Workshop code:
1. Copy the code from Overwatch
2. In VS Code, press Ctrl+Shift+P, type "overpy", and select "Decompile"
3. The extension calls `decompileAllRules()` which:
   - Parses Workshop settings, variables, and rules
   - Converts them to an internal representation
   - Uses `astToOpy()` to generate OverPy code

## Workshop Settings

You can include custom game settings using the `settings` keyword:

```
settings {
    "main": {
        "description": "Some awesome game mode"
    },
    "gamemodes": {
        "skirmish": {
            "enabledMaps": [
                "workshopIsland"
            ]
        },
        "general": {
            "heroLimit": "off",
            "respawnTime%": 30
        }
    }
}
```

You can also put settings in a .json file and import it with `settings "gamesettings.opy.json"`.

Sources: [README.md:333-356](), [src/utils/compilation.ts:34-98]()

## Using the Web Demo

```mermaid
graph TD
    Demo["demo.html"] --> LeftPanel["Workshop Text Area"]
    Demo --> MiddlePanel["OverPy Editor\n(CodeMirror)"]
    Demo --> RightPanel["Compiled Output"]
    
    LeftPanel --> DecompileBtn["Decompile Button\ndemoDecompile()"]
    DecompileBtn --> MiddlePanel
    
    MiddlePanel --> CompileBtn["Compile Button\ndemoCompile()"]
    CompileBtn --> RightPanel
    
    LanguageSelect["Language Selector"] --> CompileBtn
    LanguageSelect --> DecompileBtn
```

Sources: [demo.html:67-109](), [demo.html:345-408]()

The web demo provides a simple interface for testing OverPy:
1. Left panel: Paste Workshop code for decompilation
2. Middle panel: Write or edit OverPy code
3. Right panel: View the compiled Workshop code
4. Language selector: Choose the Overwatch language for translation

To use the web demo, visit: https://zezombye.github.io/overpy/demo

## Advanced Features

### Macros

Macros are a powerful way to create reusable code patterns:

```
macro BOSS_HP = 1000 + getNumberOfPlayers() * 300

macro Player.heal(self, amount):
    self.setHealth(self.getHealth() + amount)
```

Sources: [README.md:577-608](), [src/tests/astMacros.opy:1-62]()

### String Formatting

OverPy uses Python-like string formatting:

```
print("Position of {}: {}".format(eventPlayer, eventPlayer.getPosition()))
```

The Workshop limits strings to 128 characters and 3 placeholders, but OverPy automatically splits strings that exceed these limits.

Sources: [README.md:456-472](), [src/extension.ts:45-46]()

### Textures and Colors

OverPy provides support for Overwatch textures and colors:

```
# Using the #!setupTags directive enables special text formatting
#!setupTags

print("<fgFF0000FF>Red text</fg>")  # Red text
print("<TXC0000000002DD21>")        # Mouse cursor texture
```

Sources: [README.md:484-502](), [src/data/opy/textures.ts:1-146]()

## Next Steps

After getting familiar with the basics, explore these advanced topics:

- [Compiler Architecture](#2) - Understand how OverPy compiles your code
- [Language Reference](#6) - Learn all OverPy syntax and features
- [Advanced Topics](#10) - Discover debugging techniques and optimization strategies

For help and feedback, join the discord: https://workshop.codes/discord

---

# Page: Compiler Architecture

# Compiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



The OverPy compiler architecture defines how the system transforms Python-like code into Overwatch Workshop code. This document explains the core components of the compiler and how they interact to convert OverPy code to Workshop format. For information about how to use OverPy, see [Quick Start](#1.2).

## Overview

The OverPy compiler transforms source code through a series of well-defined stages, following a traditional compiler design pattern but specialized for Overwatch Workshop code generation. The compiler converts human-readable OverPy syntax into a format that can be directly used in the Overwatch Workshop editor.

```mermaid
flowchart LR
    Source["OverPy Source Code"] --> Tokenizer
    Tokenizer --> Parser
    Parser --> AST["Abstract Syntax Tree"]
    AST --> AstParser["AST Transformations"]
    AstParser --> CodeGen["Code Generation"]
    CodeGen --> Output["Workshop Code"]
```

Sources: [src/compiler/compiler.ts:47-69](). [src/compiler/tokenizer.ts:74-627](). [src/compiler/parser.ts:65-485](). [src/compiler/astParser.ts:154-332](). [src/compiler/astToWorkshop.ts:35-93]().

## Compilation Pipeline

The compilation process consists of five main stages:

1. **Tokenization**: Breaks the source code into tokens, handling comments, strings, and preprocessor directives
2. **Parsing**: Converts tokens into an abstract syntax tree (AST)
3. **AST Transformation**: Applies semantic analysis and transformations to the AST
4. **Code Generation**: Converts the AST into Workshop code format
5. **Output**: Produces the final Workshop code that can be pasted into Overwatch

```mermaid
flowchart TD
    Input["OverPy Source Code"] --> PreProcess["Preprocessor
    - Handle #!directives
    - Process imports
    - Setup translations"]
    
    PreProcess --> Tokenize["Tokenizer
    - Break code into tokens
    - Handle logical lines
    - Process macros"]
    
    Tokenize --> Parse["Parser
    - Process tokens into AST
    - Handle variable declarations
    - Process rule structures"]
    
    Parse --> AstTransform["AST Transformer
    - Apply semantic analysis
    - Transform control structures
    - Handle annotations"]
    
    AstTransform --> CodeGen["Code Generator
    - Convert AST to Workshop format
    - Apply optimizations
    - Format output"]
    
    CodeGen --> Output["Workshop Code"]
```

Sources: [src/compiler/compiler.ts:47-317](). [src/globalVars.ts:245-296]().

### Initialization and State Management

The compiler maintains global state during compilation, which is initialized at the start of the process:

```mermaid
flowchart LR
    subgraph "Compiler State"
        Variables["Variables
        - Global/Player vars
        - Subroutines"]
        
        TranslationState["Translation State
        - Languages
        - Translated strings"]
        
        Macros["Macros & Constants
        - Preprocessor macros
        - AST macros"]
        
        Optimizations["Optimization Settings
        - Enable optimization
        - Size optimization"]
        
        FileTracking["File Tracking
        - File stack
        - Imported files"]
    end
```

Sources: [src/globalVars.ts:245-296](). [src/compiler/compiler.ts:71-179]().

## Core Components

### Tokenizer

The tokenizer breaks down the OverPy source code into a series of tokens that can be processed by the parser. It handles:

- Splitting code into logical lines
- Processing string literals
- Identifying operators and keywords
- Handling comments
- Processing preprocessor directives
- Resolving macros

```mermaid
flowchart TD
    Content["Source Code Content"] --> Tokenize["tokenize()"]
    Tokenize --> LogicalLines["Logical Lines"]
    
    subgraph "Token Processing"
        HandleDirectives["Process #! directives"]
        HandleMacros["Resolve macros"]
        HandleStrings["Process string literals"]
        HandleComments["Handle comments"]
        GroupByIndent["Group by indentation"]
    end
    
    Tokenize --> HandleDirectives
    HandleDirectives --> HandleMacros
    HandleMacros --> HandleStrings
    HandleStrings --> HandleComments
    HandleComments --> GroupByIndent
    
    GroupByIndent --> Token["Token Objects
    {text, fileStack}"]
```

Sources: [src/compiler/tokenizer.ts:74-627](). [src/compiler/tokenizer.ts:28-68]().

### Parser

The parser converts token streams into an abstract syntax tree (AST) that represents the semantic structure of the code. It handles:

- Rule definitions
- Variable declarations
- Expressions and operators
- Control flow structures
- Function calls
- Custom game settings

```mermaid
flowchart TD
    LogicalLines["Logical Lines"] --> ParseLines["parseLines()"]
    ParseLines --> AST["Abstract Syntax Tree"]
    
    subgraph "Parsing Steps"
        HandleDirectives["Process directives"]
        HandleDeclarations["Parse declarations"]
        HandleRules["Parse rules"]
        ParseExpressions["Parse expressions"]
        HandleControlFlow["Handle control flow"]
    end
    
    ParseLines --> HandleDirectives
    HandleDirectives --> HandleDeclarations
    HandleDeclarations --> HandleRules
    HandleRules --> ParseExpressions
    ParseExpressions --> HandleControlFlow
    
    HandleControlFlow --> AstNode["AST Nodes"]
```

Sources: [src/compiler/parser.ts:65-485](). [src/compiler/parser.ts:549-603]().

### AST Parser

The AST Parser applies transformations to the AST, performing semantic analysis and optimizations. It handles:

- Rule annotations (@Event, @Condition, etc.)
- Type checking
- Control flow transformations
- Macro expansion
- Optimization passes

```mermaid
flowchart TD
    AST["AST from Parser"] --> ParseAstRules["parseAstRules()"]
    ParseAstRules --> TransformedAST["Transformed AST"]
    
    subgraph "AST Transformation"
        ProcessAnnotations["Process annotations"]
        ExpandMacros["Expand macros"]
        TypeCheck["Type checking"]
        TransformControlFlow["Transform control flow"]
        ApplyOptimizations["Apply optimizations"]
    end
    
    ParseAstRules --> ProcessAnnotations
    ProcessAnnotations --> ExpandMacros
    ExpandMacros --> TypeCheck
    TypeCheck --> TransformControlFlow
    TransformControlFlow --> ApplyOptimizations
    
    ApplyOptimizations --> CompletedAst["Optimized AST"]
```

Sources: [src/compiler/astParser.ts:154-332](). [src/compiler/astParser.ts:334-396]().

### AST to Workshop Converter

The final stage converts the transformed AST into Overwatch Workshop code. It handles:

- Rule generation
- Condition generation
- Action generation
- Variable references
- String formatting
- Workshop syntax formatting

```mermaid
flowchart TD
    TransformedAST["Transformed AST"] --> AstRulesToWs["astRulesToWs()"]
    AstRulesToWs --> WorkshopCode["Workshop Code"]
    
    subgraph "Code Generation"
        GenerateRules["Generate rule headers"]
        GenerateConditions["Generate rule conditions"]
        GenerateActions["Generate rule actions"]
        FormatOutput["Format Workshop output"]
    end
    
    AstRulesToWs --> GenerateRules
    GenerateRules --> GenerateConditions
    GenerateConditions --> GenerateActions
    GenerateActions --> FormatOutput
    
    FormatOutput --> CompiledRules["Compiled Rules"]
```

Sources: [src/compiler/astToWorkshop.ts:35-93](). [src/compiler/astToWorkshop.ts:196-617]().

## Abstract Syntax Tree Structure

The AST is the core data structure in the compiler. Each node in the AST represents a language construct and is implemented as an instance of the `Ast` class.

```mermaid
classDiagram
    class Ast {
        +string name
        +Ast[] args
        +Ast[] children
        +Type type
        +number numValue
        +FileStackMember[] fileStack
        +Record~string,any~ ruleAttributes
        +boolean wasParsed
        +boolean doNotOptimize
        +string? originalName
        +Ast? parent
        +Type? expectedType
        +string? comment
        +boolean isDisabled
        +number[] clientSideReevaluatedArgIndexes
        +clone() Ast
    }
    
    Ast --> Ast : parent
    Ast --> "0..*" Ast : args
    Ast --> "0..*" Ast : children
```

Sources: [src/utils/ast.ts:42-131]().

### AST Node Types

AST nodes represent different code constructs:

| Node Category | Examples | Purpose |
|---------------|----------|---------|
| Rules | `__rule__`, `__def__` | Represents Workshop rules or subroutines |
| Control Flow | `__if__`, `__for__`, `__while__` | Represents control flow structures |
| Operators | `__add__`, `__equals__`, `__and__` | Represents operators like +, ==, and |
| Values | `__number__`, `__array__`, `__hero__` | Represents literals or values |
| Variables | `__globalVar__`, `__playerVar__` | Represents variable references |
| Actions | `wait`, `createEffect`, `teleport` | Represents Workshop actions |

Sources: [src/compiler/parser.ts:202-216](). [src/utils/ast.ts:42-131]().

## Key Transformations

### Macro Processing

Macros allow for code reuse and are processed during the tokenization and AST parsing stages:

```mermaid
flowchart TD
    subgraph "Macro Types"
        TextMacros["Text Macros
        #!define"]
        
        AstMacros["AST Macros
        macro keyword"]
        
        Constants["Constants
        macro NAME = VALUE"]
    end
    
    TextMacros --> TokenizerProcess["Processed during tokenization"]
    AstMacros --> AstProcess["Processed during AST parsing"]
    Constants --> CompileProcess["Processed during compilation"]
    
    TokenizerProcess --> ReplacedText["Text replacement"]
    AstProcess --> MacroExpansion["AST node expansion"]
    CompileProcess --> ConstantInlining["Constant inlining"]
```

Sources: [src/compiler/tokenizer.ts:160-393](). [src/compiler/parser.ts:123-144](). [src/compiler/astParser.ts:154-332]().

### Rule Transformations

Rules are transformed from OverPy syntax to Workshop syntax:

```mermaid
flowchart TD
    OpyRule["OverPy Rule 
    rule 'name':
      @Event ...
      @Condition ...
      actions..."] --> Parser["Rule Parser"]
    
    Parser --> AstRule["AST Rule"]
    
    AstRule --> AstToWs["AST to Workshop"]
    
    AstToWs --> WsRule["Workshop Rule
    rule('name') {
      event { ... }
      conditions { ... }
      actions { ... }
    }"]
```

Sources: [src/compiler/parser.ts:201-217](). [src/compiler/astToWorkshop.ts:35-93]().

### Type System

OverPy employs a type system to ensure type safety and provide better error messages:

```mermaid
flowchart TD
    subgraph "Basic Types"
        Number["Number"]
        String["String"]
        Boolean["Boolean"]
        Vector["Vector"]
        Array["Array"]
        Hero["Hero"]
        Team["Team"]
    end
    
    subgraph "Type Checking"
        TypeChecker["Type Checker"]
        TypeCoercion["Type Coercion"]
        TypeError["Type Error"]
    end
    
    AstNode["AST Node"] --> TypeChecker
    TypeChecker --> IsTypeValid{"Is type valid?"}
    IsTypeValid -- Yes --> ValidAst["Valid AST"]
    IsTypeValid -- No --> TypeCoercion
    TypeCoercion --> CanCoerce{"Can coerce?"}
    CanCoerce -- Yes --> CoercedAst["Coerced AST"]
    CanCoerce -- No --> TypeError
```

Sources: [src/utils/types.ts](). [src/compiler/astParser.ts:334-396]().

## Optimizations

The compiler applies various optimizations to reduce the element count and improve performance:

```mermaid
flowchart TD
    subgraph "Optimization Types"
        ConstantFolding["Constant Folding"]
        DeadCodeElimination["Dead Code Elimination"]
        ValueReplacement["Value Replacement"]
        StringOptimization["String Optimization"]
    end
    
    AST["AST"] --> OptimizationEnabled{"Optimization Enabled?"}
    OptimizationEnabled -- Yes --> ApplyOptimizations["Apply Optimizations"]
    OptimizationEnabled -- No --> SkipOptimizations["Skip Optimizations"]
    
    ApplyOptimizations --> ConstantFolding
    ConstantFolding --> DeadCodeElimination
    DeadCodeElimination --> ValueReplacement
    ValueReplacement --> StringOptimization
    
    StringOptimization --> OptimizedAST["Optimized AST"]
    SkipOptimizations --> UnoptimizedAST["Unoptimized AST"]
```

Sources: [src/compiler/compiler.ts:92-394](). [src/globalVars.ts:103-105](). [src/compiler/astToWorkshop.ts:116-130]().

## Translation System

OverPy supports multiple languages through its translation system:

```mermaid
flowchart TD
    subgraph "Translation Setup"
        TranslationDirective["#!translations directive"]
        TranslationFunc["_() function"]
        StringModifier["t string modifier"]
    end
    
    TranslationDirective --> SetupTranslation["Setup Translation"]
    SetupTranslation --> InitLanguages["Initialize Languages"]
    
    InitLanguages --> Compile["Compile With Translations"]
    
    Compile --> GeneratePoFiles["Generate .po Files"]
    GeneratePoFiles --> ImportPoFiles["Import Translated Strings"]
    
    ImportPoFiles --> TranslatedOutput["Translated Output"]
```

Sources: [src/compiler/compiler.ts:122-226](). [src/compiler/translations.ts](). [src/globalVars.ts:191-207]().

## Complete Compilation Pipeline

The following diagram shows the complete compilation pipeline from OverPy code to Workshop code:

```mermaid
flowchart TD
    Input["OverPy Code"] --> Compiler["compile()"]
    
    subgraph "Compilation Process"
        ResetState["Reset Global State"]
        ParseMainFile["Parse Main File"]
        SetupTranslation["Setup Translation"]
        Tokenization["Tokenize Content"]
        Parsing["Parse Tokens to AST"]
        RuleTransformation["Transform Rules AST"]
        OptimizeAST["Optimize AST"]
        GenerateWorkshop["Generate Workshop Code"]
    end
    
    Compiler --> ResetState
    ResetState --> ParseMainFile
    ParseMainFile --> SetupTranslation
    SetupTranslation --> Tokenization
    Tokenization --> Parsing
    Parsing --> RuleTransformation
    RuleTransformation --> OptimizeAST
    OptimizeAST --> GenerateWorkshop
    
    GenerateWorkshop --> Result["Compilation Result"]
```

Sources: [src/compiler/compiler.ts:47-317]().

## Conclusion

The OverPy compiler architecture follows a well-structured design that enables efficient transformation from OverPy code to Overwatch Workshop code. By using a multi-stage pipeline with tokenization, parsing, AST transformation, and code generation, it provides a powerful and flexible system for developing Overwatch game modes.

The compiler's modular design allows for easy extension and maintenance, while its optimization capabilities help developers create complex game modes within the Workshop's element limits.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



The OverPy Compilation Pipeline transforms source code written in the OverPy language into Overwatch Workshop code. This document explains the various stages of compilation, from initial tokenization to final code generation. For information about the overall compiler architecture, see [Compiler Architecture](#2).

## Pipeline Overview

The OverPy compiler processes source code through several distinct stages, each transforming the code into a different representation until it reaches the final Workshop format.

```mermaid
flowchart TB
    OPYCode["OverPy Source Code"] --> Tokenizer["Tokenizer"]
    Tokenizer --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree (AST)"]
    AST --> AstParser["AST Parser/Transformer"]
    AstParser --> AstToWorkshop["Code Generation"]
    AstToWorkshop --> Workshop["Workshop Code"]

    GlobalVars["Global Variables/State"] -.-> Tokenizer
    GlobalVars -.-> Parser
    GlobalVars -.-> AstParser
    GlobalVars -.-> AstToWorkshop

    Preprocessing["Preprocessing Directives"] -.-> Tokenizer
    Macros["Macro System"] -.-> Parser
    StringProcessing["String Processing"] -.-> AstParser
    
    CustomGameSettings["Custom Game Settings"] -.-> AstToWorkshop
    TranslationSystem["Translation System"] -.-> AstToWorkshop
```

Sources: [src/compiler/compiler.ts:47-290](), [src/globalVars.ts:245-298]()

## 1. Tokenization

The first stage of compilation is tokenization, where the raw source code text is converted into a sequence of tokens. A token is the smallest unit of meaning in the language, such as keywords, identifiers, operators, and literals.

### Tokenization Process

```mermaid
flowchart TB
    SourceCode["Source Code"] --> PreprocessingCheck["Check for Preprocessing\nDirectives"]
    PreprocessingCheck -->|"#! directive found"| ProcessDirective["Process Directive"]
    ProcessDirective --> ContinueTokenizing
    PreprocessingCheck -->|"No directive"| ContinueTokenizing["Continue Tokenizing"]
    
    ContinueTokenizing --> HandleToken["Handle Token Type"]
    HandleToken -->|"String literal"| ProcessString["Process String"]
    HandleToken -->|"Number"| ProcessNumber["Process Number"]
    HandleToken -->|"Symbol"| ProcessSymbol["Process Symbol"]
    HandleToken -->|"Whitespace"| ProcessWhitespace["Process Whitespace"]
    HandleToken -->|"Comment"| ProcessComment["Process Comment"]
    HandleToken -->|"Newline"| NewLogicalLine["Create New Logical Line"]
    
    ProcessString --> AddToken["Add Token to Current Line"]
    ProcessNumber --> AddToken
    ProcessSymbol --> AddToken
    ProcessComment --> AddToken
    
    AddToken --> MoveToNextChar["Move to Next Character"]
    ProcessWhitespace --> MoveToNextChar
    NewLogicalLine --> MoveToNextChar
    
    MoveToNextChar --> EndOfSource{"End of\nSource?"}
    EndOfSource -->|"Yes"| TokenizedCode["Tokenized Code"]
    EndOfSource -->|"No"| ContinueTokenizing
```

Sources: [src/compiler/tokenizer.ts:74-770]()

The tokenizer produces an array of `LogicalLine` objects, each containing an array of `Token` objects and an indentation level. The tokenizer also handles:

- **Preprocessing directives**: Special commands like `#!define`, `#!mainFile`, `#!include` that are processed before the main compilation
- **Macro expansion**: Replacing macro calls with their definitions
- **String literals**: Processing quoted text while preserving escape sequences
- **Comments**: Handling single-line comments
- **Continuation lines**: Processing lines ending with backslashes

### Key Classes

- `Token`: Represents a single token with its text content and file location
- `LogicalLine`: Represents a line of code with its indentation level and tokens

Sources: [src/compiler/tokenizer.ts:28-68]()

## 2. Parsing

After tokenization, the parser converts the sequence of tokens into an Abstract Syntax Tree (AST). The AST is a hierarchical representation of the syntactic structure of the code, where each node represents a language construct.

### Parsing Process

```mermaid
flowchart TB
    TokenizedCode["Tokenized Code"] --> IterateLines["Iterate Through Lines"]
    IterateLines --> CheckDirective["Check Line Type"]
    
    CheckDirective -->|"Variable directive"| ParseVariableDeclaration["Parse Variable Declaration"]
    CheckDirective -->|"Macro directive"| ParseMacroDefinition["Parse Macro Definition"]
    CheckDirective -->|"Settings directive"| ParseSettings["Parse Custom Game Settings"]
    CheckDirective -->|"Annotation"| ParseAnnotation["Parse Annotation"]
    CheckDirective -->|"Control structure"| ParseControlStructure["Parse Control Structure"]
    CheckDirective -->|"Expression"| ParseExpression["Parse Expression"]
    
    ParseVariableDeclaration --> AddToResult["Add to AST Result"]
    ParseMacroDefinition --> AddToResult
    ParseSettings --> AddToResult
    ParseAnnotation --> AddToResult
    ParseControlStructure --> AddToResult
    ParseExpression --> AddToResult
    
    AddToResult --> MoreLines{"More\nLines?"}
    MoreLines -->|"Yes"| IterateLines
    MoreLines -->|"No"| ASTResult["AST Result"]
    
    subgraph "Expression Parsing"
        ParseExpression --> CheckOperators["Check for Operators"]
        CheckOperators -->|"Found operator"| SplitByOperator["Split by Operator"]
        SplitByOperator --> RecursiveParse["Recursively Parse Operands"]
        CheckOperators -->|"No operator"| ParsePrimaryExpr["Parse Primary Expression"]
        ParsePrimaryExpr --> HandledByType{"Type?"}
        HandledByType -->|"Literal"| CreateLiteralNode["Create Literal Node"]
        HandledByType -->|"Variable"| CreateVariableNode["Create Variable Node"]
        HandledByType -->|"Function call"| ParseFunctionCall["Parse Function Call"]
        RecursiveParse --> CreateOperatorNode["Create Operator Node"]
    end
```

Sources: [src/compiler/parser.ts:65-484](), [src/compiler/parser.ts:505-603]()

The parser handles various language constructs, including:

- **Variable declarations**: `globalvar`, `playervar`, `subroutine`
- **Macro definitions**: `macro`
- **Custom game settings**: `settings`
- **Directives**: Annotations like `@Condition`, `@Name`, etc.
- **Control structures**: `rule`, `if`, `else`, `for`, `while`, etc.
- **Expressions**: Mathematical expressions, function calls, etc.

The parser also takes care of operator precedence, allowing complex expressions to be evaluated correctly.

### Abstract Syntax Tree

The result of parsing is an Abstract Syntax Tree (AST), where:

- Each node represents a programming construct (expression, statement, etc.)
- Leaf nodes represent values like variables, literals, etc.
- Internal nodes represent operations, control flow, etc.
- The structure of the tree reflects the structure of the code

### Key Class

- `Ast`: Represents a node in the AST with a name, arguments, children nodes, and type information

Sources: [src/utils/ast.ts:42-131]()

## 3. AST Transformation

After the initial AST is created, it goes through various transformations to prepare it for code generation. This stage handles rule attributes, annotations, macro expansion, and other transformations.

### AST Transformation Process

```mermaid
flowchart TB
    ASTInput["AST Input"] --> ParseRules["Parse AST Rules"]
    ParseRules --> ResolveRuleMacros["Resolve Macros"]
    ResolveRuleMacros --> ProcessAnnotations["Process Annotations"]
    ProcessAnnotations --> ProcessRuleAttributes["Process Rule Attributes"]
    ProcessRuleAttributes --> ParseConditions["Parse Rule Conditions"]
    ParseConditions --> ParseChildren["Parse Rule Children"]
    ParseChildren --> TransformedAST["Transformed AST"]
    
    subgraph "AST Node Parsing"
        ParseASTNode["Parse AST Node"] --> SkipCheck["Skip for Literals/Constants?"]
        SkipCheck -->|"Yes"| ReturnNode["Return Node"]
        SkipCheck -->|"No"| CheckMacro["Check if Macro"]
        CheckMacro -->|"Yes"| ExpandMacro["Expand Macro"]
        CheckMacro -->|"No"| ParseArgs["Parse Arguments"]
        ParseArgs --> CheckSpecialForms["Check for Special Forms"]
        CheckSpecialForms -->|"Yes"| HandleSpecialForm["Handle Special Form"]
        CheckSpecialForms -->|"No"| ProcessChildren["Process Children"]
        ProcessChildren --> ReturnProcessed["Return Processed Node"]
        ExpandMacro --> ReturnProcessed
        HandleSpecialForm --> ReturnProcessed
    end
```

Sources: [src/compiler/astParser.ts:154-332](), [src/compiler/astParser.ts:334-564]()

The AST transformation stage:

- Resolves macros in the AST
- Processes annotations like `@Name`, `@Condition`, etc.
- Sets rule attributes like event type, team, player, etc.
- Parses rule conditions
- Type checks and validates expressions
- Performs some optimizations

### Key Functions

- `parseAstRules`: Transforms a list of AST rules by processing annotations and rule attributes
- `parseAst`: Transforms an AST node by checking types, expanding macros, and more

Sources: [src/compiler/astParser.ts:154-332](), [src/compiler/astParser.ts:334-564]()

## 4. Code Generation

The final stage of the compilation pipeline is code generation, where the transformed AST is converted into Overwatch Workshop code.

### Code Generation Process

```mermaid
flowchart TB
    TransformedAST["Transformed AST"] --> ProcessRules["Process Rules"]
    ProcessRules --> ForEachRule["For Each Rule"]
    ForEachRule --> GenerateRuleHeader["Generate Rule Header"]
    GenerateRuleHeader --> GenerateRuleEvent["Generate Event Section"]
    GenerateRuleEvent --> CheckConditions{"Has\nConditions?"}
    CheckConditions -->|"Yes"| GenerateConditions["Generate Conditions Section"]
    CheckConditions -->|"No"| CheckActions
    GenerateConditions --> CheckActions{"Has\nActions?"}
    CheckActions -->|"Yes"| GenerateActions["Generate Actions Section"]
    CheckActions -->|"No"| CompleteRule
    GenerateActions --> CompleteRule["Complete Rule"]
    CompleteRule --> MoreRules{"More\nRules?"}
    MoreRules -->|"Yes"| ForEachRule
    MoreRules -->|"No"| CombineRules["Combine Rules"]
    CombineRules --> AddSettings["Add Custom Game Settings"]
    AddSettings --> AddVariables["Add Variables Section"]
    AddVariables --> AddSubroutines["Add Subroutines Section"]
    AddSubroutines --> FinalWorkshopCode["Final Workshop Code"]
    
    subgraph "AST to Workshop Conversion"
        AstToWs["astToWs Function"] --> CheckNodeType{"Node Type?"}
        CheckNodeType -->|"Variable"| GenerateVariable["Generate Variable Reference"]
        CheckNodeType -->|"String"| GenerateString["Generate String Literal"]
        CheckNodeType -->|"Number"| GenerateNumber["Generate Number Literal"]
        CheckNodeType -->|"Function Call"| GenerateFunction["Generate Function Call"]
        CheckNodeType -->|"Operator"| GenerateOperator["Generate Operator Expression"]
    end
```

Sources: [src/compiler/astToWorkshop.ts:35-92](), [src/compiler/astToWorkshop.ts:197-595]()

The code generation stage:

- Processes each rule in the AST
- Generates rule headers with names
- Generates event sections with event types, teams, and players
- Generates condition sections based on rule conditions
- Generates action sections with all rule actions
- Adds custom game settings, variables, and subroutines
- Counts elements and checks limits
- Performs final optimizations

### Workshop Code Structure

The generated Workshop code has the following structure:

```
[Custom Game Settings]

[Variables]

[Subroutines]

[Rules]
```

Each rule follows this structure:

```
rule ("[Rule Name]") {
    event {
        [Event Type];
        [Event Team];  // Optional
        [Event Player];  // Optional
    }
    
    conditions {
        [Condition 1];
        [Condition 2];
        // ...
    }
    
    actions {
        [Action 1];
        [Action 2];
        // ...
    }
}
```

Sources: [src/compiler/compiler.ts:292-349](), [src/compiler/astToWorkshop.ts:35-92]()

## Global State and Compilation Environment

Throughout the compilation process, global state is maintained to track variables, constants, subroutines, and other information. This state is shared across all stages of the pipeline.

```mermaid
graph TD
    subgraph "Global Compilation State"
        GlobalVars["Global Variables"]
        PlayerVars["Player Variables"]
        Subroutines["Subroutines"]
        MacroDefinitions["Macro Definitions"]
        EnumMembers["Enum Members"]
        TranslationSettings["Translation Settings"]
        Optimizations["Optimization Settings"]
        FileStack["File Stack"]
        ElementCount["Element Count"]
    end
    
    Tokenizer -->|"Updates"| GlobalVars
    Tokenizer -->|"Updates"| MacroDefinitions
    Tokenizer -->|"Updates"| FileStack
    Tokenizer -->|"Updates"| Optimizations
    Tokenizer -->|"Updates"| TranslationSettings
    
    Parser -->|"Updates"| GlobalVars
    Parser -->|"Updates"| PlayerVars
    Parser -->|"Updates"| Subroutines
    Parser -->|"Updates"| EnumMembers
    
    AstParser -->|"References"| GlobalVars
    AstParser -->|"References"| PlayerVars
    AstParser -->|"References"| Subroutines
    AstParser -->|"References"| MacroDefinitions
    AstParser -->|"References"| EnumMembers
    
    CodeGenerator -->|"References"| GlobalVars
    CodeGenerator -->|"References"| PlayerVars
    CodeGenerator -->|"References"| Subroutines
    CodeGenerator -->|"References"| TranslationSettings
    CodeGenerator -->|"Updates"| ElementCount
```

Sources: [src/globalVars.ts:40-201](), [src/globalVars.ts:245-298]()

Key global state components include:

- **Variables**: Global and player variables used in the code
- **Subroutines**: Defined subroutines
- **Macros**: Macro definitions for text substitution
- **Enum Members**: Enum constants defined in the code
- **File Stack**: Track the current file and position for error reporting
- **Element Count**: Track the number of Workshop elements used
- **Optimization Settings**: Control which optimizations are applied
- **Translation Settings**: Languages and settings for internationalization

This global state is reset at the beginning of each compilation and updated throughout the process.

## Optimizations

The OverPy compiler performs various optimizations to reduce the element count and improve performance.

### Key Optimizations

1. **Constant Folding**: Evaluating constant expressions at compile time
2. **Dead Code Elimination**: Removing code that will never execute
3. **Size Optimizations**:
   - Replacing `0` with `false` or `null` when possible
   - Replacing `1` with `true` when possible
   - Special optimizations using game state values
4. **String Optimizations**: Processing and optimizing string literals
5. **Array Optimizations**: Optimizing array operations and access
6. **AST-level Optimizations**: Simplifying expressions in the AST

### Controlling Optimizations

Optimizations can be controlled using preprocessing directives:

- `#!disableOptimizations`: Disables all optimizations
- `#!optimizeForSize`: Prioritizes element count reduction over runtime performance
- `#!replace0ByCapturePercentage`, `#!replace0ByIsMatchComplete`, etc.: Special optimizations for specific gamemodes

Sources: [src/compiler/tokenizer.ts:162-241](), [src/data/opy/preprocessing.ts:58-124]()

## Conclusion

The OverPy Compilation Pipeline transforms OverPy source code into Overwatch Workshop code through a series of stages: tokenization, parsing, AST transformation, and code generation. Each stage builds upon the previous one, gradually transforming the code from a text-based format to the final Workshop representation.

The pipeline is designed to be flexible, supporting various language features like macros, annotations, rule conditions, and more. It also includes optimizations to reduce element count and improve performance.

For information on specific language features, see [Language Reference](#6).

---

# Page: AST Processing

# AST Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/functions/__doWhile__.ts](src/compiler/functions/__doWhile__.ts)
- [src/compiler/functions/__if__.ts](src/compiler/functions/__if__.ts)
- [src/compiler/functions/__rule__.ts](src/compiler/functions/__rule__.ts)
- [src/compiler/functions/continue.ts](src/compiler/functions/continue.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/actions.ts](src/data/actions.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/decompiler/astToOpy.ts](src/decompiler/astToOpy.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/tests/decompiler/results/mysteryUltimates.opy](src/tests/decompiler/results/mysteryUltimates.opy)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



This document details the Abstract Syntax Tree (AST) processing system in OverPy, describing how code is transformed from parsed tokens into AST nodes, how these nodes are processed, and how transformations are applied before final code generation. For information about the initial tokenization process, see [Compilation Pipeline](#2.1). For how strings are processed in AST nodes, see [String Processing](#2.3).

## Overview

The AST processing system is the core of OverPy's compilation pipeline, responsible for converting tokenized OverPy code into a structured tree representation that can be easily manipulated, optimized, and eventually translated to Overwatch Workshop code.

```mermaid
flowchart TD
    subgraph "AST Processing"
        tokens[/"Tokenized Code"/] --> Parser["Parser (parseLines)"]
        Parser --> RawAST["Raw AST"]
        RawAST --> ASTParser["AST Parser (parseAstRules)"]
        ASTParser --> ProcessedAST["Processed AST"]
        ProcessedAST --> ASTtoWS["AST to Workshop Converter"]
        ASTtoWS --> WSCode[/"Workshop Code"/]
    end
    
    subgraph "Key Components"
        direction TB
        LF["Literal Functions\n__number__, __add__, etc."]
        CF["Control Flow\n__if__, __while__, etc."]
        SF["Special Functions\nrules, macros, enums"]
        TP["Type Processing\nType checking and conversion"]
    end
    
    ASTParser -.-> LF
    ASTParser -.-> CF
    ASTParser -.-> SF
    ASTParser -.-> TP
```

Sources: [src/compiler/parser.ts:65-484](), [src/compiler/astParser.ts:154-332](), [src/compiler/astToWorkshop.ts:35-93]()

## AST Structure

The Abstract Syntax Tree in OverPy is represented by a hierarchical structure of `Ast` objects. Each node in the tree has a name, arguments, children, and type, representing different parts of the code.

```mermaid
classDiagram
    class Ast {
        +string name
        +Ast[] args
        +Ast[] children
        +Type type
        +number numValue
        +FileStackMember[] fileStack
        +Record~string,any~ ruleAttributes
        +boolean wasParsed
        +boolean doNotOptimize
        +string comment
        +clone()
    }
    
    class RuleAttributes {
        +boolean isDelimiter
        +boolean isDisabled
        +string name
        +string event
    }
    
    Ast --> Ast : parent
    Ast --> RuleAttributes
```

Sources: [src/utils/ast.ts:43-131]()

### AST Node Types

AST nodes are classified into several categories:

1. **Literals**: Represent constant values like numbers, strings, or built-in constants
2. **Variables**: Represent global or player variables
3. **Operators**: Represent operations like addition, comparison, etc.
4. **Control Flow**: Represent structures like if-statements, loops, etc.
5. **Functions**: Represent built-in or user-defined functions
6. **Rules and Subroutines**: Represent top-level structures

Each node's `type` property indicates what kind of value it represents or returns (e.g., "int", "bool", "void").

Sources: [src/utils/ast.ts:28-131](), [src/compiler/astParser.ts:352-366]()

## AST Generation (Parsing)

The parsing process converts tokenized OverPy code into an initial AST structure. This happens in two main phases:

1. **Line Parsing**: Token sequences are parsed into top-level AST nodes
2. **Expression Parsing**: Individual expressions are parsed into nested AST structures

### Line Parsing

The `parseLines` function processes logical lines of code, handling:
- Variable and subroutine declarations
- Macro declarations
- Rule and control flow statements
- Annotations
- Regular expressions

```mermaid
flowchart TD
    tokens[/"Tokenized Line"/] --> CheckDirective{"Is directive?"}
    CheckDirective -->|"Yes"| HandleDirective["Handle Variable/Subroutine/Macro/Settings"]
    CheckDirective -->|"No"| CheckAnnotation{"Is annotation?"}
    CheckAnnotation -->|"Yes"| CreateAnnotationAST["Create Annotation AST"]
    CheckAnnotation -->|"No"| CheckControlFlow{"Is control flow?"}
    CheckControlFlow -->|"Yes"| HandleControlFlow["Create Control Flow AST\nCollect Children Lines"]
    CheckControlFlow -->|"No"| ParseExpression["Parse as Expression"]
    
    HandleDirective --> Result[/"AST Nodes"/]
    CreateAnnotationAST --> Result
    HandleControlFlow --> Result
    ParseExpression --> Result
```

Sources: [src/compiler/parser.ts:65-484]()

### Expression Parsing

The `parse` function converts token sequences into expression ASTs, handling:
- Operators according to precedence
- Function calls
- Array and dictionary literals
- Parenthesized expressions
- Special keywords

A key aspect is operator precedence handling, which ensures expressions are parsed with correct mathematical priority.

Sources: [src/compiler/parser.ts:505-1064](), [src/globalVars.ts:303-331]()

## AST Transformation

After initial creation, the AST undergoes a series of transformations in the `parseAstRules` and `parseAst` functions.

### Rule Processing

Rules are the top-level structures in Overwatch Workshop code. The rule processing phase:
- Processes annotations to set rule attributes
- Validates rule properties based on event type
- Sets up rule conditions
- Processes rule children

```mermaid
flowchart TD
    AstRule["Ast Rule"] --> ProcessAnnotations["Process Annotations\n@Name, @Event, etc."]
    ProcessAnnotations --> ValidateRule["Validate Rule\nEvent, Team, Player"]
    ValidateRule --> ParseConditions["Parse Rule Conditions"]
    ParseConditions --> ProcessChildren["Process Rule Children"]
    ProcessChildren --> ProcessedRule["Processed Rule"]
```

Sources: [src/compiler/astParser.ts:154-331]()

### AST Node Processing

Each AST node is recursively processed, with specific handling based on the node type:
- Type checking and validation
- Function argument processing
- Control flow structure transformation
- Client-side reevaluation setup

The system uses a registry of parsing functions (`astParsingFunctions`) that implement processing logic for specific node types.

Sources: [src/compiler/astParser.ts:334-519](), [src/compiler/functions/__if__.ts:24-172](), [src/compiler/functions/__doWhile__.ts:24-61]()

### Special AST Transformations

Several special transformations occur during AST processing:

1. **Loop Transformation**: Converting complex loops to simpler Workshop constructs
2. **Condition Optimization**: Simplifying or eliminating unnecessary conditions
3. **Goto/Label Processing**: Converting goto statements to Workshop-compatible skips
4. **Macro Expansion**: Replacing macro invocations with their expanded content

Sources: [src/compiler/functions/__rule__.ts:24-204](), [src/compiler/functions/continue.ts:24-58]()

## AST to Workshop Conversion

The final phase converts the processed AST into Overwatch Workshop code. This conversion is handled by the `astRulesToWs` function and its supporting functions.

```mermaid
flowchart LR
    ProcessedAST[/"Processed AST"/] --> ConvertRule["Convert Rule\nHeader & Metadata"]
    ConvertRule --> ConvertConditions["Convert Rule Conditions"]
    ConvertConditions --> ConvertActions["Convert Rule Actions"]
    ConvertActions --> WorkshopCode[/"Workshop Code"/]
    
    subgraph "Action Conversion"
        AstNode["AST Node"] --> CheckNodeType{"Check Node Type"}
        CheckNodeType -->|"Label"| ConvertLabel["Generate Label Comment"]
        CheckNodeType -->|"Action"| ConvertAction["Convert to Workshop Action"]
        CheckNodeType -->|"Value"| RaiseError["Raise Type Error"]
    end
```

This conversion process:
- Generates rule headers with event, team, and player information
- Converts rule conditions to Workshop condition syntax
- Recursively converts rule actions to Workshop actions
- Applies transformations for special cases like loop constructs
- Handles optimizations like removing unreachable code

Sources: [src/compiler/astToWorkshop.ts:35-194]()

## Optimization

The AST processing system includes several optimizations:

1. **Constant Folding**: Evaluating constant expressions at compile time
2. **Dead Code Elimination**: Removing unreachable or ineffective code
3. **Control Flow Simplification**: Converting complex structures to simpler ones
4. **Special Case Handling**: Optimizing common patterns into more efficient Workshop code

These optimizations can be disabled with the `#!disableOptimizations` directive when needed.

Sources: [src/compiler/tokenizer.ts:174-181](), [src/compiler/astParser.ts:519-580]()

## AST Macro Processing

Macros in OverPy provide a powerful way to define reusable code patterns. The AST processing system handles both direct macros and AST macros:

```mermaid
flowchart TD
    AstNode["AST Node"] --> CheckIsMacro{"Is Macro?"}
    CheckIsMacro -->|"Yes"| GetMacro["Get Macro Definition"]
    CheckIsMacro -->|"No"| ProcessNormally["Process Normally"]
    
    GetMacro --> ProcessMacroArgs["Process Macro Arguments"]
    ProcessMacroArgs --> ExpandMacro["Expand Macro Content"]
    ExpandMacro --> ProcessExpandedContent["Process Expanded Content"]
    
    ProcessNormally --> ProcessedNode["Processed Node"]
    ProcessExpandedContent --> ProcessedNode
```

AST macros are expanded before rule processing, ensuring their contents are treated as normal code during compilation.

Sources: [src/compiler/astParser.ts:158-170](), [src/utils/compilation.ts:308-478]()

## Related Systems

The AST processing system interacts closely with several other components of OverPy:

1. **Tokenizer**: Provides the tokens that are parsed into AST
2. **String Processing**: Handles special string formatting and localization
3. **Type System**: Ensures type compatibility and conversions
4. **Workshop Code Generator**: Consumes processed AST to produce Workshop code

Understanding these relationships is essential for comprehending the full compilation pipeline.

Sources: [src/compiler/compiler.ts:183-256](), [src/globalVars.ts:245-298]()

---

# Page: String Processing

# String Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/functions/.format.ts](src/compiler/functions/.format.ts)
- [src/compiler/functions/compressed.ts](src/compiler/functions/compressed.ts)
- [src/compiler/functions/strVisualLength.ts](src/compiler/functions/strVisualLength.ts)
- [src/data/opy/constants.ts](src/data/opy/constants.ts)
- [src/tests/lowercase.opy](src/tests/lowercase.opy)
- [src/tests/results/arrays.txt](src/tests/results/arrays.txt)
- [src/tests/results/builtinenums.txt](src/tests/results/builtinenums.txt)
- [src/tests/results/compression.txt](src/tests/results/compression.txt)
- [src/tests/results/lowercase.txt](src/tests/results/lowercase.txt)
- [src/tests/results/strings.txt](src/tests/results/strings.txt)
- [src/tests/results/translations.txt](src/tests/results/translations.txt)
- [src/tests/strings.opy](src/tests/strings.opy)
- [syntaxes/overpy.tmLanguage.json](syntaxes/overpy.tmLanguage.json)

</details>



The String Processing system in OverPy handles how string literals, formatting, optimization, and special string features are managed during compilation to Overwatch Workshop code. This page documents the various types of strings supported by OverPy, how they are formatted, optimized, and transformed to accommodate Workshop constraints.

For information about macros and constants, which can be used with strings, see [Macros and Constants](#2.4).

## String Literal Types

OverPy supports several string literal types, each with specific behaviors:

| Type | Example | Description |
|------|---------|-------------|
| Regular | `"Hello"` or `'Hello'` | Basic string literal with double or single quotes |
| Formatted (f-string) | `f"Value: {x+1}"` | Evaluates expressions inside `{}` |
| Localized (l-string) | `l"Hello, {0}"` | Automatically translated based on game language |
| Fullwidth (w-string) | `w"fullwidth string"` | Converts to fullwidth characters |
| Big Letters (b-string) | `b"big letters"` | Converts to "big letter" equivalents |
| Case-Sensitive (c-string) | `c"Case-sensitive"` | Maintains the case of characters |

Modifiers can be combined (e.g., `wf"fullwidth {var}"`), applying multiple transformations to the string.

Sources: `syntaxes/overpy.tmLanguage.json:23-226`, `src/tests/strings.opy:3-34`

## String Formatting

OverPy provides a `.format()` method for strings that allows inserting values into placeholders. This functionality is similar to Python's string formatting.

### Basic Usage

```python
# Numbered placeholders
"Hello, {0}!".format("World")  # Results in "Hello, World!"

# Sequential placeholders
"Values: {}, {}, {}".format(1, 2, 3)  # Results in "Values: 1, 2, 3"

# F-strings (alternative syntax)
name = "World"
f"Hello, {name}!"  # Results in "Hello, World!"
```

### String Formatting Pipeline

```mermaid
flowchart TB
    Input["String with Placeholders"] --> FormatFunction[".format() Function"]
    FormatArgs["Format Arguments"] --> FormatFunction
    FormatFunction --> DetectType["Detect String Type"]
    DetectType --> IsLocalized{"Is Localized String?"}
    IsLocalized -->|"Yes"| ParseLocalized["Parse Localized String"]
    IsLocalized -->|"No"| ParseCustom["Parse Custom String"]
    ParseLocalized --> FormatResult["Formatted String Result"]
    ParseCustom --> TokenizeString["Tokenize String"]
    TokenizeString --> OptimizeTokens["Optimize Tokens"]
    OptimizeTokens --> CheckConstraints["Check Length & Argument Constraints"]
    CheckConstraints --> NeedsSplit{"Needs Splitting?"}
    NeedsSplit -->|"Yes"| SplitString["Split String & Recurse"]
    NeedsSplit -->|"No"| BuildResult["Build Result"]
    SplitString --> BuildResult
    BuildResult --> FormatResult
```

Sources: `src/compiler/functions/.format.ts:34-59`, `src/tests/strings.opy:15-29`

## Workshop Constraints and String Splitting

The Overwatch Workshop imposes constraints that OverPy must handle:

1. **Length Constraint**: The maximum length of a custom string is 128 UTF-8 characters
2. **Argument Constraint**: A custom string can have at most 3 format arguments

When a string exceeds these constraints, OverPy automatically splits it into multiple strings with nested format calls.

```mermaid
flowchart TB
    Input["Input String"] --> ProcessTokens["Process Tokens Sequentially"]
    ProcessTokens --> CheckToken["Check Current Token"]
    CheckToken --> IsString{"Is String Token?"}
    IsString -->|"Yes"| CheckStringLength{"Length + Token\n> MAX_LENGTH?"}
    CheckStringLength -->|"Yes"| SplitString["Split String at This Point"]
    CheckStringLength -->|"No"| AddToResult["Add to Result String"]
    IsString -->|"No"| IsArg{"Is Argument Token?"}
    IsArg -->|"Yes"| CheckArgCount{"Arg Count\n>= MAX_ARGS?"}
    CheckArgCount -->|"Yes"| SplitString
    CheckArgCount -->|"No"| AddToResult
    AddToResult --> NextToken["Process Next Token"]
    SplitString --> CreateNestedFormat["Create Nested Format Call"]
    NextToken --> CheckMoreTokens{"More Tokens?"}
    CheckMoreTokens -->|"Yes"| CheckToken
    CheckMoreTokens -->|"No"| FinalResult["Final Formatted String"]
    CreateNestedFormat --> FinalResult
```

Sources: `src/compiler/functions/.format.ts:29-32`, `src/compiler/functions/.format.ts:247-376`, `src/tests/strings.opy:53-79`

## String Optimization

OverPy performs several optimizations to maximize efficiency while adhering to Workshop limitations:

### Number Inlining

Small numeric values are inlined directly in the string rather than being passed as arguments:

```python
# Before optimization
"Optimized strings: {} {}".format(123, 123.455)

# After optimization (conceptual representation)
"Optimized strings: 123 123.46"
```

### String Inlining

Simple strings with at most one format argument are inlined to reduce nesting depth.

### Consecutive String Concatenation

Consecutive string tokens are concatenated to reduce the number of string operations.

```mermaid
flowchart TB
    Input["Input String with Arguments"] --> Tokenize["Tokenize String"]
    Tokenize --> IdentifyOptimizable["Identify Optimizable Arguments"]
    IdentifyOptimizable --> ArgIsNumber{"Arg is Number?"}
    ArgIsNumber -->|"Yes (if small)"| InlineNumber["Inline Number directly"]
    ArgIsNumber -->|"No"| ArgIsSimpleString{"Arg is Simple String?"}
    ArgIsSimpleString -->|"Yes"| InlineString["Inline String Content"]
    ArgIsSimpleString -->|"No"| KeepArg["Keep as Argument"]
    InlineNumber --> OptimizeNext["Optimize Next Argument"]
    InlineString --> OptimizeNext
    KeepArg --> OptimizeNext
    OptimizeNext --> MoreArgs{"More Arguments?"}
    MoreArgs -->|"Yes"| IdentifyOptimizable
    MoreArgs -->|"No"| ConcatenateTokens["Concatenate Adjacent String Tokens"]
    ConcatenateTokens --> CheckConstraints["Check Length & Argument Constraints"]
    CheckConstraints --> FinalString["Final Optimized String"]
```

Sources: `src/compiler/functions/.format.ts:184-218`, `src/tests/strings.opy:41-43`

## Special String Features

### Text Styling with Tags

OverPy supports styling text with special tags for color and texture. To use these tags, you must include the `#!setupTx` directive at the beginning of your script.

Two primary tag types are supported:

- `<fg>` tags: Foreground color (e.g., `<fgFF00FFFF>colored text</fg>`)
- `<tx>` tags: Texture (e.g., `<txC0000000002DD21>textured text`)

Example:
```python
#!setupTx

print("{} <fgFF00FFFF>texture test</fg> {} <txC0000000002DD21> {}".format(A, B, C))
```

### String Visual Length

The `strVisualLength` function calculates the visual width of a string, accounting for the fact that different characters have different widths when rendered in-game:

```python
width = strVisualLength("Hello, World!")
```

This is useful for UI elements where precise text alignment matters.

### String Compression

OverPy includes a system for compressing arrays of numbers or vectors into compact string representations. This is particularly useful for storing large datasets like map coordinates efficiently.

```mermaid
flowchart TB
    InputArray["Input Array (Numbers or Vectors)"] --> PrepareCompression["Prepare for Compression"]
    PrepareCompression --> DetermineType{"Array Type?"}
    DetermineType -->|"Numbers"| ProcessNumbers["Process Number Array"]
    DetermineType -->|"Vectors"| ProcessVectors["Process Vector Array"]
    ProcessNumbers --> AddOffset["Add Offset to Handle Negatives"]
    ProcessVectors --> AddOffset
    AddOffset --> ConvertToStrings["Convert to String Representation"]
    ConvertToStrings --> CompressToBase100["Compress to Base-100 String"]
    CompressToBase100 --> CompressedString["Compressed String"]
    CompressedString --> Usage["Use in Workshop Code"]
    Usage --> Decompression["Decompression (When Needed)"]
    Decompression --> DecompressBase100["Decompress from Base-100"]
    DecompressBase100 --> RemoveOffset["Remove Offset"]
    RemoveOffset --> RecoverArray["Recovered Original Array"]
```

Example of compression usage:
```python
# Original array
coordinates = [vect(10.5, 20.3, 15.7), vect(30.2, 5.1, 12.8)]

# Compress to string
compressedData = compressed(coordinates)

# The result is a compact string representation that can be decompressed back to the original array
```

Sources: `src/compiler/functions/.format.ts:121-147`, `src/compiler/functions/strVisualLength.ts:24-40`, `src/compiler/functions/compressed.ts:34-207`

## Localization Support

OverPy facilitates multilingual support through localized strings (l-strings), which are automatically translated based on the player's game language:

```python
# This will show in the player's selected language
welcomeMessage = l"Welcome to the game!"

# You can include format arguments
playerGreeting = l"Hello, {0}!".format(playerName)
```

The localization system transforms these strings into Workshop code that displays the appropriate translation for each player.

Sources: `src/compiler/functions/.format.ts:380-389`, `src/tests/results/translations.txt:1-108`

## String Modifiers Examples

Here are some examples of different string modifiers in action:

| Modifier | Code Example | Result |
|----------|--------------|--------|
| Regular | `"custom 'string'"` | Ordinary string |
| Newlines | `"multiline\nstring"` | String with line break |
| f-string | `f"owo {1+2}"` | Evaluates to "owo 3" |
| w-string | `w"fullwidth string"` | Converts to fullwidth characters |
| b-string | `b"big letters string"` | Converts to big letter equivalents |
| c-string | `c"Case-sensitive string"` | Preserves case sensitivity |
| Combined | `wf"fullwidth a{A+B}f"` | Combines fullwidth and formatting |

Sources: `src/tests/strings.opy:3-22`, `src/tests/results/lowercase.txt:28-31`

## Technical Implementation

The string processing system in OverPy involves several key components:

1. A tokenizer that breaks strings into string tokens and argument tokens
2. A format parser that handles different types of strings (regular, localized)
3. A constraint checker that determines when strings need to be split
4. An optimizer that reduces the number of arguments and string operations
5. A code generator that produces the final Workshop code

The formatting process is primarily implemented in `src/compiler/functions/.format.ts`, which converts OverPy string expressions into optimized Workshop string code.

Sources: `src/compiler/functions/.format.ts:62-376`

---

# Page: Macros and Constants

# Macros and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/functions/__dict__.ts](src/compiler/functions/__dict__.ts)
- [src/compiler/functions/__valueInArray__.ts](src/compiler/functions/__valueInArray__.ts)
- [src/compiler/functions/splitDictArray.ts](src/compiler/functions/splitDictArray.ts)
- [src/data/opy/macros.ts](src/data/opy/macros.ts)
- [src/tests/builtinenums.opy](src/tests/builtinenums.opy)
- [src/tests/results/functions.txt](src/tests/results/functions.txt)

</details>



This page documents the macro system and constants in OverPy. Macros are pre-defined code templates that expand into more complex operations during compilation, while constants are fixed values used throughout your code. For information about string processing, see [String Processing](#2.3).

## Macro System Overview

The OverPy macro system allows developers to define reusable code templates that are expanded at compile time. Macros reduce code duplication, enhance readability, and provide abstractions for complex operations while working around workshop limitations.

```mermaid
flowchart TD
    OPCode["OverPy Code\nwith Macro Calls"] --> Parser["Parser"]
    Parser --> MacroExp["Macro Expansion"]
    MacroExp --> AST["Abstract Syntax Tree"]
    AST --> ASTTrans["AST Transformations"]
    ASTTrans --> CodeGen["Code Generation"]
    CodeGen --> Workshop["Workshop Code"]
    
    Macros["opyMacros Object\nin src/data/opy/macros.ts"] -.-> MacroExp
```

Sources: [src/data/opy/macros.ts:18-529]()

## Macro Definition Structure

Macros in OverPy are defined in the `opyMacros` object in `src/data/opy/macros.ts`. Each macro follows a specific structure:

```mermaid
classDiagram
    class opyMacro {
        +string name
        +string description
        +Array~Argument~ args
        +string macro
        +string class?
        +Type return
    }
    
    class Argument {
        +string name
        +string description
        +Type type
        +Any default?
    }
    
    opyMacro "1" --> "*" Argument : contains
```

Sources: [src/data/opy/macros.ts:22-28]()

### Properties of a Macro Definition

| Property | Description | Required |
|----------|-------------|----------|
| `name` | The macro identifier (key in the `opyMacros` object) | Yes |
| `description` | Documentation of the macro's purpose | Yes |
| `args` | Array of argument definitions | Yes (can be `null` for macros with no arguments) |
| `macro` | The implementation code with parameter placeholders | Yes |
| `class` | For method-like macros, the class it belongs to | No |
| `return` | The return type of the macro | Yes |

Sources: [src/data/opy/macros.ts:22-28]()

## Macro Usage

Macros can be used in two ways:

1. **Function-like macros**: Called like regular functions
   ```
   result = macroName(arg1, arg2)
   ```

2. **Method-like macros**: Called like methods on objects
   ```
   result = object.macroName(arg1, arg2)
   ```

During compilation, these macro calls are replaced with their expanded implementation, where each parameter placeholder (`$argName`) is substituted with the corresponding argument value.

## Built-in Macros

OverPy provides numerous built-in macros categorized by their function:

### Player-Related Macros

```mermaid
graph TD
    subgraph "Player_Macros"
        PM1[".getEffectiveHero"] --> PMD1["Gets effective hero,\nincluding Echo duplications"]
        PM2[".getOppositeTeam"] --> PMD2["Gets opposite team"]
        PM3["getRealClosestPlayer"] --> PMD3["Gets closest alive\nand spawned player"]
        PM4["getRealFarthestPlayer"] --> PMD4["Gets farthest alive\nand spawned player"]
        PM5[".getRealPlayerClosestToReticle"] --> PMD5["Gets player closest\nto reticle"]
        PM6["getRealPlayersInRadius"] --> PMD6["Gets all players\nwithin radius"]
        PM7[".getRealPlayersInViewAngle"] --> PMD7["Gets players\nin view angle"]
    end
```

Sources: [src/data/opy/macros.ts:50-241]()

These macros solve common problems with Workshop player functions, which often don't properly handle dead or unspawned players.

### Array and Collection Macros

```mermaid
graph TD
    subgraph "Array_Macros"
        AM1[".reverse"] --> AMD1["Reverses array order"]
        AM2[".unique"] --> AMD2["Removes duplicate values"]
        AM3["getAllPlayers"] --> AMD3["Shorthand for\ngetPlayers(Team.ALL)"]
    end
```

Sources: [src/data/opy/macros.ts:254-261](), [src/data/opy/macros.ts:484-527]()

### HUD Macros

```mermaid
graph TD
    subgraph "HUD_Macros"
        HM1["hudHeader"] --> HMD1["Creates header HUD text"]
        HM2["hudSubheader"] --> HMD2["Creates subheader HUD text"]
        HM3["hudSubtext"] --> HMD3["Creates regular HUD text"]
        HM4["print"] --> HMD4["Creates debugging HUD text"]
    end
```

Sources: [src/data/opy/macros.ts:264-427](), [src/data/opy/macros.ts:472-483]()

These macros simplify the complex `hudText` function, which requires many parameters, by providing specialized versions with sensible defaults.

### Utility Macros

```mermaid
graph TD
    subgraph "Utility_Macros"
        UM1["buttonToString"] --> UMD1["Formats button displays"]
        UM2["getSign"] --> UMD2["Gets sign of number\n(-1, 0, or 1)"]
        UM3["lerp"] --> UMD3["Linear interpolation"]
        UM4["lineIntersectsSphere"] --> UMD4["Checks if line\nintersects sphere"]
        UM5["timeToString"] --> UMD5["Converts seconds\nto H:MM:SS format"]
    end
```

Sources: [src/data/opy/macros.ts:30-48](), [src/data/opy/macros.ts:242-253](), [src/data/opy/macros.ts:428-471](), [src/data/opy/macros.ts:497-513]()

## Constants and Enumerations

OverPy provides built-in constants and enumerations for various aspects of Overwatch gameplay:

```mermaid
graph TD
    subgraph "OverPy_Constants"
        C1["Math_Constants"] --> MC1["Math.PI"]
        C1 --> MC2["Math.E"]
        C1 --> MC3["Math.INFINITY"]
        C1 --> MC4["Math.FUCKTON_OF_SPACES"]
        
        C2["Vector_Constants"] --> VC1["Vector.UP"]
        C2 --> VC2["Vector.DOWN"]
        C2 --> VC3["Vector.FORWARD"]
        C2 --> VC4["Vector.BACKWARD"]
        
        C3["Game_Enums"] --> GE1["Team"]
        C3 --> GE2["Hero"]
        C3 --> GE3["Map"]
        C3 --> GE4["Button"]
        C3 --> GE5["Gamemode"]
        C3 --> GE6["Color"]
    end
```

Sources: [src/tests/builtinenums.opy:1-24]()

### Common Constants

| Category | Examples | Purpose |
|----------|---------|---------|
| Math | `Math.PI`, `Math.E`, `Math.INFINITY` | Mathematical constants |
| Vector | `Vector.UP` (0,1,0), `Vector.DOWN` (0,-1,0) | Directional vectors |
| Team | `Team.ALL`, `Team.1`, `Team.2` | Team identifiers |
| Hero | `Hero.ANA`, `Hero.BRIGITTE`, etc. | Hero identifiers |
| Button | `Button.INTERACT`, `Button.MELEE` | Input buttons |
| Color | `Color.RED`, `Color.WHITE` | Color constants |

Sources: [src/tests/builtinenums.opy:7-24](), [src/tests/results/functions.txt:116-128]()

## Advanced Usage: Dictionaries

OverPy implements dictionaries as paired arrays of keys and values:

```mermaid
flowchart TD
    Dict["Dictionary"] --> Keys["Array of Keys"]
    Dict --> Values["Array of Values"]
    Access["dict[key]"] --> Lookup["Find index of key\nin Keys array"]
    Lookup --> Retrieve["Retrieve value at\nsame index in Values array"]
```

Sources: [src/compiler/functions/__dict__.ts:1-35](), [src/compiler/functions/__valueInArray__.ts:25-46]()

When you access a dictionary value using `dict[key]`, the compiler:
1. Finds the index of the key in the keys array
2. Returns the value at the same index in the values array

### SplitDictArray Function

The `splitDictArray` function extracts data from arrays of dictionaries into separate arrays:

```mermaid
flowchart TD
    Input["Array of Dictionaries"] --> Split["splitDictArray()"]
    KeysDict["Dictionary of\nVariable Keys"] --> Split
    Split --> Arrays["Multiple Arrays\n(one per key)"]
    Split --> OptComp["Optional\nArray Compression"]
```

Sources: [src/compiler/functions/splitDictArray.ts:1-78]()

## Implementation Examples

Below are examples of how specific macros are implemented:

### .getEffectiveHero Macro

Gets the actual hero a player is using, accounting for Echo's duplication ability:

```
$self.getHeroOfDuplication() or $self.getHero()
```

Sources: [src/data/opy/macros.ts:59]()

### getSign Macro

Calculates the sign of a number (-1, 0, or 1):

```
$number * Math.INFINITY * Math.INFINITY / Math.INFINITY / 10
```

Sources: [src/data/opy/macros.ts:251]()

### lerp Macro

Linear interpolation between two values:

```
$start * (1 - $t) + $end * $t
```

Sources: [src/data/opy/macros.ts:445]()

### hudHeader Macro

Simplifies creating header HUD text by providing defaults for many parameters:

```
hudText($visibleTo, $text, null, null, $location, $sortOrder, $color, null, null, $reevaluation, $specVisibility)
```

Sources: [src/data/opy/macros.ts:315]()

These examples demonstrate how macros provide simple interfaces for potentially complex operations.

---

# Page: Decompiler

# Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/compiler/functions/__elif__.ts](src/compiler/functions/__elif__.ts)
- [src/compiler/functions/__else__.ts](src/compiler/functions/__else__.ts)
- [src/decompiler/decompiler.ts](src/decompiler/decompiler.ts)
- [src/decompiler/workshopToAst.ts](src/decompiler/workshopToAst.ts)
- [src/tests/conditions.opy](src/tests/conditions.opy)

</details>



The OverPy Decompiler is a core component that transforms Overwatch Workshop code back into OverPy code. This enables a bidirectional development workflow where Workshop code can be imported, modified in OverPy, and then compiled back to Workshop format. This page documents the decompiler's architecture, functionality, and usage.

For information about the Compiler that transforms OverPy to Workshop code, see [Compiler Architecture](#2).

## Overview

The decompiler serves as a reverse engineering tool for Workshop code, allowing users to:

- Import existing Workshop game modes into OverPy
- Learn how certain Workshop constructs are implemented
- Modify Workshop code using OverPy's more developer-friendly syntax
- Convert between different localized versions of Workshop code

```mermaid
flowchart TD
    Workshop["Workshop Code"] --> Parser["Parser"]
    Parser --> Settings["Parse Settings"]
    Parser --> Variables["Parse Variables"]
    Parser --> Rules["Parse Rules"]
    
    Rules --> Conditions["Parse Conditions"]
    Rules --> Actions["Parse Actions"]
    
    Settings --> AstGen["AST Generation"]
    Variables --> AstGen
    Conditions --> AstGen
    Actions --> AstGen
    
    AstGen --> AstToOpy["AST to OverPy Conversion"]
    AstToOpy --> OPYCode["OverPy Code"]
```

**Decompiler Process Diagram**

Sources: [src/decompiler/decompiler.ts:38-104](), [src/decompiler/workshopToAst.ts:32-123]()

## Decompiler Architecture

The decompiler follows a multi-stage parsing approach to convert Workshop code into OverPy:

```mermaid
flowchart TB
    Input["Workshop Code Input"] --> Content["Content Parsing"]
    Content --> Settings["Settings Extraction"]
    Content --> Variables["Variable Name Extraction"]
    Content --> Subroutines["Subroutine Name Extraction"]
    Content --> RuleParser["Rule Parsing"]
    
    RuleParser --> EventParser["Event Parsing"]
    RuleParser --> ConditionParser["Condition Parsing"]
    RuleParser --> ActionParser["Action Parsing"]
    
    EventParser --> AstBuilder["AST Construction"]
    ConditionParser --> AstBuilder
    ActionParser --> AstBuilder
    
    Settings --> OutputAssembly["Output Assembly"]
    Variables --> OutputAssembly
    Subroutines --> OutputAssembly
    AstBuilder --> OutputAssembly
    
    OutputAssembly --> FinalOutput["OverPy Code"]
```

**Decompiler Component Architecture**

Sources: [src/decompiler/decompiler.ts:113-192](), [src/decompiler/workshopToAst.ts:32-472]()

### Main Components

The decompiler consists of several key components that work together to transform Workshop code:

1. **Content Parser**: Processes raw Workshop code, identifying major sections
2. **Settings Extractor**: Decompiles custom game settings
3. **Variable Name Handler**: Extracts and processes variable declarations
4. **Subroutine Handler**: Processes subroutine declarations
5. **Rule Parser**: Breaks down rules into their components
6. **AST Builder**: Constructs an abstract syntax tree from the parsed components
7. **OverPy Generator**: Transforms the AST into valid OverPy code

Sources: [src/decompiler/decompiler.ts:38-104]()

## Decompilation Process

The decompilation process follows these steps:

### 1. Input Processing

The decompiler accepts Workshop code as input and begins by resetting global variables and preparing for processing:

```mermaid
flowchart LR
    Input["Workshop Code Input"] --> Reset["Reset Global Variables"]
    Reset --> Decode["Decode Content"]
    Decode --> Process["Process Content"]
```

**Input Processing Flow**

Sources: [src/decompiler/decompiler.ts:38-45]()

### 2. Content Parsing

The code is parsed to identify major sections like settings, variables, and rules:

```mermaid
sequenceDiagram
    participant Content as "Workshop Code"
    participant Parser as "Content Parser"
    participant Settings as "Settings Section"
    participant Variables as "Variables Section"
    participant Subroutines as "Subroutines Section"
    participant Rules as "Rules Section"
    
    Content->>Parser: Input entire content
    Parser->>Settings: Extract if present
    Parser->>Variables: Extract if present
    Parser->>Subroutines: Extract if present
    Parser->>Rules: Extract remaining rules
    Rules->>Parser: Return parsed rules
```

**Content Parsing Sequence**

Sources: [src/decompiler/decompiler.ts:113-192]()

### 3. Rule Parsing

Each rule in the Workshop code is parsed into its components:

```mermaid
flowchart TB
    RuleInput["Workshop Rule"] --> TitleExtract["Extract Rule Title"]
    TitleExtract --> CheckDisabled["Check if Disabled"]
    CheckDisabled --> EventExtract["Extract Event Information"]
    EventExtract --> ConditionsExtract["Extract Conditions"]
    ConditionsExtract --> ActionsExtract["Extract Actions"]
    ActionsExtract --> RuleAst["Rule AST Construction"]
```

**Rule Parsing Flow**

Sources: [src/decompiler/workshopToAst.ts:32-123]()

### 4. AST Generation

The parsed components are transformed into an Abstract Syntax Tree (AST):

```mermaid
flowchart TB
    EventParsed["Parsed Event"] --> EventNode["Event AST Node"]
    ConditionsParsed["Parsed Conditions"] --> ConditionNodes["Condition AST Nodes"]
    ActionsParsed["Parsed Actions"] --> ActionNodes["Action AST Nodes"]
    
    EventNode --> RuleNode["Rule AST Node"]
    ConditionNodes --> RuleNode
    ActionNodes --> RuleNode
    
    RuleNode --> RootAst["Complete AST"]
```

**AST Generation Flow**

Sources: [src/decompiler/workshopToAst.ts:194-472]()

### 5. OverPy Generation

The final step involves converting the AST into OverPy code:

```mermaid
flowchart TB
    AstRoot["AST Root"] --> SettingsString["Settings String"]
    AstRoot --> VariablesString["Variables String"]
    AstRoot --> SubroutinesString["Subroutines String"]
    AstRoot --> ExtensionsString["Extensions String"]
    AstRoot --> RulesConversion["Rules AST to OverPy"]
    
    SettingsString --> FinalResult["Final OverPy Code"]
    VariablesString --> FinalResult
    SubroutinesString --> FinalResult
    ExtensionsString --> FinalResult
    RulesConversion --> FinalResult
```

**OverPy Generation Flow**

Sources: [src/decompiler/decompiler.ts:93-103]()

## Key Functions and Their Roles

| Function | Purpose | File Location |
|----------|---------|---------------|
| `decompileAllRules` | Main entry point for decompilation | [src/decompiler/decompiler.ts:38-104]() |
| `decompileAllRulesToAst` | Converts Workshop to AST | [src/decompiler/decompiler.ts:113-192]() |
| `decompileCustomGameSettings` | Processes game settings | [src/decompiler/decompiler.ts:194-398]() |
| `decompileVarNames` | Extracts variable declarations | [src/decompiler/decompiler.ts:400-445]() |
| `decompileSubroutines` | Processes subroutine declarations | [src/decompiler/decompiler.ts:447-465]() |
| `decompileRuleToAst` | Converts a rule to AST | [src/decompiler/workshopToAst.ts:32-123]() |
| `decompileConditions` | Processes rule conditions | [src/decompiler/workshopToAst.ts:126-157]() |
| `decompileActions` | Processes rule actions | [src/decompiler/workshopToAst.ts:159-168]() |
| `decompile` | Core parser for Workshop to OverPy | [src/decompiler/workshopToAst.ts:195-472]() |

Sources: [src/decompiler/decompiler.ts:38-465](), [src/decompiler/workshopToAst.ts:32-472]()

## Workshop Token Processing

The decompiler parses Workshop code tokens and translates them to their OverPy equivalents:

```mermaid
flowchart LR
    subgraph "Workshop Tokens"
        WSFunction["Functions"]
        WSOperator["Operators"]
        WSConstant["Constants"]
        WSVar["Variables"]
    end
    
    subgraph "Processing"
        TokenParse["Token Parsing"]
        OpPrecedence["Operator Precedence"]
        TypeInference["Type Inference"]
        NameTranslation["Name Translation"]
    end
    
    subgraph "OverPy Constructs"
        OPYFunction["Functions"]
        OPYOperator["Operators"]
        OPYConstant["Constants"]
        OPYVar["Variables"]
    end
    
    WSFunction --> TokenParse
    WSOperator --> OpPrecedence
    WSConstant --> TypeInference
    WSVar --> NameTranslation
    
    TokenParse --> OPYFunction
    OpPrecedence --> OPYOperator
    TypeInference --> OPYConstant
    NameTranslation --> OPYVar
```

**Token Processing Flow**

Sources: [src/decompiler/workshopToAst.ts:195-336]()

### Operator Handling

The decompiler processes Workshop operators with different precedence levels:

```mermaid
flowchart TD
    Input["Input Expression"] --> OpCheck["Check for Operators"]
    OpCheck --> BinaryOp["Binary Operators"]
    OpCheck --> ModifyOp["Modification Operators"]
    OpCheck --> TernaryOp["Ternary Operators"]
    OpCheck --> UnaryOp["Unary Operators"]
    
    BinaryOp --> AstGen["Generate AST Node"]
    ModifyOp --> AstGen
    TernaryOp --> AstGen
    UnaryOp --> AstGen
```

**Operator Handling Flow**

Sources: [src/decompiler/workshopToAst.ts:200-277]()

### Special Functions

The decompiler includes special handling for certain Workshop functions:

| Workshop Function | Special Handling |
|-------------------|------------------|
| `__modifyGlobalVariable__` | Converted to OverPy variable modification |
| `__modifyPlayerVariable__` | Converted to OverPy player variable modification |
| `__compare__` | Converted to appropriate comparison operator |
| `__forGlobalVariable__` | Converted to OverPy for loop |
| `__forPlayerVariable__` | Converted to OverPy player for loop |
| `__round__` | Converted with rounding mode |
| Map and gamemode constants | Special handling for OW2 removed content |

Sources: [src/decompiler/workshopToAst.ts:367-420]()

## Integration with Web UI

The decompiler is integrated with OverPy's web interface, allowing for easy decompilation through a browser:

```mermaid
sequenceDiagram
    participant User as "User"
    participant WebUI as "Web Interface"
    participant Decompiler as "Decompiler"
    participant Display as "Output Display"
    
    User->>WebUI: Paste Workshop code
    User->>WebUI: Select language
    User->>WebUI: Click 'Decompile'
    WebUI->>Decompiler: Call decompileAllRules()
    Decompiler->>WebUI: Return OverPy code
    WebUI->>Display: Show OverPy code
```

**Web UI Integration Sequence**

Sources: [demo.html:92-94](), [demo.html:351-365]()

### Decompiler Demo Usage

The web interface allows users to decompile Workshop code with these steps:

1. Paste Workshop code into the left text area
2. Select the desired language from the dropdown
3. Click the "Decompile" button
4. View the resulting OverPy code in the middle text area

Sources: [demo.html:68-110]()

## Localization Support

The decompiler supports multiple languages, using translation mappings to convert between Workshop and OverPy tokens:

```mermaid
flowchart TD
    WS["Workshop Token"] --> Translator["Translator System"]
    Translator --> OPY["OverPy Token"]
    
    Strings[("Translation Strings")] --> Translator
    Language["Selected Language"] --> Translator
    
    subgraph "Supported Languages"
        EN["English"]
        DE["German"]
        ES["Spanish"]
        FR["French"]
        JA["Japanese"]
        ZH["Chinese"]
        Others["Other Languages"]
    end
    
    Language --> EN
    Language --> DE
    Language --> ES
    Language --> FR
    Language --> JA
    Language --> ZH
    Language --> Others
```

**Localization System**

Sources: [demo.html:72-87](), [generate-the-other-languages-doc.js:193-201]()

## Limitations and Edge Cases

The decompiler has some notable limitations:

1. **Optimized Code**: Highly optimized Workshop code may not decompile cleanly
2. **Custom Syntax**: Workshop code with non-standard syntax patterns may cause errors
3. **Formatting**: Some formatting information may be lost during decompilation
4. **Third-Party Tools**: Code generated by tools other than Overwatch must first be pasted into Overwatch and copied out again for decompilation

Sources: [demo.html:94]()

## Conclusion

The OverPy Decompiler is a powerful tool that enables bidirectional development with Overwatch Workshop code. By converting Workshop code back to OverPy, it allows developers to work with a more user-friendly language while maintaining compatibility with the Workshop. The multi-stage parsing approach ensures accurate translation between the two formats, supporting a complete development cycle for Overwatch custom game modes.

---

# Page: Decompilation Process

# Decompilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler/functions/__elif__.ts](src/compiler/functions/__elif__.ts)
- [src/compiler/functions/__else__.ts](src/compiler/functions/__else__.ts)
- [src/decompiler/decompiler.ts](src/decompiler/decompiler.ts)
- [src/decompiler/workshopToAst.ts](src/decompiler/workshopToAst.ts)
- [src/tests/conditions.opy](src/tests/conditions.opy)

</details>



## Purpose and Scope

This document details the decompilation process within OverPy - the mechanism that converts Overwatch Workshop code back into OverPy code. Understanding this process is essential for developers modifying the decompiler, or for users who want to comprehend how their Workshop code is transformed during import operations.

For information about the compilation process that converts OverPy to Workshop code, see [Compiler Architecture](#2).

## Decompilation Pipeline Overview

The decompilation process consists of multiple stages that transform Workshop code into OverPy code. The process begins with parsing Workshop code and ends with generating equivalent OverPy code, with several transformation steps in between.

```mermaid
flowchart TD
    Workshop["Workshop Code"] --> Tokenizer["Parse Workshop Syntax"]
    Tokenizer --> Settings["Extract Game Settings"]
    Tokenizer --> Variables["Parse Variable Names"]
    Tokenizer --> Subroutines["Parse Subroutine Names"]
    Tokenizer --> RuleParser["Parse Rules"]
    
    RuleParser --> Events["Extract Event Data"]
    RuleParser --> Conditions["Parse Conditions"]
    RuleParser --> Actions["Parse Actions"]
    
    Events --> AstGen["AST Generation"]
    Conditions --> AstGen
    Actions --> AstGen
    
    AstGen --> AstToOpy["AST to OverPy Conversion"]
    Settings --> CustomSettings["Custom Game Settings String"]
    Variables --> VarDeclarations["Variable Declarations"]
    Subroutines --> SubDeclarations["Subroutine Declarations"]
    
    AstToOpy --> OverPyRules["OverPy Rules"]
    
    CustomSettings --> Final["Final OverPy Code"]
    VarDeclarations --> Final
    SubDeclarations --> Final
    OverPyRules --> Final
```

Sources: [src/decompiler/decompiler.ts:38-104](), [src/decompiler/decompiler.ts:113-192]()

## Main Decompilation Functions

The decompilation process is initiated through the `decompileAllRules` function, which orchestrates the entire pipeline. This function accepts Workshop code as a string and returns equivalent OverPy code.

| Function | Purpose | File Location |
|----------|---------|---------------|
| `decompileAllRules` | Main entry point that initiates the decompilation process | [src/decompiler/decompiler.ts:38-104]() |
| `decompileAllRulesToAst` | Parses Workshop code and converts it to Abstract Syntax Tree (AST) structure | [src/decompiler/decompiler.ts:113-192]() |
| `decompileRuleToAst` | Processes individual rules and converts them to AST nodes | [src/decompiler/workshopToAst.ts:32-124]() |
| `decompileConditions` | Processes condition blocks and converts them to AST | [src/decompiler/workshopToAst.ts:126-157]() |
| `decompileActions` | Processes action blocks and converts them to AST | [src/decompiler/workshopToAst.ts:159-168]() |
| `decompile` | Core parser that converts Workshop syntax elements to AST nodes | [src/decompiler/workshopToAst.ts:195-472]() |

Sources: [src/decompiler/decompiler.ts:38-104](), [src/decompiler/workshopToAst.ts:32-472]()

## Workshop Code Parsing

### Initial Processing

The decompilation begins by analyzing the Workshop code structure, which typically consists of sections for:

1. Custom game settings
2. Variable definitions
3. Subroutine definitions
4. Rules (with events, conditions, and actions)

The code first resets global variables to ensure a clean state, then uses bracket positioning to identify different sections of the Workshop code.

```mermaid
graph TD
    subgraph "Workshop Code Structure"
        Settings["__settings__()"] --> Variables["__variables__()"]
        Variables --> Subroutines["__subroutines__()"]
        Subroutines --> Rules["rule() {...}"]
        Rules --> MoreRules["More rules..."]
    end
    
    subgraph "Rule Structure"
        RuleHeader["rule(\"Title\")"] --> RuleBody["{...}"]
        RuleBody --> Event["__event__()"]
        RuleBody --> Conditions["__conditions__()"]
        RuleBody --> Actions["__actions__()"] 
    end
```

Sources: [src/decompiler/decompiler.ts:113-192]()

### Custom Game Settings Decompilation

Custom game settings are extracted from the `__settings__` section at the beginning of Workshop code. The decompiler transforms these settings into a JSON structure that can be incorporated into OverPy.

The function `decompileCustomGameSettings` handles this conversion, processing various setting types including:
- Main and lobby settings
- Extensions
- Gamemode settings
- Hero settings
- Workshop settings

Sources: [src/decompiler/decompiler.ts:194-398]()

### Variable and Subroutine Name Processing

Workshop code stores variable and subroutine names in dedicated sections. These names are parsed and stored in global arrays for later use during AST generation.

- Variables are processed by `decompileVarNames`, separating global and player variables
- Subroutines are processed by `decompileSubroutines`
- Names are translated to avoid keyword conflicts via `translateNameToAvoidKeywords`

Sources: [src/decompiler/decompiler.ts:400-465]()

## AST Generation

The core of the decompilation process involves generating an Abstract Syntax Tree (AST) that represents the structure of the Workshop code. This happens in multiple layers:

### Rule Decompilation

Rules are decompiled into AST nodes with attributes for:
- Rule name
- Whether the rule is disabled
- Event data (event type, team, player)
- Conditions
- Actions

### Parsing Workshop Syntax Elements

The `decompile` function is the central parser that handles Workshop syntax elements:

```mermaid
flowchart TD
    DecompileFunc["decompile()"] --> Operators["Parse Operators"]
    DecompileFunc --> NotOperator["Parse Not (!) Operator"]
    DecompileFunc --> ArrayIndex["Parse Array Indexing"]
    DecompileFunc --> DotOperator["Parse Dot Operator (Variables)"]
    DecompileFunc --> Parentheses["Handle Parentheses"]
    DecompileFunc --> StringLiterals["Parse String Literals"]
    DecompileFunc --> Numbers["Parse Numbers"]
    DecompileFunc --> Functions["Parse Function Calls"]
    DecompileFunc --> SpecialFunctions["Handle Special Functions"]
```

Sources: [src/decompiler/workshopToAst.ts:195-472]()

### Operator Handling

The decompiler processes Workshop operators in order of precedence:

1. Assignment operators (`=`, `+=`, `-=`, etc.)
2. Conditional operator (`?`)
3. Logical operators (`||`, `&&`)
4. Comparison operators (`==`, `!=`, `<`, `>`, etc.)
5. Arithmetic operators (`+`, `-`, `*`, `/`, `%`, `^`)

For each operator, the parser creates appropriate AST nodes with operands. Binary operators are converted to function calls in the AST.

Sources: [src/decompiler/workshopToAst.ts:200-266]()

### Function and Variable Decompilation

Workshop functions and variables are processed as follows:

- Function calls are identified by parentheses and arguments are extracted
- Variables are identified by the dot notation (global or player) 
- Special functions like `__modifyGlobalVariable__` receive special handling
- AST nodes are created with appropriate types and arguments

Sources: [src/decompiler/workshopToAst.ts:267-472]()

## AST to OverPy Conversion

Once the AST has been generated, it is converted back to OverPy code through the `astRulesToOpy` function (imported from `astToOpy.ts`). This process:

1. Traverses the AST for each rule
2. Converts AST nodes to equivalent OverPy syntax
3. Handles indentation and formatting
4. Outputs the final OverPy code

The final OverPy code combines:
- Custom game settings (as a JSON string)
- Variable declarations
- Subroutine declarations
- Extensions declarations
- Rule implementations

Sources: [src/decompiler/decompiler.ts:56-103]()

## Control Flow Structure Handling

The decompiler carefully handles control flow structures like if/else statements and loops. This involves:

1. Identifying control flow patterns in the Workshop code
2. Creating appropriate AST nodes that represent the control flow
3. Converting these structures back to OverPy's more readable syntax

Special handling is required for nested conditions and various edge cases like lone `else` or `elif` statements.

```mermaid
graph TD
    subgraph "Control Flow Conversion"
        WS["Workshop: If/Skip/End"] --> AST["AST: if/elif/else nodes"]
        AST --> OverPy["OverPy: if/elif/else with indentation"]
    end
    
    subgraph "Workshop Representation"
        WSIf["If condition"] --> WSSkip["Skip N actions if false"]
        WSSkip --> WSActions["Actions for 'if' block"]
        WSActions --> WSSkip2["Skip M actions (to end)"]
        WSSkip2 --> WSElse["Actions for 'else' block"]
        WSElse --> WSEnd["End"]
    end
    
    subgraph "OverPy Representation"
        OPYIf["if condition:"] --> OPYIfBlock["Indented if block actions"]
        OPYIfBlock --> OPYElse["else:"]
        OPYElse --> OPYElseBlock["Indented else block actions"]
    end
```

Sources: [src/compiler/functions/__elif__.ts:24-67](), [src/compiler/functions/__else__.ts:24-67](), [src/tests/conditions.opy:1-75]()

## Handling Limitations and Edge Cases

The decompilation process includes several mechanisms to handle edge cases:

1. **Removed OW2 Content**: Maps and gamemodes removed in Overwatch 2 are handled with special placeholder values
2. **String Escaping**: Proper handling of escaped strings and workshop string format
3. **Translation**: Workshop keywords and functions are translated to OverPy equivalents
4. **Error Detection**: Validation steps to ensure proper syntax and structure

Sources: [src/decompiler/decompiler.ts:118-126](), [src/decompiler/workshopToAst.ts:125-191]()

## Conclusion

The decompilation process in OverPy provides a robust mechanism for converting Workshop code back to OverPy syntax. This enables users to import, understand, and modify existing Workshop modes using the more readable and maintainable OverPy language.

The process maintains the semantic meaning of the original Workshop code while transforming it into a more developer-friendly format, preserving variable names, rule structure, and control flow logic.

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



The VS Code Extension for OverPy provides a powerful integrated development environment for creating and managing Overwatch Workshop gamemodes. It offers features like syntax highlighting, autocompletion, documentation, and direct compilation/decompilation capabilities within Visual Studio Code. This page documents the extension's features, architecture, and usage patterns.

For information about the compiler itself, see [Compiler Architecture](#2).

## Installation

To install the OverPy extension in Visual Studio Code:

1. Download and install VS Code from the official website if you haven't already
2. Open VS Code and click the Extensions button in the sidebar (or press Ctrl+Shift+X)
3. Search for "overpy" in the extensions marketplace
4. Click "Install" on the OverPy extension

Sources: [README.md:31-36]()

## Features

### Commands

The extension provides several commands accessible through the Command Palette (Ctrl+Shift+P):

#### Insert Template

Inserts a starter template for OverPy into the current document, providing a foundation for creating a new gamemode.

```mermaid
graph LR
    User["User"] -- "Opens Command Palette<br>Ctrl+Shift+P" --> CommandPalette["Command Palette"]
    CommandPalette -- "Select 'Insert Template'" --> Command["insertTemplate Command"]
    Command -- "Inserts" --> Template["OverPy Starter Template"]
    Template -- "Added to" --> Document["Current Document"]
```

The template includes:
- Game settings configuration
- A teleport rule that activates when a player presses interact
- A position display rule

Sources: [src/extension.ts:13-47](), [README.md:47-55]()

#### Decompile

Converts Workshop code from the clipboard into OverPy code. This allows you to quickly import existing gamemodes into OverPy format.

```mermaid
graph TD
    User["User"] -- "1. Copy Workshop code<br>from Overwatch" --> Clipboard["System Clipboard"]
    User -- "2. Opens Command Palette<br>Ctrl+Shift+P" --> CommandPalette["Command Palette"]
    CommandPalette -- "3. Select 'Decompile'" --> Command["decompile Command"]
    Command -- "4. Reads from" --> Clipboard
    Command -- "5. Processes with" --> Decompiler["Decompiler"]
    Decompiler -- "6. Outputs" --> OPYCode["OverPy Code"]
    OPYCode -- "7. Copied to" --> Clipboard
    OPYCode -- "8. Optional: Placed in" --> Editor["Editor"]
```

The decompiler handles translation of Workshop code to OverPy's more readable syntax, taking into account the configured language setting.

Sources: [src/extension.ts:71-94](), [README.md:63-69]()

#### Compile

Compiles the current OverPy file into Workshop code and copies it to the clipboard for pasting into Overwatch.

```mermaid
graph TD
    User["User"] -- "1. Opens Command Palette<br>Ctrl+Shift+P" --> CommandPalette["Command Palette"]
    CommandPalette -- "2. Select 'Compile'" --> Command["compile Command"]
    Command -- "3. Reads from" --> Document["Current .opy Document"]
    Command -- "4. Processes with" --> Compiler["OverPy Compiler"]
    Compiler -- "5. Outputs" --> WSCode["Workshop Code"]
    WSCode -- "6. Copied to" --> Clipboard["System Clipboard"]
    Command -- "7. Updates" --> AutocompleteData["Autocomplete Data"]
```

After compilation, the extension also updates its autocompletion data with any macros, variables, and other definitions found in your code.

Sources: [src/extension.ts:96-139]()

### Editor Integration

#### Syntax Highlighting

The extension provides detailed syntax highlighting for OverPy files, making the code easier to read and understand. It handles:

- Keywords and operators
- Functions and variables
- Strings and comments
- Annotations and macros

Sources: [demo.html:193-336]()

#### Autocompletion

Intelligent code completion for OverPy keywords, functions, variables, and more:

```mermaid
graph TD
    User["User"] -- "Types in editor" --> Editor["VS Code Editor"]
    Editor -- "Requests completions" --> Provider["Completion Provider"]
    
    subgraph "Completion Triggers"
        DotTrigger[". (Member access)"]
        AtTrigger["@ (Annotations)"]
        BangTrigger["! (Directives)"]
        AmpTrigger["& (String entities)"]
        DefaultTrigger["Default typing"]
    end
    
    Provider -- "Handles" --> DotTrigger
    Provider -- "Handles" --> AtTrigger
    Provider -- "Handles" --> BangTrigger
    Provider -- "Handles" --> AmpTrigger
    Provider -- "Handles" --> DefaultTrigger
    
    DotTrigger -- "Provides" --> MemberItems["Member completion items"]
    DotTrigger -- "Provides" --> ConstantValues["Constant values"]
    AtTrigger -- "Provides" --> MetaParams["Rule annotations"]
    BangTrigger -- "Provides" --> Directives["Preprocessing directives"]
    AmpTrigger -- "Provides" --> StringEntities["String entities"]
    DefaultTrigger -- "Provides" --> DefaultItems["Default completion items"]
    
    Compile["Compile Command"] -- "Updates" --> UserDefinitions["User definitions"]
    UserDefinitions -- "Enhances" --> Provider
```

Autocompletion also includes documentation and type information for functions and parameters.

Sources: [src/autocomplete.ts:162-224](), [README.md:9-13]()

#### Signature Help

When typing function calls, the extension displays information about function arguments and their types.

```mermaid
graph TD
    User["User"] -- "Types function call" --> Editor["VS Code Editor"]
    Editor -- "Triggers on '(' or ','" --> SignatureProvider["Signature Help Provider"]
    
    SignatureProvider -- "Analyzes context" --> FunctionContext["Function context"]
    FunctionContext -- "Identifies" --> CurrentFunction["Current function"]
    FunctionContext -- "Determines" --> CurrentParam["Current parameter"]
    
    SignatureProvider -- "Retrieves" --> FunctionInfo["Function information"]
    FunctionInfo -- "Contains" --> Parameters["Parameters"]
    FunctionInfo -- "Contains" --> ReturnType["Return type"]
    FunctionInfo -- "Contains" --> Documentation["Documentation"]
    
    SignatureProvider -- "Creates" --> SignatureDisplay["Signature display"]
    SignatureDisplay -- "Shows in" --> Editor
```

The signature help displays parameter names, types, and descriptions to assist in writing correct function calls.

Sources: [src/autocomplete.ts:221-297]()

#### Auto-compilation on Save

When enabled, the extension automatically compiles your OverPy code to Workshop code whenever you save a file with the `.opy` extension.

Sources: [src/extension.ts:141-145]()

#### Template Insertion for New Files

The extension can automatically insert the OverPy template when you create a new file with the `.opy` extension.

Sources: [src/extension.ts:147-155]()

## Extension Architecture

The VS Code Extension integrates with the core OverPy compiler and decompiler, and provides various services to enhance the development experience:

```mermaid
graph TD
    VSCode["VS Code IDE"] -- "Loads" --> Extension["OverPy Extension"]
    Extension -- "Activates" --> ExtensionComponents
    
    subgraph "ExtensionComponents"
        Commands["Commands Registration"]
        LanguageFeatures["Language Features"]
        EventHandlers["Event Handlers"]
    end
    
    Commands -- "Registers" --> InsertTemplate["insertTemplate"]
    Commands -- "Registers" --> Decompile["decompile"]
    Commands -- "Registers" --> Compile["compile"]
    
    LanguageFeatures -- "Registers" --> CompletionProvider["Completion Provider"]
    LanguageFeatures -- "Registers" --> SignatureProvider["Signature Help Provider"]
    LanguageFeatures -- "Configures" --> LanguageConfig["Language Configuration"]
    
    EventHandlers -- "Handles" --> SaveEvent["onDidSaveTextDocument"]
    EventHandlers -- "Handles" --> OpenEvent["onDidOpenTextDocument"]
    
    Compile -- "Uses" --> CompilerLib["OverPy Compiler"]
    Decompile -- "Uses" --> DecompilerLib["OverPy Decompiler"]
    
    CompilerLib -- "Updates" --> AutocompleteData["Autocomplete Data"]
    AutocompleteData -- "Enhances" --> CompletionProvider
    AutocompleteData -- "Enhances" --> SignatureProvider
```

The extension serves as a bridge between VS Code's editor capabilities and OverPy's compiler/decompiler functionality, providing a seamless experience for Workshop game development.

Sources: [src/extension.ts:49-298]()

## Autocomplete System

The autocomplete system manages multiple sources of completion data:

```mermaid
graph TD
    subgraph "Data Sources"
        ActionKw["Actions"]
        ValueFuncKw["Values & Functions"]
        OPYFuncs["OverPy Functions"]
        OPYKeywords["OverPy Keywords"]
        OPYMacros["OverPy Macros"]
        Constants["Constants"]
        Annotations["Annotations"]
        StringEntities["String Entities"]
    end
    
    subgraph "User-Defined Elements"
        GlobalVars["Global Variables"]
        PlayerVars["Player Variables"]
        UserMacros["User Macros"]
        ASTMacros["AST Macros"]
        ASTConstants["AST Constants"]
        Subroutines["Subroutines"]
        EnumMembers["Enum Members"]
    end
    
    subgraph "Completion Lists"
        DefaultCompList["Default Completion List"]
        MemberCompList["Member Completion List"]
        MetaParamsCompList["Meta Params List"]
        DirectivesCompList["Directives List"]
        EntitiesCompList["String Entities List"]
        ConstValueCompLists["Constant Value Lists"]
    end
    
    Data["Data Loading"] -- "Processes" --> DataSources
    Compiler["Compiler"] -- "Updates" --> UserDefinedElements
    
    subgraph "DataSources"
        Data Sources
    end
    
    subgraph "UserDefinedElements"
        User-Defined Elements
    end
    
    DataSources -- "Populates" --> DefaultCompList
    DataSources -- "Populates" --> MemberCompList
    DataSources -- "Populates" --> MetaParamsCompList
    DataSources -- "Populates" --> DirectivesCompList
    DataSources -- "Populates" --> EntitiesCompList
    DataSources -- "Populates" --> ConstValueCompLists
    
    UserDefinedElements -- "Enhances" --> DefaultCompList
    UserDefinedElements -- "Enhances" --> MemberCompList
    UserDefinedElements -- "Enhances" --> ConstValueCompLists
    
    CompletionProvider["Completion Provider"] -- "Uses" --> DefaultCompList
    CompletionProvider -- "Uses" --> MemberCompList
    CompletionProvider -- "Uses" --> MetaParamsCompList
    CompletionProvider -- "Uses" --> DirectivesCompList
    CompletionProvider -- "Uses" --> EntitiesCompList
    CompletionProvider -- "Uses" --> ConstValueCompLists
```

When the compiler runs, it extracts user-defined elements like variables, macros, and subroutines, which are then used to enhance the autocompletion system.

Sources: [src/autocomplete.ts:22-574]()

## Configuration

The OverPy extension provides several configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `overpy.workshopLanguage` | The language to use for Workshop code | `"en-US"` |
| `overpy.showElementCountOnCompile` | Whether to show element count when compiling | `true` |
| `overpy.compileOnSave` | Whether to automatically compile on save | `true` |
| `overpy.onlySaveOnMainFile` | Whether to only compile when saving the main file | `false` |
| `overpy.addTemplateOnNewFile` | Whether to add template to new files | `true` |

To change these settings:
1. Go to File > Preferences > Settings (or press Ctrl+,)
2. Search for "overpy"
3. Adjust the settings as needed

Sources: [src/extension.ts:79-80](), [src/extension.ts:107-108](), [src/extension.ts:118-119](), [src/extension.ts:142](), [src/extension.ts:148]()

## Common Workflows

### Creating a New Gamemode

1. Create a new file in VS Code
2. Save it with an `.opy` extension (the template will be inserted automatically if configured)
3. Or: Press Ctrl+Shift+P, type "overpy", and select "Insert Template"
4. Edit the template to create your gamemode
5. Save the file to automatically compile it (if configured)
6. Paste the compiled code into Overwatch

Sources: [README.md:39-55]()

### Importing an Existing Gamemode

1. In Overwatch, use the "Copy Settings" button to copy your gamemode code
   ![Copy Settings Button](README.md:62)
2. Create a new file in VS Code and save it with an `.opy` extension
3. Press Ctrl+Shift+P, type "overpy", and select "Decompile"
4. Edit the decompiled code as needed
5. Save the file to automatically compile it (if configured)
6. Paste the compiled code back into Overwatch if needed

Sources: [README.md:59-69]()

## Language Support

The extension supports all the in-game languages that Overwatch uses, allowing developers to work in their preferred language. The language for compilation/decompilation can be set in the extension settings.

```mermaid
graph LR
    subgraph "Supported Languages"
        English["English [en-US]"]
        German["Deutsch [de-DE]"]
        SpanishEU["Español (EU) [es-ES]"]
        SpanishAL["Español (AL) [es-MX]"]
        French["Français [fr-FR]"]
        Italian["Italiano [it-IT]"]
        Japanese["日本語 [ja-JP]"]
        Korean["한국어 [ko-KR]"]
        Polish["Polski [pl-PL]"]
        Portuguese["Português [pt-BR]"]
        Russian["Русский [ru-RU]"]
        Thai["Thai [th-TH]"]
        ChineseSimp["简体中文 [zh-CN]"]
        ChineseTrad["繁體中文 [zh-TW]"]
    end
    
    VS["VS Code Extension"] -- "Uses setting" --> Language["workshopLanguage"]
    Language -- "Determines" --> TranslationSystem["Translation System"]
    TranslationSystem -- "Supports" --> Supported Languages
```

Language data is extracted from Overwatch game files using the DataTool utility and processed to create the translation system.

Sources: [generate-the-other-languages-doc.js:1-201](), [demo.html:72-87]()

---

# Page: Commands and Features

# Commands and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This document details the commands and features provided by the OverPy VS Code extension, explaining how to use them to streamline your workflow when developing Overwatch Workshop gamemodes. For information about the language syntax itself, see [Language Reference](#6).

## Command Overview

The OverPy extension provides three main commands to help you create, import, and export Workshop code:

```mermaid
flowchart TD
    User(["User"]) --- Actions
    
    subgraph Actions
        direction TB
        Insert["Insert Template Command\nCtrl+Shift+P → 'OverPy: Insert Template'"]
        Compile["Compile Command\nCtrl+S or Ctrl+Shift+P → 'OverPy: Compile'"]
        Decompile["Decompile Command\nCtrl+Shift+P → 'OverPy: Decompile'"]
    end
    
    subgraph "Code Transformation"
        direction TB
        OPYFile["OverPy (.opy) File"]
        WSCode["Workshop Code\n(in clipboard)"]
    end
    
    Insert --> OPYFile
    Decompile --> OPYFile
    OPYFile --> Compile
    Compile --> WSCode
    WSCode --> Decompile
```

Sources: [src/extension.ts:49-139](), [README.md:32-73]()

### Insert Template Command

The "Insert Template" command inserts the OverPy starter template into your current file. This template includes basic game settings and two example rules.

**Usage:**
1. Open a `.opy` file in VS Code
2. Press `Ctrl+Shift+P` to open the command palette
3. Type "overpy" and select "OverPy: Insert Template"

The template will be inserted at your current cursor position and includes:
- Game settings configuration
- A rule for teleporting players when they press interact
- A rule for displaying player positions

If no active editor is found, an error message will be displayed.

Sources: [src/extension.ts:52-69](), [src/extension.ts:12-47]()

### Decompile Command

The "Decompile" command converts Workshop code from your clipboard into OverPy code.

**Usage:**
1. Copy Workshop code from Overwatch using the "Copy Settings" button
2. In VS Code, press `Ctrl+Shift+P` to open the command palette
3. Type "overpy" and select "OverPy: Decompile"
4. The decompiled OverPy code will be copied to your clipboard

The command will validate that:
- Your clipboard is not empty
- The configured Workshop language is valid

If the decompilation is successful, the OverPy code will be written to your clipboard and can then be pasted into a `.opy` file.

Sources: [src/extension.ts:71-94](), [README.md:59-71]()

### Compile Command

The "Compile" command converts your OverPy code to Workshop code.

**Usage:**
1. Open a `.opy` file in VS Code
2. Press `Ctrl+S` to save and compile, or press `Ctrl+Shift+P`, type "overpy", and select "OverPy: Compile"
3. The compiled Workshop code will be copied to your clipboard

The command will:
- Get your file's path and contents
- Validate the configured Workshop language
- Compile the code
- Display any warnings
- Copy the compiled code to your clipboard
- Update autocompletion with any new macros, variables, subroutines, and enums

By default, the extension automatically compiles your code whenever you save a `.opy` file.

Sources: [src/extension.ts:96-139](), [src/extension.ts:141-145]()

## Editor Integration Features

The OverPy extension enhances the VS Code editor with several features to make development easier:

```mermaid
flowchart TD
    subgraph "VS Code Editor Integration"
        direction TB
        Editor["Editor Events"]
        Completions["Autocompletion System"]
        Signatures["Signature Help"]
        Syntax["Syntax Highlighting"]
        Config["Configuration"]
    end
    
    Editor --> OnSave["On Save Event\n(Triggers Compilation)"]
    Editor --> OnOpen["On Open Event\n(Inserts Template)"]
    
    Completions --> TriggerChars["Trigger Characters"]
    TriggerChars --> Dot["\".\" (Member Completions)"]
    TriggerChars --> At["\"@\" (Rule Annotations)"]
    TriggerChars --> Exclamation["\"!\" (Preprocessing)"]
    TriggerChars --> Ampersand["\"&\" (String Entities)"]
    
    Signatures --> SigTriggers["Trigger Characters"]
    SigTriggers --> OpenParen["\"(\""]
    SigTriggers --> Comma["\",\""]
    SigTriggers --> CloseParen["\")\""]
    
    Config --> Options["Extension Settings"]
```

Sources: [src/extension.ts:157-298]()

### Autocompletion System

The OverPy autocompletion system provides contextual suggestions as you type, including functions, keywords, macros, variables, and more.

```mermaid
flowchart TD
    subgraph "Autocompletion System"
        direction TB
        CompProvider["Completion Item Provider"]
        
        CompProvider --> DefaultComp["Default Completions"]
        CompProvider --> MemberComp["Member Completions\n(after \".\")"]
        CompProvider --> MetaComp["Rule Annotations\n(after \"@\")"]
        CompProvider --> PreprocessComp["Preprocessing Directives\n(after \"#!\")"]
        CompProvider --> EntityComp["String Entities\n(after \"\\&\")"]
        
        DefaultComp --> Sources["Default Completion Sources"]
        MemberComp --> MemberSources["Member Completion Sources"]
        
        Sources --> Functions["Functions"]
        Sources --> Constants["Constants"]
        Sources --> Keywords["Keywords"]
        Sources --> AstConsts["AST Constants"]
        Sources --> NormalMacros["Macros"]
        Sources --> AstMacros["AST Macros"]
        Sources --> GlobalVars["Global Variables"]
        Sources --> Subs["Subroutines"]
        
        MemberSources --> MemberFuncs["Member Functions"]
        MemberSources --> MemberMacros["Member Macros"]
        MemberSources --> MemberAstMacros["Member AST Macros"]
        MemberSources --> PlayerVars["Player Variables"]
    end
```

The system dynamically updates when you compile your code, adding any new:
- Macros
- AST macros
- Constants
- Variables
- Subroutines
- Enum members

The completions include documentation, parameters, return types, and sample code where applicable.

Sources: [src/autocomplete.ts:169-225](), [src/extension.ts:162-219](), [src/extension.ts:121-130]()

### Signature Help

When you type a function call, signature help displays information about the function's parameters, making it easier to use functions correctly.

Signature help is triggered when:
- You type an opening parenthesis "("
- You type a comma "," inside a function call
- You type a closing parenthesis ")" (triggers hiding the signature help)

The signature help shows:
- The function name
- Parameter names and types
- Default values for optional parameters
- Documentation for each parameter
- Return type

Sources: [src/extension.ts:221-297](), [src/autocomplete.ts:399-453]()

### Automatic Template Insertion

The extension can automatically insert a template when you create a new `.opy` file, giving you a quick starting point for your gamemode.

This behavior can be controlled with the `addTemplateOnNewFile` configuration option.

Sources: [src/extension.ts:147-155]()

## Configuration Options

The OverPy extension provides several configuration options to customize its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| `workshopLanguage` | The language to use for workshop code | `"en-US"` |
| `compileOnSave` | Automatically compile when saving a file | `true` |
| `addTemplateOnNewFile` | Automatically add template to new files | `true` |
| `showElementCountOnCompile` | Show element count in completion message | `true` |
| `onlySaveOnMainFile` | Only compile when saving the main file | `false` |

You can set these options in VS Code settings by:
1. Opening File → Preferences → Settings
2. Typing "overpy" in the search box
3. Adjusting the desired settings

For multi-file projects, you might want to enable `onlySaveOnMainFile` to avoid compiling when saving supporting files.

Sources: [src/extension.ts:79](), [src/extension.ts:107-108](), [src/extension.ts:118](), [src/extension.ts:142](), [src/extension.ts:148](), [README.md:57]()

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Compile | `Ctrl+S` (when `compileOnSave` is enabled) |
| Insert Template | `Ctrl+Shift+P` → "OverPy: Insert Template" |
| Decompile | `Ctrl+Shift+P` → "OverPy: Decompile" |
| Compile (manual) | `Ctrl+Shift+P` → "OverPy: Compile" |

Additionally, the demo page includes a custom shortcut:
- `Ctrl+S` to compile in the web demo

Sources: [src/extension.ts:141-145](), [demo.html:402-408]()

## Working with Multiple Files

The OverPy extension supports multi-file projects through the `#!mainFile` directive and the `onlySaveOnMainFile` option.

To set up a multi-file project:
1. Create a main file (e.g., `main.opy`)
2. Create supporting files (e.g., `heroes/zenyatta.opy`)
3. In each supporting file, add `#!mainFile "../main.opy"` at the top

When `onlySaveOnMainFile` is enabled, the extension will only compile when you save the main file, not the supporting files.

In the main file, you can include supporting files with:
```
#!include "heroes/zenyatta.opy"
```

Sources: [README.md:509-530]()

## Web Demo Interface

Besides the VS Code extension, OverPy also offers a web-based demo interface for quick testing without installing VS Code. For more details on using the web interface, see [Using the Demo](#5.1).

```mermaid
flowchart TD
    subgraph "Web Demo Interface"
        direction TB
        WSTextarea["Workshop Text Area"]
        OPYEditor["OverPy Editor"]
        CompiledArea["Compiled Text Area"]
        
        DecompileBtn["Decompile Button"] --> Decompile
        CompileBtn["Compile Button"] --> Compile
        AddTextBtn["Add Example Text Button"] --> AddText
        
        Decompile --> OPYEditor
        Compile --> CompiledArea
        AddText --> OPYEditor
        
        WSTextarea --> Decompile
        OPYEditor --> Compile
    end
```

Sources: [demo.html:91-109](), [demo.html:351-400]()

---

# Page: Autocompletion

# Autocompletion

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



OverPy provides a comprehensive autocompletion system for its VS Code extension, enhancing developer productivity when writing Overwatch Workshop code. This document explains how the autocompletion system works, its architecture, and the various completion types it provides.

## Purpose and Scope

The OverPy autocompletion system fulfills several critical functions:
- Provides code suggestions for OverPy syntax, functions, and operators
- Offers contextual completion for member functions based on object types
- Displays documentation for functions, variables, macros, and other language constructs
- Updates suggestions dynamically based on user-defined variables, macros, subroutines, and enums

This page focuses on the technical implementation of the autocompletion system. For information about VS Code extension configuration options, see [Configuration](#4.3).

Sources: [src/autocomplete.ts:1-29](), [package.json:25-40]()

## Architecture Overview

The autocompletion system integrates with VS Code's IntelliSense framework and maintains a collection of completion data from multiple sources. When a user triggers autocompletion, the system analyzes the current context and provides appropriate suggestions.

```mermaid
flowchart TD
    classDef nodeStyle stroke:#333,stroke-width:1px

    subgraph "VS Code Extension"
        ExtActivate["extension.activate()"]
        CompileCommand["overpy.compile command"]
        AutoCompleteProvider["CompletionItemProvider"]
        SignatureProvider["SignatureHelpProvider"]
    end

    subgraph "Data Sources"
        BuiltInData["Built-in data"]
        UserDefinedData["User-defined data"]
    end

    subgraph "Built-in Data Sources"
        Actions["actions.ts"]
        Values["values.ts"]
        Functions["functions.ts"]
        Keywords["keywords.ts"]
        Constants["constants.ts"]
        StringEntities["stringEntities.ts"]
        Annotations["annotations.ts"]
        Preprocessing["preprocessing.ts"]
    end

    subgraph "User-defined Data Sources"
        Variables["Variables"]
        Macros["Macros"]
        AstMacros["AST Macros"]
        AstConstants["AST Constants"]
        Subroutines["Subroutines"]
        Enums["Enums"]
    end

    subgraph "Completion Functions"
        CompleteOverpy["completeOverpy()"]
        CompleteSig["completeSig()"]
        ProcessMemberAccess["processMemberAccessCompletions()"]
        CheckPrefixMatch["checkPrefixMatch()"]
    end

    ExtActivate --> CompileCommand
    CompileCommand --> |"Fill completion data"| UserDefinedData
    
    ExtActivate --> AutoCompleteProvider
    ExtActivate --> SignatureProvider
    
    AutoCompleteProvider --> CompleteOverpy
    SignatureProvider --> CompleteSig
    
    CompleteOverpy --> ProcessMemberAccess
    CompleteOverpy --> CheckPrefixMatch
    
    BuiltInData --> CompleteOverpy
    UserDefinedData --> CompleteOverpy
    
    Actions --> BuiltInData
    Values --> BuiltInData
    Functions --> BuiltInData
    Keywords --> BuiltInData
    Constants --> BuiltInData
    StringEntities --> BuiltInData
    Annotations --> BuiltInData
    Preprocessing --> BuiltInData
    
    Variables --> UserDefinedData
    Macros --> UserDefinedData
    AstMacros --> UserDefinedData
    AstConstants --> UserDefinedData
    Subroutines --> UserDefinedData
    Enums --> UserDefinedData

    class ExtActivate,CompileCommand,AutoCompleteProvider,SignatureProvider,CompleteOverpy,CompleteSig,ProcessMemberAccess,CheckPrefixMatch nodeStyle
    class BuiltInData,UserDefinedData,Actions,Values,Functions,Keywords,Constants,StringEntities,Annotations,Preprocessing nodeStyle
    class Variables,Macros,AstMacros,AstConstants,Subroutines,Enums nodeStyle
```

Sources: [src/extension.ts:49-139](), [src/autocomplete.ts:32-121]()

## Data Management and Storage

The autocompletion system uses multiple data structures to store various types of completion items:

```mermaid
classDiagram
    class AutocompleteSystem {
        +defaultCompList: CompletionList
        +metaRuleParamsCompList: CompletionList
        +stringEntitiesCompList: CompletionList
        +preprocessingDirectivesList: CompletionList
        +memberCompletionItems: CompletionList
        +constantValuesCompLists: Record~string, CompletionList~
        +fillAutocompletionMacros(macros: MacroData[])
        +fillAutocompletionAstMacros(astMacros: AstMacroData[])
        +fillAutocompletionConstants(constants: AstConstantData[])
        +fillAutocompletionVariables(globalVars: Variable[], playerVars: Variable[])
        +fillAutocompletionSubroutines(subs: Subroutine[])
        +fillAutocompletionEnums(enums: Record~string, Record~string, Ast~~)
        +refreshAutoComplete()
    }

    class CompletionData {
        +normalMacros: Record~string, AutocompleteFunctionData~
        +normalAstMacros: Record~string, AutocompleteFunctionData~
        +memberMacros: Record~string, AutocompleteFunctionData~
        +memberAstMacros: Record~string, AutocompleteFunctionData~
        +astConstants: Record~string, AutocompleteFunctionData~
        +globalVariables: Record~string, description: string~
        +playerVariables: Record~string, description: string~
        +subroutines: Record~string, AutocompleteFunctionData~
        +userEnums: Record~string, Record~string, unknown~~
    }

    class AutocompleteFunctionData {
        +args: { name: string; type: string, default?: string }[]
        +description: string
        +class?: string
    }

    class CompletionItemProvider {
        +provideCompletionItems(document, position, token, context)
        +resolveCompletionItem(item, token)
    }

    class SignatureHelpProvider {
        +provideSignatureHelp(document, position, token, context)
    }

    AutocompleteSystem --> CompletionData: contains
    CompletionData --> AutocompleteFunctionData: contains
    AutocompleteSystem --> CompletionItemProvider: registers
    AutocompleteSystem --> SignatureHelpProvider: registers
```

Sources: [src/autocomplete.ts:52-80](), [src/autocomplete.ts:266-331]()

## VS Code Integration

The autocompletion system integrates with VS Code's IntelliSense framework by registering providers in the extension's activation function:

```mermaid
flowchart TD
    classDef nodeStyle stroke:#333,stroke-width:1px

    Activation["extension.activate()"] --> Registration["Register CompletionItemProvider"]
    Registration --> CompletionConfig["Configure provider settings"]
    CompletionConfig --> |"document.onDidChangeTextDocument"| HandleChange["Handle document changes"]
    
    Registration --> SignatureReg["Register SignatureHelpProvider"]
    SignatureReg --> SignatureConfig["Configure signature help"]
    
    HandleChange --> |"compile successful"| UpdateData["Update completion data"]
    
    CompletionRequest["User triggers completion (Ctrl+Space)"] --> CompleteOverpy["completeOverpy() function"]
    CompleteOverpy --> AnalyzeContext["Analyze current context"]
    AnalyzeContext --> |"normal context"| StandardCompletions["Provide standard completions"]
    AnalyzeContext --> |"member access (.)"| MemberCompletions["Provide member completions"]
    AnalyzeContext --> |"string entity context (\\&)"| EntityCompletions["Provide string entity completions"]
    AnalyzeContext --> |"directive context (#!)"| DirectiveCompletions["Provide directive completions"]
    
    StandardCompletions --> ReturnItems["Return CompletionItems"]
    MemberCompletions --> ReturnItems
    EntityCompletions --> ReturnItems
    DirectiveCompletions --> ReturnItems

    class Activation,Registration,CompletionConfig,HandleChange,SignatureReg,SignatureConfig,UpdateData nodeStyle
    class CompletionRequest,CompleteOverpy,AnalyzeContext,StandardCompletions,MemberCompletions,EntityCompletions,DirectiveCompletions,ReturnItems nodeStyle
```

Sources: [src/extension.ts:49-139](), [src/autocomplete.ts:613-790]()

## Completion Data Updating

The system updates completion data after each successful compilation to incorporate user-defined entities:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "VS Code Editor"
    participant Compiler as "OverPy Compiler"
    participant Autocomplete as "Autocompletion System"
    
    User->>Editor: Save document
    Editor->>Compiler: compile() command
    Compiler-->>Editor: Compilation result
    Editor->>Autocomplete: fillAutocompletionMacros()
    Editor->>Autocomplete: fillAutocompletionAstMacros()
    Editor->>Autocomplete: fillAutocompletionConstants()
    Editor->>Autocomplete: fillAutocompletionVariables()
    Editor->>Autocomplete: fillAutocompletionSubroutines()
    Editor->>Autocomplete: fillAutocompletionEnums()
    Editor->>Autocomplete: refreshAutoComplete()
    User->>Editor: Trigger autocomplete
    Editor->>Autocomplete: completeOverpy()
    Autocomplete-->>Editor: Completion items
    Editor-->>User: Display suggestions
```

Sources: [src/extension.ts:96-138](), [src/autocomplete.ts:339-500]()

## Completion Types

The autocompletion system provides different types of completions depending on the context:

### Standard Completions

Standard completions include keywords, functions, variables, macros, enums, and constants. These are provided in standard code contexts.

| Completion Type | Source | Example |
|----------------|--------|---------|
| Keywords | opyKeywords.ts | `if`, `while`, `for` |
| Functions | opyFuncs.ts | `abs()`, `ceil()`, `max()` |
| Actions | actions.ts | `createBeam()`, `wait()` |
| Variables | User-defined | `playerVar`, `globalVar` |
| Macros | User-defined | Custom macros |
| Enums | Built-in & User-defined | `Hero.ANA`, `Color.RED` |

Sources: [src/data/opy/keywords.ts:1-40](), [src/autocomplete.ts:617-655]()

### Member Completions

Member completions are provided after the dot (`.`) operator, offering methods and properties appropriate for the object's type.

```mermaid
flowchart TD
    classDef nodeStyle stroke:#333,stroke-width:1px

    TriggerDot["User types ."] --> AnalyzePrefix["Analyze text before dot"]
    AnalyzePrefix --> |"eventPlayer."| PlayerMethods["Player methods & properties"]
    AnalyzePrefix --> |"myVector."| VectorMembers["Vector components (x,y,z)"]
    AnalyzePrefix --> |"myArray."| ArrayMethods["Array methods"]
    AnalyzePrefix --> |"Color."| ColorConstants["Color constants"]
    AnalyzePrefix --> |"Hero."| HeroConstants["Hero constants"]
    AnalyzePrefix --> |"Map."| MapConstants["Map constants"]
    AnalyzePrefix --> |"EventPlayer."| EventPlayerMethods["EventPlayer methods"]
    AnalyzePrefix --> |"Vector."| VectorConstants["Vector constants"]
    
    PlayerMethods --> BuildCompletionItems["Build CompletionItems"]
    VectorMembers --> BuildCompletionItems
    ArrayMethods --> BuildCompletionItems
    ColorConstants --> BuildCompletionItems
    HeroConstants --> BuildCompletionItems
    MapConstants --> BuildCompletionItems
    EventPlayerMethods --> BuildCompletionItems
    VectorConstants --> BuildCompletionItems
    
    BuildCompletionItems --> ReturnItems["Return to VS Code"]

    class TriggerDot,AnalyzePrefix,PlayerMethods,VectorMembers,ArrayMethods,ColorConstants,HeroConstants,MapConstants,EventPlayerMethods,VectorConstants,BuildCompletionItems,ReturnItems nodeStyle
```

Sources: [src/autocomplete.ts:656-720](), [src/data/opy/memberFunctions.ts:1-30]()

### Directive Completions

Preprocessing directive completions are provided after `#!` to offer available directives.

| Directive | Description |
|-----------|-------------|
| define | Creates a text-based macro |
| defineMember | Creates a member-accessible macro |
| mainFile | Specifies the main file for compilation |
| import | Imports code from another file |
| suppressWarnings | Suppresses specific warning types |
| extension | Activates a specific Workshop extension |
| translations | Sets up translation languages |

Sources: [src/data/opy/preprocessing.ts:1-40](), [src/autocomplete.ts:685-690]()

### String Entity Completions

String entity completions are provided after `\&` in strings, offering Unicode symbols by name.

| Entity | Description | Symbol |
|--------|-------------|--------|
| black_square | Black Square | ■ |
| white_square | White Square | □ |
| circle | Circle | ○ |
| triangle | Triangle | △ |
| diamond | Diamond | ◇ |

Sources: [src/data/opy/stringEntities.ts:1-30](), [src/autocomplete.ts:680-684]()

## Signature Help

Signature help provides function parameter information while typing function arguments:

```mermaid
flowchart TD
    classDef nodeStyle stroke:#333,stroke-width:1px

    TypeFunction["User types function call"] --> SignatureProvider["SignatureHelpProvider"]
    SignatureProvider --> CompleteSig["completeSig() function"]
    CompleteSig --> AnalyzeFunction["Analyze function name"]
    AnalyzeFunction --> GetFunctionInfo["Get function metadata"]
    GetFunctionInfo --> |"Built-in function"| BuiltInInfo["Get from function definition"]
    GetFunctionInfo --> |"User-defined macro"| MacroInfo["Get from user macros"]
    GetFunctionInfo --> |"AST macro"| AstMacroInfo["Get from AST macros"]
    
    BuiltInInfo --> BuildSignature["Build SignatureInformation"]
    MacroInfo --> BuildSignature
    AstMacroInfo --> BuildSignature
    
    BuildSignature --> AddParameters["Add parameter information"]
    AddParameters --> HighlightActive["Highlight active parameter"]
    HighlightActive --> ReturnSignature["Return SignatureHelp"]

    class TypeFunction,SignatureProvider,CompleteSig,AnalyzeFunction,GetFunctionInfo,BuiltInInfo,MacroInfo,AstMacroInfo,BuildSignature,AddParameters,HighlightActive,ReturnSignature nodeStyle
```

Sources: [src/extension.ts:132-139](), [src/autocomplete.ts:792-880]()

## Implementation Highlights

### Context Detection

The autocompletion system analyzes the text around the cursor to determine the appropriate completion context:

```typescript
// Determine if we're providing member completions
if (currentLine.substring(0, position.character).endsWith(".")) {
    return processMemberAccessCompletions(document, position);
}

// Determine if we're providing string entity completions
if (currentLine.substring(0, position.character).endsWith("\\&")) {
    return stringEntitiesCompList;
}

// Determine if we're providing directive completions
if (currentLine.substring(0, position.character).match(/^#\!(\w*)$/)) {
    return preprocessingDirectivesList;
}
```

Sources: [src/autocomplete.ts:623-690]()

### Documentation Generation

The system automatically generates documentation for completion items, including:
- Function descriptions
- Parameter information
- Return type information
- Default values
- Examples (for some built-in functions)

```typescript
// Example documentation generation for a function
item.documentation = new vscode.MarkdownString()
    .appendMarkdown(`**${funcName}**\n\n`)
    .appendMarkdown(`${func.description}\n\n`)
    .appendMarkdown("**Parameters:**\n");

if (func.args) {
    for (const arg of func.args) {
        item.documentation.appendMarkdown(`- \`${arg.name}\`: ${arg.description}\n`);
    }
}

item.documentation.appendMarkdown(`\n**Returns:** ${getReturnTypeString(func.return)}`);
```

Sources: [src/autocomplete.ts:500-550]()

## Conclusion

The OverPy autocompletion system is a sophisticated component that significantly enhances the developer experience. By providing contextual code suggestions, documentation, and parameter help, it streamlines the development of Overwatch Workshop game modes.

Key strengths of the system include:
- Comprehensive coverage of language constructs
- Dynamic updates based on user-defined entities
- Context-sensitive suggestions
- Rich documentation display
- Integration with the VS Code extension ecosystem

The system is designed to be both powerful and extensible, allowing for future enhancements as the OverPy language evolves.

Sources: [src/autocomplete.ts:1-880](), [src/extension.ts:49-139]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This page documents the configuration options available for the OverPy VS Code extension. Understanding these configuration settings is essential for optimizing your workflow when developing Overwatch Workshop game modes. For information about compiler directives and preprocessing options, see [Macros and Constants](#2.4).

## VS Code Extension Settings

The OverPy VS Code extension provides several configuration options that can be adjusted through the VS Code settings interface.

| Setting | Description | Default |
|---------|-------------|---------|
| `overpy.workshopLanguage` | The language of the compiled workshop code | `"en-US"` |
| `overpy.compileOnSave` | Whether to automatically compile the file on save | `true` |
| `overpy.onlySaveOnMainFile` | Only compile automatically when saving the main file (not modules) | `false` |
| `overpy.addTemplateOnNewFile` | Automatically add the starter template to new .opy files | `true` |
| `overpy.showElementCountOnCompile` | Show the number of elements used in the compiled code | `true` |

Sources: [src/extension.ts:79-119](), [src/extension.ts:142-155]()

## Accessing Settings in VS Code

To access these settings:
1. Open VS Code
2. Go to File > Preferences > Settings
3. Type "overpy" in the search bar
4. Adjust the settings as needed

## Settings Details

### Workshop Language Setting

The `overpy.workshopLanguage` setting determines the target language for the compiled workshop code. This is particularly important if you need to paste the code into Overwatch with a non-English game client.

```mermaid
flowchart TD
    UserSetting["User selects language setting"]
    VSCodeConfig["overpy.workshopLanguage"]
    CompileCommand["compile() command"]
    DecompileCommand["decompile() command"]
    LocalizationSystem["Localization System"]
    
    UserSetting -->|configures| VSCodeConfig
    VSCodeConfig -->|read by| CompileCommand
    VSCodeConfig -->|read by| DecompileCommand
    LocalizationSystem -->|provides translations| CompileCommand
    LocalizationSystem -->|provides translations| DecompileCommand
```

OverPy supports all languages available in Overwatch, including:
- `"en-US"` (English)
- `"de-DE"` (German)
- `"es-ES"` (European Spanish)
- `"fr-FR"` (French)
- `"ja-JP"` (Japanese)
- `"zh-CN"` (Simplified Chinese)
- And other supported languages

Sources: [src/extension.ts:79-80](), [src/extension.ts:107-108](), [demo.html:73-87](), [generate-the-other-languages-doc.js:1-201]()

### Compile on Save

When `overpy.compileOnSave` is enabled, the extension will automatically compile your OverPy code whenever you save a file. This setting streamlines the development workflow by eliminating the need to manually execute the compile command after each edit.

```mermaid
flowchart TD
    SaveEvent["File Save Event"]
    CompileOnSaveSetting["overpy.compileOnSave"]
    MainFileCheck["File is main file?"]
    CompileCommand["overpy.compile"]
    
    SaveEvent -->|triggers| CompileOnSaveSetting
    CompileOnSaveSetting -->|if true| MainFileCheck
    MainFileCheck -->|if true or onlySaveOnMainFile false| CompileCommand
```

The extension checks this setting within the `onDidSaveTextDocument` event handler and executes the compile command when appropriate.

Sources: [src/extension.ts:141-145]()

### Only Save on Main File

When `overpy.onlySaveOnMainFile` is enabled, automatic compilation will only occur when saving the main file of your project, not when saving included modules. This is useful for larger projects with multiple files to avoid unnecessary compilations.

The main file is determined by either:
- The currently active file (if it doesn't use the `#!mainFile` directive)
- The file specified in a `#!mainFile` directive (if the active file contains this directive)

Sources: [src/extension.ts:141-145]()

### Add Template on New File

When `overpy.addTemplateOnNewFile` is enabled, new .opy files will automatically be populated with the OverPy starter template. This template includes basic settings and example rules to help you get started quickly.

The extension checks this setting within the `onDidOpenTextDocument` event handler:

```mermaid
flowchart TD
    OpenEvent["File Open Event"]
    TemplateCheck["overpy.addTemplateOnNewFile"]
    EmptyCheck["File is empty?"]
    InsertTemplate["Insert template"]
    
    OpenEvent -->|triggers| TemplateCheck
    TemplateCheck -->|if true| EmptyCheck
    EmptyCheck -->|if true| InsertTemplate
```

Sources: [src/extension.ts:147-155](), [src/extension.ts:13-47]()

### Show Element Count on Compile

When `overpy.showElementCountOnCompile` is enabled, the extension will display the number of elements used in your compiled code as part of the success message. This helps you monitor your element usage, which is important since Workshop has a limit on the number of elements that can be used.

Sources: [src/extension.ts:118-119]()

## Configuration Implementation

The VS Code extension retrieves configuration settings through the VS Code Configuration API:

```typescript
const configuredLanguage = vscode.workspace.getConfiguration("overpy").workshopLanguage;
const showElementCount = vscode.workspace.getConfiguration("overpy").showElementCountOnCompile;
```

The diagram below illustrates how configuration values flow through the extension:

```mermaid
flowchart TD
    UserSettings["User Settings"]
    VSCodeAPI["VS Code Config API"]
    ExtensionCommands["Extension Commands"]
    EventHandlers["Event Handlers"]
    CompilerSystem["Compiler System"]
    
    UserSettings -->|stored in| VSCodeAPI
    VSCodeAPI -->|accessed by| ExtensionCommands
    VSCodeAPI -->|accessed by| EventHandlers
    EventHandlers -->|may trigger| ExtensionCommands
    ExtensionCommands -->|pass config to| CompilerSystem
    
    subgraph "Extension Commands"
        insertTemplate["overpy.insertTemplate"]
        compile["overpy.compile"]
        decompile["overpy.decompile"]
    end
    
    subgraph "Event Handlers"
        onSave["onDidSaveTextDocument"]
        onOpen["onDidOpenTextDocument"]
    end
```

Sources: [src/extension.ts:49-298]()

## Configuration in the Web Interface

The web interface (demo page) has its own language configuration via a dropdown menu. This setting is independent of the VS Code extension settings and is used for both compilation and decompilation operations in the web environment.

```mermaid
flowchart TD
    LanguageDropdown["Language Dropdown"]
    CompileButton["Compile Button"]
    DecompileButton["Decompile Button"]
    demoCompile["demoCompile() function"]
    demoDecompile["demoDecompile() function"]
    Compiler["OverPy Compiler"]
    
    LanguageDropdown -->|provides language to| demoCompile
    LanguageDropdown -->|provides language to| demoDecompile
    CompileButton -->|triggers| demoCompile
    DecompileButton -->|triggers| demoDecompile
    demoCompile -->|calls with language| Compiler
    demoDecompile -->|calls with language| Compiler
```

Sources: [demo.html:72-88](), [demo.html:351-407]()

## Related Configuration Topics

The OverPy system also supports in-code configuration through various directives and settings:

1. Custom Game Settings - Configure in-game parameters using the `settings` keyword
2. Compiler Directives - Control compilation behavior with `#!` directives
3. Autocompletion Configuration - The VS Code extension provides context-aware suggestions

For more information on these topics, refer to these related pages:
- [Workshop Settings](#6.4) for custom game settings
- [Macros and Constants](#2.4) for compiler directives
- [Autocompletion](#4.2) for information about code assistance features

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [webui/css/workshop.css](webui/css/workshop.css)
- [webui/js/workshop.js](webui/js/workshop.js)
- [webui/todo.txt](webui/todo.txt)
- [webui/workshop.html](webui/workshop.html)

</details>



This document describes the web-based interfaces provided by OverPy for compiling and decompiling Overwatch Workshop code. The web interface consists of two main components: a lightweight demo page for quick code conversion and a comprehensive Workshop UI for more advanced game mode development. For information about the VS Code Extension, see [VS Code Extension](#4).

## Overview

OverPy provides web interfaces that allow users to work with Overwatch Workshop code without installing the VS Code extension. These interfaces leverage the core OverPy compiler and decompiler to transform code between OverPy's syntax and Workshop's format.

```mermaid
graph TD
    subgraph "Web Interfaces"
        DemoPage["Demo Page\n(demo.html)"]
        WorkshopUI["Workshop UI\n(webui/workshop.html)"]
    end
    
    subgraph "Core OverPy Components"
        Compiler["OverPy Compiler"]
        Decompiler["Workshop Decompiler"]
        Localization["Localization System"]
    end
    
    DemoPage --> Compiler
    DemoPage --> Decompiler
    WorkshopUI --> Compiler
    WorkshopUI --> Decompiler
    Localization --> DemoPage
    Localization --> WorkshopUI
    
    Compiler --> WorkshopCode["Workshop Code"]
    WorkshopCode --> Decompiler
    Decompiler --> OverPyCode["OverPy Code"]
    OverPyCode --> Compiler
```

Sources: [demo.html:1-411](), [webui/workshop.html:1-519](), [webui/js/workshop.js:1-1310]()

## Demo Interface

The demo interface provides a simple, lightweight environment for converting code between OverPy and Workshop formats. It's designed for quick testing and demonstration of the OverPy language capabilities.

### Components and Layout

The demo interface consists of three main text areas:
- Workshop text area (left): For pasting Workshop code to be decompiled
- OverPy text area (center): For writing or viewing OverPy code
- Compiled text area (right): For viewing the compiled Workshop output

The interface also includes:
- Language selector for handling multiple language translations
- "Add example text" button for quick demos
- Compile and Decompile buttons

```mermaid
graph TD
    subgraph "Demo Interface"
        WorkshopTextArea["Workshop Text Area"]
        OverpyEditor["OverPy Editor\n(CodeMirror)"]
        CompiledTextArea["Compiled Text Area"]
        LanguageSelect["Language Selector"]
        CompileButton["Compile Button"]
        DecompileButton["Decompile Button"]
        ExampleButton["Add Example Text"]
    end
    
    WorkshopTextArea -- "decompile()" --> DecompileButton
    DecompileButton --> OverpyEditor
    OverpyEditor -- "compile()" --> CompileButton
    CompileButton --> CompiledTextArea
    ExampleButton --> OverpyEditor
    LanguageSelect --> CompileButton
    LanguageSelect --> DecompileButton
```

Sources: [demo.html:69-109]()

### Code Editor Implementation

The demo page uses CodeMirror for the OverPy editor, providing:
- Syntax highlighting for OverPy code
- Line numbering
- Auto-indentation
- Document persistence (saving editor state between sessions)

The CodeMirror configuration includes a custom language definition for OverPy that handles the syntax highlighting rules for:
- Keywords
- Functions
- Variables
- Strings
- Comments
- Operators

```mermaid
graph TD
    subgraph "CodeMirror Implementation"
        CM["CodeMirror Core"]
        SyntaxHL["Syntax Highlighting"]
        DocPersist["Document Persistence"]
        KeyHandling["Keyboard Shortcuts"]
        OPYLanguage["OverPy Language Definition"]
    end
    
    OPYLanguage --> SyntaxHL
    SyntaxHL --> CM
    DocPersist --> CM
    KeyHandling --> CM
    CM --> Editor["Editor Instance"]
    
    subgraph "Language Definition"
        TokenFn["token() Function"]
        StartState["startState() Function"]
        HighlightStyles["OverPy Highlight Styles"]
    end
    
    TokenFn --> OPYLanguage
    StartState --> OPYLanguage
    HighlightStyles --> SyntaxHL
```

Sources: [demo.html:112-155](), [demo.html:156-342]()

### Compilation and Decompilation

The demo interface interacts with OverPy's core compiler and decompiler through two main functions:

1. `demoCompile()`: Takes the OverPy code from the editor, compiles it using the selected language, and displays the results, including:
   - Element count
   - Extension points (if applicable)
   - Compilation warnings

2. `demoDecompile()`: Takes the Workshop code from the text area and runs it through the decompiler to produce OverPy code.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Demo UI"
    participant Compiler as "OverPy Compiler"
    participant Decompiler as "Workshop Decompiler"
    
    User->>UI: Click "Compile"
    UI->>Compiler: compile(overpyText, language)
    Compiler-->>UI: compilationResult
    UI->>UI: Display results and warnings
    
    User->>UI: Click "Decompile"
    UI->>Decompiler: decompileAllRules(workshopText, language)
    Decompiler-->>UI: decompiled OverPy code
    UI->>UI: Update editor with decompiled code
```

Sources: [demo.html:345-408]()

## Workshop UI

The Workshop UI provides a comprehensive environment for creating and editing Overwatch Workshop game modes. It offers a visual interface similar to the in-game Workshop editor but with enhanced features and capabilities.

### Interface Layout and Components

The Workshop UI is organized into several key areas:

1. Header Bar:
   - Rules section with rule count
   - Import/Export controls
   - Custom Game Settings editor
   - Variable and Subroutine name editors
   - Extension manager
   - Save/Compile button

2. Rules Panel:
   - List of rules with collapsible sections
   - Rule events and attributes
   - Conditions and actions for each rule

3. Modal Editors:
   - Action/Condition editor
   - Variables editor
   - Subroutines editor
   - Extensions editor
   - Custom game settings editor

```mermaid
graph TD
    subgraph "Workshop UI Structure"
        Header["Header Bar"]
        RulesPanel["Rules Panel"]
        
        subgraph "Modal Editors"
            ActionEditor["Action/Condition Editor"]
            VariablesEditor["Variables Editor"]
            SubroutinesEditor["Subroutines Editor"]
            ExtensionsEditor["Extensions Editor"]
            SettingsEditor["Custom Game Settings"]
            ImportScreen["Import Screen"]
            InfoScreen["Info Screen"]
        end
    end
    
    Header -- "Rule Management" --> RulesPanel
    Header -- "Edit Variables" --> VariablesEditor
    Header -- "Edit Subroutines" --> SubroutinesEditor
    Header -- "Edit Extensions" --> ExtensionsEditor
    Header -- "Edit Settings" --> SettingsEditor
    Header -- "Import" --> ImportScreen
    Header -- "Info" --> InfoScreen
    RulesPanel -- "Edit Action/Condition" --> ActionEditor
```

Sources: [webui/workshop.html:20-56](), [webui/workshop.html:162-316]()

### Rule Management

The Workshop UI provides a robust interface for managing game rules:

- Adding, copying, and deleting rules
- Enabling/disabling rules
- Managing rule events (eachPlayer, globalVariable, etc.)
- Organizing conditions and actions within rules
- Collapsible rule sections for improved navigation

Each rule can have:
- A name
- An event trigger
- Event parameters (teams, players)
- A set of conditions
- A set of actions

The UI supports standard operations like selecting multiple rules, copying/pasting, and reordering rules.

```mermaid
graph TD
    subgraph "Rule Structure"
        Rule["Rule"]
        RuleName["Rule Name"]
        EventTrigger["Event Trigger"]
        EventParams["Event Parameters"]
        Conditions["Conditions Section"]
        Actions["Actions Section"]
    end
    
    Rule --> RuleName
    Rule --> EventTrigger
    Rule --> EventParams
    Rule --> Conditions
    Rule --> Actions
    
    Conditions --> Condition1["Condition"]
    Conditions --> Condition2["Condition"]
    Actions --> Action1["Action"]
    Actions --> Action2["Action"]
    Actions --> Action3["Control Flow\n(if/for/while)"]
    Action3 --> NestedAction["Nested Action"]
```

Sources: [webui/workshop.html:57-160](), [webui/js/workshop.js:305-390]()

### Action and Condition Editor

The action/condition editor provides a structured interface for editing Workshop actions and conditions:

- Dropdown selectors for function types
- Parameter editing with appropriate input types
- Support for nested functions and parameters
- Comment editing
- Type-appropriate input controls (numbers, strings, dropdowns)
- Array operations (add, remove, reorder elements)

```mermaid
graph TD
    subgraph "Action/Condition Editor"
        EditorTitle["Editor Title"]
        Comment["Comment Field"]
        Function["Function Selection"]
        Parameters["Parameter List"]
    end
    
    Function --> Parameter1["Parameter 1"]
    Function --> Parameter2["Parameter 2"]
    Parameter1 --> NestedFunction["Nested Function"]
    NestedFunction --> NestedParam1["Nested Parameter"]
    
    subgraph "Parameter Types"
        NumberInput["Number Input"]
        StringInput["String Input"]
        DropdownInput["Dropdown Selection"]
        ArrayInput["Array Operations"]
    end
    
    Parameters --> NumberInput
    Parameters --> StringInput
    Parameters --> DropdownInput
    Parameters --> ArrayInput
    ArrayInput --> ArrayAdd["Add Element"]
    ArrayInput --> ArrayRemove["Remove Element"]
    ArrayInput --> ArrayReorder["Reorder Elements"]
```

Sources: [webui/workshop.html:427-469](), [webui/js/workshop.js:752-784]()

### Localization Support

The Workshop UI includes comprehensive localization support, allowing users to work in multiple languages:

- Interface text translation
- Workshop keyword translation
- Support for all languages available in Overwatch
- Language-specific fonts for different character sets (Latin, Korean, Japanese, Chinese)

The localization is integrated with the OverPy core localization system, which pulls strings from the Overwatch game files.

```mermaid
graph TD
    subgraph "Localization System"
        LanguageSelector["Language Selector"]
        TranslationFunction["translate() Function"]
        LocalizedStrings["Localized Strings"]
    end
    
    LanguageSelector --> TranslationFunction
    TranslationFunction --> UIElements["UI Elements"]
    LocalizedStrings --> TranslationFunction
    
    subgraph "Language Support"
        EnUS["English [en-US]"]
        DeDE["German [de-DE]"]
        EsES["Spanish (EU) [es-ES]"]
        JaJP["Japanese [ja-JP]"]
        ZhCN["Chinese [zh-CN]"]
        OtherLangs["Other Languages..."]
    end
    
    EnUS --> LocalizedStrings
    DeDE --> LocalizedStrings
    EsES --> LocalizedStrings
    JaJP --> LocalizedStrings
    ZhCN --> LocalizedStrings
    OtherLangs --> LocalizedStrings
```

Sources: [webui/workshop.html:72-87](), [webui/js/workshop.js:149-173](), [webui/css/workshop.css:78-184]()

### Data Flow and Integration

The Workshop UI integrates with the OverPy core through several key functions:

1. `compileGamemode()`: Processes the current ruleset and compiles it to Workshop code
2. `decompile()`: Imports Workshop code and converts it to the internal rule representation
3. `displayAst()`: Renders the Abstract Syntax Tree (AST) as readable code in the UI
4. `adjustAstForWorkshop()`: Transforms AST nodes for Workshop compatibility

```mermaid
sequenceDiagram
    participant UI as "Workshop UI"
    participant Compiler as "OverPy Compiler"
    participant Decompiler as "Workshop Decompiler"
    
    UI->>UI: Edit Rules/Actions/Conditions
    UI->>UI: compileGamemode()
    UI->>Compiler: Process rulesets
    Compiler-->>UI: compilationResult
    UI->>UI: Save to clipboard
    
    UI->>UI: Import Workshop Code
    UI->>Decompiler: decompileAllRulesToAst()
    Decompiler-->>UI: [customGameSettings, rules]
    UI->>UI: Process and display rules
    
    UI->>UI: Edit Action/Condition
    UI->>UI: adjustAstForWorkshop()
    UI->>UI: Update UI with changes
```

Sources: [webui/js/workshop.js:226-304](), [webui/js/workshop.js:391-521]()

### Custom Game Settings Editor

The Workshop UI includes a comprehensive editor for Custom Game Settings:

- Game mode selection
- Map selection
- Hero roster customization
- Game-specific parameters
- Team settings
- Hero-specific settings

These settings are organized hierarchically in the UI, with collapsible sections for better organization.

```mermaid
graph TD
    subgraph "Custom Game Settings"
        MainSettings["Main Settings"]
        GamemodeSettings["Gamemode Settings"]
        HeroSettings["Hero Settings"]
        LobbySettings["Lobby Settings"]
    end
    
    GamemodeSettings --> General["General Settings"]
    GamemodeSettings --> Skirmish["Skirmish Settings"]
    GamemodeSettings --> OtherModes["Other Game Modes"]
    
    HeroSettings --> Team1["Team 1 Heroes"]
    HeroSettings --> Team2["Team 2 Heroes"]
    
    Team1 --> EnabledHeroes1["Enabled Heroes"]
    Team1 --> HeroSettings1["Hero-Specific Settings"]
    Team2 --> EnabledHeroes2["Enabled Heroes"]
    Team2 --> HeroSettings2["Hero-Specific Settings"]
    
    MainSettings --> Description["Game Description"]
    MainSettings --> ModeName["Mode Name"]
```

Sources: [webui/workshop.html:346-421](), [webui/js/workshop.js:490-502]()

## Technical Implementation Details

### Frontend Technologies

The web interfaces are built using several key technologies:

1. **Demo Interface**:
   - Pure HTML, CSS, and JavaScript
   - CodeMirror editor for syntax highlighting and editing features
   - OverPy standalone JavaScript bundle

2. **Workshop UI**:
   - Vue.js for reactive UI components
   - Custom CSS styling to match Overwatch's aesthetic
   - Vue-Select for dropdown components
   - Toastify for notification messages

```mermaid
graph TD
    subgraph "Frontend Technologies"
        HTML["HTML Structure"]
        CSS["CSS Styling"]
        JavaScript["JavaScript Logic"]
        VueJS["Vue.js Framework"]
        CodeMirror["CodeMirror Editor"]
    end
    
    VueJS --> DemoPage["Demo Page"]
    VueJS --> WorkshopComponents["Vue Components"]
    CodeMirror --> DemoPage
    HTML --> DemoPage
    HTML --> WorkshopUI["Workshop UI"]
    CSS --> DemoPage
    CSS --> WorkshopUI
    JavaScript --> DemoPage
    JavaScript --> WorkshopUI
    WorkshopComponents --> WorkshopUI
```

Sources: [demo.html:25-66](), [webui/workshop.html:8-16](), [webui/css/workshop.css:1-1332]()

### Data Processing and AST Handling

The web interfaces work extensively with Abstract Syntax Trees (ASTs) to represent and manipulate the Workshop code structure:

1. **AST Generation**: Converting between text representations and AST structures
2. **AST Transformation**: Modifying ASTs for display and processing
3. **AST Rendering**: Converting ASTs to human-readable code with proper formatting

The Workshop UI includes functions for:
- Rebuilding ASTs when function types change
- Adjusting ASTs for Workshop compatibility
- Displaying ASTs with proper syntax highlighting and formatting
- Adding, removing, and reordering AST nodes

```mermaid
graph TD
    subgraph "AST Processing"
        TextWorkshop["Workshop Text"]
        TextOverPy["OverPy Text"]
        AstWorkshop["Workshop AST"]
        AstOverPy["OverPy AST"]
        DisplayedCode["UI Displayed Code"]
    end
    
    TextWorkshop -- "decompileAllRulesToAst()" --> AstOverPy
    AstOverPy -- "adjustAstForWorkshop()" --> AstWorkshop
    AstWorkshop -- "displayAst()" --> DisplayedCode
    AstWorkshop -- "compileRules()" --> TextWorkshop
    TextOverPy -- "compile()" --> TextWorkshop
```

Sources: [webui/js/workshop.js:306-408](), [webui/js/workshop.js:529-721](), [webui/js/workshop.js:785-1310]()

## Summary

The OverPy web interfaces provide flexible, browser-based access to the OverPy compiler and decompiler functionality. They range from a simple demo page for quick conversions to a full-featured Workshop UI that rivals the in-game editor while adding enhanced capabilities.

These interfaces make OverPy accessible to users without requiring installation of the VS Code extension, allowing for quick editing, testing, and sharing of Workshop code. The Workshop UI in particular provides a comprehensive environment for developing complex game modes with support for all aspects of the Workshop syntax.

---

# Page: Using the Demo

# Using the Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)

</details>



This page provides a comprehensive guide to using the OverPy web demo, an online interface that allows you to compile OverPy code to Workshop code and decompile Workshop code back to OverPy without installing any software. For information about the VS Code extension, see [VS Code Extension](#4).

## Demo Interface Overview

The OverPy web demo features a three-panel interface designed for efficient code translation between OverPy and Workshop formats.

```mermaid
flowchart TD
    subgraph "OverPy Web Demo Interface"
        WSPanel["Workshop Text Panel"] 
        OPYPanel["OverPy Text Panel"]
        CompPanel["Compiled Text Panel"]
        
        LangSelect["Language Selector"]
        DecompileBtn["Decompile Button"]
        CompileBtn["Compile Button"]
        ExampleBtn["Add Example Text Button"]
    end
    
    WSPanel -->|"decompileAllRules()"| OPYPanel
    OPYPanel -->|"compile()"| CompPanel
    
    LangSelect -->|"affects"| CompileBtn
    LangSelect -->|"affects"| DecompileBtn
    ExampleBtn -->|"adds sample code"| OPYPanel
```

The interface consists of three main panels:

1. **Workshop Text Panel** (left): Where you paste Workshop code for decompilation
2. **OverPy Text Panel** (center): Where you write or view decompiled OverPy code
3. **Compiled Text Panel** (right): Where the compiled Workshop code appears

Each panel displays line and column position information at the bottom to help with code navigation.

Sources: [demo.html:91-109]()

## Accessing the Demo

The OverPy web demo is available at the project's GitHub repository through the demo.html file. You can either:

1. Clone the repository and open demo.html locally
2. Access an online hosted version if available

The demo works entirely in your browser without requiring any server-side processing.

Sources: [demo.html:18-23]()

## Compiling OverPy Code

The compilation process converts your OverPy code into Workshop code that can be directly used in Overwatch.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "OverPy Panel" as OPY
    participant "compile()" as Compile
    participant "Compiled Panel" as Result
    
    User->>OPY: Write OverPy code
    User->>Compile: Click "Compile" button
    Compile->>Compile: Process code with selected language
    Compile->>Result: Display Workshop code
    Compile->>Result: Show element count
    Compile->>Result: Show extension points (if any)
    Compile->>Result: Display warnings (if any)
```

To compile OverPy code:

1. Enter your OverPy code in the center panel
2. Select your desired language from the dropdown
3. Click the "Compile" button (or use Ctrl+S)
4. View the results in the right panel

The compilation output includes:
- Element count (rules, variables, etc.)
- Extension point usage (if applicable)
- Any warnings encountered during compilation
- The compiled Workshop code

Sources: [demo.html:367-391]()

## Decompiling Workshop Code

The decompilation process converts Workshop code back into OverPy code for easier editing and maintenance.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "Workshop Panel" as WS
    participant "decompileAllRules()" as Decompile
    participant "OverPy Panel" as Result
    
    User->>WS: Paste Workshop code
    User->>Decompile: Click "Decompile" button
    Decompile->>Decompile: Process code with selected language
    Decompile->>Result: Display OverPy code
    Note over User,Result: Important: Only supports code copied directly from Overwatch
```

To decompile Workshop code:

1. Copy code directly from Overwatch and paste it into the left panel
2. Select the appropriate language from the dropdown
3. Click the "Decompile" button
4. View the resulting OverPy code in the center panel

**Important Note**: The decompiler only supports code copied directly from Overwatch. If you wish to decompile code generated by a third-party tool (including OverPy), paste it into Overwatch first and then copy it back out.

Sources: [demo.html:351-365](), [demo.html:94]()

## Language Support

The demo supports multiple languages for both compilation and decompilation processes, matching the language options available in Overwatch.

| Language Code | Language Name      |
|---------------|-------------------|
| en-US         | English           |
| de-DE         | German            |
| es-ES         | Spanish (EU)      |
| es-MX         | Spanish (AL)      |
| fr-FR         | French            |
| it-IT         | Italian           |
| ja-JP         | Japanese          |
| ko-KR         | Korean            |
| pl-PL         | Polish            |
| pt-BR         | Portuguese        |
| ru-RU         | Russian           |
| th-TH         | Thai              |
| zh-CN         | Simplified Chinese|
| zh-TW         | Traditional Chinese|

Language selection affects both the compilation and decompilation processes, ensuring that the resulting code aligns with your chosen language in Overwatch.

Sources: [demo.html:73-87]()

## Additional Features

### Example Text

The demo includes an "Add example text" button that inserts sample OverPy code to help you get started. This sample code demonstrates:
- Custom game settings configuration
- Rule creation with conditions and actions
- Basic OverPy syntax patterns

Sources: [demo.html:393-400](), [demo.html:115-149]()

### Keyboard Shortcuts

The demo implements keyboard shortcuts to enhance productivity:
- **Ctrl+S**: Compile the current OverPy code (same as clicking the Compile button)

Sources: [demo.html:403-408]()

### Code Editor Features

The OverPy editor panel includes several developer-friendly features:
- Syntax highlighting for OverPy code
- Auto-indentation
- Bracket matching
- Command history (undo/redo)
- Tab completion

Sources: [demo.html:339-342]()

## Technical Implementation

The web demo connects to the OverPy compiler and decompiler through JavaScript interfaces, as shown in the diagram below:

```mermaid
flowchart TD
    subgraph "Web Demo Interface"
        UI["User Interface"]
        demoCompile["demoCompile() Function"]
        demoDecompile["demoDecompile() Function"]
    end
    
    subgraph "OverPy Core"
        compile["compile() Function"]
        decompileAllRules["decompileAllRules() Function"]
    end
    
    UI -->|"calls"| demoCompile
    UI -->|"calls"| demoDecompile
    
    demoCompile -->|"invokes"| compile
    demoDecompile -->|"invokes"| decompileAllRules
    
    compile -->|"returns"| demoCompile
    decompileAllRules -->|"returns"| demoDecompile
    
    demoCompile -->|"updates"| UI
    demoDecompile -->|"updates"| UI
```

The demo uses the following key components:

1. **CodeMirror Editor**: Powers the OverPy code panel with syntax highlighting and editor features
2. **OverPy Standalone Module**: Contains the compilation and decompilation logic
3. **User Interface Elements**: HTML elements for input, output, and control

The `demoCompile()` and `demoDecompile()` functions act as bridges between the UI and the OverPy core functions.

Sources: [demo.html:112](), [demo.html:153-166](), [demo.html:351-365](), [demo.html:367-391]()

## Error Handling

The demo includes basic error handling for both compilation and decompilation processes:

1. **Compilation Errors**: When an error occurs during compilation, the error message is displayed in the compiled text panel
2. **Decompilation Errors**: When an error occurs during decompilation, an error message is displayed with a prompt to contact CactusPuppy (a contributor)

All errors are also logged to the browser console for debugging purposes.

Sources: [demo.html:357-359](), [demo.html:386-388]()

## Localization Support

The demo interfaces with OverPy's localization system to provide multi-language support. This system loads appropriate string translations based on the selected language, ensuring that both the input and output code use the correct language-specific terms and syntax.

The localization data is generated from Overwatch game files using a separate process detailed in the generate-the-other-languages-doc.js file.

Sources: [generate-the-other-languages-doc.js:1-201]()

---

# Page: Workshop UI

# Workshop UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webui/css/workshop.css](webui/css/workshop.css)
- [webui/js/workshop.js](webui/js/workshop.js)
- [webui/todo.txt](webui/todo.txt)
- [webui/workshop.html](webui/workshop.html)

</details>



The Workshop UI is a web-based graphical interface for creating, editing, and managing Overwatch Workshop game modes using OverPy. It provides a visual editor for rules, conditions, actions, variables, and custom game settings, integrating with the OverPy compiler and decompiler to convert between OverPy code and Overwatch Workshop code.

## System Overview

The Workshop UI serves as a bridge between users and the OverPy compiler/decompiler systems. It allows users to import existing Workshop code, edit it visually, and export it back as Workshop code. This interface eliminates the need for users to directly manipulate the Abstract Syntax Tree (AST) or understand the complexities of OverPy code structure.

**Workshop UI System Architecture**

```mermaid
graph TD
    User["User"] --> WebUI["Workshop Web Interface"]
    WebUI --> Decompiler["Workshop Decompiler"]
    WebUI --> Compiler["OverPy Compiler"]
    
    Decompiler --> AST["Abstract Syntax Tree (AST)"]
    AST --> RuleEditor["Rule Editor"]
    AST --> ConditionEditor["Condition Editor"]
    AST --> ActionEditor["Action Editor"]
    
    WebUI --> VariableEditor["Variable Editor"]
    WebUI --> SubroutineEditor["Subroutine Editor"]
    WebUI --> SettingsEditor["Custom Game Settings Editor"]
    
    RuleEditor --> Compiler
    ConditionEditor --> Compiler
    ActionEditor --> Compiler
    VariableEditor --> Compiler
    SubroutineEditor --> Compiler
    SettingsEditor --> Compiler
    
    Compiler --> WSCode["Workshop Code Output"]
```

Sources: [webui/js/workshop.js:18-54](), [webui/workshop.html:22-57]()

## Core Components

The Workshop UI is built with Vue.js and consists of several key components that work together to provide a comprehensive editing experience.

### Vue Application Structure

The main Vue app (`app`) is initialized with a set of data properties, methods, and computed properties that power the UI:

```mermaid
classDiagram
    class VueApp {
        +data: AppData
        +methods: AppMethods
        +computed: AppComputed
    }
    
    class AppData {
        +rules: Rule[]
        +globalVariables: Variable[]
        +playerVariables: Variable[]
        +subroutines: Subroutine[]
        +customGameSettings: Object
        +uiSettings: Object
        +astToEdit: Ast
    }
    
    class Rule {
        +ruleAttributes: Object
        +children: Action[]
        +isCollapsed: boolean
        +isSelected: boolean
    }
    
    class Action {
        +name: string
        +args: Ast[]
        +type: string
        +isDisabled: boolean
        +isSelected: boolean
        +comment: string
    }
    
    class Ast {
        +name: string
        +args: Ast[]
        +type: string
        +parent: Ast
    }
    
    VueApp --> AppData
    AppData --> Rule
    Rule --> Action
    Action --> Ast
```

Sources: [webui/js/workshop.js:18-101](), [webui/js/workshop.js:4-8](), [webui/js/workshop.js:9-12]()

### Vue Components

The Workshop UI uses two main Vue components:

1. **function-display**: Renders AST nodes in a hierarchical, editable format
2. **cgs-values**: Renders and allows editing of Custom Game Settings values

Sources: [webui/js/workshop.js:5-8](), [webui/js/workshop.js:9-12]()

## UI Layout and Structure

The Workshop UI is organized into several sections, each dedicated to a specific aspect of Workshop editing:

**Main UI Structure**

```mermaid
graph TD
    MainUI["Main UI"] --> Header["Workshop Header"]
    MainUI --> RulesList["Rules List"]
    
    Header --> LeftControls["Left Controls (Info, Metrics, Import, Settings, Save)"]
    Header --> RightControls["Right Controls (Extensions, Variables, Subroutines, Rule Operations)"]
    
    RulesList --> Rule["Rule"]
    
    Rule --> RuleHeader["Rule Header (Name, Checkbox)"]
    Rule --> RuleContent["Rule Content"]
    
    RuleContent --> EventSection["Event Section"]
    RuleContent --> ConditionsActions["Conditions and Actions"]
    
    ConditionsActions --> Conditions["Conditions Section"]
    ConditionsActions --> Actions["Actions Section"]
    
    Conditions --> ConditionControls["Condition Controls"]
    Conditions --> ConditionsList["Conditions List"]
    
    Actions --> ActionControls["Action Controls"]
    Actions --> ActionsList["Actions List"]
```

Sources: [webui/workshop.html:22-162]()

### Dialogs and Editors

The Workshop UI includes several dialogs and editors that appear as overlays:

1. **AST Editor**: For editing conditions and actions
2. **Variable Editor**: For renaming global and player variables
3. **Subroutine Editor**: For renaming subroutines
4. **Extensions Editor**: For managing workshop extensions
5. **Custom Game Settings Editor**: For configuring game settings
6. **Import Dialog**: For importing workshop code
7. **Metrics Screen**: For viewing script diagnostics
8. **Info Screen**: For viewing information about the interface

Sources: [webui/workshop.html:162-346]()

## Functionality

### Decompilation Workflow

The decompilation process converts Workshop code into an editable format:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Workshop UI"
    participant Decompiler
    
    User->>WebUI: Paste Workshop code
    User->>WebUI: Click "OK"
    WebUI->>Decompiler: decompile(workshopCode)
    Decompiler->>WebUI: Return AST, rules, settings
    WebUI->>WebUI: adjustAstForWorkshop(ast)
    WebUI->>WebUI: Update UI with rules
    WebUI->>User: Display editable UI
```

The `decompile` method performs these key steps:
1. Calls the OverPy decompiler function `decompileAllRulesToAst`
2. Processes the custom game settings
3. Sets up global variables, player variables, and subroutines
4. Processes each rule's conditions and actions
5. Adjusts the AST for the Workshop UI

Sources: [webui/js/workshop.js:226-305]()

### Compilation Workflow

The compilation process converts the edited UI state back into Workshop code:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Workshop UI"
    participant Compiler
    
    User->>WebUI: Edit rules, conditions, actions
    User->>WebUI: Click "Save"
    WebUI->>WebUI: compileGamemode()
    WebUI->>Compiler: compileRules(rules)
    Compiler->>WebUI: Return Workshop code
    WebUI->>User: Copy code to clipboard
```

The `compileGamemode` method performs these key steps:
1. Clones the current rules
2. Processes rule attributes and conditions
3. Sets up global variables, player variables, and subroutines
4. Handles nested control flow structures (if, else, while, for)
5. Configures compilation settings (language, optimization)
6. Calls the OverPy compiler function `compileRules`

Sources: [webui/js/workshop.js:391-503]()

### AST Manipulation

The Workshop UI provides a visual way to manipulate the Abstract Syntax Tree (AST) that represents Workshop code:

1. The `displayAst` method converts an AST node into a human-readable string, handling operators, variables, functions, and literals.
2. The `adjustAstForWorkshop` method transforms AST nodes to conform to Workshop syntax, such as converting equality checks into comparison operations.

```mermaid
graph TD
    ASTNode["AST Node"] --> Type{{"Node Type?"}}
    
    Type -->|"Operator (==, !=, +, etc.)"| FormatOperator["Format as Operator Expression"]
    Type -->|"Variable"| FormatVariable["Format as Variable Reference"]
    Type -->|"Function"| FormatFunction["Format as Function Call"]
    Type -->|"Literal"| FormatLiteral["Format as Literal Value"]
    Type -->|"Control Flow"| FormatControlFlow["Format as Control Structure"]
    
    FormatOperator --> DisplayResult["Rendered AST Display"]
    FormatVariable --> DisplayResult
    FormatFunction --> DisplayResult
    FormatLiteral --> DisplayResult
    FormatControlFlow --> DisplayResult
```

Sources: [webui/js/workshop.js:529-721](), [webui/js/workshop.js:306-390]()

## Custom Game Settings

The Workshop UI allows editing of Custom Game Settings through a dedicated settings editor:

1. **Settings Categories**: Main, Lobby, Gamemodes, Heroes
2. **Setting Types**: Boolean, Number, String, Dropdown
3. **Hierarchical Structure**: Settings organized in a tree structure

Each setting is rendered with an appropriate input control based on its type:
- Checkboxes for boolean settings
- Number inputs with sliders for numeric settings
- Text areas for string settings
- Dropdowns for enumeration settings

Sources: [webui/workshop.html:346-421](), [webui/js/workshop.js:46-53]()

## Localization System

The Workshop UI supports multiple languages through a comprehensive localization system:

1. The `translate` method converts keywords to the current language
2. Language settings are configurable in the UI
3. Supported languages include English, German, Spanish, French, Japanese, Chinese, and more

```mermaid
graph TD
    TranslateFunc["translate(keyword, keywordObj, ...args)"] --> LangCheck{"Is keyword available\nin current language?"}
    
    LangCheck -->|"Yes"| UseCurrentLang["Use current language translation"]
    LangCheck -->|"No"| FallbackCheck{"Is keyword available\nin English?"}
    
    FallbackCheck -->|"Yes"| UseEnglish["Use English translation"]
    FallbackCheck -->|"No"| ThrowError["Throw error: Invalid keyword"]
    
    UseCurrentLang --> FormatArgs{"Contains format specifiers?"}
    UseEnglish --> FormatArgs
    
    FormatArgs -->|"Yes"| ReplaceArgs["Replace %1$s with args"]
    FormatArgs -->|"No"| ReturnResult["Return translation"]
    
    ReplaceArgs --> ReturnResult
```

Sources: [webui/js/workshop.js:150-173](), [webui/js/workshop.js:61-67]()

## Integration with OverPy

The Workshop UI integrates with the core OverPy systems through several key interfaces:

1. **Decompiler Integration**: Uses `decompileAllRulesToAst` to convert Workshop code to AST
2. **Compiler Integration**: Uses `compileRules` to convert rules back to Workshop code
3. **AST Manipulation**: Uses `decompile` and `Ast` constructor for AST operations
4. **Translation System**: Uses the OverPy localization system for multi-language support

The UI abstracts away the complexity of direct AST manipulation by providing visual editors for rules, conditions, and actions, while still preserving the full power and flexibility of the OverPy system.

Sources: [webui/js/workshop.js:226-305](), [webui/js/workshop.js:391-503]()

## UI Components Reference

The following table lists the main UI components and their functions:

| Component | Description | Source |
|-----------|-------------|--------|
| Rule Editor | Displays and allows editing of rules | [webui/workshop.html:58-161]() |
| Condition Editor | Displays and allows editing of conditions | [webui/workshop.html:96-126]() |
| Action Editor | Displays and allows editing of actions | [webui/workshop.html:127-156]() |
| AST Editor | Dialog for editing AST nodes | [webui/workshop.html:162-180]() |
| Variable Editor | Dialog for editing variable names | [webui/workshop.html:188-209]() |
| Subroutine Editor | Dialog for editing subroutine names | [webui/workshop.html:211-232]() |
| Extensions Editor | Dialog for managing extensions | [webui/workshop.html:233-268]() |
| Settings Editor | Dialog for editing custom game settings | [webui/workshop.html:346-422]() |
| Import Dialog | Dialog for importing workshop code | [webui/workshop.html:318-345]() |

The Workshop UI provides a comprehensive visual editing experience for Overwatch Workshop game modes, making it accessible to users without requiring deep knowledge of the underlying code structure.

---

# Page: Language Reference

# Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__dict__.ts](src/compiler/functions/__dict__.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/compiler/functions/__valueInArray__.ts](src/compiler/functions/__valueInArray__.ts)
- [src/compiler/functions/splitDictArray.ts](src/compiler/functions/splitDictArray.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/macros.ts](src/data/opy/macros.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/tests/results/functions.txt](src/tests/results/functions.txt)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This document provides a comprehensive reference for the OverPy language syntax and features. OverPy is a high-level language for the Overwatch Workshop with Python-like syntax, enabling more modern development practices. For information about compiler internals, see [Compiler Architecture](#2).

## Language Overview

OverPy is a language that compiles to Overwatch Workshop code. It features Python-inspired syntax while maintaining full compatibility with all Workshop features. The language supports both compilation from OverPy to Workshop code and decompilation from Workshop code to OverPy.

```mermaid
flowchart LR
    OPY["OverPy Code (.opy files)"] --> |"compile()"| WORKSHOP["Workshop Code"]
    WORKSHOP --> |"decompile()"| OPY
```

Sources: [README.md:3-5](), [src/extension.ts:113-116]()

## Basic Syntax

### Comments and Code Structure

OverPy uses Python-style comments and indentation:

- Line comments begin with `#`
- Multiline comments use `/* ... */`
- Indentation (4 spaces) is required for code blocks 
- Each line typically represents one Workshop instruction

```mermaid
flowchart TD
    OPY["OverPy Source File"] --> TOKENS["Tokens"]
    TOKENS --> AST["Abstract Syntax Tree"]
    
    subgraph "Code Structure"
        RULES["Rule Declarations"]
        SUBROUTINES["Subroutine Definitions"]
        GLOBALS["Global Declarations"]
        PREPROCESSOR["Preprocessor Directives"]
    end
    
    AST --> RULES
    AST --> SUBROUTINES
    AST --> GLOBALS
    AST --> PREPROCESSOR
```

Sources: [README.md:78-87]()

### Rules and Subroutines

Rules form the backbone of OverPy programs:

```
rule "Rule Name":
    # Rule content here
    action1()
    action2()
```

Subroutines provide reusable code blocks:

```
def mySubroutine():
    # Subroutine content here
    action1()
    action2()
```

Rules and subroutines can be annotated with metadata:

```
rule "Player event":
    @Event eachPlayer
    @Condition eventPlayer.isAlive()
    # Actions here
```

Sources: [README.md:84-114](), [src/data/opy/keywords.ts:47-50](), [src/data/opy/keywords.ts:241-244]()

## Data Types

OverPy supports the following data types:

| Type | Description | Example |
|------|-------------|---------|
| Number | Floating-point values | `3.14`, `-42` |
| Boolean | True/false values | `true`, `false` |
| String | Text values | `"Hello"`, `'World'` |
| Array | Collection of values | `[1, 2, "three"]` |
| Vector | 3D coordinate | `vect(x, y, z)` |
| Player | Player reference | `eventPlayer` |
| Dictionary | Key-value mapping | `{"key": value}` |
| Null | Empty/unset value | `null` |

Type annotations can be used to specify expected value types:

```
int          # Integer values
float        # Floating point values
bool         # Boolean values
```

Range-limited types are also supported:

```
int[-5:10]   # Integers between -5 and 10
float[0:1]   # Floats between 0 and 1
```

Sources: [src/data/opy/keywords.ts:36-40](), [src/data/opy/keywords.ts:96-99](), [src/data/opy/keywords.ts:122-126]()

## Variables

### Declaration and Scope

Variables must be declared before use:

```
globalvar score       # Global variable
playervar health      # Player variable
```

You can optionally specify an index or initialize the variable:

```
globalvar money 5     # Index 5
globalvar pos = vect(0, 0, 0)  # With initialization
```

Default variable names (A-Z, AA-DX) do not need declaration.

Sources: [README.md:125-131](), [src/data/opy/keywords.ts:127-130](), [src/data/opy/keywords.ts:204-207](), [src/utils/varNames.ts:113-138]()

### Variable Access

Global variables can be accessed directly by their name, while player variables are accessed through the player object:

```
score = 100           # Global variable
eventPlayer.health = 200  # Player variable
```

Arrays and dictionaries can be accessed using indices:

```
myArray[0] = "first"  # Array access
```

Sources: [README.md:171-181](), [src/compiler/functions/__valueInArray__.ts:24-71]()

## Operators

### Arithmetic Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `+` | Addition | `a + b` |
| `-` | Subtraction | `a - b` |
| `*` | Multiplication | `a * b` |
| `/` | Division | `a / b` |
| `%` | Modulo | `a % b` |
| `**` | Exponentiation | `a ** b` |

### Assignment Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `=` | Assignment | `a = b` |
| `+=` | Add and assign | `a += b` |
| `-=` | Subtract and assign | `a -= b` |
| `*=` | Multiply and assign | `a *= b` |
| `/=` | Divide and assign | `a /= b` |
| `%=` | Modulo and assign | `a %= b` |
| `**=` | Exponentiate and assign | `a **= b` |
| `min=` | Min and assign | `a min= b` |
| `max=` | Max and assign | `a max= b` |

### Comparison Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `==` | Equal to | `a == b` |
| `!=` | Not equal to | `a != b` |
| `<` | Less than | `a < b` |
| `<=` | Less than or equal to | `a <= b` |
| `>` | Greater than | `a > b` |
| `>=` | Greater than or equal to | `a >= b` |

### Logical Operators

| Operator | Description | Example |
|----------|-------------|---------|
| `and` | Logical AND | `a and b` |
| `or` | Logical OR | `a or b` |
| `not` | Logical NOT | `not a` |
| `in` | Membership test | `a in b` |

### Conditional Operator

The conditional (ternary) operator provides a compact if-else expression:

```
result = value_if_true if condition else value_if_false
```

Sources: [README.md:177-268](), [src/data/opy/keywords.ts:31-34](), [src/data/opy/keywords.ts:119-121](), [src/data/opy/keywords.ts:193-196](), [src/compiler/functions/__modifyVar__.ts:23-48]()

## Control Flow

### Conditional Statements

If/elif/else statements determine execution paths based on conditions:

```
if a == 1:
    doSomething()
elif a == 2:
    doSomethingElse()
else:
    doDefault()
```

### Loops

While loops execute as long as a condition is true:

```
while a < 10:
    a += 1
    wait()  # Important to prevent infinite loops
```

For loops iterate over a range of values:

```
globalvar i
for i in range(10):
    doSomething(i)  # Executes for i = 0, 1, 2, ..., 9
```

Different forms of range:
- `range(stop)` - from 0 to stop-1 with step 1
- `range(start, stop)` - from start to stop-1 with step 1
- `range(start, stop, step)` - from start to stop-1 with step

### Switch Statements

Switch statements provide a more efficient way to handle multiple conditions:

```
switch heroType:
    case Hero.ANA:
        healTeam()
        break
    case Hero.REINHARDT:
        shieldTeam()
        break
    default:
        fightNormally()
```

### Goto Statements

Gotos allow jumping to labeled positions:

```
if condition:
    goto label_1
doSomething()
label_1:
doSomethingElse()
```

Sources: [README.md:374-456](), [src/data/opy/keywords.ts:60-72](), [src/data/opy/keywords.ts:109-117](), [src/data/opy/keywords.ts:132-137](), [src/data/opy/keywords.ts:236-239](), [src/data/opy/keywords.ts:251-254]()

## Functions and Actions

### Function Syntax

OverPy uses a camelCase naming convention for functions:

```
setMatchTime(3600)        # Set match time to 3600 seconds
createEffect(...)         # Create an effect
```

Member functions operate on specific objects:

```
eventPlayer.teleport(position)  # Teleport player
myArray.append(value)           # Add to array
```

### Function Arguments

Arguments can be positional or named:

```
createEffect(players, Effect.SPHERE, Color.RED, position, 1.0)  # Positional
createEffect(effect=Effect.SPHERE, position=pos, radius=1.0)     # Named
```

Many functions have default arguments:

```
wait()  # Equivalent to wait(0.016, Wait.IGNORE_CONDITION)
```

### List Comprehensions

OverPy supports Python-like list comprehensions:

```
# Filter array
[player for player in getAllPlayers() if player.isAlive()]

# Map array
[player.getPosition() for player in getAllPlayers()]

# Map with index
[value * i for value, i in myArray]
```

### Built-in Macros

OverPy provides many built-in utility macros:

```
print(value)               # Debug output
hudHeader(text="Title")    # Display HUD header
getAllPlayers()            # Get all players
timeToString(seconds)      # Format time as H:MM:SS
```

Sources: [README.md:133-161](), [src/data/opy/macros.ts:30-527](), [src/autocomplete.ts:399-453]()

## Annotations and Metadata

Rule annotations provide metadata for rule execution:

| Annotation | Description | Example |
|------------|-------------|---------|
| `@Event` | Trigger event | `@Event eachPlayer` |
| `@Condition` | Rule condition | `@Condition eventPlayer.isAlive()` |
| `@Team` | Team restriction | `@Team 1` |
| `@Hero` | Hero restriction | `@Hero widowmaker` |
| `@Slot` | Player slot restriction | `@Slot 0` |
| `@Name` | Subroutine name | `@Name "My Subroutine"` |
| `@Disabled` | Disabled rule | `@Disabled` |
| `@SuppressWarnings` | Suppress specific warnings | `@SuppressWarnings w_wait_9999` |

Sources: [README.md:92-104](), [src/autocomplete.ts:367-389]()

## Macros and Preprocessing

### Macro Definition

OverPy has a powerful macro system for code reuse and abstraction:

```
macro BOSS_HP = 1000 + getNumberOfPlayers() * 300

macro add(a, b):
    a + b
```

Member macros operate on specific objects:

```
macro Player.setPowerLevel(self, powerLevel):
    self.setMaxHealth(powerLevel * 300)
    self.setDamageDealt(100 + powerLevel * 20)
```

### Preprocessor Directives

Preprocessor directives begin with `#!`:

```
#!include "otherfile.opy"         # Include another file
#!mainFile "../main.opy"          # Specify main file
#!suppressWarnings w_type_check    # Suppress warnings
#!optimizeForSize                  # Optimize for size
```

### Enums

Enums provide named constants:

```
enum GameStatus:
    GAME_NOT_STARTED = 1
    GAME_IN_PROGRESS
    GAME_FINISHED
```

You can also extend existing enums:

```
enum Team:
    HUMANS = Team.2
    ZOMBIES = Team.1
```

Sources: [README.md:573-606](), [src/data/opy/keywords.ts:147-192](), [src/utils/compilation.ts:118-179]()

## String Handling

### String Literals

Strings are enclosed in single or double quotes:

```
"This is a string"
'This is also a string'
```

Adjacent strings are automatically concatenated:

```
"This " "string" " will be joined" # "This string will be joined"
```

### String Formatting

String concatenation uses the `.format()` method:

```
"Hello, {}!".format(playerName)
"Player {0} scored {1} points".format(name, score)
```

### String Modifiers

String modifiers are placed before the string:

| Modifier | Description | Example |
|----------|-------------|---------|
| `w` | Fullwidth characters | `w"wide text"` |
| `b` | Big letters font | `b"big text"` |
| `c` | Case-sensitive | `c"Case Sensitive"` |
| `t` | Include in translations | `t"Translate me"` |
| `f` | Inline formatting | `f"Value: {score}"` |

### Escape Sequences

| Sequence | Description |
|----------|-------------|
| `\"` | Double quote |
| `\'` | Single quote |
| `\\` | Backslash |
| `\n` | Newline |
| `\t` | Tab |
| `\r` | Carriage return |
| `\z` | Zero-width space |
| `\xHH` | Byte escape (HH = hex digits) |
| `\uHHHH` | Unicode escape (HHHH = hex digits) |
| `\&name;` | String entity |

### Tags

With `#!setupTags`, you can use texture and color tags in strings:

```
"<fgFF0000FF>Red text</fg>"  # Red text
"<TXC0000000002DD21>"        # Texture
```

Texture tags can also use the `Texture` enum:

```
"Mouse cursor: {}".format(Texture.MOUSE_CURSOR)
```

Sources: [README.md:457-502](), [src/data/opy/textures.ts:32-125]()

## Custom Game Settings

### Settings Declaration

Custom game settings are defined using the `settings` keyword:

```
settings {
    "main": {
        "description": "My game mode"
    },
    "gamemodes": {
        "skirmish": {
            "enabledMaps": ["workshopIsland"]
        },
        "general": {
            "heroLimit": "off",
            "respawnTime%": 30
        }
    }
}
```

Settings can also be imported from a JSON file:

```
settings "gamesettings.opy.json"
```

The settings format matches the Workshop's structure but uses JavaScript object syntax.

Sources: [README.md:331-368](), [src/data/opy/keywords.ts:226-229](), [src/utils/compilation.ts:34-98]()

## Optimizations and Workshop Considerations

### Automatic Optimizations

OverPy automatically optimizes code:
- Removing useless operations (`A * 1`, `A + 0`)
- Precomputing constant expressions
- Replacing patterns with more efficient functions
- Splitting long strings

### Workshop Limitations

Important Workshop limitations to be aware of:
- 128 character limit for strings (OverPy splits automatically)
- Maximum of 3 placeholders per string
- Instruction limits per rule
- Variable count limits (global and player)

### Debugging

For quick debugging, use the `print()` macro:

```
print("Debug value: {}".format(someValue))
```

This creates an orange HUD text at the top left of the screen.

Sources: [README.md:542-566](), [src/data/opy/macros.ts:472-483]()

## Workflow Integration

```mermaid
flowchart TD
    subgraph "Development Environment"
        OPY["OverPy Code (.opy)"]
        VS["VS Code Extension"]
        SYNTAX["Syntax Highlighting"]
        AUTOCOMPLETE["Autocompletion"]
        DOC["Documentation"]
    end
    
    subgraph "Compilation Process"
        COMPILE["Compile"]
        DECOMPILE["Decompile"]
        WORKSHOP["Workshop Code"]
    end
    
    subgraph "Game Integration"
        PASTE["Paste into Overwatch"]
        GAME["Playable Game Mode"]
    end
    
    OPY --> VS
    VS --> SYNTAX
    VS --> AUTOCOMPLETE
    VS --> DOC
    VS --> COMPILE
    WORKSHOP --> DECOMPILE
    DECOMPILE --> OPY
    COMPILE --> WORKSHOP
    WORKSHOP --> PASTE
    PASTE --> GAME
```

Sources: [src/extension.ts:49-298](), [README.md:8-13]()

## Reference Tables

### Built-in Vector Constants

| Constant | Description | Value |
|----------|-------------|-------|
| `Vector.UP` | Upward direction | `vect(0, 1, 0)` |
| `Vector.DOWN` | Downward direction | `vect(0, -1, 0)` |
| `Vector.FORWARD` | Forward direction | `vect(0, 0, 1)` |
| `Vector.BACKWARD` | Backward direction | `vect(0, 0, -1)` |
| `Vector.LEFT` | Left direction | `vect(-1, 0, 0)` |
| `Vector.RIGHT` | Right direction | `vect(1, 0, 0)` |

### Common Enums

| Enum Category | Examples |
|---------------|----------|
| `Hero` | `Hero.ANA`, `Hero.REINHARDT`, `Hero.LUCIO` |
| `Team` | `Team.1`, `Team.2`, `Team.ALL` |
| `Button` | `Button.PRIMARY_FIRE`, `Button.ABILITY_1` |
| `Map` | `Map.HANAMURA`, `Map.KINGS_ROW` |
| `Color` | `Color.RED`, `Color.WHITE`, `Color.BLUE` |
| `Effect` | `Effect.SPHERE`, `Effect.GOOD_AURA` |

Sources: [README.md:195-325](), [src/tests/results/functions.txt:78-79]()

---

# Page: Keywords and Syntax

# Keywords and Syntax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/tests/builtinenums.opy](src/tests/builtinenums.opy)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This page documents the core keywords and syntax elements of the OverPy language. OverPy is a high-level language for Overwatch workshop with Python-like syntax, designed to make game mode development more intuitive and powerful. For information about operators, see [Operators](#6.2), and for functions and actions, see [Functions and Actions](#6.3).

## Language Structure Overview

OverPy code is organized into rules, subroutines, and variable declarations. The language uses indentation to define blocks of code (similar to Python) and offers a wide range of keywords to control program flow and define game behavior.

```mermaid
flowchart TD
    subgraph "OverPy Program Structure"
        Program["OverPy Program"] --> Settings["Settings Block"]
        Program --> Declarations["Declarations"]
        Program --> Rules["Rules"]
        Program --> Subroutines["Subroutines"]
        
        Declarations --> Vars["Variable Declarations"]
        Declarations --> Macros["Macros"]
        Declarations --> Enums["Enums"]
        
        Vars --> Globalvars["globalvar"]
        Vars --> Playervars["playervar"]
        
        Rules --> Events["@Event Annotations"]
        Rules --> Conditions["@Condition Annotations"]
        Rules --> Actions["Rule Actions"]
        
        Actions --> ControlFlow["Control Flow Statements"]
        ControlFlow --> IfElse["if/elif/else"]
        ControlFlow --> Loops["for/while loops"]
        ControlFlow --> SwitchCase["switch/case"]
        ControlFlow --> GotoLabels["goto/labels"]
    end
```

Sources: [README.md:75-159](), [src/data/opy/keywords.ts:17-255]()

## Core Declaration Keywords

OverPy provides several keywords for declaring program elements:

| Keyword | Purpose | Example Usage |
|---------|---------|---------------|
| `rule` | Declares a rule with a name | `rule "Player teleport":` |
| `def` | Defines a subroutine | `def teleportPlayer():` |
| `globalvar` | Declares a global variable | `globalvar gameStatus 2` |
| `playervar` | Declares a player variable | `playervar health` |
| `macro` | Declares an inline function or constant | `macro BOSS_HP = 1000` |
| `enum` | Declares an enumeration type | `enum GameStatus:` |
| `settings` | Declares custom game settings | `settings { ... }` |

### Rule Declaration

Rules are the main building blocks of OverPy programs. Each rule consists of a name, optional annotations, and actions.

```mermaid
flowchart TD
    subgraph "Rule Structure"
        RuleDef["rule \"Rule Name\":"]
        Annotations["@Annotations"]
        Actions["Actions (indented)"]
        
        RuleDef --> Annotations
        Annotations --> Actions
    end
    
    subgraph "Common Annotations"
        Event["@Event eachPlayer"] 
        Condition["@Condition eventPlayer.isAlive()"]
        Team["@Team 1"]
        Hero["@Hero mercy"]
    end
```

Sources: [README.md:84-108](), [src/extension.ts:35-46]()

### Variable Declaration

Variables can be declared as global (shared across all players) or player-specific:

```mermaid
flowchart TD
    subgraph "Variable Declarations"
        VarDecl["Variable Declaration"] --> GlobalVar["globalvar"]
        VarDecl --> PlayerVar["playervar"]
        
        GlobalVar --> GlobalVarName["globalvar name [index]"]
        GlobalVar --> GlobalVarInit["globalvar name = initialValue"]
        
        PlayerVar --> PlayerVarName["playervar name [index]"]
        PlayerVar --> PlayerVarInit["playervar name = initialValue"]
    end
```

Sources: [README.md:125-132](), [src/utils/varNames.ts:113-138]()

## Control Flow Keywords

OverPy provides several control flow mechanisms to structure your game logic:

### Conditional Statements

```
if condition:
    # code executed when condition is true
elif another_condition:
    # code executed when first condition is false but another_condition is true
else:
    # code executed when all conditions are false
```

### Loops

```
while condition:
    # code executed repeatedly while condition is true
    
for i in range(1, 10, 2):
    # code executed for i = 1, 3, 5, 7, 9
```

### Switch Statements

```
switch variable:
    case value1:
        # code executed when variable equals value1
        break
    case value2:
        # code executed when variable equals value2
        break
    default:
        # code executed when no case matches
```

### Goto Statements

```
if condition:
    goto label_name
# code skipped when condition is true
label_name:
# execution continues here
```

Sources: [README.md:373-452](), [src/data/opy/keywords.ts:30-254]()

## Keywords Table

The following table lists all core keywords in OverPy with their purposes:

| Category | Keywords | Purpose |
|----------|----------|---------|
| **Declaration** | `rule`, `def`, `globalvar`, `playervar`, `macro`, `enum`, `settings` | Declare program elements |
| **Conditional** | `if`, `elif`, `else` | Control conditional execution |
| **Loops** | `for`, `while` | Create loops |
| **Switch** | `switch`, `case`, `default`, `break` | Create multi-way branches |
| **Goto** | `goto`, `loc` | Jump to labels |
| **Logical** | `and`, `or`, `not`, `in` | Logical operations |
| **Types** | `bool`, `int`, `float`, `signed`, `unsigned` | Type annotations |
| **Special** | `self`, `del` | Special operations |

Sources: [src/data/opy/keywords.ts:30-254]()

## Syntax Patterns and Structure

OverPy uses indentation to define code blocks, similar to Python. Each indentation level must be 4 spaces (tabs are treated as 4 spaces).

```mermaid
flowchart TD
    subgraph "OverPy Syntax Structure"
        PyStructure["Python-like Structure"] --> Indentation["4-space Indentation"]
        PyStructure --> ColonUse["Colon after Block Headers"]
        PyStructure --> Comments["Comments (# and /* */)"]
        
        BlocksBegin["Block Beginnings"] --> RuleBlock["rule \"name\":"]
        BlocksBegin --> IfBlock["if condition:"]
        BlocksBegin --> LoopBlock["while/for condition:"]
        BlocksBegin --> DefBlock["def name():"]
        
        BlockEnd["Block Ending"] --> Dedent["Unindent (no explicit end keyword)"]
    end
```

Sources: [README.md:75-93](), [src/extension.ts:13-47]()

### Rules and Annotations

Rules can have several annotations that define when they are triggered:

```
rule "Rule name":
    @Event eachPlayer
    @Condition eventPlayer.isHoldingButton(Button.INTERACT)
    @Team 1
    @Hero ana
    
    # Actions go here
```

Common rule annotations include:
- `@Event` - When the rule triggers (e.g., `eachPlayer`, `playerDied`)
- `@Condition` - Conditions that must be true for the rule to execute
- `@Team` - Which team the rule applies to
- `@Hero` - Which hero the rule applies to
- `@Slot` - Which player slot the rule applies to

Sources: [README.md:92-108](), [src/extension.ts:35-46]()

### Comments and Documentation

OverPy supports two styles of comments:

```
# This is a single-line comment

/* This is a 
   multi-line comment */
```

## Macros and Enums

### Macro Syntax

Macros provide a way to define reusable code snippets or constants:

```
# Value macro
macro BOSS_HP = 1000 + getNumberOfPlayers() * 300

# Function macro
macro add(a, b):
    a + b

# Member macro
macro Player.setPowerLevel(self, powerLevel):
    self.setMaxHealth(powerLevel*300)
    self.setDamageDealt(100+powerLevel*20)
```

Macros are expanded at compile-time and can provide powerful abstraction capabilities.

Sources: [README.md:576-606](), [src/tests/astMacros.opy:1-61]()

### Enum Syntax

Enums allow you to define a set of named constants:

```
enum GameStatus:
    GAME_NOT_STARTED = 1
    GAME_IN_PROGRESS
    GAME_FINISHED

enum Team:
    HUMANS = Team.2
    ZOMBIES = Team.1
```

If no value is specified for an enum member, it will be the previous value plus 1, or 0 if it's the first value.

Sources: [README.md:654-678](), [src/tests/builtinenums.opy:1-24]()

## Control Flow Patterns

```mermaid
flowchart TD
    subgraph "Control Flow Systems"
        Start["Entry Point"] --> IfSys["Conditional Logic"]
        Start --> LoopSys["Loop Logic"]
        Start --> SwitchSys["Switch Logic"]
        Start --> GotoSys["Goto Logic"]
        
        IfSys --> If["if condition:"]
        IfSys --> Elif["elif condition:"]
        IfSys --> Else["else:"]
        
        LoopSys --> While["while condition:"]
        LoopSys --> For["for var in range():"]
        
        SwitchSys --> Switch["switch variable:"]
        SwitchSys --> Case["case value:"]
        SwitchSys --> Default["default:"]
        SwitchSys --> Break["break"]
        
        GotoSys --> Goto["goto label"]
        GotoSys --> Label["label:"]
        GotoSys --> DynamicGoto["goto loc+offset"]
    end
```

Sources: [README.md:373-446](), [src/data/opy/keywords.ts:30-254]()

### Keywords for Function and Expression Context

Some keywords like `if` can be used both in statement context and expression context:

Statement context:
```
if condition:
    action1()
    action2()
```

Expression context:
```
result = value1 if condition else value2
```

The expression context version is often called a "ternary operator" and has low precedence, so it's recommended to use parentheses.

Sources: [README.md:229-230](), [src/data/opy/keywords.ts:109-116]()

## Built-in Enums and Constants

OverPy provides several built-in enums for common Overwatch elements:

```
Team.ALL       # All teams
Hero.MERCY     # Mercy hero
Map.HANAMURA   # Hanamura map
Button.INTERACT # Interact button
Color.RED      # Red color
Vector.UP      # Vector pointing up
```

Sources: [src/tests/builtinenums.opy:1-24](), [src/data/opy/textures.ts:1-146]()

## Special Syntax Features

### List Comprehension

OverPy supports Python-like list comprehensions for filtering and mapping arrays:

```
# Filter array
filtered = [elem for elem in array if elem > 5]

# Map array
mapped = [elem * 2 for elem in array]

# Filter with index
filtered_with_index = [elem for elem, idx in array if idx > 3]
```

### String Modifiers

OverPy supports string modifiers for special string handling:

| Modifier | Purpose |
|----------|---------|
| `l"string"` | Localized string (not recommended) |
| `w"string"` | Fullwidth string |
| `b"string"` | "Big letters" font |
| `c"string"` | Case-sensitive string |
| `t"string"` | String included in translations |
| `f"string"` | Format string with inline formatters |

Sources: [README.md:474-482]()

## Summary

OverPy's syntax is designed to be familiar to Python developers while providing specific features for Overwatch workshop development. By using indentation-based blocks, clear keyword structure, and powerful abstractions like macros and enums, it enables more maintainable and readable game mode code compared to the native workshop interface.

Understanding these keywords and syntax patterns is essential for effective OverPy development. To learn more about the specific operators and functions available, refer to the [Operators](#6.2) and [Functions and Actions](#6.3) pages.

---

# Page: Operators

# Operators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/tests/operators.opy](src/tests/operators.opy)
- [src/tests/results/gotos.txt](src/tests/results/gotos.txt)
- [src/tests/results/loops.txt](src/tests/results/loops.txt)
- [src/tests/results/old_ze.txt](src/tests/results/old_ze.txt)
- [src/tests/results/operators.txt](src/tests/results/operators.txt)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This document covers the operators available in OverPy, which are special symbols or keywords that perform operations on one or more operands. OverPy provides a familiar Python-like syntax for operators, which are then compiled into equivalent Overwatch Workshop code. For information about functions and actions, see [Functions and Actions](#6.3).

## Overview

Operators in OverPy allow you to perform various operations such as arithmetic, comparison, logical operations, and more. They are a critical part of the language that makes writing Workshop code more intuitive and readable compared to the native Workshop syntax.

```mermaid
flowchart LR
    OverPy["OverPy Operator\n(e.g., A + B)"] --> Compiler["OverPy Compiler"]
    Compiler --> Workshop["Workshop Function\n(e.g., Add(A, B))"]
```

**Diagram: Operator Transformation Process**

Sources: [README.md:176-179](), [src/tests/operators.opy:33-37](), [src/tests/results/operators.txt:57-77]()

## Comparison Operators

OverPy supports standard comparison operators that evaluate to boolean values:

| Operator | Description | Workshop Equivalent | Example |
|----------|-------------|---------------------|---------|
| `==` | Equal to | `Compare(a, ==, b)` | `A == B` |
| `!=` | Not equal to | `Compare(a, !=, b)` | `A != B` |
| `>` | Greater than | `Compare(a, >, b)` | `A > B` |
| `<` | Less than | `Compare(a, <, b)` | `A < B` |
| `>=` | Greater than or equal to | `Compare(a, >=, b)` | `A >= B` |
| `<=` | Less than or equal to | `Compare(a, <=, b)` | `A <= B` |

Comparison operators return `true` or `false` values that can be used in conditional statements.

```mermaid
flowchart TD
    Input["Expression\nA == B"] --> Parser["Parser"]
    Parser --> AST["Abstract Syntax Tree\n(Comparison Node)"]
    AST --> CodeGen["Code Generation"]
    CodeGen --> Output["Workshop Code\nCompare(A, ==, B)"]
```

**Diagram: Comparison Operator Compilation Process**

Sources: [src/tests/operators.opy:3-31](), [src/tests/results/operators.txt:10-54]()

## Arithmetic Operators

OverPy provides arithmetic operators for numerical calculations:

| Operator | Description | Workshop Equivalent | Example |
|----------|-------------|---------------------|---------|
| `+` | Addition | `Add(a, b)` | `A + B` |
| `-` | Subtraction | `Subtract(a, b)` | `A - B` |
| `*` | Multiplication | `Multiply(a, b)` | `A * B` |
| `/` | Division | `Divide(a, b)` | `A / B` |
| `%` | Modulo | `Modulo(a, b)` | `A % B` |
| `**` | Exponentiation | `Raise To Power(a, b)` | `A ** B` |
| `-` (unary) | Negation | `Multiply(-1, a)` | `-A` |

These operators can be used with numbers, variables, and vectors. When used with vectors, they perform the operation component-wise.

```mermaid
flowchart LR
    subgraph "Arithmetic Operations"
        Add["A + B\n(Addition)"]
        Sub["A - B\n(Subtraction)"]
        Mul["A * B\n(Multiplication)"]
        Div["A / B\n(Division)"]
        Mod["A % B\n(Modulo)"]
        Pow["A ** B\n(Exponentiation)"]
        Neg["-A\n(Negation)"]
    end
    
    subgraph "Vector Operations"
        VecAdd["vect(1,2,3) + vect(4,5,6)\n= vect(5,7,9)"]
        VecSub["vect(1,2,3) - vect(4,5,6)\n= vect(-3,-3,-3)"]
        VecMul["vect(1,2,3) * vect(4,5,6)\n= vect(4,10,18)"]
        VecDiv["vect(3,3,3) / vect(1,2,3)\n= vect(3,1.5,1)"]
        ScalarMul["2 * vect(3,4,5)\n= vect(6,8,10)"]
    end
```

**Diagram: Arithmetic and Vector Operations**

Sources: [src/tests/operators.opy:33-110](), [src/tests/results/operators.txt:57-198]()

## Assignment Operators

OverPy provides multiple ways to assign values to variables:

| Operator | Description | Workshop Equivalent | Example |
|----------|-------------|---------------------|---------|
| `=` | Assignment | `Set Global/Player Variable(var, value)` | `A = B` |
| `+=` | Addition assignment | `Modify Global/Player Variable(var, Add, value)` | `A += B` |
| `-=` | Subtraction assignment | `Modify Global/Player Variable(var, Subtract, value)` | `A -= B` |
| `*=` | Multiplication assignment | `Modify Global/Player Variable(var, Multiply, value)` | `A *= B` |
| `/=` | Division assignment | `Modify Global/Player Variable(var, Divide, value)` | `A /= B` |
| `%=` | Modulo assignment | `Modify Global/Player Variable(var, Modulo, value)` | `A %= B` |
| `**=` | Exponentiation assignment | `Modify Global/Player Variable(var, Raise To Power, value)` | `A **= B` |
| `max=` | Maximum assignment | `Modify Global/Player Variable(var, Max, value)` | `A max= B` |
| `min=` | Minimum assignment | `Modify Global/Player Variable(var, Min, value)` | `A min= B` |

Additionally, OverPy supports increment (`++`) and decrement (`--`) operators, which are shorthand for `+= 1` and `-= 1` respectively.

```mermaid
flowchart TD
    subgraph "Basic Assignment"
        direction LR
        BA["A = B"] --> BA_WS["Set Global Variable(A, B)"]
    end
    
    subgraph "Compound Assignment"
        direction LR
        CA1["A += B"] --> CA1_WS["Modify Global Variable(A, Add, B)"]
        CA2["A -= B"] --> CA2_WS["Modify Global Variable(A, Subtract, B)"]
        CA3["A *= B"] --> CA3_WS["Modify Global Variable(A, Multiply, B)"]
    end
    
    subgraph "Special Assignment"
        direction LR
        SA1["A max= B"] --> SA1_WS["Modify Global Variable(A, Max, B)"]
        SA2["A min= B"] --> SA2_WS["Modify Global Variable(A, Min, B)"]
    end
    
    subgraph "Increment/Decrement"
        direction LR
        ID1["A++"] --> ID1_WS["Modify Global Variable(A, Add, 1)"]
        ID2["A--"] --> ID2_WS["Modify Global Variable(A, Subtract, 1)"]
    end
```

**Diagram: Assignment Operators and Their Workshop Equivalents**

Sources: [src/tests/operators.opy:111-130](), [src/tests/results/operators.txt:222-245](), [src/compiler/functions/__modifyVar__.ts:23-47]()

## Logical Operators

OverPy provides logical operators to combine or negate boolean expressions:

| Operator | Description | Workshop Equivalent | Example |
|----------|-------------|---------------------|---------|
| `and` | Logical AND | `And(a, b)` | `A and B` |
| `or` | Logical OR | `Or(a, b)` | `A or B` |
| `not` | Logical NOT | `Not(a)` | `not A` |

These operators support short-circuit evaluation, meaning that the second operand is only evaluated if necessary (e.g., in `A and B`, if `A` is false, `B` is not evaluated).

```mermaid
flowchart TD
    subgraph "Logical Operations"
        direction TB
        LA["A and B"] --> LA_Eval{"Is A true?"}
        LA_Eval -->|"Yes"| LA_B["Evaluate B"]
        LA_Eval -->|"No"| LA_False["Return false"]
        LA_B --> LA_Result["Return B's value"]
        
        LO["A or B"] --> LO_Eval{"Is A true?"}
        LO_Eval -->|"Yes"| LO_True["Return true"]
        LO_Eval -->|"No"| LO_B["Evaluate B"]
        LO_B --> LO_Result["Return B's value"]
        
        LN["not A"] --> LN_Eval{"Is A true?"}
        LN_Eval -->|"Yes"| LN_False["Return false"]
        LN_Eval -->|"No"| LN_True["Return true"]
    end
```

**Diagram: Logical Operators and Short-Circuit Evaluation**

Sources: [src/tests/operators.opy:131-151](), [src/tests/results/operators.txt:247-294](), [src/data/opy/keywords.ts:31-33](), [src/data/opy/keywords.ts:193-201]()

## Membership Operator

The `in` operator checks if a value is present in a sequence (e.g., array):

| Operator | Description | Workshop Equivalent | Example |
|----------|-------------|---------------------|---------|
| `in` | Membership check | `Array Contains(array, value)` | `A in B` |
| `not in` | Negated membership check | `Not(Array Contains(array, value))` | `A not in B` |

```mermaid
flowchart LR
    subgraph "Membership Check"
        direction LR
        IN["3 in [1, 2, 3]"] --> IN_WS["Array Contains([1, 2, 3], 3)"]
        NIN["B not in C"] --> NIN_WS["Not(Array Contains(C, B))"]
    end
```

**Diagram: Membership Operator Transformation**

Sources: [src/tests/operators.opy:152-157](), [src/tests/results/operators.txt:297-307](), [src/data/opy/keywords.ts:118-121]()

## Conditional (Ternary) Operator

OverPy supports inline conditional expressions using the `if-else` syntax:

```
value_if_true if condition else value_if_false
```

This compiles to the Workshop's `If-Then-Else` function.

| Operator | Description | Workshop Equivalent | Example |
|----------|-------------|---------------------|---------|
| `if-else` | Conditional expression | `If-Then-Else(condition, value_if_true, value_if_false)` | `B if C else D` |

```mermaid
flowchart TD
    subgraph "Conditional Expression"
        direction TB
        TE["B if C else D"] --> TE_Eval{"Is C true?"}
        TE_Eval -->|"Yes"| TE_B["Return B"]
        TE_Eval -->|"No"| TE_D["Return D"]
    end
```

**Diagram: Ternary Operator Execution Flow**

Sources: [src/tests/operators.opy:158-165](), [src/tests/results/operators.txt:310-326](), [README.md:230-230]()

## Operator Precedence

OverPy follows standard operator precedence rules similar to those in Python. Below is the precedence order from highest to lowest:

1. Parentheses `()`
2. Exponentiation `**`
3. Unary operators (`+`, `-`, `not`)
4. Multiplication, division, modulo (`*`, `/`, `%`)
5. Addition, subtraction (`+`, `-`)
6. Comparison operators (`==`, `!=`, `<`, `>`, `<=`, `>=`)
7. `in`, `not in`
8. `and`
9. `or`
10. Conditional expression (`if-else`)
11. Assignment operators (`=`, `+=`, etc.)

```mermaid
flowchart TD
    subgraph "Operator Precedence (Highest to Lowest)"
        direction TB
        P["()"] --> E["**"]
        E --> U["+x, -x, not x"]
        U --> M["*, /, %"]
        M --> A["+, -"]
        A --> C["==, !=, <, >, <=, >="]
        C --> MEM["in, not in"]
        MEM --> AND["and"]
        AND --> OR["or"]
        OR --> TE["x if y else z"]
        TE --> ASS["=, +=, -=, etc."]
    end
```

**Diagram: Operator Precedence Hierarchy**

Sources: [README.md:229-230]()

## Optimizations

OverPy automatically optimizes operations to generate more efficient Workshop code:

| Operation | Optimization | Example |
|-----------|--------------|---------|
| `A + 0`, `0 + A` | Simplifies to `A` | `A = B + 0` becomes `A = B` |
| `A * 1`, `1 * A` | Simplifies to `A` | `A = B * 1` becomes `A = B` |
| `A * 2` | Simplifies to `A + A` | `A = B * 2` becomes `A = B + B` |
| `A - 0` | Simplifies to `A` | `A = B - 0` becomes `A = B` |
| `A / 1` | Simplifies to `A` | `A = B / 1` becomes `A = B` |
| `A ** 1` | Simplifies to `A` | `A = B ** 1` becomes `A = B` |
| `0 ** A` | Simplifies to `0` | `A = 0 ** B` becomes `A = 0` |
| `1 ** A` | Simplifies to `1` | `A = 1 ** B` becomes `A = 1` |
| `A += 0` | Removed entirely | No instruction emitted |
| `not not A` | Simplifies to `A` | `A = not not B` becomes `A = B` |

These optimizations help reduce the number of instructions and improve the performance of your code.

```mermaid
flowchart LR
    subgraph "Optimization Examples"
        direction LR
        OP1["A = B + 0"] --> OPT1["A = B"]
        OP2["A = B * 1"] --> OPT2["A = B"]
        OP3["A = B - B"] --> OPT3["A = 0"]
        OP4["A = not not B"] --> OPT4["A = B"]
        OP5["A += 0"] --> OPT5["(no operation)"]
    end
```

**Diagram: Operator Optimization Examples**

Sources: [src/tests/operators.opy:33-68](), [src/tests/results/operators.txt:63-69](), [src/compiler/functions/__modifyVar__.ts:29-46](), [README.md:541-548]()

## Common Patterns and Best Practices

When working with operators in OverPy, consider these best practices:

1. Use parentheses to make complex expressions more readable and to ensure correct precedence.
2. Be cautious with the conditional operator (`if-else`) as it has a low precedence. Wrap it in parentheses when using it in complex expressions.
3. Take advantage of short-circuit evaluation in logical operators for efficient code.
4. Use compound assignment operators (`+=`, `-=`, etc.) for more readable code when modifying variables.
5. Be aware that the compiler will optimize simple operations, but you can write cleaner code by applying optimizations yourself.

Sources: [README.md:230-230]()

---

# Page: Functions and Actions

# Functions and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__doWhile__.ts](src/compiler/functions/__doWhile__.ts)
- [src/compiler/functions/__if__.ts](src/compiler/functions/__if__.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/compiler/functions/__rule__.ts](src/compiler/functions/__rule__.ts)
- [src/compiler/functions/continue.ts](src/compiler/functions/continue.ts)
- [src/data/actions.ts](src/data/actions.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/decompiler/astToOpy.ts](src/decompiler/astToOpy.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/tests/decompiler/results/mysteryUltimates.opy](src/tests/decompiler/results/mysteryUltimates.opy)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This document provides a comprehensive reference for using functions and actions in OverPy, which are the primary mechanisms for interacting with the Overwatch game engine. Functions typically return values, while actions modify the game state. For information about operators, see [Operators](#6.2), and for details on workshop settings, see [Workshop Settings](#6.4).

## Overview of Functions and Actions

In OverPy, both functions and actions are implemented through a unified function call syntax. The distinction between functions and actions is conceptual:

- **Functions** return values (e.g., `getPosition()`, `getAllPlayers()`)
- **Actions** modify the game state without returning values (e.g., `wait()`, `createEffect()`)

```mermaid
graph TD
    subgraph "OverPy Code Layer"
        OPYFunction["Function Call in OverPy"]
        OPYMemberFunction["Member Function Call in OverPy"]
    end
    
    subgraph "Workshop Translation Layer"
        WSFunction["Workshop Function"]
        WSAction["Workshop Action"]
    end
    
    OPYFunction -->|"Compiled to"| WSFunction
    OPYFunction -->|"Compiled to"| WSAction
    OPYMemberFunction -->|"Compiled to"| WSFunction
    OPYMemberFunction -->|"Compiled to"| WSAction
```

Sources: [README.md:135-163]()

## Function Syntax

OverPy functions follow these core syntax rules:

1. Function names use camelCase (e.g., `createEffect()` instead of `Create Effect()`)
2. Functions taking a player, array, or string as first argument are implemented as member functions (e.g., `player.teleport()` instead of `Teleport(Player)`)
3. Functions for constants like `Hero()`, `Map()`, or `Gamemode()` are implemented as enums (e.g., `Hero.ANA` instead of `Hero(Ana)`)

### Regular Function Calls

```
functionName(arg1, arg2, ...)
```

Example: `setMatchTime(3600)` sets the match time to 3600 seconds.

### Member Function Calls

```
object.functionName(arg1, arg2, ...)
```

Example: `eventPlayer.teleport(vect(10,0,10))` teleports the event player to coordinates (10,0,10).

Sources: [README.md:132-148](), [src/data/actions.ts:40-327]()

## Mapping Between Workshop and OverPy Functions

The syntax transformation from Workshop to OverPy significantly improves readability:

```mermaid
flowchart LR
    subgraph "Workshop Syntax"
        WS1["Append To Array(myArray, 5)"]
        WS2["Value In Array(myArray, 2)"]
        WS3["Set Player Variable(Event Player, A, 5)"]
        WS4["Add(x, 10)"]
    end
    
    subgraph "OverPy Syntax"
        OP1["myArray.append(5)"]
        OP2["myArray[2]"]
        OP3["eventPlayer.A = 5"]
        OP4["x + 10"]
    end
    
    WS1 --> OP1
    WS2 --> OP2
    WS3 --> OP3
    WS4 --> OP4
```

Sources: [README.md:167-328]()

## Function Categories

OverPy functions can be grouped into several categories based on their purpose:

```mermaid
graph TD
    Functions["OverPy Functions"]
    
    Functions --> Math["Mathematical Functions<br>abs(), sqrt(), sin(), cos(), etc."]
    Functions --> Player["Player Functions<br>getPosition(), teleport(), etc."]
    Functions --> Game["Game State Functions<br>getAllPlayers(), getMatchTime(), etc."]
    Functions --> Array["Array Functions<br>append(), slice(), sorted(), etc."]
    Functions --> String["String Functions<br>format(), substring(), etc."]
    Functions --> Effect["Effect Functions<br>createEffect(), createIcon(), etc."]
    Functions --> HUD["HUD Functions<br>hudText(), hudSubheader(), etc."]
```

Sources: [src/data/values.ts](), [src/data/actions.ts:40-626]()

## Actions in OverPy

Actions in OverPy are implemented as functions that don't return values. They affect the game state, players, or the environment. The `actions.ts` file defines over 300 different actions for various purposes.

Common action categories include:

### Player State Actions
- Health management (e.g., `addHealthPool()`, `setMaxHealth()`)
- Movement control (e.g., `applyImpulse()`, `startForcingPosition()`)
- Status effects (e.g., `setStatusEffect()`, `clearStatusEffect()`)

### Game Control Actions
- Match control (e.g., `setMatchTime()`, `declarePlayerVictory()`)
- UI control (e.g., `createHudText()`, `destroyAllEffects()`)
- Environment manipulation (e.g., `createEffect()`, `createBeam()`)

Sources: [src/data/actions.ts:40-628]()

## Function Implementation System

The function implementation system in OverPy involves several components:

```mermaid
flowchart TD
    subgraph "Function Call Flow"
        UserCode["User Code with Function Call"]
        Tokenizer["Tokenizer"]
        Parser["Parser"]
        AstParser["AST Parser"]
        CodeGen["Code Generation"]
        WSCode["Workshop Code"]
        
        UserCode --> Tokenizer
        Tokenizer --> Parser
        Parser --> AstParser
        AstParser --> CodeGen
        CodeGen --> WSCode
    end
    
    subgraph "Function Registration"
        FuncKw["funcKw Object<br>(All Function Definitions)"]
        ActionKw["actionKw Object<br>(Action Definitions)"]
        ValFuncKw["valueFuncKw Object<br>(Value Function Definitions)"]
        
        FuncKw --> AutoComp["Autocompletion System"]
        ActionKw --> AutoComp
        ValFuncKw --> AutoComp
        
        AutoComp --> SignatureHelp["Function Signature Help"]
    end
```

Sources: [src/autocomplete.ts:10-161](), [src/data/actions.ts:37-95]()

## Special Function Syntax

Several functions have significant syntax changes in OverPy compared to the Workshop. Here's a table showing some key examples:

| Workshop Function | OverPy Function |
|-------------------|----------------|
| `Abort` | `return` |
| `Abort If(condition)` | `if condition: return` |
| `Absolute Value` | `abs()` |
| `Add(A, 3)` | `A + 3` |
| `And(A == 2, B == 4)` | `A == 2 and B == 4` |
| `Append To Array(array, value)` | `array.append(value)` |
| `Array(a, b, c)` | `[a, b, c]` |
| `Array Contains(array, value)` | `value in array` |
| `If-Then-Else(A == 2, 3, 20)` | `3 if A == 2 else 20` |
| `Set Global Variable(A, 2)` | `A = 2` |

Sources: [README.md:167-328]()

## Common Functions and Actions

Here are some of the most frequently used functions and actions in OverPy:

### Player Functions
- `player.getPosition()` - Gets a player's position
- `player.teleport(position)` - Teleports a player to a position
- `player.getHealth()` - Gets a player's current health
- `player.setHealth(amount)` - Sets a player's health
- `player.hasSpawned()` - Checks if a player has spawned

### Game State Functions
- `getAllPlayers()` - Gets all players in the game
- `getMatchTime()` - Gets the current match time
- `getObjectivePosition()` - Gets the position of the current objective
- `getCurrentMap()` - Gets the current map

### Effect Actions
- `createEffect()` - Creates a visual effect
- `createBeam()` - Creates a beam effect
- `createIcon()` - Creates an icon

Sources: [src/data/actions.ts:40-327](), [src/data/values.ts]()

## Advanced Function Usage

### Default Parameters

Many functions in OverPy have default parameters that can be omitted:

```python
wait()  # Equivalent to wait(0.016, Wait.IGNORE_CONDITION)
```

### Keyword Arguments

You can specify arguments by name using keyword arguments:

```python
hudHeader(getAllPlayers(), "Some text", sortOrder=5, color=Color.YELLOW)
```

This is especially useful for functions with many parameters or when you want to skip some default parameters.

Sources: [README.md:153-160]()

## Member Functions vs. Regular Functions

OverPy uses member functions for clarity and readability when an operation is performed on an object:

```mermaid
flowchart LR
    subgraph "Workshop Style"
        WS1["Teleport(EventPlayer, Vector(0,0,0))"]
        WS2["Set Status(EventPlayer, PHASED_OUT, true)"]
        WS3["Heal(EventPlayer, null, 100)"]
    end
    
    subgraph "OverPy Member Function Style"
        OP1["eventPlayer.teleport(vect(0,0,0))"]
        OP2["eventPlayer.setStatus(Status.PHASED_OUT, true)"]
        OP3["eventPlayer.heal(null, 100)"]
    end
    
    WS1 --> OP1
    WS2 --> OP2
    WS3 --> OP3
```

Sources: [README.md:135-145](), [src/autocomplete.ts:150-162]()

## Function Autocompletion System

The OverPy VS Code extension provides autocompletion for functions and actions. This system uses the function definitions from various data files:

```mermaid
graph TD
    subgraph "Autocompletion Data Sources"
        ActionKw["actionKw<br>(src/data/actions.ts)"]
        ValueFuncKw["valueFuncKw<br>(src/data/values.ts)"]
        OPYFuncs["opyFuncs<br>(src/data/opy/functions.ts)"]
        OPYMacros["opyMacros<br>(src/data/opy/macros.ts)"]
    end
    
    subgraph "VS Code Extension"
        FuncDoc["funcDoc"]
        AllFuncList["allFuncList"]
        DefaultCompList["defaultCompList"]
        MemberCompList["memberCompletionItems"]
    end
    
    ActionKw --> FuncDoc
    ValueFuncKw --> FuncDoc
    OPYFuncs --> FuncDoc
    OPYMacros --> FuncDoc
    
    FuncDoc --> AllFuncList
    FuncDoc --> DefaultCompList
    FuncDoc --> MemberCompList
    
    AllFuncList --> CompProvider["CompletionItemProvider"]
    DefaultCompList --> CompProvider
    MemberCompList --> CompProvider
    
    CompProvider --> SigHelp["SignatureHelpProvider"]
```

Sources: [src/autocomplete.ts:10-225](), [src/extension.ts:162-297]()

## Function and Action Implementation

When you call a function or action in OverPy, the system processes it through several steps:

1. The code is tokenized and parsed into an Abstract Syntax Tree (AST)
2. The AST is transformed according to optimization rules
3. Special function handlers process specific functions (e.g., `__modifyVar__`, `__if__`, `__rule__`)
4. The AST is converted to Workshop code

Special handlers exist for many functions to implement custom behavior:

- `__modifyVar__` - Handles variable modification operations like += and -=
- `__if__` - Implements if/else control flow
- `__doWhile__` - Implements do-while loops
- `continue` - Implements loop continuation

Sources: [src/compiler/functions/__modifyVar__.ts:23-48](), [src/compiler/functions/__if__.ts:24-108](), [src/compiler/functions/__doWhile__.ts:24-61](), [src/compiler/functions/continue.ts:24-58]()

## Decompiling Functions and Actions

When decompiling Workshop code back to OverPy, the system reverses the transformation:

1. Workshop code is parsed into an AST representation
2. The AST is transformed to use OverPy conventions
3. Special cases are handled for function syntax conversion
4. The final OverPy code is generated

For example, the decompiler converts:
- `Value In Array(A, 3)` to `A[3]`
- `Set Global Variable(A, 5)` to `A = 5`
- `Abort If(condition)` to `if condition: return`

Sources: [src/decompiler/astToOpy.ts:32-107](), [src/decompiler/astToOpy.ts:127-182]()

## Function-Related Macros

OverPy supports macros, which allow defining custom functions:

```python
macro add(a, b):
    a + b

# Usage:
C = add(A, B)  # Becomes: C = A + B
```

Member macros can also be created:

```python
macro Player.setPowerLevel(self, powerLevel):
    self.setMaxHealth(powerLevel*300)
    self.setDamageDealt(100+powerLevel*20)

# Usage:
player.setPowerLevel(3)  # Expands to the two function calls
```

Sources: [README.md:581-606](), [src/tests/astMacros.opy:1-62]()

## Best Practices

When working with functions and actions in OverPy:

1. Use member functions when the operation is associated with a specific object
2. Leverage the Pythonic syntax for cleaner, more readable code
3. Use keyword arguments for clarity with complex function calls
4. Take advantage of default parameters to write more concise code
5. Use enums for constants rather than string literals
6. Use macros to encapsulate repeated function patterns

Sources: [README.md:132-160]()

---

# Page: Workshop Settings

# Workshop Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/data/constants.ts](src/data/constants.ts)
- [src/data/customGameSettings.ts](src/data/customGameSettings.ts)
- [src/data/heroes.ts](src/data/heroes.ts)
- [src/data/values.ts](src/data/values.ts)
- [src/tests/elementSaving.opy](src/tests/elementSaving.opy)
- [src/tests/results/elementSaving.txt](src/tests/results/elementSaving.txt)
- [src/tests/results/macros.txt](src/tests/results/macros.txt)
- [src/tests/results/workshopSettings.txt](src/tests/results/workshopSettings.txt)
- [src/tests/workshopSettings.opy](src/tests/workshopSettings.opy)
- [src/types.d.ts](src/types.d.ts)
- [src/utils/logging.ts](src/utils/logging.ts)

</details>



## Introduction

Workshop Settings in OverPy allow developers to create customizable parameters for their Overwatch Workshop game modes. These settings appear in the Overwatch Workshop interface and can be adjusted by players when they launch a custom game. This page documents how to create and configure Workshop Settings using the OverPy language.

Sources: [src/data/customGameSettings.ts:25-10433](), [src/tests/workshopSettings.opy:1-33]()

## Workshop Settings System Overview

Workshop Settings in OverPy are created using the `createWorkshopSetting()` function, which generates the appropriate Workshop code. These settings can be accessed and modified through the Custom Game Settings menu in Overwatch.

```mermaid
flowchart TD
    subgraph "OverPy Code"
        OPYCode["OverPy Script"]
        CreateSetting["createWorkshopSetting() function"]
        SettingVar["Variable Assignment"]
    end
    
    subgraph "Workshop Code"
        WSCode["Compiled Workshop Code"]
        WSSettings["Workshop Setting Actions"]
    end
    
    subgraph "Overwatch Game"
        CustomMenu["Custom Game Settings Menu"]
        GameValues["In-Game Values"]
    end
    
    OPYCode --> CreateSetting
    CreateSetting --> SettingVar
    SettingVar --> WSCode
    WSCode --> WSSettings
    WSSettings --> CustomMenu
    CustomMenu --> GameValues
```

Sources: [src/data/customGameSettings.ts:25-35](), [src/tests/workshopSettings.opy:1-33]()

## Creating Workshop Settings

The `createWorkshopSetting()` function is the primary way to create workshop settings. This function returns a value that can be assigned to a variable.

### Function Signature

```mermaid
classDiagram
    class "createWorkshopSetting()" {
        +type: Type
        +title: String
        +description: String
        +defaultValue: Any
        +category?: Number
        returns Value
    }
```

### Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| `type` | The data type of the setting (bool, int, float, Hero, enum) | Yes |
| `title` | The title displayed in the settings menu | Yes |
| `description` | The description of the setting | Yes |
| `defaultValue` | The default value for the setting | Yes |
| `category` | Optional category number for organization | No |

Sources: [src/tests/workshopSettings.opy:5-32](), [src/tests/results/workshopSettings.txt:10-33]()

## Workshop Setting Types

OverPy supports several types of Workshop Settings, each generating different UI controls in the Overwatch Custom Game Settings menu.

### Boolean Settings

Boolean settings create toggle controls that can be turned on or off.

```
A = createWorkshopSetting(bool, "", "boolean", true)
```

This compiles to:

```
Set Global Variable(A, Workshop Setting Toggle(Custom String("　"), Custom String("boolean"), True, 0));
```

### Numeric Settings

#### Integer Settings

Integer settings create number inputs with whole number constraints:

```
A = createWorkshopSetting(int, "int", "int", 3)
```

You can also specify ranges:

```
A = createWorkshopSetting(int<2:19>, "int", "int<2;19>", 3)
A = createWorkshopSetting(int<6:>, "int", "int<6;>", 3)
A = createWorkshopSetting(int<:6>, "int", "int<;6>", 3)
```

#### Float Settings

Float settings allow decimal values:

```
A = createWorkshopSetting(float, "float", "float", 3.5)
```

With ranges:

```
A = createWorkshopSetting(float<2.5:19>, "float", "float<2.5;19>", 3.5)
```

### Hero Selection Settings

Hero settings create a dropdown menu for selecting Overwatch heroes:

```
A = createWorkshopSetting(Hero, "hero", "hero", Hero.ANA)
A = createWorkshopSetting(Hero, "hero", "hero", Hero.HAMMOND, 3)
```

The second example places the setting in category 3.

### Enum Settings

Enum settings create dropdown menus with custom options:

```
A = createWorkshopSetting(enum["a", "b\nc\nd"], "enum", "enum", 0)
```

This creates a dropdown with two options: "a" and "b\nc\nd". The default selection is the first option (index 0).

Sources: [src/tests/workshopSettings.opy:5-32](), [src/tests/results/workshopSettings.txt:10-33]()

## Workshop Settings Compilation Flow

The following diagram illustrates how workshop settings are created in OverPy, compiled to Workshop code, and presented in the game:

```mermaid
flowchart TD
    subgraph "Developer Code"
        OPYFile["OverPy File (.opy)"]
        WSFunc["createWorkshopSetting()"]
    end
    
    subgraph "Compilation Process"
        Compiler["OverPy Compiler"]
        SchemaCheck["Schema Validation"]
        CodeGen["Workshop Code Generation"]
    end
    
    subgraph "Workshop Output"
        WSToggle["Workshop Setting Toggle"]
        WSInteger["Workshop Setting Integer"]
        WSReal["Workshop Setting Real"]
        WSHero["Workshop Setting Hero"]
        WSCombo["Workshop Setting Combo"]
    end
    
    subgraph "Game Interface"
        CustomGame["Custom Game Settings"]
        UIControls["UI Controls (toggles, sliders, dropdowns)"]
        RuntimeValues["In-Game Values"]
    end
    
    OPYFile --> WSFunc
    WSFunc --> Compiler
    Compiler --> SchemaCheck
    SchemaCheck --> CodeGen
    
    CodeGen --> WSToggle
    CodeGen --> WSInteger
    CodeGen --> WSReal
    CodeGen --> WSHero
    CodeGen --> WSCombo
    
    WSToggle --> CustomGame
    WSInteger --> CustomGame
    WSReal --> CustomGame
    WSHero --> CustomGame
    WSCombo --> CustomGame
    
    CustomGame --> UIControls
    UIControls --> RuntimeValues
```

Sources: [src/tests/workshopSettings.opy:1-33](), [src/tests/results/workshopSettings.txt:1-35]()

## Workshop Setting Schema

Workshop settings in Overwatch follow a predefined schema that defines all possible options. OverPy has a complete representation of this schema in the `customGameSettingsSchema` object. The schema defines categories for settings including:

- Extensions
- Game modes
- Heroes
- Maps
- Teams

Each setting in the schema has properties including:
- Unique GUID
- Localized names for different languages
- Possible values
- Default values
- Minimum/Maximum constraints

Sources: [src/data/customGameSettings.ts:25-250]()

## Workshop Setting Types Mapping

This table shows how OverPy types map to Workshop setting actions:

| OverPy Type | Workshop Setting Action | UI Element |
|-------------|-------------------------|------------|
| `bool` | Workshop Setting Toggle | On/Off Toggle |
| `int` | Workshop Setting Integer | Number Input |
| `float` | Workshop Setting Real | Number Input with decimals |
| `Hero` | Workshop Setting Hero | Hero Dropdown |
| `enum[...]` | Workshop Setting Combo | Custom Dropdown |

Sources: [src/tests/workshopSettings.opy:5-32](), [src/tests/results/workshopSettings.txt:10-33]()

## Using Workshop Settings

After creating a workshop setting, you can use the assigned variable throughout your code. The variable will contain the current value of the setting, which can be changed by players in the Custom Game Settings menu.

### Example: Using a Boolean Setting

```
# Create a setting for enabling/disabling a feature
enableFeature = createWorkshopSetting(bool, "Features", "Enable Special Ability", true)

rule "Special Ability":
    @Event eachPlayer
    @Condition enableFeature == true
    
    # Special ability code here
```

### Example: Using Numeric Settings

```
# Create settings for balancing a game feature
damageAmount = createWorkshopSetting(int<10:100>, "Balance", "Damage Amount", 50)
cooldownTime = createWorkshopSetting(float<0.5:10>, "Balance", "Cooldown Time", 3.5)
```

Sources: [src/tests/workshopSettings.opy:5-32]()

## Best Practices

1. **Organize settings by category**: Group related settings together using the optional category parameter.
2. **Use descriptive titles and descriptions**: This helps players understand what each setting does.
3. **Set reasonable defaults and ranges**: Consider gameplay balance when setting default values and ranges.
4. **Keep the number of settings manageable**: Too many settings can overwhelm players.
5. **Follow a consistent naming convention** for your setting variables in code.

Sources: [src/tests/workshopSettings.opy:1-33](), [src/data/customGameSettings.ts:25-250]()

## Localization Support

Workshop settings in OverPy support localization for multiple languages. The `customGameSettingsSchema` includes translations for all built-in settings. When creating custom settings, the title and description are used as-is, but will appear in the language selected by the player for built-in settings.

Languages supported:
- English (en-US)
- German (de-DE)
- Spanish (es-ES, es-MX)
- French (fr-FR)
- Italian (it-IT)
- Japanese (ja-JP)
- Korean (ko-KR)
- Polish (pl-PL)
- Portuguese (pt-BR)
- Russian (ru-RU)
- Thai (th-TH)
- Turkish (tr-TR)
- Chinese (zh-CN, zh-TW)

Sources: [src/data/customGameSettings.ts:34-68](), [src/types.d.ts:1-17]()

## Limitations

1. Workshop settings are limited to the types described in this document (bool, int, float, Hero, enum).
2. Some complex data types like arrays and objects cannot be directly represented as workshop settings.
3. The range of numeric settings is limited by Overwatch's internal constraints.
4. The number of total workshop settings may impact game performance if excessive.

Sources: [src/tests/workshopSettings.opy:1-33](), [src/tests/results/workshopSettings.txt:1-35]()

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/data/localizedStrings.ts](src/data/localizedStrings.ts)
- [src/data/other.ts](src/data/other.ts)
- [strings/strings.json](strings/strings.json)

</details>



The OverPy Localization System provides multi-language support throughout the OverPy framework, enabling Workshop code to be compiled and decompiled in various languages supported by Overwatch. This system ensures that strings, constants, and in-game text are correctly translated between languages, maintaining consistency with Overwatch's official localization.

## Overview

The localization system translates text between different language representations, allowing users to work with OverPy in their preferred language while maintaining compatibility with Overwatch's internal string system. It supports all languages officially available in Overwatch.

```mermaid
flowchart TB
    subgraph "Localization Data Flow"
        OW["Overwatch Game Files"] -->|Extraction| DT["DataTool"]
        DT -->|Extract strings| SJ["strings.json"]
        SJ -->|Processed by| GS["generate-the-other-languages-doc.js"]
        
        GS -->|Updates| TSF["TypeScript Definition Files"]
        
        TSF --> COMP["OverPy Compiler"]
        TSF --> DECOMP["Workshop Decompiler"]
        
        UI["Web UI / VS Code Extension"] -->|Language Selection| COMP
        UI -->|Language Selection| DECOMP
        
        COMP -->|Localized Workshop Code| WS["Workshop String Format"]
        WS -->|Localized Input| DECOMP
        DECOMP -->|Localized OverPy Code| OPC["OverPy Code"]
    end
```

Sources: [generate-the-other-languages-doc.js:1-201](), [demo.html:72-88]()

## String Extraction Process

The localization system relies on extracting strings directly from Overwatch game files using DataTool, ensuring perfect alignment with the game's official translations.

```mermaid
flowchart LR
    OW["Overwatch Game Files"] -->|DataTool Extraction| STR["strings.json"]
    STR -->|Processing| GEN["generate-the-other-languages-doc.js"]
    
    subgraph "TypeScript Files Updated"
        GEN --> AC["actions.ts"]
        GEN --> VA["values.ts"]
        GEN --> CO["constants.ts"]
        GEN --> HE["heroes.ts"]
        GEN --> MA["maps.ts"]
        GEN --> GM["gamemodes.ts"]
        GEN --> CGS["customGameSettings.ts"]
        GEN --> UI["ui.ts"]
        GEN --> AN["argnames.ts"]
        GEN --> LS["localizedStrings.ts"]
        GEN --> OT["other.ts"]
    end
```

Sources: [generate-the-other-languages-doc.js:29-40](), [generate-the-other-languages-doc.js:175-191]()

## String Structure and GUID System

The localization system uses GUIDs (Globally Unique Identifiers) to map between string values across different languages. This ensures consistent localization regardless of the language selected.

```mermaid
classDiagram
    class LocalizableString {
        guid: string
        "en-US": string
        "de-DE": string
        "es-ES": string
        "es-MX": string
        "fr-FR": string
        "it-IT": string
        "ja-JP": string
        "ko-KR": string
        "pl-PL": string
        "pt-BR": string
        "ru-RU": string
        "th-TH": string
        "tr-TR": string
        "zh-CN": string
        "zh-TW": string
    }

    class StringsJson {
        [GUID]: {
            [Language Code]: string
        }
    }

    StringsJson --> LocalizableString : transforms to
```

Sources: [strings/strings.json:1-35](), [src/data/localizedStrings.ts:18-63]()

## Supported Languages

The localization system supports all languages officially available in Overwatch:

| Language Code | Language |
|--------------|----------|
| en-US | English (United States) |
| de-DE | German |
| es-ES | Spanish (Spain) |
| es-MX | Spanish (Mexico) |
| fr-FR | French |
| it-IT | Italian |
| ja-JP | Japanese |
| ko-KR | Korean |
| pl-PL | Polish |
| pt-BR | Portuguese (Brazil) |
| ru-RU | Russian |
| th-TH | Thai |
| tr-TR | Turkish |
| zh-CN | Chinese (Simplified) |
| zh-TW | Chinese (Traditional) |

Sources: [demo.html:72-88](), [strings/strings.json:2-17]()

## User Interface Integration

The localization system is integrated into the user interface, allowing users to select their preferred language when compiling or decompiling code.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web UI/VS Code"
    participant Compiler as "OverPy Compiler"
    participant Workshop as "Workshop Code"
    
    User->>UI: Select language
    User->>UI: Input OverPy code
    UI->>Compiler: Compile(code, language)
    Compiler->>Compiler: Lookup localized strings
    Compiler->>Workshop: Generate localized Workshop code
    Workshop->>UI: Return Workshop code
    UI->>User: Display localized Workshop code
```

Sources: [demo.html:72-88](), [demo.html:350-390]()

## String Preprocessing

The localization system preprocesses strings to ensure they are in the correct format for use in OverPy and Workshop code.

```mermaid
flowchart TD
    RJ["Raw JSON Data"] -->|Parse| GP["Extract GUID mapping"]
    GP -->|Build maps| MAP["GUID => Locale mapping
    enUS => GUID mapping"]
    
    TS["TypeScript Files"] -->|Scan| FJ["Find JSON Objects"]
    FJ -->|Process| RE["Replace with localized data"]
    
    MAP --> RE
    RE -->|Write back| UTS["Updated TypeScript Files"]
    
    subgraph "String Processing"
        PRE["Preprocess Strings"]
        PRE -->|Replace %%| PC1["% characters"]
        PRE -->|Remove parentheses| PC2["Clean formatting"]
        PRE -->|Format conversion| PC3["DataTool format to OverPy format"]
    end
```

Sources: [generate-the-other-languages-doc.js:99-119](), [generate-the-other-languages-doc.js:153-157](), [generate-the-other-languages-doc.js:193-201]()

## Implementation in Code

The localization system is implemented through several TypeScript files that store localized strings:

1. `localizedStrings.ts`: Contains general UI strings
2. `actions.ts`: Workshop action names and descriptions
3. `values.ts`: Value names and descriptions
4. `constants.ts`: Game constants
5. `customGameSettings.ts`: Custom game setting names
6. `other.ts`: Miscellaneous strings

Each file contains objects with localized text in the following format:

```javascript
{
    "stringKey": {
        "guid": "UNIQUE_GUID",
        "en-US": "English text",
        "de-DE": "German text",
        // Other languages...
    }
}
```

Sources: [src/data/localizedStrings.ts:26-108](), [src/data/other.ts:22-168]()

## Using the Localization System

The OverPy compiler and decompiler use the localization system automatically based on the selected language. In the web UI, users can select their preferred language using the dropdown menu.

```mermaid
flowchart TB
    subgraph "Localization in Compilation Process"
        OPC["OverPy Code"] --> COMP["Compiler"]
        LANG["Language Selection"] --> COMP
        COMP --> LSL["Lookup Localized Strings"]
        LSL --> GWC["Generate Workshop Code"]
        GWC --> LOC["Localized Workshop Code"]
    end
    
    subgraph "Localization in Decompilation Process"
        WC["Workshop Code"] --> DECOMP["Decompiler"]
        LANG2["Language Selection"] --> DECOMP
        DECOMP --> PST["Parse String Tokens"]
        PST --> RLSL["Reverse Lookup Localized Strings"]
        RLSL --> GOP["Generate OverPy Code"]
        GOP --> LOPC["Localized OverPy Code"]
    end
```

Sources: [demo.html:350-365](), [demo.html:366-390]()

## Generating or Updating Localization Data

The localization system includes tools to extract and update string data from Overwatch:

1. Extract strings from Overwatch using DataTool
2. Process the strings with `generate-the-other-languages-doc.js`
3. Update the TypeScript files with new localization data

```mermaid
flowchart LR
    subgraph "Localization Update Process"
        DT["Run DataTool"] -->|Extract strings| SJ["strings.json"]
        SJ -->|Process with| GS["generate-the-other-languages-doc.js"]
        GS -->|Update| TSF["TypeScript Files"]
        
        ENV["Environment Variables"]
        ENV -->|DATATOOL_PATH| DT
        ENV -->|OVERWATCH_PATH| DT
    end
```

Sources: [generate-the-other-languages-doc.js:5-11](), [generate-the-other-languages-doc.js:29-40](), [generate-the-other-languages-doc.js:174-191]()

## Technical Implementation

The localization system relies on several key functions to process and manage localized strings:

### String Lookup and Mapping

The system creates mappings between GUIDs and localized strings to enable lookup in either direction:

- GUID to locales mapping: Retrieve all localized versions of a string by GUID
- English to GUID mapping: Find the GUID for a known English string
- Fuzzy English to GUID mapping: Find the GUID even with minor formatting differences

Sources: [generate-the-other-languages-doc.js:42-66]()

### String Transformation

The system transforms strings in several ways:

1. Removing unnecessary characters (parentheses, commas, etc.)
2. Converting DataTool locale format (e.g., "enUS") to OverPy format (e.g., "en-US")
3. Handling special character sequences like "%%" which need to be converted to "%"

Sources: [generate-the-other-languages-doc.js:153-156](), [generate-the-other-languages-doc.js:193-201]()

## Conclusion

The OverPy Localization System provides a comprehensive solution for handling multiple languages in the OverPy framework. By extracting strings directly from Overwatch game files, it ensures accurate translations and maintains compatibility with the game's internationalization system.

The system allows users to work with OverPy in their preferred language while maintaining the ability to generate Workshop code that will work correctly with the corresponding language settings in Overwatch.

---

# Page: String Translation

# String Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [src/data/localizedStrings.ts](src/data/localizedStrings.ts)
- [src/data/other.ts](src/data/other.ts)
- [strings/strings.json](strings/strings.json)

</details>



## Purpose and Scope

The String Translation system in OverPy enables multi-language support throughout the application, including both the code editor and the workshop code output. This system leverages localization data extracted from Overwatch game files to maintain consistent translations across all supported languages.

This document explains how OverPy's translation system works, how to access translated strings in your code, and how the localization data is generated and maintained.

## System Overview

OverPy's string translation system works by mapping unique identifiers (GUIDs) to translated strings in multiple languages. This allows the system to retrieve the appropriate translation based on the selected language.

```mermaid
flowchart TD
    OW["Overwatch Game Files"] -->|"DataTool extraction"| StringsJSON["strings.json"]
    StringsJSON -->|"Processing"| LocalizedData["Localized Data Files"]
    LocalizedData -->|"Import"| CompilerEngine["OverPy Compiler/Decompiler"]
    CompilerEngine -->|"Use translations"| OutputCode["Workshop Code"]
    
    User["User"] -->|"Select language"| IDE["IDE/Web Interface"]
    IDE -->|"Language setting"| CompilerEngine
```

Sources: [generate-the-other-languages-doc.js:29-40](), [demo.html:72-88]()

## Translation Architecture

The translation system consists of several interconnected components that extract, process, and apply translations across the OverPy system.

```mermaid
flowchart LR
    subgraph "Data Sources"
        GameFiles["Overwatch Game Files"]
        StringsJSON["strings.json"]
    end
    
    subgraph "Processing"
        DataTool["DataTool"]
        Generator["generate-the-other-languages-doc.js"]
    end
    
    subgraph "OverPy Source Files"
        ActionsTS["actions.ts"]
        ValuesTS["values.ts"]
        ConstantsTS["constants.ts"]
        LocalizedStringsTS["localizedStrings.ts"]
        OtherTS["other.ts"]
    end
    
    subgraph "Runtime Components"
        Compiler["OverPy Compiler"]
        Decompiler["Workshop Decompiler"]
        WebUI["Web Interface"]
    end
    
    GameFiles -->|"extraction"| DataTool
    DataTool -->|"generate"| StringsJSON
    StringsJSON -->|"read"| Generator
    Generator -->|"update"| ActionsTS
    Generator -->|"update"| ValuesTS
    Generator -->|"update"| ConstantsTS
    Generator -->|"update"| LocalizedStringsTS
    Generator -->|"update"| OtherTS
    
    ActionsTS --> Compiler
    ValuesTS --> Compiler
    ConstantsTS --> Compiler
    LocalizedStringsTS --> Compiler
    OtherTS --> Compiler
    
    ActionsTS --> Decompiler
    ValuesTS --> Decompiler
    ConstantsTS --> Decompiler
    LocalizedStringsTS --> Decompiler
    OtherTS --> Decompiler
    
    LocalizedStringsTS --> WebUI
```

Sources: [generate-the-other-languages-doc.js:29-201](), [src/data/localizedStrings.ts](), [src/data/other.ts]()

## String Data Structure

Localized strings in OverPy are structured as JavaScript objects with GUIDs and language-specific translations. Each translatable string is represented as an object with its unique GUID and translations for various languages.

```mermaid
classDiagram
    class LocalizableString {
        guid: string
        "en-US": string
        "de-DE": string
        "es-ES": string
        "es-MX": string
        "fr-FR": string
        "it-IT": string
        "ja-JP": string
        "ko-KR": string
        "pl-PL": string
        "pt-BR": string
        "ru-RU": string
        "th-TH": string
        "tr-TR": string
        "zh-CN": string
        "zh-TW": string
    }
    
    class StringCategories {
        normalStrKw: Record~string, LocalizableString~
        eventKw: Record~string, LocalizableString~
        ruleKw: Record~string, LocalizableString~
        customGameSettingsKw: Record~string, LocalizableString~
    }
    
    StringCategories --> LocalizableString : contains
```

Sources: [src/data/localizedStrings.ts:26-1504](), [src/data/other.ts:22-358]()

## Translation Generation Process

The generation of translation files involves extracting strings from Overwatch game files and processing them into TypeScript files used by OverPy. This process is handled by the `generate-the-other-languages-doc.js` script.

```mermaid
sequenceDiagram
    participant DT as DataTool
    participant Script as generate-the-other-languages-doc.js
    participant JSON as strings.json
    participant TS as TypeScript Files
    
    Script->>DT: Execute DataTool extract command
    DT->>JSON: Generate strings.json
    Script->>JSON: Read strings.json
    Script->>Script: Create GUID mappings
    Script->>Script: Process JSON objects
    
    loop For each file
        Script->>TS: Read file content
        Script->>Script: Find JSON objects
        Script->>Script: Add translations
        Script->>TS: Write updated file
    end
```

Sources: [generate-the-other-languages-doc.js:29-201]()

## Key Components

### 1. DataTool Extraction

The system uses DataTool to extract localized strings from Overwatch game files. The extraction command is configured through environment variables:

- `DATATOOL_PATH` - Path to the DataTool executable
- `OVERWATCH_PATH` - Path to the Overwatch installation

The extracted data is saved as `strings.json` in the output folder.

Sources: [generate-the-other-languages-doc.js:10-12](), [generate-the-other-languages-doc.js:29-40]()

### 2. GUID Mapping

The system creates mappings between GUIDs and localized strings, which allows for efficient lookup of translations. Three main mappings are created:

- `guidToLocaleMap` - Maps GUIDs to locale objects
- `enUSToGuidMap` - Maps English strings to GUIDs
- `enUSFuzzyToGuidMap` - Maps normalized English strings to GUIDs (used for fuzzy matching)

Sources: [generate-the-other-languages-doc.js:42-66]()

### 3. File Processing

The script processes several TypeScript files to add or update translations. The files processed include:

- `actions.ts`
- `values.ts`
- `constants.ts`
- `heroes.ts`
- `maps.ts`
- `gamemodes.ts`
- `customGameSettings.ts`
- `ui.ts`
- `argnames.ts`
- `localizedStrings.ts`
- `other.ts`

Sources: [generate-the-other-languages-doc.js:180-190]()

### 4. Language Support

The string translation system supports 14 languages:

| Code | Language |
|------|----------|
| en-US | English |
| de-DE | German |
| es-ES | Spanish (Europe) |
| es-MX | Spanish (Latin America) |
| fr-FR | French |
| it-IT | Italian |
| ja-JP | Japanese |
| ko-KR | Korean |
| pl-PL | Polish |
| pt-BR | Portuguese |
| ru-RU | Russian |
| th-TH | Thai |
| zh-CN | Chinese (Simplified) |
| zh-TW | Chinese (Traditional) |

Sources: [demo.html:73-87](), [strings/strings.json]()

## Localized String Structure

A localized string in OverPy is represented as a JavaScript object with a GUID and translations for each supported language. Here's an example:

```javascript
{
    "guid": "00000000C0AE",
    "en-US": "Attack",
    "de-DE": "Angreifen",
    "es-ES": "Atacar",
    "es-MX": "Atacar",
    "fr-FR": "Attaquer",
    "it-IT": "Attacca",
    "ja-JP": "攻撃",
    "pl-PL": "Atakuj",
    "pt-BR": "Atacar",
    "ru-RU": "Атаковать",
    "th-TH": "โจมตี",
    "tr-TR": "Saldırı",
    "zh-CN": "进攻",
    "zh-TW": "攻擊",
    "ko-KR": "Attack"
}
```

These localized strings are organized into categories in different files:

- `localizedStrings.ts` - General UI strings and game terminology
- `other.ts` - Specialized strings for game settings, rules, and events

Sources: [src/data/localizedStrings.ts:372-405](), [src/data/other.ts:22-358]()

## Using Translations in the Web Interface

The web interface (demo.html) allows users to select a language from a dropdown menu. The selected language is used when compiling or decompiling code.

```mermaid
sequenceDiagram
    participant User
    participant UI as Web Interface
    participant Compiler as OverPy Compiler
    participant Output as Workshop Code
    
    User->>UI: Select language
    User->>UI: Input OverPy code
    User->>UI: Click "Compile"
    UI->>Compiler: Call compile() with language
    Compiler->>Compiler: Load strings for selected language
    Compiler->>Compiler: Process code
    Compiler->>Output: Generate localized Workshop code
    Output->>UI: Display localized result
```

Sources: [demo.html:72-88](), [demo.html:367-390]()

## Translation Process Example

To understand how translations are added to a file, let's look at the process:

1. The script reads the file content
2. It looks for sections between `//begin-json` and `//end-json` markers
3. For each matching string, it finds the corresponding GUID
4. It adds translations for all supported languages
5. It writes the updated content back to the file

This process ensures that all translatable strings have consistent translations across the application.

Sources: [generate-the-other-languages-doc.js:75-98](), [generate-the-other-languages-doc.js:100-160]()

## Key Functions for Working with Translations

The `generate-the-other-languages-doc.js` script contains several key functions:

1. `generateStringsFile()` - Extracts strings from Overwatch game files
2. `getGuids()` - Creates mappings between GUIDs and localized strings
3. `replaceJsonObjectsInFile()` - Updates translations in TypeScript files
4. `addTranslations()` - Adds translations to content objects
5. `dataToolLocaleToOverPyLocale()` - Converts locale format from DataTool to OverPy format

Sources: [generate-the-other-languages-doc.js:29-40](), [generate-the-other-languages-doc.js:42-66](), [generate-the-other-languages-doc.js:75-98](), [generate-the-other-languages-doc.js:100-160](), [generate-the-other-languages-doc.js:193-201]()

## Usage in OverPy

When developing OverPy code, the translation system works behind the scenes to ensure that your code is correctly localized based on the selected language. The compiler and decompiler components automatically handle translations, so you don't need to manually specify translations in your code.

The web interface provides a dropdown menu to select the language, which is then passed to the compile and decompile functions.

Sources: [demo.html:72-88](), [demo.html:351-390]()

## Conclusion

The String Translation system in OverPy provides comprehensive multi-language support for the entire application. By extracting localization data from Overwatch game files and organizing it into structured TypeScript files, the system enables consistent translations across all components. The GUID-based approach ensures that translations are correctly mapped and maintained as the application evolves.

---

# Page: Bot System

# Bot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/bots/example_gamemode.opy](modules/bots/example_gamemode.opy)
- [modules/bots/pathfinding/compressedPathmaps/lijiang_garden.opy](modules/bots/pathfinding/compressedPathmaps/lijiang_garden.opy)
- [modules/bots/pathfinding/compressedPathmaps/necropolis_no_spawns.opy](modules/bots/pathfinding/compressedPathmaps/necropolis_no_spawns.opy)
- [modules/bots/pathfinding/compressedPathmaps/nepal_shrine.opy](modules/bots/pathfinding/compressedPathmaps/nepal_shrine.opy)
- [modules/bots/pathfinding/generateCompressedPathmap.html](modules/bots/pathfinding/generateCompressedPathmap.html)
- [modules/bots/pathfinding/pathmap_generator.opy](modules/bots/pathfinding/pathmap_generator.opy)
- [modules/bots/pathfinding/pathmaps/lijiang_garden.opy](modules/bots/pathfinding/pathmaps/lijiang_garden.opy)
- [modules/bots/pathfinding/pathmaps/necropolis_no_spawns.opy](modules/bots/pathfinding/pathmaps/necropolis_no_spawns.opy)
- [modules/bots/pathfinding/pathmaps/nepal_shrine.opy](modules/bots/pathfinding/pathmaps/nepal_shrine.opy)

</details>



The Bot System is a component of OverPy that enables developers to create AI-controlled bots in Overwatch custom game modes. It provides pathfinding capabilities and a basic state machine for bot behavior, allowing bots to navigate maps intelligently and interact with players. This system is designed to be easily integrated into custom game modes and can be adapted for various bot types and behaviors.

For information about custom game settings, see [Custom Game Settings](#10.2).

## System Overview

The Bot System consists of two main components:

1. **Pathfinding System**: A node-based navigation system that allows bots to find paths through the map.
2. **Bot AI**: A state machine that controls bot behavior based on predefined conditions.

```mermaid
flowchart TD
    subgraph "Bot System"
        Pathmaps["Pathmap Data"] --> PathfindingEngine["Pathfinding Engine"]
        PathfindingEngine --> BotStateMachine["Bot State Machine"]
        BotStateMachine --> BotBehavior["Bot Behaviors"]
    end
    
    subgraph "Tools"
        PathmapGenerator["Pathmap Generator\nFNTOS"] --> RawPathmap["Raw Pathmap Data"]
        RawPathmap --> CompressedPathmap["Compressed Pathmap\nGenerator"]
        CompressedPathmap --> Pathmaps
    end
    
    subgraph "Game Integration"
        BotBehavior --> Walking["Walking Logic"]
        BotBehavior --> Fighting["Fighting Logic"]
        BotBehavior --> IdlingLogic["Idling Logic"]
        Walking --> TargetSelection["Target Node Selection"]
        Walking --> MovementExecution["Movement Execution"]
        Fighting --> AbilityUsage["Ability Usage"]
        Fighting --> CombatMovement["Combat Movement"]
    end
```

Sources: [modules/bots/example_gamemode.opy:58-71](), [modules/bots/example_gamemode.opy:72-75]()

## Bot State Machine

The Bot AI is built on a simple state machine with three primary states that control bot behavior. Each state has specific rules for transitioning to other states and defines how the bot should behave.

```mermaid
stateDiagram-v2
    [*] --> IDLING
    
    IDLING --> WALKING: "Enemy found"
    WALKING --> FIGHTING: "Enemy in range\n(≤7m, <1.2m vertical, LoS)"
    FIGHTING --> IDLING: "Enemy dies"
    FIGHTING --> WALKING: "Enemy out of range\nfor 5 seconds"
    WALKING --> IDLING: "Enemy dies"
    
    state IDLING {
        [*] --> StopMovement
        StopMovement --> FindEnemy
        FindEnemy --> [*]
    }
    
    state WALKING {
        [*] --> SelectTargetNode
        SelectTargetNode --> MoveTowardNode
        MoveTowardNode --> CheckReachedNode
        CheckReachedNode --> SelectNextNode: "Node reached"
        SelectNextNode --> MoveTowardNode
        CheckReachedNode --> [*]: "Enemy in range"
    }
    
    state FIGHTING {
        [*] --> MoveTowardEnemy
        MoveTowardEnemy --> UseAbilities
        UseAbilities --> CheckEnemyInRange
        CheckEnemyInRange --> [*]: "Enemy out of range"
        CheckEnemyInRange --> MoveTowardEnemy
    }
```

The state machine implementation in the example gamemode defines:

- **IDLING state**: The bot has no enemy to target or is dead and is not doing anything.
- **WALKING state**: The bot has found a suitable enemy and will walk towards them, following the node graph. The bot constantly faces the targeted player and will use abilities if in line of sight.
- **FIGHTING state**: Entered when the bot is within 7 meters, less than 1.2 meters vertical difference, and has line of sight to the player. In this state, the bot moves directly toward the player without pathfinding and attacks with its primary weapon.

Sources: [modules/bots/example_gamemode.opy:58-71](), [modules/bots/example_gamemode.opy:72-75](), [modules/bots/example_gamemode.opy:208-307]()

## Pathfinding System

The pathfinding system uses a node graph to navigate bots through the map. Each node represents a navigable position, and connections between nodes represent paths a bot can follow.

```mermaid
flowchart TD
    subgraph "Pathfinding Components"
        NodePositions["nodePositions\n(Array of positions)"]
        NodeGraph["uncompressedData\n(Node connection graph)"]
        CurrentNode["targetNode\n(Current target node)"]
        DestinationNode["destNode\n(Ultimate destination)"]
    end
    
    subgraph "Pathfinding Process"
        FindClosestNode["Find closest visible node\nto bot"]
        FindClosestNode --> CurrentNode
        FindTargetNode["Find closest node to\ntarget player with LoS"]
        FindTargetNode --> DestinationNode
        CurrentNode --> MoveToCurrent["Move toward current node"]
        MoveToCurrent --> NodeReached{"Node reached?"}
        NodeReached -- "Yes" --> LookupNextNode["Look up next node\nin path using\nuncompressedData"]
        NodeReached -- "No" --> MoveToCurrent
        LookupNextNode --> UpdateCurrentNode["Update targetNode"]
        UpdateCurrentNode --> MoveToCurrent
    end
    
    subgraph "Data Flow"
        CompressedData["compressedData\n(Compressed pathmap)"]
        CompressedData --> Decompress["Decompress on game start"]
        Decompress --> NodeGraph
    end
    
    NodeGraph --> LookupNextNode
```

The pathfinding system works as follows:

1. When a bot targets an enemy, it finds the closest node to itself that is visible and accessible
2. It also finds the closest node to the target player that has line of sight
3. The bot moves toward its current target node
4. When a node is reached, the next node in the path to the destination is determined using the uncompressed pathmap data
5. This process continues until the bot reaches a node close enough to directly engage the enemy

Sources: [modules/bots/example_gamemode.opy:254-266](), [modules/bots/example_gamemode.opy:336-356](), [modules/bots/example_gamemode.opy:151-186]()

## Pathmap Generation and Compression

Creating pathmaps for maps is a two-step process:

1. **Generating the raw pathmap** using the pathmap_generator tool
2. **Compressing the pathmap** using the generateCompressedPathmap tool

```mermaid
flowchart LR
    subgraph "Pathmap Generation Process"
        direction LR
        Start["Start pathmap_generator\nin game (FNTOS)"] --> PlaceNodes["Place nodes in map"]
        PlaceNodes --> GenerateConnections["Generate connections\nbetween nodes"]
        GenerateConnections --> TestConnections["Test connections\nwith dummy bot"]
        TestConnections --> ExportWorkshop["Export as\nWorkshop actions"]
        ExportWorkshop --> ImportToCompressor["Import to\ncompressed pathmap\ngenerator"]
        ImportToCompressor --> GeneratePathData["Generate optimal\npaths between all nodes"]
        GeneratePathData --> CompressData["Compress data with\nrun-length encoding"]
        CompressData --> ExportData["Export as OverPy code\nor game mode"]
    end
```

### Pathmap Generator (FNTOS)

The pathmap generator is an in-game tool that allows you to:

1. Place nodes throughout a map
2. Generate connections between nearby nodes
3. Test these connections using a dummy bot to ensure they are navigable
4. Export the resulting node graph as Workshop actions

Key features:
- Nodes are placed where the player is standing
- Connections are tested for accessibility using a Reinhardt bot
- The tool visualizes nodes and their connections to help with debugging

Sources: [modules/bots/pathfinding/pathmap_generator.opy:3-7](), [modules/bots/pathfinding/pathmap_generator.opy:96-102](), [modules/bots/pathfinding/pathmap_generator.opy:256-326]()

### Compressed Pathmap Generator

The compressed pathmap generator is a web-based tool that:

1. Takes the Workshop actions from the pathmap generator as input
2. Generates the optimal path from each node to every other node
3. Compresses this data using run-length encoding
4. Outputs compressed data that can be included in a game mode

The compression significantly reduces the size of the pathmap data, making it more efficient to include in game modes.

Sources: [modules/bots/pathfinding/generateCompressedPathmap.html:185-329](), [modules/bots/example_gamemode.opy:151-186]()

## Pathmap Data Structure

The pathfinding system relies on three key data structures:

```mermaid
classDiagram
    class NodePositions {
        Array~Vector3~
        Stores 3D positions of all nodes
    }
    
    class CompressedData {
        Array~String~
        Run-length encoded path data
    }
    
    class UncompressedData {
        Array~Array~Int~~
        For each node, stores next node in path to each destination
    }
    
    class Alphabet {
        String
        Character set used for encoding
    }
    
    CompressedData --> UncompressedData: Decompressed on game start
    Alphabet --> CompressedData: Used for encoding/decoding
    NodePositions --> UncompressedData: References positions by index
```

The system uses:

1. **nodePositions**: An array of 3D vectors representing node positions in the map
2. **compressedData**: Compressed representation of the path data
3. **uncompressedData**: A 2D array where `uncompressedData[currentNode][destinationNode]` gives the next node in the optimal path

When a game starts:
1. The compressed data is decompressed into the uncompressedData structure
2. Bots use this data to find paths between nodes
3. When a bot reaches a node, it looks up the next node to move to based on its destination

Sources: [modules/bots/example_gamemode.opy:79-84](), [modules/bots/example_gamemode.opy:151-186](), [modules/bots/example_gamemode.opy:336-356]()

## Bot Behaviors

The example gamemode implements a Reinhardt bot with the following behaviors:

### Walking Behavior

When in the WALKING state, the bot:
- Finds the nearest node to itself that is in line of sight
- Moves toward that node
- When it reaches a node, it looks up the next node in the path to the destination
- Faces the targeted player at all times
- Uses Firestrike ability when the player is in line of sight
- Automatically jumps over obstacles and cliffs

Sources: [modules/bots/example_gamemode.opy:244-266](), [modules/bots/example_gamemode.opy:297-305](), [modules/bots/example_gamemode.opy:314-333]()

### Fighting Behavior

When in the FIGHTING state, the bot:
- Moves directly toward the targeted player
- Continuously attacks with its hammer (primary fire)
- Returns to WALKING state if the player moves out of range for 5 seconds

Sources: [modules/bots/example_gamemode.opy:268-295]()

### Idle Behavior

When in the IDLING state, the bot:
- Stops all movement and button presses
- Periodically searches for the closest enemy player
- Transitions to WALKING state when an enemy is found

Sources: [modules/bots/example_gamemode.opy:208-223](), [modules/bots/example_gamemode.opy:307-312]()

## Using Bots in Custom Gamemodes

To use the Bot System in your custom game mode:

1. **Include pathmap data** for the maps you want to support:
   ```
   #!include "pathfinding/compressedPathmaps/map_name.opy"
   ```

2. **Initialize the pathfinding system** by decompressing the pathmap data

3. **Create dummy bots** using the `createDummy()` function

4. **Implement bot behavior rules** using the state machine pattern

The example gamemode provides a complete implementation that can be used as a starting point.

Table of available pre-made pathmaps:

| Map | Compressed Pathmap File | Node Count |
|-----|-------------------------|------------|
| Ecopoint Antarctica | ecopoint_antarctica.opy | Varies |
| Necropolis | necropolis_no_spawns.opy | Varies |
| Lijiang Garden | lijiang_garden.opy | 128+ |
| Black Forest | black_forest.opy | Varies |
| Nepal Shrine | nepal_shrine.opy | 190+ |

Sources: [modules/bots/example_gamemode.opy:46-55](), [modules/bots/example_gamemode.opy:109-133](), [modules/bots/example_gamemode.opy:151-186](), [modules/bots/example_gamemode.opy:189-191]()

## System Limitations and Considerations

When using the Bot System, be aware of the following limitations:

1. **Performance impact**: The pathfinding system requires significant computational resources, especially with many bots. Consider reducing the node count for better performance.

2. **Map-specific pathmaps**: Each map requires its own pathmap. Currently, only a few maps have pre-made pathmaps.

3. **Vertical navigation**: The system has limitations with vertical navigation. Bots may struggle with complex vertical structures.

4. **Line of sight checks**: The system relies heavily on line of sight checks, which can be computationally expensive.

5. **State transitions**: The conditions for state transitions might need adjustment for different bot types and game modes.

Sources: [modules/bots/example_gamemode.opy:58-71](), [modules/bots/example_gamemode.opy:186](), [modules/bots/pathfinding/pathmap_generator.opy:41-42]()

## Creating Custom Pathmaps

If you need to create pathmaps for maps not included in the pre-made collection:

1. Use the pathmap generator tool (`FNTOS`) in-game
2. Place nodes strategically throughout the map:
   - Place nodes at key positions and junctions
   - Ensure nodes have clear lines of sight to connected nodes
   - Use more nodes in complex areas
3. Generate and test connections
4. Export as Workshop actions
5. Use the compressed pathmap generator tool to create the final pathmap
6. Include the compressed pathmap in your game mode

Sources: [modules/bots/pathfinding/pathmap_generator.opy:3-7](), [modules/bots/pathfinding/generateCompressedPathmap.html:332-333](), [modules/bots/pathfinding/generateCompressedPathmap.html:351-372]()

---

# Page: Pathfinding

# Pathfinding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/bots/example_gamemode.opy](modules/bots/example_gamemode.opy)
- [modules/bots/pathfinding/compressedPathmaps/lijiang_garden.opy](modules/bots/pathfinding/compressedPathmaps/lijiang_garden.opy)
- [modules/bots/pathfinding/compressedPathmaps/necropolis_no_spawns.opy](modules/bots/pathfinding/compressedPathmaps/necropolis_no_spawns.opy)
- [modules/bots/pathfinding/compressedPathmaps/nepal_shrine.opy](modules/bots/pathfinding/compressedPathmaps/nepal_shrine.opy)
- [modules/bots/pathfinding/generateCompressedPathmap.html](modules/bots/pathfinding/generateCompressedPathmap.html)
- [modules/bots/pathfinding/pathmap_generator.opy](modules/bots/pathfinding/pathmap_generator.opy)
- [modules/bots/pathfinding/pathmaps/lijiang_garden.opy](modules/bots/pathfinding/pathmaps/lijiang_garden.opy)
- [modules/bots/pathfinding/pathmaps/necropolis_no_spawns.opy](modules/bots/pathfinding/pathmaps/necropolis_no_spawns.opy)
- [modules/bots/pathfinding/pathmaps/nepal_shrine.opy](modules/bots/pathfinding/pathmaps/nepal_shrine.opy)

</details>



The OverPy pathfinding system enables AI-controlled bot characters to navigate through Overwatch maps intelligently. This system provides the foundation for creating bot behaviors that can traverse map terrain, find optimal paths to targets, and avoid obstacles. This page documents the technical components and usage of the pathfinding system within the OverPy codebase.

## System Overview

The pathfinding system uses a node-based approach where maps are represented as graphs of connected positions. The system has three main components:

1. **Node Graph Generation**: Tools for manually placing nodes and testing connections
2. **Pathmap Compression**: Converting node graphs into efficient, compressed lookup tables
3. **Runtime Navigation**: Bot movement logic that uses decompressed pathmaps

This architecture allows for efficient pathfinding without requiring expensive runtime calculations:

```mermaid
flowchart TD
    subgraph "Map Creation Phase"
        NodePlacement["Node Placement Tool"]
        ConnectionGeneration["Connection Testing"]
        NodeGraph["Node Graph\n(nodePositions & nodeConnections)"]
        NodePlacement --> ConnectionGeneration
        ConnectionGeneration --> NodeGraph
    end
    
    subgraph "Pathmap Generation Phase"
        PathComputation["Shortest Path Computation"]
        Compression["Run-Length Encoding"]
        NodeGraph --> PathComputation
        PathComputation --> Compression
        CompressedPathmap["Compressed Pathmap\n(alphabet & compressedData)"]
        Compression --> CompressedPathmap
    end
    
    subgraph "Runtime Phase"
        Decompression["Decompression"]
        BotNavigation["Bot State Machine"]
        CompressedPathmap --> Decompression
        Decompression --> uncompressedData["uncompressedData"]
        uncompressedData --> BotNavigation
        BotNavigation -->|"Uses"| NextNodeLookup["Next Node Lookup"]
        NextNodeLookup -->|"Controls"| BotMovement["Bot Movement"]
    end
```

Sources: modules/bots/example_gamemode.opy, modules/bots/pathfinding/pathmap_generator.opy, modules/bots/pathfinding/generateCompressedPathmap.html

## Node Graph Creation

The node graph is the foundation of the pathfinding system and consists of two main arrays:

1. `nodePositions`: An array of 3D vectors representing traversable locations
2. `nodeConnections`: A 2D array where `nodeConnections[i]` contains indices of nodes connected to node `i`

### Pathmap Generator Tool

The pathfinding system includes a standalone pathmap generator gamemode that allows you to:

```mermaid
flowchart TD
    Start([Start]) --> PlaceNodes["Place Nodes\n(Primary Fire)"]
    PlaceNodes --> GenerateConnections["Generate Connections\n(Crouch+Interact)"]
    GenerateConnections --> ConnectionTests["Connection Tests"]
    
    subgraph "Connection Testing"
        ConnectionTests --> LOSCheck["Line of Sight Check"]
        ConnectionTests --> GapCheck["Traversable Gap Check"]
        ConnectionTests --> BotTest["Dummy Bot Navigation Test"]
        
        LOSCheck --> |"Pass"| ValidConnection["Valid Connection"]
        GapCheck --> |"Pass"| ValidConnection
        BotTest --> |"Pass"| ValidConnection
        
        ValidConnection --> |"Add to"| nodeConnections["nodeConnections Array"]
    end
    
    nodeConnections --> SaveData["Save nodePositions & nodeConnections"]
```

The tool tests potential connections with multiple checks:

1. **Line of sight**: Ensures nodes can "see" each other
2. **Gap detection**: Checks if there are traversable gaps
3. **Bot simulation**: Uses a dummy bot to verify traversability

Key pathmap generator functions:

- Node placement: [modules/bots/pathfinding/pathmap_generator.opy:226-230]()
- Connection generation: [modules/bots/pathfinding/pathmap_generator.opy:256-326]()
- Bot testing logic: [modules/bots/pathfinding/pathmap_generator.opy:296-314]()

Sources: modules/bots/pathfinding/pathmap_generator.opy

## Pathmap Generation and Compression

For efficient runtime use, node graphs are processed into compressed pathmaps using the `generateCompressedPathmap.html` tool.

### Pathmap Computation Process

```mermaid
flowchart TD
    NodeGraph["Node Graph Input"] --> ParseInput["Parse Workshop Code"]
    ParseInput --> CreateGraph["Create Graph Structure"]
    CreateGraph --> ComputePaths["Compute All Shortest Paths\n(Dijkstra's Algorithm)"]
    ComputePaths --> CreateTable["Create Next-Node Lookup Table"]
    CreateTable --> CompressData["Compress with Run-Length Encoding"]
    CompressData --> OutputFormat["Generate Compressed Output"]
    
    ComputePaths -->|"For each node pair"| NextNode["Determine next node in path"]
    NextNode --> CreateTable
```

The generation and compression algorithm:

1. Creates a weighted graph based on node positions and connections
2. Uses Dijkstra's algorithm to compute shortest paths between all node pairs
3. For each path, stores only the next node to move towards
4. Compresses this lookup table using run-length encoding

Key pathmap generation functions:

- Graph creation: [modules/bots/pathfinding/generateCompressedPathmap.html:198-204]()
- Path computation: [modules/bots/pathfinding/generateCompressedPathmap.html:246-265]()
- Compression logic: [modules/bots/pathfinding/generateCompressedPathmap.html:276-290]()

Sources: modules/bots/pathfinding/generateCompressedPathmap.html

### Compression Format

The compressed pathmap consists of:

1. **`alphabet`**: A string of characters used for decoding
   ```
   alphabet = "\u0001\u0002\u0003\u0004\u0005..."
   ```

2. **`compressedData`**: An array of encoded strings
   ```
   compressedData = ["\u0002\u0002\u0003\u0003\u0003\u0006...", ...]
   ```

Each pair of characters in the compressed data represents:
- First character: Number of consecutive occurrences (indexed in alphabet)
- Second character: The value itself (indexed in alphabet, minus 1)

Sources: modules/bots/pathfinding/compressedPathmaps/necropolis_no_spawns.opy, modules/bots/pathfinding/compressedPathmaps/lijiang_garden.opy

## Runtime Pathfinding System

At runtime, the pathfinding system decompresses the pathmap data and uses it to guide bot navigation.

### Pathmap Decompression

When a gamemode starts, it first loads and decompresses the pathmap:

```mermaid
flowchart TD
    LoadMap["Load Map-Specific Pathmap"] --> InitDecompression["Initialize Decompression"]
    InitDecompression --> ProcessData["Process Compressed Data"]
    
    subgraph "Decompression Process"
        ProcessData --> DecodePair["Decode Character Pair"]
        DecodePair --> RLEValue["Get Run Length from alphabet"]
        DecodePair --> NodeValue["Get Node Value from alphabet"]
        RLEValue --> FillArray["Fill Array with Repeated Values"]
        NodeValue --> FillArray
        FillArray --> BuildTable["Build uncompressedData Table"]
        BuildTable --> NextPair{"More Data?"}
        NextPair -->|"Yes"| DecodePair
        NextPair -->|"No"| Cleanup["Clean Up Resources"]
    end
    
    Cleanup --> Ready["Pathfinding Ready"]
```

The decompression code creates the `uncompressedData` lookup table, a 2D array where `uncompressedData[sourceNode][destNode]` contains the index of the next node to move to when traveling from `sourceNode` to `destNode`.

Key decompression implementation: [modules/bots/example_gamemode.opy:151-186]()

Sources: modules/bots/example_gamemode.opy:151-186

### Bot Navigation Using Pathmaps

Bots navigate using a state machine with three primary states:

```mermaid
stateDiagram-v2
    [*] --> IDLING
    
    IDLING --> WALKING: "Enemy found"
    WALKING --> FIGHTING: "Enemy in range (<7m)"
    
    FIGHTING --> IDLING: "Enemy out of range for 5sec"
    FIGHTING --> IDLING: "Bot or enemy died"
    WALKING --> IDLING: "Bot or enemy died"
    
    IDLING: No target or dead
    IDLING: Not using pathfinding
    
    WALKING: Following node graph
    WALKING: Looking for nearest nodes
    WALKING: Using uncompressedData table
    
    FIGHTING: Direct movement to enemy
    FIGHTING: Not using pathfinding
```

The pathfinding logic is primarily used during the WALKING state with these key steps:

1. **Find bot's closest node**: Locates nearest traversable node to the bot
   [modules/bots/example_gamemode.opy:253-264]()

2. **Find target's closest node**: Locates nearest node to enemy with line of sight
   [modules/bots/example_gamemode.opy:230-241]()

3. **Lookup next node**: Uses `uncompressedData` to determine next node in path
   ```javascript
   eventPlayer.targetNode = uncompressedData[eventPlayer.targetNode][eventPlayer.destNode]
   ```
   [modules/bots/example_gamemode.opy:346-347]()

4. **Move to node**: Moves bot toward target node until reached
   [modules/bots/example_gamemode.opy:336-356]()

Sources: modules/bots/example_gamemode.opy:208-356

## Bot AI Integration

The pathfinding system integrates with the bot AI through three behavior states that control how movement occurs.

### IDLING State

When in the IDLING state, the bot:
- Is not actively using pathfinding
- May be searching for targets or is dead
- Stops any movement and button pressing

Implementation: [modules/bots/example_gamemode.opy:208-214]()

### WALKING State

The WALKING state is where pathfinding is primarily used:

```mermaid
flowchart TD
    UpdateDest["Update destination node\n(closest to enemy)"] --> FindClosest["Find closest node to bot"]
    FindClosest --> MoveToNode["Move toward target node"]
    MoveToNode --> NodeReached{"Node reached?"}
    NodeReached -->|"No"| MoveToNode
    NodeReached -->|"Yes"| LookupNext["Lookup next node in path\nuncompressedData[currentNode][destNode]"]
    LookupNext --> DestReached{"Destination\nreached?"}
    DestReached -->|"No"| MoveToNode
    DestReached -->|"Yes"| EnterFighting["Enter FIGHTING state"]
```

The bot also performs additional behaviors while walking:
- Fires projectiles at enemies in line of sight
- Jumps over obstacles and cliffs
- Updates movement direction toward current target node

Implementation: 
- Destination updates: [modules/bots/example_gamemode.opy:230-242]()
- Movement control: [modules/bots/example_gamemode.opy:251-252]()
- Node navigation: [modules/bots/example_gamemode.opy:336-356]()

### FIGHTING State

When in the FIGHTING state, the bot:
- Directly approaches the enemy (no pathfinding)
- Attacks with melee (primary fire)
- Returns to WALKING state if enemy moves out of range

Implementation: [modules/bots/example_gamemode.opy:280-295]()

Sources: modules/bots/example_gamemode.opy:208-356

## Including Pathmaps in Your Gamemode

To use pathfinding in your gamemode, include the pre-compressed pathmaps for supported maps:

```javascript
#!include "pathfinding/compressedPathmaps/ecopoint_antarctica.opy"
#!include "pathfinding/compressedPathmaps/necropolis_no_spawns.opy"
#!include "pathfinding/compressedPathmaps/lijiang_garden.opy"
#!include "pathfinding/compressedPathmaps/black_forest.opy"
#!include "pathfinding/compressedPathmaps/nepal_shrine.opy"
```

Then load the appropriate pathmap based on the current map:

```javascript
if getCurrentMap() == Map.NECROPOLIS:
    alphabet = ALPHABET_NECROPOLIS
    compressedData = DATA_NECROPOLIS
    nodePositions = POSITIONS_NECROPOLIS
elif getCurrentMap() == Map.LIJIANG_GARDEN:
    alphabet = ALPHABET_LIJIANG_GARDEN
    compressedData = DATA_LIJIANG_GARDEN
    nodePositions = POSITIONS_LIJIANG_GARDEN
// ...and so on for other maps
```

Sources: modules/bots/example_gamemode.opy:46-50, modules/bots/example_gamemode.opy:134-149

## Creating Custom Pathmaps

To create a pathmap for an unsupported map, follow these steps:

1. **Generate the node graph**:
   - Use `pathmap_generator.opy` gamemode
   - Place nodes with primary fire
   - Generate connections with crouch+interact
   - Copy the resulting `nodePositions` and `nodeConnections` arrays

2. **Create the compressed pathmap**:
   - Open `generateCompressedPathmap.html` in a browser
   - Paste the Workshop code containing node arrays
   - Click "Generate" to produce the compressed pathmap
   - Copy the output for use in your gamemode

3. **Integrate the pathmap**:
   - Create a new file in the `compressedPathmaps` directory
   - Define the alphabet and data constants
   - Include the file in your gamemode
   - Add a condition to load your map's data

Sources: modules/bots/pathfinding/pathmap_generator.opy, modules/bots/pathfinding/generateCompressedPathmap.html:351-376

## Performance Considerations

The pathfinding system is designed for performance efficiency:

- **Precomputation**: All shortest paths are calculated in advance
- **Compression**: Pathmaps are heavily compressed to reduce memory usage
- **Resource cleanup**: After decompression, temporary resources are released
- **Lazy initialization**: Pathmaps are only loaded for the current map

When managing bot navigation, consider:

- Position the nodes strategically to minimize the total number needed
- Avoid creating too many connections between nodes
- Ensure nodes have clear lines of sight where possible
- Test bot navigation thoroughly on complex terrain

Sources: modules/bots/example_gamemode.opy:179-185

## Example Implementation

The repository includes a complete example gamemode with Reinhardt bots that demonstrates the pathfinding system in action. Study this implementation to understand how all components work together:

- Bot state machine: [modules/bots/example_gamemode.opy:72-76]()
- Map loading: [modules/bots/example_gamemode.opy:134-149]()
- Pathmap decompression: [modules/bots/example_gamemode.opy:151-186]()
- Bot navigation logic: [modules/bots/example_gamemode.opy:208-356]()

Sources: modules/bots/example_gamemode.opy

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runTests.mjs](runTests.mjs)
- [src/tests/decompiler/customGameSettings.txt](src/tests/decompiler/customGameSettings.txt)
- [src/tests/decompiler/results/customGameSettings.opy](src/tests/decompiler/results/customGameSettings.opy)
- [src/tests/results/comments.txt](src/tests/results/comments.txt)

</details>



This document describes the testing framework used in OverPy to verify the correctness of the compiler and decompiler components. The framework provides automated testing capabilities to ensure that code compilation and decompilation processes produce expected outputs.

## Overview

The OverPy testing framework is designed to validate two primary functionalities:

1. **Compilation Testing**: Verifies that OverPy code is correctly compiled into Overwatch Workshop code
2. **Decompilation Testing**: Ensures Workshop code is accurately decompiled back into OverPy code

The framework follows a simple but effective pattern: it processes input files through the compiler or decompiler and compares the output against expected results stored in the repository.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        direction LR
        runner["runTests.mjs"]
        compileTests["Compilation Tests"]
        decompileTests["Decompilation Tests"]
        
        runner --> compileTests
        runner --> decompileTests
        
        compileTests --> compareCompile["Compare Results"]
        decompileTests --> compareDecompile["Compare Results"]
    end
    
    subgraph "Core Components"
        compiler["compile()"]
        decompiler["decompileAllRules()"]
    end
    
    compileTests --> compiler
    compiler --> compareCompile
    decompileTests --> decompiler
    decompiler --> compareDecompile
```

Sources: [runTests.mjs:1-204]()

## Test Structure

The testing framework is organized into distinct directories for different test types:

| Test Type | Input Directory | Expected Output Directory |
|-----------|----------------|--------------------------|
| Compilation | `./src/tests/` | `./src/tests/results/` |
| Decompilation | `./src/tests/decompiler/` | `./src/tests/decompiler/results/` |

```mermaid
flowchart LR
    subgraph "Test Files Organization"
        direction TB
        tests["src/tests/"]
        resultsDir["src/tests/results/"]
        decompilerDir["src/tests/decompiler/"]
        decompilerResultsDir["src/tests/decompiler/results/"]
        
        tests --> resultsDir
        decompilerDir --> decompilerResultsDir
    end
    
    subgraph "File Types"
        opyFile[".opy files"]
        txtFile[".txt files"]
        resultOpy[".opy expected results"]
        resultTxt[".txt expected results"]
    end
    
    tests --> opyFile
    opyFile --> compile["Compile"]
    compile --> resultTxt
    resultTxt --> resultsDir
    
    decompilerDir --> txtFile
    txtFile --> decompile["Decompile"]
    decompile --> resultOpy
    resultOpy --> decompilerResultsDir
```

Sources: [runTests.mjs:61-62](), [runTests.mjs:155-156]()

## Test Runner

The test execution is handled by `runTests.mjs`, which:

1. Loads and executes all tests
2. Compares results against expected outputs
3. Displays detailed diffs for failed tests
4. Provides options to update expected results

```mermaid
flowchart TD
    start["Start runTests.mjs"]
    loadCompile["Load Compilation Tests"]
    runCompile["Run Compiler on Each Test"]
    compareCompile["Compare with Expected Results"]
    diffCompile{"Differences Found?"}
    updateCompile["Update Expected Results"]
    loadDecompile["Load Decompilation Tests"]
    runDecompile["Run Decompiler on Each Test"]
    compareDecompile["Compare with Expected Results"]
    diffDecompile{"Differences Found?"}
    updateDecompile["Update Expected Results"]
    end["End: All Tests Passed"]
    
    start --> loadCompile
    loadCompile --> runCompile
    runCompile --> compareCompile
    compareCompile --> diffCompile
    diffCompile -- "Yes" --> updateCompile
    diffCompile -- "No" --> loadDecompile
    updateCompile --> loadDecompile
    
    loadDecompile --> runDecompile
    runDecompile --> compareDecompile
    compareDecompile --> diffDecompile
    diffDecompile -- "Yes" --> updateDecompile
    diffDecompile -- "No" --> end
    updateDecompile --> end
```

Sources: [runTests.mjs:114-153](), [runTests.mjs:162-201]()

## Compilation Tests

Compilation tests verify that OverPy code (`.opy` files) is correctly transformed into Overwatch Workshop code. The test runner:

1. Loads each `.opy` file from the test directory
2. Compiles it using the `compile()` function from the OverPy compiler
3. Compares the output with the expected result stored in the results directory

If no expected result file exists, the test runner automatically creates one with the current output.

Sources: [runTests.mjs:114-152]()

## Decompilation Tests

Decompilation tests ensure that Workshop code (`.txt` files) is accurately converted back to OverPy code. The test runner:

1. Loads each `.txt` file from the decompiler test directory
2. Decompiles it using the `decompileAllRules()` function
3. Compares the output with the expected OverPy code in the decompiler results directory

As with compilation tests, if no expected result exists, one is created automatically.

Example test files include:
- Input: `src/tests/decompiler/customGameSettings.txt`
- Expected output: `src/tests/decompiler/results/customGameSettings.opy`

Sources: [runTests.mjs:162-200](), [src/tests/decompiler/customGameSettings.txt:1-66](), [src/tests/decompiler/results/customGameSettings.opy:1-47]()

## Diff Visualization

When test failures occur, the framework provides detailed difference visualization to help identify issues. The diff system:

1. Uses a custom implementation based on the `diff` package
2. Shows line numbers for context
3. Highlights added and removed content
4. Includes contextual unchanged lines around differences
5. Elides large unchanged sections for readability

```mermaid
flowchart TD
    diff["CustomDiff.diff()"]
    filterLines["Filter Differences"]
    displayContext["Add Context Lines"]
    formatOutput["Format Output:
    - Added lines in green
    - Removed lines in red
    - Context lines in grey"]
    
    diff --> filterLines
    filterLines --> displayContext
    displayContext --> formatOutput
```

Sources: [runTests.mjs:15-43](), [runTests.mjs:68-112]()

## Running Tests

To execute the test suite:

1. Ensure all dependencies are installed
2. Run the test script: `node runTests.mjs`
3. The script will:
   - Execute all compilation tests
   - Execute all decompilation tests
   - Report any differences found
   - Prompt for action when differences are detected

When differences are found, the framework presents two options:
- Continue and update the expected result (by answering "y")
- Exit with an error (by answering "n")

Sources: [runTests.mjs:145-151](), [runTests.mjs:192-198]()

## Adding New Tests

To add new tests to the framework:

1. **For Compilation Tests:**
   - Add a new `.opy` file to the `src/tests/` directory
   - Run the test framework, which will generate an expected result file

2. **For Decompilation Tests:**
   - Add a new `.txt` file with Workshop code to `src/tests/decompiler/`
   - Run the test framework to generate the expected OverPy output

The first time a test is run, the framework automatically creates the expected result file. On subsequent runs, it will compare against this file.

Sources: [runTests.mjs:129-133](), [runTests.mjs:177-181]()

## Implementation Details

The test runner is implemented as a Node.js script that imports the OverPy compiler and decompiler modules. It uses:

- The `fs` module for file operations
- The `diff` package for comparing outputs
- A custom diff implementation for better visual output
- The `readline` interface for user interaction

The core testing functions are imported from the compiled OverPy standalone module:
- `compile()`: Converts OverPy code to Workshop code
- `decompileAllRules()`: Converts Workshop code to OverPy code

Sources: [runTests.mjs:1-14]()

## Testing Custom Game Settings

The testing framework includes specialized tests for Custom Game Settings, which verify that:

1. Settings are correctly represented in the OverPy syntax
2. Settings are properly preserved during decompilation
3. The hierarchical structure of settings is maintained

Example test file formats:
- Workshop format (input): Custom game settings with hierarchical organization for lobby, modes, and hero settings
- OverPy format (expected output): The equivalent settings in OverPy syntax

Sources: [src/tests/decompiler/customGameSettings.txt:1-66](), [src/tests/decompiler/results/customGameSettings.opy:1-47]()

## Comment Preservation Testing

The framework also tests comment preservation during compilation. These tests ensure that:

1. Comments are properly maintained in the compiled output
2. Comment positioning is preserved relative to code elements
3. Multi-line comments are handled correctly

Sources: [src/tests/results/comments.txt:1-28]()

---

# Page: Test Cases

# Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runTests.mjs](runTests.mjs)
- [src/tests/decompiler/customGameSettings.txt](src/tests/decompiler/customGameSettings.txt)
- [src/tests/decompiler/results/customGameSettings.opy](src/tests/decompiler/results/customGameSettings.opy)
- [src/tests/operators.opy](src/tests/operators.opy)
- [src/tests/results/comments.txt](src/tests/results/comments.txt)
- [src/tests/results/gotos.txt](src/tests/results/gotos.txt)
- [src/tests/results/loops.txt](src/tests/results/loops.txt)
- [src/tests/results/old_ze.txt](src/tests/results/old_ze.txt)
- [src/tests/results/operators.txt](src/tests/results/operators.txt)

</details>



This page documents the testing framework for OverPy, explaining how to create, run, and maintain test cases for both the compiler and decompiler components of the system. For information about debugging techniques, see [Debugging](#10.1).

## Overview

The OverPy testing framework provides a systematic way to verify that both the compiler (OverPy to Workshop code) and decompiler (Workshop to OverPy) components function correctly. The testing system compares actual outputs against expected results, identifying any discrepancies that might indicate bugs or regressions.

Sources: [runTests.mjs:1-16]()

## Test Organization

The testing framework is organized into the following directory structure:

```mermaid
flowchart TD
    TestRoot["src/tests/"] --> CompileTests["Compilation Tests (.opy files)"]
    TestRoot --> CompileResults["Expected Compilation Results (.txt files)"]
    TestRoot --> DecompilerTests["Decompiler Tests (.txt files)"]
    TestRoot --> DecompileResults["Expected Decompilation Results (.opy files)"]
    
    CompileTests --> |"compile()"| ActualCompileOutput["Actual Compilation Output"]
    DecompilerTests --> |"decompileAllRules()"| ActualDecompileOutput["Actual Decompilation Output"]
    
    ActualCompileOutput --> |"compare"| CompileResults
    ActualDecompileOutput --> |"compare"| DecompileResults
```

Sources: [runTests.mjs:61-64](), [runTests.mjs:155-158]()

## Running Tests

The testing framework is executed through the `runTests.mjs` script, which performs both compilation and decompilation tests.

```mermaid
flowchart TB
    Start["Start Testing"] --> CompileTests["Run Compilation Tests"]
    CompileTests --> ProcessFiles["Process each .opy file"]
    ProcessFiles --> CompileFile["Compile file using compile()"]
    CompileFile --> CompareResults["Compare with expected output"]
    CompareResults --> Decision{"Differences?"}
    Decision -->|"Yes"| DisplayDiff["Display differences"]
    DisplayDiff --> Continue{"Continue?"}
    Continue -->|"Yes"| UpdateExpected["Update expected output"]
    Continue -->|"No"| ExitError["Exit with error"]
    Decision -->|"No"| NextTest["Next test"]
    UpdateExpected --> NextTest
    
    NextTest --> AllCompileTests{"All compile tests done?"}
    AllCompileTests -->|"No"| ProcessFiles
    AllCompileTests -->|"Yes"| DecompileTests["Run Decompilation Tests"]
    
    DecompileTests --> ProcessDecompileFiles["Process each .txt file"]
    ProcessDecompileFiles --> DecompileFile["Decompile file using decompileAllRules()"]
    DecompileFile --> CompareDecompileResults["Compare with expected output"]
    CompareDecompileResults --> DecompileDecision{"Differences?"}
    DecompileDecision -->|"Yes"| DisplayDecompileDiff["Display differences"]
    DisplayDecompileDiff --> ContinueDecompile{"Continue?"}
    ContinueDecompile -->|"Yes"| UpdateDecompileExpected["Update expected output"]
    ContinueDecompile -->|"No"| ExitDecompileError["Exit with error"]
    DecompileDecision -->|"No"| NextDecompileTest["Next test"]
    UpdateDecompileExpected --> NextDecompileTest
    
    NextDecompileTest --> AllDecompileTests{"All decompile tests done?"}
    AllDecompileTests -->|"No"| ProcessDecompileFiles
    AllDecompileTests -->|"Yes"| Success["All tests passed"]
```

To run all tests, execute the following command:

```
node runTests.mjs
```

The script will process all `.opy` files in the `src/tests/` directory for compilation tests and all `.txt` files in the `src/tests/decompiler/` directory for decompilation tests.

Sources: [runTests.mjs:66-153](), [runTests.mjs:158-201]()

## Creating New Tests

### Compilation Tests

1. Create a new `.opy` file in the `src/tests/` directory
2. When running tests for the first time with this new file, the script will generate the expected output in `src/tests/results/`

### Decompilation Tests

1. Create a new `.txt` file with Workshop code in the `src/tests/decompiler/` directory
2. When running tests for the first time with this new file, the script will generate the expected output in `src/tests/decompiler/results/`

Sources: [runTests.mjs:129-133](), [runTests.mjs:177-180]()

## Test Categories

The OverPy test suite includes various categories of tests:

| Category | Description | Example Files |
|----------|-------------|---------------|
| Operators | Tests various operators in OverPy | `operators.opy` |
| Loops | Tests loop constructs | `loops.opy` |
| Control Flow | Tests control flow like goto statements | `gotos.opy` |
| Comments | Tests comment handling | `comments.opy` |
| Custom Game Settings | Tests game settings configuration | `customGameSettings.txt` |
| Complex Mode Logic | Tests complex game mode logic | `old_ze.txt` |

Sources: [src/tests/operators.opy:1-170](), [src/tests/results/loops.txt:1-130](), [src/tests/results/gotos.txt:1-30](), [src/tests/decompiler/customGameSettings.txt:1-66]()

## Test Process Details

When you run the test script, it performs the following steps:

1. **Load Test Files**: The script scans directories for test files.
2. **Process Compilation Tests**: Each `.opy` file is compiled and compared with expected output.
3. **Process Decompilation Tests**: Each Workshop code file is decompiled and compared with expected output.
4. **Comparison and Reporting**: The actual output is compared with expected output using a diff algorithm that highlights differences.
5. **Interactive Resolution**: When differences are found, you can choose to:
   - Update the expected output with the new result (useful when intentional changes are made)
   - Exit with an error (when differences indicate a bug)

Sources: [runTests.mjs:114-152](), [runTests.mjs:183-199]()

## Diff Visualization

The test framework uses a custom implementation of the diff algorithm to display differences between expected and actual outputs. The diff highlights:

- Added lines (lines present in the actual output but not in the expected output)
- Removed lines (lines present in the expected output but not in the actual output)
- Context lines (unchanged lines around differences for context)

```mermaid
flowchart LR
    DiffProcess["Diff Process"] --> CustomDiff["CustomDiff Implementation"]
    CustomDiff --> TokenizeDiff["Tokenize Lines"]
    TokenizeDiff --> CompareDiffs["Compare Line Differences"]
    CompareDiffs --> FilterContext["Filter Context Lines"]
    FilterContext --> DisplayDiff["Display Formatted Diff"]
    
    subgraph "Difference Display"
        DisplayDiff --> ShowRemoved["Show Removed Lines"]
        DisplayDiff --> ShowAdded["Show Added Lines"] 
        DisplayDiff --> ShowUnchanged["Show Unchanged Lines"]
        DisplayDiff --> ShowEllipsis["Show Ellipsis for Skipped Sections"]
    end
```

Sources: [runTests.mjs:18-52](), [runTests.mjs:68-112]()

## Example Test: Operators

The operators test case (`operators.opy`) tests various operators in OverPy, including:

- Comparison operators (`==`, `!=`, `>=`, `<=`, `>`, `<`)
- Arithmetic operators (`+`, `-`, `*`, `/`, `%`, `**`)
- Assignment operators (`=`, `+=`, `-=`, `*=`, `/=`, `%=`, `**=`, `max=`, `min=`)
- Logical operators (`and`, `or`, `not`)
- Container operators (`in`, `not in`)
- Ternary operators (`if...else`)

Each operator is tested with various inputs, including edge cases, to ensure correct behavior.

Sources: [src/tests/operators.opy:3-168](), [src/tests/results/operators.txt:10-336]()

## Example Test: Custom Game Settings

The custom game settings test (`customGameSettings.txt`) tests the decompilation of Overwatch Workshop custom game settings, including:

- Lobby settings
- Game mode settings
- Map settings
- Hero-specific settings

The test ensures that the decompiler correctly reconstructs OverPy code from Workshop custom game settings.

Sources: [src/tests/decompiler/customGameSettings.txt:1-66](), [src/tests/decompiler/results/customGameSettings.opy:1-47]()

## Updating Expected Results

When legitimate changes are made to the compiler or decompiler, the expected outputs need to be updated. The test script provides an interactive prompt to:

1. View differences between actual and expected output
2. Choose to update the expected output (by typing "y")
3. Or reject the changes and exit with an error (by typing "n")

This process ensures that test results remain current while requiring explicit approval for any changes.

Sources: [runTests.mjs:143-151](), [runTests.mjs:191-198]()

## Best Practices for Test Creation

1. **Isolated Tests**: Create tests that focus on specific features or language constructs
2. **Edge Cases**: Include edge cases to test boundary conditions
3. **Comprehensive Coverage**: Aim to cover all language features and operators
4. **Readable Tests**: Write clear, well-commented tests that illustrate the intent
5. **Minimal Examples**: Keep tests as minimal as possible while still testing the functionality

Sources: [src/tests/operators.opy:1-170](), [src/tests/results/loops.txt:1-130]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.html](demo.html)
- [generate-the-other-languages-doc.js](generate-the-other-languages-doc.js)
- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/file.ts](src/utils/file.ts)

</details>



This page covers advanced techniques and optimization strategies for developing complex Overwatch Workshop modes with OverPy. These topics assume a working knowledge of OverPy's basic syntax and functionality. For information about basic usage, see [Quick Start](#1.2). For debugging specific issues, see [Debugging](#10.1).

## Code Organization for Large Projects

As your OverPy projects grow more complex, proper code organization becomes essential for maintainability and collaborative development.

### Main File and Module System

OverPy supports a main file and module system to help organize larger codebases:

```mermaid
flowchart TD
    Main["Main File (entry point)"] --> Module1["Module 1 (.opy file)"]
    Main --> Module2["Module 2 (.opy file)"]
    Module1 --> Submodule1["Submodule 1.1 (.opy file)"]
    Module2 --> Submodule2["Submodule 2.1 (.opy file)"]
```

To declare a file as a module and specify the main file:

```
#!mainFile "path/to/main.opy"
```

This directive must be placed at the very beginning of the module file. The main file will be used as the entry point for compilation.

Sources: [src/compiler/tokenizer.ts:171-174](), [src/compiler/compiler.ts:82-91]()

### Managing Imports

To include other files in your project:

```
#!include "path/to/file.opy"
```

OverPy prevents circular imports automatically:

```mermaid
flowchart LR
    subgraph "Import Flow"
        direction LR
        file1["File A"] -->|"#!include B"| file2["File B"]
        file2 -->|"#!include C"| file3["File C"]
        file3 -.->|"#!include A (prevented)"| file1
    end
    
    check["Import Tracking"]
```

Sources: [src/utils/file.ts:72-89](), [src/compiler/tokenizer.ts:471-481]()

## Optimization Techniques

The Overwatch Workshop has strict element count limits (32,768 elements). Complex modes can easily approach this limit, making optimization crucial.

### Element Count Management

Element usage is tracked during compilation and warnings are provided when approaching limits:

```mermaid
flowchart TD
    source["OverPy Source Code"] --> parser["Parser"]
    parser --> astParser["AST Parser"]
    astParser --> astToWs["AST to Workshop"]
    astToWs --> elementCounter["Element Counter"]
    elementCounter --> output["Workshop Code + Element Count"]
    
    limitTracker["Current Element Count (nbElements)"] <--> astToWs
    extensions["Extension Points"] --> elementCounter
```

Sources: [src/compiler/compiler.ts:364-379](), [src/globalVars.ts:45-47]()

### Size Optimization Directives

OverPy provides several directives to reduce element count:

1. Enable size optimization:
   ```
   #!optimizeForSize
   ```

2. Replace constants with game values that are always a specific value:
   ```
   #!replace0ByCapturePercentage
   #!replace1ByMatchRound
   #!replaceTeam1ByControlScoringTeam
   ```

These replacements reduce element count by reusing values that are already calculated by the game engine.

Sources: [src/compiler/tokenizer.ts:176-188](), [src/data/opy/preprocessing.ts:58-124]() 

### Function and Action Optimizations

OverPy automatically performs several optimizations:

1. **Dead code elimination**: If conditions always evaluate to false, the body is removed
2. **Constant folding**: Mathematical expressions with constant values are computed at compile time
3. **String optimizations**: Combines consecutive strings to reduce element usage

Sources: [src/utils/ast.ts:134-179]()

## Preprocessing Directives and Macros

OverPy's preprocessing system allows advanced code transformations before compilation.

### The Macro System

Two forms of macros are available:

1. **Text-based macros** using `#!define`:
   ```
   #!define NAME replacement_text
   #!define FUNCTION(arg1, arg2) replacement_using_arg1_and_arg2
   ```

2. **AST-based macros** using the `macro` keyword:
   ```
   macro NAME(arg1, arg2=default_value):
       body_of_macro
   ```

AST-based macros are safer as they operate on the abstract syntax tree rather than performing text substitution.

```mermaid
flowchart TD
    preprocess["Preprocessing Phase"] --> define["Text Macros (#!define)"]
    preprocess --> ast["AST Macros (macro keyword)"]
    
    define --> textSubstitution["Text Substitution"]
    ast --> astTransform["AST Transformation"]
    
    textSubstitution --> parser["Parser"]
    astTransform --> parser
    
    parser --> compilation["Compilation Process"]
```

Sources: [src/compiler/tokenizer.ts:160-303](), [src/compiler/parser.ts:123-146](), [src/compiler/parser.ts:377-457]()

### Class-like Patterns Using Macros

OverPy doesn't have built-in classes, but using macros, you can create class-like patterns:

```
macro MyClass(self, arg1=0):
    self.value = arg1
    self.initialized = true

macro .getValue(self):
    return self.value

macro .increment(self, amount=1):
    self.value += amount
```

This pattern allows object-oriented code structure while maintaining Workshop compatibility.

Sources: [src/compiler/parser.ts:385-398](), [src/compiler/astParser.ts:157-170]()

## Localization and Translation System

OverPy provides robust support for creating multilingual Workshop modes.

### Setting Up Translations

To enable translations for multiple languages:

```
#!translations en fr es zh_cn
```

OverPy manages translations through `.po` files with language codes. These files are automatically generated when you compile a mode with translations enabled.

```mermaid
flowchart LR
    source["Source Code with _() Functions"] --> extractor["String Extraction"]
    extractor --> poFiles["PO Files (one per language)"]
    poFiles --> translator["Translation Process"]
    translator --> compiledStrings["Compiled Translation Strings"]
    compiledStrings --> detection["Language Detection System"]
    detection --> runtime["Runtime Language Selection"]
```

Sources: [src/compiler/tokenizer.ts:191-213](), [src/compiler/compiler.ts:123-166](), [src/compiler/compiler.ts:196-226]()

### Using Translated Strings

Translated strings are marked using the `_()` function or the `t` string modifier:

```
_("Hello, world!")  # Function style
t"Hello, world!"    # String modifier style
_("context", "text")  # With context for disambiguation
```

The system supports string interpolation:

```
_("You have {} points").format(score)
t"Player {name} has joined"
```

Sources: [src/data/opy/functions.ts:32-47](), [src/data/opy/preprocessing.ts:125-144]()

## Texture and Color Tags

The Overwatch Workshop has limited text formatting capabilities, but OverPy makes this easier with the tags system.

### Setting Up Tags

Enable formatting tag support:

```
#!setupTags
```

This directive adds a setup rule that obtains the raw characters needed for formatting.

```mermaid
flowchart TD
    setupTags["#!setupTags Directive"] --> setupRule["Setup Rule"]
    setupRule --> dummyBot["Create Dummy Bot"]
    dummyBot --> extractChar["Extract Special Characters"]
    extractChar --> holygrail["__holygrail__ Variable"]
    holygrail --> useInText["Use in Text Formatting"]
```

Sources: [src/compiler/compiler.ts:229-244](), [src/data/opy/preprocessing.ts:49-53]()

### Using Formatting Tags

With tags enabled, you can use color and texture tags directly in strings:

```
print("<fgFF0000FF>Red text</fg>")  # Red text
print("<TXC0000000002DD21>")  # Mouse cursor texture
```

The system also supports using the `Texture` enum for better code readability:

```
print("<TX{}>".format(Texture.MOUSE_CURSOR))
```

Sources: [src/data/opy/preprocessing.ts:49-53]()

## Data Compression Techniques

The Overwatch Workshop has strict array size limits. OverPy provides advanced compression functions to store more data in fewer elements.

### Array Compression

OverPy offers compression functions to convert arrays of numbers or vectors into strings:

```mermaid
flowchart LR
    array["Array of Numbers/Vectors"] --> compress["compress()"]
    compress --> string["Compressed String (fewer elements)"]
    string --> decompress["decompress()"]
    decompress --> originalArray["Original Array"]
```

Different compression functions are available depending on your needs:

1. **Manual compression/decompression**: 
   - `compress(array)` → compressed string
   - `decompressNumbers(string)` or `decompressVectors(string)` → original array

2. **Automatic compression**:
   - `compressed(array)` → compresses then immediately returns the decompressed array

Compression reduces element count dramatically for large arrays, as strings use fewer elements than arrays.

Sources: [src/data/opy/functions.ts:200-236]()

## Advanced Control Flow

OverPy supports several advanced control flow mechanisms beyond standard loops and conditionals.

### Labels and Gotos

For complex control flow, OverPy supports labels and gotos:

```mermaid
flowchart TD
    code1["Code Block 1"] --> label1["LABEL_1:"]
    label1 --> code2["Code Block 2"]
    code2 --> condition{"Condition"}
    condition -->|"True"| goto["goto LABEL_1"]
    goto --> label1
    condition -->|"False"| code3["Code Block 3"]
```

The system keeps track of label access to ensure correct optimizations and error detection:

```
label_name:
    # Code at this label
    
goto label_name  # Jump to label
```

Variable gotos allow dynamic jumping to different labels:

```
goto label_dict[variable_key]  # Jump to a label based on a variable
```

Sources: [src/globalVars.ts:91-101](), [src/utils/ast.ts:134-179]()

## Workshop Extension Points

Overwatch Workshop has extension points that can be used to add functionality beyond the default limits.

### Managing Extension Points

Enable extensions with the directive:

```
#!extension extension_name
```

Available extensions include:

- `playMoreEffects`: Allows playing more visual effects
- `damageModification`: Enables damage modification
- `projectileSpeed`: Allows modifying projectile speeds
- and others

OverPy tracks extension usage and available points during compilation.

```mermaid
flowchart TD
    extension["#!extension Directive"] --> extensionList["Activated Extensions List"]
    extensionList --> compiler["Compiler"]
    compiler --> counter["Extension Point Counter"]
    counter --> report["Compilation Report"]
```

Sources: [src/compiler/tokenizer.ts:179-186](), [src/compiler/compiler.ts:364-379](), [src/data/opy/preprocessing.ts:153-181]()

## JS Script Integration

For complex calculations or unique algorithms, OverPy allows embedding JavaScript code.

### Embedding JS in Macros

JavaScript can be embedded in text macros:

```
#!define calculateFormula(x, y) __script__("myScript.js")
```

Where `myScript.js` contains the JavaScript code that will be executed during macro expansion.

```mermaid
flowchart LR
    jsFile["JavaScript File"] --> macroDefine["#!define Macro"]
    macroDefine --> macroUse["Macro Usage in Code"]
    macroUse --> interpreter["JS Interpreter"]
    interpreter --> result["Calculated Result"]
    result --> insertion["Inserted into OverPy Code"]
```

JS scripts receive the macro arguments as variables and can use built-in functions like `vect()` for vector operations.

Sources: [src/data/opy/preprocessing.ts:26-30](), [src/globalVars.ts:354-372]()

## Performance Considerations

Creating efficient Workshop code requires understanding how OverPy's optimizations work and when to override them.

### Element Count Tracking

OverPy keeps a running tally of element usage:

```
//Elements: 2759
```

This count appears at the beginning of the compiled code. If you're approaching the limit (32,768), consider:

1. Using more `compress()` for large data arrays
2. Enabling size optimizations
3. Reducing redundant rules or actions
4. Utilizing more macros to reduce repeated code

Sources: [src/compiler/compiler.ts:364-379](), [src/globalVars.ts:168-172]()

### Workshop Optimization

The Overwatch Workshop has its own optimization behaviors that can sometimes be counterintuitive. OverPy's optimizations are designed with these in mind, but you can disable them if needed:

```
#!disableOptimizations
```

Use this directive only for debugging purposes, as it will significantly increase element count.

Sources: [src/compiler/tokenizer.ts:175-178](), [src/data/opy/preprocessing.ts:52-54]()

## Conclusion

OverPy's advanced features allow for creating complex, optimized Workshop modes that would be difficult to create manually. By leveraging the right combination of macros, optimizations, and specialized functions, you can overcome the Workshop's limitations and create sophisticated gameplay experiences.

For specific debugging techniques, see [Debugging](#10.1), and for detailed information about Custom Game Settings, see [Custom Game Settings](#10.2).

---

# Page: Debugging

# Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/autocomplete.ts](src/autocomplete.ts)
- [src/compiler/functions/__modifyVar__.ts](src/compiler/functions/__modifyVar__.ts)
- [src/compiler/functions/arrayToString.ts](src/compiler/functions/arrayToString.ts)
- [src/compiler/functions/debug.ts](src/compiler/functions/debug.ts)
- [src/data/maps.ts](src/data/maps.ts)
- [src/data/opy/keywords.ts](src/data/opy/keywords.ts)
- [src/data/opy/textures.ts](src/data/opy/textures.ts)
- [src/extension.ts](src/extension.ts)
- [src/tests/astMacros.opy](src/tests/astMacros.opy)
- [src/utils/compilation.ts](src/utils/compilation.ts)
- [src/utils/strings.ts](src/utils/strings.ts)
- [src/utils/tokens.ts](src/utils/tokens.ts)
- [src/utils/varNames.ts](src/utils/varNames.ts)

</details>



This page covers techniques and tools for debugging OverPy code during development. Effective debugging is essential to building reliable Workshop gamemodes, especially since Overwatch doesn't provide traditional debugging tools such as breakpoints or stack traces.

## Overview of Debugging in OverPy

OverPy provides several methods to help identify and fix issues in your code. These range from compile-time warnings to runtime value inspection.

```mermaid
flowchart TD
    subgraph "Compile-Time Debugging"
        VSC["VS Code Extension"]
        Comp["Compiler Warnings"]
        Synth["Syntax Highlighting"]
        Auto["Autocompletion"]
    end

    subgraph "Runtime Debugging"
        Debug["debug() Function"]
        Print["print() Function"]
        HUD["HUD Text"]
        ArrayStr["arrayToString() Function"]
    end

    subgraph "Analysis"
        Dev["Developer"]
        Fix["Fix Issues"]
    end

    VSC --> Comp
    VSC --> Synth
    VSC --> Auto
    
    Comp --> Dev
    Debug --> HUD
    Print --> HUD
    ArrayStr --> Debug
    
    HUD --> Dev
    Dev --> Fix
```

Sources: [src/compiler/functions/debug.ts:1-64](), [src/extension.ts:1-303](), [src/autocomplete.ts:1-574]()

## Using the `debug()` Function

The `debug()` function is the primary tool for inspecting values at runtime. It displays both the expression and its value in a HUD text element, making it easy to track variables and expressions during gameplay.

### Basic Usage

```
debug(eventPlayer.getPosition())
```

This will display something like:
```
eventPlayer.getPosition()
= Vector(10.5, 0, 15.2)
```

### Automatic Array Conversion

When debugging arrays, the `debug()` function automatically uses `arrayToString()` to provide a readable representation:

```
debug(getAllPlayers())
```

Displays:
```
getAllPlayers()
= [Player(Zezombye), Player(CactusPuppy), Player(Player 3)]
```

### Implementation Details

The `debug()` function creates a HUD text element visible to all players. It formats the output to show both the expression being evaluated and its actual value, with special formatting if tags are enabled.

```mermaid
flowchart LR
    Input["Expression to Debug"] --> Debug["debug()"]
    Debug --> Format["Format Expression"]
    Debug --> Eval["Evaluate Expression"]
    Debug --> ArrayCheck["Check if Array"]
    
    ArrayCheck -->|"Yes"| Convert["Convert using arrayToString()"]
    ArrayCheck -->|"No"| Skip["Skip Conversion"]
    
    Convert --> Create["Create HUD Text"]
    Skip --> Create
    Format --> Create
    Eval --> Create
    
    Create --> Display["Display to Player"]
```

Sources: [src/compiler/functions/debug.ts:1-64](), [src/compiler/functions/arrayToString.ts:1-84]()

## Debugging Arrays

Arrays often require special handling for debugging because of their complex structure. OverPy provides the `arrayToString()` function to make array inspection easier.

### Using `arrayToString()`

```
arrayToString(getAllPlayers(), 6)
```

The second parameter (6 in this example) specifies the maximum number of array elements to display. This helps prevent excessive text when debugging large arrays.

### Automatic Formatting

The `arrayToString()` function:
- Displays arrays in `[elem1, elem2, ...]` format
- Shows the number of additional elements if truncated (`[elem1, elem2, ...+3]`)
- Handles nested arrays
- Formats different types appropriately

Sources: [src/compiler/functions/arrayToString.ts:1-84]()

## VS Code Extension Debugging Features

The OverPy VS Code extension provides several features that help prevent and identify errors during development.

### Compilation Error Messages

When errors occur during compilation, the extension displays detailed error messages to help identify and fix issues.

### Warning System

Warnings are shown when potential issues are detected, even if they don't prevent compilation. These warnings should not be ignored as they often indicate bugs in your gamemode.

```
Warning: Variable 'playerPosition' is used but never modified
```

### Suppressing Warnings

If you're certain a warning can be ignored, you can suppress it in two ways:

1. For a specific rule:
```
rule "Check player position":
    @SuppressWarnings w_player_closest_to_reticle
    eventPlayer.B = eventPlayer.getPlayerClosestToReticle(Team.ALL)
```

2. Globally:
```
#!suppressWarnings w_type_check w_unsuitable_event
```

### Element Count

The VS Code extension shows the total element count upon compilation, helping you stay within Overwatch's Workshop element limits.

Sources: [src/extension.ts:93-139](), [README.md:72-73]()

## Common Debugging Patterns

### Step-by-Step Debugging

Since traditional step-by-step debugging is not available, you can implement it manually:

```
rule "Debug progression":
    A = 1
    debug(A)
    wait(1)
    A = 2
    debug(A)
    wait(1)
    A = 3
    debug(A)
```

### Toggle Debugging

Create a variable to enable/disable debugging:

```
globalvar debugMode = true

rule "Some functionality":
    eventPlayer.teleport(eventPlayer.getEyePosition() + eventPlayer.getFacingDirection()*5)
    if debugMode:
        debug(eventPlayer.getPosition())
```

### Logging Rule Execution

Track which rules are being triggered:

```
rule "Player has spawned":
    @Event eachPlayer
    @Condition eventPlayer.hasSpawned()
    print("Rule 'Player has spawned' triggered for {}.".format(eventPlayer))
```

## String and Variable Inspection

When debugging strings and variables, be aware of these OverPy features:

### String Entities and Escape Sequences

OverPy supports various escape sequences that can be useful for debugging:
- `\n` for newlines
- `\z` for zero-width spaces
- `\u` for unicode characters
- `\&` for string entities

### Variable Name Disambiguation

If you have variables with names similar to keywords, OverPy automatically adds underscores:

```
playervar while_ # Because "while" is a keyword
```

Sources: [src/utils/strings.ts:65-172](), [src/utils/varNames.ts:71-79]()

## Troubleshooting Common Issues

### Unexpected Rule Behavior

If rules are not triggering when expected:
1. Check all conditions and their logic
2. Use `debug(ruleCondition)` within the rule to see the condition's value
3. Verify that events are being captured correctly

### Value Type Mismatches

OverPy has implicit type conversion which can sometimes cause unexpected behavior:
1. Use `debug(typeof(myVar))` to check variable types
2. Explicitly convert values when needed
3. Watch for warnings about unsuitable types

### Performance Issues

If your gamemode is laggy:
1. Reduce the number of active rules and conditions
2. Minimize the use of expensive operations in loops
3. Use the element count shown after compilation to identify areas to optimize

## Workshop Limitations Affecting Debugging

There are several Workshop limitations that affect debugging capabilities:

| Limitation | Impact | Workaround |
|------------|--------|------------|
| No access to call stack | Cannot determine which rule called a subroutine | Pass a source identifier to subroutines |
| No breakpoints | Cannot pause execution to inspect state | Use `debug()` at strategic points |
| Limited HUD space | Too many debug messages become unreadable | Toggle debug messages, use categories |
| Element count limits | Extensive debugging can exceed limits | Enable/disable debug code selectively |
| No persistent logs | Debug information disappears | Take screenshots or use external recording |

## Best Practices

1. **Test incrementally**: Add functionality in small chunks and test thoroughly before moving on
2. **Isolate issues**: When bugs occur, try to create a minimal example that reproduces the problem
3. **Use descriptive variable names**: Makes debug output more readable
4. **Add comments for debug code**: Mark temporary debugging code clearly
5. **Create a debug mode**: Toggle that can enable/disable all debug functionality at once
6. **Limit debug output**: Too much information becomes overwhelming

Sources: [src/compiler/functions/debug.ts:1-64](), [src/utils/strings.ts:1-212](), [src/extension.ts:1-303]()

---

# Page: Custom Game Settings

# Custom Game Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [out/overpy_standalone.js](out/overpy_standalone.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/compiler/astParser.ts](src/compiler/astParser.ts)
- [src/compiler/astToWorkshop.ts](src/compiler/astToWorkshop.ts)
- [src/compiler/compiler.ts](src/compiler/compiler.ts)
- [src/compiler/parser.ts](src/compiler/parser.ts)
- [src/compiler/tokenizer.ts](src/compiler/tokenizer.ts)
- [src/data/constants.ts](src/data/constants.ts)
- [src/data/customGameSettings.ts](src/data/customGameSettings.ts)
- [src/data/heroes.ts](src/data/heroes.ts)
- [src/data/opy/functions.ts](src/data/opy/functions.ts)
- [src/data/opy/preprocessing.ts](src/data/opy/preprocessing.ts)
- [src/data/values.ts](src/data/values.ts)
- [src/globalVars.ts](src/globalVars.ts)
- [src/types.d.ts](src/types.d.ts)
- [src/utils/ast.ts](src/utils/ast.ts)
- [src/utils/file.ts](src/utils/file.ts)
- [src/utils/logging.ts](src/utils/logging.ts)

</details>



Custom Game Settings in OverPy provide a way to configure various aspects of an Overwatch custom game directly in your code. This page explains how to define, structure, and use custom game settings in your OverPy projects.

For information about Workshop Settings (which are different from Custom Game Settings), see [Workshop Settings](#6.4).

## Overview

Custom Game Settings define the rules and parameters of your Overwatch custom game mode, such as game modes, hero restrictions, team settings, and other gameplay options. These settings are compiled alongside your game logic into the final Workshop code.

```mermaid
flowchart TD
    subgraph "Custom Game Settings Flow"
        OPYCode["OverPy Code"]
        Settings["settings directive"]
        JSONFile["External JSON file"]
        SettingsCompiler["compileCustomGameSettings()"]
        Workshop["Workshop Code"]
        
        OPYCode -->|Contains| Settings
        Settings -->|References| JSONFile
        Settings -->|Or contains inline| SettingsObject["Settings Object"]
        JSONFile --> SettingsCompiler
        SettingsObject --> SettingsCompiler
        SettingsCompiler --> Workshop
    end
```

Sources: [src/compiler/parser.ts:147-182](), [src/compiler/compiler.ts:244-262]()

## Defining Custom Game Settings

There are two ways to define custom game settings in your OverPy code:

1. **Using an external JSON file**:
   ```
   settings "path/to/settings.json"
   ```

2. **Inline in your code**:
   ```
   settings {
     "gamemodes": { ... },
     "heroes": { ... }
   }
   ```

The parser processes these settings during compilation and transforms them into the appropriate Workshop format.

```mermaid
flowchart TD
    subgraph "Settings Definition Process"
        parseLines["parseLines()"]
        settingsDirective["settings directive detection"]
        JSONPath["JSON file path"]
        InlineJSON["Inline JSON"]
        Parse["JSON.parse()"]
        Compile["compileCustomGameSettings()"]
        Result["compiledCustomGameSettings"]
        
        parseLines --> settingsDirective
        settingsDirective -->|External file| JSONPath
        settingsDirective -->|Inline definition| InlineJSON
        JSONPath --> Parse
        InlineJSON --> Parse
        Parse --> Compile
        Compile --> Result
    end
```

Sources: [src/compiler/parser.ts:147-182](), [src/compiler/compiler.ts:292-363]()

## Settings Schema

The custom game settings follow a specific schema defined in the OverPy codebase. This schema matches the options available in the Overwatch Workshop and includes:

- Game modes (Assault, Control, Escort, etc.)
- Hero settings and restrictions
- Team settings
- Map rotation
- Extensions
- Gameplay modifications

The schema is hierarchical, with top-level categories containing nested settings and options.

### Structure Overview

```mermaid
classDiagram
    class CustomGameSettings {
        extensions
        gamemodes
        heroes
        lobby
        maps
        workshop
    }

    class Extensions {
        beamEffects
        beamSounds
        buffAndDebuffSounds
        buffStatusEffects
        debuffStatusEffects
        energyExplosionEffects
        explosionSounds
        kineticExplosionEffects
        playMoreEffects
        projectiles
        spawnMoreDummyBots
    }

    class Gamemodes {
        general
        assault
        control
        escort
        hybrid
        push
        capture
        deathmatch
        elimination
        ctf
        teamDeathmatch
    }

    class Heroes {
        general
        ana
        ashe
        baptiste
        ...other heroes...
    }

    CustomGameSettings --> Extensions
    CustomGameSettings --> Gamemodes
    CustomGameSettings --> Heroes
```

Sources: [src/data/customGameSettings.ts:24-267]()

## Usage Examples

### Basic Settings Configuration

A typical custom game settings configuration might look like this:

```
settings {
  "gamemodes": {
    "general": {
      "enableHeroSwitching": "off",
      "heroLimit": "1",
      "respawnTime%": 50
    }
  },
  "heroes": {
    "general": {
      "enabled": "off"
    },
    "ana": {
      "enabled": "on"
    },
    "reinhardt": {
      "enabled": "on"
    }
  },
  "maps": {
    "enabledMaps": [
      "dorado",
      "eichenwalde",
      "hanamura"
    ]
  }
}
```

This configuration:
- Disables hero switching
- Sets a hero limit of 1 per team
- Reduces respawn time by 50%
- Disables all heroes by default, then specifically enables Ana and Reinhardt
- Limits map selection to Dorado, Eichenwalde, and Hanamura

### Using Extensions

Extensions allow you to use additional Workshop features that consume extension points:

```
settings {
  "extensions": {
    "beamEffects": true,
    "spawnMoreDummyBots": true
  }
}
```

You can also activate extensions using the `#!extension` directive:

```
#!extension beamEffects
#!extension spawnMoreDummyBots
```

The compiler tracks the consumed extension points and will warn if you exceed the available limit.

Sources: [src/compiler/tokenizer.ts:179-186](), [src/compiler/compiler.ts:323-333]()

## Compilation Process

When compiling your OverPy code with custom game settings, the following happens:

1. The parser detects the `settings` directive and extracts the settings object
2. The settings object is passed to `compileCustomGameSettings()`
3. The function transforms the settings into Workshop format
4. The compiled settings are stored in the `compiledCustomGameSettings` variable
5. During final compilation, these settings are prepended to the output Workshop code

```mermaid
sequenceDiagram
    participant Parser as "Parser"
    participant Compiler as "compileCustomGameSettings()"
    participant Global as "Global Variables"
    participant Output as "Final Output"
    
    Note over Parser: Detects settings directive
    Parser->>Compiler: Pass settings object
    Compiler->>Global: Store in compiledCustomGameSettings
    Note over Compiler: Transform to Workshop format
    
    Note over Output: Assembly phase
    Global->>Output: Prepend settings to compiled rules
```

Sources: [src/compiler/compiler.ts:292-318](), [src/compiler/parser.ts:147-182]()

## Best Practices

### Organization

For complex game modes, it's recommended to keep settings in a separate JSON file for better organization and maintainability:

```
settings "settings.opy.json"
```

The `.opy.json` extension enables schema validation in VS Code using the customGameSettingsSchema.json.

### Extension Points Management

Each extension consumes a certain number of points from a limited pool. Be mindful of the extensions you enable:

| Extension | Points |
|-----------|--------|
| beamEffects | 2 |
| beamSounds | 1 |
| buffAndDebuffSounds | 2 |
| buffStatusEffects | 2 |
| debuffStatusEffects | 2 |
| energyExplosionEffects | 4 |
| explosionSounds | 2 |
| kineticExplosionEffects | 4 |
| playMoreEffects | 1 |
| projectiles | 4 |
| spawnMoreDummyBots | 2 |

The compiler will warn you if your extensions exceed the available points.

Sources: [src/data/customGameSettings.ts:28-249]()

### Optimization

Some settings can impact performance. Consider the following optimization tips:

- Only enable the heroes that your game mode actually uses
- Limit the map pool to maps that are appropriate for your game mode
- Disable unnecessary game features to reduce processing load
- Be mindful of extension points consumption

## Schema Reference

The complete schema is defined in `customGameSettingsSchema.json` and includes all possible configuration options for Overwatch custom games. This schema is used for validation in VS Code when editing `.opy.json` files.

The schema is structured hierarchically, with top-level categories like:

- `extensions`: Additional Workshop features that consume extension points
- `gamemodes`: Settings specific to different game modes (Assault, Control, etc.)
- `heroes`: Hero-specific settings and restrictions
- `lobby`: Lobby settings like team balancing and queue restrictions
- `maps`: Map rotation and settings
- `workshop`: Workshop-specific settings

Each category contains its own set of configurable options with specific data types and allowed values.

Sources: [package.json:156-161](), [src/data/customGameSettings.ts:25-566]()

## Integration with Game Code

Custom Game Settings primarily affect the game environment, but they can also interact with your Workshop code in several ways:

1. **Extension Availability**: Some Workshop functions require specific extensions to be enabled
2. **Hero Availability**: Your code should account for heroes that may be disabled in settings
3. **Game Mode Logic**: Different game modes may require different code logic

When using features that require extensions, ensure that you've enabled the necessary extensions in your settings or with the `#!extension` directive.

```mermaid
flowchart TD
    subgraph "Game Code and Settings Integration"
        Settings["Custom Game Settings"]
        Extensions["Extension Settings"]
        Heroes["Hero Settings"]
        GameLogic["Game Logic Code"]
        
        Settings -->|Enables/Limits| Extensions
        Settings -->|Restricts| Heroes
        Extensions -->|Makes Available| Beams["Beam Functions"]
        Extensions -->|Makes Available| Projectiles["Projectile Functions"]
        Heroes -->|Influences| GameLogic
        GameLogic -->|Uses| Beams
        GameLogic -->|Uses| Projectiles
    end
```

Sources: [src/compiler/compiler.ts:323-333](), [src/data/customGameSettings.ts:30-249]()