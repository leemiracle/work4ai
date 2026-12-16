<!-- source: DeepWiki mcp.deepwiki.com · repo mooncat-greenpy/Ghidra_GolangAnalyzerExtension · extra page Source File and Line Mapping · fetched 2026-11-16 -->

# Source File and Line Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/gobinary/FuncInfoTest.java)
- [scripts/go_common_src_files.py](scripts/go_common_src_files.py)

</details>



This page documents the `FileLine` class, its role in associating machine code offsets with Go source file paths and line numbers, how those associations are rendered as Ghidra pre-comments, and the offline script (`go_common_src_files.py`) that generates the embedded standard-library path list. For details on how `FileLine` objects are consumed by the function name guessing subsystem, see [4.3](#4.3). For the broader function analysis pipeline that calls into `init_file_line_map`, see [3.3](#3.3).

---

## Overview

Go binaries compiled without `-trimpath` embed a complete source file and line table in the `pclntab` section. The extension reads this table and attaches clickable source URLs as Ghidra pre-comments on every instruction range within each function. The `FileLine` class is the data-carrier for one such mapping entry.

**Data flow summary:**

```mermaid
flowchart LR
    A["pclntab (pcfile / pcln tables)"]
    B["GolangFunction.init_file_line_map()"]
    C["Map<Integer, FileLine>\n(file_line_comment_map)"]
    D["FunctionModifier.add_file_line_comment()"]
    E["Ghidra PRE_COMMENT\n{@url https://github.com/...}"]
    A --> B --> C --> D --> E
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:630-697](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265]()

---

## The `FileLine` Class

**File:** [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java]()

`FileLine` implements `java.io.Serializable`. Each instance represents a single entry in a function's PC-to-source-file/line mapping.

### Fields

| Field | Type | Description |
|---|---|---|
| `func_addr` | `Address` | Entry point of the containing function |
| `offset` | `int` | PC offset (bytes from `func_addr`) at which this entry begins |
| `size` | `int` | Number of bytes in the instruction range covered |
| `file_name` | `String` | Raw source file path as stored in `pclntab` |
| `line_num` | `long` | Line number within `file_name` |
| `go_version` | `String` | Go version string (e.g. `"go1.20"`) for stdlib URL construction |

Constructor signature (inferred from test usage [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:47]() and construction in `GolangFunction` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:695]()):

```
FileLine(Address func_addr, int offset, int size, String file_name, long line_num, String go_version)
```

---

### `toString()` — GitHub URL Generation

`toString()` returns a string in Ghidra's clickable annotation format: `{@url <url>}`. The URL construction logic handles four categories of source paths:

```mermaid
flowchart TD
    Input["file_name string"]
    A{"starts with /…/pkg/mod/\nor is a module path?"}
    B{"github.com/\nprefix?"}
    C{"golang.org/x/\nprefix?"}
    D["stdlib URL:\nhttps://github.com/golang/go/blob/{go_version}/src/{file_name}#L{line_num}"]
    E{"pseudo-version?\n(v0.0.0-timestamp-hash)"}
    F["github URL with semver:\nhttps://github.com/{owner}/{repo}/blob/{semver}/{path}#L{line_num}"]
    G["github URL with hash:\nhttps://github.com/{owner}/{repo}/blob/{hash}/{path}#L{line_num}"]
    H["golang.org/x URL:\nhttps://github.com/golang/{pkg}/blob/{version}/{path}#L{line_num}"]

    Input --> A
    A -- "no (stdlib)" --> D
    A -- "yes (strip prefix)" --> B
    B -- "yes" --> E
    E -- "no" --> F
    E -- "yes" --> G
    B -- "no" --> C
    C -- "yes" --> H
```

**Example URL transformations** (from [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:106-116]()):

| `file_name` | Line | Result URL |
|---|---|---|
| `runtime/runtime.go` | 10 | `https://github.com/golang/go/blob/go1.20/src/runtime/runtime.go#L10` |
| `github.com/tmp/pmt/v5@v5.3.0/batch.go` | 1 | `https://github.com/tmp/pmt/blob/v5.3.0/batch.go#L1` |
| `github.com/tmp/tmp-client@v0.0.0-20200128182646-c69cb7680fd4/repo_hook.go` | 1 | `https://github.com/tmp/tmp-client/blob/c69cb7680fd4/repo_hook.go#L1` |
| `golang.org/x/tools@v0.9.3/go/ssa/create.go` | 1 | `https://github.com/golang/tools/blob/v0.9.3/go/ssa/create.go#L1` |
| `/temp/pkg/mod/golang.org/x/tools@v0.9.3/go/ssa/create.go` | 1 | `https://github.com/golang/tools/blob/v0.9.3/go/ssa/create.go#L1` |

For pseudo-versions (`v0.0.0-<timestamp>-<hash>`), only the `<hash>` portion is used as the git ref.

Sources: [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:96-116]()

---

### Serialization

`FileLine` implements `java.io.Serializable` so that it can be stored and retrieved via Ghidra's program database services. The `test_serialize` test in [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/function/FileLineTest.java:119-134]() round-trips a `FileLine` through Java object serialization and asserts that `toString()` produces identical output before and after. This is required because `FileLine` objects are stored as values in `CallingFuncInfo` records used by the name-guessing subsystem (see [4.3](#4.3)).

---

## `FILE_NAME_LIST` — The Embedded Standard-Library Path Set

`FileLine` contains a large `private static final List<String>` field named `FILE_NAME_LIST` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java:12]().

This list contains the source file paths (relative to the Go `src/` directory) that appear in **every** supported Go version's standard library. Its purpose is to distinguish stdlib paths from third-party module paths during URL construction: a file name present in `FILE_NAME_LIST` is treated as a stdlib path and gets the `https://github.com/golang/go/blob/{go_version}/src/` URL prefix.

---

## `go_common_src_files.py` — Generating `FILE_NAME_LIST`

**File:** [scripts/go_common_src_files.py]()

This offline script populates the `FILE_NAME_LIST` constant. It is run against a local clone of the Go source repository.

### Algorithm

```mermaid
flowchart TD
    A["Parse repo_dir argument"]
    B["For each version in versions list\n(go1.15 → go1.25.0)"]
    C["git checkout {version_tag} in repo_dir"]
    D["Walk repo_dir/src/**\ncollect .go, .s, .S file paths"]
    E["Compute set intersection\nacross all versions"]
    F["Sort result"]
    G["Print as quoted comma-separated list\nfor embedding in FileLine.java"]

    A --> B --> C --> D --> B
    D --> E --> F --> G
```

### Version List

The script checks out these version tags in sequence [scripts/go_common_src_files.py:44-56]():

```
go1.25.0, go1.24.0, go1.23.0, go1.22.0, go1.21.0,
go1.20, go1.19, go1.18, go1.17, go1.16, go1.15
```

### Key functions

| Function | Role |
|---|---|
| `go_checkout(version_tag, repo_dir)` | Runs `git checkout` and sets the global `root` to `repo_dir/src` |
| `files_list()` | Recursively collects all `.go`, `.s`, `.S` paths relative to `root` |
| `main()` | Orchestrates checkout + collection, computes intersection, prints output |

The intersection step [scripts/go_common_src_files.py:63]() ensures that only paths present in **all** listed Go versions are included. This prevents version-specific files from being incorrectly labelled as stdlib paths in binaries compiled with a different Go version.

The printed output is a Java string literal fragment that is manually pasted into the `FILE_NAME_LIST` array initializer in `FileLine.java`.

Sources: [scripts/go_common_src_files.py:1-74]()

---

## How `FileLine` Objects Are Created

`GolangFunction.init_file_line_map()` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:630-698]() builds `file_line_comment_map: Map<Integer, FileLine>` for each function. The process is:

```mermaid
flowchart TD
    A["Locate pcln table base via FuncInfo.get_pcln_offset()"]
    B["Decode varint pairs (line_num_add, byte_size)\nusing read_pc_data() + zig_zag_decode()"]
    C["Accumulate pc_offset and line_num"]
    D["Call get_pc_to_file_name_list()\n→ List<PcFile>"]
    E{"Go >= 1.16?"}
    F["Resolve file name via cutab + file table\n(per-CU indirection)"]
    G["Index file_name_list directly\n(pre-1.16 flat table)"]
    H["new FileLine(func_addr, key, pc_offset-key, file_name, line_num, go_version)"]
    I["Put into file_line_comment_map at key (pc offset)"]

    A --> B --> C --> D --> E
    E -- "yes" --> F --> H
    E -- "no" --> G --> H
    H --> I
    I --> B
```

### Version-specific file table layout

The pcfile table layout changed significantly across Go versions:

| Version range | File name resolution |
|---|---|
| < Go 1.8 | Flat offset table at pcheader base; `file_name_list` indexed from 0 |
| Go 1.8 – 1.15 | Same flat table but index starts at 1 (`file_no - 1`) |
| Go 1.16 – 1.17 | Separate file table pointer at `pcheader + 8 + pointer_size*4`; CU table at `pcheader + 8 + pointer_size*3` |
| Go 1.18+ | File table at `pcheader + 8 + pointer_size*5`; CU table at `pcheader + 8 + pointer_size*4` |

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:782-878]()

---

## How `FileLine` Comments Are Applied

`FunctionModifier.add_file_line_comment()` [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265]() iterates every `FileLine` in each function's `file_line_comment_map` and calls `go_bin.set_comment()` with `CodeUnit.PRE_COMMENT` and the result of `file_line.toString()`.

```mermaid
sequenceDiagram
    participant FM as "FunctionModifier"
    participant GF as "GolangFunction"
    participant FL as "FileLine"
    participant GB as "GolangBinary"

    FM->>GF: "get_file_line_comment_map()"
    GF-->>FM: "Map<Integer, FileLine>"
    loop "for each (offset, fileLine)"
        FM->>GB: "get_address(func_addr, offset)"
        GB-->>FM: "Address"
        FM->>FL: "toString()"
        FL-->>FM: "{@url https://github.com/...}"
        FM->>GB: "set_comment(addr, PRE_COMMENT, url)"
    end
```

The comment option must be enabled in `AnalyzerOption` for this method to be called. See [3.1](#3.1) for configuration details.

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:79-97](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265]()

---

## Class and Data Relationships

```mermaid
classDiagram
    class FileLine {
        -Address func_addr
        -int offset
        -int size
        -String file_name
        -long line_num
        -String go_version
        -List~String~ FILE_NAME_LIST
        +get_func_addr() Address
        +get_offset() int
        +get_file_name() String
        +get_line_num() long
        +toString() String
    }

    class GolangFunction {
        -Map~Integer_FileLine~ file_line_comment_map
        +get_file_line_comment_map() Map
        -init_file_line_map() boolean
        -get_pc_to_file_name_list(int) List
    }

    class FunctionModifier {
        -List~GolangFunction~ gofunc_list
        -void add_file_line_comment(GolangFunction)
    }

    class FuncInfo {
        +get_pcln_offset() int
        +get_pcfile_offset() int
        +get_cu_offset() int
    }

    GolangFunction "1" --> "many" FileLine : "file_line_comment_map"
    GolangFunction --> FuncInfo : "reads pcln/pcfile offsets"
    FunctionModifier --> GolangFunction : "iterates gofunc_list"
    FunctionModifier --> FileLine : "calls toString() for PRE_COMMENT"
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/FileLine.java](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/function/GolangFunction.java:64-66](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/FunctionModifier.java:254-265](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/gobinary/FuncInfo.java:136-143]()

---

