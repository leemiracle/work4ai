<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 3 Pattern Language · fetched 2026-11-16 -->

# Pattern Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/builtin/include/content/views/view_pattern_data.hpp](plugins/builtin/include/content/views/view_pattern_data.hpp)
- [plugins/builtin/include/content/views/view_pattern_editor.hpp](plugins/builtin/include/content/views/view_pattern_editor.hpp)
- [plugins/builtin/source/content/views/view_pattern_data.cpp](plugins/builtin/source/content/views/view_pattern_data.cpp)
- [plugins/builtin/source/content/views/view_pattern_editor.cpp](plugins/builtin/source/content/views/view_pattern_editor.cpp)
- [plugins/ui/include/ui/pattern_drawer.hpp](plugins/ui/include/ui/pattern_drawer.hpp)
- [plugins/ui/source/ui/pattern_drawer.cpp](plugins/ui/source/ui/pattern_drawer.cpp)

</details>



## Purpose and Scope

The Pattern Language is ImHex's most distinctive feature, providing a domain-specific language for defining binary data structures and parsing file formats. This system allows users to declaratively describe data layouts using a C-like syntax, which the runtime then evaluates against provider data to produce structured, navigable pattern objects.

As a parent page, this document provides a high-level overview of the Pattern Language system architecture and its main components. For detailed technical information, refer to the following child pages:
- **Pattern Editor View** ([Pattern Editor View](#3.1)) — Documents code editing, syntax highlighting, console output, debugging controls, and evaluation workflows (`ViewPatternEditor`) [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157]().
- **Pattern Language Runtime** ([Pattern Language Runtime](#3.2)) — Details the underlying compilation, parsing, evaluation engine (`pl::PatternLanguage`), and built-in functions/types [plugins/builtin/include/content/views/view_pattern_editor.hpp:98]().
- **Pattern Data View & Drawer** ([Pattern Data View & Drawer](#3.3)) — Explains pattern tree rendering, in-place editing, sections, and virtual files (`ViewPatternData`, `ui::PatternDrawer`) [plugins/builtin/include/content/views/view_pattern_data.hpp:16-39](), [plugins/ui/include/ui/pattern_drawer.hpp:20-150]().
- **Pattern Visualizers** ([Pattern Visualizers](#3.4)) — Covers builtin and plugin-based visualizers (3D models, images, digital signals, tables, timestamps) (`ui::VisualizerDrawer`) [plugins/builtin/include/content/views/view_pattern_editor.hpp:138]().

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157](), [plugins/builtin/include/content/views/view_pattern_data.hpp:16-39](), [plugins/ui/include/ui/pattern_drawer.hpp:20-150]()

## System Architecture

The Pattern Language ecosystem integrates UI views, core runtime parsers, visitor pattern renderers, and provider data layers. 

### Subsystem Mapping

```mermaid
graph TB
    subgraph "UserInterfaceLayer"
        ViewPatternEditor["ViewPatternEditor"]
        ViewPatternData["ViewPatternData"]
        PatternDrawer["ui::PatternDrawer"]
    end
    
    subgraph "RuntimeAndParsingLayer"
        PatternLanguage["pl::PatternLanguage"]
        PatternVisitor["pl::PatternVisitor"]
    end
    
    subgraph "PatternObjectModel"
        Pattern["pl::ptrn::Pattern"]
    end
    
    subgraph "DataProviderLayer"
        Provider["prv::Provider"]
    end
    
    ViewPatternEditor -->|"m_editorRuntime"| PatternLanguage
    PatternLanguage -->|"reads/writes"| Provider
    ViewPatternData -->|"m_patternDrawer"| PatternDrawer
    PatternDrawer -->|"implements"| PatternVisitor
    PatternVisitor -.->|"traverses"| Pattern
```

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98](), [plugins/builtin/include/content/views/view_pattern_data.hpp:34](), [plugins/ui/include/ui/pattern_drawer.hpp:20-20]()

### Execution Pipeline

The workflow proceeds from source code management to AST generation, runtime evaluation, and UI presentation:

```mermaid
graph LR
    subgraph "SourceManagement"
        PatternSourceCode["PatternSourceCode"]
    end
    
    subgraph "CompilationAndEvaluation"
        Lexer["pl::core::Lexer"]
        Parser["pl::core::Parser"]
        Evaluator["pl::core::Evaluator"]
    end
    
    subgraph "Presentation"
        PatternTree["std::vector<std::shared_ptr<Pattern>>"]
        Visitor["ui::PatternDrawer::visit()"]
    end
    
    PatternSourceCode --> Lexer
    Lexer --> Parser
    Parser --> Evaluator
    Evaluator --> PatternTree
    PatternTree --> Visitor
```

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:22-41](), [plugins/ui/include/ui/pattern_drawer.hpp:31-74]()

## Summary of Sub-Topics

### 3.1 Pattern Editor View
Managed by `ViewPatternEditor`, this view provides the text editing environment (`ui::TextEditor`), console output (`m_console`), debug controls, breakpoints, and automatic or manual trigger mechanisms (`m_triggerEvaluation`) [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157](). For details, see the child page [Pattern Editor View](#3.1).

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:44-157]()

### 3.2 Pattern Language Runtime
Powered by `pl::PatternLanguage` (`m_editorRuntime`), the runtime engine compiles pattern source code into Abstract Syntax Trees (AST) via `pl::core::Parser` and executes them against active `prv::Provider` instances [plugins/builtin/include/content/views/view_pattern_editor.hpp:98](). For details, see the child page [Pattern Language Runtime](#3.2).

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:98]()

### 3.3 Pattern Data View & Drawer
Handled by `ViewPatternData` and `ui::PatternDrawer`, this subsystem uses the visitor pattern (`pl::PatternVisitor`) to render hierarchical pattern trees, handle sections, support in-place pattern editing, and manage virtual files (`VirtualFile`) [plugins/builtin/source/content/views/view_pattern_data.cpp:44-96](), [plugins/ui/include/ui/pattern_drawer.hpp:20-74](). For details, see the child page [Pattern Data View & Drawer](#3.3).

Sources: [plugins/builtin/source/content/views/view_pattern_data.cpp:44-96](), [plugins/ui/include/ui/pattern_drawer.hpp:20-74]()

### 3.4 Pattern Visualizers
Integrated via `ui::VisualizerDrawer`, visualizers allow structured patterns or raw binary segments to be rendered in specialized custom interfaces such as 3D models, images, tables, or digital signals [plugins/builtin/include/content/views/view_pattern_editor.hpp:138](). For details, see the child page [Pattern Visualizers](#3.4).

Sources: [plugins/builtin/include/content/views/view_pattern_editor.hpp:138]()

---

