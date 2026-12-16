<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 9 Emulator Data Import · fetched 2026-11-16 -->

# Emulator Data Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs](Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs)
- [Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs](Diz.Controllers/Diz.Controllers/src/controllers/StartFormController.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs)
- [Diz.Core/util/WorkerTaskManager.cs](Diz.Core/util/WorkerTaskManager.cs)
- [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs](Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs)
- [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs](Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs)
- [Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs](Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs)
- [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs](Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs)
- [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs](Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs)
- [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Stats.cs](Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Stats.cs)
- [Diz.Test/Tests/TracelogTests/TraceLogTests.cs](Diz.Test/Tests/TracelogTests/TraceLogTests.cs)

</details>



## Purpose and Scope

This page documents the systems for importing runtime execution data from external emulators into an open DiztinGUIsh project. Imported data annotates `RomByte` entries with execution-observed CPU state (flags, register values, opcode/operand markers).

Three distinct import sources are supported: bsnes real-time TCP trace capture, bsnes offline trace log files (text and binary), bsnes usage maps, and BizHawk Code/Data Logs (CDL). For background on the data model being modified, see the Core Data Model page ([3]()) and ROM byte flags ([3.2]()). For the controller layer that triggers these imports, see Application Controllers ([7]()).

---

## Import Source Overview

| Source | Format | Entry Point | Underlying Importer |
|---|---|---|---|
| BizHawk CDL file | Binary CDL | `ImportBizHawkCdl()` | `BizHawkCdlImporter` |
| bsnes usage map file | Raw byte array | `ImportBsnesUsageMap()` | `BsnesUsageMapImporter` |
| bsnes trace log (text) | Text lines | `ImportBsnesTraceLogs()` | `BsnesTraceLogImporter` |
| bsnes trace log (binary file) | Binary packets | `ImportBsnesTraceLogsBinary()` | `BsnesTraceLogImporter` |
| bsnes real-time (TCP) | Compressed TCP stream | `BsnesTraceLogCaptureController` | `BsnesTraceLogImporter` |

All paths ultimately write to an `ISnesData` instance that wraps the active project's `Data` object.

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-352](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:90-95]()

---

## ITraceLogImporters Interface

`ITraceLogImporters` is the public contract surface for trace/CDL imports, extended by `IProjectController`:

```
IProjectController : ITraceLogImporters, IFixInstructionUtils, IDataUtilities
```

```csharp
interface ITraceLogImporters {
    void ImportBizHawkCdl(string filename);
    long ImportBsnesUsageMap(string fileName);
    long ImportBsnesTraceLogs(string[] fileNames);
}
```

`ImportBsnesTraceLogsBinary` and live TCP capture are implemented directly on `ProjectController` but are not part of this interface.

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:90-95](), [Diz.Controllers/Diz.Controllers/src/interfaces/IControllers.cs:25-29]()

---

## Import Paths Diagram

**All import entry points and their downstream classes**

```mermaid
flowchart TD
    PC["ProjectController"]

    subgraph Iface["ITraceLogImporters"]
        M1["ImportBizHawkCdl()"]
        M2["ImportBsnesUsageMap()"]
        M3["ImportBsnesTraceLogs()"]
    end

    M4["ImportBsnesTraceLogsBinary()"]
    M5["BsnesTraceLogCaptureController\n(live TCP)"]

    PC --> M1
    PC --> M2
    PC --> M3
    PC --> M4
    PC --> M5

    M1 --> BHC["BizHawkCdlImporter.Import()"]
    M2 --> BUM["BsnesUsageMapImporter"]
    M3 --> BTLI_T["BsnesTraceLogImporter\nImportTraceLogLine()"]
    M4 --> BTLI_B["BsnesTraceLogImporter\nImportTraceLogLineBinary()"]
    M5 --> BTLC["BsnesImportStreamProcessor\n+ WorkerTaskManager"]
    BTLC --> BTLI_B

    BHC --> ISnesData["ISnesData"]
    BUM --> ISnesData
    BTLI_T --> ISnesData
    BTLI_B --> ISnesData
```

Sources: [Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-352]()

---

## bsnes Real-Time TCP Capture

### Overview

`BsnesTraceLogCaptureController` connects to a running bsnes instance on localhost TCP port `27015` and processes a continuous compressed stream of CPU execution trace data. It is designed for very high throughput: even a few seconds of SNES execution can produce over 1 GB of uncompressed trace data.

### TCP Connection

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:69-90]()

`OpenNetworkStream()` resolves `localhost` via DNS (rather than `IPAddress.Loopback`, which can resolve inconsistently) and opens a `TcpClient` on port `27015`. The resulting `NetworkStream` is passed directly into the stream processor.

### Compressed Stream Packet Format

Each packet arriving over TCP has the following layout, read by `BsnesImportStreamProcessor.ReadPacketFromStream()`:

| Offset | Size | Content |
|---|---|---|
| 0 | 1 byte | Marker byte `'Z'` (0x5A) |
| 1 | 4 bytes | `UncompressedSize` (int32) |
| 5 | 4 bytes | `CompressedSize` (int32) |
| 9 | N bytes | gzip-compressed trace data |

The compressed payload is decompressed using `InflaterInputStream` from SharpZipLib into a pre-allocated `UncompressedBuffer`. After decompression, the buffer contains a sequence of individual SNES trace items.

### Uncompressed Item Format

Each item in the decompressed buffer begins with a 2-byte header:

| Offset | Size | Content |
|---|---|---|
| 0 | 1 byte | `workItemId`: `0xEE` = abridged (8 bytes), `0xEF` = full (21 bytes) |
| 1 | 1 byte | `workItemLen`: length of following data |
| 2 | N bytes | Trace data (see binary format table below) |

Sources: [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:57-76](), [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:136-205](), [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:343-364]()

### Processing Pipeline

**Real-time TCP capture data flow**

```mermaid
flowchart TD
    A["BsnesTraceLogCaptureController.Run()"]
    A --> B["OpenNetworkStream(port=27015)"]
    B --> C["BsnesImportStreamProcessor\n.GetCompressedWorkItems()"]
    C -->|"WorkItemDecompressSnesTraces\n(from ObjPool)"| D["CaptureSettings\nstamped at queue time"]
    D --> E["WorkerTaskManager.Run()\ncompressedWorkersLimit=4"]
    E --> F["ProcessCompressedSnesTracesWorkItem()"]
    F --> G["DecompressWorkItem()\nInflaterInputStream"]
    G --> H["CreateSnesTraceWorkQueues()\n6000 items per partition"]
    H -->|"WorkItemSnesTrace linked lists"| I["DispatchWorkersForSnesTraceProcessing()\nuncompressedWorkersLimit=4"]
    I --> J["ProcessWorkItemsLinkedList()"]
    J --> K["BsnesTraceLogImporter\n.ImportTraceLogLineBinary()"]
    K --> L["ConsumeAndFreeTraceData()"]
    L --> M["ModificationData\n.ApplyModificationIfNeeded()"]
    M --> N["ISnesData RomBytes"]
    F -->|"all workers done"| O["CopyTempGeneratedComments\nIntoMainSnesData()"]
    O --> N
```

Sources: [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:44-59](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:137-183](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:185-222](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:271-331]()

### Concurrency and Throttling

Two `SemaphoreSlim` instances limit parallel task counts independently:

| Semaphore | Limit | Purpose |
|---|---|---|
| `compressedWorkersLimit` | 4 | Concurrent decompression tasks |
| `uncompressedWorkersLimit` | 4 | Concurrent trace-processing worker tasks |

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:115-116]()

The work queue partitioner splits each decompressed buffer into linked lists of up to `6000` items, each handled by a separate worker task. This balances task granularity against task-creation overhead. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:282]()

`WorkerTaskManager` manages the underlying `Task` pool. A synchronous reference implementation `WorkerTaskManagerSynchronous` exists for testing. [Diz.Core/util/WorkerTaskManager.cs:9-136]()

### ObjPool and Memory Allocation

Both `WorkItemDecompressSnesTraces` and `WorkItemSnesTrace` are obtained from `ObjPool<T>` instances rather than allocated fresh per packet. `ObjPool<T>` is backed by a `ConcurrentStack<T>` and requires items to extend `PoolItem`.

```
ObjPool<T>.Get()    -> pops from ConcurrentStack or allocates new T
ObjPool<T>.Return() -> pushes back onto stack, sets item = null
```

Large byte buffers inside work items (`CompressedBuffer`, `UncompressedBuffer`) are intentionally retained across pool returns to avoid repeated allocation. [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:15-53](), [Diz.Import/src/bsnes/tracelog/BSNESImportStreamProcessor.cs:95-107]()

### TraceLogCaptureSettings

`TraceLogCaptureSettings` is a struct that controls what the importer does with each traced instruction during live capture:

| Field | Type | Effect |
|---|---|---|
| `CaptureLabelsOnly` | `bool` | Skip `RomByte` flag updates; only process comments |
| `AddTracelogLabel` | `bool` | Write a `TLC:`-prefixed comment at each traced address |
| `CommentTextToAdd` | `string` | Text embedded after `TLC:` in generated comments |
| `RemoveTracelogLabels` | `bool` | Queue removal of any existing `TLC:` comments |

Settings are copied onto each `WorkItemDecompressSnesTraces` at the moment the packet is queued — not when it is processed — so that mid-capture setting changes do not affect in-flight packets. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:151-155](), [Diz.Import/src/bsnes/tracelog/BSNESTraceLogCapture.cs:119-133]()

---

## BsnesTraceLogImporter — Parsing and Application

`BsnesTraceLogImporter` handles both text and binary trace log formats and is the single class responsible for writing parsed data into `ISnesData`. It is safe to call from multiple threads concurrently.

### Binary Trace Format (Abridged, 8 bytes)

Parsed by `ParseBinary()` with `abridgedFormat = true`:

| Offset | Size | Field |
|---|---|---|
| 0–2 | 3 bytes | SNES address |
| 3 | 1 byte | Opcode byte length (1–4) |
| 4–5 | 2 bytes | Direct Page register |
| 6 | 1 byte | Data Bank register |
| 7 | 1 byte | CPU flags (bit 4 = X flag, bit 5 = M flag) |

The full (non-abridged) format is 21 bytes and additionally contains the A, X, Y, S registers and emulation mode flag, though these are skipped during parsing.

Sources: [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs:89-160]()

### Text Trace Format

`ImportTraceLogLine()` handles text-format trace logs. Lines must be at least 80 characters in the fixed bsnes trace format:

```
028cde rep #$30               A:0004 X:0000 Y:0004 S:1fdd D:0000 DB:02 nvMxdiZC V:133 H: 654 F:36
```

Column positions are located by scanning the first line and cached in `CachedTraceLineTextIndex`. Subsequent lines at the same length reuse the cached indices rather than re-scanning. Fields extracted:

| Field | Index Source |
|---|---|
| SNES address | Fixed: column 0, 6 hex chars |
| Direct Page (`D`) | `CachedTraceLineTextIndex.D` |
| Data Bank (`DB`) | `CachedTraceLineTextIndex.Db` |
| X flag | `CachedTraceLineTextIndex.FX`: `'X'` or `'B'` = 8-bit |
| M flag | `CachedTraceLineTextIndex.FM`: `'M'` or `'1'` = 8-bit |

Sources: [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs:55-87](), [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Parsers.cs:27-35]()

### ModificationData and Writing to ISnesData

`ModificationData` (also a pooled `PoolItem`) carries parsed state from a single traced instruction through to the `RomByte` update. It extends `PoolItem` and is managed by a dedicated `ObjPool<ModificationData>`.

**Fields written to `IRomByte` via `ModificationData.ApplyModificationIfNeeded()`**

```mermaid
flowchart LR
    ParseBinary["ParseBinary()\nor ParseTextLine()"] -->|"fills"| MD["ModificationData"]

    subgraph MDFields["ModificationData fields"]
        F1["SnesAddress"]
        F2["DirectPage"]
        F3["DataBank"]
        F4["XFlagSet"]
        F5["MFlagSet"]
        F6["FlagType\n(Opcode / Operand)"]
    end

    MD --> MDFields

    MDFields -->|"ApplyModificationIfNeeded()\nwrite lock"| RB["IRomByte"]

    subgraph RBFields["IRomByte fields set"]
        R1["TypeFlag"]
        R2["DirectPage"]
        R3["DataBank"]
        R4["XFlag"]
        R5["MFlag"]
    end

    RB --> RBFields
```

`ApplyModificationIfNeeded` uses a `ReaderWriterLockSlim` upgradeable read lock: it first compares all fields to existing values under a read lock, and only upgrades to a write lock if any field has actually changed. This avoids unnecessary write contention. [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs:63-76]()

### Opcode and Operand Traversal

`ConsumeAndFreeTraceData()` traverses from the traced opcode address forward through its operands. For each byte in the instruction:

1. Convert SNES address to PC offset via `ConvertSnesToPc()`
2. Reject non-ROM addresses (RAM execution, I/O, etc.)
3. Assign `FlagType.Opcode` for offset 0, `FlagType.Operand` for offsets 1–3
4. Call `modData.ApplyModificationIfNeeded(romByte)` under the per-byte lock
5. Advance to the next SNES address

If `instructionByteLen` is not provided (text format), the loop stops at the first byte not already marked as `Operand` — a conservative safe-stop heuristic. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:35-88]()

---

## Comment Buffering

Writing directly to `snesData.Data.Comments` during high-throughput capture is too slow because the underlying `SortedDictionary` requires locking. Instead, `BsnesTraceLogImporter` accumulates generated comments in a `ConcurrentDictionary<int, string>`:

```csharp
private ConcurrentDictionary<int, string> tracelogCommentsGenerated = new();
```

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:15-16]()

`UpdateTracelogComments()` writes to this dictionary during processing. The special sentinel value `"XX*-remove-*XX"` marks a key for deletion rather than insertion. [Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:95-112]()

`CopyTempGeneratedCommentsIntoMainSnesData()` is called once after all workers complete. It merges the temporary dictionary into `snesData.Data.Comments` with these rules:

- A comment at a given address is only overwritten if the existing value starts with `"TLC:"` (i.e., a prior tracelog comment). User-defined comments are never overwritten.
- Keys with value `"XX*-remove-*XX"` cause the existing comment to be deleted.

[Diz.Import/src/bsnes/tracelog/BSNESTraceLogImporter.cs:205-239]()

---

## Offline File Import (bsnes Trace Logs)

### Text Format

`ProjectController.ImportBsnesTraceLogs()` uses a `LargeFileReaderProgressController` (retrieved via `IControllerFactory`) to read potentially multi-gigabyte text trace log files line by line. Each line is passed to `BsnesTraceLogImporter.ImportTraceLogLine()`.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:310-330]()

### Binary Format

`ProjectController.ImportBsnesTraceLogsBinary()` reads binary trace files in 22-byte chunks and passes each buffer directly to `ImportTraceLogLineBinary()` with `abridgedFormat = true`. After all files are processed, it calls `CopyTempGeneratedCommentsIntoMainSnesData()` to flush buffered comments.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:332-352]()

---

## bsnes Usage Map Import

`ProjectController.ImportBsnesUsageMap()` reads the entire usage map file as a raw byte array and passes it to `BsnesUsageMapImporter`. After import, it automatically runs `FixMisalignedFlags()` and `RescanForInOut()` to clean up any flag misalignments introduced. The `BsnesUsageMapImportOnlyChangedUnmarked` project setting controls whether only previously-unreached bytes are updated.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:281-308]()

---

## BizHawk CDL Import

`ProjectController.ImportBizHawkCdl()` delegates directly to the static method `BizHawkCdlImporter.Import(filename, snesData)`. No special post-processing is run. A `ProjectChangedEvent` with type `Imported` is fired on completion.

[Diz.Controllers/Diz.Controllers/src/controllers/ProjectController.cs:147-157]()

---

## Import Statistics

`BsnesTraceLogImporter` tracks modification counts in a thread-safe `Stats` struct, protected by a `ReaderWriterLockSlim`. `CurrentStats` returns a copy of the struct (value semantics) to avoid requiring external locking.

| Field | Meaning |
|---|---|
| `NumRomBytesAnalyzed` | Total byte positions examined |
| `NumRomBytesModified` | Bytes where at least one field changed |
| `NumMarksModified` | `TypeFlag` changes |
| `NumDbModified` | `DataBank` changes |
| `NumDpModified` | `DirectPage` changes |
| `NumXFlagsModified` | X flag changes |
| `NumMFlagsModified` | M flag changes |
| `NumCommentsMarked` | Entries in `tracelogCommentsGenerated` |

Sources: [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.Stats.cs:5-47](), [Diz.Import/src/bsnes/tracelog/BsnesTraceLogImporter.ModificationsList.cs:82-104]()

---

