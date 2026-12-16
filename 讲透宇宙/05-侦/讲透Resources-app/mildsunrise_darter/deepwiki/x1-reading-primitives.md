<!-- source: DeepWiki mcp.deepwiki.com · repo mildsunrise/darter · extra page Reading Primitives · fetched 2026-11-16 -->

# Reading Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [darter/read.py](darter/read.py)

</details>



## Purpose and Scope

This page documents the binary stream reading primitives defined in `darter/read.py`. These functions are responsible for parsing low-level data structures from Dart VM snapshots, including variable-length integers (varints/LEB128), null-terminated C-strings, class IDs (`cid`), source token positions, booleans, and floating-point numbers.

Sources: [darter/read.py:1-50]()

---

## String and Basic Type Primitives

The module provides straightforward readers for null-terminated strings and single-byte booleans.

- `readcstr(f)` reads bytes from file-like object `f` until a null byte (`0x00`) is encountered, returning the accumulated `bytes` object [darter/read.py:6-14]().
- `read1(f)` reads a single byte and maps `0` to `False` and `1` to `True` [darter/read.py:34]().

```mermaid
graph TD
    A["readcstr(f)"] --> B["f.read(1)"]
    B --> C{"b[0] == 0?"}
    C -- Yes --> D["Return bytes(buf)"]
    C -- No --> E["buf += b"]
    E --> B
    
    F["read1(f)"] --> G["f.read(1)[0]"]
    G --> H{"Map to bool"}
    H --> I["Return True/False"]

    style A fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
Sources: [darter/read.py:6-34]()

---

## Variable-Length Integer Primitives

Dart VM snapshots extensively use variable-length integer encodings to save space. `darter/read.py` implements both standard unsigned LEB128 and Dart's custom variable-length integer format supporting signed values and bit-width checks.

- `read_uleb128(f)` implements standard unsigned LEB128 decoding, shifting 7 bits per continuation byte [darter/read.py:43-50]().
- `readuint(f, bits=64, signed=False)` decodes Dart's custom variable-length integer format, handling sign extension when `signed=True` and checking bit length bounds [darter/read.py:15-28]().
- `readint(f, bits=64)` is a thin wrapper around `readuint` forcing `signed=True` [darter/read.py:30-31]().

```mermaid
graph TD
    J["read_uleb128(f)"] --> K["Read byte b"]
    K --> L["Extract 7 bits & accumulate"]
    L --> M{"b & 0x80 set?"}
    M -- Yes --> K
    M -- No --> N["Return x"]

    O["readuint(f, bits, signed)"] --> P["Read variable bytes"]
    P --> Q["Accumulate payload bits"]
    Q --> R{"signed == True?"}
    R -- Yes --> S["Apply sign extension math"]
    R -- No --> T["Finalize unsigned integer"]
    S --> U["Return integer x"]
    T --> U

    style J fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
```
Sources: [darter/read.py:15-32](), [darter/read.py:43-50]()

---

## Domain-Specific Readers

Built on top of the integer and byte primitives are domain-specific parsers used throughout the snapshot parsing pipeline:

- `readcid(f)`: Reads a 32-bit integer representing a Class ID (`cid`), implemented via `readint(f, 32)` [darter/read.py:33]().
- `readtokenposition(f)`: Reads a 32-bit integer representing source code token positions, implemented via `readint(f, 32)` [darter/read.py:35]().
- `readfloat(f)`: Reads a 32-bit float by unpacking a bitcast from a 32-bit unsigned varint [darter/read.py:38]().
- `readdouble(f)`: Reads a 64-bit double by unpacking a bitcast from a 70-bit varint [darter/read.py:39]().

```mermaid
graph TD
    V["Domain Reader Calls"] --> W["readcid(f)"]
    V --> X["readtokenposition(f)"]
    V --> Y["readfloat(f)"]
    V --> Z["readdouble(f)"]

    W --> W1["readint(f, 32)"]
    X --> X1["readint(f, 32)"]
    Y --> Y1["readuint(f, 32)"]
    Z --> Z1["readuint(f, 70)"]

    Y1 --> Y2["pack/unpack float"]
    Z1 --> Z2["pack/unpack double"]

    style V fill:none,stroke:#000,stroke-width:1px
```
Sources: [darter/read.py:33-39]()

---

