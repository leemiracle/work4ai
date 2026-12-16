<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 3 Node System · fetched 2026-11-16 -->

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Nodes/BaseContainerNode.cs](ReClass.NET/Nodes/BaseContainerNode.cs)
- [ReClass.NET/Nodes/BaseFunctionPtrNode.cs](ReClass.NET/Nodes/BaseFunctionPtrNode.cs)
- [ReClass.NET/Nodes/BaseNode.cs](ReClass.NET/Nodes/BaseNode.cs)
- [ReClass.NET/Nodes/BaseWrapperArrayNode.cs](ReClass.NET/Nodes/BaseWrapperArrayNode.cs)
- [ReClass.NET/Nodes/BaseWrapperNode.cs](ReClass.NET/Nodes/BaseWrapperNode.cs)
- [ReClass.NET/Nodes/ClassInstanceNode.cs](ReClass.NET/Nodes/ClassInstanceNode.cs)
- [ReClass.NET/Nodes/ClassNode.cs](ReClass.NET/Nodes/ClassNode.cs)
- [ReClass.NET/Nodes/FunctionNode.cs](ReClass.NET/Nodes/FunctionNode.cs)
- [ReClass.NET/Nodes/PointerNode.cs](ReClass.NET/Nodes/PointerNode.cs)
- [ReClass.NET/Nodes/VirtualMethodTableNode.cs](ReClass.NET/Nodes/VirtualMethodTableNode.cs)

</details>



This page covers the purpose, structure, and rendering mechanics of the node system — the core abstraction ReClass.NET uses to model memory fields. Each node represents one typed field inside a target process's memory. For detailed documentation of specific node families, see:

- [Base Node Classes](#3.1)
- [Container and Wrapper Nodes](#3.2)
- [Primitive and Numeric Nodes](#3.3)
- [Hex Nodes and Node Dissection](#3.4)
- [Enum and Union Nodes](#3.5)

For how nodes are rendered in the UI, see [Memory View Control](#4.3). For how nodes are persisted to disk, see [ReClass.NET File Format](#5.2).

---

## What a Node Is

A node is a typed, self-rendering, self-sizing unit that represents a contiguous region of a remote process's memory. Every row visible in the memory view is one node. Nodes:

- Know their **byte size** (`MemorySize`)
- Know their **offset** within a parent container (`Offset`)
- **Draw themselves** given a `DrawContext`
- **Register interactive regions** (HotSpots) during drawing
- **Accept edits** back from the UI via the `Update(HotSpot)` method

All node types derive from `BaseNode` ([ReClass.NET/Nodes/BaseNode.cs]()).

---

## Class Hierarchy

**Figure 1 — Node class hierarchy mapped to source files**

```mermaid
classDiagram
    class BaseNode {
        +int Offset
        +string Name
        +string Comment
        +bool IsSelected
        +bool IsHidden
        +bool IsWrapped
        +int MemorySize*
        +Size Draw(DrawContext, int, int)*
        +int CalculateDrawnHeight(DrawContext)*
        +void Update(HotSpot)
        +void GetUserInterfaceInfo(name, icon)*
        +void Initialize()
        +void CopyFromNode(BaseNode)
    }

    class BaseContainerNode {
        +IReadOnlyList~BaseNode~ Nodes
        +bool ShouldCompensateSizeChanges*
        +bool CanHandleChildNode(BaseNode)*
        +void UpdateOffsets()
        +void AddNode(BaseNode)
        +void InsertNode(BaseNode, BaseNode)
        +bool RemoveNode(BaseNode)
        +void ReplaceChildNode(BaseNode, BaseNode)
        +void AddBytes(int)
        +void BeginUpdate()
        +void EndUpdate()
        +void ChildHasChanged(BaseNode)
    }

    class BaseWrapperNode {
        +BaseNode InnerNode
        +bool PerformCycleCheck*
        +bool CanChangeInnerNodeTo(BaseNode)*
        +void ChangeInnerNode(BaseNode)
        +BaseNode ResolveMostInnerNode()
        +bool IsNodePresentInChain~TNode~()
    }

    class ClassNode {
        +Guid Uuid
        +string AddressFormula
        +event ClassCreated
        +event NodesChanged
    }

    class VirtualMethodTableNode
    class PointerNode
    class ClassInstanceNode
    class BaseWrapperArrayNode {
        +int Count
        +int CurrentIndex
    }
    class BaseFunctionNode
    class FunctionNode {
        +string Signature
        +ClassNode BelongsToClass
    }
    class BaseFunctionPtrNode

    BaseNode <|-- BaseContainerNode
    BaseNode <|-- BaseWrapperNode
    BaseNode <|-- BaseFunctionNode
    BaseContainerNode <|-- ClassNode
    BaseContainerNode <|-- VirtualMethodTableNode
    BaseWrapperNode <|-- PointerNode
    BaseWrapperNode <|-- ClassInstanceNode
    BaseWrapperNode <|-- BaseWrapperArrayNode
    BaseFunctionNode <|-- FunctionNode
    BaseFunctionNode <|-- BaseFunctionPtrNode
```

Sources: [ReClass.NET/Nodes/BaseNode.cs](), [ReClass.NET/Nodes/BaseContainerNode.cs](), [ReClass.NET/Nodes/BaseWrapperNode.cs](), [ReClass.NET/Nodes/ClassNode.cs](), [ReClass.NET/Nodes/PointerNode.cs](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs](), [ReClass.NET/Nodes/ClassInstanceNode.cs](), [ReClass.NET/Nodes/FunctionNode.cs](), [ReClass.NET/Nodes/BaseFunctionPtrNode.cs]()

---

## The Three Node Families

Nodes fall into three structural families:

| Family | Abstract Base | Role |
|---|---|---|
| **Leaf nodes** | `BaseNode` directly | Self-contained field (int, float, hex, text, enum, …) |
| **Container nodes** | `BaseContainerNode` | Hold an ordered list of child `BaseNode`s; manage offsets |
| **Wrapper nodes** | `BaseWrapperNode` | Hold exactly one `InnerNode`; delegate size and drawing to it |

`BaseContainerNode` and `BaseWrapperNode` both extend `BaseNode`, so the hierarchy is always rooted at `BaseNode`.

---

## Memory Size

Every node answers `MemorySize` (abstract property on `BaseNode`). The value determines:

1. How many bytes of target memory the node claims
2. How `UpdateOffsets()` in `BaseContainerNode` assigns sequential `Offset` values to siblings

| Node | `MemorySize` |
|---|---|
| `ClassNode` | Sum of all child `MemorySize` values |
| `PointerNode` | `IntPtr.Size` (4 or 8 bytes) |
| `VirtualMethodTableNode` | `IntPtr.Size` |
| `ClassInstanceNode` | `InnerNode.MemorySize` |
| `BaseWrapperArrayNode` | `InnerNode.MemorySize * Count` |
| `FunctionNode` | Computed from disassembly; defaults to `IntPtr.Size` |
| `BaseFunctionPtrNode` | `IntPtr.Size` |

Sources: [ReClass.NET/Nodes/BaseNode.cs:52](), [ReClass.NET/Nodes/ClassNode.cs:24](), [ReClass.NET/Nodes/PointerNode.cs:13](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:14](), [ReClass.NET/Nodes/ClassInstanceNode.cs:10](), [ReClass.NET/Nodes/BaseWrapperArrayNode.cs:10](), [ReClass.NET/Nodes/FunctionNode.cs:18-19](), [ReClass.NET/Nodes/BaseFunctionPtrNode.cs:14]()

---

## Drawing

### DrawContext

Every `Draw(DrawContext context, int x, int y)` call receives a `DrawContext` that carries:

- `Graphics` — the GDI surface
- `Font` — monospaced font metrics
- `Memory` — a snapshot of the target process memory
- `Address` — base address of the current container
- `ClientArea` — visible screen bounds (used for culling)
- `HotSpots` — output list populated during draw
- `Level` — nesting depth (used for open/close state lookup via `LevelsOpen`)
- `Settings` — color and display flag configuration
- `IconProvider` — icon images
- `Process` — the attached `RemoteProcess`

`Draw` returns a `Size` that accounts for the full rendered height, including any expanded children.

### Draw Pattern

Each concrete node follows the same pattern inside `Draw`:

1. If hidden (`IsHidden && !IsWrapped`): call `DrawHidden` and return
2. Call `AddSelection` — fills the background if selected, registers a `Select` HotSpot
3. Call helper methods to render icons, address/offset text, type label, name, value, and comment
4. If the node is open (`LevelsOpen[context.Level]`): recursively draw children
5. Return the total `Size`

**Figure 2 — Data flow through a node's Draw call**

```mermaid
sequenceDiagram
    participant MVC as "MemoryViewControl"
    participant CN as "ClassNode.Draw"
    participant Child as "ChildNode.Draw"
    participant HS as "context.HotSpots"

    MVC->>CN: "Draw(context, x, y)"
    CN->>CN: "AddSelection()"
    CN->>CN: "AddOpenCloseIcon()"
    CN->>CN: "AddText() [address formula, type, name, size]"
    CN->>HS: "AddHotSpot(NameId, Edit)"
    alt "LevelsOpen[level] == true"
        loop "foreach child node"
            CN->>Child: "Draw(innerContext, tx, y)"
            Child-->>CN: "Size"
        end
    end
    CN-->>MVC: "Size"
```

Sources: [ReClass.NET/Nodes/BaseNode.cs:228-238](), [ReClass.NET/Nodes/ClassNode.cs:78-155](), [ReClass.NET/Nodes/PointerNode.cs:54-121]()

### Off-Screen Culling

`ClassNode.Draw` avoids drawing children that are entirely outside the visible area. For each child, it first checks `context.ClientArea.Contains(tx, y)`. If not visible, it calls `CalculateDrawnHeight` to advance `y` without touching the GPU. If the calculated rectangle intersects the client area, it draws normally. This keeps rendering efficient for large structures.

Sources: [ReClass.NET/Nodes/ClassNode.cs:119-150]()

---

## HotSpots

HotSpots are clickable/editable rectangular regions registered during `Draw`. They connect the rendered output back to user interactions.

**Figure 3 — HotSpot registration and handling**

```mermaid
flowchart LR
    Draw["Node.Draw()"] -->|"AddHotSpot(rect, text, id, type)"| List["context.HotSpots list"]
    List --> MVC["MemoryViewControl\n(mouse event handler)"]
    MVC -->|"HotSpot found at cursor"| Update["Node.Update(HotSpot)"]
    Update -->|"spot.Id == NameId"| SetName["Name = spot.Text"]
    Update -->|"spot.Id == CommentId"| SetComment["Comment = spot.Text"]
    Update -->|"spot.Id == 0 (custom)"| NodeSpecific["node-specific logic"]
```

Each `HotSpot` carries:

| Field | Type | Purpose |
|---|---|---|
| `Rect` | `Rectangle` | Screen region |
| `Text` | `string` | Current text for inline editing |
| `Id` | `int` | Identifies which field within the node |
| `Type` | `HotSpotType` | Interaction kind (see below) |
| `Node` | `BaseNode` | The node that owns this spot |
| `Address` | `IntPtr` | Memory address at this spot |
| `Memory` | `MemoryBuffer` | Memory snapshot |
| `Process` | `RemoteProcess` | Attached process |

### HotSpotType Values

| Type | Effect in UI |
|---|---|
| `Edit` | Opens inline text editor |
| `Select` | Selects/deselects the node row |
| `OpenClose` | Toggles `LevelsOpen[level]` |
| `ChangeClassType` | Opens class-picker dialog |
| `ChangeWrappedType` | Opens type-picker for wrapper inner node |
| `ChangeEnumType` | Opens enum-selection dialog |
| `Delete` | Deletes the node |
| `Click` | Generic click (e.g., array index navigation) |
| `Context` | Opens context menu |
| `None` | Non-interactive (informational icon) |

### Reserved HotSpot IDs

`BaseNode` defines well-known IDs used across all node types:

| Constant | Value | Meaning |
|---|---|---|
| `HotSpot.NoneId` | — | Non-interactive |
| `HotSpot.NameId` | — | Node name field |
| `HotSpot.CommentId` | — | Comment field |
| `HotSpot.AddressId` | — | Address label |
| `HotSpot.ReadOnlyId` | — | Read-only display text |

Sources: [ReClass.NET/Nodes/BaseNode.cs:241-253](), [ReClass.NET/Nodes/BaseNode.cs:276-299]()

---

## Node Lifecycle

```mermaid
flowchart TD
    Factory["BaseNode.CreateInstanceFromType(Type)"]
    Init["node.Initialize()"]
    Parent["AddNode() / InsertNode()\nsets ParentNode"]
    Offsets["BaseContainerNode.UpdateOffsets()"]
    Draw["Draw(DrawContext, x, y)\ncalled each render frame"]
    Update["Update(HotSpot)\ncalled on user interaction"]
    Copy["CopyFromNode(BaseNode)\ncalled on replacement"]
    Remove["RemoveNode()\ndetaches from parent"]

    Factory --> Init
    Init --> Parent
    Parent --> Offsets
    Offsets --> Draw
    Draw --> Update
    Update --> Draw
    Copy --> Parent
    Parent --> Remove
```

- `CreateInstanceFromType` uses `Activator.CreateInstance` and then calls `Initialize` unless `callInitialize` is false. [ReClass.NET/Nodes/BaseNode.cs:73-92]()
- `Initialize` is overridden by concrete nodes to populate default children (e.g., `ClassNode.Initialize` adds `IntPtr.Size` bytes; `VirtualMethodTableNode.Initialize` adds 10 `VirtualMethodNode`s). [ReClass.NET/Nodes/ClassNode.cs:73-76](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:29-34]()
- `CopyFromNode` copies `Name`, `Comment`, and `Offset` when replacing one node with another via `ReplaceChildNode`. [ReClass.NET/Nodes/BaseNode.cs:135-142]()

---

## Container Nodes in Detail

`BaseContainerNode` manages an internal `List<BaseNode>` exposed as `IReadOnlyList<BaseNode> Nodes`. Key behaviors:

- **`UpdateOffsets()`**: walks `Nodes` in order, assigns each node's `Offset` as the cumulative sum of preceding `MemorySize` values. [ReClass.NET/Nodes/BaseContainerNode.cs:47-55]()
- **`ShouldCompensateSizeChanges`**: if `true` (e.g., `ClassNode`), replacing a node with a smaller one automatically inserts padding nodes to fill the gap. [ReClass.NET/Nodes/BaseContainerNode.cs:191-207]()
- **`BeginUpdate` / `EndUpdate`**: suppress `UpdateOffsets` and parent notifications during batch inserts. [ReClass.NET/Nodes/BaseContainerNode.cs:131-144]()
- **`CreateDefaultNodeForSize(int size)`**: factory for padding nodes — returns `Hex64Node`, `Hex32Node`, `Hex16Node`, or `Hex8Node` based on the available size. [ReClass.NET/Nodes/BaseContainerNode.cs:214-234]()
- **`ChildHasChanged(BaseNode)`**: called upward when a child's size changes; `ClassNode` overrides this to fire `NodesChanged`. [ReClass.NET/Nodes/BaseContainerNode.cs:360-363](), [ReClass.NET/Nodes/ClassNode.cs:184-187]()

### `CanHandleChildNode`

Each container declares which node types it accepts:

| Container | Accepts |
|---|---|
| `ClassNode` | All except `ClassNode` and `VirtualMethodNode` |
| `VirtualMethodTableNode` | Only `VirtualMethodNode` |

Sources: [ReClass.NET/Nodes/ClassNode.cs:60-71](), [ReClass.NET/Nodes/VirtualMethodTableNode.cs:24-27]()

---

## Wrapper Nodes in Detail

`BaseWrapperNode` holds a single `InnerNode`. Key behaviors:

- **`ChangeInnerNode(BaseNode node)`**: validates via `CanChangeInnerNodeTo`, sets `node.ParentNode = this`, fires `InnerNodeChanged`, and notifies the parent container. [ReClass.NET/Nodes/BaseWrapperNode.cs:25-45]()
- **`ResolveMostInnerNode()`**: recursively unwraps a chain of `BaseWrapperNode`s to find the leaf. [ReClass.NET/Nodes/BaseWrapperNode.cs:51-62]()
- **`PerformCycleCheck`**: when `true`, the system prevents circular references (e.g., a `ClassInstanceNode` cannot reference its own ancestor class).
- **`IsWrapped`** (on `BaseNode`): `true` when `ParentNode is BaseWrapperNode`. Wrapper nodes use this to suppress drawing their own name label and selection bar, since the outer wrapper handles that. [ReClass.NET/Nodes/BaseNode.cs:43]()

### `PointerNode`

`PointerNode` wraps any non-`ClassNode` type. Its `MemorySize` is always `IntPtr.Size`. At draw time it reads the pointer value from memory, then draws the inner node at the resolved address using a separate `MemoryBuffer`. `PerformCycleCheck` is `false` because pointer indirection breaks the cycle (a pointer to a class does not embed the class inline). [ReClass.NET/Nodes/PointerNode.cs:15]()

### `ClassInstanceNode`

`ClassInstanceNode` wraps a `ClassNode` and embeds it inline (no pointer indirection). `MemorySize` equals `InnerNode.MemorySize`. `PerformCycleCheck` is `true`. [ReClass.NET/Nodes/ClassInstanceNode.cs:10-12]()

---

## ClassNode

`ClassNode` is the top-level unit of organization. It is a `BaseContainerNode` with:

- **`Uuid`** (`Guid`): stable identifier for serialization and cross-references.
- **`AddressFormula`** (`string`): expression evaluated at runtime to resolve the base address displayed in the header. Editable inline via HotSpot id `0`. [ReClass.NET/Nodes/ClassNode.cs:174-182]()
- **`ClassCreated`** (static event): fired when a new `ClassNode` is constructed via `ClassNode.Create()`, allowing `ReClassNetProject` to track it. [ReClass.NET/Nodes/ClassNode.cs:10-45]()
- **`NodesChanged`** (instance event): fired by `ChildHasChanged` when any descendant's structure changes. Used by the UI to redraw.

`ClassNode.Create()` is the only public factory; the internal constructor with `notifyClassCreated = false` is used during deserialization.

Sources: [ReClass.NET/Nodes/ClassNode.cs]()

---

## Node Factory

`BaseNode.CreateInstanceFromType(Type nodeType)` is the single point of instantiation for all node types. It uses `Activator.CreateInstance` and then calls `Initialize()` on the result. This is used by:

- The UI when the user selects a node type to insert
- File loaders when deserializing `.rcnet` project files
- `BaseContainerNode.CreateDefaultNodeForSize` for padding nodes

The overload `CreateInstanceFromType(Type, bool callInitialize)` allows deserialization code to skip `Initialize()` so that defaults are not applied before loaded data is restored.

Sources: [ReClass.NET/Nodes/BaseNode.cs:73-92]()

---

## Plugin Extensibility

`BaseNode` holds a static `List<INodeInfoReader> NodeInfoReader` [ReClass.NET/Nodes/BaseNode.cs:21](). Plugins can register implementations of `INodeInfoReader` to inject additional tooltip and comment annotations into hex nodes. This is consumed by the hex-node comment rendering path described in [Hex Nodes and Node Dissection](#3.4).

---

## Summary of Key Abstractions

```mermaid
flowchart TD
    subgraph "BaseNode"
        BN_Offset["Offset: int"]
        BN_MemorySize["MemorySize: int (abstract)"]
        BN_Draw["Draw(DrawContext): Size (abstract)"]
        BN_Update["Update(HotSpot)"]
        BN_AddHotSpot["AddHotSpot()"]
        BN_AddText["AddText()"]
        BN_AddIcon["AddIcon()"]
    end

    subgraph "BaseContainerNode"
        BCN_Nodes["Nodes: IReadOnlyList&lt;BaseNode&gt;"]
        BCN_UpdateOffsets["UpdateOffsets()"]
        BCN_Replace["ReplaceChildNode()"]
        BCN_Compensate["ShouldCompensateSizeChanges"]
    end

    subgraph "BaseWrapperNode"
        BWN_Inner["InnerNode: BaseNode"]
        BWN_Change["ChangeInnerNode()"]
        BWN_Cycle["PerformCycleCheck"]
        BWN_Resolve["ResolveMostInnerNode()"]
    end

    BaseNode --> BaseContainerNode
    BaseNode --> BaseWrapperNode
    BaseContainerNode --> ClassNode
    BaseContainerNode --> VirtualMethodTableNode
    BaseWrapperNode --> PointerNode
    BaseWrapperNode --> ClassInstanceNode
    BaseWrapperNode --> BaseWrapperArrayNode
```

Sources: [ReClass.NET/Nodes/BaseNode.cs](), [ReClass.NET/Nodes/BaseContainerNode.cs](), [ReClass.NET/Nodes/BaseWrapperNode.cs]()

---

