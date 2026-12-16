<!-- source: DeepWiki mcp.deepwiki.com · repo Zezombye/overpy · page 3 Decompiler · fetched 2026-11-16 -->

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

