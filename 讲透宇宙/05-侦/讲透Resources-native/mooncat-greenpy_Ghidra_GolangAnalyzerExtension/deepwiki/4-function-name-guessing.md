<!-- source: DeepWiki mcp.deepwiki.com · repo mooncat-greenpy/Ghidra_GolangAnalyzerExtension · page 4 Function Name Guessing · fetched 2026-11-16 -->

# Function Name Guessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CommonCallingFuncNameFile.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java)
- [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java](GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CallingFuncNameResourceTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CommonCallingFuncNameFileTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/CommonCallingFuncNameFileTest.java)
- [GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java](GolangAnalyzerExtension/src/test/java/golanganalyzerextension/guess/GuessedFuncNamesTest.java)
- [GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt](GolangAnalyzerExtension/src/test/resources/calling_func_name/test_test_test.txt)

</details>



This page describes the purpose and overall design of the function name guessing subsystem: what problem it solves, how the three-phase workflow is structured, and how the key data structures connect all phases. For detailed documentation on each component, see:

- [BSim-Based Guessing](#4.2)
- [Call Pattern Resources](#4.3)
- [Guessed Name Storage and Confidence](#4.4)
- [FuncNameGuesser – Guessing Orchestrator](#4.1)

---

## Motivation

Stripped Go binaries discard all function name symbols. The extension's primary analysis pipeline (see [Core Analysis Pipeline](#3)) can recover names for functions that appear in the binary's `pclntab` metadata, but not for functions whose names have been fully stripped or that Ghidra has not yet resolved into function objects.

The guessing subsystem provides a probabilistic complement: given a Go binary that has been partially annotated, it attempts to name the remaining anonymous functions using three independent signals:

| Signal | Source | Confidence assigned |
|---|---|---|
| Binary similarity (BSim) | `golang.mv.db` pattern database | `LOW` |
| Source file / line comment match | `calling_func_name/<os>_<arch>_<version>.txt` | `HIGH` |
| Address offset pattern (placement) | Same per-version file | `LOW` – `MEDIUM` |

All results accumulate into a shared `GuessedFuncNames` map, and only names that meet the user-configured confidence threshold are written back to the Ghidra program.

---

## Package Layout

All guessing code lives in the `golanganalyzerextension.guess` package.

**Component map:**

```mermaid
graph TD
    FNG["FuncNameGuesser\n(orchestrator)"]
    GB["GolangBsim\n(BSim queries)"]
    CFNR["CallingFuncNameResource\n(per-version call data)"]
    CCFNF["CommonCallingFuncNameFile\n(cross-version patterns)"]
    GFN["GuessedFuncNames\n(result accumulator)"]
    GN["GuessedName\n(single entry)"]
    GC["GuessedConfidence\n(priority enum)"]

    FNG --> GB
    FNG --> CFNR
    FNG --> GFN
    CFNR --> CCFNF
    GFN --> GN
    GN --> GC
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:31-44](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:1-57](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java:1-43]()

---

## Three-Phase Workflow

The entry point is `FuncNameGuesser.guess()`. It runs three phases in sequence, all writing into the same `GuessedFuncNames` instance.

**Phases and confidence levels assigned:**

```mermaid
flowchart TD
    Start(["FuncNameGuesser.guess()"])

    subgraph "Phase 1 – BSim"
        P1A["GolangBsim.guess(guessed_names_holder)"]
        P1B["Derive go_version / os / arch\nfrom ExecutableResult scoring"]
        P1C["Populate GuessedFuncNames\nconfidence = LOW"]
        P1A --> P1B --> P1C
    end

    subgraph "Phase 2 – File/Line Match"
        P2A["CallingFuncNameResource constructor\nload os_arch_version.txt + common_calling_func.txt"]
        P2B["guess_func_name_by_file_line()\nmatch PRE_COMMENT on each function"]
        P2C["Populate GuessedFuncNames\nconfidence = HIGH"]
        P2A --> P2B --> P2C
    end

    subgraph "Phase 3 – Placement Gap-fill"
        P3A["guess_calling_func()\nanalyze call patterns from known names"]
        P3B["get_func_name_by_placement()\noffset-based inference over FunctionIterator"]
        P3C["collect_func_name_by_placement() x5\niterative single-gap fill"]
        P3D["guess_runtime_main() + guess_main()\nspecial-case entry points"]
        P3A --> P3B --> P3C --> P3D
    end

    subgraph "Application"
        R["rename_func_for_guess()\napply names >= confidence threshold\nadd _GAEguess suffix"]
    end

    Start --> P1A
    P1C --> P2A
    P2C --> P3A
    P3D --> R
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:214-231](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()

---

## Key Data Structures

### `GuessedConfidence`

A five-level enum defined in [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedConfidence.java:3-8]():

| Ordinal | Name | `priority()` | Typical source |
|---|---|---|---|
| 0 | `VERY_LOW` | 0 | Internal / propagated |
| 1 | `LOW` | 1 | BSim match, placement offset |
| 2 | `MEDIUM` | 2 | `collect_func_name_by_placement` gap-fill |
| 3 | `HIGH` | 3 | File/line comment match |
| 4 | `VERY_HIGH` | 4 | Hardcoded entry-point (`_rt0_<arch>_<os>`) |

The `prev()` method steps one level down (e.g., `VERY_HIGH → HIGH`). This is used when propagating confidence from a known function to its callees, so confidence degrades as the inference chain lengthens.

### `GuessedName`

A simple value object ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedName.java:5-47]()) holding three fields:

- `addr` – Ghidra `Address` of the function entry point
- `name` – the candidate function name string
- `confidence` – a `GuessedConfidence` level

Equality is defined over all three fields.

### `GuessedFuncNames`

A map from `Address → GuessedName` ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GuessedFuncNames.java:10-57]()):

- `put(addr, name, confidence)` – inserts or overwrites. A new entry only overwrites an existing one if its confidence ordinal is **greater than or equal to** the current entry's ordinal. Lower-confidence writes are silently ignored.
- `get_name(addr)` / `get_confidence(addr)` – field accessors.
- `guessed_names()` – returns the full `Collection<GuessedName>`, used for iteration during call-pattern propagation.

This accumulator is shared across all three phases. Because earlier phases assign lower confidence, later phases (file/line, placement) can always overwrite with more authoritative names.

---

## How Phase Results Connect

The diagram below maps each method call to the class that owns it and the confidence it writes.

```mermaid
flowchart LR
    subgraph "GolangBsim"
        GB_guess["guess(GuessedFuncNames)"]
    end

    subgraph "CallingFuncNameResource"
        CFNR_fl["guess_func_name_by_file_line()"]
        CFNR_pl["get_func_name_by_placement()"]
        CFNR_cpl["collect_func_name_by_placement()"]
    end

    subgraph "FuncNameGuesser"
        FNG_rt0["put _rt0_arch_os → VERY_HIGH"]
        FNG_rt["guess_runtime_main()"]
        FNG_m["guess_main()"]
        FNG_gc["analyze_calling_func()"]
    end

    GFN["GuessedFuncNames\n(shared accumulator)"]

    GB_guess -- "LOW" --> GFN
    FNG_rt0 -- "VERY_HIGH" --> GFN
    CFNR_fl -- "HIGH" --> GFN
    FNG_gc -- "src_confidence or prev()" --> GFN
    CFNR_pl -- "LOW" --> GFN
    CFNR_cpl -- "MEDIUM" --> GFN
    FNG_rt -- "src_confidence" --> GFN
    FNG_m -- "src_confidence" --> GFN
```

Sources: [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:65-83](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:129-143](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:145-200](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/CallingFuncNameResource.java:226-270](), [GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/GolangBsim.java:124-143]()

---

## Applying Results to the Program

After all phases complete, `FuncNameGuesser.rename_func_for_guess()` ([GolangAnalyzerExtension/src/main/java/golanganalyzerextension/guess/FuncNameGuesser.java:382-403]()) iterates `GuessedFuncNames` and:

1. Skips any entry whose `confidence.ordinal()` is below `AnalyzerOption.get_guess_confidence_func()`.
2. Appends `_GAEguess` to the candidate name to mark it as a guess (e.g., `runtime.schedinit_GAEguess`).
3. If no Ghidra `Function` object exists at the address, creates one via `CreateFunctionCmd`.
4. If a function exists but its current name contains `FUN_` or `entry` (Ghidra's default placeholders), renames it and records it in `GolangAnalyzerExtensionService`.
5. Functions with names that do not match those patterns are left unchanged, preventing overwrites of names already resolved by the main analysis pipeline.

---

## Interaction with the Rest of the Analyzer

The guessing subsystem is optional and runs only when the user has enabled the guess option in `AnalyzerOption`. It is invoked from the top-level `GolangAnalyzerExtensionAnalyzer.added()` method after `FunctionModifier` and `StringExtractor` have already run (see [Core Analysis Pipeline](#3)). The BSim phase also serves a secondary purpose: deriving the Go version, OS, and architecture when `pclntab` metadata is absent or the user has not overridden them manually (see [Analyzer Entry Point and Configuration](#3.1)).

The bundled resource files consumed by this subsystem (`golang.mv.db`, `calling_func_name/*.txt`, `common_calling_func.txt`) are produced offline by the build toolchain described in [Resource Generation Tools](#5).

---

