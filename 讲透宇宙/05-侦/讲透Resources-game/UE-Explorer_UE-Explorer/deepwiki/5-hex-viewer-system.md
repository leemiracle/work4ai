<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 5 Hex Viewer System · fetched 2026-11-16 -->

# Hex Viewer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Forms/HexViewerControl.Designer.cs](UE Explorer/UI/Forms/HexViewerControl.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerControl.cs](UE Explorer/UI/Forms/HexViewerControl.cs)
- [UE Explorer/UI/Forms/HexViewerControl.nl.resx](UE Explorer/UI/Forms/HexViewerControl.nl.resx)
- [UE Explorer/UI/Forms/HexViewerControl.resx](UE Explorer/UI/Forms/HexViewerControl.resx)
- [UE Explorer/UI/Forms/HexViewerFAQ.Designer.cs](UE Explorer/UI/Forms/HexViewerFAQ.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerFAQ.nl.resx](UE Explorer/UI/Forms/HexViewerFAQ.nl.resx)
- [UE Explorer/UI/Forms/HexViewerFAQ.resx](UE Explorer/UI/Forms/HexViewerFAQ.resx)
- [UE Explorer/UI/Forms/HexViewerForm.Designer.cs](UE Explorer/UI/Forms/HexViewerForm.Designer.cs)
- [UE Explorer/UI/Forms/HexViewerForm.cs](UE Explorer/UI/Forms/HexViewerForm.cs)
- [UE Explorer/UI/Forms/HexViewerForm.nl.resx](UE Explorer/UI/Forms/HexViewerForm.nl.resx)
- [UE Explorer/UI/Forms/HexViewerForm.resx](UE Explorer/UI/Forms/HexViewerForm.resx)
- [UE Explorer/UI/Forms/HexViewerPanel.cs](UE Explorer/UI/Forms/HexViewerPanel.cs)

</details>



**Purpose**: This document describes the binary data inspection and editing subsystem of UE Explorer. The Hex Viewer System provides low-level visualization of package bytes with structural overlays, cell editing capabilities, and integration with external hex editors.

For information about the Package Explorer system which uses the hex viewer, see [Package Explorer](#4). For metadata and structure overlays, see [Metadata and Structure Overlays](#5.3).

---

## Overview

The Hex Viewer System consists of three primary components that work together to display and manipulate binary data from Unreal Engine packages:

```mermaid
graph TB
    subgraph "Dialog Layer"
        HexViewerForm["HexViewerForm<br/>(Dialog Window)"]
    end
    
    subgraph "Control Layer"
        HexViewerControl["HexViewerControl<br/>(UserControl)"]
        HexMetaInfo["HexMetaInfo<br/>(Pattern System)"]
        SelectionGrid["SelectionDataGridView<br/>(Data Interpretation)"]
    end
    
    subgraph "Rendering Layer"
        HexViewerPanel["HexViewerPanel<br/>(Custom Panel)"]
    end
    
    subgraph "Data Sources"
        IBuffered["IBuffered Target<br/>(UObject, UnrealPackage)"]
        Buffer["byte[] Buffer"]
        XMLPatterns["XML Pattern Configs"]
    end
    
    HexViewerForm --> HexViewerControl
    HexViewerControl --> HexViewerPanel
    HexViewerControl --> HexMetaInfo
    HexViewerControl --> SelectionGrid
    
    IBuffered --> Buffer
    Buffer --> HexViewerControl
    XMLPatterns --> HexMetaInfo
    
    HexMetaInfo --> HexViewerPanel
```

**Sources**: [UI/Forms/HexViewerForm.cs:1-385](), [UI/Forms/HexViewerControl.cs:1-243](), [UI/Forms/HexViewerPanel.cs:1-18]()

---

## Component Architecture

### HexViewerForm

`HexViewerForm` is the dialog window that hosts the hex viewer and provides menu-based operations. It manages the window lifecycle, settings persistence, and integration with external tools.

| Responsibility | Implementation |
|---|---|
| Window Management | Restores size/position from `Settings.Default.HexViewerState` |
| Menu System | File, Edit, View, Help menus with keyboard shortcuts |
| Status Bar | Displays buffer position, size, and selection range |
| External Integration | Launches ImHex or Hex Workshop with target buffer selected |
| Buffer Operations | Export/Import binary files, reload package/buffer |

**Key Methods**:
- `HexViewerForm(IBuffered target, string filePath)` - Constructor accepting any object implementing `IBuffered` interface
- `ReplaceBuffer()` - Writes modified buffer back to package file at target's offset
- `ReloadObject()` / `ReloadPackage()` - Re-deserializes data after modifications

**Sources**: [UI/Forms/HexViewerForm.cs:12-385]()

---

### HexViewerControl

`HexViewerControl` is the core UserControl that renders hexadecimal and ASCII representations of binary data with structural overlays. It uses a split-panel layout with hex view on the left and data interpretation on the right.

```mermaid
graph LR
    subgraph "HexViewerControl Layout"
        SplitContainer["SplitContainer"]
        
        subgraph "Panel1 - Hex View"
            HexViewPanel["HexViewerPanel<br/>(Custom Paint)"]
            VScrollBar["VScrollBar"]
        end
        
        subgraph "Panel2 - Data Inspector"
            SelectionDataGridView["SelectionDataGridView<br/>(Type Interpretations)"]
        end
    end
    
    SplitContainer --> HexViewPanel
    SplitContainer --> VScrollBar
    SplitContainer --> SelectionDataGridView
```

**Core Properties**:

| Property | Type | Description |
|---|---|---|
| `Buffer` | `byte[]` | In-memory copy of target's binary data |
| `Target` | `IBuffered` | Source object (UObject, UnrealPackage, etc.) |
| `PatternRegions` | `List<BytesMetaInfo>` | Metadata overlays for byte regions |
| `CanEdit` | `bool` | Whether cell editing is enabled |
| `DrawByte` / `DrawASCII` | `bool` | Toggle hex/ASCII column visibility |

**Sources**: [UI/Forms/HexViewerControl.cs:28-243](), [UI/Forms/HexViewerControl.Designer.cs:29-335]()

---

### HexViewerPanel

`HexViewerPanel` is a custom panel class with optimized rendering settings for the hex display. It enables double-buffering and user paint mode for flicker-free rendering.

```csharp
// HexViewerPanel constructor settings
SetStyle(
    ControlStyles.UserPaint |
    ControlStyles.AllPaintingInWmPaint |
    ControlStyles.OptimizedDoubleBuffer |
    ControlStyles.ResizeRedraw | 
    ControlStyles.Selectable,
    true);
```

**Sources**: [UI/Forms/HexViewerPanel.cs:5-18]()

---

## Data Model

### Buffer and Target Relationship

The hex viewer operates on a copy of the target's buffer to allow non-destructive editing:

```mermaid
graph TB
    IBuffered["IBuffered Target<br/>(Package Object)"]
    OriginalBuffer["Original Buffer<br/>(In Package File)"]
    CopyBuffer["Buffer Copy<br/>(byte[])"]
    CellStates["Dictionary&lt;int, CellState&gt;<br/>(Modification Tracking)"]
    
    IBuffered -- "GetBuffer() /<br/>CopyBuffer()" --> OriginalBuffer
    OriginalBuffer -- "Array.Copy()" --> CopyBuffer
    CopyBuffer -- "User Edits" --> CellStates
    
    CellStates -- "ReplaceBuffer()" --> OriginalBuffer
```

**Interface**: `IBuffered` defines the contract for objects that can be inspected:
- `GetBufferId()` - Returns display name
- `GetBufferSize()` - Returns byte length
- `GetBufferPosition()` - Returns file offset
- `CopyBuffer()` - Returns byte array copy

**Sources**: [UI/Forms/HexViewerControl.cs:30-31](), [UI/Forms/HexViewerControl.cs:555-574]()

---

### Cell State Tracking

Modified cells are tracked using the `CellState` class to preserve original values and enable undo:

```mermaid
classDiagram
    class CellState {
        +bool IsModified
        +byte OriginalValue
    }
    
    class HexViewerControl {
        -Dictionary~int, CellState~ _CellStates
        -SetCellValue(int cellIndex, byte cellValue)
        -RestoreCellValue(int cellIndex)
        -GetCellState(int cellIndex)
    }
    
    HexViewerControl --> CellState : tracks modifications
```

**Modification Flow**:
1. User double-clicks cell to enter edit mode
2. `SetCellValue()` stores original value in `_CellStates` dictionary
3. Modified cells render with `CellModifiedFont` (italic bold)
4. `RestoreCellValue()` reverts to original using stored state

**Sources**: [UI/Forms/HexViewerControl.cs:59-63](), [UI/Forms/HexViewerControl.cs:576-610]()

---

## Metadata and Pattern System

### HexMetaInfo Structure

The `HexMetaInfo` class provides a pattern system for annotating byte regions with semantic meaning. Patterns define colored overlays that indicate data types and structures.

```mermaid
classDiagram
    class HexMetaInfo {
        +List~BytesMetaInfo~ MetaInfoList
    }
    
    class BytesMetaInfo {
        +int Offset
        +int Size
        +int HoverSize
        +string Type
        +string Name
        +Color Color
        +IUnrealDecompilable Tag
    }
    
    HexMetaInfo "1" --> "*" BytesMetaInfo
```

**Pattern Types**:

| Type | Source | Color Assignment | Description |
|---|---|---|---|
| User-Defined | XML Config Files | Fixed per type | Manually defined structures |
| Generated (Fields) | `IBinaryData.BinaryMetaData` | Hash-based | Auto-generated from field metadata |
| Generated (Tokens) | `UStruct.ByteCodeManager` | Hash-based | UnrealScript bytecode tokens |
| Exception | `UObject.ThrownException` | Red | Deserialization error regions |

**Sources**: [UI/Forms/HexViewerControl.cs:33-57](), [UI/Forms/HexViewerControl.cs:654-725]()

---

### Pattern Configuration

Patterns can be loaded from and saved to XML configuration files stored in the user's AppData directory:

**Configuration Path**: `Application.UserAppDataPath/DataStructures/{PackageName}/{ObjectName}.xml`

**XML Structure**:
```xml
<HexMetaInfo>
  <BytesMetaInfo>
    <Position>0</Position>
    <Type>int</Type>
    <Name>FieldName</Name>
  </BytesMetaInfo>
</HexMetaInfo>
```

**Type-to-Color Mapping**:

```mermaid
graph LR
    char --> Peru
    byte --> DarkBlue
    code --> Blue
    short --> MediumBlue
    int --> DodgerBlue
    float --> SlateBlue
    long --> Purple
    name --> Green
    object --> DarkTurquoise
    index --> MediumOrchid
```

**Sources**: [UI/Forms/HexViewerControl.cs:462-553](), [UI/Forms/HexViewerControl.cs:736-744]()

---

### Automatic Pattern Generation

When a target is loaded, patterns are automatically generated from multiple sources:

```mermaid
flowchart TD
    SetHexData["SetHexData(IBuffered target)"] --> InitMeta["InitializeMetaInfoFields()"]
    
    InitMeta --> CheckUObject{Target is UObject?}
    CheckUObject -->|Yes| LoadRecord["Load with UObjectRecordStream"]
    LoadRecord --> CheckException{Exception Thrown?}
    CheckException -->|Yes| AddExceptionPattern["Add Red Exception Pattern"]
    
    InitMeta --> CheckBinaryData{Target is IBinaryData?}
    CheckBinaryData -->|Yes| IterateFields["Iterate BinaryMetaData.Fields"]
    IterateFields --> AddFieldPattern["Add Generated Field Patterns<br/>(Hash-based colors)"]
    
    InitMeta --> CheckStruct{Target is UStruct?}
    CheckStruct -->|Yes| DeserializeTokens["ByteCodeManager.Deserialize()"]
    DeserializeTokens --> AddTokenPattern["Add Token Patterns<br/>(One per token)"]
```

**Pattern Priority**: Generated patterns with `Type = "Generated"` are excluded when saving to XML to avoid cluttering user-defined patterns.

**Sources**: [UI/Forms/HexViewerControl.cs:654-725]()

---

## Rendering Pipeline

### Paint Event Flow

The hex view is rendered in `HexLinePanel_Paint()` event handler, which executes on every frame or when invalidated:

```mermaid
flowchart TD
    Paint["HexLinePanel_Paint()"] --> DrawHeader["Draw Column Headers<br/>(Offset, 0-F, ASCII)"]
    DrawHeader --> CalcVisible["Calculate Visible Lines<br/>(Based on scroll position)"]
    
    CalcVisible --> LoopLines["For each visible line"]
    LoopLines --> DrawAddress["Draw Address Offset<br/>(8-digit hex)"]
    DrawAddress --> DrawHighlight["Draw Selection/Hover Lines"]
    
    DrawHighlight --> LoopCells["For each cell in line (16 bytes)"]
    LoopCells --> DrawPatterns["Draw Pattern Overlays<br/>(Colored rectangles)"]
    DrawPatterns --> DrawBorders["Draw Hover Borders<br/>(If hovering pattern)"]
    DrawBorders --> DrawCell["Draw Hex Value<br/>(With appropriate font/color)"]
    
    DrawCell --> CheckActive{Is Active Cell?}
    CheckActive -->|Yes| DrawCaret["Draw Edit Caret<br/>(Blinking cursor)"]
    CheckActive -->|No| NextCell["Next Cell"]
    
    NextCell --> MoreCells{More Cells?}
    MoreCells -->|Yes| LoopCells
    MoreCells -->|No| DrawASCII["Draw ASCII Column<br/>(If enabled)"]
    
    DrawASCII --> MoreLines{More Lines?}
    MoreLines -->|Yes| LoopLines
    MoreLines -->|No| Done["Paint Complete"]
```

**Visual Elements**:

| Element | Rendering Details |
|---|---|
| Address Column | 8-digit uppercase hex, alternating even/odd colors |
| Hex Cells | 16 per line, 2-character hex values, groups of 4 colored differently |
| ASCII Column | Printable ASCII chars, non-printable shown as dots |
| Pattern Overlays | Semi-transparent colored rectangles (Alpha=60) |
| Selection | Blue highlight, can span multiple lines |
| Hover | Light blue border around hovered byte |
| Active Cell | Darker background with blinking caret for nibble editing |
| Modified Cells | Italic bold font |

**Sources**: [UI/Forms/HexViewerControl.cs:774-1078]()

---

### Cell Coordinate System

The hex viewer uses a linear index system where each byte has a unique index:

```
Offset   0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F
00000000 [0][1][2][3][4][5][6][7][8][9][10][11][12][13][14][15]
00000010 [16][17][18]...
```

**Coordinate Conversion**:
- **Cell to Screen**: `GetCellDrawPosition(cellIndex)` → `(x, y)` pixel position
- **Screen to Cell**: `GetCellIndex(mouseX, mouseY)` → cell index or -1
- **Cell to Offset**: `cellIndex` maps directly to buffer index
- **Offset to Line**: `line = cellIndex / 16`

**Sources**: [UI/Forms/HexViewerControl.cs:1171-1211](), [UI/Forms/HexViewerControl.cs:1249-1315]()

---

## User Interaction

### Selection System

The selection system uses reactive extensions (System.Reactive) to handle mouse-based selection:

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> MouseDown : Left Click on Cell
    MouseDown --> Dragging : Mouse Move
    MouseDown --> SingleSelect : Mouse Up (no drag)
    
    Dragging --> Dragging : Mouse Move<br/>(Update end point)
    Dragging --> RangeSelected : Mouse Up
    
    SingleSelect --> Idle
    RangeSelected --> Idle
    
    Idle --> ExtendSelect : Shift + Click
    ExtendSelect --> Idle
```

**Selection Implementation**:
```csharp
// Mouse down starts selection
mouseDownObservable
    .Where(e => e.Button == MouseButtons.Left && GetCellIndex(e.X, e.Y) != -1)
    .Select(startEvent => {
        // Set initial selection range
        Selection = new Range(startIndex, stopIndex);
        
        // Subscribe to mouse move until mouse up
        return mouseMoveObservable
            .Do(moveEvent => {
                // Update selection end point
                int stopIndex = GetCellIndex(moveEvent.X, moveEvent.Y);
                Selection = new Range(startIndex, stopIndex);
            })
            .TakeUntil(mouseUpObservable);
    })
    .Switch()
    .Subscribe();
```

**Shift-Selection**: Holding Shift while clicking extends selection from last clicked cell.

**Sources**: [UI/Forms/HexViewerControl.cs:321-455]()

---

### Cell Editing

Cell editing is activated by double-clicking a cell when `CanEdit` is true. The editor operates in nibble mode, allowing hex digit entry:

```mermaid
sequenceDiagram
    participant User
    participant HexViewerControl
    participant CellState
    participant Buffer
    
    User->>HexViewerControl: Double-click cell
    HexViewerControl->>HexViewerControl: SetActiveCell(cellIndex)
    HexViewerControl->>HexViewerControl: Start caret timer
    
    User->>HexViewerControl: Press hex key (0-F)
    HexViewerControl->>HexViewerControl: Set active nibble value
    HexViewerControl->>HexViewerControl: Advance to next nibble
    
    alt Both nibbles entered
        HexViewerControl->>CellState: Store original value
        HexViewerControl->>Buffer: Write new byte value
        HexViewerControl->>HexViewerControl: Move to next cell
    end
    
    User->>HexViewerControl: Escape key
    HexViewerControl->>CellState: Restore original value
    HexViewerControl->>Buffer: Revert changes
```

**Edit Mode Features**:
- **Nibble Navigation**: Each hex byte has 2 nibbles (high/low), cursor advances through them
- **Visual Feedback**: Active nibble highlighted in black, blinking caret indicates edit mode
- **Keyboard Shortcuts**: 
  - `0-9`, `A-F`: Enter hex digit
  - `Escape`: Cancel edit and restore original
  - `Arrow Keys`: Navigate between cells
  - `Tab`: Advance to next cell

**Sources**: [UI/Forms/HexViewerControl.cs:1341-1562](), [UI/Forms/HexViewerControl.cs:1759-1829]()

---

### Context Menu Operations

The context menu provides operations on selected cells and pattern regions:

| Menu Item | Shortcut | Operation |
|---|---|---|
| Edit Cell | Double-click | Activate cell editing mode |
| Edit Struct Value | - | Edit entire pattern region value |
| Copy Cell → Hex Value | - | Copy byte as hex string |
| Copy Cell → Hex Offset | - | Copy cell offset as hex |
| Copy Cell → Decimal Value | - | Copy byte as decimal |
| Copy Cell → Struct Name | - | Copy pattern name |
| Copy Cell → Struct Value | - | Copy interpreted pattern value |
| Restore | Ctrl+X | Revert modified cell to original |
| Copy | Ctrl+C | Copy selection as hex bytes |
| Paste | Ctrl+V | Paste hex bytes into selection |
| Apply Struct | - | Define new pattern at selection |
| Remove Struct | - | Delete pattern at cursor |

**Sources**: [UI/Forms/HexViewerControl.cs:1613-1757](), [UI/Forms/HexViewerControl.Designer.cs:89-230]()

---

## Data Interpretation Panel

The right panel displays the selected byte(s) interpreted as various primitive types:

```mermaid
graph TB
    Selection["User Selects Byte(s)"] --> Update["UpdateSelectionView()"]
    
    Update --> Parsers["Parse with Each Type"]
    
    Parsers --> Char["UnrealPrimitiveParser&lt;char&gt;"]
    Parsers --> Byte["UnrealPrimitiveParser&lt;byte&gt;"]
    Parsers --> Short["UnrealPrimitiveParser&lt;short&gt;"]
    Parsers --> Int["UnrealPrimitiveParser&lt;int&gt;"]
    Parsers --> Float["UnrealPrimitiveParser&lt;float&gt;"]
    Parsers --> Object["UnrealObjectParser"]
    Parsers --> Name["UnrealNameParser"]
    Parsers --> Index["UnrealIndexParser"]
    Parsers --> Struct["HexPatternParser"]
    
    Char --> Grid["SelectionDataGridView"]
    Byte --> Grid
    Short --> Grid
    Int --> Grid
    Float --> Grid
    Object --> Grid
    Name --> Grid
    Index --> Grid
    Struct --> Grid
```

**Parser Types**:

| Type | Parser | Description |
|---|---|---|
| Char | `UnrealPrimitiveParser<char>` | Single ASCII character |
| Byte | `UnrealPrimitiveParser<byte>` | 8-bit unsigned integer |
| Short | `UnrealPrimitiveParser<short>` | 16-bit signed integer |
| UShort | `UnrealPrimitiveParser<ushort>` | 16-bit unsigned integer |
| Int | `UnrealPrimitiveParser<int>` | 32-bit signed integer |
| UInt | `UnrealPrimitiveParser<uint>` | 32-bit unsigned integer |
| Long | `UnrealPrimitiveParser<long>` | 64-bit signed integer |
| ULong | `UnrealPrimitiveParser<ulong>` | 64-bit unsigned integer |
| Float | `UnrealPrimitiveParser<float>` | 32-bit floating point |
| Object | `UnrealObjectParser` | Unreal object reference (index into Export/Import table) |
| Name | `UnrealNameParser` | Unreal name reference (index into Name table) |
| Index | `UnrealIndexParser` | Packed index (variable-length encoded) |
| Struct | `HexPatternParser` | User-defined structure |

**Unreal-Specific Parsers**: `UnrealObjectParser`, `UnrealNameParser`, and `UnrealIndexParser` resolve indices to actual names from the package's tables.

**Sources**: [UI/Forms/HexViewerControl.cs:136-241](), [UI/Forms/HexViewerControl.cs:1854-1913]()

---

## External Editor Integration

The hex viewer can launch external hex editor applications with the current buffer region pre-selected:

### ImHex Integration

```mermaid
sequenceDiagram
    participant User
    participant HexViewerForm
    participant Settings
    participant ImHex
    
    User->>HexViewerForm: File → Open In → ImHex
    HexViewerForm->>Settings: Check ImHexAppPath
    
    alt Path not set
        HexViewerForm->>User: Show file dialog
        User->>HexViewerForm: Select imhex.exe
        HexViewerForm->>Settings: Save ImHexAppPath
    end
    
    HexViewerForm->>ImHex: Launch with arguments:<br/>--open "file.upk"<br/>--select 0xSTART 0xEND
```

**Command Line Format**:
```
imhex.exe --open "C:\Path\To\Package.upk" --select 0x{start:X} 0x{end:X}
```

**Sources**: [UI/Forms/HexViewerForm.cs:344-383]()

---

### Hex Workshop Integration

```mermaid
sequenceDiagram
    participant User
    participant HexViewerForm
    participant Settings
    participant HexWorkshop
    
    User->>HexViewerForm: File → Open In → Hex Workshop
    HexViewerForm->>Settings: Check HEXWorkshopAppPath
    
    alt Path not set
        HexViewerForm->>User: Show file dialog
        User->>HexViewerForm: Select HWorks32.exe
        HexViewerForm->>Settings: Save HEXWorkshopAppPath
    end
    
    HexViewerForm->>HexWorkshop: Launch with arguments:<br/>"file.upk" /GOTO:pos /SELECT:size
```

**Command Line Format**:
```
HWorks32.exe "C:\Path\To\Package.upk" /GOTO:{position} /SELECT:{size}
```

**Sources**: [UI/Forms/HexViewerForm.cs:303-342]()

---

## File Operations

### Export Buffer

Exports the current buffer (with or without modifications) to a binary file:

```mermaid
flowchart LR
    User["User: Export Binary"] --> Dialog["SaveFileDialog"]
    Dialog --> Write["File.WriteAllBytes()"]
    Write --> Done["Binary File Created"]
```

**Sources**: [UI/Forms/HexViewerForm.cs:172-179]()

---

### Import Buffer

Imports bytes from a binary file, replacing the current buffer:

```mermaid
flowchart TD
    User["User: Import Binary"] --> Dialog["OpenFileDialog"]
    Dialog --> Read["File.ReadAllBytes()"]
    Read --> CheckSize{Size == Buffer.Length?}
    
    CheckSize -->|No| Error["Show Error:<br/>CANNOT_IMPORT_BINARY_NOTEQUAL_LENGTH"]
    CheckSize -->|Yes| Replace["Replace Buffer"]
    
    Replace --> Confirm["Confirm Save?"]
    Confirm -->|Yes| Save["ReplaceBuffer()<br/>Write to package file"]
    Confirm -->|No| DisplayOnly["Display in viewer only"]
    
    Save --> Reload["ReloadObject()<br/>Re-deserialize"]
```

**Validation**: Import requires exact size match to prevent corrupting package structure.

**Sources**: [UI/Forms/HexViewerForm.cs:181-214]()

---

### Save Modifications

Writes the modified buffer back to the original package file at the target's offset:

```mermaid
sequenceDiagram
    participant User
    participant HexViewerForm
    participant FileSystem
    participant Package
    
    User->>HexViewerForm: Edit → Save (Ctrl+S)
    HexViewerForm->>HexViewerForm: ReplaceBuffer()
    HexViewerForm->>FileSystem: Open package file (FileMode.Open, FileAccess.Write)
    FileSystem->>HexViewerForm: FileStream
    
    HexViewerForm->>FileStream: Seek(target.GetBufferPosition())
    HexViewerForm->>FileStream: Write(buffer, 0, length)
    HexViewerForm->>FileStream: Flush()
    FileStream->>Package: Bytes written to disk
    
    HexViewerForm->>User: SaveItem.Enabled = false
```

**Safety**: Modifications are written directly to the package file. No backup is created automatically.

**Sources**: [UI/Forms/HexViewerForm.cs:216-222](), [UI/Forms/HexViewerForm.cs:267-286]()

---

## Scrolling and Viewport

The hex view uses a vertical scrollbar to navigate large buffers:

| Property | Calculation |
|---|---|
| Total Lines | `Math.Ceiling(Buffer.Length / 16.0) + 2` |
| Visible Lines | `Math.Ceiling(HexViewPanel.Height / CellHeight)` |
| Scrollable Lines | `totalLines - (totalLines % visibleLines)` |
| Current Offset | `16 * HexViewScrollBar.Value` |

**Scrolling Behavior**:
- Mouse wheel scrolls by 3 lines
- Page Up/Down scrolls by visible line count
- Auto-scroll when selecting with mouse outside viewport

**Sources**: [UI/Forms/HexViewerControl.cs:633-643](), [UI/Forms/HexViewerControl.cs:1562-1611]()

---

## Configuration Persistence

### Window State

The hex viewer form persists its window state across sessions:

| Setting | Storage |
|---|---|
| Window Size | `Settings.Default.HexViewerSize` |
| Window Location | `Settings.Default.HexViewerLocation` |
| Window State | `Settings.Default.HexViewerState` (Normal/Maximized) |
| Splitter Distance | `Settings.Default.HexViewer_SplitterDistance` |
| View ASCII | `Settings.Default.HexViewer_ViewASCII` |
| View Byte | `Settings.Default.HexViewer_ViewByte` |

**Restoration**: Settings are loaded in the constructor and saved in `FormClosing` event.

**Sources**: [UI/Forms/HexViewerForm.cs:16-27](), [UI/Forms/HexViewerForm.cs:70-87]()

---

### Pattern Persistence

User-defined patterns are saved to XML files in the application data directory:

**Directory Structure**:
```
%AppData%\UE Explorer\
└── DataStructures\
    └── {PackageNameWithoutExtension}\
        └── {ObjectIdentifier}.xml
```

**Workflow**:
1. Load patterns from XML if file exists: `LoadConfig()`
2. Apply patterns during rendering
3. User adds/removes patterns via context menu
4. Save patterns back to XML: `SaveConfig()`

**Generated Pattern Exclusion**: Patterns with `Type = "Generated"` are filtered out before saving to keep XML files clean.

**Sources**: [UI/Forms/HexViewerControl.cs:462-474](), [UI/Forms/HexViewerControl.cs:539-553](), [UI/Forms/HexViewerControl.cs:736-744]()

---

## Key Classes and Interfaces

### IBuffered Interface

Defines the contract for objects that expose binary data:

```csharp
public interface IBuffered
{
    string GetBufferId();          // Display name
    int GetBufferSize();           // Total byte length
    int GetBufferPosition();       // File offset
    byte[] CopyBuffer();           // Create byte array copy
}
```

**Implementations**:
- `UnrealPackage` - Entire package file
- `UObject` - Individual object's serialized data
- `UStruct` - Struct with bytecode

**Sources**: Interface definition in UELib (referenced in [UI/Forms/HexViewerControl.cs:31]())

---

### HexMetaInfo and BytesMetaInfo

Pattern definition classes for structural overlays:

```csharp
public sealed class HexMetaInfo
{
    public List<BytesMetaInfo> MetaInfoList = [];
    
    public sealed class BytesMetaInfo
    {
        [XmlElement("Position")] public int Offset;
        [XmlIgnore] public int Size;
        [XmlIgnore] public int HoverSize;
        public string Type;
        public string Name;
        [XmlIgnore] public Color Color;
        [XmlIgnore] public IUnrealDecompilable? Tag;
    }
}
```

**XmlIgnore Attributes**: `Size`, `Color`, and `Tag` are runtime-only properties, not persisted to XML.

**Sources**: [UI/Forms/HexViewerControl.cs:33-57]()

---

## Event Model

The HexViewerControl exposes events for external integration:

```mermaid
graph LR
    HexViewerControl --> OffsetChangedEvent["OffsetChangedEvent<br/>(int selectedOffset, int selectionLength)"]
    HexViewerControl --> BufferModifiedEvent["BufferModifiedEvent<br/>()"]
    HexViewerControl --> TargetChangedEvent["TargetChangedEvent<br/>(HexViewerControl, IBuffered)"]
    
    OffsetChangedEvent --> StatusBar["Update status bar position/selection"]
    BufferModifiedEvent --> SaveButton["Enable Save button"]
    TargetChangedEvent --> TitleBar["Update window title"]
```

**Event Handlers in HexViewerForm**:
- `OffsetChangedEvent` → Updates status bar with hex position and selection range
- `BufferModifiedEvent` → Enables "Permanently Save Modifications" menu item
- `TargetChangedEvent` → Updates window title with target name and size

**Sources**: [UI/Forms/HexViewerForm.cs:38-63](), [UI/Forms/HexViewerControl.cs:1858-1871]()

---

## Keyboard Navigation

The hex viewer implements custom keyboard handling using a Windows message filter:

```mermaid
stateDiagram-v2
    [*] --> Filter : HexViewerControl.Load
    Filter --> PreFilter : Key pressed
    
    PreFilter --> IsArrowKey{Is Arrow Key?}
    IsArrowKey -->|No| PassThrough : Return false
    IsArrowKey -->|Yes| IsSelecting{IsSelecting()?}
    
    IsSelecting -->|No| PassThrough
    IsSelecting -->|Yes| HandleKey : Return true
    
    HandleKey --> UpdateSelection : HexViewPanel_KeyDown()
    UpdateSelection --> [*]
    PassThrough --> [*]
```

**Navigation Keys**:

| Key | Normal Mode | Edit Mode |
|---|---|---|
| Arrow Left | Move selection left | Move to previous nibble/cell |
| Arrow Right | Move selection right | Move to next nibble/cell |
| Arrow Up | Move selection up 16 bytes | Move up 16 bytes |
| Arrow Down | Move selection down 16 bytes | Move down 16 bytes |
| Escape | Clear selection | Exit edit mode, restore value |
| Enter | - | Commit edit, move to next cell |

**Shift Modifier**: Extends selection instead of moving it.

**Sources**: [UI/Forms/HexViewerControl.cs:266-290](), [UI/Forms/HexViewerControl.cs:1341-1562]()

---

