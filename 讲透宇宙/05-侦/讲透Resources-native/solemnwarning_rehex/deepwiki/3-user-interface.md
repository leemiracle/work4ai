<!-- source: DeepWiki mcp.deepwiki.com · repo solemnwarning/rehex · page 3 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BasicDataTypes.hpp](src/BasicDataTypes.hpp)
- [src/CommentTree.cpp](src/CommentTree.cpp)
- [src/CommentTree.hpp](src/CommentTree.hpp)
- [src/DisassemblyRegion.cpp](src/DisassemblyRegion.cpp)
- [src/DisassemblyRegion.hpp](src/DisassemblyRegion.hpp)
- [src/DocumentCtrl.cpp](src/DocumentCtrl.cpp)
- [src/DocumentCtrl.hpp](src/DocumentCtrl.hpp)
- [src/MultiSplitter.cpp](src/MultiSplitter.cpp)
- [src/MultiSplitter.hpp](src/MultiSplitter.hpp)
- [src/ToolDock.cpp](src/ToolDock.cpp)
- [src/ToolDock.hpp](src/ToolDock.hpp)
- [src/ToolPanel.cpp](src/ToolPanel.cpp)
- [src/ToolPanel.hpp](src/ToolPanel.hpp)
- [src/decodepanel.cpp](src/decodepanel.cpp)
- [src/decodepanel.hpp](src/decodepanel.hpp)
- [src/disassemble.cpp](src/disassemble.cpp)
- [src/disassemble.hpp](src/disassemble.hpp)
- [tests/CommentTree.cpp](tests/CommentTree.cpp)
- [tests/DisassemblyRegion.cpp](tests/DisassemblyRegion.cpp)
- [tests/DocumentCtrl.cpp](tests/DocumentCtrl.cpp)
- [tests/MultiSplitter.cpp](tests/MultiSplitter.cpp)

</details>



This page provides an overview of the REHex user interface architecture, its primary components, and how they interact. It focuses on the core visual interface elements and the systems that manage them. For information about document display specifics, see [Document Display](#3.1). For details about the tool panel system, see [Tool Panels](#3.2).

## Overview

REHex's user interface is built on wxWidgets and consists of several key components:

- **DocumentCtrl**: The central hex editor view that displays file data
- **ToolDock**: A docking system that manages tool panels
- **MultiSplitter**: The underlying window splitting mechanism
- **Tool panels**: Specialized panels for different functions (disassembly, comments, etc.)

### Architecture Diagram

```mermaid
graph TD
    subgraph "Main Window Components"
        MainWindow["MainWindow"]
        DocumentCtrl["DocumentCtrl"]
        ToolDock["ToolDock"]
    end
    
    subgraph "Tool System"
        ToolPanel["ToolPanel (base)"]
        Disassembler["Disassemble"]
        CommentTree["CommentTree"]
        DecodePanel["DecodePanel"]
        MoreTools["...more tools"]
    end
    
    subgraph "Docking System"
        MultiSplitter["MultiSplitter"]
        ToolNotebook["ToolNotebook"]
        ToolFrame["ToolFrame (floating)"]
    end
    
    MainWindow --> DocumentCtrl
    MainWindow --> ToolDock
    
    ToolDock --> MultiSplitter
    MultiSplitter --> ToolNotebook
    MultiSplitter --> ToolFrame
    
    ToolPanel --> Disassembler
    ToolPanel --> CommentTree
    ToolPanel --> DecodePanel
    ToolPanel --> MoreTools
    
    ToolNotebook -.-> ToolPanel
    ToolFrame -.-> ToolPanel
    
    class DocumentCtrl,ToolDock,ToolPanel highlight
```

Sources:
- [src/DocumentCtrl.hpp:50-978]()
- [src/ToolDock.hpp:40-258]()
- [src/ToolPanel.hpp:30-104]()
- [src/disassemble.hpp:37-78]()
- [src/CommentTree.hpp:129-176]()
- [src/decodepanel.hpp:35-76]()

## DocumentCtrl

The `DocumentCtrl` class is the central component that displays and manages the hex editor view. It handles rendering of hex data, ASCII representation, offsets, and specialized data visualizations through its region system.

### Key Features

- Customizable display options (bytes per line, bytes per group, etc.)
- Cursor positioning and movement
- Selection management
- Region-based display system for different types of content
- Scrolling and navigation

```mermaid
classDiagram
    class DocumentCtrl {
        -SharedDocumentPointer doc
        -std::vector~Region*~ regions
        -std::vector~GenericDataRegion*~ data_regions
        -BitOffset cpos_off
        -BitOffset selection_begin
        -BitOffset selection_end
        +set_bytes_per_line()
        +set_offset_display_base()
        +set_cursor_position()
        +set_selection_raw()
        +get_data_regions()
        +replace_all_regions()
    }
    
    class Region {
        #int64_t y_offset
        #int64_t y_lines
        #int indent_depth
        #int indent_final
        +calc_width()
        +calc_height()
        +draw()
    }
    
    class GenericDataRegion {
        +const BitOffset d_offset
        +const BitOffset d_length
        +const BitOffset virt_offset
        +offset_at_xy()
        +cursor_left_from()
        +cursor_right_from()
    }
    
    class DataRegion {
        -SharedDocumentPointer document
        -int offset_text_x
        -int hex_text_x
        -int ascii_text_x
    }
    
    class CommentRegion {
        +BitOffset c_offset
        +BitOffset c_length
        +const wxString& c_text
    }
    
    DocumentCtrl *-- Region
    Region <|-- GenericDataRegion
    Region <|-- CommentRegion
    GenericDataRegion <|-- DataRegion
```

Sources:
- [src/DocumentCtrl.hpp:50-130]()
- [src/DocumentCtrl.hpp:170-325]()
- [src/DocumentCtrl.hpp:327-384]()
- [src/DocumentCtrl.hpp:393-407]()
- [src/DocumentCtrl.cpp:79-177]()
- [src/DocumentCtrl.cpp:218-244]()

### Region System

The `DocumentCtrl` uses a region-based system to display different types of content. Each region represents a section of the document with specific rendering characteristics:

- **Region**: Base class for all regions
- **GenericDataRegion**: Base class for regions displaying document data
- **DataRegion**: Standard hex/ASCII display of data
- **CommentRegion**: Displays text comments
- **DisassemblyRegion**: Shows disassembled instructions

Regions are arranged vertically in the document view, and each region can have different display modes.

Sources:
- [src/DocumentCtrl.hpp:67-147]()
- [src/DocumentCtrl.hpp:170-325]()
- [src/DocumentCtrl.hpp:327-384]()
- [src/DocumentCtrl.hpp:393-407]()
- [src/DisassemblyRegion.hpp:37-142]()

## Tool System

REHex provides a flexible tool panel system that allows various specialized views and functions to be presented alongside the main document view.

### ToolPanel Base Class

The `ToolPanel` class serves as the base for all tool panels in REHex. It defines the interface and common functionality:

```mermaid
classDiagram
    class ToolPanel {
        #bool is_visible
        +ToolPanel(wxWindow *parent)
        +virtual std::string name() const
        +virtual std::string label() const
        +virtual Shape shape() const
        +virtual void save_state(wxConfig *config) const
        +virtual void load_state(wxConfig *config)
        +virtual void update()
        +set_visible(bool visible)
    }
    
    class Disassemble {
        -SharedDocumentPointer document
        -DocumentCtrl* document_ctrl
        -size_t disassembler
        -wxChoice* arch
        -CodeCtrl* assembly
        +update()
    }
    
    class CommentTree {
        -SharedDocumentPointer document
        -DocumentCtrl* document_ctrl
        -CommentTreeModel* model
        -wxDataViewCtrl* dvc
        -wxTextCtrl* filter_textctrl
        -LoadingSpinner* spinner
        +refresh_comments()
    }
    
    class DecodePanel {
        -SharedDocumentPointer document
        -DocumentCtrl* document_ctrl
        -wxChoice* endian
        -wxPropertyGrid* pgrid
        +update()
    }
    
    ToolPanel <|-- Disassemble
    ToolPanel <|-- CommentTree
    ToolPanel <|-- DecodePanel
```

Sources:
- [src/ToolPanel.hpp:30-104]()
- [src/ToolPanel.cpp:23-38]()
- [src/disassemble.hpp:37-78]()
- [src/disassemble.cpp:148-184]()
- [src/CommentTree.hpp:129-176]()
- [src/CommentTree.cpp:63-117]()
- [src/decodepanel.hpp:35-76]()
- [src/decodepanel.cpp:51-138]()

### Tool Registration

Tools are registered in the system using the `ToolPanelRegistration` class, which allows them to be instantiated dynamically:

```mermaid
graph TD
    subgraph "Tool Registration System"
        TPR["ToolPanelRegistration"]
        TPReg["ToolPanelRegistry"]
        Factory["Factory Function"]
    end
    
    subgraph "Available Tools"
        Disassemble["Disassemble"]
        CommentTree["CommentTree"]
        DecodePanel["DecodePanel"]
        OtherTools["Other Tools..."]
    end
    
    TPR --> TPReg
    Factory --> TPR
    
    TPReg -.-> Disassemble
    TPReg -.-> CommentTree
    TPReg -.-> DecodePanel
    TPReg -.-> OtherTools
```

Tool registration typically looks like:

```cpp
static REHex::ToolPanel *Disassemble_factory(wxWindow *parent, REHex::SharedDocumentPointer &document, REHex::DocumentCtrl *document_ctrl)
{
    return new REHex::Disassemble(parent, document, document_ctrl);
}

static REHex::ToolPanelRegistration tpr("Disassemble", "Disassembly", REHex::ToolPanel::TPS_TALL, &Disassemble_factory);
```

Sources:
- [src/ToolPanel.hpp:111-149]()
- [src/ToolPanel.cpp:40-79]()
- [src/disassemble.cpp:35-40]()
- [src/CommentTree.cpp:36-41]()
- [src/decodepanel.cpp:33-38]()

### Standard Tool Panels

REHex includes several standard tool panels:

| Tool Panel | Purpose |
|------------|---------|
| Disassemble | Shows disassembled instructions at the current cursor position |
| CommentTree | Displays document comments in a hierarchical tree view |
| DecodePanel | Decodes binary data into various numeric formats |

Sources:
- [src/disassemble.cpp:148-410]()
- [src/CommentTree.cpp:63-704]()
- [src/decodepanel.cpp:51-484]()

## Docking System

The docking system allows tool panels to be arranged in various layouts, docked to different sides of the main window, or floated as separate windows.

### ToolDock

The `ToolDock` class manages the docking of tool panels. It uses a `MultiSplitter` to create resizable areas for tool panels.

```mermaid
classDiagram
    class ToolDock {
        -ToolNotebook* m_left_notebook
        -ToolNotebook* m_right_notebook
        -ToolNotebook* m_top_notebook
        -ToolNotebook* m_bottom_notebook
        -std::list~ToolFrame*~ m_frames
        +AddMainPanel(wxWindow *main_panel)
        +CreateTool(const std::string &name, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
        +DestroyTool(const std::string &name)
        +SaveTools(wxConfig *config)
        +LoadTools(wxConfig *config, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
    }
    
    class MultiSplitter {
        -std::unique_ptr~Cell~ m_cells
        -int m_sash_size
        +AddFirst(wxWindow *window)
        +AddLeftOf(wxWindow *window, wxWindow *base)
        +AddRightOf(wxWindow *window, wxWindow *base)
        +AddAbove(wxWindow *window, wxWindow *base)
        +AddBelow(wxWindow *window, wxWindow *base)
    }
    
    class ToolNotebook {
        +AddPage(wxWindow *page, const wxString &text, bool select)
        +DeletePage(size_t page)
    }
    
    class ToolFrame {
        -ToolNotebook* m_notebook
        -std::list~ToolFrame*~ *m_frames
        +AdoptTool(ToolPanel *tool, bool resize)
        +RemoveTool(ToolPanel *tool)
    }
    
    ToolDock --|> MultiSplitter
    ToolDock *-- ToolNotebook
    ToolDock *-- ToolFrame
```

Sources:
- [src/ToolDock.hpp:40-258]()
- [src/ToolDock.cpp:44-176]()
- [src/ToolDock.cpp:728-847]()
- [src/MultiSplitter.hpp:34-97]()
- [src/MultiSplitter.cpp:41-98]()

### Layout and Docking

Tool panels can be:

1. Docked to the left, right, top, or bottom of the main window
2. Arranged in tabbed notebooks when multiple tools are docked to the same side
3. Detached into floating windows
4. Dragged and dropped to change their position

```mermaid
graph TD
    subgraph "Tool Layout System"
        ToolDock["ToolDock"]
        M["MultiSplitter"]
        
        subgraph "Docked Tools"
            LN["Left Notebook"]
            RN["Right Notebook"]
            TN["Top Notebook"]
            BN["Bottom Notebook"]
        end
        
        subgraph "Floating Tools"
            TF1["ToolFrame 1"]
            TF2["ToolFrame 2"]
        end
    end
    
    ToolDock --> M
    M --> LN
    M --> RN
    M --> TN
    M --> BN
    ToolDock -.-> TF1
    ToolDock -.-> TF2
    
    LN --> T1["Tool 1"]
    LN --> T2["Tool 2"]
    RN --> T3["Tool 3"]
    TN --> T4["Tool 4"]
    BN --> T5["Tool 5"]
    TF1 --> T6["Tool 6"]
    TF2 --> T7["Tool 7"]
```

Sources:
- [src/ToolDock.cpp:81-98]()
- [src/ToolDock.cpp:140-187]()
- [src/ToolDock.cpp:774-852]()

### State Persistence

The docking system supports saving and restoring the layout of tool panels, preserving the user's preferred arrangement across sessions.

```cpp
void ToolDock::SaveTools(wxConfig *config) const
{
    // Save each notebook (left, right, top, bottom)
    {
        wxConfigPathChanger scoped_path(config, "left/");
        SaveToolsFromNotebook(config, m_left_notebook);
    }
    
    // Save detached frames
    {
        wxConfigPathChanger scoped_path(config, "frames/");
        SaveToolFrames(config);
    }
}

void ToolDock::LoadTools(wxConfig *config, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
{
    // Load each notebook
    {
        wxConfigPathChanger scoped_path(config, "left/");
        LoadToolsIntoNotebook(config, m_left_notebook, document, document_ctrl);
    }
    
    // Load detached frames
    {
        wxConfigPathChanger scoped_path(config, "frames/");
        LoadToolFrames(config, document, document_ctrl);
    }
}
```

Sources:
- [src/ToolDock.cpp:219-245]()
- [src/ToolDock.cpp:310-464]()

## Common UI Interactions

### User-Driven UI Operations

REHex offers several ways for users to interact with the interface:

1. **Document Navigation**:
   - Cursor movement through arrow keys
   - Scrolling via mousewheel or scrollbars
   - Jump to offset

2. **Tool Panel Management**:
   - Docking/undocking panels
   - Resizing panels by dragging splitters
   - Opening/closing tool panels

3. **Document Editing**:
   - Editing hex values directly
   - Setting selections
   - Adding comments

### Event Flow

```mermaid
sequenceDiagram
    participant User
    participant DocumentCtrl
    participant ToolPanel
    participant Document
    
    User->>DocumentCtrl: Move cursor
    DocumentCtrl->>Document: Update cursor position
    Document->>ToolPanel: Cursor update event
    ToolPanel->>ToolPanel: Update display
    
    User->>DocumentCtrl: Edit data
    DocumentCtrl->>Document: Modify document data
    Document->>ToolPanel: Data modified event
    ToolPanel->>ToolPanel: Update display
    
    User->>ToolPanel: Interact with tool
    ToolPanel->>Document: Modify document (e.g., add comment)
    Document->>DocumentCtrl: Refresh regions
    Document->>ToolPanel: Notify other tools
```

Sources:
- [src/DocumentCtrl.cpp:764-825]()
- [src/DocumentCtrl.cpp:1270-1315]()
- [src/disassemble.cpp:400-421]()
- [src/CommentTree.cpp:271-411]()
- [src/decodepanel.cpp:423-472]()

## Implementation Details

### DocumentCtrl Rendering

The `DocumentCtrl` renders the document content by iterating through its regions and calling their `draw()` methods. Each region is responsible for rendering its specific content.

```cpp
void REHex::DocumentCtrl::OnPaint(wxPaintEvent &event)
{
    wxBufferedPaintDC dc(this);
    
    dc.SetFont(hex_font);
    dc.SetBackground(wxBrush((*active_palette)[Palette::PAL_NORMAL_TEXT_BG]));
    dc.Clear();
    
    /* Find the region containing the first visible line. */
    auto base_region = region_by_y_offset(scroll_yoff);
    int64_t yo_end = scroll_yoff + visible_lines + 1;
    
    /* Iterate over the visible regions and draw them. */
    for(auto region = base_region; region != regions.end() && (*region)->y_offset < yo_end; ++region)
    {
        int x_px = 0 - scroll_xoff;
        
        int64_t y_px = (*region)->y_offset;
        assert(y_px >= 0);
        
        y_px -= scroll_yoff;
        y_px *= hf_height;
        
        (*region)->draw(*this, dc, x_px, y_px);
    }
}
```

Sources: 
- [src/DocumentCtrl.cpp:764-825]()

### Tool Panel Integration

Tool panels are integrated into the UI through the `ToolDock` system. When a tool is created, it is added to a notebook on one of the sides of the main window.

```cpp
void REHex::ToolDock::CreateTool(const std::string &name, SharedDocumentPointer &document, DocumentCtrl *document_ctrl)
{
    // Find the tool's registration
    const ToolPanelRegistration *tpr = ToolPanelRegistry::by_name(name);
    
    // Determine which notebook to add it to based on shape
    ToolNotebook *target_notebook = NULL;
    
    if(tpr->shape == ToolPanel::TPS_TALL)
    {
        if(m_right_notebook->GetPageCount() > 0 || m_left_notebook->GetPageCount() == 0)
        {
            target_notebook = m_right_notebook;
        }
        else{
            target_notebook = m_left_notebook;
        }
    }
    else if(tpr->shape == ToolPanel::TPS_WIDE)
    {
        // Similar logic for wide panels...
    }
    
    // Create the tool and add it to the notebook
    tool = tpr->factory(target_notebook, document, document_ctrl);
    target_notebook->AddPage(tool, tool->label(), true);
}
```

Sources:
- [src/ToolDock.cpp:140-187]()

### Event Handling

Tool panels respond to events from the document, such as cursor updates or data modifications, to update their displays.

```cpp
void REHex::Disassemble::OnCursorUpdate(CursorUpdateEvent &event)
{
    update();
    
    /* Continue propogation. */
    event.Skip();
}

void REHex::Disassemble::OnDataModified(OffsetLengthEvent &event)
{
    update();
    
    /* Continue propogation. */
    event.Skip();
}
```

Sources:
- [src/disassemble.cpp:400-421]()
- [src/CommentTree.cpp:271-276]()
- [src/decodepanel.cpp:423-431]()

---

