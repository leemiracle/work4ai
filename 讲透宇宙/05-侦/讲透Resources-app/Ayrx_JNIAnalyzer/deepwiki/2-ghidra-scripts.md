<!-- source: DeepWiki mcp.deepwiki.com · repo Ayrx/JNIAnalyzer · page 2 Ghidra Scripts · fetched 2026-11-16 -->

# Ghidra Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/ghidra_scripts/README.txt](JNIAnalyzer/ghidra_scripts/README.txt)
- [README.md](README.md)

</details>



## Purpose and Scope

This section provides a high-level overview of the user-facing Ghidra scripts provided by `JNIAnalyzer`. These scripts automate the recovery of Java Native Interface (JNI) function signatures, resolve dynamic `RegisterNatives` calls using P-Code analysis, and ingest execution traces from external instrumentation tools. All scripts leverage shared helper methods and data types managed by the core library `me.ayrx.JNIUtils` [README.md:3-43]().

As this is a parent page, the descriptions below are high-level summaries. For comprehensive technical walk-throughs, implementation details, and edge-case handling, refer to the child pages linked in each subsection.

```mermaid
graph TD
    ScriptOne["ghidra_scripts/JNIAnalyzer.java"] --> SharedUtils["me.ayrx.JNIUtils"]
    ScriptTwo["ghidra_scripts/RegisterNatives.java"] --> SharedUtils
    ScriptThree["ghidra_scripts/TraceRegisterNatives.java"] --> SharedUtils
    SharedUtils --> DataArchive["jni_all.gdt"]
```

Sources: `README.md:1-49`

---

## Overview of Scripts

The `ghidra_scripts/` directory houses the primary entry points invoked by analysts inside the Ghidra GUI. The table below summarizes their core responsibilities, inputs, and integration points with the binary analysis workflow.

| Script Name | Primary Purpose | Input Source | Child Page Link |
| :--- | :--- | :--- | :--- |
| `JNIAnalyzer.java` | Static signature extraction and application | APK file (parsed via `jadx`) | [JNIAnalyzer.java — Signature Application](#2.1) |
| `RegisterNatives.java` | P-Code analysis for dynamic registration | Decompiled Ghidra function (`HighFunction`) | [RegisterNatives.java — P-Code Analysis](#2.2) |
| `TraceRegisterNatives.java` | Ingestion of runtime execution traces | JSON trace export file | [TraceRegisterNatives.java — Trace Ingestion](#2.3) |

Sources: `README.md:14-43`

---

## 2.1 JNIAnalyzer.java — Signature Application

The `JNIAnalyzer.java` script automates the mapping of Java native methods from an Android APK to their corresponding native functions within the Ghidra binary. By utilizing `jadx` under the hood, it extracts method signatures, computes mangled symbol names (including handling overloaded methods and Unicode escape sequences), and applies return types and parameter configurations across matching binary functions [README.md:16-25]().

```mermaid
graph TD
    ApkFile["APKInput"] --> JadxEngine["jadx Decompiler"]
    JadxEngine --> ManglingProc["Name Mangling and Overload Resolution"]
    ManglingProc --> GhidraListing["ghidra_scripts/JNIAnalyzer.java"]
    GhidraListing --> ApplySig["applyFunctionSignature"]
```

For detailed implementation walkthroughs, name mangling rules, Unicode conversion logic, and comment-based opt-outs like `JNIAnalyzer:IGNORE`, see [JNIAnalyzer.java — Signature Application](#2.1).

Sources: `README.md:16-28`

---

## 2.2 RegisterNatives.java — P-Code Analysis

Because many modern Android applications resolve native functions dynamically at runtime via `JNIEnv->RegisterNatives`, static symbol matching is often insufficient. The experimental `RegisterNatives.java` script inspects Ghidra's intermediate P-Code representation (`HighFunction` and `VarnodeAST`) to detect calls to `RegisterNatives`, trace register/varnode dependencies, check JNIEnv offsets (such as `0x35c`), and automatically apply `JNINativeMethod` structure definitions [README.md:36-43]().

```mermaid
graph TD
    FunctionCall["Decompiled Function"] --> PCodeAnalysis["VarnodeAST / HighFunction Analysis"]
    PCodeAnalysis --> JNIEnvCheck["JNIEnv Offset Check 0x35c"]
    JNIEnvCheck --> StructApply["JNINativeMethod Structure Assignment"]
```

For details on varnode resolution, caller traversal algorithms, and limitations of this experimental analysis, see [RegisterNatives.java — P-Code Analysis](#2.2).

Sources: `README.md:36-43`

---

## 2.3 TraceRegisterNatives.java — Trace Ingestion

When dynamic instrumentation tools (such as `trace_registernatives`) record native method registrations at runtime, `TraceRegisterNatives.java` ingests the resulting JSON exports to annotate the Ghidra project [README.md:29-33](). It parses the JSON structure using Gson, rebases recorded addresses against the target binary's image base, and labels method arrays and registration sites.

```mermaid
graph TD
    JsonOutput["trace_registernatives JSON"] --> GsonParser["Gson Parser"]
    GsonParser --> AddressRebase["Image Base Rebasing"]
    AddressRebase --> Labeling["Label Method Arrays in Ghidra"]
```

For specifics on JSON schema parsing, address calculation, and array labeling logic, see [TraceRegisterNatives.java — Trace Ingestion](#2.3).

Sources: `README.md:29-34`

---

