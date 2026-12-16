<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 6 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.rs](src/main.rs)
- [src/tab_viewer/mod.rs](src/tab_viewer/mod.rs)
- [src/tab_viewer/theme.rs](src/tab_viewer/theme.rs)

</details>



This document covers the graphical user interface architecture of Ouroboros, built using the egui framework. It details the main application structure, tab management system, inter-tab communication mechanisms, and theming infrastructure. For specific information about individual tab implementations, see [Tab System](#6.1), [Assembly View](#6.2), [Decompiler View](#6.3), and [Block Graph View](#6.4).

## Application Architecture

The Ouroboros GUI is structured as a docking-based tabbed interface centered around the `DecompilerApp` struct, which serves as the main application controller and data coordinator.

### Main Application Structure

The `DecompilerApp` struct manages the core application state and coordinates between the memory system and user interface components:

```mermaid
graph TB
    subgraph "DecompilerApp"
        MEMORY["memory: Memory<'s>"]
        CURRENT_FUNC["current_function: Option<Address>"]
        SIGNALS["signals: TabSignals"]
        TREE["tree: DockState<TabKind>"]
        BUTTONS["buttons: [(&'static str, TabKind); 3]"]
    end
    
    subgraph "External Dependencies"
        EFRAME["eframe::App trait"]
        EGUI_DOCK["egui_dock::DockArea"]
        EGUI["egui::Context"]
    end
    
    subgraph "Tab Management"
        TAB_VIEWER["TabViewer"]
        TAB_KIND["TabKind enum"]
    end
    
    MEMORY --> TAB_VIEWER
    CURRENT_FUNC --> TAB_VIEWER
    SIGNALS --> TAB_VIEWER
    TREE --> EGUI_DOCK
    BUTTONS --> TREE
    
    EFRAME --> DecompilerApp
    EGUI_DOCK --> TAB_VIEWER
    EGUI --> DecompilerApp
    
    TAB_VIEWER --> TAB_KIND
```

The application follows the standard egui application pattern by implementing the `eframe::App` trait, with the main UI logic contained in the `update` method.

**Sources:** [src/main.rs:24-30](), [src/main.rs:147-193]()

### Layout Structure

The application uses a three-panel layout with menu bar, status bar, and central docking area:

**Menu System Architecture**
```mermaid
graph LR
    subgraph "TopBottomPanel::top"
        MENU_BAR["MenuBar"]
        FILE_MENU["File Menu"]
        WINDOWS_MENU["Windows Menu"]
    end
    
    subgraph "Central Area"
        DOCK_AREA["DockArea"]
        TAB_VIEWER["TabViewer"]
    end
    
    subgraph "TopBottomPanel::bottom"
        STATUS_BAR["Status Bar"]
    end
    
    MENU_BAR --> FILE_MENU
    MENU_BAR --> WINDOWS_MENU
    WINDOWS_MENU --> DOCK_AREA
    DOCK_AREA --> TAB_VIEWER
```

The Windows menu dynamically manages tab creation and activation through the `buttons` array, which contains predefined tab types with their display names.

**Sources:** [src/main.rs:149-181](), [src/main.rs:118-122](), [src/main.rs:163-175]()

## Tab Management System

The tab management system is built on top of `egui_dock`, providing a flexible docking interface for different views of the decompiler data.

### Tab Infrastructure

```mermaid
graph TB
    subgraph "Tab Management Core"
        DOCK_STATE["DockState<TabKind>"]
        TAB_VIEWER_IMPL["TabViewer<'m>"]
        TAB_KIND_ENUM["TabKind enum"]
    end
    
    subgraph "TabKind Variants"
        ASM_TAB["ASM(BlockView)"]
        DECOMPILER_TAB["Decompiler(Decompiler)"]
        BLOCKGRAPH_TAB["BlockGraph(BlockGraph)"]
    end
    
    subgraph "egui_dock Integration"
        DOCK_AREA["DockArea::new()"]
        TAB_VIEWER_TRAIT["egui_dock::TabViewer trait"]
    end
    
    DOCK_STATE --> DOCK_AREA
    TAB_VIEWER_IMPL --> TAB_VIEWER_TRAIT
    TAB_VIEWER_TRAIT --> DOCK_AREA
    
    TAB_KIND_ENUM --> ASM_TAB
    TAB_KIND_ENUM --> DECOMPILER_TAB
    TAB_KIND_ENUM --> BLOCKGRAPH_TAB
    
    TAB_VIEWER_IMPL --> TAB_KIND_ENUM
```

The `TabViewer` struct implements the `egui_dock::TabViewer` trait, providing the interface between the docking system and individual tab implementations. It carries references to the memory system and current function context, enabling tabs to access decompiler data.

**Sources:** [src/tab_viewer/mod.rs:55-59](), [src/tab_viewer/mod.rs:88-111](), [src/tab_viewer/mod.rs:61-67]()

### Tab Creation and Lifecycle

Tabs are created through two primary mechanisms:
1. **Initial Layout**: Predefined tabs created during application initialization
2. **Dynamic Creation**: New tabs created through the Windows menu

The initial layout creates an ASM tab and splits it with a Decompiler tab to the right:

**Sources:** [src/main.rs:125-127](), [src/main.rs:166-173]()

## Inter-tab Communication

The `TabSignals` system provides a mechanism for tabs to communicate with each other, primarily for coordinating position requests and navigation.

### Signal Architecture

```mermaid
graph TB
    subgraph "TabSignals Structure"
        NEW_SIGNALS["new_signals: Vec<SignalKind>"]
        SIGNALS["signals: Vec<SignalKind>"]
    end
    
    subgraph "SignalKind Variants"
        REQUEST_POS["RequestPos(Address)"]
        OTHER["Other"]
    end
    
    subgraph "Signal Lifecycle"
        NEW_FRAME["new_frame()"]
        REQUEST_POS_FUNC["request_pos(Address)"]
        IS_REQUESTED_POS["is_requested_pos() -> Option<Address>"]
    end
    
    NEW_SIGNALS --> NEW_FRAME
    SIGNALS --> NEW_FRAME
    REQUEST_POS_FUNC --> NEW_SIGNALS
    IS_REQUESTED_POS --> SIGNALS
    
    REQUEST_POS --> SignalKind
    OTHER --> SignalKind
```

The signal system uses a double-buffering approach where new signals are collected in `new_signals` and then swapped to `signals` at the beginning of each frame via `new_frame()`. This ensures signal consistency during a single frame's rendering.

**Sources:** [src/tab_viewer/mod.rs:19-22](), [src/tab_viewer/mod.rs:24-53]()

## Theme System

The `CodeTheme` system provides syntax highlighting capabilities for code display across different tabs.

### Theme Architecture

```mermaid
graph TB
    subgraph "CodeTheme Structure"
        DARK_MODE["dark_mode: bool"]
        FONT_ID["font_id: egui::FontId"]
        FORMATS["formats: EnumMap<TokenType, TokenStyle>"]
    end
    
    subgraph "TokenType Variants"
        COMMENT["Comment"]
        KEYWORD["Keyword"]
        SYMBOL["Symbol"]
        TYPE["Type"]
        STRING_LIT["StringLiteral"]
        NUM_LIT["NumericalLiteral"]
        PUNCT["Punctuation"]
        WHITESPACE["Whitespace"]
    end
    
    subgraph "TokenStyle Properties"
        COLOR["color: Color32"]
        STRONG["strong: bool"]
        UNDERLINED["underlined: bool"]
    end
    
    subgraph "Theme Creation"
        FROM_STYLE["from_style(&egui::Style)"]
        DARK_WITH_FONT["dark_with_font_id()"]
        LIGHT_WITH_FONT["light_with_font_id()"]
        MAKE_RICH["make_rich(TokenType, String) -> RichText"]
    end
    
    FORMATS --> TokenType
    TokenType --> COMMENT
    TokenType --> KEYWORD
    TokenType --> SYMBOL
    TokenType --> TYPE
    TokenType --> STRING_LIT
    TokenType --> NUM_LIT
    TokenType --> PUNCT
    TokenType --> WHITESPACE
    
    FROM_STYLE --> DARK_WITH_FONT
    FROM_STYLE --> LIGHT_WITH_FONT
    MAKE_RICH --> RichText
```

The theme system automatically detects dark/light mode from the egui style and applies appropriate color schemes. Each token type has configurable color, weight, and decoration properties.

**Sources:** [src/tab_viewer/theme.rs:3-13](), [src/tab_viewer/theme.rs:22-27](), [src/tab_viewer/theme.rs:28-40](), [src/tab_viewer/theme.rs:77-87]()

## Application Lifecycle

The application follows the standard egui lifecycle pattern with specific decompiler-related initialization and frame processing.

### Initialization Flow

```mermaid
flowchart TD
    MAIN["main()"] --> CREATE_MEMORY["Memory::new()"]
    CREATE_MEMORY --> LOAD_EXAMPLE["LiteralState::from_machine_code()"]
    LOAD_EXAMPLE --> LIFT_IR["lift(instructions)"]
    LIFT_IR --> CREATE_HIGH_FUNC["HighFunction::from_mem()"]
    CREATE_HIGH_FUNC --> BUILD_AST["build_ast()"]
    BUILD_AST --> POPULATE_VARS["Add variable definitions"]
    POPULATE_VARS --> CREATE_APP["DecompilerApp creation"]
    CREATE_APP --> RUN_NATIVE["eframe::run_native()"]
```

The initialization process demonstrates the tight integration between the memory system, IR analysis, and UI components, with the decompiler analysis being performed before the UI starts.

### Frame Processing

Each frame follows a consistent pattern:
1. **Signal Management**: `signals.new_frame()` swaps signal buffers
2. **TabViewer Creation**: New `TabViewer` instance with current state
3. **DockArea Rendering**: `DockArea::show()` renders the tabbed interface

**Sources:** [src/main.rs:32-140](), [src/main.rs:183-188]()

The UI architecture provides a clean separation between data management (Memory system), analysis (IR system), and presentation (Tab system), enabling flexible views of the same underlying decompiler data while maintaining consistent state management and inter-component communication.

---

