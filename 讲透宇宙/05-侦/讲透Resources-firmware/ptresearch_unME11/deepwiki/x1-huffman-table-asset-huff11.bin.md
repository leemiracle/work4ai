<!-- source: DeepWiki mcp.deepwiki.com · repo ptresearch/unME11 · extra page Huffman Table Asset (huff11.bin) · fetched 2026-11-16 -->

# Huffman Table Asset (huff11.bin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HuffDec11.py](HuffDec11.py)
- [huff11.bin](huff11.bin)

</details>



## Purpose and Scope
This page details the internal format and parsing mechanics of `huff11.bin`, the Huffman table asset utilized by the Intel ME 11.x decompression subsystem in unME11. It covers the zlib-compressed container structure, the record layout parsed by `HuffTabReader_bin`, and how multiple Huffman tables are indexed using the `iTab` parameter during chunk decompression.

---

## 1. Asset Container and Decompression Flow

The asset file `huff11.bin` stores the serialized Huffman tables required by `HuffDecoder` [HuffDec11.py:45-56]. During initialization, `HuffDecoder.__init__` loads `huff11.bin` from disk and decompresses the raw bytes using `zlib.decompress` with a window bits parameter of `-15` (raw deflate stream without zlib header) [HuffDec11.py:54-55].

The decompressed binary blob is subsequently parsed by `HuffDecoder.unpackTables` [HuffDec11.py:76-87], which iterates over the embedded sub-tables, unpacking their length and byte contents before passing them to `HuffTabReader_bin` [HuffDec11.py:15-25].

### Diagram: Table Asset Loading and Parsing Pipeline

```mermaid
graph TD
    A["huff11.bin"] --> B["zlib.decompress(fi.read(), -15)"]
    B --> C["HuffDecoder.unpackTables(ab)"]
    C --> D["fmtInt.unpack_from(ab) [n tables]"]
    D --> E["HuffTabReader_bin(data)"]
    E --> F["HuffDecoder.loadTable(items)"]
    F --> G["HuffDecoder.prepareMap()"]

    sub: "Code Entity Space"
    class A,B,C,D,E,F,G codeNode;
```
*Sources: [HuffDec11.py:1-87]*

---

## 2. Record Layout and `HuffTabReader_bin`

The `HuffTabReader_bin` function processes individual sub-table byte arrays (`ab`) by reading fixed-size binary records [HuffDec11.py:15-25]. 

Each record consists of a 16-bit unsigned integer (`w`) and an 8-bit unsigned integer (`cb`) packed in little-endian format (`<HB`) [HuffDec11.py:16]:
- **`w`**: Encoded codeword representation. Passed to `cwDec(w)` [HuffDec11.py:5-6] to generate the binary string codeword.
- **`cb`**: Length of the corresponding literal value `v` in bytes.
- **`v`**: The variable-length value slice immediately following the header (`ab[o:o+cb]`) [HuffDec11.py:21].

### Diagram: HuffTabReader Record Structure

```mermaid
graph LR
    subgraph Record["Struct <HB + Value"]
        W["w (2 bytes: uint16)"] -->|cwDec(w)| CW["String Codeword"]
        CB["cb (1 byte: uint8)"] -->|Slices v| V["v (cb bytes)"]
    end
```
*Sources: [HuffDec11.py:5-25]*

---

## 3. Table Indexing via `iTab`

`HuffDecoder` supports multiple distinct Huffman symbol tables within a single asset by maintaining an array of dictionaries (`self.adTab`) [HuffDec11.py:74, 79]. 

When `loadTable` parses each item generator yielded by `HuffTabReader_bin`, it populates a dictionary mapping string codewords to decompressed byte values (`d[cw] = v`), which is then appended to `self.adTab` [HuffDec11.py:61-74].

During block decompression (`decompressChunk`), each `HuffNode` references the decoded symbol across all tables using its `.av` array [HuffDec11.py:37, 126-135]. The target table index `iTab` (extracted from the chunk header options) selects the specific symbol value:

```python
v = node.av[iTab]
```
If `v` is `None`, an `Error` exception is raised, indicating an unknown sequence for that codeword in the specified table [HuffDec11.py:130-131].

### Diagram: Symbol Resolution Flow with iTab

```mermaid
graph TD
    A["decompressChunk(ab, iTab)"] --> B["enumCW(ab)"]
    B --> C["aMap lookup -> HuffNode"]
    C --> D["node.av[iTab]"]
    D --> E{v is None?}
    E -- Yes --> F["Raise Error"]
    E -- No --> G["Append v to output buffer"]
```
*Sources: [HuffDec11.py:126-135]*

---

