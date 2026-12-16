<!-- source: DeepWiki mcp.deepwiki.com · repo goretk/redress · page 2 CLI Commands · fetched 2026-11-16 -->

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

