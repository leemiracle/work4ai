<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 3 Program Preparation Tier (kuna-analysis) · fetched 2026-11-16 -->

# Program Preparation Tier (kuna-analysis)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-analysis/src/lib.rs](decompiler/crates/kuna-analysis/src/lib.rs)
- [decompiler/crates/kuna-analysis/src/pass.rs](decompiler/crates/kuna-analysis/src/pass.rs)
- [decompiler/crates/kuna-analysis/src/passes.rs](decompiler/crates/kuna-analysis/src/passes.rs)
- [decompiler/crates/kuna-analysis/tests/fixtures/README.md](decompiler/crates/kuna-analysis/tests/fixtures/README.md)
- [decompiler/crates/kuna-cli/src/decompile.rs](decompiler/crates/kuna-cli/src/decompile.rs)
- [decompiler/crates/kuna-cli/src/decompile/script.rs](decompiler/crates/kuna-cli/src/decompile/script.rs)
- [decompiler/crates/kuna-cli/src/decompile_all.rs](decompiler/crates/kuna-cli/src/decompile_all.rs)
- [decompiler/crates/kuna-cli/src/decompile_project.rs](decompiler/crates/kuna-cli/src/decompile_project.rs)
- [decompiler/crates/kuna-cli/src/interior.rs](decompiler/crates/kuna-cli/src/interior.rs)
- [decompiler/crates/kuna-cli/src/jobs.rs](decompiler/crates/kuna-cli/src/jobs.rs)
- [decompiler/crates/kuna-cli/src/main.rs](decompiler/crates/kuna-cli/src/main.rs)
- [decompiler/crates/kuna-cli/src/project_stream.rs](decompiler/crates/kuna-cli/src/project_stream.rs)
- [decompiler/crates/kuna-cli/tests/decompile_all_cli.rs](decompiler/crates/kuna-cli/tests/decompile_all_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_cli.rs](decompiler/crates/kuna-cli/tests/decompile_cli.rs)
- [decompiler/crates/kuna-cli/tests/decompile_project_cli.rs](decompiler/crates/kuna-cli/tests/decompile_project_cli.rs)
- [decompiler/crates/kuna-console/src/engine.rs](decompiler/crates/kuna-console/src/engine.rs)
- [decompiler/crates/kuna-console/src/kuna_console/tests.rs](decompiler/crates/kuna-console/src/kuna_console/tests.rs)
- [decompiler/crates/kuna-console/src/project.rs](decompiler/crates/kuna-console/src/project.rs)
- [docs/cli.md](docs/cli.md)
- [docs/spec/00-overview.md](docs/spec/00-overview.md)
- [docs/spec/01-program-prep.md](docs/spec/01-program-prep.md)

</details>



The program preparation tier, primarily implemented within the `kuna-analysis` crate, is responsible for performing whole-binary analysis *before* any function is decompiled. This tier handles tasks such as loading binaries, identifying symbols, recovering cross-references, and applying various analysis passes to extract facts about the program. The output of this tier is a set of "facts" that populate a knowledge plane, which the decompiler tier (`kuna-decomp`) then consumes. This separation ensures that the decompiler operates on a rich, pre-analyzed view of the binary without needing to perform global scans itself.

The core contract for analyses in this tier is defined by the `AnalysisPass` trait [decompiler/crates/kuna-analysis/src/pass.rs:23-32](). Each pass is pure, read-only, additive, and produces facts rather than effects. This design allows for flexible ordering and enables the system to collect comprehensive information about the binary.

The interaction between the analysis tier and the decompiler tier follows a "stash → flags → gated commit" protocol [docs/spec/00-overview.md:48-50](). Analysis passes run at load time, stashing their results. Command-line options (`--option`) then apply flags, and finally, a gated commit process merges the enabled passes' facts into the engine's knowledge plane.

## Loaders and Load Images

This sub-tier focuses on parsing various binary formats and creating an abstract representation of the loaded program. It handles the intricacies of different executable formats, including ELF, PE, and Mach-O, and manages relocations, import/export tables (PLT/IAT), and ABI detection. The goal is to provide a consistent `LoadImage` abstraction that subsequent analysis passes can operate on, regardless of the underlying file format.

The `kuna-analysis` crate contains modules dedicated to specific loader functionalities. For instance, `loadimage_object` handles general object file loading [decompiler/crates/kuna-analysis/src/loadimage_object.rs](), `elf_plt` specifically addresses PLT/GOT import resolution for ELF binaries [decompiler/crates/kuna-analysis/src/elf_plt.rs](), and `loadimage_te` handles UEFI TE images [decompiler/crates/kuna-analysis/src/loadimage_te.rs]().

For details, see [Loaders and Load Images](#3.1).

Sources:
- [docs/spec/00-overview.md:48-50]()
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()
- [decompiler/crates/kuna-analysis/src/loadimage_object.rs]()
- [decompiler/crates/kuna-analysis/src/elf_plt.rs]()
- [decompiler/crates/kuna-analysis/src/loadimage_te.rs]()

## Listing and Cross-Reference Tier

This tier is responsible for building a comprehensive "listing" of the program's code and data, including instruction decoding, function boundaries, and cross-references. It employs techniques like recursive-descent walks to identify code and data regions, handles ARM context painting for interworking, and recovers switch tables and literal pool references. This detailed model of the program's structure is crucial for accurate decompilation.

The `kuna-analysis` crate includes modules like `listing` for managing the program listing [decompiler/crates/kuna-analysis/src/listing.rs]() and `kuna_armwalkmode` for ARM-specific walk modes [decompiler/crates/kuna-analysis/src/listing/kuna_armwalkmode.rs](). The `xrefs` command in the CLI allows inspection of cross-references [decompiler/crates/kuna-cli/src/main.rs:52]().

For details, see [Listing and Cross-Reference Tier](#3.2).

Sources:
- [decompiler/crates/kuna-analysis/src/listing.rs]()
- [decompiler/crates/kuna-analysis/src/listing/kuna_armwalkmode.rs]()
- [decompiler/crates/kuna-cli/src/main.rs:52]()

## Analysis Passes and Analyzers

Analysis passes are modular components that implement the `AnalysisPass` trait [decompiler/crates/kuna-analysis/src/pass.rs:23-32]() and contribute specific facts to the program's knowledge plane. These passes run during the program preparation phase and cover a wide range of analyses, including entry point discovery, string literal detection, function prototype recovery, demangling, and debug information processing (PDB/DWARF).

The `passes.rs` module [decompiler/crates/kuna-analysis/src/passes.rs]() defines the default ordering and selection of these passes. Examples of passes include `NoReturnKnownPass` for identifying functions that never return [decompiler/crates/kuna-analysis/src/passes.rs:59](), `StringLiteralPass` for finding string literals [decompiler/crates/kuna-analysis/src/passes.rs:67](), and `LibProtoPass` for seeding common library function prototypes [decompiler/crates/kuna-analysis/src/passes.rs:78]().

### Analysis Pass Execution Flow

The following diagram illustrates the high-level execution flow of analysis passes within the `kuna-analysis` tier.

```mermaid
graph TD
    A[CLI Command: `kuna decompile-all <binary>`] --> B{`bootstrap_from_object`};
    B --> C[Load Binary (`ObjectLoadImage`)];
    C --> D[Build `ConsoleProgram`];
    D --> E[Run Default Analyses (`run_default_analyses_per_pass`)];
    E --> F{Individual `AnalysisPass::run`};
    F --> G[Generate `AnalysisOutput` (Facts)];
    G --> H[Stash `AnalysisOutput` by Pass ID];
    H --> I[Apply CLI `--option` Flags];
    I --> J[Commit Pending Analysis (`commit_pending_analysis`)];
    J --> K{Filter by Enabled Passes};
    K --> L[Merge & Install Facts into `Architecture` / `Database`];
    L --> M[Decompiler Tier (`kuna-decomp`)];

    subgraph kuna-cli
        A
    end

    subgraph kuna-console
        B
        D
        E
        H
        J
        K
        L
    end

    subgraph kuna-analysis
        C
        F
        G
    end

    subgraph kuna-decomp
        M
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [docs/spec/00-overview.md:48-50]()
- [decompiler/crates/kuna-console/src/engine.rs:51-53]()
- [decompiler/crates/kuna-console/src/engine.rs:53-55]()
- [decompiler/crates/kuna-console/src/engine.rs:57-59]()
- [decompiler/crates/kuna-analysis/src/passes.rs:53-55]()
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()

### Key Analysis Pass Types

The `AnalysisOutput` struct [decompiler/crates/kuna-analysis/src/pass.rs:23-32]() aggregates various types of facts discovered by analysis passes. These facts are then committed to the `ConsoleProgram`'s internal state.

```mermaid
graph TD
    subgraph "AnalysisOutput (decompiler/crates/kuna-analysis/src/pass.rs)"
        A[SymFact: "Symbol Name" @ 0xADDR]
        B[DataObjectFact: "GlobalVar" @ 0xADDR, SIZE]
        C[StringFact: "Hello World" @ 0xADDR, LEN]
        D[ContextPaint: "TMode" = 1 @ 0xADDR]
        E[NoReturnFact: "exit" @ 0xADDR]
        F[DwarfLocalFact: "local_var" @ 0xADDR, STACK_OFFSET]
        G[EntryFact: "main" @ 0xADDR]
        H[RenameFact: "sub_123" -> "my_func"]
        I[CallFixupFact: "call_site" @ 0xADDR, "error(nonzero)"]
        J[LibProtoFact: "puts(char*)" @ 0xADDR]
        K[SourceLineFact: "file.c:10" @ 0xADDR]
    end

    subgraph "ConsoleProgram (decompiler/crates/kuna-console/src/engine.rs)"
        L[SymbolStream: `register_symbol`]
        M[ContextDatabase: `set_variable`]
        N[FunctionSymbol: `set_noreturn`]
        O[ScopeLocal: `seed_mapped_symbols`]
        P[EntrySelector: `add_entry`]
        Q[Architecture: `error_call_sites`]
        R[TypeFactory: `add_prototype`]
    end

    A --> L;
    B --> L;
    C --> L;
    D --> M;
    E --> N;
    F --> O;
    G --> P;
    H --> L;
    I --> Q;
    J --> R;
    K --> L;
```
Sources:
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()
- [decompiler/crates/kuna-analysis/src/pass.rs:45-52]()
- [decompiler/crates/kuna-analysis/src/pass.rs:68-76]()
- [decompiler/crates/kuna-analysis/src/pass.rs:86-91]()
- [decompiler/crates/kuna-analysis/src/pass.rs:106-118]()
- [decompiler/crates/kuna-analysis/src/pass.rs:134-142]()
- [decompiler/crates/kuna-console/src/engine.rs:108-110]()
- [decompiler/crates/kuna-console/src/engine.rs:116-118]()
- [decompiler/crates/kuna-console/src/engine.rs:128-130]()
- [decompiler/crates/kuna-console/src/engine.rs:132-134]()
- [decompiler/crates/kuna-console/src/engine.rs:136-138]()
- [decompiler/crates/kuna-console/src/engine.rs:140-142]()
- [decompiler/crates/kuna-console/src/engine.rs:144-146]()
- [decompiler/crates/kuna-console/src/engine.rs:148-150]()
- [decompiler/crates/kuna-console/src/engine.rs:152-154]()
- [decompiler/crates/kuna-console/src/engine.rs:156-158]()
- [decompiler/crates/kuna-console/src/engine.rs:160-162]()

For details, see [Analysis Passes and Analyzers](#3.3).

Sources:
- [decompiler/crates/kuna-analysis/src/pass.rs:23-32]()
- [decompiler/crates/kuna-analysis/src/passes.rs:59]()
- [decompiler/crates/kuna-analysis/src/passes.rs:67]()
- [decompiler/crates/kuna-analysis/src/passes.rs:78]()

---

