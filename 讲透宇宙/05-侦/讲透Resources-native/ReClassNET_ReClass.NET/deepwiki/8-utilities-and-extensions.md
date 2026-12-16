<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 8 Utilities and Extensions · fetched 2026-11-16 -->

# Utilities and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/Extensions/StringExtensions.cs](ReClass.NET/Extensions/StringExtensions.cs)
- [ReClass.NET/Memory/NodeDissector.cs](ReClass.NET/Memory/NodeDissector.cs)
- [ReClass.NET/Nodes/BaseHexCommentNode.cs](ReClass.NET/Nodes/BaseHexCommentNode.cs)
- [ReClass.NET/Nodes/INodeInfoReader.cs](ReClass.NET/Nodes/INodeInfoReader.cs)
- [ReClass.NET/Util/Conversion/BigEndianBitConverter.cs](ReClass.NET/Util/Conversion/BigEndianBitConverter.cs)
- [ReClass.NET/Util/Conversion/EndianBitConverter.cs](ReClass.NET/Util/Conversion/EndianBitConverter.cs)
- [ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs](ReClass.NET/Util/Conversion/LittleEndianBitConverter.cs)
- [ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs](ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs)
- [ReClass.NET/Util/Rtf/RtfBuilder.cs](ReClass.NET/Util/Rtf/RtfBuilder.cs)
- [ReClass.NET_Launcher/App.config](ReClass.NET_Launcher/App.config)
- [ReClass.NET_Launcher/ReClass.NET_Launcher.csproj](ReClass.NET_Launcher/ReClass.NET_Launcher.csproj)
- [ReClass.NET_Tests/Extensions/StringExtensionTest.cs](ReClass.NET_Tests/Extensions/StringExtensionTest.cs)
- [ReClass.NET_Tests/ReClass.NET_Tests.csproj](ReClass.NET_Tests/ReClass.NET_Tests.csproj)
- [ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/BigEndianBitConverterTest.cs)
- [ReClass.NET_Tests/Util/Conversion/EndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/EndianBitConverterTest.cs)
- [ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs](ReClass.NET_Tests/Util/Conversion/LittleEndianBitConverterTest.cs)

</details>



This page provides an overview of the shared utility classes and extension methods that underpin ReClass.NET. These components are consumed broadly across memory interaction, node rendering, code generation, and the scanner. The three subsystems covered in detail on child pages are: the endian-aware bit converter ([EndianBitConverter](#8.1)), the RTF document builder ([RtfBuilder](#8.2)), and the string and LINQ extension methods ([StringExtensions and LinqExtensions](#8.3)).

For UI-specific utilities such as `DpiUtil`, see [Application Startup and Settings](#4.1). For the address expression parser utilities, see [Address Parser](#2.4).

---

## Namespace Organization

Utilities live in two top-level namespaces within the `ReClass.NET` project.

| Namespace | Purpose |
|---|---|
| `ReClassNET.Util` | General-purpose utility classes (conversion, formatting, data structures, path handling) |
| `ReClassNET.Util.Rtf` | RTF document construction (`RtfBuilder`, `RtfFormatWrapper`) |
| `ReClassNET.Util.Conversion` | Endian-aware binary conversion (`EndianBitConverter`, subclasses) |
| `ReClassNET.Extensions` | C# extension methods on built-in and framework types |

```mermaid
graph TD
    A["ReClass.NET project"] --> B["ReClassNET.Util"]
    A --> C["ReClassNET.Extensions"]
    B --> D["ReClassNET.Util.Conversion"]
    B --> E["ReClassNET.Util.Rtf"]
    B --> F["Other utilities"]
    C --> G["StringExtension"]
    C --> H["IntPtrExtensions"]
    C --> I["FloatingPointExtensions"]
    C --> J["ByteExtensions"]
    C --> K["LinqExtensions (Enumerable/List/Dictionary)"]
    D --> L["EndianBitConverter"]
    D --> M["LittleEndianBitConverter"]
    D --> N["BigEndianBitConverter"]
    E --> O["RtfBuilder"]
    E --> P["RtfBuilder.RtfFormatWrapper"]
    F --> Q["CommandLineArgs"]
    F --> R["PathUtil"]
    F --> S["CustomDataMap"]
    F --> T["HexadecimalFormatter"]
    F --> U["CircularBuffer"]
    F --> V["GrowingList"]
    F --> W["DirectedGraph"]
    F --> X["IntPtrComparer"]
    F --> Y["XElementSerializer"]
```

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:1-130]()

---

## Utility Classes

### Conversion: `EndianBitConverter`

[ReClass.NET/Util/Conversion/EndianBitConverter.cs]() defines an abstract `EndianBitConverter` with three static factory singletons:

| Property | Type | Returns |
|---|---|---|
| `EndianBitConverter.Little` | `LittleEndianBitConverter` | Always little-endian |
| `EndianBitConverter.Big` | `BigEndianBitConverter` | Always big-endian |
| `EndianBitConverter.System` | `EndianBitConverter` | Matches host byte order |

Each subclass overrides `FromBytes` and `ToBytes`. A private `Int32FloatUnion` struct (using `StructLayout(LayoutKind.Explicit)`) handles lossless `float`↔`int` reinterpretation for `ToSingle` and `GetBytes(float)`.

`EndianBitConverter` is used primarily by the memory scanner comparers (see [Memory Comparers](#6.2)) when reading multi-byte values from raw scan buffers.

For full API documentation, see [EndianBitConverter](#8.1).

---

### RTF Builder: `RtfBuilder`

[ReClass.NET/Util/Rtf/RtfBuilder.cs]() provides a fluent API for building RTF documents used in the code generation output windows.

Key design points:
- Maintains a `StringBuilder buffer` for the document body.
- Maintains internal `usedColors` (`List<Color>`) and `usedFonts` (`List<string>`) tables. Indices into these tables are written inline as RTF control words.
- The nested `RtfFormatWrapper` class ([ReClass.NET/Util/Rtf/RtfBuilder.RtfFormatWrapper.cs]()) is an `IDisposable` applied inside `Append`. On construction it writes opening formatting control words (`\b`, `\i`, `\cf`, `\highlight`, etc.); on `Dispose` it writes the corresponding closing/reset words.
- `ToString()` assembles the final RTF string by prepending the font table (`{\fonttbl ...}`) and color table (`{\colortbl ...}`) headers before the body buffer.
- `EscapeString` escapes `{`, `}`, `\`, tab characters, and Unicode code points above 255 using `\uN?` notation.

For full API documentation, see [RtfBuilder](#8.2).

---

### String Detection and Manipulation: `StringExtension`

[ReClass.NET/Extensions/StringExtensions.cs]() defines `StringExtension`, a `static` class extending `char`, `string`, and `IEnumerable<byte>`/`IEnumerable<char>`.

**Printability pipeline** — used by `NodeDissector` and `BaseHexCommentNode` to classify raw memory bytes as text:

```mermaid
flowchart LR
    bytes["byte[]"] -->|"InterpretAsSingleByteCharacter()"| chars1["IEnumerable(char) (1-byte)"]
    bytes -->|"InterpretAsDoubleByteCharacter()"| chars2["IEnumerable(char) (2-byte)"]
    chars1 --> threshold["CalculatePrintableDataThreshold()"]
    chars2 --> threshold
    threshold -->|">= 1.0f"| IsPrintableData["IsPrintableData()"]
    threshold -->|">= 0.75f"| IsLikelyPrintableData["IsLikelyPrintableData()"]
```

`CalculatePrintableDataThreshold` counts leading printable characters (defined by `IsPrintable(char)`) and returns the ratio of that prefix to the total sequence length. A null byte stops the printable count.

| Method | Input | Returns |
|---|---|---|
| `IsPrintable(char)` | single `char` | `true` if in `[' ', '~']` or `['\xA1', '\xFF']`, excluding `'\xFFFD'` |
| `InterpretAsSingleByteCharacter` | `IEnumerable<byte>` | `IEnumerable<char>` via `(char)b` |
| `InterpretAsDoubleByteCharacter` | `IEnumerable<byte>` | `IEnumerable<char>` via `Buffer.BlockCopy` |
| `IsPrintableData` | `IEnumerable<char>` | threshold `>= 1.0f` |
| `IsLikelyPrintableData` | `IEnumerable<char>` | threshold `>= 0.75f` |
| `CalculatePrintableDataThreshold` | `IEnumerable<char>` | `float` ratio |
| `LimitLength(string, int)` | `string`, max length | truncated `string` |
| `TryGetHexString(string, out string)` | optional `0x`/`h` prefix | hex digit group or `null` |

`TryGetHexString` uses a compiled `Regex` matching `^(0x|h)?([0-9A-F]+)$` (case-insensitive) and is used in address parsing and file import paths.

For extended documentation including all LINQ extensions, see [String and LINQ Extensions](#8.3).

---

### Other Utility Classes

The following utility classes are present in `ReClassNET.Util` and are referenced from other subsystems. They are not covered at the sub-page level but are described briefly here.

| Class | File pattern | Role |
|---|---|---|
| `CommandLineArgs` | `Util/CommandLineArgs.cs` | Parses and exposes launch arguments; shared with `ReClass.NET_Launcher` |
| `PathUtil` | `Util/PathUtil.cs` | Path normalization helpers; shared with `ReClass.NET_Launcher` |
| `CustomDataMap` | `Util/CustomDataMap.cs` | Plugin-keyed arbitrary data store attached to `ReClassNetProject` |
| `HexadecimalFormatter` | `Util/HexadecimalFormatter.cs` | Formats `IntPtr`/integer values as fixed-width hex strings |
| `IntPtrComparer` | `Util/IntPtrComparer.cs` | `IComparer<IntPtr>` for address sorting |
| `CircularBuffer<T>` | `Util/CircularBuffer.cs` | Fixed-capacity ring buffer |
| `GrowingList<T>` | `Util/GrowingList.cs` | Append-only list with block-based backing store |
| `DirectedGraph<T>` | `Util/DirectedGraph.cs` | Dependency ordering used by `CppCodeGenerator` |
| `XElementSerializer` | `Util/XElementSerializer.cs` | XML serialization helpers for project file I/O |
| `WinUtil` | `Util/WinUtil.cs` | Windows privilege elevation and process utilities; shared with launcher |
| `NumberFormat` | `Util/NumberFormat.cs` | Locale-aware numeric string formatting |
| `BitString` | `Util/BitString.cs` | String-based bit pattern representation used by `BitFieldNode` |

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:88-104](), [ReClass.NET_Launcher/ReClass.NET_Launcher.csproj:76-84]()

---

## Extension Methods Summary

The `ReClassNET.Extensions` namespace contains extension methods on framework types. The table below lists each extension class and its target type.

| Class | Extends | Key operations |
|---|---|---|
| `StringExtension` | `char`, `string`, `IEnumerable<byte/char>` | Printability checks, hex parsing, length limiting |
| `IntPtrExtensions` | `IntPtr`, `UIntPtr` | Null checks, arithmetic, comparison |
| `FloatingPointExtensions` | `float`, `double` | `IsNearlyEqual` epsilon comparison |
| `ByteExtensions` | `byte[]` | Pattern matching (`BytePattern`) |
| `EnumerableExtensions` | `IEnumerable<T>` | Batch operations, `None`, `ForEach` |
| `ListExtensions` | `IList<T>` | Index-based helpers |
| `DictionaryExtensions` | `IDictionary<K,V>` | `GetValueOrDefault` variants |
| `EncodingExtensions` | `Encoding` | Safe string decode with fallback |
| `ColorExtensions` | `Color` | Blending, brightness helpers |
| `PointExtensions` | `Point` | Hit-testing helpers used by `MemoryViewControl` |
| `StringBuilderExtensions` | `StringBuilder` | Conditional append helpers |
| `StringReaderExtensions` | `StringReader` | Line-based parsing helpers |

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:70-81](), [ReClass.NET/Extensions/StringExtensions.cs:1-111]()

---

## Test Project Structure

The `ReClass.NET_Tests` project ([ReClass.NET_Tests/ReClass.NET_Tests.csproj]()) is a standard xUnit test assembly targeting .NET Framework 4.7.2. It references the main `ReClass.NET` project directly and uses **xunit 2.4.1**, **NFluent 2.5.0** for fluent assertions, and **Moq 4.10.1** for mocking.

Test organization mirrors the source namespace hierarchy:

```mermaid
graph TD
    root["ReClass.NET_Tests"] --> addr["AddressParser/"]
    root --> ext["Extensions/"]
    root --> mem["Memory/"]
    root --> scan["MemoryScanner/"]
    root --> ui["UI/"]
    root --> util["Util/"]
    util --> conv["Conversion/"]
    conv --> a["EndianBitConverterTest"]
    conv --> b["LittleEndianBitConverterTest"]
    conv --> c["BigEndianBitConverterTest"]
    util --> d["BitStringTest"]
    util --> e["CircularBufferTest"]
    util --> f["CommandLineArgsTest"]
    util --> g["CustomDataMapTest"]
    util --> h["DirectedGraphTest"]
    util --> i["GrowingListTest"]
    util --> j["HexadecimalFormatterTest"]
    util --> k["IntPtrComparerTest"]
    util --> l["NumberFormatTest"]
    util --> m["PathUtilTest"]
    util --> n["XElementSerializerTest"]
    ext --> o["StringExtensionTest"]
    ext --> p["ByteExtensionTest"]
    ext --> q["IntPtrExtensionTest"]
    ext --> r["FloatingPointExtensionTest"]
    ext --> s["EnumerableExtensionTests"]
    scan --> t["Comparer/ (ByteMemoryComparerTest, etc.)"]
    scan --> u["BytePatternTest"]
    mem --> v["MemoryBufferTest"]
    addr --> w["ParserTest, TokenizerTest, ExecutorTest, ..."]
```

The `x86` and `x64` build configurations each define a `RECLASSNET64` conditional symbol, mirroring the same flag used in the main project to toggle pointer-width–dependent code paths.

Sources: [ReClass.NET_Tests/ReClass.NET_Tests.csproj:1-130]()

---

