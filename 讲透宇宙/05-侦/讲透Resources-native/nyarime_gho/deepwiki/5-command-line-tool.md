<!-- source: DeepWiki mcp.deepwiki.com · repo nyarime/gho · page 5 Command-Line Tool · fetched 2026-11-16 -->

# Command-Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/gho/main.go](cmd/gho/main.go)

</details>



The `cmd/gho` package implements the command-line interface (CLI) for the module, enabling users to inspect metadata, extract partition images, create archives, and adjust disk image headers for Norton Ghost GHO files [cmd/gho/main.go:1-9]. Argument routing is handled by `main` [cmd/gho/main.go:21-61], which parses CLI arguments, validates minimum parameter lengths, and delegates execution to subcommand handlers (`cmdInfo`, `cmdExtract`, `cmdCreate`, and `cmdFixup`) [cmd/gho/main.go:27-60].

```mermaid
graph TD
    A["CLI Entrypoint: main()"] -->|Open os.Args[1]| B{"Subcommand Match"}
    B -->|"info"| C["cmdInfo()"]
    B -->|"extract"| D["cmdExtract()"]
    B -->|"create"| E["cmdCreate()"]
    B -->|"fixup"| F["cmdFixup()"]
    B -->|Default| G["usage() & os.Exit(1)"]

    C -->|Calls| H["gho.Open()"]
    D -->|Calls| I["gho.OpenSpanned() / gho.Open()"]
    E -->|Calls| J["gho.Create()"]
    F -->|Calls| K["gho.ModifyHeader()"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 5.1: High-level argument routing flow from `main` [cmd/gho/main.go:21-61] to subcommand functions.*

Sources: `cmd/gho/main.go:1-61`

---

## Subcommand Overview

The CLI exposes four primary subcommands configured via `usage()` [cmd/gho/main.go:63-82]:

*   `info`: Inspects metadata and displays MBR partition tables using `cmdInfo` [cmd/gho/main.go:96-116].
*   `extract`: Decompresses partition data and optionally writes Track 0 data, handling `--password` and `--spanned` flags via `cmdExtract` [cmd/gho/main.go:118-174] and `parseFlags` [cmd/gho/main.go:84-94].
*   `create`: Compresses partition images and optional MBR blobs into a new GHO archive using `cmdCreate` [cmd/gho/main.go:176-226].
*   `fixup`: Modifies image header flags via `cmdFixup` [cmd/gho/main.go:228-234].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Show Metadata"]
        N2["Extract Partitions"]
        N3["Create Archive"]
        N4["Fix Header Flags"]
    end

    subgraph "CodeEntitySpace"
        C1["cmdInfo(path string)"]
        C2["cmdExtract(ghoPath, outDir, password string, spanned bool)"]
        C3["cmdCreate(ghoPath, partPath, mbrPath string)"]
        C4["cmdFixup(ghoPath, mode string)"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4

    style N1 fill:#fff,stroke:#333,stroke-width:1px
    style N2 fill:#fff,stroke:#333,stroke-width:1px
    style N3 fill:#fff,stroke:#333,stroke-width:1px
    style N4 fill:#fff,stroke:#333,stroke-width:1px
    style C1 fill:#fff,stroke:#333,stroke-width:1px
    style C2 fill:#fff,stroke:#333,stroke-width:1px
    style C3 fill:#fff,stroke:#333,stroke-width:1px
    style C4 fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 5.2: Mapping of user-facing operations to implementation functions in `cmd/gho/main.go`.*

Sources: `cmd/gho/main.go:63-234`

---

## Child Command Pages

For detailed documentation on specific subcommand implementations, execution steps, and flag behaviors, refer to the child pages:

*   **[info and extract Commands](#5.1)** — Covers `cmdInfo` metadata reporting, MBR table decoding, `cmdExtract` output generation (`partition-N.img` and `track0.bin`), password decryption hooks, and spanned-image discovery (`--spanned`).
*   **[create and fixup Commands](#5.2)** — Covers `cmdCreate` writer instantiation, MBR inclusion, partition stream compression, compression ratio reporting, and `cmdFixup` mode propagation to `gho.ModifyHeader`.

Sources: `cmd/gho/main.go:96-234`

---

