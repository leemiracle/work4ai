<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 7 Writing Assemblies · fetched 2026-11-16 -->

# Writing Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/Writer/MDTable.cs](src/DotNet/Writer/MDTable.cs)
- [src/DotNet/Writer/MDTableWriter.cs](src/DotNet/Writer/MDTableWriter.cs)
- [src/DotNet/Writer/Metadata.cs](src/DotNet/Writer/Metadata.cs)
- [src/DotNet/Writer/ModuleWriter.cs](src/DotNet/Writer/ModuleWriter.cs)
- [src/DotNet/Writer/ModuleWriterBase.cs](src/DotNet/Writer/ModuleWriterBase.cs)
- [src/DotNet/Writer/NativeModuleWriter.cs](src/DotNet/Writer/NativeModuleWriter.cs)
- [src/DotNet/Writer/PEHeaders.cs](src/DotNet/Writer/PEHeaders.cs)
- [src/PE/PEExtensions.cs](src/PE/PEExtensions.cs)

</details>



This page provides an overview of dnlib's assembly writing capabilities, covering how to create, modify, and save .NET assemblies as PE files. For details on the internal architecture of the module writer, see [Module Writer Architecture](#7.1). For metadata serialization details, see [Metadata Serialization](#7.2). For PE file structure generation, see [PE File Generation](#7.3). For PDB file creation, see [PDB File Writing](#7.4).

## Purpose and Scope

The assembly writing system in dnlib takes in-memory metadata representations (from the [Type and Member Definitions](#4) system) and generates valid .NET PE files. This involves:

- Serializing metadata tables and heaps
- Generating PE file structures (headers, sections, data directories)
- Writing method bodies and field data
- Creating strong name signatures
- Generating PDB debug files
- Calculating PE checksums

The writing system supports both creating new PE files from scratch and modifying existing mixed-mode (C++/CLI) assemblies while preserving native code.

---

## Writer Types

dnlib provides two module writer classes that serve different purposes:

### ModuleWriter vs NativeModuleWriter

```mermaid
graph TB
    subgraph "Writer Class Hierarchy"
        ModuleWriterBase["ModuleWriterBase<br/>(abstract base)"]
        ModuleWriter["ModuleWriter<br/>Standard writer"]
        NativeModuleWriter["NativeModuleWriter<br/>Mixed-mode writer"]
        
        ModuleWriterBase --> ModuleWriter
        ModuleWriterBase --> NativeModuleWriter
    end
    
    subgraph "Use Cases"
        NewPE["Creating new PE files<br/>Pure managed assemblies"]
        MixedMode["Modifying mixed-mode<br/>C++/CLI assemblies"]
    end
    
    subgraph "Options"
        MWO["ModuleWriterOptions"]
        NMWO["NativeModuleWriterOptions<br/>+ KeepExtraPEData<br/>+ KeepWin32Resources<br/>+ OptimizeImageSize"]
        
        MWO --> ModuleWriter
        NMWO --> NativeModuleWriter
    end
    
    ModuleWriter --> NewPE
    NativeModuleWriter --> MixedMode
    
    subgraph "Key Differences"
        MW_Creates["Creates all PE structures<br/>from scratch"]
        NMW_Reuses["Reuses original PE image<br/>Preserves native code"]
        
        ModuleWriter -.-> MW_Creates
        NativeModuleWriter -.-> NMW_Reuses
    end
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:539-710](), [src/DotNet/Writer/ModuleWriter.cs:24-144](), [src/DotNet/Writer/NativeModuleWriter.cs:59-189]()

| Writer Class | Purpose | When to Use |
|--------------|---------|-------------|
| `ModuleWriter` | Standard PE file writer | Creating new assemblies or heavily modifying pure managed assemblies |
| `NativeModuleWriter` | Mixed-mode assembly writer | Modifying C++/CLI or other assemblies with native code that must be preserved |

**ModuleWriter** creates an entirely new PE file structure. It generates all sections (`.text`, `.rsrc`, `.reloc`, `.sdata`) from scratch based on the metadata content.

**NativeModuleWriter** reuses the original PE image structure. It reads the original sections, identifies where metadata and .NET resources are located, and attempts to write the new metadata in the old location to minimize file size changes. This is essential for mixed-mode assemblies where native code references must remain valid.

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:22-24](), [src/DotNet/Writer/NativeModuleWriter.cs:55-58]()

---

## Writer Options

Both writers are configured through options classes that control PE header generation, metadata serialization, strong name signing, and PDB creation.

### Options Class Structure

```mermaid
graph LR
    subgraph "Options Hierarchy"
        MWOB["ModuleWriterOptionsBase<br/>(base class)"]
        MWO["ModuleWriterOptions"]
        NMWO["NativeModuleWriterOptions"]
        
        MWOB --> MWO
        MWOB --> NMWO
    end
    
    subgraph "Nested Options"
        PEHeadersOptions["PEHeadersOptions<br/>Machine, TimeDateStamp<br/>Characteristics, Subsystem"]
        Cor20HeaderOptions["Cor20HeaderOptions<br/>Flags, MajorRuntimeVersion<br/>EntryPoint"]
        MetadataOptions["MetadataOptions<br/>Flags, TablesHeapOptions<br/>MetadataHeaderOptions"]
    end
    
    MWOB --> PEHeadersOptions
    MWOB --> Cor20HeaderOptions
    MWOB --> MetadataOptions
    
    subgraph "Strong Name Options"
        StrongNameKey["StrongNameKey<br/>Private key for signing"]
        StrongNamePublicKey["StrongNamePublicKey<br/>Public key override"]
        DelaySign["DelaySign<br/>bool property"]
    end
    
    MWOB --> StrongNameKey
    MWOB --> StrongNamePublicKey
    MWOB --> DelaySign
    
    subgraph "PDB Options"
        WritePdb["WritePdb<br/>bool property"]
        PdbOptions["PdbWriterOptions<br/>Deterministic, PdbChecksum"]
        PdbFileName["PdbFileName<br/>string property"]
    end
    
    MWOB --> WritePdb
    MWOB --> PdbOptions
    MWOB --> PdbFileName
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:145-534](), [src/DotNet/Writer/PEHeaders.cs:12-166]()

### Key Configuration Properties

| Property | Type | Purpose |
|----------|------|---------|
| `PEHeadersOptions` | `PEHeadersOptions` | Configures PE headers (machine type, characteristics, subsystem) |
| `Cor20HeaderOptions` | `Cor20HeaderOptions` | Configures .NET metadata header (runtime version, flags) |
| `MetadataOptions` | `MetadataOptions` | Controls metadata serialization (preserve RIDs, heap offsets) |
| `StrongNameKey` | `StrongNameKey` | Private key for strong name signing |
| `DelaySign` | `bool` | Enable delay signing with public key only |
| `WritePdb` | `bool` | Generate a PDB file |
| `PdbOptions` | `PdbWriterOptions` | PDB generation options (deterministic, checksum) |
| `ShareMethodBodies` | `bool` | Allow multiple methods to share identical method body RVAs |
| `AddCheckSum` | `bool` | Calculate and write PE checksum |

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:192-353]()

### Common Configuration Patterns

The options classes provide initialization methods for common scenarios:

```
// Strong name signing (from ModuleWriterOptionsBase)
void InitializeStrongNameSigning(ModuleDef module, StrongNameKey signatureKey)

// Enhanced strong name signing without key migration
void InitializeEnhancedStrongNameSigning(ModuleDef module, 
    StrongNameKey signatureKey, StrongNamePublicKey signaturePubKey)

// Enhanced strong name signing with key migration
void InitializeEnhancedStrongNameSigning(ModuleDef module,
    StrongNameKey signatureKey, StrongNamePublicKey signaturePubKey,
    StrongNameKey identityKey, StrongNamePublicKey identityPubKey)
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:492-533]()

---

## Writing Process Overview

The module writing process follows a multi-phase pipeline. Understanding this pipeline is essential for using the writer events effectively.

### The 8-Phase Writing Pipeline

```mermaid
graph TD
    Start["Write(Stream/fileName)"] --> Phase1["Phase 1: Initialize<br/>CreateSections, CreateChunks<br/>AddChunksToSections"]
    
    Phase1 --> Event1["Event: PESectionsCreated"]
    Event1 --> Event2["Event: ChunksCreated"]
    Event2 --> Event3["Event: ChunksAddedToSections"]
    
    Event3 --> Phase2["Phase 2: Create Tables<br/>metadata.CreateTables()"]
    
    Phase2 --> Event4["Event: BeginWritePdb"]
    Event4 --> Phase3["Phase 3: Write PDB<br/>WritePdbFile()"]
    Phase3 --> Event5["Event: EndWritePdb"]
    
    Event5 --> Event6["Event: BeginCalculateRvasAndFileOffsets"]
    Event6 --> Phase4["Phase 4: Calculate Offsets<br/>CalculateRvasAndFileOffsets()"]
    Phase4 --> Event7["Event: EndCalculateRvasAndFileOffsets"]
    
    Event7 --> Event8["Event: BeginWriteChunks"]
    Event8 --> Phase5["Phase 5: Write Chunks<br/>WriteChunks()"]
    Phase5 --> Event9["Event: EndWriteChunks"]
    
    Event9 --> Event10["Event: BeginStrongNameSign"]
    Event10 --> Phase6["Phase 6: Strong Name Sign<br/>StrongNameSign()"]
    Phase6 --> Event11["Event: EndStrongNameSign"]
    
    Event11 --> Event12["Event: BeginWritePEChecksum"]
    Event12 --> Phase7["Phase 7: PE Checksum<br/>WriteCheckSum()"]
    Phase7 --> Event13["Event: EndWritePEChecksum"]
    
    Event13 --> Phase8["Phase 8: Finalize<br/>Set stream position"]
    Phase8 --> End["Return image length"]
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:689-705](), [src/DotNet/Writer/ModuleWriter.cs:231-281](), [src/DotNet/Writer/NativeModuleWriter.cs:377-503]()

### Phase Descriptions

| Phase | Purpose | Key Operations |
|-------|---------|----------------|
| **1. Initialize** | Create PE sections and chunks | Allocates sections (`.text`, `.rsrc`, etc.), creates metadata/method body chunks, initializes strong name signature |
| **2. Create Tables** | Populate metadata tables | Assigns RIDs to all types/methods/fields, creates sorted tables (InterfaceImpl, CustomAttribute, etc.) |
| **3. Write PDB** | Generate debug file | Creates Windows PDB or Portable PDB based on `PdbState` |
| **4. Calculate Offsets** | Compute RVAs and file offsets | Assigns `FileOffset` and `RVA` to all chunks, aligns sections |
| **5. Write Chunks** | Serialize all data | Writes PE headers, sections, metadata tables, method bodies, resources |
| **6. Strong Name Sign** | Apply signature | Computes and writes strong name signature if `StrongNameKey` is set |
| **7. PE Checksum** | Calculate PE checksum | Computes optional PE checksum if `AddCheckSum` is true |
| **8. Finalize** | Complete writing | Sets final stream position, returns total image length |

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:146-281]()

---

## Usage Patterns

### Basic Writing Example Structure

The typical pattern for writing an assembly involves:

1. Create or load a `ModuleDef` instance
2. Instantiate a writer (`ModuleWriter` or `NativeModuleWriter`)
3. Configure options
4. Call `Write()` method

**Referenced Code Pattern:**
- Writer instantiation: [src/DotNet/Writer/ModuleWriter.cs:131-143]()
- Options configuration: [src/DotNet/Writer/ModuleWriter.cs:56-59]()
- Write invocation: [src/DotNet/Writer/ModuleWriterBase.cs:660-673](), [src/DotNet/Writer/ModuleWriterBase.cs:689-705]()

### Writing to Different Destinations

```mermaid
graph LR
    Writer["ModuleWriter or<br/>NativeModuleWriter"]
    
    WriteFile["Write(string fileName)"]
    WriteStream["Write(Stream dest)"]
    
    Writer --> WriteFile
    Writer --> WriteStream
    
    WriteFile --> FileStream["Creates FileStream<br/>Truncates existing file"]
    WriteStream --> CustomStream["Writes to provided stream<br/>Stream position used"]
    
    FileStream --> CleanupOnError["Deletes file on error"]
    CustomStream --> NoCleanup["Caller handles stream"]
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:660-683](), [src/DotNet/Writer/ModuleWriterBase.cs:689-705]()

The `Write(string fileName)` overload automatically creates and manages a `FileStream`, deleting the file if writing fails. The `Write(Stream dest)` overload gives full control to the caller.

---

## Events and Extensibility

The writing system provides extensibility through events that fire at specific points in the pipeline. These events allow modification of the PE file during generation.

### Writer Events

```mermaid
graph TB
    subgraph "Event Subscription"
        Options["ModuleWriterOptions"]
        WriterEvent["WriterEvent<br/>event EventHandler2<ModuleWriterEventArgs>"]
        Options --> WriterEvent
    end
    
    subgraph "Event Types (ModuleWriterEvent enum)"
        Begin["Begin - Writing starts"]
        PESectionsCreated["PESectionsCreated - Sections created"]
        ChunksCreated["ChunksCreated - Chunks allocated"]
        ChunksAddedToSections["ChunksAddedToSections - Layout done"]
        BeginWritePdb["BeginWritePdb - Before PDB write"]
        EndWritePdb["EndWritePdb - After PDB write"]
        BeginCalculateRvasAndFileOffsets["BeginCalculateRvasAndFileOffsets"]
        EndCalculateRvasAndFileOffsets["EndCalculateRvasAndFileOffsets"]
        BeginWriteChunks["BeginWriteChunks - Before data write"]
        EndWriteChunks["EndWriteChunks - After data write"]
        BeginStrongNameSign["BeginStrongNameSign"]
        EndStrongNameSign["EndStrongNameSign"]
        BeginWritePEChecksum["BeginWritePEChecksum"]
        EndWritePEChecksum["EndWritePEChecksum"]
        End["End - Writing complete"]
    end
    
    WriterEvent --> Begin
    WriterEvent --> PESectionsCreated
    WriterEvent --> ChunksCreated
    WriterEvent --> ChunksAddedToSections
    WriterEvent --> BeginWritePdb
    WriterEvent --> EndWritePdb
    WriterEvent --> BeginCalculateRvasAndFileOffsets
    WriterEvent --> EndCalculateRvasAndFileOffsets
    WriterEvent --> BeginWriteChunks
    WriterEvent --> EndWriteChunks
    WriterEvent --> BeginStrongNameSign
    WriterEvent --> EndStrongNameSign
    WriterEvent --> BeginWritePEChecksum
    WriterEvent --> EndWritePEChecksum
    WriterEvent --> End
    
    subgraph "Event Args"
        EventArgs["ModuleWriterEventArgs<br/>- Writer (ModuleWriterBase)<br/>- Event (ModuleWriterEvent)"]
    end
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:21-41](), [src/DotNet/Writer/ModuleWriterBase.cs:163-164]()

### Practical Event Usage

Events enable advanced scenarios such as:

- **ChunksCreated**: Add custom chunks to sections before offset calculation
- **BeginCalculateRvasAndFileOffsets**: Modify chunk layout or add sections
- **BeginWriteChunks**: Perform final modifications to chunk data
- **BeginStrongNameSign**: Hook into the signing process

Event handlers receive a `ModuleWriterEventArgs` containing:
- `Writer`: The `ModuleWriterBase` instance (cast to `ModuleWriter` or `NativeModuleWriter`)
- `Event`: The specific `ModuleWriterEvent` enum value

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:21-41]()

### Progress Reporting

In addition to phase events, the writer provides progress updates:

```
// From ModuleWriterOptionsBase
event EventHandler2<ModuleWriterProgressEventArgs> ProgressUpdated

// ModuleWriterProgressEventArgs contains:
// - Writer: ModuleWriterBase
// - Progress: double (0.0 - 1.0)
```

Progress events fire during metadata creation, which is the longest phase for large assemblies.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:44-68](), [src/DotNet/Writer/ModuleWriterBase.cs:169-170]()

---

## Common Scenarios

### Strong Name Signing

Strong name signing requires configuring the `StrongNameKey` property. The writer automatically:

1. Creates a `StrongNameSignature` chunk with appropriate size
2. Adds the signature to the `.text` section
3. Signs the assembly during Phase 6
4. Sets the `StrongNameSigned` flag in the COR20 header

For delay signing, set `DelaySign = true` and provide only the public key in `StrongNamePublicKey`. The signature space is reserved but not populated.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:723-736](), [src/DotNet/Writer/ModuleWriterBase.cs:832-835]()

### Metadata RID Preservation

When modifying an existing assembly (especially with `NativeModuleWriter`), preserving metadata RIDs may be essential. Configure this through `MetadataOptions.Flags`:

```
// Preserve all RIDs
options.MetadataOptions.Flags |= MetadataFlags.PreserveRids;

// Preserve specific table RIDs
options.MetadataOptions.Flags |= MetadataFlags.PreserveTypeDefRids;
options.MetadataOptions.Flags |= MetadataFlags.PreserveMethodRids;
```

This prevents reordering of metadata tables, ensuring tokens remain stable. This is critical for C++/CLI assemblies where native code references managed methods by token.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:39-51]()

### PE Checksum Calculation

To add a valid PE checksum (required for kernel-mode drivers), set:

```
options.AddCheckSum = true;
```

The checksum is calculated during Phase 7 using [src/PE/PEExtensions.cs:18-46](). The writer reads the entire PE file and computes a checksum, then writes it to the optional header.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:281](), [src/PE/PEExtensions.cs:18-29]()

### Win32 Resources

Win32 resources are handled through the `Win32Resources` property. If not set, the writer uses the module's existing resources. To exclude all resources:

```
options.NoWin32Resources = true;
```

Custom resources can be provided by setting the `Win32Resources` property to a `Win32Resources` instance.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:216-230](), [src/DotNet/Writer/ModuleWriter.cs:164-168]()

### Native Module Optimization

`NativeModuleWriter` has a special `OptimizeImageSize` mode that attempts to reuse the old PE layout:

- Method bodies are written to their original RVAs if they still fit
- Metadata is written to the old metadata location if the new metadata fits
- Win32 resources reuse their old location if unchanged
- Debug directory reuses its old location

This minimizes file size changes, which can be important for signed or protected binaries.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:34-51](), [src/DotNet/Writer/NativeModuleWriter.cs:387-419]()

---

## Writer Accessibility Points

### Public Properties on Writers

Both `ModuleWriter` and `NativeModuleWriter` expose various properties for inspection during writing:

| Property | Type | Description |
|----------|------|-------------|
| `Module` | `ModuleDef` | The module being written |
| `TheOptions` | `ModuleWriterOptionsBase` | The options instance |
| `Sections` | `List<PESection>` | All PE sections |
| `TextSection` | `PESection` | The `.text` section |
| `RsrcSection` | `PESection` | The `.rsrc` section (or null) |
| `Constants` | `UniqueChunkList<ByteArrayChunk>` | Field initial values |
| `MethodBodies` | `MethodBodyChunks` | Method body chunks |
| `NetResources` | `NetResources` | .NET resources |
| `Metadata` | `Metadata` | Metadata writer |
| `Win32Resources` | `Win32ResourcesChunk` | Win32 resources (or null) |
| `StrongNameSignature` | `StrongNameSignature` | Strong name signature (or null) |
| `DebugDirectory` | `DebugDirectory` | Debug directory (or null) |

These properties are accessible during event handlers, allowing inspection and modification of the writing process.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:587-644](), [src/DotNet/Writer/ModuleWriter.cs:64-125]()

### Adding Custom Sections

Custom PE sections can be added using the `AddSection()` method:

```
// From event handler or before writing
writer.AddSection(customPESection);
```

The method ensures the relocation section (`.reloc`) remains last, as required by the PE format.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:627-628](), [src/DotNet/Writer/ModuleWriter.cs:70-75]()

---

## Error Handling and Logging

The writing system uses the `ILogger` interface for error reporting. Set the logger on options:

```
options.Logger = customLogger;           // General logger
options.MetadataLogger = metadataLogger; // Metadata-specific logger
```

If no logger is set and an error occurs, a `ModuleWriterException` is thrown. To suppress exceptions, use `DummyLogger.NoThrowInstance`.

The logger receives messages at various verbosity levels during the writing process, useful for debugging metadata issues or tracking down serialization problems.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:177-189]()

---

