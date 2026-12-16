<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 7 Utility Libraries · fetched 2026-11-16 -->

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/core/cmd_api.c](libr/core/cmd_api.c)
- [libr/include/r_cmd.h](libr/include/r_cmd.h)
- [libr/include/r_core_priv.h](libr/include/r_core_priv.h)
- [libr/include/r_util.h](libr/include/r_util.h)
- [libr/include/r_util/r_mem.h](libr/include/r_util/r_mem.h)
- [libr/include/r_util/r_str.h](libr/include/r_util/r_str.h)
- [libr/include/r_util/r_table.h](libr/include/r_util/r_table.h)
- [libr/include/r_util/r_trie.h](libr/include/r_util/r_trie.h)
- [libr/util/Makefile](libr/util/Makefile)
- [libr/util/markdown.c](libr/util/markdown.c)
- [libr/util/mem.c](libr/util/mem.c)
- [libr/util/meson.build](libr/util/meson.build)
- [libr/util/str.c](libr/util/str.c)
- [libr/util/table.c](libr/util/table.c)
- [libr/util/trie.c](libr/util/trie.c)
- [test/db/cmd/cmd_ab](test/db/cmd/cmd_ab)
- [test/db/cmd/cmd_p-](test/db/cmd/cmd_p-)
- [test/db/cmd/cmd_table](test/db/cmd/cmd_table)
- [test/unit/meson.build](test/unit/meson.build)
- [test/unit/test_cmd_api.c](test/unit/test_cmd_api.c)
- [test/unit/test_str.c](test/unit/test_str.c)
- [test/unit/test_table.c](test/unit/test_table.c)
- [test/unit/test_trie.c](test/unit/test_trie.c)

</details>



The utility libraries (`libr_util` / `r_util`) provide foundational operations used throughout radare2. These libraries implement string manipulation, data structures, system operations, file I/O, character encoding, compression, and sandboxing. All other radare2 components depend on these utilities.

**Key Components:**
- **String Operations** (`r_str`): String manipulation, escaping, tokenization, hashing.
- **Data Structures**: `RVec`, `RList`, `RRBTree`, `RIntervalTree`, `HtPP`, `HtUP`, `RTrie`.
- **System Operations** (`r_sys`): Process management, environment variables, command execution.
- **File Operations** (`r_file`, `RBuffer`): File I/O, memory mapping, buffer management.
- **Character Sets** (`RCharset`): Encoding/decoding for EBCDIC, JIS7, Pokemon, and other character sets.
- **Compression** (`r_lz4`): LZ4 compression/decompression.
- **Base Encoding**: Base32, Base36, Base64, Base85, Base91.
- **ID Management** (`RIDPool`): Efficient allocation and reuse of integer IDs.
- **Sandbox** (`r_sandbox`): Security controls for untrusted binaries.

**Sources:** [libr/include/r_util.h:1-110](), [libr/util/meson.build:1-118](), [libr/util/Makefile:1-21]()

## Utility Library Architecture

The utility libraries are organized into several functional domains. All components are compiled into `libr_util.so` (or `r_util.dll` on Windows) and accessed through `r_util.h`.

**Utility Library Organization**

```mermaid
graph TB
    subgraph "Layer 5: Core & Analysis"
        RCore["RCore"]
        RAnal["RAnal"]
        RBin["RBin"]
        RIO["RIO"]
        RDebug["RDebug"]
    end
    
    subgraph "Layer 1: RUtil Foundation"
        subgraph "String & Text"
            r_str["str.c<br/>r_str_*()"]
            r_strbuf["strbuf.c<br/>RStrBuf"]
            r_strpool["strpool.c<br/>RStrpool"]
            r_markdown["markdown.c<br/>r_str_md2txt()"]
        end
        
        subgraph "Data Structures"
            r_list["list.c<br/>RList"]
            r_vec["r_vec.h<br/>RVec*"]
            r_rbtree["rbtree.c<br/>RRBTree"]
            r_ht["ht_*.c<br/>HtPP/HtUP"]
            r_trie["trie.c<br/>RTrie"]
        end
        
        subgraph "System & I/O"
            r_sys["sys.c<br/>r_sys_*()"]
            r_file["file.c<br/>r_file_*()"]
            r_buf["buf.c<br/>RBuffer"]
            r_syscmd["syscmd.c<br/>r_syscmd_*()"]
        end
        
        subgraph "Utilities"
            r_idpool["idpool.c<br/>RIDPool"]
            r_charset["r_str.h<br/>RCharset"]
            r_table["table.c<br/>RTable"]
            r_sandbox["sandbox.c<br/>r_sandbox_*()"]
        end
    end
    
    RCore --> r_str
    RCore --> r_list
    RCore --> r_sys
    RCore --> r_sandbox
    RCore --> r_trie
    
    RAnal --> r_str
    RAnal --> r_rbtree
    RAnal --> r_idpool
    
    RBin --> r_charset
    RBin --> r_buf
    RBin --> r_vec
    
    RIO --> r_file
    RIO --> r_buf
    RIO --> r_ht
    
    RDebug --> r_sys
    RDebug --> r_list
```

**Build System:** The library is built using Meson. All source files in `libr/util/` are compiled into a single shared library `r_util`. The header files in `libr/include/r_util/` define the public API.

**Sources:** [libr/util/meson.build:1-153](), [libr/include/r_util.h:1-110](), [libr/util/Makefile:1-21]()

## String Manipulation Library (r_str)

The `r_str` library provides comprehensive string manipulation functions used throughout radare2. It handles both ASCII and Unicode strings, with support for various escape sequences and encoding conversions. For details, see [String Utilities (r_str)](#7.1).

### Core String Operations

```mermaid
graph LR
    subgraph "String Creation"
        r_str_new["r_str_new()"]
        r_str_newf["r_str_newf()"]
        r_str_newlen["r_str_newlen()"]
    end
    
    subgraph "String Modification"
        r_str_replace["r_str_replace()"]
        r_str_case["r_str_case()"]
        r_str_trim["r_str_trim()"]
        r_str_remove_char["r_str_remove_char()"]
    end
    
    subgraph "String Analysis"
        r_str_eq["r_str_eq()"]
        r_str_eqi["r_str_eqi()"]
        r_str_casecmp["r_str_casecmp()"]
        r_str_bits["r_str_bits()"]
    end
    
    subgraph "Memory Structures"
        RString["RString"]
        RStrBuf["RStrBuf"]
        RStringSlice["RStringSlice"]
    end
    
    r_str_new --> RString
    r_str_newf --> RString
    r_str_replace --> RString
```

**String Comparison and Equality**

The library provides multiple comparison functions for different use cases:

| Function | Purpose | Case-Sensitive |
|----------|---------|----------------|
| `r_str_eq()` | Exact string equality | Yes |
| `r_str_eqi()` | Case-insensitive equality | No |
| `r_str_casecmp()` | Lexicographic comparison | No |
| `r_str_ncasecmp()` | Bounded case-insensitive comparison | No |

**Sources:** [libr/util/str.c:49-78](), [libr/include/r_util/r_str.h:101-102](), [libr/include/r_util/r_str.h:25-31]()

### String Replacement and Substitution

The replacement functions support both simple character swaps and complex substring substitutions:

| Function | Behavior | Global |
|----------|----------|--------|
| `r_str_replace_ch()` | Replace character `a` with `b` | Optional |
| `r_str_replace_char()` | Replace all occurrences of char | Always |
| `r_str_replace_char_once()` | Replace first occurrence of char | No |
| `r_str_remove_char()` | Remove all instances of char | Always |
| `r_str_replace()` | Substring replacement (allocates) | Optional |

**Sources:** [libr/util/str.c:82-124](), [libr/include/r_util/r_str.h:133-147](), [test/unit/test_str.c:85-114]()

### Numeric and Permission Conversions

Radare2 includes utilities for converting bitstreams and Unix-style permissions:
- `r_str_bits()`: Converts a buffer to a bitstring representation [libr/util/str.c:138-158]().
- `r_str_bits64()`: Converts a `ut64` to a bitstring [libr/util/str.c:189-200]().
- `r_str_rwx()`: Parses a string like "rwx" into an integer bitmask [libr/util/str.c:226-242]().
- `r_str_perm()`: Converts an integer bitmask back to a string (e.g., `7` to `rwx`) [libr/util/str.c:248-254]().

**Sources:** [libr/util/str.c:138-254](), [libr/include/r_util/r_str.h:140-150]()

## Character Set Encoding (RCharset)

The `RCharset` system provides character mapping trees and conversion functions for various encodings, including legacy and game-specific formats. For details, see [Character Set Encoding](#7.2).

**Key Features:**
- **RCharsetRune**: A tree-based mapping structure for character-to-hex and hex-to-character lookups [libr/include/r_util/r_str.h:50-55]().
- **Conversion**: `r_charset_decode_str()` and `r_charset_encode_str()` handle the actual data transformation [libr/include/r_util/r_str.h:80-81]().
- **Persistence**: Integration with `Sdb` for loading character maps from external files [libr/include/r_util/r_str.h:57-64]().

**Sources:** [libr/include/r_util/r_str.h:50-89]()

## File and System Operations

This domain covers file I/O, process execution, and numeric parsing. For details, see [File and System Operations](#7.3).

### System and Filesystem
- **r_sys**: Platform-abstracted utilities for environment variables, process forking, and system command execution [libr/include/r_util.h:77]().
- **r_file**: High-level file operations, including path manipulation (`r_file_new`) and directory traversal [libr/include/r_util.h:52](), [test/unit/test_str.c:14-22]().
- **r_sandbox**: Security layer to restrict file and system access during analysis [libr/include/r_util.h:66]().

### Data Presentation and Formatting
- **RTable**: A powerful table rendering engine supporting multiple output modes (JSON, CSV, HTML, Fancy ASCII) [libr/util/table.c:159-173]().
- **RMarkdown**: Markdown to text rendering with color and UTF-8 support [libr/util/markdown.c:24-47](), [test/unit/test_str.c:34-75]().

**Sources:** [libr/util/table.c:14-32](), [libr/include/r_util.h:44-74](), [libr/util/markdown.c:1-224]()

## Data Structures and Memory

Radare2 implements several custom data structures in `libr_util`:
- **RList**: Doubly-linked list used for plugin lists and object collections [libr/include/r_util.h:9]().
- **RVec**: Type-safe dynamic vectors [libr/include/r_util/r_str.h:39]().
- **RRBTree**: Red-black tree for efficient searching [libr/include/r_util.h:35]().
- **RTrie**: Prefix tree used for command handler registration [libr/core/cmd_api.c:91](), [libr/include/r_cmd.h:107]().
- **RIDPool**: Efficient allocation and reuse of integer IDs [libr/include/r_util.h:83]().

**Sources:** [libr/util/meson.build:1-118](), [libr/include/r_util.h:9-15](), [libr/include/r_cmd.h:96-108]()

## Summary of Child Pages

| Page | Description |
|------|-------------|
| [String Utilities (r_str)](#7.1) | Details on `RString`, `RStrBuf`, and the extensive `r_str_*` API for manipulation and tokenization. |
| [Character Set Encoding](#7.2) | Deep dive into `RCharset`, supported encodings (EBCDIC, JIS), and the SDB-backed mapping system. |
| [File and System Operations](#7.3) | Documentation for `r_file`, `r_sys`, `r_num`, `r_buf`, threading primitives, and the `rahash2` hashing system. |

**Sources:** [libr/include/r_util.h:1-114](), [libr/util/meson.build:1-181]()

---

