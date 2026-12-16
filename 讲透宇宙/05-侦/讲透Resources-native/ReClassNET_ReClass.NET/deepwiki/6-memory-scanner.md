<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 6 Memory Scanner · fetched 2026-11-16 -->

# Memory Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/ByteMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs](ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/LongMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/RegexStringMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs](ReClass.NET/MemoryScanner/Comparer/ShortMemoryComparer.cs)
- [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs](ReClass.NET/MemoryScanner/ComplexScannerWorker.cs)
- [ReClass.NET/MemoryScanner/ScanResult.cs](ReClass.NET/MemoryScanner/ScanResult.cs)
- [ReClass.NET/MemoryScanner/ScanResultStore.cs](ReClass.NET/MemoryScanner/ScanResultStore.cs)
- [ReClass.NET/MemoryScanner/ScanValueType.cs](ReClass.NET/MemoryScanner/ScanValueType.cs)
- [ReClass.NET/MemoryScanner/Scanner.cs](ReClass.NET/MemoryScanner/Scanner.cs)
- [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs](ReClass.NET/MemoryScanner/SimpleScannerWorker.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/ByteMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/ByteMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/FloatMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/FloatMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/IntegerMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/IntegerMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/LongMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/LongMemoryComparerTest.cs)
- [ReClass.NET_Tests/MemoryScanner/Comparer/ShortMemoryComparerTest.cs](ReClass.NET_Tests/MemoryScanner/Comparer/ShortMemoryComparerTest.cs)

</details>



This page provides an overview of the memory scanning subsystem in ReClass.NET: the concepts, data types, and component roles involved. For details on the `Scanner` class, `ScanResultStore`, and worker internals, see [Scanner Core](#6.1). For comparer interface definitions and all concrete comparer implementations, see [Memory Comparers](#6.2). The UI layer that drives this subsystem is documented in [Memory Scanner UI](#4.4).

---

## Purpose

The memory scanner allows the user to locate values of interest inside a target process's address space. It supports two distinct scan phases:

- **First scan** — searches all eligible memory sections for values matching a given criterion.
- **Next scan** — refines a previous result set by re-reading only the addresses that survived earlier rounds and checking them against a (potentially different) criterion.

Results are collected into a `ScanResultStore` which transparently switches from in-memory storage to file-backed storage when the result count exceeds 10,000,000 entries.

---

## Supported Value Types

The `ScanValueType` enum ([ReClass.NET/MemoryScanner/ScanValueType.cs:1-26]()) defines all types that the scanner can search for.

| `ScanValueType` | Description | Size |
|---|---|---|
| `Byte` | Unsigned 8-bit integer | 1 byte |
| `Short` | Signed 16-bit integer | 2 bytes |
| `Integer` | Signed 32-bit integer | 4 bytes |
| `Long` | Signed 64-bit integer | 8 bytes |
| `Float` | IEEE 754 single-precision float | 4 bytes |
| `Double` | IEEE 754 double-precision float | 8 bytes |
| `ArrayOfBytes` | Arbitrary byte pattern | variable |
| `String` | UTF-8 or UTF-16 text | variable |
| `Regex` | Regular expression over text | variable |

Sources: [ReClass.NET/MemoryScanner/ScanValueType.cs:1-26]()

---

## Comparison Types

The `ScanCompareType` enum defines how a memory value is evaluated against the search criterion. Some compare types are only meaningful in a next scan, because they reference the **previous** value at that address.

| `ScanCompareType` | First Scan | Next Scan | Notes |
|---|:---:|:---:|---|
| `Equal` | ✓ | ✓ | |
| `NotEqual` | ✓ | ✓ | |
| `GreaterThan` | ✓ | ✓ | |
| `GreaterThanOrEqual` | ✓ | ✓ | |
| `LessThan` | ✓ | ✓ | |
| `LessThanOrEqual` | ✓ | ✓ | |
| `Between` | ✓ | ✓ | Requires two bound values (Value1, Value2) |
| `BetweenOrEqual` | ✓ | ✓ | |
| `Unknown` | ✓ | — | Matches everything; used for initial unknown scans |
| `Changed` | — | ✓ | Value differs from previous scan |
| `NotChanged` | — | ✓ | Value is same as previous scan |
| `Increased` | — | ✓ | Value is strictly greater than previous |
| `IncreasedOrEqual` | — | ✓ | Value is greater than or equal to previous |
| `Decreased` | — | ✓ | Value is strictly less than previous |
| `DecreasedOrEqual` | — | ✓ | Value is less than or equal to previous |

Sources: [ReClass.NET/MemoryScanner/Comparer/IntegerMemoryComparer.cs:31-82](), [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:48-104]()

---

## Floating-Point Rounding

For `Float` and `Double` scans, the `ScanRoundMode` enum controls how equality is judged:

| `ScanRoundMode` | Behaviour |
|---|---|
| `Strict` | Rounds the candidate to N significant digits and compares with the rounded target |
| `Normal` | Accepts any value within ±1/10^N of the target |
| `Truncate` | Truncates both values to integer and compares |

Sources: [ReClass.NET/MemoryScanner/Comparer/FloatMemoryComparer.cs:39-46](), [ReClass.NET/MemoryScanner/Comparer/DoubleMemoryComparer.cs:39-46]()

---

## Component Architecture

**High-level component diagram**

```mermaid
flowchart TD
    UI["ScannerForm (UI)"]
    Settings["ScanSettings"]
    Scanner["Scanner"]
    Comparer["IScanComparer\n(ISimpleScanComparer / IComplexScanComparer)"]
    Worker["IScannerWorker\n(SimpleScannerWorker / ComplexScannerWorker)"]
    Store["ScanResultStore"]
    Block["ScanResultBlock"]
    Process["RemoteProcess"]
    Sections["Memory Sections"]

    UI --> Scanner
    UI --> Settings
    Scanner --> Settings
    Scanner --> Comparer
    Scanner --> Worker
    Scanner --> Store
    Scanner --> Process
    Process --> Sections
    Worker --> Comparer
    Store --> Block
```

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:1-417](), [ReClass.NET/MemoryScanner/ScanResultStore.cs:1-272]()

---

## Scan Result Types

`ScanResult` is an abstract base class. Each `ScanValueType` has a concrete subclass that carries the matched value and the address offset within its block.

**ScanResult class hierarchy**

```mermaid
classDiagram
    class ScanResult {
        +ValueType ScanValueType
        +Address IntPtr
        +ValueSize int
        +Clone() ScanResult
    }
    class ByteScanResult { +Value byte }
    class ShortScanResult { +Value short }
    class IntegerScanResult { +Value int }
    class LongScanResult { +Value long }
    class FloatScanResult { +Value float }
    class DoubleScanResult { +Value double }
    class ArrayOfBytesScanResult { +Value byte[] }
    class StringScanResult { +Value string\n+Encoding Encoding }
    class RegexStringScanResult { }

    ScanResult <|-- ByteScanResult
    ScanResult <|-- ShortScanResult
    ScanResult <|-- IntegerScanResult
    ScanResult <|-- LongScanResult
    ScanResult <|-- FloatScanResult
    ScanResult <|-- DoubleScanResult
    ScanResult <|-- ArrayOfBytesScanResult
    ScanResult <|-- StringScanResult
    StringScanResult <|-- RegexStringScanResult
```

Sources: [ReClass.NET/MemoryScanner/ScanResult.cs:1-315]()

---

## Comparer and Worker Hierarchy

The scanner separates **what to search for** (comparers) from **how to iterate** (workers).

**Comparer interfaces and concrete implementations**

```mermaid
classDiagram
    class IScanComparer {
        +CompareType ScanCompareType
        +ValueSize int
    }
    class ISimpleScanComparer {
        +Compare(data, index, result) bool
        +Compare(data, index, previous, result) bool
    }
    class IComplexScanComparer {
        +Compare(data, size) IEnumerable~ScanResult~
        +CompareWithPrevious(data, size, previous, result) bool
    }
    class ByteMemoryComparer
    class ShortMemoryComparer
    class IntegerMemoryComparer
    class LongMemoryComparer
    class FloatMemoryComparer
    class DoubleMemoryComparer
    class RegexStringMemoryComparer

    IScanComparer <|-- ISimpleScanComparer
    IScanComparer <|-- IComplexScanComparer
    ISimpleScanComparer <|-- ByteMemoryComparer
    ISimpleScanComparer <|-- ShortMemoryComparer
    ISimpleScanComparer <|-- IntegerMemoryComparer
    ISimpleScanComparer <|-- LongMemoryComparer
    ISimpleScanComparer <|-- FloatMemoryComparer
    ISimpleScanComparer <|-- DoubleMemoryComparer
    IComplexScanComparer <|-- RegexStringMemoryComparer
```

```mermaid
classDiagram
    class IScannerWorker {
        +Search(data, count, ct) IList~ScanResult~
        +Search(data, count, previousResults, ct) IList~ScanResult~
    }
    class SimpleScannerWorker {
        -settings ScanSettings
        -comparer ISimpleScanComparer
    }
    class ComplexScannerWorker {
        -settings ScanSettings
        -comparer IComplexScanComparer
    }

    IScannerWorker <|-- SimpleScannerWorker
    IScannerWorker <|-- ComplexScannerWorker
```

The `Scanner.CreateWorker` factory ([ReClass.NET/MemoryScanner/Scanner.cs:403-415]()) inspects the comparer type and instantiates the appropriate worker.

Sources: [ReClass.NET/MemoryScanner/Comparer/IComplexScanComparer.cs:1-26](), [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:1-80](), [ReClass.NET/MemoryScanner/ComplexScannerWorker.cs:1-55]()

---

## First Scan vs Next Scan

**Scan execution flow**

```mermaid
flowchart TD
    A["Scanner.Search(comparer, progress, ct)"]
    B{"isFirstScan?"}
    C["FirstScan()"]
    D["NextScan()"]

    E["GetSearchableSections()\nFilter by ScanSettings"]
    F["ConsolidateSections()\nMerge adjacent sections"]
    G["Parallel.ForEach(regions)\nRead + Search + Store"]

    H["Parallel.ForEach(\nCurrentStore.GetResultBlocks())"]
    I["Read memory at block.Start\nSearch with previous results"]

    J["ScanResultStore.AddBlock()"]
    K["ScanResultStore.Finish()"]
    L["stores.Enqueue(newStore)"]

    A --> B
    B -->|yes| C
    B -->|no| D
    C --> E --> F --> G --> J --> K --> L
    D --> H --> I --> J
```

### Section Filtering

`GetSearchableSections` ([ReClass.NET/MemoryScanner/Scanner.cs:119-166]()) filters `RemoteProcess.Sections` by:

- Address range (`StartAddress` / `StopAddress`)
- Section type flags: `ScanPrivateMemory`, `ScanImageMemory`, `ScanMappedMemory`
- Protection flags: `ScanWritableMemory`, `ScanExecutableMemory`, `ScanCopyOnWriteMemory` — each controlled by a `SettingState` (Yes / No / Ignore)
- Guard pages are always excluded

### Section Consolidation

`ConsolidateSections` ([ReClass.NET/MemoryScanner/Scanner.cs:342-371]()) merges adjacent sections into single contiguous `ConsolidatedMemoryRegion` objects to reduce the number of separate `ReadRemoteMemory` calls and parallel work items.

### Parallelism

Both first and next scans use `Parallel.ForEach`. Each worker thread gets its own `ScannerContext` (containing an `IScannerWorker` instance and a reusable byte buffer). Results from each region or block are collected into `ScanResultBlock` objects and added to the new `ScanResultStore` under a lock.

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:176-335]()

---

## Result Storage

`ScanResultStore` ([ReClass.NET/MemoryScanner/ScanResultStore.cs:1-272]()) manages two storage modes:

| Condition | Mode | Details |
|---|---|---|
| `TotalResultCount ≤ 10,000,000` | `Memory` | `List<ScanResultBlock>` held in RAM |
| `TotalResultCount > 10,000,000` | `File` | Binary temp file at `%TEMP%/ReClass.NET_MemoryScanner_<guid>.tmp` |

When the threshold is crossed mid-scan, all existing in-memory blocks are flushed to the file and the list is cleared. The file is deleted when the store is disposed.

`ScanResultBlock` groups a set of `ScanResult` objects that all fall within a contiguous memory region, defined by `Start` and `End` addresses. Offsets within the block are stored relative to `Start` to keep the per-result `Address` field small.

The `Scanner` maintains a `CircularBuffer<ScanResultStore>` of capacity 3, enabling up to two undo steps via `UndoLastScan` ([ReClass.NET/MemoryScanner/Scanner.cs:95-104]()).

Sources: [ReClass.NET/MemoryScanner/ScanResultStore.cs:22-122](), [ReClass.NET/MemoryScanner/Scanner.cs:40-56]()

---

## ScanSettings Reference

`ScanSettings` is constructed by the UI layer (`ScannerForm`) and passed to `Scanner`. The relevant properties used in section filtering and worker iteration are:

| Property | Type | Effect |
|---|---|---|
| `ValueType` | `ScanValueType` | Determines result class and comparer |
| `StartAddress` | `IntPtr` | Lower bound of scan address range |
| `StopAddress` | `IntPtr` | Upper bound of scan address range |
| `ScanPrivateMemory` | `bool` | Include private sections |
| `ScanImageMemory` | `bool` | Include image-mapped sections |
| `ScanMappedMemory` | `bool` | Include other mapped sections |
| `ScanWritableMemory` | `SettingState` | Filter by writable protection |
| `ScanExecutableMemory` | `SettingState` | Filter by executable protection |
| `ScanCopyOnWriteMemory` | `SettingState` | Filter by copy-on-write protection |
| `FastScanAlignment` | `int` | Step size used by `SimpleScannerWorker` in first scan |

Sources: [ReClass.NET/MemoryScanner/Scanner.cs:119-166](), [ReClass.NET/MemoryScanner/SimpleScannerWorker.cs:23-46]()

---

## Subpages

| Page | Content |
|---|---|
| [Scanner Core](#6.1) | `Scanner`, `ScanResultStore`, `ScanResultBlock`, `IScannerWorker`, `SimpleScannerWorker`, `ComplexScannerWorker` |
| [Memory Comparers](#6.2) | All `IScanComparer` implementations, `ScanCompareType`, `ScanRoundMode`, `EndianBitConverter` usage |

---

