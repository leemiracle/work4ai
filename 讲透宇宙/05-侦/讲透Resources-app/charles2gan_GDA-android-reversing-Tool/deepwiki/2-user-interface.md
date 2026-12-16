<!-- source: DeepWiki mcp.deepwiki.com · repo charles2gan/GDA-android-reversing-Tool · page 2 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GDA Color theme/black_black.png](GDA Color theme/black_black.png)
- [GDA Color theme/black_blue.png](GDA Color theme/black_blue.png)
- [GDA Color theme/black_green.png](GDA Color theme/black_green.png)
- [GDA Color theme/classic.png](GDA Color theme/classic.png)
- [GDA Color theme/white_black.png](GDA Color theme/white_black.png)
- [GDA Color theme/white_black1.png](GDA Color theme/white_black1.png)
- [GDA Color theme/white_red.png](GDA Color theme/white_red.png)
- [GDA_PIC/17_malscan_enter.png](GDA_PIC/17_malscan_enter.png)
- [GDA_PIC/18_f5.png](GDA_PIC/18_f5.png)
- [GDA_PIC/19_refstring.png](GDA_PIC/19_refstring.png)
- [GDA_PIC/1_main_window.png](GDA_PIC/1_main_window.png)
- [GDA_PIC/20_api.png](GDA_PIC/20_api.png)
- [GDA_PIC/21_entrypoint.png](GDA_PIC/21_entrypoint.png)
- [GDA_PIC/22_dbclick.png](GDA_PIC/22_dbclick.png)

</details>



This page provides an overview of GDA's user interface components, including the main window layout, theming system, and visualization tools. The interface is designed to facilitate Android application analysis and reverse engineering through an intuitive and customizable environment.

For details about specific visualization features, see the respective sub-pages: [Path Solving Visualization](#2.3.1), [Search Visualization](#2.3.2), [XML Visualization](#2.3.3), and [LiteSmali Graph Visualization](#2.3.4).

## UI Architecture Overview

GDA's user interface is structured around a modular design that combines core analysis functionality with visualization tools and customizable theming.

```mermaid
graph TD
    subgraph "GDA User Interface"
        MainWindow["Main Window"]
        ThemeSystem["Theme System"]
        VisTools["Visualization Tools"]
    end
    
    MainWindow --> MenuBar["Menu Bar"]
    MainWindow --> Toolbar["Main Toolbar"]
    MainWindow --> CodePanel["Code Panel"]
    MainWindow --> FileNav["File Navigation"]
    MainWindow --> ResultPanel["Results Panel"]
    MainWindow --> StatusBar["Status Bar"]
    
    ThemeSystem --> DarkThemes["Dark Themes"]
    ThemeSystem --> LightThemes["Light Themes"]
    ThemeSystem --> ClassicTheme["Classic Theme"]
    
    DarkThemes --> BlackBlack["Black/Black"]
    DarkThemes --> BlackBlue["Black/Blue"]
    DarkThemes --> BlackGreen["Black/Green"]
    
    LightThemes --> WhiteRed["White/Red"]
    LightThemes --> WhiteBlack["White/Black"]
    
    VisTools --> SearchVis["Search Visualization"]
    VisTools --> PathVis["Path Solving Visualization"]
    VisTools --> SmaliVis["Smali Visualization"]
    VisTools --> XMLVis["XML Visualization"]
```

Sources: GDA Color theme/white_red.png, GDA Color theme/black_blue.png, GDA Color theme/black_green.png, GDA Color theme/black_black.png, GDA Color theme/white_black.png, GDA Color theme/white_black1.png, GDA Color theme/classic.png

## Main Window Layout

The GDA main window provides a comprehensive environment for analyzing Android applications with specialized panels and tools arranged in a functional layout.

```mermaid
graph TD
    subgraph "Main Window Components"
        direction TB
        MenuBar["Menu Bar (File, Edit, View, Analysis, Plugins)"]
        Toolbar["Toolbar (Common Operations)"]
        WorkArea["Work Area"]
        StatusBar["Status Bar (Messages, Progress)"]
    end
    
    subgraph "Work Area"
        direction LR
        LeftPanel["Left Panel (File Navigation)"]
        CenterPanel["Center Panel (Code View)"]
        RightPanel["Right Panel (Analysis Results)"]
        BottomPanel["Bottom Panel (Search, Output)"]
    end
    
    MenuBar --> Toolbar
    Toolbar --> WorkArea
    WorkArea --> StatusBar
    
    LeftPanel --> FileTree["File Tree"]
    LeftPanel --> ClassList["Class List"]
    
    CenterPanel --> SmaliCode["Smali Code Display"]
    CenterPanel --> Disassembly["Disassembly View"]
    CenterPanel --> GraphView["Graph View"]
    
    RightPanel --> AnalysisInfo["Analysis Information"]
    RightPanel --> CallHierarchy["Call Hierarchy"]
    
    BottomPanel --> SearchPanel["Search Panel"]
    BottomPanel --> LogOutput["Log Output"]
```

Sources: GDA_PIC/22_dbclick.png, GDA_PIC/20_api.png

The main window is divided into several key areas:

- **Menu Bar**: Provides access to all GDA functionality through dropdown menus
- **Toolbar**: Contains buttons for common operations and analysis tools
- **Left Panel**: Displays file navigation, class hierarchy, and resource lists
- **Center Panel**: The primary work area showing code, disassembly, or graph views
- **Right Panel**: Shows analysis results, properties, and method information
- **Bottom Panel**: Contains search functionality and output/log information
- **Status Bar**: Displays current status, messages, and progress information

Double-clicking on elements in the code view (such as classes, methods, or strings) navigates to their definitions or usages, facilitating efficient code exploration.

Sources: GDA_PIC/22_dbclick.png

## Theming System

GDA features a comprehensive theming system that allows users to customize the interface appearance according to their preferences. The system includes several pre-configured themes and supports custom theme importing.

```mermaid
graph TD
    ThemeSystem["Theme System"] --> ThemeConfig["Theme Configuration"]
    ThemeSystem --> ThemeSelection["Theme Selection"]
    
    ThemeConfig --> ConfigFiles["Theme Config Files"]
    ThemeConfig --> ImportOption["Import Custom Theme"]
    
    ThemeSelection --> ThemeMenu["Settings > Theme"]
    ThemeSelection --> ApplyTheme["Apply Selected Theme"]
    
    ConfigFiles --> DarkThemes["Dark Themes"]
    ConfigFiles --> LightThemes["Light Themes"]
    ConfigFiles --> ClassicTheme["Classic Theme"]
    
    DarkThemes --> BlackBlack["Black Background/Black Elements"]
    DarkThemes --> BlackBlue["Black Background/Blue Accents"]
    DarkThemes --> BlackGreen["Black Background/Green Accents"]
    
    LightThemes --> WhiteRed["White Background/Red Accents"]
    LightThemes --> WhiteBlack["White Background/Black Elements"]
    
    ImportOption --> FileMenu["File > Import Color Config"]
    ApplyTheme --> RebootGDA["Reboot GDA to Apply"]
```

Sources: GDA Color theme/white_red.png, GDA Color theme/black_blue.png, GDA Color theme/black_green.png, GDA Color theme/black_black.png, GDA Color theme/white_black.png, GDA Color theme/white_black1.png, GDA Color theme/classic.png

### Available Themes

GDA includes several built-in themes:

| Theme Name | Background | Accent Colors | Description |
|------------|------------|--------------|-------------|
| Black/Black | Black | Black | Minimalist dark theme |
| Black/Blue | Black | Blue | Dark theme with blue highlights |
| Black/Green | Black | Green | Dark theme with green highlights |
| White/Red | White | Red | Light theme with red accents |
| White/Black | White | Black | Standard light theme |
| Classic | Standard | Mixed | Traditional IDE-style theme |

To change themes:
1. Navigate to Settings > Theme
2. Select your preferred theme
3. Restart GDA to apply the changes

To import a custom theme:
1. Navigate to File > Import Color Config
2. Select the theme configuration file
3. Restart GDA to apply the new theme

Sources: GDA Color theme/white_red.png, GDA Color theme/black_blue.png, GDA Color theme/black_green.png, GDA Color theme/black_black.png, GDA Color theme/white_black.png, GDA Color theme/white_black1.png, GDA Color theme/classic.png

## Visualization Tools

GDA provides several specialized visualization tools to facilitate Android application analysis:

```mermaid
graph TD
    VisTools["Visualization Tools"] --> SearchVis["Search Visualization"]
    VisTools --> PathVis["Path Solving Visualization"]
    VisTools --> SmaliVis["Smali Visualization"]
    VisTools --> XMLVis["XML Visualization"]
    
    SearchVis --> ResultsList["Results List View"]
    SearchVis --> ResultsGraph["Results Graph View"]
    
    PathVis --> ControlFlow["Control Flow Graph"]
    PathVis --> DataFlow["Data Flow Graph"]
    PathVis --> AlgorithmVis["Algorithm Visualization"]
    
    SmaliVis --> CodeView["Code View"]
    SmaliVis --> GraphView["Graph View"]
    SmaliVis --> ModTools["Modification Tools"]
    
    ModTools --> StrMod["String Modification"]
    ModTools --> JumpMod["Jump Modification"]
    ModTools --> FlagMod["Flag Modification"]
    
    XMLVis --> TreeView["XML Tree View"]
    XMLVis --> AttributeView["Attribute Editor"]
```

Sources: GDA_PIC/22_dbclick.png, GDA_PIC/20_api.png, GDA_PIC/17_malscan_enter.png

### Search Visualization

The search visualization interface provides graphical representations of search results, making it easier to identify patterns and relationships in the code. Users can search for strings, methods, classes, or specific code patterns and view the results in various formats.

For detailed usage information, see [Search Visualization](#2.3.2).

Sources: GDA_PIC/22_dbclick.png

### Path Solving Visualization

The path solving visualization tool helps analysts understand program flow by displaying execution paths visually. It can reveal how data moves through the application and identify potential security issues.

For detailed usage information, see [Path Solving Visualization](#2.3.1).

Sources: GDA_PIC/22_dbclick.png

### Smali Visualization (LiteSmali)

The LiteSmali graph visualization tool provides a graphical representation of Smali code, making it easier to understand control flow and variable relationships. It includes both code and graph views, along with modification tools for strings, jumps, and flags.

For detailed usage information, see [LiteSmali Graph Visualization](#2.3.4).

Sources: GDA_PIC/22_dbclick.png

### XML Visualization

The XML visualization tool provides a structured view of XML resources in Android applications. It displays the hierarchical structure of XML documents and allows for inspection of attributes and values.

For detailed usage information, see [XML Visualization](#2.3.3).

Sources: GDA_PIC/22_dbclick.png

## Specialized Analysis Interfaces

GDA includes specialized interfaces for specific analysis tasks:

### Malware Scanning Interface

The malware scanning interface allows users to scan Android applications for potential security threats. It provides configuration options, displays scan progress in real-time, and presents findings categorized by severity and type.

Key components:
- Scan configuration panel
- Scan progress indicator
- Results display with threat categorization
- Export functionality for reports

Sources: GDA_PIC/17_malscan_enter.png

### API Analysis Interface

The API analysis interface helps analysts examine API usage within Android applications. It displays API call hierarchy, frequency statistics, and highlights security-sensitive API calls.

Key components:
- API call tree view
- Usage frequency statistics
- Security-sensitive API highlighting
- Framework API categorization

Sources: GDA_PIC/20_api.png

## Navigation and Interaction

GDA's interface supports efficient navigation through various mechanisms:

- **Double-clicking**: Double-click on code elements to navigate to definitions or usages
- **Context menus**: Right-click to access context-specific operations
- **Navigation history**: Forward/back buttons to traverse through navigation history
- **Bookmarks**: Set and jump to bookmarks within the codebase
- **Quick search**: Quickly find elements within the current view

These features allow analysts to efficiently explore complex Android applications and focus on areas of interest.

Sources: GDA_PIC/22_dbclick.png

---

