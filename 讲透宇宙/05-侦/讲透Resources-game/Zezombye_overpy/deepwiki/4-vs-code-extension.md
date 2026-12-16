<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 4 VS Code Extension · fetched 2026-11-16 -->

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

