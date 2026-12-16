<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 5 Web Interface · fetched 2026-11-16 -->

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

