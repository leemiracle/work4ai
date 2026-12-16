<!-- source: DeepWiki mcp.deepwiki.com · repo goretk/redress · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)
- [main.go](main.go)

</details>



This page introduces `redress`: what it is, what problem it solves, its two operating modes, and a map of all top-level commands. For internal architecture details (how cobra commands are wired, source file layout), see [Architecture](#1.1). For dependency details, see [Dependencies](#1.2).

---

## What is redress?

`redress` is a command-line tool for analyzing stripped Go binaries compiled with the standard Go compiler. When a Go binary is stripped, human-readable symbol names are removed — but the Go runtime still embeds substantial metadata in the binary (package names, type definitions, source file paths, line number tables). `redress` reads that metadata and surfaces it in a usable form.

The name is intentional: it tries to "re-dress" a "stripped" binary.

Sources: [README.md:1-7]()

---

## What redress extracts

Given a stripped Go binary, `redress` can recover:

| Category | Examples |
|---|---|
| Binary metadata | OS, architecture, compiler version, build ID, GoRoot |
| Package list | main, std, vendor, and unknown packages |
| Type definitions | structs, interfaces, and their methods |
| Source layout estimate | package paths, file names, function names, line ranges |
| Moduledata sections | text, types, pclntab, functab, bss, and more |
| Go module info | module path, dependencies, build settings |

Sources: [README.md:56-341]()

---

## Two operating modes

`redress` detects its environment at startup and behaves differently depending on how it is invoked.

**Operating Modes**

```mermaid
graph LR
    GoBinary["Go Binary\n(stripped)"]

    subgraph standalone["Standalone CLI Mode"]
        rootCmd["rootCmd\n(main.go)"]
        info["info"]
        packages["packages"]
        types["types"]
        source["source"]
        moduledata["moduledata"]
        gomod["gomod"]
    end

    subgraph plugin["radare2 Plugin Mode"]
        r2cmd["r2\ncommand group"]
        r2init["r2 init"]
        r2line["r2 line"]
        r2type["r2 type"]
        r2strarr["r2 strarr"]
    end

    R2["radare2\n(r2pipe / #!pipe)"]

    GoBinary -->|"path argument"| rootCmd
    GoBinary -->|"loaded into"| R2
    R2 <-->|"r2pipe JSON"| r2cmd

    rootCmd --> info
    rootCmd --> packages
    rootCmd --> types
    rootCmd --> source
    rootCmd --> moduledata
    rootCmd --> gomod
    rootCmd --> r2cmd

    r2cmd --> r2init
    r2cmd --> r2line
    r2cmd --> r2type
    r2cmd --> r2strarr
```

Sources: [main.go:31-34](), [README.md:9-11](), [README.md:343-389]()

- **Standalone mode**: `redress` is run directly on the command line with a binary file path as an argument. It reads the file, parses Go runtime structures, and prints results to stdout.
- **radare2 plugin mode**: `redress` is invoked from within a radare2 session using the `#!pipe` mechanism. It communicates with radare2 over r2pipe (JSON protocol) to read binary data and write back symbol flags and annotations.

---

## Command reference

All commands are registered to `rootCmd` in [main.go:31-34](). Each command group lives in its own source file.

| Command | Aliases | Argument | Description | Detail |
|---|---|---|---|---|
| `version` | — | — | Print redress, gore, and Go compiler versions | — |
| `info` | `metadata`, `i` | `path/to/binary` | OS, arch, compiler, build ID, GoRoot, package counts | [CLI Commands: info and gomod](#2.1) |
| `gomod` | `gosum`, `gm` | `path/to/binary` | Go module info, dependencies, build settings | [CLI Commands: info and gomod](#2.1) |
| `packages` | `pkg`, `pkgs`, `p` | `path/to/binary` | List packages by category (main, std, vendor, unknown) | [CLI Commands: packages](#2.2) |
| `types` | `type`, `typ`, `t` | `struct\|interface\|all  path/to/binary` | Emit type definitions in Go source syntax | [CLI Commands: types](#2.3) |
| `source` | `src`, `s` | `path/to/binary` | Reconstruct estimated source layout with line ranges | [CLI Commands: source](#2.4) |
| `moduledata` | `md` | `path/to/binary` | Show runtime moduledata section addresses and sizes | [CLI Commands: moduledata](#2.5) |
| `r2` | `radare`, `radare2`, `r` | *(subcommands)* | radare2 integration via r2pipe | [radare2 Integration](#3) |
| `experiment` | `exp`, `x` | — | Hidden experimental commands | — |

Sources: [main.go:36-48](), [README.md:27-54]()

---

## High-level data flow

**Standalone mode data flow**

```mermaid
graph TD
    BinaryFile["binary file\n(path argument)"]
    gore["gore\n(GoRE library)"]
    pclntab["pclntab\n(Go PC-line table)"]
    moduledata_struct["moduledata\n(Go runtime struct)"]

    BinaryFile --> gore
    gore --> pclntab
    gore --> moduledata_struct

    pclntab -->|"packages, files, funcs"| pkgCmd["packages / source\ncommands"]
    pclntab -->|"type metadata"| typesCmd["types\ncommand"]
    moduledata_struct -->|"section addresses"| mdCmd["moduledata\ncommand"]
    gore -->|"build metadata"| infoCmd["info / gomod\ncommands"]

    pkgCmd --> stdout1["stdout\n(tabular output)"]
    typesCmd --> stdout2["stdout\n(Go source syntax)"]
    mdCmd --> stdout3["stdout\n(address table)"]
    infoCmd --> stdout4["stdout\n(key-value table)"]
```

Sources: [go.mod:8](), [README.md:56-341]()

**radare2 plugin mode data flow**

```mermaid
sequenceDiagram
    participant R2 as "radare2"
    participant redress as "redress (r2 init)"
    participant gore as "gore library"
    participant r2g2 as "r2g2 (r2pipe client)"

    R2->>redress: "#!pipe redress r2 init"
    redress->>gore: "open binary via r2pipe"
    gore->>r2g2: "read binary sections"
    r2g2->>R2: "r2pipe JSON requests"
    R2->>r2g2: "binary data responses"
    gore->>redress: "packages, types, functions"
    redress->>r2g2: "emit flag commands"
    r2g2->>R2: "apply sym.* flags"
    R2->>R2: "analyze main.init, main.main"
```

Sources: [README.md:354-364](), [go.mod:6]()

---

## Key dependencies

| Library | Role |
|---|---|
| `github.com/goretk/gore` | Core Go binary parser — reads pclntab, moduledata, type info |
| `github.com/spf13/cobra` | CLI framework — `rootCmd` and all subcommands |
| `github.com/TcM1911/r2g2` | r2pipe client — bidirectional communication with radare2 |
| `github.com/cheynewallace/tabby` | Aligned table output to stdout |

For full dependency documentation including indirect dependencies, see [Dependencies](#1.2).

Sources: [go.mod:1-18]()

---

