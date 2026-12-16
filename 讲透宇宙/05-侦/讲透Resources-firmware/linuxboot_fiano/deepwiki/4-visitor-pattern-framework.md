<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 4 Visitor Pattern Framework · fetched 2026-11-16 -->

# Visitor Pattern Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)

</details>



The Visitor Pattern Framework is the core architectural pattern used throughout fiano for traversing and manipulating firmware structures. It provides a uniform interface for operations like display, extraction, validation, and modification of firmware components without modifying the firmware type definitions themselves.

For information about specific firmware types that visitors operate on, see [UEFI Firmware System](#3). For command-line tools that use visitors, see [utk - UEFI Tool Kit](#2.1).

## Purpose and Design

The visitor pattern separates operations from the firmware data structures, enabling:

- **Extensibility**: New operations can be added without modifying firmware types
- **Modularity**: Each operation is isolated in its own visitor implementation
- **Composability**: Multiple visitors can be chained together in sequence
- **Uniform Interface**: All operations follow the same traversal mechanism

The framework consists of two primary interfaces that work together:

1. **`Visitor`**: Defines operations that can be applied to firmware
2. **`Firmware`**: Defines firmware types that accept visitor operations

Sources: [pkg/uefi/visitor.go:1-36](), [pkg/uefi/uefi.go:72-87]()

## Core Interfaces

### Visitor Interface

```mermaid
classDiagram
    class Visitor {
        <<interface>>
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Table {
        +W *tabwriter.Writer
        +Scan bool
        +Layout bool
        +Depth int
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Assemble {
        -useFFS3 bool
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Extract {
        +BasePath string
        +DirPath string
        +Index *uint64
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Validate {
        +W io.Writer
        +Errors []error
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    Visitor <|.. Table
    Visitor <|.. Assemble
    Visitor <|.. Extract
    Visitor <|.. Validate
```

**`Visitor` Interface Methods**

| Method | Purpose | When to Use |
|--------|---------|-------------|
| `Run(Firmware) error` | Entry point with setup/teardown | Called by external code to start visitor execution |
| `Visit(Firmware) error` | Core traversal logic | Called recursively during tree traversal |

The `Run()` method wraps `Visit()` and performs initialization tasks like setting up output writers or resetting state. The `Visit()` method contains the type-specific logic and recursion control.

Sources: [pkg/uefi/visitor.go:7-36]()

### Firmware Interface

```mermaid
classDiagram
    class Firmware {
        <<interface>>
        +Buf() []byte
        +SetBuf([]byte)
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class FirmwareVolume {
        +Files []*File
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class File {
        +Sections []*Section
        +NVarStore *NVarStore
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class Section {
        +Encapsulated []*TypedFirmware
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class MERegion {
        +FPT *MEFPT
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    Firmware <|.. FirmwareVolume
    Firmware <|.. File
    Firmware <|.. Section
    Firmware <|.. MERegion
```

**`Firmware` Interface Methods**

| Method | Purpose | Behavior |
|--------|---------|----------|
| `Buf() []byte` | Access raw binary data | Returns the underlying buffer |
| `SetBuf([]byte)` | Update binary data | Sets the underlying buffer |
| `Apply(Visitor) error` | Accept a visitor | Calls `visitor.Visit(this)` |
| `ApplyChildren(Visitor) error` | Visit children | Iterates children and calls `child.Apply(visitor)` |

The `Apply()` method delegates to the visitor's `Visit()` method, passing itself as an argument. The `ApplyChildren()` method provides controlled recursion by iterating over child nodes.

Sources: [pkg/uefi/uefi.go:72-87](), [pkg/uefi/firmwarevolume.go:119-132](), [pkg/uefi/file.go:294-313](), [pkg/uefi/section.go:246-259]()

## Visitor Execution Model

### Traversal Flow

```mermaid
sequenceDiagram
    participant Client
    participant Visitor
    participant FirmwareRoot as "Firmware (Root)"
    participant Child1 as "Firmware (Child 1)"
    participant Child2 as "Firmware (Child 2)"
    
    Client->>Visitor: Run(FirmwareRoot)
    activate Visitor
    Note over Visitor: Setup phase
    Visitor->>FirmwareRoot: Apply(Visitor)
    activate FirmwareRoot
    FirmwareRoot->>Visitor: Visit(FirmwareRoot)
    activate Visitor
    Note over Visitor: Process root node
    Visitor->>FirmwareRoot: ApplyChildren(Visitor)
    FirmwareRoot->>Child1: Apply(Visitor)
    activate Child1
    Child1->>Visitor: Visit(Child1)
    Note over Visitor: Process child 1
    Visitor-->>Child1: return
    Child1-->>FirmwareRoot: return
    deactivate Child1
    FirmwareRoot->>Child2: Apply(Visitor)
    activate Child2
    Child2->>Visitor: Visit(Child2)
    Note over Visitor: Process child 2
    Visitor-->>Child2: return
    Child2-->>FirmwareRoot: return
    deactivate Child2
    FirmwareRoot-->>Visitor: return
    deactivate Visitor
    FirmwareRoot-->>Visitor: return
    deactivate FirmwareRoot
    Note over Visitor: Teardown phase
    Visitor-->>Client: return
    deactivate Visitor
```

The traversal follows a depth-first pattern where each node:
1. Receives the visitor via `Apply()`
2. Passes itself to `Visit()` for processing
3. Optionally recurses via `ApplyChildren()`

Visitors control recursion by choosing whether to call `ApplyChildren()` in their `Visit()` implementation.

Sources: [pkg/uefi/visitor.go:7-26](), [pkg/uefi/firmwarevolume.go:119-132]()

### Recursion Control Patterns

**Full Recursion (Default)**
```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    // Process current node
    // ...
    // Recurse to all children
    return f.ApplyChildren(v)
}
```

**Selective Recursion**
```go
func (v *Table) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.File:
        // Process file
        // Only recurse if depth allows
        if v.Depth <= 0 || v.indent < v.Depth {
            return f.ApplyChildren(v)
        }
        return nil
    default:
        return f.ApplyChildren(v)
    }
}
```

**No Recursion**
```go
func (v *Extract) Visit(f uefi.Firmware) error {
    if len(f.Encapsulated) == 0 {
        // Leaf node, extract binary
        return v.extractBinary(f.Buf(), "filename")
    }
    // Has children, but don't extract; let children handle themselves
    return f.ApplyChildren(v)
}
```

Sources: [pkg/visitors/table.go:36-80](), [pkg/visitors/extract.go:92-167]()

## CLI Registration System

### Registration Architecture

```mermaid
graph TB
    subgraph "Package Init Functions"
        TableInit["init() in table.go"]
        AssembleInit["init() in assemble.go"]
        ExtractInit["init() in extract.go"]
        ValidateInit["init() in validate.go"]
    end
    
    subgraph "Visitor Registry"
        RegisterCLI["RegisterCLI()"]
        VisitorRegistry["visitorRegistry map[string]visitorEntry"]
    end
    
    subgraph "CLI Parsing"
        ParseCLI["ParseCLI(args)"]
        CreateVisitor["createVisitor(args)"]
    end
    
    subgraph "CLI Execution"
        ExecuteCLI["ExecuteCLI(firmware, visitors)"]
        RunVisitor["visitor.Run(firmware)"]
    end
    
    TableInit -->|"RegisterCLI('table', ...)"| RegisterCLI
    AssembleInit -->|"RegisterCLI('save', ...)"| RegisterCLI
    ExtractInit -->|"RegisterCLI('extract', ...)"| RegisterCLI
    ValidateInit -->|"RegisterCLI('validate', ...)"| RegisterCLI
    
    RegisterCLI -->|stores| VisitorRegistry
    
    ParseCLI -->|looks up| VisitorRegistry
    ParseCLI -->|calls| CreateVisitor
    CreateVisitor -->|returns| ParseCLI
    
    ExecuteCLI -->|for each visitor| RunVisitor
```

**Registration Example**

Each visitor registers itself in an `init()` function:

```go
func init() {
    RegisterCLI("table", "print out important information in a pretty table", 0, 
        func(args []string) (uefi.Visitor, error) {
            return &Table{}, nil
        })
}
```

The `RegisterCLI()` function signature:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `string` | CLI command name (e.g., "table", "extract") |
| `help` | `string` | Help text shown to users |
| `numArgs` | `int` | Number of arguments required |
| `createVisitor` | `func([]string) (uefi.Visitor, error)` | Factory function |

Sources: [pkg/visitors/cli.go:29-42](), [pkg/visitors/table.go:189-202](), [pkg/visitors/extract.go:169-178](), [pkg/visitors/validate.go:255-259]()

### CLI Execution Pipeline

```mermaid
flowchart LR
    Args["Command Args<br/>'rom.bin table extract dir'"]
    Parse["ParseCLI()<br/>Creates visitor list"]
    Load["Load Firmware<br/>uefi.Parse() or ParseDir"]
    Execute["ExecuteCLI()<br/>Run each visitor"]
    Result["Modified Firmware<br/>or Output"]
    
    Args --> Parse
    Parse --> Load
    Load --> Execute
    Execute --> Result
    
    Parse -.->|"[Table, Extract]"| Execute
```

**Step-by-Step Execution**

1. **Parse Arguments**: `ParseCLI(args)` converts command-line arguments into a list of visitors
2. **Load Firmware**: Either parse binary image or load from directory structure
3. **Execute Visitors**: `ExecuteCLI(firmware, visitors)` runs each visitor in sequence
4. **Output/Save**: Visitors produce output (display, files) or modify firmware tree

Sources: [pkg/visitors/cli.go:44-76](), [pkg/utk/utk.go:16-59](), [cmds/utk/utk.go:99-114]()

## Built-in Visitor Implementations

### Table Visitor

**Purpose**: Display firmware structure as human-readable tables

```mermaid
graph TB
    Table["Table Visitor"]
    
    Table -->|"Layout=false"| StandardTable["Standard Table<br/>GUID, Type, Size"]
    Table -->|"Layout=true"| LayoutTable["Layout Table<br/>Offset, Size"]
    Table -->|"Scan=true"| ScanTable["Scan Table<br/>+ GUID References"]
    
    StandardTable -->|Row Format| StdFormat["'Node  GUID/Name  Type  Size'"]
    LayoutTable -->|Row Format| LayFormat["'Node  GUID/Name/Type  Offset  Size'"]
    ScanTable -->|Additional| ScanGuids["Scans binary for<br/>known GUIDs"]
```

**Table Visitor Configuration**

| Field | Type | Purpose |
|-------|------|---------|
| `W` | `*tabwriter.Writer` | Output destination |
| `Scan` | `bool` | Enable GUID scanning in raw data |
| `Layout` | `bool` | Include offset information |
| `Depth` | `int` | Maximum recursion depth (0 = unlimited) |

**Visitor Registration**

The Table visitor registers three CLI commands:

| Command | Configuration | Description |
|---------|---------------|-------------|
| `table` | `Layout=false, Depth=0` | Standard table view |
| `layout-table` | `Layout=true, Depth=1` | Top-level FV offsets only |
| `layout-table-full` | `Layout=true, Depth=0` | Full offset information |
| `scan` | `Scan=true` | Table with GUID scanning |

**Type-Specific Handling**

```go
switch f := f.(type) {
case *uefi.FlashImage:
    return v.printFirmware(f, "Image", "", "", 0, 0)
case *uefi.FirmwareVolume:
    return v.printFirmware(f, "FV", f.String(), f.FVType, 
                          v.offset+f.FVOffset, v.offset+f.FVOffset+f.DataOffset)
case *uefi.File:
    return v.printFirmware(f, "File", f.Header.GUID.String(), f.Header.Type,
                          v.curOffset, v.curOffset+f.DataOffset)
// ... more cases
}
```

Sources: [pkg/visitors/table.go:18-202]()

### Assemble Visitor

**Purpose**: Reconstruct binary firmware from the parsed tree structure

```mermaid
flowchart TB
    Root["Firmware Tree<br/>(Modified Structure)"]
    
    Assemble["Assemble Visitor"]
    
    Root --> Assemble
    
    Assemble --> Leaf["Process Leaves<br/>Sections/Files"]
    Leaf --> Parent["Process Parents<br/>Files/FVs"]
    Parent --> Top["Process Root<br/>FlashImage"]
    
    Leaf -.->|"Generate Headers"| LeafBin["Section Binary + Header"]
    Parent -.->|"Concatenate + Pad"| ParentBin["File Binary + Header"]
    Top -.->|"Checksum + Layout"| TopBin["Final Binary Image"]
    
    LeafBin --> ParentBin
    ParentBin --> TopBin
```

**Assembly Process by Type**

| Firmware Type | Assembly Steps |
|---------------|----------------|
| `Section` | 1. Process encapsulated sections<br/>2. Apply compression if GUID-defined<br/>3. Generate section header<br/>4. Set extended header flag if size ≥ 16 MiB |
| `File` | 1. Assemble all sections<br/>2. Pad sections to 4-byte alignment<br/>3. Calculate file size<br/>4. Compute header/body checksums<br/>5. Generate file header |
| `FirmwareVolume` | 1. Insert files with alignment<br/>2. Add pad files if needed<br/>3. Extend/shrink to block boundaries<br/>4. Update FFS3 GUID if large files present<br/>5. Recompute FV header checksum |
| `FlashImage` | 1. Sort regions by offset<br/>2. Verify no gaps/overlaps<br/>3. Concatenate IFD + regions |

**FFS3 Detection Logic**

The Assemble visitor automatically upgrades firmware volumes to FFS3 format when files or sections exceed 16 MiB:

```go
f.SetSize(uefi.FileHeaderMinLength+dLen, true)
if f.Header.ExtendedSize > 0xFFFFFF {
    v.useFFS3 = true  // Signal to enclosing FV
}
```

The enclosing firmware volume then updates its GUID:

```go
if v.useFFS3 && f.FileSystemGUID == *uefi.FFS2 {
    f.FileSystemGUID = *uefi.FFS3
    copy(fBuf[16:32], f.FileSystemGUID[:])
}
v.useFFS3 = false  // Reset for next FV
```

Sources: [pkg/visitors/assemble.go:21-501]()

### Extract Visitor

**Purpose**: Export firmware components to a directory hierarchy

```mermaid
graph TB
    Firmware["Firmware Tree"]
    
    Extract["Extract Visitor"]
    
    Firmware --> Extract
    
    Extract -->|"Creates"| DirStructure["Directory Structure"]
    Extract -->|"Writes"| Summary["summary.json"]
    
    subgraph "Directory Layout"
        Root["BasePath/"]
        Root --> FV["0x0/<br/>FirmwareVolume"]
        FV --> File1["GUID/<br/>File"]
        File1 --> Sec1["0/<br/>Section"]
        Root --> IFD["ifd/<br/>FlashDescriptor"]
        Root --> BIOS["bios/<br/>BIOSRegion"]
    end
    
    DirStructure -.->|mirrors| Root
```

**Path Construction Rules**

| Firmware Type | Directory Name | File Name | Example Path |
|---------------|----------------|-----------|--------------|
| `FirmwareVolume` | `{FVOffset}` | `fvh.bin` or `fv.bin` | `0x540000/fvh.bin` |
| `File` | `{GUID}/{Index}` | `{GUID}.ffs` | `7CB8BDC9-F8EB-4F34-AAEA-3EE4AF6516A1/0/` |
| `Section` | `{FileOrder}` | `{FileOrder}.sec` | `0/0.sec` |
| `NVar` | `{GUID}` | `{Name}.bin` or `{Name}-{Offset}.bin` | `CEF5B9A3-476D-497F-9FDC-E98143E0422C/Setup.bin` |
| `FlashDescriptor` | `ifd` | `flashdescriptor.bin` | `ifd/flashdescriptor.bin` |
| `BIOSRegion` | `bios` | `biosregion.bin` | `bios/` |
| `MERegion` | `me` | `meregion.bin` | `me/meregion.bin` |

**Extract Workflow**

```mermaid
sequenceDiagram
    participant Client
    participant Extract
    participant FW as "Firmware Node"
    participant FS as "Filesystem"
    
    Client->>Extract: Run(firmware)
    Extract->>Extract: Check --force flag
    Extract->>Extract: Reset index counter
    Extract->>FW: Apply(Extract)
    
    loop For each node
        FW->>Extract: Visit(node)
        Extract->>Extract: Update DirPath
        alt Has children
            Extract->>FS: Write header only
        else Leaf node
            Extract->>FS: Write full binary
        end
        Extract->>FW: ApplyChildren(Extract)
    end
    
    Extract->>FS: Write summary.json
    Extract-->>Client: return
```

**Options**

| Flag | Effect |
|------|--------|
| `--force` | Allow extraction to non-empty directory |
| `--remove` | Delete existing directory before extraction |

Sources: [pkg/visitors/extract.go:22-178]()

### Validate Visitor

**Purpose**: Perform integrity checks on firmware structures

```mermaid
graph TB
    Validate["Validate Visitor"]
    
    Validate --> FlashChecks["Flash Image Checks"]
    Validate --> IFDChecks["IFD Checks"]
    Validate --> FVChecks["Firmware Volume Checks"]
    Validate --> FileChecks["File Checks"]
    Validate --> SectionChecks["Section Checks"]
    
    FlashChecks -->|Signature| SigCheck["Verify 0x0FF0A55A signature"]
    
    IFDChecks -->|Offsets| BaseCheck["MasterBase != RegionBase<br/>RegionBase != ComponentBase"]
    IFDChecks -->|Bounds| BoundCheck["Bases < MaxBase (0xFC0)"]
    
    FVChecks -->|Header| HdrCheck["HeaderLen ≥ MinSize<br/>Signature == '_FVH'"]
    FVChecks -->|Length| LenCheck["Length == Buffer Size"]
    FVChecks -->|Checksum| CksumCheck["Header Checksum == 0"]
    FVChecks -->|Version| VerCheck["Revision == 2"]
    
    FileChecks -->|Size| FSizeCheck["ExtendedSize == Buf Size"]
    FileChecks -->|Header| FHdrCheck["Header Checksum == 0"]
    FileChecks -->|Body| FBodyCheck["Body Checksum == 0<br/>(if HasChecksum)"]
    
    SectionChecks -->|Size| SSizeCheck["ExtendedSize == Buf Size"]
```

**Validation Error Collection**

The Validate visitor accumulates errors rather than failing immediately:

```go
type Validate struct {
    W      io.Writer   // Optional error output
    Errors []error     // Accumulated errors
}

func (v *Validate) Visit(f uefi.Firmware) error {
    // Perform checks
    if condition {
        v.Errors = append(v.Errors, fmt.Errorf("..."))
    }
    return f.ApplyChildren(v)  // Continue validation
}
```

**Checksum Verification Examples**

Firmware Volume Header:
```go
sum, err := uefi.Checksum16(f.Buf()[:f.HeaderLen])
if sum != 0 {
    v.Errors = append(v.Errors, fmt.Errorf("header did not sum to 0, got: %#x", sum))
}
```

File Header:
```go
if sum := f.ChecksumHeader(); sum != 0 {
    v.Errors = append(v.Errors, fmt.Errorf("file %v header checksum failure", fh.GUID))
}
```

File Body:
```go
if fh.Attributes.HasChecksum() {
    if sum := uefi.Checksum8(f.Buf()[headerSize:]); sum != 0 {
        v.Errors = append(v.Errors, fmt.Errorf("file %v body checksum failure", fh.GUID))
    }
}
```

Sources: [pkg/visitors/validate.go:17-259]()

### ParseDir Visitor

**Purpose**: Reconstruct firmware tree from extracted directory structure

```mermaid
flowchart LR
    Dir["Extracted Directory"]
    JSON["summary.json"]
    
    Dir --> Parse["ParseDir.Parse()"]
    JSON --> Parse
    
    Parse -->|"Unmarshal"| Tree["Firmware Tree<br/>(no buffers)"]
    
    Tree -->|"Apply(ParseDir)"| Visit["ParseDir.Visit()"]
    
    Visit -->|"For each node"| ReadBuf["Read binary from<br/>ExtractPath"]
    
    ReadBuf -->|"SetBuf()"| Hydrate["Hydrated Tree<br/>(with buffers)"]
```

**Parse Workflow**

1. **Read JSON**: Load `summary.json` containing tree structure
2. **Unmarshal**: Use `uefi.UnmarshalFirmware()` to create tree skeleton
3. **Visit Tree**: Apply ParseDir visitor to populate buffers
4. **Read Files**: For each node, read binary from its `ExtractPath`
5. **Set Buffers**: Call `SetBuf()` on each node

**Buffer Loading Logic**

```go
func (v *ParseDir) Visit(f uefi.Firmware) error {
    var fBuf []byte
    
    switch f := f.(type) {
    case *uefi.FirmwareVolume:
        fBuf, err = v.readBuf(f.ExtractPath)
    case *uefi.File:
        fBuf, err = v.readBuf(f.ExtractPath)
    case *uefi.Section:
        fBuf, err = v.readBuf(f.ExtractPath)
    // ... more cases
    }
    
    f.SetBuf(fBuf)
    return f.ApplyChildren(v)
}
```

**Usage Pattern**

Typically paired with Assemble to round-trip firmware:
```
utk rom.bin extract dir/       # Extract + save JSON
# ... modify files in dir/ ...
utk dir/ save modified.rom     # ParseDir + Assemble
```

Sources: [pkg/visitors/parsedir.go:15-97]()

## Creating Custom Visitors

### Implementation Template

```mermaid
flowchart TB
    Define["1. Define Visitor Struct"]
    Implement["2. Implement Visitor Interface"]
    Register["3. Register CLI Command"]
    
    Define --> Implement
    Implement --> Register
    
    Implement -->|Required| RunMethod["Run(Firmware) error"]
    Implement -->|Required| VisitMethod["Visit(Firmware) error"]
    
    RunMethod -.->|Setup| Init["Initialize state"]
    RunMethod -.->|Execute| CallApply["Call f.Apply(v)"]
    RunMethod -.->|Teardown| Cleanup["Cleanup/output"]
    
    VisitMethod -.->|Switch| TypeSwitch["switch f := f.(type)"]
    TypeSwitch -.->|Process| HandleTypes["Handle specific types"]
    HandleTypes -.->|Recurse| ApplyChildren["f.ApplyChildren(v)"]
```

**Minimal Visitor Implementation**

```go
package visitors

import "github.com/linuxboot/fiano/pkg/uefi"

// MyVisitor does something to firmware
type MyVisitor struct {
    // State fields
    OutputPath string
}

// Run initializes the visitor and calls Apply
func (v *MyVisitor) Run(f uefi.Firmware) error {
    // Setup phase
    
    // Execute visitor
    if err := f.Apply(v); err != nil {
        return err
    }
    
    // Teardown phase
    return nil
}

// Visit processes each firmware node
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    
    case *uefi.File:
        // Process files
        // ...
        return f.ApplyChildren(v)
    
    case *uefi.Section:
        // Process sections
        // ...
        return f.ApplyChildren(v)
    
    default:
        // Default: recurse to children
        return f.ApplyChildren(v)
    }
}

// Register the visitor for CLI use
func init() {
    RegisterCLI("mycommand", "description of what it does", 1,
        func(args []string) (uefi.Visitor, error) {
            return &MyVisitor{
                OutputPath: args[0],
            }, nil
        })
}
```

**Visitor State Management**

When recursing, create a copy if you need independent state per subtree:

```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.FirmwareVolume:
        // Create a copy with modified state
        v2 := *v
        v2.Depth++
        v2.CurrentPath = filepath.Join(v.CurrentPath, "subdir")
        
        // Process with modified state
        return f.ApplyChildren(&v2)
    
    default:
        return f.ApplyChildren(v)
    }
}
```

Sources: [pkg/visitors/table.go:18-202](), [pkg/visitors/extract.go:22-178]()

### Type Switching Patterns

**Basic Type Switch**

```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.FlashImage:
        // Handle flash image
    case *uefi.FirmwareVolume:
        // Handle firmware volume
    case *uefi.File:
        // Handle file
    case *uefi.Section:
        // Handle section
    default:
        // Handle unknown types
    }
    return f.ApplyChildren(v)
}
```

**Conditional Recursion**

```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.File:
        if shouldProcessFile(f) {
            process(f)
            return f.ApplyChildren(v)  // Recurse
        }
        return nil  // Skip subtree
    
    default:
        return f.ApplyChildren(v)
    }
}
```

**Early Termination**

```go
func (v *FindVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.File:
        if matches(f, v.Pattern) {
            v.Found = append(v.Found, f)
            if v.First {
                return nil  // Stop traversal
            }
        }
    }
    return f.ApplyChildren(v)
}
```

Sources: [pkg/visitors/table.go:36-80]()

## Integration Examples

### Command-Line Pipeline

```mermaid
flowchart LR
    Input["Input:<br/>firmware.rom"]
    
    Parse["uefi.Parse()"]
    
    Input --> Parse
    
    Parse --> V1["Visitor 1:<br/>Find 'Shell'"]
    V1 --> V2["Visitor 2:<br/>Remove 'DxeCore'"]
    V2 --> V3["Visitor 3:<br/>Assemble"]
    V3 --> V4["Visitor 4:<br/>Save to disk"]
    
    V4 --> Output["Output:<br/>modified.rom"]
```

**Example: Complex Modification Pipeline**

```bash
utk firmware.rom \
  find Shell \
  remove DxeCore \
  replace_pe32 Shell linux.efi \
  validate \
  save modified.rom
```

This executes visitors in sequence:
1. `find`: Locates files matching "Shell"
2. `remove`: Removes files matching "DxeCore"
3. `replace_pe32`: Replaces PE32 section in "Shell" with `linux.efi`
4. `validate`: Checks integrity of modified tree
5. `save`: Assembles and writes to `modified.rom`

Sources: [pkg/utk/utk.go:16-59](), [pkg/visitors/cli.go:68-76](), [cmds/utk/utk.go:29-56]()

### Programmatic Usage

```go
package main

import (
    "os"
    "github.com/linuxboot/fiano/pkg/uefi"
    "github.com/linuxboot/fiano/pkg/visitors"
)

func main() {
    // Load firmware
    image, _ := os.ReadFile("firmware.rom")
    parsedRoot, _ := uefi.Parse(image)
    
    // Create visitors
    table := &visitors.Table{Layout: true}
    validate := &visitors.Validate{}
    
    // Execute visitors
    _ = table.Run(parsedRoot)
    _ = validate.Run(parsedRoot)
    
    // Check validation results
    if len(validate.Errors) > 0 {
        // Handle errors
    }
}
```

Sources: [integration/utk_test.go:155-174]()

### Round-Trip Pattern

```mermaid
flowchart TB
    Original["Original ROM"]
    
    Parse1["Parse Binary"]
    Original --> Parse1
    
    Parse1 --> Tree1["Firmware Tree"]
    
    Tree1 --> Extract["Extract Visitor"]
    Extract --> Dir["Directory + JSON"]
    
    Dir --> ParseDir["ParseDir Visitor"]
    ParseDir --> Tree2["Reconstructed Tree"]
    
    Tree2 --> Assemble["Assemble Visitor"]
    Assemble --> Binary["Binary Image"]
    
    Binary --> Parse2["Parse Binary"]
    Parse2 --> Tree3["Firmware Tree"]
    
    Tree1 -.->|"Should Equal"| Tree3
```

**Testing Round-Trip Integrity**

```go
// Extract
extract := &visitors.Extract{BasePath: "dir1"}
extract.Run(parsedRoot)

// Assemble from directory
pd := visitors.ParseDir{BasePath: "dir1"}
reconstructed, _ := pd.Parse()
assemble := visitors.Assemble{}
assemble.Run(reconstructed)

// Extract again
extract2 := &visitors.Extract{BasePath: "dir2"}
extract2.Run(reconstructed)

// Compare directories
// dir1 and dir2 should be identical
```

Sources: [integration/utk_test.go:47-133]()

---

