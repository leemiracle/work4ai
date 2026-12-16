# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [main.go](main.go)

</details>



This page describes how `redress` is internally structured: its two operating modes, the cobra command wiring, and how source files map to user-facing functionality. For a high-level introduction to what `redress` does, see [Overview](#1). For documentation on individual commands, see [CLI Commands](#2) and [radare2 Integration](#3).

---

## Operating Modes

`redress` detects at runtime whether it is being invoked standalone or from within radare2 via r2pipe, and behaves accordingly.

| Mode | Trigger | Output target |
|---|---|---|
| Standalone CLI | Direct invocation with a file path argument | stdout (tabular / Go source text) |
| radare2 Plugin | Invoked via `#!pipe redress r2 ...` inside radare2 | radare2 command stream via r2pipe JSON protocol |

In standalone mode, `redress` opens the binary file directly using `gore` and prints structured text. In plugin mode, the `r2` command group communicates with a running radare2 session through `r2g2`, issuing commands to set flags and annotations on the already-loaded binary.

---

## Module Layout

The Go module is declared in [go.mod:1-18]() as `github.com/goretk/redress`. The entire codebase lives in `package main`; there are no internal sub-packages.

**Source file to command group mapping:**

| Source file | Command(s) registered |
|---|---|
| `main.go` | `rootCmd`, `version` |
| `info.go` | `info` (aliases: `metadata`, `i`) |
| `gomod.go` | `gomod` (aliases: `gosum`, `gm`) |
| `packages.go` | `packages` (aliases: `pkg`, `pkgs`, `p`) |
| `types.go` | `types` (aliases: `type`, `typ`, `t`) |
| `source.go` | `source` (aliases: `src`, `s`) |
| `moduledata.go` | `moduledata` (alias: `md`) |
| `r2.go` | `r2` (aliases: `radare`, `radare2`, `r`) and its sub-commands |
| `experiment.go` | `experiment` (aliases: `exp`, `x`; hidden) |

Sources: [main.go:1-58]()

---

## Command Registration

**Diagram: cobra command tree wired from `main.go` and per-feature source files**

```mermaid
graph TD
    main_go["main.go"]
    info_go["info.go"]
    gomod_go["gomod.go"]
    packages_go["packages.go"]
    types_go["types.go"]
    source_go["source.go"]
    moduledata_go["moduledata.go"]
    r2_go["r2.go"]
    experiment_go["experiment.go"]

    rootCmd["rootCmd\n(cobra.Command)"]

    main_go -->|"defines"| rootCmd
    main_go -->|"registers"| version["version"]
    info_go -->|"registers"| info["info\naliases: metadata, i"]
    gomod_go -->|"registers"| gomod["gomod\naliases: gosum, gm"]
    packages_go -->|"registers"| packages["packages\naliases: pkg, pkgs, p"]
    types_go -->|"registers"| types["types\naliases: type, typ, t"]
    source_go -->|"registers"| source["source\naliases: src, s"]
    moduledata_go -->|"registers"| moduledata["moduledata\nalias: md"]
    r2_go -->|"registers"| r2["r2\naliases: radare, radare2, r"]
    experiment_go -->|"registers"| experiment["experiment\naliases: exp, x\nhidden"]

    rootCmd --> version
    rootCmd --> info
    rootCmd --> gomod
    rootCmd --> packages
    rootCmd --> types
    rootCmd --> source
    rootCmd --> moduledata
    rootCmd --> r2
    rootCmd --> experiment
```

Sources: [main.go:24-49]()

Each source file calls `rootCmd.AddCommand(...)` inside its own `init()` function. Go's `init()` execution ordering ensures all commands are registered before `rootCmd.Execute()` is called in `main()` [main.go:24-28]().

---

## Entry Point

`main()` in [main.go:24-29]() is minimal: it calls `rootCmd.Execute()` and exits with code 1 on error. All behavior is delegated to cobra.

```
main()
  └─ rootCmd.Execute()       // cobra dispatches to subcommand
       └─ <subcommand>.Run   // defined in the corresponding .go file
```

Version strings (`redressVersion`, `goreVersion`, `compilerVersion`) are declared as package-level `var` in [main.go:20-22]() and injected at compile time via linker `-X` flags. See [Build System](#4.1) for details on how this is done.

---

## Standalone Mode Data Flow

**Diagram: data flow for standalone CLI commands**

```mermaid
flowchart LR
    binary["Binary file\n(path argument)"]
    gore["gore.Open()\ngore.GoFile"]
    cmd_info["info.go\nRun handler"]
    cmd_pkgs["packages.go\nRun handler"]
    cmd_types["types.go\nRun handler"]
    cmd_src["source.go\nRun handler"]
    cmd_md["moduledata.go\nRun handler"]
    tabby["tabby\n(table formatter)"]
    gofmt["go/format\n(type pretty-print)"]
    stdout["stdout"]

    binary -->|"file path"| gore
    gore --> cmd_info
    gore --> cmd_pkgs
    gore --> cmd_types
    gore --> cmd_src
    gore --> cmd_md
    cmd_info --> tabby --> stdout
    cmd_pkgs --> tabby
    cmd_types --> gofmt --> stdout
    cmd_src --> stdout
    cmd_md --> tabby
```

Sources: [go.mod:5-10]()

All standalone commands accept a binary file path as a positional argument, open the file through `gore`, and write formatted output to stdout. `tabby` is used for tabular output (packages, info, moduledata). `go/format` is used to emit valid Go syntax for type definitions.

---

## radare2 Plugin Mode Data Flow

**Diagram: data flow for r2 plugin mode**

```mermaid
flowchart LR
    r2proc["radare2 process\n(binary already loaded)"]
    r2pipe["r2pipe\n(stdin/stdout JSON)"]
    r2g2["r2g2\n(TcM1911/r2g2)"]
    r2_go["r2.go\nr2 command group"]
    gore_r2["gore\n(reads binary via r2pipe)"]
    flags["radare2 flags\n(sym.*, type.*)"]
    annots["line annotations\non function boundaries"]

    r2proc <-->|"#!pipe protocol"| r2pipe
    r2pipe <--> r2g2
    r2g2 <--> r2_go
    r2_go --> gore_r2
    r2_go -->|"flag commands"| flags
    r2_go -->|"CCu commands"| annots
    flags --> r2proc
    annots --> r2proc
```

Sources: [go.mod:6](), [README.md:343-388]()

In plugin mode, `r2g2` wraps the r2pipe communication. `redress` reads binary data through radare2 (rather than opening the file directly) and issues radare2 commands to apply function symbols, type flags, and source line annotations back into the running session.

---

## Dependency Roles

For full dependency details see [Dependencies](#1.2). A brief mapping of each direct dependency to the architectural layer it serves:

| Package | Role in architecture |
|---|---|
| `github.com/goretk/gore` | Core analysis engine; parses Go binary internals (pclntab, moduledata, types) |
| `github.com/spf13/cobra` | CLI framework; provides `rootCmd` and subcommand dispatch |
| `github.com/TcM1911/r2g2` | r2pipe communication layer for plugin mode |
| `github.com/cheynewallace/tabby` | Tabular output formatting for standalone mode |

Sources: [go.mod:5-10]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page documents all external libraries declared in [go.mod:1-18]() — their versions, roles, and how they fit into `redress`. It covers both direct dependencies (explicitly used in `redress` source code) and indirect dependencies (pulled in transitively). For information on how the CLI commands are structured on top of these libraries, see [Architecture](#1.1). For how the radare2 integration specifically uses `r2g2`, see [radare2 Integration](#3).

---

## Direct Dependencies

These four packages are imported directly by `redress` source code.

| Package | Version | Role |
|---|---|---|
| `github.com/goretk/gore` | `v0.11.5` | Core Go binary analysis engine |
| `github.com/spf13/cobra` | `v1.8.1` | CLI command-tree framework |
| `github.com/TcM1911/r2g2` | `v0.3.2` | radare2 plugin communication (r2pipe protocol) |
| `github.com/cheynewallace/tabby` | `v1.1.1` | Tabular terminal output formatter |

Sources: [go.mod:5-10]()

---

### `gore` — Go Binary Analysis Engine

`gore` is the foundational library. It parses stripped Go binaries and exposes structured data about packages, types, functions, source files, and moduledata. Every CLI command in `redress` that reads from a binary delegates parsing to `gore`.

Key `gore` capabilities used by `redress`:

| `gore` API area | Used by `redress` command |
|---|---|
| Package enumeration | `packages` |
| Type definitions (structs, interfaces) | `types` |
| Source layout reconstruction | `source` |
| Moduledata section addresses | `moduledata` |
| Binary metadata (OS, arch, compiler) | `info` |
| Go module graph | `gomod` |
| Function/method symbol tables | `r2` (init, line, type) |

Sources: [go.mod:8]()

---

### `cobra` — CLI Framework

`cobra` provides the command/subcommand structure, flag parsing, and alias support. `rootCmd` is the top-level `cobra.Command`, and every command file registers a child command to it.

`cobra` itself depends on `pflag` (see [Indirect Dependencies](#indirect-dependencies) below) and, on Windows, `mousetrap`.

Sources: [go.mod:9]()

---

### `r2g2` — radare2 Plugin Bridge

`r2g2` implements the r2pipe JSON protocol that allows `redress` to act as an embedded radare2 plugin. When `redress` runs in plugin mode (via the `r2` command group), it uses `r2g2` to:

- Receive commands from the radare2 session.
- Send flag definitions, comments, and symbol annotations back to radare2.

Sources: [go.mod:6]()

---

### `tabby` — Table Formatter

`tabby` wraps Go's `text/tabwriter` with a simplified API for producing aligned tabular output in the terminal. It is used in `info` and other commands when displaying key-value or columnar data.

Sources: [go.mod:7]()

---

## Indirect Dependencies

These packages are not imported directly by `redress` but are required transitively.

| Package | Version | Pulled in by | Role |
|---|---|---|---|
| `github.com/blacktop/go-dwarf` | `v1.0.10` | `gore` | DWARF debug format parsing |
| `github.com/blacktop/go-macho` | `v1.1.233` | `gore` | Mach-O binary format parsing (macOS) |
| `github.com/inconshreveable/mousetrap` | `v1.1.0` | `cobra` | Windows Explorer double-click detection |
| `github.com/spf13/pflag` | `v1.0.5` | `cobra` | POSIX-compliant flag parsing |
| `golang.org/x/arch` | `v0.11.0` | `gore` | Architecture-level instruction utilities |

Sources: [go.mod:12-18]()

---

#### Why `go-dwarf` and `go-macho`?

`gore` must parse several binary formats to support the range of platforms where Go binaries are compiled. `go-macho` handles the Mach-O container format used on macOS/Darwin, while `go-dwarf` handles DWARF debug sections that may be embedded in binaries (even partially stripped ones). Neither library is called directly from `redress` code.

#### Why `golang.org/x/arch`?

`gore` uses `x/arch` for low-level architecture-specific disassembly and instruction parsing when inspecting function prologues and related structures inside Go binaries.

#### Why `mousetrap` and `pflag`?

`mousetrap` is a `cobra` dependency for Windows: it detects when a CLI binary is launched by double-clicking in Explorer and shows a prompt instead of immediately exiting. `pflag` is `cobra`'s flag-parsing backend, providing POSIX-style `--flag` syntax.

Sources: [go.mod:12-18](), [go.sum:3-6]()

---

## Dependency Graph

**Figure: Dependency relationships between `redress`, direct libraries, and their transitive requirements.**

```mermaid
graph TD
    redress["redress"]

    subgraph direct["Direct Dependencies"]
        gore["github.com/goretk/gore\nv0.11.5"]
        cobra["github.com/spf13/cobra\nv1.8.1"]
        r2g2["github.com/TcM1911/r2g2\nv0.3.2"]
        tabby["github.com/cheynewallace/tabby\nv1.1.1"]
    end

    subgraph indirect["Indirect Dependencies"]
        godwarf["github.com/blacktop/go-dwarf\nv1.0.10"]
        gomacho["github.com/blacktop/go-macho\nv1.1.233"]
        mousetrap["github.com/inconshreveable/mousetrap\nv1.1.0"]
        pflag["github.com/spf13/pflag\nv1.0.5"]
        xarch["golang.org/x/arch\nv0.11.0"]
    end

    redress --> gore
    redress --> cobra
    redress --> r2g2
    redress --> tabby

    gore --> godwarf
    gore --> gomacho
    gore --> xarch
    cobra --> mousetrap
    cobra --> pflag
```

Sources: [go.mod:1-18]()

---

## Dependency-to-Functionality Mapping

**Figure: How each direct dependency maps to specific `redress` commands and source constructs.**

```mermaid
graph LR
    subgraph deps["Direct Dependencies"]
        gore["gore\nv0.11.5"]
        cobra["cobra\nv1.8.1"]
        r2g2["r2g2\nv0.3.2"]
        tabby["tabby\nv1.1.1"]
    end

    subgraph commands["redress Commands / Files"]
        info["info\ninfo.go"]
        gomod["gomod\ngomod.go"]
        packages["packages\npackages.go"]
        types["types\ntypes.go"]
        source["source\nsource.go"]
        moduledata["moduledata\nmoduledata.go"]
        r2cmd["r2\nr2.go"]
        main["rootCmd\nmain.go"]
    end

    gore --> info
    gore --> gomod
    gore --> packages
    gore --> types
    gore --> source
    gore --> moduledata
    gore --> r2cmd

    cobra --> main
    cobra --> info
    cobra --> gomod
    cobra --> packages
    cobra --> types
    cobra --> source
    cobra --> moduledata
    cobra --> r2cmd

    r2g2 --> r2cmd

    tabby --> info
    tabby --> packages
    tabby --> moduledata
```

Sources: [go.mod:5-10]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



This page covers the standalone CLI mode of `redress`: how to invoke it, what top-level commands are available, their aliases, and required arguments. It serves as the index for the command reference documentation.

For the radare2 plugin mode (the `r2` command group), see [radare2 Integration](#3).

---

## Overview

`redress` uses [cobra](https://github.com/spf13/cobra) for its command-line interface. All top-level commands are registered against `rootCmd` in [main.go:31-34](). The `main` function simply calls `rootCmd.Execute()` and writes any error to stderr [main.go:24-29]().

In standalone mode, most commands accept a single positional argument: the path to the Go binary being analyzed. The binary is read directly from disk; no external tools are required.

---

## Command Tree

**Figure: `rootCmd` command hierarchy**

```mermaid
graph TD
    rootCmd["rootCmd\n(redress)"]

    rootCmd --> version["version"]
    rootCmd --> info["info\naliases: metadata, i"]
    rootCmd --> gomod["gomod\naliases: gosum, gm"]
    rootCmd --> packages["packages\naliases: pkg, pkgs, p"]
    rootCmd --> types["types\naliases: type, typ, t"]
    rootCmd --> source["source\naliases: src, s"]
    rootCmd --> moduledata["moduledata\nalias: md"]
    rootCmd --> r2["r2\naliases: radare, radare2, r"]
    rootCmd --> experiment["experiment\naliases: exp, x\nhidden: true"]

    types --> offset["offset\n(sub-command)"]
    moduledata --> dump["dump\n(sub-command)"]
    r2 --> init_["init"]
    r2 --> line["line"]
    r2 --> type_["type"]
    r2 --> strarr["strarr"]
```

Sources: [main.go:31-48]()

---

## Command Summary

| Command | Aliases | Argument(s) | Description | Details |
|---|---|---|---|---|
| `version` | — | none | Prints redress, GoRE, and Go compiler versions. | — |
| `info` | `metadata`, `i` | `path/to/binary` | Prints OS, architecture, compiler version, build ID, GoRoot, and package counts. | [info and gomod](#2.1) |
| `gomod` | `gosum`, `gm` | `path/to/binary` | Displays `go.mod` information embedded in the binary, including module dependencies and build settings. | [info and gomod](#2.1) |
| `packages` | `pkg`, `pkgs`, `p` | `path/to/binary` | Lists packages categorized as main, std, vendor, or unknown. | [packages](#2.2) |
| `types` | `type`, `typ`, `t` | `struct\|interface\|all  path/to/binary` | Prints type definitions. Supports a `offset` sub-command for address-based lookup. | [types](#2.3) |
| `source` | `src`, `s` | `path/to/binary` | Reconstructs an estimated source layout: packages, files, and functions with line ranges. | [source](#2.4) |
| `moduledata` | `md` | `path/to/binary` | Shows sections extracted from the Go runtime `moduledata` structure. Supports a `dump` sub-command. | [moduledata](#2.5) |
| `r2` | `radare`, `radare2`, `r` | — | Entry point for radare2 plugin sub-commands (`init`, `line`, `type`, `strarr`). | [radare2 Integration](#3) |
| `experiment` | `exp`, `x` | varies | Hidden experimental commands. Not documented. | — |

Sources: [main.go:36-48](), [README.md:26-54]()

---

## The `version` Command

`version` is registered inline in [main.go:37-48]() and is self-contained. It prints a table with three rows using the `tabby` library:

| Field | Source |
|---|---|
| `Version` | `redressVersion` — injected at link time via `-X` |
| `GoRE` | `goreVersion` — injected at link time via `-X` |
| `Go` | `compilerVersion` — injected at link time via `-X` |

The three variables are declared at [main.go:20-22](). Their values are set by the build system at compile time. Refer to [Build System](#4.1) for how linker flags inject these strings.

Example output:

```
______         _
| ___ \       | |
| |_/ /___  __| |_ __ ___ ___ ___
|    // _ \/ _  | '__/ _ / __/ __|
| |\ |  __| (_| | | |  __\__ \__ \
\_| \_\___|\__,_|_|  \___|___|___/

Version:  v1.x.x
GoRE:     v0.x.x
Go:       go1.21
```

Sources: [main.go:37-48]()

---

## Argument Conventions

**Figure: How a binary path flows from CLI to analysis**

```mermaid
flowchart LR
    user["User invokes:\nredress COMMAND [flags] BINARY_PATH"]
    cobra["cobra parses args\nrootCmd.Execute()"]
    cobraArgs["args[0] = binary path\npassed to gore.OpenFile()"]
    gore["gore library\n(GoRE reader)"]

    user --> cobra
    cobra --> cobraArgs
    cobraArgs --> gore
    gore --> output["Structured output\n(tabby table or\ngo/format source)"]
```

- Every standalone command (except `version`) takes the binary path as its last positional argument, resolved from `args[0]` inside each command's `Run` function.
- `redress` does not modify the binary; analysis is read-only.
- If the file cannot be opened or parsed as a Go binary, an error is printed to stderr and the process exits with a non-zero status.

Sources: [main.go:24-29](), [README.md:19-25]()

---

## Sub-page Index

The following pages document each command group in detail:

- **[info and gomod](#2.1)** — binary metadata: OS, arch, compiler version, build ID, GoRoot, module info, build settings.
- **[packages](#2.2)** — package listing with `--std`, `--vendor`, `--unknown`, `--filepath` flags.
- **[types](#2.3)** — type extraction (`struct`, `interface`, `all` modes), `--methods`, `--std`, `--vendor` flags, and the `offset` sub-command.
- **[source](#2.4)** — source tree reconstruction with per-file function line ranges.
- **[moduledata](#2.5)** — runtime `moduledata` section addresses/sizes and the `dump` sub-command.

---

# Page: info and gomod

# info and gomod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exp.go](exp.go)
- [go.mod](go.mod)
- [info.go](info.go)

</details>



This page documents the `info` and `gomod` commands defined in [info.go](). Both commands accept a single path argument pointing to a compiled Go binary and extract metadata embedded in it at build time. They are part of the standalone CLI mode of redress. For a summary of all CLI commands, see [CLI Commands](#2).

---

## Command Overview

Both commands are registered in the `init()` function in [info.go:18-41]().

| Command | Aliases | Argument | Description |
|---------|---------|----------|-------------|
| `info` | `metadata`, `i` | `path/to/go/file` | Print a summary of binary metadata |
| `gomod` | `gosum`, `gm` | `/path/to/go/file` | Display Go module dependency information |

Neither command defines any flags beyond the standard cobra defaults.

---

## `info` Command

### What it reports

The `info` command calls `listInfo` [info.go:43-103](), which opens the binary using `gore.Open` and queries several fields. The output is a two-column table rendered by `tabby`.

| Field | Source | Notes |
|-------|--------|-------|
| `OS` | `f.FileInfo.OS` | Operating system target |
| `Arch` | `f.FileInfo.Arch` | CPU architecture |
| `Compiler` | `f.GetCompilerVersion()` | Version trimmed of `"go"` prefix, with build date |
| `Build ID` | `f.BuildID` | Only printed if non-empty |
| `GoRoot` | `f.GetGoRoot()` | Embedded Go root path |
| `Main root` | first package where `Name == "main"` | Filesystem path of the main package |
| `# main` | `f.GetPackages()` | Count of main packages |
| `# std` | `f.GetSTDLib()` | Count of standard library packages |
| `# vendor` | `f.GetVendors()` | Count of vendored packages |
| `# unknown` | `f.GetUnknown()` | Count of unclassified packages; omitted if zero |
| Build settings | `f.BuildInfo.ModInfo.Settings` | Key/value pairs (e.g. `GOARCH`, `CGO_ENABLED`, VCS fields) |

Build settings are only printed when `f.BuildInfo != nil && f.BuildInfo.ModInfo != nil` and the `Settings` slice is non-empty [info.go:96-100]().

### Data flow diagram

**Diagram: `listInfo` data flow**

```mermaid
flowchart TD
    A["listInfo(fileStr)"] --> B["filepath.Abs(fileStr)"]
    B --> C["gore.Open(fp)"]
    C --> D["f.FileInfo.OS / f.FileInfo.Arch"]
    C --> E["f.GetCompilerVersion()"]
    C --> F["f.BuildID"]
    C --> G["f.GetGoRoot()"]
    C --> H["f.GetPackages()"]
    H --> I["f.GetSTDLib()"]
    H --> J["f.GetVendors()"]
    H --> K["f.GetUnknown()"]
    C --> L["f.BuildInfo.ModInfo.Settings"]
    D --> M["tabby.AddLine(...)"]
    E --> M
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    M --> N["t.Print()"]
```

Sources: [info.go:43-103]()

---

## `gomod` Command

### What it reports

The `gomod` command calls `listModInfo` [info.go:105-153](), which opens the binary and reads the embedded Go module graph from `f.BuildInfo.ModInfo`. Output is a five-column table rendered by `tabby`.

| Column | Source field | Description |
|--------|-------------|-------------|
| `Type` | literal `"main"` or `"dep"` / `"replacement"` | Role of the entry |
| `Name` | `mod.Main.Path` or `m.Path` | Module import path |
| `Version` | `mod.Main.Version` or `m.Version` | Semver string |
| `Replaced by` | `m.Replace.Path` | Non-empty only for replaced deps |
| `Hash` | `mod.Main.Sum` or `m.Sum` | `go.sum`-style hash |

When a dependency has a `Replace` directive (`m.Replace != nil`), two rows are emitted: one for the original path typed `dep`, and one for the replacement path typed `replacement` [info.go:143-149]().

The main module path falls back to `mod.Path` (from `BuildInfo`) when `mod.Main.Path` is empty [info.go:137-140]().

### Data flow diagram

**Diagram: `listModInfo` data flow**

```mermaid
flowchart TD
    A["listModInfo(fileStr)"] --> B["filepath.Abs(fileStr)"]
    B --> C["gore.Open(fp)"]
    C --> D{"f.BuildInfo == nil?"}
    D -- "yes" --> E["stderr: No build info found"]
    D -- "no" --> F{"f.BuildInfo.ModInfo == nil?"}
    F -- "yes" --> G["stderr: No mod info found"]
    F -- "no" --> H["mod := f.BuildInfo.ModInfo"]
    H --> I["tabby.AddHeader(Type, Name, Version, Replaced by, Hash)"]
    H --> J["mainPath resolution\nmod.Main.Path or mod.Path"]
    J --> K["t.AddLine(main, mainPath, ...)"]
    H --> L["range mod.Deps"]
    L --> M{"m.Replace != nil?"}
    M -- "yes" --> N["t.AddLine(dep, ...)\nt.AddLine(replacement, ...)"]
    M -- "no" --> O["t.AddLine(dep, ...)"]
    K --> P["t.Print()"]
    N --> P
    O --> P
```

Sources: [info.go:105-153]()

---

## Error Behavior

Both commands share the same file-opening pattern. Errors are written to `os.Stderr` and the process exits with code 1 for fatal errors.

| Condition | Command | Behavior |
|-----------|---------|----------|
| `filepath.Abs` fails | both | `os.Exit(1)` |
| `gore.Open` fails | both | `os.Exit(1)` |
| `f.BuildInfo == nil` | `gomod` | print to stderr, `return` (no exit) |
| `f.BuildInfo.ModInfo == nil` | `gomod` | print to stderr, `return` (no exit) |
| `GetCompilerVersion()` fails | `info` | field silently omitted |
| `GetGoRoot()` fails | `info` | field silently omitted |
| `GetPackages()` fails | `info` | all package count fields omitted |
| `len(unknown) == 0` | `info` | `# unknown` row omitted |

Sources: [info.go:43-103](), [info.go:105-153]()

---

## Command Registration

Both commands are registered via `init()` in [info.go:18-41](), which runs at program startup and adds them to `rootCmd` defined in `main.go`.

**Diagram: command registration**

```mermaid
graph LR
    init["init() in info.go"] --> infoCMD["infoCMD\nUse: info\nAliases: metadata, i\nRun: listInfo(args[0])"]
    init --> gomodCMD["gomodCMD\nUse: gomod\nAliases: gosum, gm\nRun: listModInfo(args[0])"]
    infoCMD --> rootCmd["rootCmd"]
    gomodCMD --> rootCmd
```

Sources: [info.go:18-41]()

---

## Dependencies

Both commands depend on two direct libraries declared in [go.mod:5-10]():

| Library | Role |
|---------|------|
| `github.com/goretk/gore` | Opens and parses Go binaries; provides `gore.Open`, `FileInfo`, `BuildInfo`, `GetCompilerVersion`, `GetPackages`, etc. |
| `github.com/cheynewallace/tabby` | Formats and prints aligned two-column or multi-column tables to stdout |
| `github.com/spf13/cobra` | Provides `cobra.Command` for CLI registration and argument validation |

For a full dependency listing and the roles of indirect dependencies, see [Dependencies](#1.2).

---

# Page: packages

# packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [pkg.go](pkg.go)

</details>



This page documents the `packages` command (and its aliases `pkg`, `pkgs`, `p`). It covers how the command categorizes packages found in a stripped Go binary, the available flags that control which categories are shown, the version extraction logic, and example output shapes.

For broader context on how this command fits into the full CLI, see the CLI Commands overview at [2](#2). For commands that reconstruct a source-level view including package paths and function signatures, see [2.4](#2.4).

---

## Purpose

The `packages` command extracts the list of Go packages embedded in a compiled binary and prints them in a tabular format. By default only the binary's own (main) packages are shown. Optional flags expose standard library packages, third-party/vendor packages, and packages that `gore` could not classify.

---

## Command Registration

The command is defined entirely in [pkg.go:18-47](). It is wired into the root command by calling `rootCmd.AddCommand(pkgCmd)` at the end of the `init()` function.

**Command metadata**

| Field | Value |
|---|---|
| `Use` | `packages path/to/go/file` |
| Aliases | `pkg`, `pkgs`, `p` |
| Argument count | Exactly 1 (path to binary) |
| Short description | `List packages.` |

**Flags**

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--std` | `-s` | bool | false | Include standard library packages |
| `--vendor` | `-v` | bool | false | Include third-party/vendor packages |
| `--unknown` | `-u` | bool | false | Include unclassified packages |
| `--filepath` | `-f` | bool | false | Include the on-disk filepath column |

Sources: [pkg.go:25-46]()

---

## Package Categories

`gore` (the underlying analysis library) classifies every package it finds into one of four buckets. `redress` exposes them as separate display groups.

**Call flow for category retrieval**

```mermaid
flowchart TD
    listPackages["listPackages()"]
    GetPackages["f.GetPackages()\n(main + related)"]
    GetVendors["f.GetVendors()\n(3rd party)"]
    GetSTDLib["f.GetSTDLib()\n(standard library)"]
    GetUnknown["f.GetUnknown()\n(unclassified)"]

    listPackages --> GetPackages
    listPackages -->|"opts.vend == true"| GetVendors
    listPackages -->|"opts.std == true"| GetSTDLib
    listPackages -->|"opts.unk == true"| GetUnknown

    GetPackages --> printPackages1["printPackages(\"Packages\", ...)"]
    GetVendors --> printPackages2["printPackages(\"Vendors\", ...)"]
    GetSTDLib --> printPackages3["printPackages(\"Standard Library Packages\", ...)"]
    GetUnknown --> printPackages4["printPackages(\"Unknown Packages\", ...)"]
```

Sources: [pkg.go:56-92]()

| Category | Header printed | Enabled by default | Flag to enable |
|---|---|---|---|
| Main / related | `Packages` | ✓ | — |
| Vendors | `Vendors` | ✗ | `--vendor` / `-v` |
| Standard library | `Standard Library Packages` | ✗ | `--std` / `-s` |
| Unknown | `Unknown Packages` | ✗ | `--unknown` / `-u` |

Sources: [pkg.go:75-91]()

---

## Execution Flow

```mermaid
flowchart LR
    CLI["CLI arg\n(binary path)"]
    abs["filepath.Abs()"]
    goreOpen["gore.Open(fp)"]
    listPackagesOptions["listPackagesOptions\n{std, vend, unk, fp}"]
    listPackages["listPackages()"]
    printPackages["printPackages()"]
    tabby["tabby.New()\n(table renderer)"]

    CLI --> abs
    abs --> goreOpen
    goreOpen --> listPackages
    listPackagesOptions --> listPackages
    listPackages --> printPackages
    printPackages --> tabby
    tabby --> stdout["stdout"]
```

Sources: [pkg.go:31-37](), [pkg.go:56-92](), [pkg.go:94-124]()

---

## Output Format

Output is produced by `printPackages` [pkg.go:94-124](). Packages within each category are sorted alphabetically by `Name` before printing.

**Without `--filepath`**

```
Name         Version
...          ...
```

**With `--filepath` (`-f`)**

```
Name         Version     Path
...          ...         ...
```

The `Version` column is populated by inspecting the `Filepath` field of each `gore.Package`. If the path contains an `@` character (the standard Go module cache separator), the segment immediately following it — up to the next `/` — is treated as the version string. If no `@` is present, the version column is left empty.

```
gore.Package.Filepath: ".../pkg/mod/github.com/foo/bar@v1.2.3/internal/baz"
                                                        ^^^^^^^^
                                                        extracted version: v1.2.3
```

Sources: [pkg.go:107-121]()

---

## Data Structures

```mermaid
classDiagram
    class listPackagesOptions {
        +bool std
        +bool vend
        +bool unk
        +bool fp
    }

    class gore_Package {
        +string Name
        +string Filepath
    }

    class listPackages {
        <<function>>
        fileStr string
        opts listPackagesOptions
    }

    class printPackages {
        <<function>>
        header string
        pkgs []Package
        fp bool
    }

    listPackages --> listPackagesOptions : "uses"
    listPackages --> printPackages : "calls"
    printPackages --> gore_Package : "iterates"
```

Sources: [pkg.go:49-54](), [pkg.go:56-92](), [pkg.go:94-124]()

---

## Error Handling

| Condition | Output | Exit code |
|---|---|---|
| `filepath.Abs()` fails | `Failed to parse the filepath: <err>.` to stderr | 1 |
| `gore.Open()` fails | `Error when opening the file: <err>.` to stderr | 1 |
| `f.GetPackages()` fails | `Error when parsing packages: <err>.` to stderr | 1 |
| `f.GetVendors()` / `f.GetSTDLib()` / `f.GetUnknown()` fail | Silently ignored (errors are discarded) | — |

The three vendor/std/unknown calls deliberately discard their error returns [pkg.go:79-90]() because the initial `GetPackages()` call already performed the underlying parse. If that succeeded, the follow-up calls are expected to succeed as well.

Sources: [pkg.go:57-74]()

---

# Page: types

# types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [type.go](type.go)

</details>



This page documents the `types` command and its `offset` sub-command. These commands extract type information embedded in a stripped Go binary and print it as valid Go source syntax. For information about how packages are listed and categorized, see [2.2](#2.2). For source-level reconstruction of functions and files, see [2.4](#2.4).

---

## Overview

Go binaries compiled without stripping retain rich type metadata in the binary's data sections. The `types` command uses the `gore` library to parse that metadata and reconstruct struct and interface definitions in readable Go source form. The `offset` sub-command locates a single type by its in-memory virtual address.

**Command registration:** [`type.go:27-118`]()

---

## Command Syntax

```
redress types {struct|interface|all} path/to/binary [flags]
redress types offset address path/to/binary [flags]
```

| Alias | Valid |
|-------|-------|
| `types` | canonical |
| `type` | alias |
| `typ` | alias |
| `t` | alias |

---

## Modes

The first positional argument selects what type category to display. Exactly one mode must be specified; the mode and the file path can appear in either order.

| Mode | Behavior |
|---|---|
| `struct` | Print only types whose `reflect.Kind` is `reflect.Struct` |
| `interface` | Print only types whose `reflect.Kind` is `reflect.Interface` |
| `all` | Print all types; struct and interface definitions are formatted, others are printed via `typ.String()` |

Providing more than one mode simultaneously is an error:

> `struct`, `interface` and `all` are mutually exclusive. Only one can be used at the time.

Sources: [`type.go:33-69`]()

---

## Flags

| Flag | Short | Default | Description |
|---|---|---|---|
| `--std` | `-s` | `false` | Include types from standard library packages |
| `--vendor` | `-v` | `false` | Include types from vendor/third-party packages |
| `--methods` | `-m` | `false` | Append method definitions after each type |
| `--version` | — | `assumedGoVersion` | Fallback compiler version string if auto-detection fails |

Sources: [`type.go:80-83`]()

---

## How Type Filtering Works

The `printTypes` function applies filtering before emitting any type definition. The filtering logic operates on each `*gore.GoType` value returned by `f.GetTypes()`.

**Filtering diagram:**

```mermaid
flowchart TD
    GetTypes["f.GetTypes()"]
    VendorCheck{"\"--vendor\" not set\nAND path contains\n\"/vendor/\""}
    StdCheck{"\"--std\" not set\nAND gore.IsStandardLibrary()\nOR name prefix map.*"}
    KindCheck{"typ.Kind"}
    StructDef["gore.StructDef(typ)"]
    InterfaceDef["gore.InterfaceDef(typ)"]
    AllPrint["fmt via typ.String()"]
    MethodDef["gore.MethodDef(typ)\n(if --methods and len(Methods) > 0)"]
    Skip["skip"]
    Format["go/format.Source()"]
    Print["fmt.Println(buf)"]

    GetTypes --> VendorCheck
    VendorCheck -->|"yes"| Skip
    VendorCheck -->|"no"| StdCheck
    StdCheck -->|"yes"| Skip
    StdCheck -->|"no"| KindCheck
    KindCheck -->|"struct mode"| StructDef
    KindCheck -->|"interface mode"| InterfaceDef
    KindCheck -->|"all mode, other kind"| AllPrint
    StructDef --> Format
    InterfaceDef --> Format
    Format --> Print
    AllPrint --> MethodDef
    StructDef --> MethodDef
    MethodDef --> Print
```

Sources: [`type.go:162-219`]()

---

## Go Source Formatting

Struct and interface definitions are passed through `go/format.Source` to produce properly indented, canonical Go syntax. Because package-qualified names use a `.` separator (e.g. `sync.Mutex`) and `go/format` cannot parse those as identifiers, the code temporarily replaces `.` with `____` before formatting and restores it afterwards.

```
gore.StructDef(typ)  →  replace "." → "____"  →  format.Source()  →  replace "____" → "."  →  buf
```

If `format.Source` returns an error (e.g. the recovered source is not well-formed), the raw string from `gore.StructDef` or `gore.InterfaceDef` is used as a fallback.

Sources: [`type.go:184-208`]()

---

## The `offset` Sub-command

```
redress types offset <address> path/to/binary [--version <goversion>]
```

The `offset` sub-command resolves a single type by its virtual memory address. This is useful when a disassembler shows a reference to an unknown type at a known address.

**Flow:**

```mermaid
sequenceDiagram
    participant "CLI args" as args
    participant "strconv.ParseUint" as parse
    participant "gore.Open" as open
    participant "file.SetGoVersion" as setver
    participant "lookupType" as lookup

    args ->> parse: "args[0] (address string)"
    parse -->> args: "uint64 addr"
    args ->> open: "args[1] (file path)"
    open -->> args: "*gore.GoFile"
    args ->> setver: "(if --version provided)"
    args ->> lookup: "lookupType(file, addr)"
```

The address argument is parsed with `strconv.ParseUint` using base 0 (accepts hex `0x...` or decimal). If parsing fails, an error is printed and the function returns without opening the file.

Sources: [`type.go:85-118`]()

---

## Code Entity Map

```mermaid
graph TD
    typCmd["typCmd\n(cobra.Command)\ntype.go:27"]
    typeOffsetCmd["typeOffsetCmd\n(cobra.Command)\ntype.go:85"]
    listTypesOptions["listTypesOptions\n(struct)\ntype.go:121"]
    listTypes["listTypes()\ntype.go:131"]
    printTypes["printTypes()\ntype.go:162"]
    lookupType["lookupType()\ntype.go:112"]
    goreGetTypes["f.GetTypes()\n(gore.GoFile)"]
    goreStructDef["gore.StructDef()"]
    goreInterfaceDef["gore.InterfaceDef()"]
    goreMethodDef["gore.MethodDef()"]
    goreIsStd["gore.IsStandardLibrary()"]
    goformat["go/format.Source()"]
    rootCmd["rootCmd\nmain.go"]

    rootCmd --> typCmd
    typCmd --> typeOffsetCmd
    typCmd -->|"Run"| listTypes
    typeOffsetCmd -->|"Run"| lookupType
    listTypes --> listTypesOptions
    listTypes --> goreGetTypes
    listTypes --> printTypes
    printTypes --> goreStructDef
    printTypes --> goreInterfaceDef
    printTypes --> goreMethodDef
    printTypes --> goreIsStd
    printTypes --> goformat
```

Sources: [`type.go:1-239`]()

---

## Error Handling

| Condition | Behavior |
|---|---|
| Both/none of `struct`, `interface`, `all` given | Print to stderr, `os.Exit(1)` |
| File cannot be opened | Print to stderr, `os.Exit(1)` |
| `f.GetTypes()` fails | Print error with hint to use `--version`, `os.Exit(1)` |
| Invalid address in `offset` | Print error, return (no exit) |
| `format.Source` fails | Fall back to raw definition string |

Sources: [`type.go:63-69`](), [`type.go:138-157`](), [`type.go:186-191`]()

---

## Version Fallback

`gore` auto-detects the Go compiler version used to build the binary; some type encoding details changed between versions. If detection fails, `GetTypes()` will return an error. The `--version` flag passes a version string to `file.SetGoVersion()` before type enumeration begins. The default value for `--version` on `typCmd` is the package-level constant `assumedGoVersion`; on `typeOffsetCmd` the default is an empty string (no fallback is applied unless explicitly provided).

Sources: [`type.go:83`](), [`type.go:115`](), [`type.go:145-149`](), [`type.go:104-110`]()

---

# Page: source

# source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [src.go](src.go)

</details>



This page covers the `source` command (aliases: `src`, `s`), which reconstructs an estimated source code layout from a compiled Go binary. It shows the package hierarchy, source file names, and function definitions with estimated line numbers as they existed at compile time.

For documentation on how packages are categorized, see [packages](#2.2). For type reconstruction output, see [types](#2.3).

---

## Purpose

Go binaries compiled without stripping retain enough metadata in the `pclntab` (PC-line table) structure for `redress` to reconstruct an approximation of the original source tree. The `source` command surfaces this data as a human-readable layout:

```
Package <name>: <original filepath>
    <source_file.go>
        func FunctionName (lines X–Y)
        ...
```

This is useful for understanding the structure of an unfamiliar binary without access to the original source code.

---

## Command Registration

The command is defined and registered in [src.go:16-44]().

**Command definition summary:**

| Field | Value |
|---|---|
| `Use` | `source path/to/go/file` |
| `Aliases` | `src`, `s` |
| `Args` | Exactly 1 (path to binary) |
| `Short` | `Source Code Projection.` |

The command is added to `rootCmd` via `rootCmd.AddCommand(pkgSrc)` at [src.go:44]().

---

## Flags

| Flag | Short | Type | Default | Description |
|---|---|---|---|---|
| `--std` | `-s` | bool | `false` | Include standard library packages |
| `--vendor` | `-v` | bool | `false` | Include 3rd-party/vendor packages |
| `--unknown` | `-u` | bool | `false` | Include unidentified packages |
| `--include` | `-i` | `[]string` | `nil` | Include specific named packages (comma-separated or repeated flag) |

Sources: [src.go:39-42]()

By default, only the main application packages are shown. Standard library, vendor, and unknown packages are excluded unless explicitly requested.

The `--include` flag allows fine-grained control: individual package names can be included without enabling their entire category. For example, passing `--include crypto/tls` will include that one package regardless of whether `--std` is set.

---

## Execution Flow

**Title: source command execution flow**

```mermaid
flowchart TD
    CLI["\"source <binary>\" invocation"]
    listSrc["listSrc(fileStr, opts listSrcOptions)"]
    goreOpen["gore.Open(fp)"]
    GetPackages["f.GetPackages()"]
    GetVendors["f.GetVendors()"]
    GetSTDLib["f.GetSTDLib()"]
    GetUnknown["f.GetUnknown()"]
    filterInclude["\"filter by opts.include\nor append all\""]
    printFolderStructures["printFolderStructures(f, pkgs)"]
    GetSourceFiles["f.GetSourceFiles(p)"]
    output["\"stdout: Package ... File ... Function ...\""]

    CLI --> listSrc
    listSrc --> goreOpen
    goreOpen --> GetPackages
    GetPackages --> GetVendors
    GetVendors --> filterInclude
    GetSTDLib --> filterInclude
    GetUnknown --> filterInclude
    filterInclude --> printFolderStructures
    printFolderStructures --> GetSourceFiles
    GetSourceFiles --> output
```

Sources: [src.go:54-128]()

---

## Key Functions

### `listSrc`

[src.go:54-115]()

Entry point called by the cobra command runner. It:
1. Resolves the binary path to an absolute path via `filepath.Abs`.
2. Opens the binary with `gore.Open`.
3. Calls `f.GetPackages()` to retrieve the main application packages (always included).
4. Conditionally appends vendor packages (`f.GetVendors()`), stdlib packages (`f.GetSTDLib()`), and unknown packages (`f.GetUnknown()`) based on flags.
5. For the `--include` list, iterates over all excluded categories and appends any package whose `Name` matches an entry in the list.
6. Passes the final package slice to `printFolderStructures`.

### `printFolderStructures`

[src.go:117-128]()

Iterates over the `[]*gore.Package` slice and for each package:
- Prints a header line: `Package <p.Name>: <p.Filepath>`
- Calls `f.GetSourceFiles(p)` (from the `gore` library) to get all source files associated with that package
- Sets `sf.Postfix = "\t"` on each `gore.SourceFile` to indent output
- Prints each source file using its `String()` representation, which includes file name and contained functions with estimated line ranges

---

## Data Model

**Title: gore types used by the source command**

```mermaid
classDiagram
    class GoFile {
        +GetPackages() []*Package
        +GetVendors() []*Package
        +GetSTDLib() []*Package
        +GetUnknown() []*Package
        +GetSourceFiles(p *Package) []*SourceFile
    }

    class Package {
        +Name string
        +Filepath string
    }

    class SourceFile {
        +Postfix string
        +String() string
    }

    GoFile --> Package : "returns slices of"
    GoFile --> SourceFile : "GetSourceFiles returns"
    Package --> SourceFile : "associated via pclntab"
```

Sources: [src.go:61-127]()

All types (`GoFile`, `Package`, `SourceFile`) are defined in the `github.com/goretk/gore` library (see [go.mod:8]()). The `redress` source command acts as a thin orchestration layer over these `gore` primitives.

---

## Package Selection Logic

The selection logic for non-main packages follows a consistent pattern for each of the three optional categories (vendor, std, unknown):

```
if opts.<category> {
    append all packages in category
} else {
    for each name in opts.include:
        append matching packages from category
}
```

This means `--include` only has effect for a category when the corresponding `--std`/`--vendor`/`--unknown` flag is **not** set.

Sources: [src.go:75-112]()

---

## Output Format

The output is written to `stdout`. Each package block is separated by a blank line. The structure for a single package is:

```
Package <name>: <original/compile-time/filepath>
	<filename.go>
		func SomeFunction (lines 10–42)
		func AnotherFunction (lines 44–60)
```

The indentation and function line number estimates come from the `gore.SourceFile.String()` method, controlled by the `Postfix` field set to `"\t"` in `printFolderStructures` [src.go:124]().

Line number estimates are derived from the PC-line table (`pclntab`) embedded in the binary. These are approximations and may not perfectly match the original source, particularly for compiler-generated functions.

---

## Error Handling

Errors are written to `stderr` and the process exits with code `1` in these cases:

| Condition | Message |
|---|---|
| `filepath.Abs` fails | `Failed to parse the filepath: <err>` |
| `gore.Open` fails | `Error when opening the file: <err>` |
| `f.GetPackages()` fails | `Error when parsing packages: <err>` |

Errors from `GetVendors`, `GetSTDLib`, and `GetUnknown` are explicitly ignored [src.go:75,88,101](), as these are considered non-fatal (the categories may simply be absent from a given binary).

Sources: [src.go:55-72]()

---

# Page: moduledata

# moduledata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [moduledata.go](moduledata.go)

</details>



This page documents the `moduledata` command (alias `md`) and its `dump` sub-command. The command exposes sections parsed from the Go runtime's `moduledata` structure embedded in a compiled Go binary — their virtual addresses and sizes — and optionally dumps the raw bytes of any one section to standard output.

For information on how `redress` opens and parses Go binaries in general, see [CLI Commands](#2). For the radare2 integration that uses related data, see [radare2 Integration](#3).

---

## Background: What is moduledata?

Every compiled Go binary contains one or more `moduledata` structures embedded by the linker at build time. The Go runtime uses these at startup to locate critical sections of the binary: the program counter–to–line-number table (`pclntab`), the type registry (`types`), the interface table links (`itablinks`), and others. Because these sections have stable, well-known names in the Go runtime, `redress` can extract them from any supported binary format (ELF, PE, Mach-O) via the `gore` library.

---

## Command Structure

**Title: moduledata command and sub-command wiring**

```mermaid
graph TD
    rootCmd["rootCmd"]
    modCMD["modCMD\nUse: \"moduledata path/to/file\"\nAlias: \"md\""]
    dumpCMD["dumpCMD\nUse: \"dump section path/to/file\""]
    moduledata_fn["moduledata(fp string)"]
    dumpModuleSection_fn["dumpModuleSection(fp, section string)"]

    rootCmd --> modCMD
    modCMD --> dumpCMD
    modCMD -->|"Run"| moduledata_fn
    dumpCMD -->|"Run"| dumpModuleSection_fn
```

Sources: [moduledata.go:18-40]()

---

## Commands

### `moduledata` (alias `md`)

```
redress moduledata path/to/binary
redress md path/to/binary
```

Prints a formatted table listing the address and size of each known `moduledata` section. Both values are displayed in hexadecimal.

Example output:

| Section    | Address    | Size       |
|------------|------------|------------|
| text       | 0x401000   | 0x5a3c2    |
| types      | 0x4c0000   | 0x18f40    |
| itablinks  | 0x4d9000   | 0x1a8      |
| pclntab    | 0x4da000   | 0x7c3e0    |
| functab    | 0x4e2400   | 0x3180     |
| noptrdata  | 0x5c0000   | 0x4820     |
| data       | 0x5c8840   | 0x1e80     |
| bss        | 0x5ca6c0   | 0x28d60    |
| noptrbss   | 0x5f3420   | 0x9a0      |

The table is rendered using `tabby`. Columns are `Section`, `Address`, and `Size`.

Sources: [moduledata.go:96-134]()

---

### `moduledata dump`

```
redress moduledata dump <section> path/to/binary
redress md dump <section> path/to/binary
```

Writes the raw bytes of the named section to standard output. This is suitable for piping into other tools (hex editors, disassemblers, etc.).

`<section>` must be one of the recognized section names listed in the table below. Any other value causes an error message on stderr and an early return.

Sources: [moduledata.go:29-37](), [moduledata.go:42-94]()

---

## Recognized Sections

The following sections are available in both commands. Each corresponds to a method on the `gore.Moduledata` interface.

| Section Name | `gore` Method   | Go Runtime Role                                                    |
|--------------|-----------------|--------------------------------------------------------------------|
| `text`       | `md.Text()`     | Compiled machine code (executable segment)                         |
| `types`      | `md.Types()`    | Type descriptor table used for reflection                          |
| `itablinks`  | `md.ITabLinks()`| Pointers to all interface-type implementation tables (itabs)       |
| `pclntab`    | `md.PCLNTab()`  | Program-counter-to-line-number table                               |
| `functab`    | `md.FuncTab()`  | Function table (a sub-structure within pclntab)                    |
| `noptrdata`  | `md.NoPtrData()`| Initialized global data containing no pointers                     |
| `data`       | `md.Data()`     | Initialized global data that may contain pointers                  |
| `bss`        | `md.Bss()`      | Uninitialized global data that may contain pointers                |
| `noptrbss`   | `md.NoPtrBss()` | Uninitialized global data containing no pointers                   |

Sources: [moduledata.go:56-80](), [moduledata.go:114-127]()

---

## Data Flow

**Title: Data flow from binary file to section output**

```mermaid
flowchart LR
    binary["Binary file\n(ELF / PE / Mach-O)"]
    gore_Open["gore.Open(fp)"]
    GoFile["gore.GoFile"]
    Moduledata["f.Moduledata()\ngore.Moduledata"]
    sectionMethod["Section method\ne.g. md.Text()"]
    ModuleDataSection["gore.ModuleDataSection\n{ Address, Length }"]
    secData["sec.Data() []byte"]

    binary -->|"path"| gore_Open
    gore_Open --> GoFile
    GoFile --> Moduledata
    Moduledata --> sectionMethod
    sectionMethod --> ModuleDataSection
    ModuleDataSection -->|"dump sub-command only"| secData
    ModuleDataSection -->|"moduledata command"| table["tabby table\nAddress + Size"]
    secData -->|"io.Copy"| stdout["os.Stdout"]
```

Sources: [moduledata.go:42-94](), [moduledata.go:96-134]()

---

## Error Handling

Both `moduledata` and `dumpModuleSection` follow the same error pattern:

1. If `gore.Open` fails, write a message to `stderr` and return.
2. If `f.Moduledata()` fails, write a message to `stderr` and return.
3. In `dumpModuleSection`, if the section name is not recognized, write a message to `stderr` and return.
4. If `sec.Data()` returns an error, write a message to `stderr` and return.
5. If the section data is empty (zero length), write a message to `stderr` and return.

No non-zero exit codes are set explicitly; all failures produce stderr messages only.

Sources: [moduledata.go:43-93](), [moduledata.go:97-108]()

---

## Implementation Reference

| Symbol | File | Role |
|---|---|---|
| `modCMD` | [moduledata.go:19-27]() | Cobra command for `moduledata` |
| `dumpCMD` | [moduledata.go:29-36]() | Cobra command for `moduledata dump` |
| `moduledata(fp string)` | [moduledata.go:96-134]() | Prints the section summary table |
| `dumpModuleSection(fp, section string)` | [moduledata.go:42-94]() | Dumps raw bytes for one section |
| `gore.ModuleDataSection` | (gore library) | Interface with `Address`, `Length`, and `Data()` |
| `gore.Moduledata` | (gore library) | Interface with per-section accessor methods |

---

# Page: radare2 Integration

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

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gore.yml](.github/workflows/gore.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Makefile](Makefile)

</details>



This page orients contributors to the developer-facing infrastructure of `redress`: how to build the project, how CI/CD pipelines operate, and how to set up a local development environment. Detailed coverage of each topic is split into sub-pages:

- **Build system** (targets, cross-compilation, version injection): see [Build System](#4.1)
- **CI/CD pipelines** (GitHub Actions workflows): see [CI/CD Pipelines](#4.2)
- **Dev container configuration**: see [Development Environment](#4.3)

For background on what `redress` does and how it is structured, see [Overview](#1) and [Architecture](#1.1).

---

## Repository Layout for Contributors

The files most relevant to contributors beyond the application source are:

| File / Directory | Purpose |
|---|---|
| `Makefile` | All build targets: per-platform binaries, release archives, clean |
| `.github/workflows/build.yml` | CI triggered on push to `master`/`develop` and on tags |
| `.github/workflows/gore.yml` | Daily automated `gore` dependency update with auto-release |
| `.github/workflows/release.yml` | Manual draft release creation |
| `.devcontainer/` | VS Code Dev Container / GitHub Codespaces configuration |
| `go.mod` / `go.sum` | Module dependencies managed by Go modules |
| `LICENSE` | GNU Affero General Public License v3 |

Sources: [Makefile:1-116](), [.github/workflows/build.yml:1-34](), [.github/workflows/gore.yml:1-46]()

---

## Developer Workflow Overview

The diagram below maps the main developer activities to the concrete files and `make` targets that implement them.

**Diagram: Developer workflow mapped to infrastructure files**

```mermaid
flowchart TD
    Dev["Developer"]

    subgraph local["Local Machine"]
        DevContainer[".devcontainer/\n(Go 1.23 Debian Bullseye)"]
        MakefileNode["Makefile"]
        MakeTargets["make linux\nmake windows\nmake macos\nmake build\nmake release\nmake clean"]
    end

    subgraph ci["GitHub Actions"]
        BuildWF[".github/workflows/build.yml\n(CI on push/tag)"]
        GoreWF[".github/workflows/gore.yml\n(daily gore update)"]
        ReleaseWF[".github/workflows/release.yml\n(manual draft release)"]
    end

    subgraph artifacts["Artifacts"]
        DistDir["dist/\n(release archives)"]
        GHRelease["GitHub Release\n(uploaded on tag push)"]
    end

    Dev -->|"opens in container"| DevContainer
    Dev -->|"runs"| MakefileNode
    MakefileNode --> MakeTargets
    MakeTargets -->|"make release"| DistDir

    BuildWF -->|"runs make release"| DistDir
    BuildWF -->|"on tag: gh release create"| GHRelease
    GoreWF -->|"go get gore@latest\nmake release\ngh release create"| GHRelease
    ReleaseWF -->|"creates draft release"| GHRelease

    Dev -->|"pushes to master/develop/tag"| BuildWF
    Dev -->|"triggers manually"| ReleaseWF
```

Sources: [Makefile:1-116](), [.github/workflows/build.yml:1-34](), [.github/workflows/gore.yml:1-46]()

---

## Version String Injection

At compile time, three variables in `main` are populated via linker `-X` flags. These are computed by the `Makefile` and passed through `BUILD_OPTS`.

**Diagram: Version variable injection at build time**

```mermaid
flowchart LR
    GitDescribe["git describe --tags\n(or git rev-list -1 HEAD)"]
    GoMod["go.mod\n(goretk/gore version line)"]
    GoVersion["go version\n(runtime version string)"]

    subgraph Makefile["Makefile (LDEXTRA)"]
        LDX1["-X main.redressVersion"]
        LDX2["-X main.goreVersion"]
        LDX3["-X main.compilerVersion"]
    end

    subgraph Binary["compiled redress binary"]
        V1["main.redressVersion"]
        V2["main.goreVersion"]
        V3["main.compilerVersion"]
    end

    GitDescribe --> LDX1
    GoMod --> LDX2
    GoVersion --> LDX3

    LDX1 --> V1
    LDX2 --> V2
    LDX3 --> V3
```

The relevant `Makefile` lines are [Makefile:11-14]().

The `-s -w` strip flags and `-trimpath` are applied alongside these via `BUILD_OPTS` at [Makefile:27]().

---

## Automated `gore` Dependency Updates

The `gore.yml` workflow runs daily and automatically bumps the patch version of `redress` when a new `gore` release is detected. The logic is:

1. Run `go get -u github.com/goretk/gore@latest && go mod tidy`.
2. Check `git status --porcelain` — if `go.mod` or `go.sum` changed, a new release is warranted.
3. Commit the updated module files, increment the patch segment of the latest tag, push the new tag, and run `make release`.
4. Call `gh release create` with the new tag and all archives from `dist/`.

If no update is detected, the workflow prints a notice and exits cleanly. See [.github/workflows/gore.yml:32-46]() for the shell logic.

---

## Sub-pages

| Section | Title | What it covers |
|---|---|---|
| [4.1](#4.1) | Build System | `Makefile` targets, cross-compilation, staging layout under `build/`, final archives under `dist/` |
| [4.2](#4.2) | CI/CD Pipelines | All three GitHub Actions workflows in detail |
| [4.3](#4.3) | Development Environment | Dev container base image, VS Code / Codespaces setup, available tooling |

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [go.mod](go.mod)

</details>



This page documents the `Makefile` that drives compilation, cross-compilation, and release packaging for `redress`. It covers all available targets, how version strings are injected at link time, the intermediate staging layout under `build/`, and the final archive layout under `dist/`.

For information about the CI/CD pipelines that invoke `make release`, see [CI/CD Pipelines](#4.2). For the development container environment, see [Development Environment](#4.3).

---

## Overview

The entire build system is contained in a single [Makefile]() at the repository root. It uses standard GNU Make conventions. The default target is `help`, which prints all documented targets.

All platform targets compile the Go module at the repository root (`.`) using the `go` toolchain, with a fixed set of linker flags defined in `BUILD_OPTS`.

---

## Version String Injection

Three version strings are embedded into the binary at compile time using the Go linker's `-X` flag mechanism.

[Makefile:11-14]()

| Variable in `Makefile` | Linker target | Source |
|---|---|---|
| `VERSION` | `main.redressVersion` | `git describe --tags`, falling back to `git rev-list -1 HEAD` |
| `GOREVER` | `main.goreVersion` | Extracted from `go.mod` (the `goretk/gore` line) |
| `GOVER` | `main.compilerVersion` | Output of `go version` |

These are bundled into the `LDEXTRA` variable and appended to the full `BUILD_OPTS` string:

```
-ldflags='-s -w <LDEXTRA>' -trimpath
```

The `-s -w` flags strip the symbol table and DWARF debug information. `-trimpath` removes local file system paths from the resulting binary.

**Build-time variable resolution diagram**

```mermaid
flowchart LR
    git["git describe / git rev-list"] --> VERSION["VERSION"]
    gomod["go.mod grep goretk/gore"] --> GOREVER["GOREVER"]
    goversion["go version"] --> GOVER["GOVER"]
    VERSION --> LDEXTRA["-X main.redressVersion"]
    GOREVER --> LDEXTRA2["-X main.goreVersion"]
    GOVER --> LDEXTRA3["-X main.compilerVersion"]
    LDEXTRA --> BUILDOPTS["BUILD_OPTS\n-ldflags='-s -w ...' -trimpath"]
    LDEXTRA2 --> BUILDOPTS
    LDEXTRA3 --> BUILDOPTS
```

Sources: [Makefile:11-14](), [Makefile:27]()

---

## Makefile Targets

| Target | Phony | Description |
|---|---|---|
| `help` | ✓ | Default. Prints all targets with `##` doc comments. |
| `build` | ✓ | Builds for the host platform; outputs `./redress`. |
| `linux` | ✓ | Cross-compiles for Linux amd64; outputs `./redress`. |
| `windows` | ✓ | Cross-compiles for Windows amd64; outputs `./redress.exe`. |
| `macos` | ✓ | Cross-compiles for macOS amd64; outputs `./redress`. |
| `release` | ✓ | Builds all three platform archives into `dist/`. |
| `clean` | ✓ | Removes `build/` and `dist/` directories. |

The `release` target is a composite that depends on `$(LINUX_ARCHIVE)`, `$(WINDOWS_ARCHIVE)`, and `$(MACOS_ARCHIVE)`.

Sources: [Makefile:52-116]()

---

## Cross-Compilation Settings

All targets fix the architecture to `amd64`. Only the OS varies.

[Makefile:22-48]()

| Platform | `GOOS` | `GOARCH` | Output binary name |
|---|---|---|---|
| Linux | `linux` | `amd64` | `redress` |
| Windows | `windows` | `amd64` | `redress.exe` |
| macOS | `darwin` | `amd64` | `redress` |

The environment variable pairs (`LINUX_GO_ENV`, `WINDOWS_GO_ENV`, `MACOS_GO_ENV`) are prepended to each `go build` invocation. No CGo is involved, so cross-compilation works without additional toolchains.

---

## Directory Layout

### Staging (`build/`)

Each platform builds its binary into an intermediate staging directory named after the release package. The package name is `$(APP)-$(VERSION)`, e.g. `redress-v1.2.3`.

```
build/
  linux/
    redress-<VERSION>/
      redress           ← LINUX_BUILD_ART
  windows/
    redress-<VERSION>/
      redress.exe       ← WINDOWS_BUILD_ART
  macos/
    redress-<VERSION>/
      redress           ← MACOS_BUILD_ART
```

Before archiving, the files listed in `RELEASE_FILES` (`LICENSE` and `README.md`) are copied into each platform's staging subdirectory.

### Final Archives (`dist/`)

[Makefile:84-97]()

| Platform | Archive name | Format |
|---|---|---|
| Linux | `redress-<VERSION>-linux-amd64.tar.gz` | tar + gzip |
| macOS | `redress-<VERSION>-macos.tar.gz` | tar + gzip |
| Windows | `redress-<VERSION>-windows.zip` | zip |

All archives contain the single `redress-<VERSION>/` directory with the binary and release files inside it.

---

## Release Build Pipeline Diagram

This diagram maps the Makefile variable names and file path patterns to their roles in the build pipeline.

```mermaid
flowchart TD
    src["main package (.)"]

    subgraph "linux build"
        LINUX_GO_ENV["LINUX_GO_ENV\nGOOS=linux GOARCH=amd64"]
        LINUX_BUILD_ART["LINUX_BUILD_ART\nbuild/linux/redress-VERSION/redress"]
        LINUX_ARCHIVE["LINUX_ARCHIVE\ndist/redress-VERSION-linux-amd64.tar.gz"]
    end

    subgraph "windows build"
        WINDOWS_GO_ENV["WINDOWS_GO_ENV\nGOOS=windows GOARCH=amd64"]
        WINDOWS_BUILD_ART["WINDOWS_BUILD_ART\nbuild/windows/redress-VERSION/redress.exe"]
        WINDOWS_ARCHIVE["WINDOWS_ARCHIVE\ndist/redress-VERSION-windows.zip"]
    end

    subgraph "macos build"
        MACOS_GO_ENV["MACOS_GO_ENV\nGOOS=darwin GOARCH=amd64"]
        MACOS_BUILD_ART["MACOS_BUILD_ART\nbuild/macos/redress-VERSION/redress"]
        MACOS_ARCHIVE["MACOS_ARCHIVE\ndist/redress-VERSION-macos.tar.gz"]
    end

    BUILDOPTS["BUILD_OPTS\n-ldflags='-s -w LDEXTRA' -trimpath"]
    RELEASE_FILES["RELEASE_FILES\nLICENSE README.md"]
    release["release target"]

    src --> LINUX_GO_ENV --> LINUX_BUILD_ART
    src --> WINDOWS_GO_ENV --> WINDOWS_BUILD_ART
    src --> MACOS_GO_ENV --> MACOS_BUILD_ART
    BUILDOPTS --> LINUX_BUILD_ART
    BUILDOPTS --> WINDOWS_BUILD_ART
    BUILDOPTS --> MACOS_BUILD_ART
    RELEASE_FILES --> LINUX_ARCHIVE
    RELEASE_FILES --> WINDOWS_ARCHIVE
    RELEASE_FILES --> MACOS_ARCHIVE
    LINUX_BUILD_ART --> LINUX_ARCHIVE
    WINDOWS_BUILD_ART --> WINDOWS_ARCHIVE
    MACOS_BUILD_ART --> MACOS_ARCHIVE
    LINUX_ARCHIVE --> release
    WINDOWS_ARCHIVE --> release
    MACOS_ARCHIVE --> release
```

Sources: [Makefile:82-114]()

---

## `clean` Target

[Makefile:77-81]()

```
make clean
```

Removes both `build/` and `dist/` with `rm -rf`. Safe to run at any point; subsequent builds recreate all directories as needed.

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gore.yml](.github/workflows/gore.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)

</details>



This page documents the three GitHub Actions workflows that automate building, testing, and releasing `redress`. All workflow files live under `.github/workflows/`. For information about the `Makefile` targets that the pipelines invoke (`make release`, etc.), see [Build System](#4.1).

---

## Overview

| Workflow file | Name | Trigger | Primary purpose |
|---|---|---|---|
| `build.yml` | `Main` | Push to `master`/`develop`, any tag | Build all platforms; publish release on tag |
| `gore.yml` | `Auto release on Gore update` | Daily cron (`07:30 UTC`), manual | Bump `gore` dependency; auto-tag and release |
| `release.yml` | `Build release` | Manual (`workflow_dispatch`) | Draft a release from an arbitrary existing tag |

All three workflows run on `ubuntu-latest` and use `actions/setup-go@v5` with `go-version: "stable"`.

---

## `build.yml` — Main Pipeline

**File:** [.github/workflows/build.yml](.github/workflows/build.yml:1-34)

### Trigger conditions

```
on:
  push:
    branches: [master, develop]
    tags: ['*']
```

The workflow runs on every push to `master` or `develop`, and on any tag push. Only the tag path publishes artifacts to GitHub Releases.

### Job: `CI`

**Workflow diagram: `build.yml`**

```mermaid
flowchart TD
    push["Push to master/develop\nor any tag"]
    checkout["actions/checkout@v4\n(fetch-depth: 0)"]
    setup["actions/setup-go@v5\n(go-version: stable)"]
    build["make release\n(builds linux + windows + macos archives)"]
    condition{{"startsWith(github.ref,\n'refs/tags/')?"}}
    upload["gh release create\n--verify-tag --generate-notes\n$VER ./dist/*"]
    skip["(no upload)"]

    push --> checkout
    checkout --> setup
    setup --> build
    build --> condition
    condition -->|"yes"| upload
    condition -->|"no"| skip
```

Sources: [.github/workflows/build.yml:1-34]()

### Key detail: version string via `git describe`

`fetch-depth: 0` is required [.github/workflows/build.yml:16-17]() so that `git describe --tags --abbrev=0` resolves correctly inside the Makefile's `VERSION` variable. Without full history, `git describe` would fail and the version string baked into the binary would fall back to the commit SHA.

The release upload step [.github/workflows/build.yml:27-33]() derives the version tag with:

```
VER=$(git describe --tags --abbrev=0)
gh release create --verify-tag --generate-notes $VER ./dist/*
```

`--verify-tag` ensures the tag already exists in the remote. `--generate-notes` populates the release body automatically from commit history.

---

## `gore.yml` — Automated Gore Dependency Update

**File:** [.github/workflows/gore.yml](.github/workflows/gore.yml:1-47)

This workflow keeps the `gore` dependency current without manual intervention. It runs 30 minutes after `gore`'s own daily update job (cron `30 7 * * *`), giving `gore` time to publish before `redress` attempts to consume it.

### Trigger conditions

```
on:
  schedule:
    - cron: '30 7 * * *'
  workflow_dispatch:
```

The job requires `permissions: contents: write` to push commits and tags back to the repository [.github/workflows/gore.yml:12-13]().

### Job: `update`

**Workflow diagram: `gore.yml`**

```mermaid
flowchart TD
    trigger["Daily cron 07:30 UTC\nor workflow_dispatch"]
    checkout["actions/checkout@v4\n(ref: master, fetch-depth: 0)"]
    setup["actions/setup-go@v5\n(go-version: stable)"]
    update["go get -u github.com/goretk/gore@latest\ngo mod tidy"]
    dirty{{"git status --porcelain\nnon-empty?"}}
    commit["git add go.mod go.sum\ngit commit -m 'Update Gore version'\ngit push"]
    tag["Increment patch version:\nVER=$(git describe --tags --abbrev=0\n  | awk -F. -v OFS=. '{$NF += 1; print}')\ngit tag $VER && git push --tags"]
    release["make release\ngh release create --verify-tag\n--generate-notes $VER ./dist/*"]
    noop["echo 'No new version.'"]

    trigger --> checkout
    checkout --> setup
    setup --> update
    update --> dirty
    dirty -->|"yes"| commit
    commit --> tag
    tag --> release
    dirty -->|"no"| noop
```

Sources: [.github/workflows/gore.yml:1-47]()

### Patch version increment logic

[.github/workflows/gore.yml:39]()

```bash
VER=$(git describe --tags --abbrev=0 | awk -F. -v OFS=. '{$NF += 1 ; print}')
```

This reads the most recent tag (e.g. `v0.12.3`), splits on `.`, increments the last field, and rejoins. The result (`v0.12.4`) is used for both the new tag and the GitHub release.

### What triggers a downstream `build.yml` run

Because the job pushes a new tag, `build.yml`'s `tags: ['*']` trigger fires automatically. However, `gore.yml` itself also runs `make release` and uploads artifacts in the same job to avoid a race condition with the separate `build.yml` run.

---

## `release.yml` — Manual Draft Release

**File:** [.github/workflows/release.yml](.github/workflows/release.yml:1-30)

This workflow is used to (re-)create a GitHub draft release from any existing tag without touching the source code.

### Trigger conditions

```
on:
  workflow_dispatch:
    inputs:
      ver:
        description: 'Tag version for the release'
        required: true
```

The `ver` input is a required string naming an existing tag (e.g. `v0.12.4`).

### Job: `manual_release`

**Workflow diagram: `release.yml`**

```mermaid
flowchart TD
    dispatch["workflow_dispatch\n(input: ver = tag name)"]
    checkout["actions/checkout@v4\n(ref: github.event.inputs.ver)"]
    setup["actions/setup-go@v5\n(go-version: stable)"]
    build["make release"]
    upload["gh release create -d\n(draft flag)\n$ver ./dist/*"]

    dispatch --> checkout
    checkout --> setup
    setup --> build
    build --> upload
```

Sources: [.github/workflows/release.yml:1-30]()

The key difference from `build.yml`'s upload step is the `-d` flag passed to `gh release create` [.github/workflows/release.yml:29](), which marks the release as a draft. This allows reviewing the artifact set before publishing.

---

## Shared patterns across all three workflows

| Pattern | Detail |
|---|---|
| Go toolchain | All use `actions/setup-go@v5` with `go-version: "stable"` |
| Build entry point | All invoke `make release`, which cross-compiles for Linux, Windows, and macOS and stages archives in `dist/` |
| Artifact glob | All upload `./dist/*` — the three archives produced by `make release` |
| Authentication | All use `GITHUB_TOKEN` secret for `gh` CLI authentication |
| History depth | `gore.yml` and `build.yml` both set `fetch-depth: 0`; `release.yml` checks out the specific tag ref, so full depth is unnecessary there |

---

## Relationship between workflows

**Diagram: workflow trigger chain**

```mermaid
flowchart LR
    gore_cron["Daily cron\n07:30 UTC"]
    gore_job["gore.yml\njob: update"]
    new_tag["New tag pushed\n(patch bump)"]
    build_job["build.yml\njob: CI"]
    manual["workflow_dispatch\n(user provides tag)"]
    release_job["release.yml\njob: manual_release"]
    gh_release["GitHub Release\n(published)"]
    gh_draft["GitHub Release\n(draft)"]

    gore_cron --> gore_job
    gore_job -->|"gore updated"| new_tag
    new_tag -->|"tags: ['*'] trigger"| build_job
    gore_job -->|"also runs make release\ndirectly"| gh_release
    build_job -->|"startsWith refs/tags/"| gh_release
    manual --> release_job
    release_job --> gh_draft
```

Sources: [.github/workflows/build.yml:1-34](), [.github/workflows/gore.yml:1-47](), [.github/workflows/release.yml:1-30]()

> **Note:** When `gore.yml` detects an update, both `gore.yml` and the subsequently triggered `build.yml` will attempt to publish a release for the same tag. In practice, the second `gh release create --verify-tag` call will fail because the release already exists, making the `build.yml` upload step a no-op in this scenario.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [go.mod](go.mod)

</details>



This page documents the containerized development environment provided for `redress`. It covers the dev container configuration, the base toolchain, and how to start the environment via VS Code Dev Containers or GitHub Codespaces.

For information about build targets and cross-compilation, see [Build System](#4.1). For CI/CD pipeline definitions, see [CI/CD Pipelines](#4.2).

---

## Dev Container Overview

`redress` ships a dev container configuration at [.devcontainer/devcontainer.json:1-22](). This allows contributors to open a fully-configured Go development environment with a single action, without manually installing Go or any toolchain dependencies on their local machine.

The configuration follows the [Dev Containers specification](https://containers.dev/) and is compatible with both VS Code Dev Containers and GitHub Codespaces.

---

## Configuration Details

The `devcontainer.json` file is intentionally minimal. All active settings are summarized below.

| Field | Value | Notes |
|---|---|---|
| `name` | `"Go"` | Display name shown in VS Code |
| `image` | `mcr.microsoft.com/devcontainers/go:1.23-bullseye` | Microsoft-maintained Go devcontainer image |
| `features` | *(not set)* | No additional tooling layers installed |
| `forwardPorts` | *(not set)* | No ports exposed from the container |
| `postCreateCommand` | *(not set)* | No setup script runs after container creation |
| `customizations` | *(not set)* | No IDE extensions or settings pre-configured |
| `remoteUser` | *(not set, defaults to `vscode`)* | Runs as a non-root user |

Sources: [.devcontainer/devcontainer.json:1-22]()

---

## Base Image

The base image is `mcr.microsoft.com/devcontainers/go:1.23-bullseye`, which provides:

- **Go 1.23** — the active Go toolchain in the container
- **Debian Bullseye** — the underlying Linux distribution
- Standard Go toolchain utilities: `go`, `gofmt`, `gopls` (language server), `dlv` (debugger), `staticcheck`
- Common shell utilities expected in a Debian environment

> **Note on Go version:** The container ships Go 1.23, while `go.mod` declares a minimum of `go 1.21` [go.mod:3](). The container version is newer and fully compatible with the module's minimum requirement.

Sources: [.devcontainer/devcontainer.json:6](), [go.mod:3]()

---

## Environment Diagram

The following diagram maps the dev container configuration file to the runtime environment it produces.

**Dev Container Structure**

```mermaid
graph TD
    devcontainer[".devcontainer/devcontainer.json"]
    image["mcr.microsoft.com/devcontainers/go:1.23-bullseye"]
    os["Debian Bullseye (base OS)"]
    go["Go 1.23 toolchain"]
    tools["gopls, dlv, staticcheck, gofmt"]
    module["github.com/goretk/redress\n(go.mod: minimum go 1.21)"]
    deps["Dependencies resolved via go mod\n(gore, cobra, r2g2, tabby)"]

    devcontainer -->|"image field"| image
    image --> os
    image --> go
    image --> tools
    go -->|"go mod download"| module
    module --> deps
```

Sources: [.devcontainer/devcontainer.json:1-22](), [go.mod:1-18]()

---

## How to Open the Environment

**Using VS Code Dev Containers**

1. Install the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) in VS Code.
2. Clone the repository locally.
3. Open the repository folder in VS Code.
4. When prompted, select **"Reopen in Container"**, or run the command **Dev Containers: Reopen in Container** from the command palette.

**Using GitHub Codespaces**

1. Navigate to the repository on GitHub.
2. Click **Code → Codespaces → Create codespace on \<branch\>**.
3. GitHub will provision a cloud VM, pull the image, and open VS Code in the browser.

In both cases, the environment is fully defined by [.devcontainer/devcontainer.json:1-22]() — no manual configuration is required.

---

## Dependency Resolution

Once inside the container, Go module dependencies are fetched via the standard `go mod` toolchain. The direct and indirect dependencies declared in `go.mod` are:

| Dependency | Type | Role |
|---|---|---|
| `github.com/goretk/gore` | direct | Go binary analysis library |
| `github.com/spf13/cobra` | direct | CLI framework |
| `github.com/TcM1911/r2g2` | direct | r2pipe communication for radare2 plugin mode |
| `github.com/cheynewallace/tabby` | direct | Table formatting for terminal output |
| `github.com/blacktop/go-dwarf` | indirect | DWARF parsing (pulled in by `gore`) |
| `github.com/blacktop/go-macho` | indirect | Mach-O parsing (pulled in by `gore`) |
| `github.com/inconshreveable/mousetrap` | indirect | Windows CLI helper (pulled in by `cobra`) |
| `github.com/spf13/pflag` | indirect | Flag parsing (pulled in by `cobra`) |
| `golang.org/x/arch` | indirect | Architecture definitions (pulled in by `gore`) |

For a detailed explanation of what each dependency does, see [Dependencies](#1.2).

Sources: [go.mod:5-18]()

---

## Customization

The `devcontainer.json` has several commented-out extension points that can be activated by contributors for personal use. They are not committed as defaults to avoid imposing specific IDE configurations on all contributors.

| Commented Field | Purpose |
|---|---|
| `"features": {}` | Add extra tooling layers (e.g., `radare2`, `docker-in-docker`) |
| `"forwardPorts": []` | Expose container ports to the host |
| `"postCreateCommand": "..."` | Run a shell command after the container starts (e.g., `go mod download`) |
| `"customizations": {}` | Pre-install VS Code extensions or configure settings |
| `"remoteUser": "root"` | Switch to root user instead of the default `vscode` user |

Sources: [.devcontainer/devcontainer.json:8-21]()