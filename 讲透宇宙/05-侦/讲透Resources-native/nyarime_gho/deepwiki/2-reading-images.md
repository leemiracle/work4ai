<!-- source: DeepWiki mcp.deepwiki.com · repo nyarime/gho · page 2 Reading Images · fetched 2026-11-16 -->

# Reading Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reader.go](reader.go)

</details>



This page provides a high-level overview of how `gho` reads and parses GHO image files. It covers the initial opening of a file, the process of scanning and interpreting records, discovering partitions, and the subsequent decompression and verification of partition data. For spanned images, it outlines the mechanism for handling multiple `.ghs` files. Detailed explanations for each of these steps are provided in linked child pages.

## Image Parsing Pipeline

The core of reading a GHO image begins with the `Open` function [reader.go:41-60](), which initializes an `Image` struct [reader.go:10-22]() and triggers the `parse` method [reader.go:88-207](). This pipeline involves:
1. Reading the initial `FileHeader` [reader.go:90-98]().
2. Iteratively scanning the file for `RecordMagic` [reader.go:211-231]() to locate individual records.
3. Handling different record types: `RecordTypeTrack0` [reader.go:128-142](), `RecordTypePartition` [reader.go:144-171](), `RecordTypeContinuation` [reader.go:173-196](), and `RecordTypeEnd` [reader.go:198-200]().
4. Constructing `PartitionInfo` [reader.go:24-30]() objects, which include `PartitionHeader` and `Span` details.

For details on the `Image` struct, the `Open` function, record scanning with `findNextRecord`, and the handling of various record types, see [Image Parsing Pipeline](#2.1).

### Image Parsing Flow
```mermaid
graph TD
    A["gho.Open(path)"] --> B["os.Open(path)"];
    B --> C{"File Opened?"};
    C -- No --> E["Error"];
    C -- Yes --> D["Image{file, fileLen}"];
    D --> F["img.parse()"];
    F --> G["Read FileHeader (512B)"];
    G --> H["Loop: findNextRecord(offset)"];
    H --> I{"Record Found?"};
    I -- No / EOF --> J["Return Image"];
    I -- Yes --> K["Parse Record Header"];
    K --> L{Record Type?};
    L -- Track0 --> M["Read Track0 body, store in img.Track0"];
    L -- Partition --> N["Read Partition Descriptor"];
    N --> O["Read FEEF PartitionHeader"];
    O --> P["Determine DataSpan (start to next record)"];
    P --> Q["Add PartitionInfo to img.Partitions"];
    L -- Continuation --> R["Read Continuation body"];
    R --> S["Append DataSpan to last PartitionInfo"];
    L -- End --> T["Store EndRecord, Exit Loop"];
    L -- Other --> U["Skip Record Body"];
    M --> H;
    Q --> H;
    S --> H;
    U --> H;
```
Sources:
- [reader.go:41-60]()
- [reader.go:10-22]()
- [reader.go:88-207]()
- [reader.go:90-98]()
- [reader.go:211-231]()
- [reader.go:128-142]()
- [reader.go:144-171]()
- [reader.go:173-196]()
- [reader.go:198-200]()
- [reader.go:24-30]()

## Partition Decompression and Verification

Once partitions are identified and their data spans are known, the actual partition data can be accessed. The `DecompressPartition` method (not shown in provided code, but implied by the overall structure) is responsible for iterating through the compressed blocks within a partition's spans. This process involves:
1. Reading `stored_len` framing to determine block sizes.
2. Applying a decryption hook if the image is encrypted (checked via `IsEncrypted` [reader.go:68-70]() and password set via `SetPassword` [reader.go:62-65]()).
3. Dispatching to the appropriate decompression algorithm, such as FastLZ or Zlib, based on the compression type indicated in the partition header.
4. Optionally verifying the decompressed data, often by writing it to `io.Discard` to check for integrity without storing it.

For a detailed breakdown of the `DecompressPartition` block loop, `stored_len` framing, decryption, and dispatch to compression engines, see [Partition Decompression and Verification](#2.2).

Sources:
- [reader.go:68-70]()
- [reader.go:62-65]()

## Spanned Images (.ghs)

GHO images can be split across multiple files, typically with `.ghs` extensions. `gho` handles these "spanned" images through a specialized `OpenSpanned` function (not shown in provided code). This function is responsible for:
1. Discovering all related span files (e.g., `image.gho`, `image.ghs`, `image.ghs001`, etc.).
2. Virtually concatenating these files using a `multiReaderAt` to present them as a single contiguous stream to the parser.
3. Handling a 512-byte header skip in subsequent `.ghs` files, as only the first file contains the full `FileHeader`.
4. Managing temporary files if necessary for certain operations and ensuring their cleanup upon `Close` [reader.go:74-85]().

For details on `OpenSpanned`, the `findSpanFiles` discovery process, `multiReaderAt` concatenation, and temporary file management, see [Spanned Images (.ghs)](#2.3).

Sources:
- [reader.go:74-85]()

---

