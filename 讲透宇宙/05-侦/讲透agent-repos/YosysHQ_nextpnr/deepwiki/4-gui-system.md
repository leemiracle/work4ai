<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/nextpnr · page 4 GUI System · fetched 2026-11-19 -->

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui/base.qrc](gui/base.qrc)
- [gui/basewindow.cc](gui/basewindow.cc)
- [gui/basewindow.h](gui/basewindow.h)
- [gui/designwidget.cc](gui/designwidget.cc)
- [gui/designwidget.h](gui/designwidget.h)
- [gui/ecp5/mainwindow.cc](gui/ecp5/mainwindow.cc)
- [gui/ecp5/mainwindow.h](gui/ecp5/mainwindow.h)
- [gui/fpgaviewwidget.cc](gui/fpgaviewwidget.cc)
- [gui/fpgaviewwidget.h](gui/fpgaviewwidget.h)
- [gui/generic/mainwindow.cc](gui/generic/mainwindow.cc)
- [gui/generic/mainwindow.h](gui/generic/mainwindow.h)
- [gui/ice40/mainwindow.cc](gui/ice40/mainwindow.cc)
- [gui/ice40/mainwindow.h](gui/ice40/mainwindow.h)
- [gui/quadtree.h](gui/quadtree.h)
- [gui/resources/cross.png](gui/resources/cross.png)
- [gui/resources/save_svg.png](gui/resources/save_svg.png)
- [gui/treemodel.cc](gui/treemodel.cc)
- [gui/treemodel.h](gui/treemodel.h)

</details>



The nextpnr GUI system provides a graphical interface for interacting with FPGA designs, visualizing the physical layout of elements, and manipulating design properties. This document describes the architecture, components, and interaction patterns of the GUI system.

## Overview

The nextpnr GUI is built using Qt and provides an integrated environment for FPGA design, visualization, and analysis. It connects to the core design Context and provides multiple synchronized views into the design.

```mermaid
classDiagram
    class BaseMainWindow {
        -designview: DesignWidget
        -fpgaView: FPGAViewWidget
        -console: PythonTab
        -ctx: Context
        +open_json()
        +save_json()
        +pack()
        +place()
        +route()
    }
    
    class ArchMainWindow {
        +open_constraints()
        +save_bitstream()
    }
    
    class DesignWidget {
        -treeModel[6]: TreeModel
        -propertyEditor: QtTreePropertyBrowser
        +newContext()
        +updateTree()
        +onSelectionChanged()
    }
    
    class FPGAViewWidget {
        -lineShader: LineShader
        -quadTree: PickQuadTree
        +newContext()
        +onSelectedArchItem()
        +pickElement()
    }
    
    class Context {
        +cells
        +nets
        +attrs
        +settings
    }
    
    BaseMainWindow <|-- ArchMainWindow
    BaseMainWindow o-- DesignWidget
    BaseMainWindow o-- FPGAViewWidget
    BaseMainWindow o-- Context
    DesignWidget -- FPGAViewWidget : signals/slots
    FPGAViewWidget -- Context : renders
    DesignWidget -- Context : displays
```

Sources: [gui/basewindow.cc:43-124](), [gui/designwidget.cc:50-248](), [gui/fpgaviewwidget.cc:41-82](), [gui/ice40/mainwindow.cc:37-47]()

## Main Components

### 1. Main Window

The main window serves as the container for all GUI elements and provides the menu structure, toolbars, and status bar. It's implemented in two layers:

- **BaseMainWindow**: Provides common functionality for all architectures
- **Architecture-specific MainWindow**: Extends the base with architecture-specific features (e.g., ice40, ecp5)

The BaseMainWindow sets up the primary UI components:

```mermaid
graph TD
    subgraph "MainWindow Structure"
        MW["BaseMainWindow"] --> Splitter["QSplitter (horizontal)"]
        Splitter --> VSplitter["QSplitter (vertical)"]
        Splitter --> DW["DesignWidget"]
        VSplitter --> CTW["centralTabWidget"]
        VSplitter --> TW["tabWidget"]
        CTW --> FV["FPGAViewWidget (Device tab)"]
        TW --> PT["PythonTab (Console tab)"]
    end
```

Sources: [gui/basewindow.cc:57-89](), [gui/basewindow.cc:142-355](), [gui/ice40/mainwindow.cc:54-76]()

### 2. Design Widget

The Design Widget displays hierarchical tree views of design elements and their properties. It contains:

- Six tree views organized in tabs:
  - **Bels**: Basic logic elements (flip-flops, LUTs, etc.)
  - **Wires**: Connections between elements
  - **Pips**: Programmable interconnect points
  - **Cells**: Logical cells in the design
  - **Nets**: Logical nets connecting cells
  - **Groups**: Groups of related elements
  
- Property editor showing details of selected elements
- Navigation history with forward/backward buttons
- Search functionality

```mermaid
graph TD
    subgraph "DesignWidget Structure"
        DW["DesignWidget"] --> TVs["TabWidget"]
        DW --> PE["PropertyEditor"]
        DW --> SE["SearchEdit"]
        DW --> NB["Navigation Buttons"]
        
        TVs --> BT["Bels Tab"]
        TVs --> WT["Wires Tab"]
        TVs --> PT["Pips Tab"]
        TVs --> CT["Cells Tab"]
        TVs --> NT["Nets Tab"]
        TVs --> GT["Groups Tab"]
        
        BT --> BTM["TreeModel"]
        WT --> WTM["TreeModel"]
        PT --> PTM["TreeModel"]
        CT --> CTM["TreeModel"]
        NT --> NTM["TreeModel"]
        GT --> GTM["TreeModel"]
    end
```

Sources: [gui/designwidget.cc:50-133](), [gui/designwidget.cc:275-365](), [gui/treemodel.h:52-115]()

### 3. FPGA View Widget

The FPGA View Widget provides an OpenGL-based visualization of the FPGA layout. It:

- Renders the physical representation of FPGA elements
- Supports zooming, panning, and element selection
- Highlights selected and hovered elements
- Displays tooltips for hovered elements
- Uses a separate thread for rendering to maintain UI responsiveness

```mermaid
graph TD
    subgraph "FPGAViewWidget Architecture"
        FVW["FPGAViewWidget"] --> LS["LineShader"]
        FVW --> RR["RenderRunner (Thread)"]
        FVW --> RD["RendererData"]
        FVW --> RA["RendererArgs"]
        
        RR --> RL["renderLines()"]
        RL --> QT["QuadTree"]
        
        RD --> BBG["bbGlobal (Bounding Box)"]
        RD --> GSB["gfxByStyle (Render Data)"]
        RD --> QT["QuadTree (for picking)"]
        
        RA --> SD["selectedDecals"]
        RA --> HD["highlightedDecals[8]"]
        RA --> HvD["hoveredDecal"]
    end
```

Sources: [gui/fpgaviewwidget.cc:41-82](), [gui/fpgaviewwidget.cc:254-620](), [gui/fpgaviewwidget.h:224-308]()

### 4. Tree Model

The tree model provides a hierarchical representation of design elements. It supports:

- Lazy loading for efficient handling of large designs
- Search functionality
- Spatial organization of elements by coordinates
- Custom sorting of elements for easier navigation

```mermaid
classDiagram
    class Model {
        -root: Item*
        +loadData()
        +updateElements()
        +search()
    }
    
    class Item {
        -name: QString
        -parent: Item*
        -children: QList<Item*>
        +count()
        +type()
        +id()
    }
    
    class IdStringItem {
        -id_: IdStringList
        -type_: ElementType
    }
    
    class ElementXYRoot {
        -map_: ElementMap
        -managed_lists_: vector<ElementList>
    }
    
    class ElementList {
        -ctx_: Context*
        -map_: ElementMap*
        -managed_: dict<IdStringList, Item*>
        +fetchMore()
    }
    
    Model o-- "1" Item
    Item <|-- IdStringItem
    Item <|-- ElementXYRoot
    Item <|-- ElementList
    ElementXYRoot o-- "*" ElementList
```

Sources: [gui/treemodel.h:52-115](), [gui/treemodel.h:118-133](), [gui/treemodel.h:165-259](), [gui/treemodel.h:266-345]()

## Interaction Patterns

The GUI system is built around several key interaction patterns that coordinate updates between components.

### 1. Element Selection Flow

When a user selects an element in the design tree or clicks on the FPGA view, a series of signals and updates occur:

```mermaid
sequenceDiagram
    participant User
    participant DW as DesignWidget
    participant FVW as FPGAViewWidget
    
    User->>DW: Select element in tree
    DW->>DW: onSelectionChanged()
    DW->>DW: getDecals(type, id)
    DW->>FVW: selected(decals, keep)
    FVW->>FVW: onSelectedArchItem()
    FVW->>FVW: renderLines()
    
    User->>FVW: Click on element
    FVW->>FVW: mousePressEvent()
    FVW->>FVW: pickElement(x, y)
    alt element is BEL
        FVW->>DW: clickedBel(bel, ctrl)
        DW->>DW: onClickedBel(bel, ctrl) 
    else element is Wire
        FVW->>DW: clickedWire(wire, ctrl)
        DW->>DW: onClickedWire(wire, ctrl)
    else element is Pip
        FVW->>DW: clickedPip(pip, ctrl)
        DW->>DW: onClickedPip(pip, ctrl)
    end
    DW->>FVW: selected(decals, keep)
```

Sources: [gui/basewindow.cc:110-118](), [gui/designwidget.cc:579-838](), [gui/fpgaviewwidget.cc:715-752]()

### 2. Rendering and Display

The FPGA view uses a multi-threaded approach to render the FPGA layout efficiently:

```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant RR as RenderRunner Thread
    participant GL as OpenGL

    UI->>UI: User action (select/zoom)
    UI->>RR: pokeRenderer()
    activate RR
    RR->>RR: renderLines()
    RR->>RR: collectDecals()
    RR->>RR: renderArchDecal()
    RR->>RR: populateQuadTree()
    RR->>UI: Update rendererData
    deactivate RR
    
    UI->>UI: paintGL() called by Qt
    UI->>GL: Set matrices
    UI->>GL: Draw grid
    UI->>GL: Draw elements by style
    UI->>GL: Draw highlighted elements
    UI->>GL: Draw selected elements
    UI->>GL: Draw hovered elements
```

Sources: [gui/fpgaviewwidget.cc:297-374](), [gui/fpgaviewwidget.cc:387-621](), [gui/fpgaviewwidget.cc:43-69]()

## Initialization and Data Flow

When a new design is loaded, the data flows through the system as follows:

```mermaid
graph TD
    subgraph "Design Loading"
        LJ["LoadJSON"] --> NC["newContext"]
        NC --> DCM["DesignWidget::newContext"]
        NC --> FCM["FPGAViewWidget::newContext"]
        NC --> PCM["PythonTab::newContext"]
        
        DCM --> LBM["Load BEL Model"]
        DCM --> LWM["Load Wire Model"]
        DCM --> LPM["Load PIP Model"]
        DCM --> LCM["Load Cell Model"]
        DCM --> LNM["Load Net Model"]
        
        FCM --> ZO["zoomOutbound()"]
        
        LBM --> UT["updateTree()"]
        LWM --> UT
        LPM --> UT
        LCM --> UT
        LNM --> UT
    end
```

Sources: [gui/basewindow.cc:364-380](), [gui/designwidget.cc:275-365](), [gui/fpgaviewwidget.cc:82-97]()

## Architecture-Specific Extensions

The GUI system is designed to be extensible for different FPGA architectures. Each architecture has its own MainWindow implementation that extends BaseMainWindow with architecture-specific features:

- **ice40**: Adds support for PCF constraint files and ASC bitstream generation
- **ecp5**: Adds support for LPF constraint files and bitstream configuration
- **generic**: Provides a simplified interface for the generic architecture

This extensibility allows the GUI to present architecture-specific tools and workflows while maintaining a consistent interface.

```mermaid
graph TD
    subgraph "Architecture Extensions"
        BMW["BaseMainWindow"] --> I40MW["ice40::MainWindow"]
        BMW --> E5MW["ecp5::MainWindow"]
        BMW --> GMW["generic::MainWindow"]
        
        I40MW --> PCF["PCF Support"]
        I40MW --> ASC["ASC Bitstream"]
        
        E5MW --> LPF["LPF Support"]
        E5MW --> BSCFG["Bitstream Config"]
    end
```

Sources: [gui/ice40/mainwindow.cc:37-180](), [gui/ecp5/mainwindow.cc:33-164](), [gui/generic/mainwindow.cc:29-52]()

## Implementation Details

### Signal and Slot Connections

The GUI components communicate through Qt's signal and slot mechanism:

```cpp
// Design view to FPGA view
connect(designview, &DesignWidget::selected, fpgaView, &FPGAViewWidget::onSelectedArchItem);
connect(designview, &DesignWidget::highlight, fpgaView, &FPGAViewWidget::onHighlightGroupChanged);
connect(designview, &DesignWidget::hover, fpgaView, &FPGAViewWidget::onHoverItemChanged);

// FPGA view to Design view
connect(fpgaView, &FPGAViewWidget::clickedBel, designview, &DesignWidget::onClickedBel);
connect(fpgaView, &FPGAViewWidget::clickedWire, designview, &DesignWidget::onClickedWire);
connect(fpgaView, &FPGAViewWidget::clickedPip, designview, &DesignWidget::onClickedPip);
```

Sources: [gui/basewindow.cc:110-118]()

### Element Selection and Property Display

When an element is selected, the DesignWidget updates the property editor to show its attributes:

```cpp
void DesignWidget::onSelectionChanged(int num, const QItemSelection &, const QItemSelection &)
{
    // Process selection and get selected element
    // ...
    
    // Update property editor based on element type
    if (type == ElementType::BEL) {
        // Display BEL properties
    } else if (type == ElementType::WIRE) {
        // Display Wire properties
    } else if (type == ElementType::PIP) {
        // Display PIP properties
    } else if (type == ElementType::NET) {
        // Display Net properties
    } else if (type == ElementType::CELL) {
        // Display Cell properties
    }
}
```

Sources: [gui/designwidget.cc:579-838]()

### OpenGL Rendering

The FPGAViewWidget uses OpenGL for rendering through a custom LineShader:

```cpp
void FPGAViewWidget::paintGL()
{
    // Setup OpenGL context
    // ...
    
    // Draw grid and elements
    lineShader_.draw(GraphicElement::STYLE_GRID, colors_.grid, thick1Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_FRAME, colors_.frame, thick11Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_INACTIVE, colors_.inactive, thick11Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_ACTIVE, colors_.active, thick11Px, matrix);
    
    // Draw highlighted items
    for (int i = 0; i < 8; i++) {
        lineShader_.draw(style, colors_.highlight[i], thick11Px, matrix);
    }
    
    lineShader_.draw(GraphicElement::STYLE_SELECTED, colors_.selected, thick11Px, matrix);
    lineShader_.draw(GraphicElement::STYLE_HOVER, colors_.hovered, thick2Px, matrix);
}
```

Sources: [gui/fpgaviewwidget.cc:297-374]()

## Summary

The nextpnr GUI system provides a comprehensive interface for working with FPGA designs. It combines hierarchical tree views for design navigation, an OpenGL-based visual representation of the FPGA, and detailed property inspection capabilities. The system is designed to be extensible, with architecture-specific customizations built on a common foundation.

Key features include:
- Multiple synchronized views of the design
- Detailed property inspection
- Interactive selection and highlighting
- Architecture-specific extensions
- Efficient rendering of complex FPGA layouts

The combination of these features makes nextpnr a powerful tool for FPGA design exploration and development.

---

