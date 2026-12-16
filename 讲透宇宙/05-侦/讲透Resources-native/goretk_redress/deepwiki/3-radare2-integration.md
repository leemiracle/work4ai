<!-- source: DeepWiki mcp.deepwiki.com · repo goretk/redress · page 3 radare2 Integration · fetched 2026-11-16 -->

# radare2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)
- [r2.go](r2.go)

</details>



This page documents the `r2` command group, which enables redress to operate as a radare2 plugin via r2pipe. It covers all four sub-commands, the r2g2 communication mechanism, radare2 flag naming conventions, and the Windows PE address correction logic.

For standalone CLI commands that do not require radare2, see the CLI Commands page ([#2](#2)). For general architecture and operating modes, see [Overview](#1).

---

## How Plugin Mode Works

When radare2 has a binary loaded, redress can be invoked via the `#!pipe` mechanism. This causes radare2 to spawn redress as a child process and connect to it via two file descriptors that r2pipe uses. The `r2g2` library (v0.3.2, see `go.mod`) wraps this protocol.

Every `r2` sub-command begins with a call to `r2g2.CheckForR2Pipe()`. If the required environment is not present (i.e., redress is not being run from within radare2), the command prints an error and exits. If the check passes, `r2g2.OpenPipe()` establishes a bidirectional client used to both query radare2 state and issue commands.

**Invocation syntax inside radare2:**

```
[0x01055c90]> #!pipe redress r2 init
[0x01055c90]> #!pipe redress r2 line
[0x01055c90]> #!pipe redress r2 type 0x01116c20
[0x01055c90]> #!pipe redress r2 strarr 0x... 10
```

**Communication flow diagram:**

```mermaid
sequenceDiagram
    participant "radare2" as r2
    participant "redress (r2.go)" as redress
    participant "r2g2.Client" as r2g2
    participant "gore.GoFile" as gore

    r2->>"redress (r2.go)": "#!pipe redress r2 <cmd>"
    "redress (r2.go)"->>r2g2: "r2g2.CheckForR2Pipe()"
    "redress (r2.go)"->>r2g2: "r2g2.OpenPipe()"
    r2g2-->>"redress (r2.go)": "*r2g2.Client"
    "redress (r2.go)"->>r2g2: "r2.GetActiveOpenFile()"
    r2g2->>r2: "ioj (JSON)"
    r2-->>r2g2: "file path"
    r2g2-->>"redress (r2.go)": "OpenFile struct"
    "redress (r2.go)"->>"gore.GoFile": "gore.Open(of.Path)"
    gore-->>"redress (r2.go)": "*gore.GoFile"
    "redress (r2.go)"->>r2g2: "r2.NewFlag(...) / r2.Run(...)"
    r2g2->>r2: "commands via r2pipe"
```

Sources: [r2.go:35-123](), [r2.go:195-214](), [go.mod:1-18]()

---

## Sub-Commands

| Sub-command | Aliases | Args | Description |
|---|---|---|---|
| `init` | `analyze`, `aaa` | none | Full analysis: symbols, types, re-analysis of init/main |
| `line` | — | none (operates on current function) | Annotate current function instructions with source file:line info |
| `type` | — | `<address>` | Print the Go type definition stored at a given memory address |
| `strarr` | — | `<offset> <length>` | Read and print a Go string slice from memory |

Sources: [r2.go:35-123]()

---

## `init` — Full Binary Analysis

**Entry point:** `initAnal()` [r2.go:195-276]()

This is the primary command for initial analysis of a loaded Go binary. It performs the following steps in sequence:

```mermaid
flowchart TD
    A["initAnal()"] --> B["r2g2.OpenPipe()"]
    B --> C["r2.GetActiveOpenFile()"]
    C --> D["gore.Open(of.Path)"]
    D --> E["file.GetCompilerVersion()"]
    E --> F["file.GetPackages() + GetVendors() +\nGetSTDLib() + GetUnknown() + GetGeneratedPackages()"]
    F --> G{"file.FileInfo.OS == windows?"}
    G -- "yes" --> H["getFileSectionAddress(r2, .text)"]
    H --> I["findAddressCorrection(file, textStart)"]
    I --> J["applyFuncSymbols(pkgs, r2, correction)"]
    G -- "no" --> J
    J --> K["r2.Run(afr @@ fcn.main~init)"]
    K --> L["r2.Run(afr @ fcn.main.main)"]
    L --> M["file.GetTypes()"]
    M --> N["r2.NewFlag(sym.type.*, typ.Addr)"]
```

Sources: [r2.go:195-276]()

### Function Symbol Naming

`applyFuncSymbols()` [r2.go:290-315]() iterates over all packages and registers each function and method as a radare2 flag with an associated length (derived from `f.End - f.Offset`).

| Symbol kind | Flag format | Example |
|---|---|---|
| Package function | `fcn.<pkg>.<func>` | `fcn.main.main` |
| Method | `fcn.<pkg>#<receiver>.<method>` | `fcn.net#TCPConn.Read` |

Special characters in names are normalized by `cleanupName()` [r2.go:24-33](), which replaces spaces, dashes, semicolons, slashes, and `@` characters with underscores.

### Type Symbol Naming

Types are registered as:

```
sym.type.<typename>
```

For example: `sym.type.main.bintree`. Types with address `0` are skipped [r2.go:268-273]().

Sources: [r2.go:24-33](), [r2.go:261-275](), [r2.go:290-315]()

---

## `line` — Source Line Annotation

**Entry point:** `annotateWithSourceLine()` [r2.go:171-193](), core logic in `srcLineInfo()` [r2.go:379-426]()

This command operates on the **currently selected function** in radare2 (obtained via `r2.GetCurrentFunction()`). It queries the Go PCLNTab (program counter/line number table) to map each instruction address to a `file:line` string.

There are two output modes, controlled by the `--comment` / `-c` flag:

| Mode | Flag | Mechanism | radare2 command issued |
|---|---|---|---|
| Flag mode (default) | _(none)_ | Creates flags in the `line` flagspace | `fs line` then `f <file:line> 1 @ 0x<addr>` |
| Comment mode | `--comment` or `-c` | Adds inline comments | `CCu base64:<encoded> @ 0x<addr>` |

In flag mode, `cleanupName()` is applied to the `file:line` string before it is used as a flag name, so path separators become underscores. After all flags are placed, `r2.Run("fs *")` restores the default flagspace [r2.go:423-425]().

Sources: [r2.go:379-426]()

---

## `type` — Type Definition Lookup

**Entry point:** `resolveTypeAt()` [r2.go:148-169](), core logic in `lookupType()` [r2.go:317-336]()

Accepts a single address argument (decimal or `0x`-prefixed hex). The address is parsed with `strconv.ParseUint` [r2.go:69-73]() and then matched against `typ.Addr` for every type returned by `file.GetTypes()`.

Output depends on the type's `reflect.Kind`:

| Kind | Output function |
|---|---|
| `reflect.Interface` | `gore.InterfaceDef(typ)` |
| `reflect.Struct` | `gore.StructDef(typ)` |
| Other | `typ.String()` |

This is particularly useful when combined with the `sym.type.*` flags placed by `init`: the address of a type flag can be passed directly to this command to retrieve its definition.

Sources: [r2.go:148-169](), [r2.go:317-336]()

---

## `strarr` — String Slice Extraction

**Entry point:** `extractStringSlice()` [r2.go:125-146](), core logic in `printStringSlice()` [r2.go:338-366]()

Reads a Go runtime string slice from a binary address. A Go string is represented as two consecutive words: a pointer to the string data and a length. The function reads `2 * length * WordSize` bytes starting at `offset`, then iterates to dereference each string pointer [r2.go:342-364]().

Word-size handling is done by `readUintToUint64()` [r2.go:368-377](), which reads either a 32-bit or 64-bit unsigned integer depending on `f.FileInfo.WordSize`.

Sources: [r2.go:125-146](), [r2.go:338-366](), [r2.go:368-377]()

---

## Windows PE Address Correction

Go runtime moduledata may record a `.text` base address that does not match the PE header's virtual address for the `.text` section. This is observed on some Windows PE binaries.

**Detection and correction flow:**

```mermaid
flowchart LR
    A["file.FileInfo.OS == windows"] --> B["getFileSectionAddress(r2, .text)"]
    B --> C["r2.Run(iSj) → parse JSON sections"]
    C --> D["headerTextAddress = section.VAddr"]
    D --> E["findAddressCorrection(file, headerTextAddress)"]
    E --> F["modData.Text().Address (from moduledata)"]
    F --> G{"moduledata.text > headerTextAddress?"}
    G -- "yes" --> H["correction = moduledata.text - headerTextAddress"]
    G -- "no" --> I["correction = 0"]
    H --> J["applyFuncSymbols(pkgs, r2, correction)"]
    I --> J
```

The correction value is added to every `f.Offset` before the flag is registered [r2.go:298-299](), [r2.go:308-309](). If the correction is non-zero, a message is printed: `PE .text section and Go runtime mismatch. Using address correction 0x<n>.`

Sources: [r2.go:232-239](), [r2.go:278-288](), [r2.go:290-315](), [r2.go:428-455]()

---

## Data Flow Summary

The diagram below maps the four sub-commands to the key functions and data sources involved.

```mermaid
graph TD
    subgraph "r2.go commands"
        init_cmd["intCMD (init/analyze/aaa)"]
        line_cmd["srcCMD (line)"]
        type_cmd["typCMD (type)"]
        strarr_cmd["strArrCMD (strarr)"]
    end

    subgraph "r2.go logic functions"
        initAnal["initAnal()"]
        annotateWithSourceLine["annotateWithSourceLine()"]
        resolveTypeAt["resolveTypeAt()"]
        extractStringSlice["extractStringSlice()"]
    end

    subgraph "r2.go helpers"
        applyFuncSymbols["applyFuncSymbols()"]
        srcLineInfo["srcLineInfo()"]
        lookupType["lookupType()"]
        printStringSlice["printStringSlice()"]
        findAddressCorrection["findAddressCorrection()"]
        cleanupName["cleanupName()"]
        getFileSectionAddress["getFileSectionAddress()"]
    end

    subgraph "External"
        r2g2["r2g2.Client (r2pipe)"]
        gore_pkg["gore.GoFile"]
    end

    init_cmd --> initAnal
    line_cmd --> annotateWithSourceLine
    type_cmd --> resolveTypeAt
    strarr_cmd --> extractStringSlice

    initAnal --> applyFuncSymbols
    initAnal --> findAddressCorrection
    initAnal --> getFileSectionAddress
    applyFuncSymbols --> cleanupName
    annotateWithSourceLine --> srcLineInfo
    srcLineInfo --> cleanupName
    resolveTypeAt --> lookupType

    extractStringSlice --> printStringSlice

    initAnal --> r2g2
    initAnal --> gore_pkg
    annotateWithSourceLine --> r2g2
    annotateWithSourceLine --> gore_pkg
    resolveTypeAt --> r2g2
    resolveTypeAt --> gore_pkg
    extractStringSlice --> r2g2
    extractStringSlice --> gore_pkg
```

Sources: [r2.go:35-123](), [r2.go:125-455]()

---

