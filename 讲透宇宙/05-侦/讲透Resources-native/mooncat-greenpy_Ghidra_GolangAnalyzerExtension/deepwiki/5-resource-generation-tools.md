<!-- source: DeepWiki mcp.deepwiki.com · repo mooncat-greenpy/Ghidra_GolangAnalyzerExtension · page 5 Resource Generation Tools · fetched 2026-11-16 -->

# Resource Generation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/AddGolangProgramToH2BSimDatabaseScript.java](scripts/AddGolangProgramToH2BSimDatabaseScript.java)
- [scripts/build/build.sh](scripts/build/build.sh)
- [scripts/build/install.sh](scripts/build/install.sh)
- [scripts/build/sample.go](scripts/build/sample.go)
- [scripts/build/versions.txt](scripts/build/versions.txt)
- [scripts/dump_calling_func.py](scripts/dump_calling_func.py)
- [scripts/extract.sh](scripts/extract.sh)
- [scripts/golang.mv.db](scripts/golang.mv.db)
- [scripts/make_common_calling_func.py](scripts/make_common_calling_func.py)

</details>



This page explains the purpose and overall structure of the **offline toolchain** used to produce the three bundled resource files that the Ghidra extension consumes at analysis time. The toolchain is never run inside Ghidra during normal analysis — it is a separate set of scripts that must be run once (or repeated when new Go versions are released) to regenerate the resources.

For detailed documentation on each stage of the pipeline, see:
- [BSim Database and Call Data Extraction](#5.1) — covers `extract.sh`, `dump_calling_func.py`, `AddGolangProgramToH2BSimDatabaseScript.java`, and `make_common_calling_func.py`
- [Multi-Version Go Build Scripts](#5.2) — covers `build.sh`, `install.sh`, `versions.txt`, and `sample.go`

For documentation of how the Ghidra extension *consumes* these resources at analysis time, see [Function Name Guessing](#4).

---

## Produced Resources

The toolchain generates exactly three resource artifacts, which are copied into `GolangAnalyzerExtension/src/main/resources/` and bundled with the extension JAR.

| Resource File | Location in Repo | Consumer |
|---|---|---|
| `golang.mv.db` | `src/main/resources/golang.mv.db` | `GolangBsim` — BSim similarity queries |
| `calling_func_name/<os>_<arch>_<version>.txt` | `src/main/resources/calling_func_name/` | `CallingFuncNameResource` — call pattern lookup |
| `calling_func_name/common_calling_func.txt` | `src/main/resources/calling_func_name/` | `CommonCallingFuncNameFile` — cross-version patterns |

These are read-only, pre-built databases. They are never written to during Ghidra analysis.

Sources: [scripts/extract.sh:40-43]()

---

## High-Level Toolchain Structure

The toolchain is split into two independent stages that feed into each other: **binary compilation** (build scripts) and **feature extraction** (extraction scripts).

**Toolchain Component Relationships**

```mermaid
flowchart TD
    subgraph "scripts/build/"
        versions["versions.txt\n(Go version list)"]
        sample["sample.go\n(minimal program source)"]
        install["install.sh\n(provisions toolchains)"]
        build["build.sh / MakeGoEach()\n(compiles per-version binaries)"]
    end

    subgraph "scripts/"
        extract["extract.sh\n(pipeline orchestrator)"]
        dump["dump_calling_func.py\n(Jython postScript)"]
        addbsim["AddGolangProgramToH2BSimDatabaseScript.java\n(Jython postScript)"]
        makecommon["make_common_calling_func.py\n(Python3 consolidator)"]
        seeddb["golang.mv.db\n(seed H2 database)"]
    end

    subgraph "dump/ (intermediate output)"
        cfn_txt["calling_func_name/\nos_arch_version.txt files"]
        dump_db["golang.mv.db\n(populated H2 database)"]
        common_txt["calling_func_name/\ncommon_calling_func.txt"]
    end

    subgraph "GolangAnalyzerExtension/src/main/resources/"
        final_db["golang.mv.db"]
        final_cfn["calling_func_name/*.txt"]
        final_common["calling_func_name/common_calling_func.txt"]
    end

    versions --> install
    versions --> build
    sample --> build
    install --> build
    build -->|"binaries for each version"| extract
    seeddb -->|"cp to dump/"| extract
    extract -->|"analyzeHeadless + postScript"| dump
    extract -->|"analyzeHeadless + postScript"| addbsim
    dump -->|"writes per-binary .txt"| cfn_txt
    addbsim -->|"populates"| dump_db
    cfn_txt --> makecommon
    makecommon -->|"writes"| common_txt
    extract -->|"cp -a dump/. resources/"| final_db
    extract -->|"cp -a dump/. resources/"| final_cfn
    extract -->|"cp -a dump/. resources/"| final_common
```

Sources: [scripts/extract.sh:1-43](), [scripts/build/build.sh:1-17](), [scripts/build/install.sh:1-7]()

---

## Input: Compiled Go Binaries

The extraction pipeline requires a directory of pre-compiled Go binaries as input. These binaries are produced by the build scripts in `scripts/build/`.

**Binary Naming Convention**

The filenames of compiled binaries follow a strict convention that encodes OS, architecture, and Go version. Both `build.sh` and `dump_calling_func.py` depend on this naming scheme.

Example filename: `sample_windows_amd64_windows_amd64_go1.21.0`

- Built by `MakeGoEach` in [scripts/build/build.sh:1-14]()
- Parsed by `dump_calling_func.py` at [scripts/dump_calling_func.py:52]() — the script strips the first `_`-delimited component to derive the output filename

The `sample.go` source at [scripts/build/sample.go:1-10]() is a minimal program that imports `fmt` and calls `fmt.Println` three times. The three distinct string arguments ensure the standard library is linked in a consistent, recognizable call pattern.

`versions.txt` at [scripts/build/versions.txt:1-97]() lists every Go version for which a binary is compiled. At time of writing it spans from `go1.13.15` through `go1.25rc3` — over 90 versions.

Sources: [scripts/build/build.sh:1-17](), [scripts/build/sample.go:1-10](), [scripts/build/versions.txt:1-10]()

---

## Extraction Pipeline: `extract.sh`

`extract.sh` is the central orchestrator. It loops over every compiled binary in a target directory and runs two sequential Ghidra headless analysis passes on each one.

**`extract.sh` Execution Flow**

```mermaid
flowchart TD
    A["extract.sh start"] --> B["mkdir dump/calling_func_name\ncp golang.mv.db dump/"]
    B --> C["Validate env:\nPROJECT_LOCATION, PROJECT_NAME,\nTARGETS_DIR, GHIDRA_INSTALL_DIR"]
    C --> D["for each binary in TARGETS_DIR"]
    D --> E["analyzeHeadless -import target\n-postScript dump_calling_func.py"]
    E --> F["analyzeHeadless -noanalysis -process target\n-postScript AddGolangProgramToH2BSimDatabaseScript.java"]
    F --> D
    D --> G["python3 make_common_calling_func.py"]
    G --> H["cp -a dump/. GolangAnalyzerExtension/src/main/resources/"]
```

Key implementation details:

- Pass 1 (`-import`): Ghidra imports and *analyzes* the binary. `dump_calling_func.py` runs as a post-analysis script and writes a `.txt` file to `dump/calling_func_name/`.
- Pass 2 (`-noanalysis -process`): Ghidra reopens the same project entry (already analyzed) but skips re-analysis. `AddGolangProgramToH2BSimDatabaseScript.java` runs to populate `dump/golang.mv.db` with BSim signatures.
- After the loop, `make_common_calling_func.py` consolidates all per-binary `.txt` files into `common_calling_func.txt`.
- The final `cp` copies everything in `dump/` to the extension's resource directory.

Sources: [scripts/extract.sh:1-43]()

---

## Script Roles and Data Formats

### `dump_calling_func.py`

A Jython script run inside Ghidra headless (`#@runtime Jython`). For every function in the analyzed binary (excluding `main.main`), it records:
- Entry point address (hex)
- Function name
- Pre-comment (file/line comment added by the extension's analysis)
- Ordered list of called function names (from CALL and tail-JUMP references)

Output line format (pipe-delimited):

```
<entry_addr>|<func_name>|<file_line_comment>[|<callee_name>...]
```

Written to `dump/calling_func_name/<os>_<arch>_<version>.txt`.

Sources: [scripts/dump_calling_func.py:18-53]()

---

### `AddGolangProgramToH2BSimDatabaseScript.java`

A Ghidra Java script that adds BSim function signatures for the current program into the H2 database at `dump/golang.mv.db`.

The script:
1. Removes `main.main` from the listing before signature generation, so the trivial entry point does not pollute the database.
2. Opens a `FunctionDatabase` connection to the H2 file via `BSimClientFactory.buildClient`.
3. Instantiates `GenSignatures` using the database's `LSHVectorFactory` and metadata (`trackcallgraph`, `execats`, `functionTags`, `dateColumnName`).
4. Calls `gensig.openProgram(...)` and `gensig.scanFunctions(...)` to compute signatures for all functions.
5. Creates an `InsertRequest` and executes it against the database.

The `golang.mv.db` seed file (at `scripts/golang.mv.db`) is the initial empty H2 database schema. `extract.sh` copies it to `dump/golang.mv.db` before the loop begins, and each script invocation appends to it.

Sources: [scripts/AddGolangProgramToH2BSimDatabaseScript.java:1-115](), [scripts/extract.sh:5]()

---

### `make_common_calling_func.py`

A Python 3 script that post-processes all per-binary `.txt` files in `dump/calling_func_name/` into a single `common_calling_func.txt` file. It runs after the Ghidra loop completes.

The algorithm has two phases:

**Phase 1 — Build per-function, per-version common calling chains**

For every function name seen across all files, the script computes:
- `pre_calling`: the longest common *prefix* of the callee lists across all binaries that share the same Go version
- `post_calling`: the longest common *suffix* of those same callee lists

These represent the most stable call patterns: functions that are always called first / last, regardless of OS or architecture variation within a version.

Only entries derived from `windows_amd64_*` files are written to the output (controlled by `AMD64_MARKER` at [scripts/make_common_calling_func.py:8]()).

**Phase 2 — Consolidate identical patterns across versions**

Lines with identical callee chains but different Go version prefixes are collapsed into a single line with a comma-separated version list:

```
go1.20,go1.21,go1.22|<func_name>|pre|<pre_callees...>|post|<post_callees...>
```

Sources: [scripts/make_common_calling_func.py:1-145]()

---

## Data Flow: From Binary to Bundled Resource

**Data Flow Across Scripts and Resource Files**

```mermaid
flowchart LR
    subgraph "Binary Compilation"
        sample_go["sample.go"]
        build_sh["build.sh\nMakeGoEach()"]
        binaries["sample_windows_amd64/\nsample_windows_amd64_go1.X"]
    end

    subgraph "Ghidra Headless Pass 1"
        ghidra1["analyzeHeadless -import"]
        dump_py["dump_calling_func.py\nlist_called()\nmain()"]
        cfn_files["dump/calling_func_name/\nwindows_amd64_go1.X.txt"]
    end

    subgraph "Ghidra Headless Pass 2"
        ghidra2["analyzeHeadless -noanalysis"]
        bsim_java["AddGolangProgramToH2BSimDatabaseScript\nGenSignatures\nInsertRequest"]
        mvdb["dump/golang.mv.db"]
    end

    subgraph "Post-processing"
        make_common["make_common_calling_func.py\ncollect_all_data()\nbuild_common_calling_map()\nconsolidate_versions()"]
        common_txt["dump/calling_func_name/\ncommon_calling_func.txt"]
    end

    subgraph "Bundled Resources"
        res_db["resources/golang.mv.db"]
        res_cfn["resources/calling_func_name/\n*.txt"]
        res_common["resources/calling_func_name/\ncommon_calling_func.txt"]
    end

    sample_go --> build_sh --> binaries
    binaries --> ghidra1 --> dump_py --> cfn_files
    binaries --> ghidra2 --> bsim_java --> mvdb
    cfn_files --> make_common --> common_txt
    mvdb --> res_db
    cfn_files --> res_cfn
    common_txt --> res_common
```

Sources: [scripts/extract.sh:1-43](), [scripts/dump_calling_func.py:35-58](), [scripts/AddGolangProgramToH2BSimDatabaseScript.java:29-114](), [scripts/make_common_calling_func.py:136-145]()

---

## Prerequisites for Running the Pipeline

| Requirement | Where Used | Notes |
|---|---|---|
| `GHIDRA_INSTALL_DIR` env var | [scripts/extract.sh:20-23]() | Must point to a Ghidra installation with BSim support |
| Ghidra project directory | `PROJECT_LOCATION`, `PROJECT_NAME` arguments | Created/reused by headless analyzer |
| Target binaries directory | `TARGETS_DIR` argument | Output of `build.sh` |
| Go toolchains on PATH | [scripts/build/install.sh:1-7]() | Installed via `golang.org/dl/<version>@latest` |
| `golanganalyzerextension` Jython module | [scripts/dump_calling_func.py:9]() | Extension must be installed in the Ghidra project |
| `dump/golang.mv.db` seed | [scripts/extract.sh:5]() | Copied from `scripts/golang.mv.db` before the loop |

The GolangAnalyzerExtension itself must be installed in Ghidra before running `extract.sh`, because `dump_calling_func.py` imports the `golanganalyzerextension` Jython module, which populates the file/line pre-comments that the script reads back out.

Sources: [scripts/extract.sh:11-28](), [scripts/dump_calling_func.py:9](), [scripts/build/install.sh:1-7]()

---

