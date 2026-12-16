<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 5 Early Function Analysis and Isolation · fetched 2026-11-16 -->

# Early Function Analysis and Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h](include/revng/EarlyFunctionAnalysis/CFGAnalyzer.h)
- [include/revng/EarlyFunctionAnalysis/CollectCFG.h](include/revng/EarlyFunctionAnalysis/CollectCFG.h)
- [include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h](include/revng/EarlyFunctionAnalysis/FunctionSummaryOracle.h)
- [include/revng/EarlyFunctionAnalysis/Outliner.h](include/revng/EarlyFunctionAnalysis/Outliner.h)
- [include/revng/FunctionIsolation/EnforceABI.h](include/revng/FunctionIsolation/EnforceABI.h)
- [include/revng/FunctionIsolation/InvokeIsolatedFunctions.h](include/revng/FunctionIsolation/InvokeIsolatedFunctions.h)
- [include/revng/FunctionIsolation/IsolateFunctions.h](include/revng/FunctionIsolation/IsolateFunctions.h)
- [include/revng/FunctionIsolation/PromoteCSVs.h](include/revng/FunctionIsolation/PromoteCSVs.h)
- [lib/BasicAnalyses/RemoveHelperCalls.cpp](lib/BasicAnalyses/RemoveHelperCalls.cpp)
- [lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp](lib/EarlyFunctionAnalysis/AttachDebugInfo.cpp)
- [lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp](lib/EarlyFunctionAnalysis/CFGAnalyzer.cpp)
- [lib/EarlyFunctionAnalysis/CollectCFG.cpp](lib/EarlyFunctionAnalysis/CollectCFG.cpp)
- [lib/EarlyFunctionAnalysis/DetectABI.cpp](lib/EarlyFunctionAnalysis/DetectABI.cpp)
- [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp](lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp)
- [lib/EarlyFunctionAnalysis/Outliner.cpp](lib/EarlyFunctionAnalysis/Outliner.cpp)
- [lib/FunctionIsolation/EnforceABI.cpp](lib/FunctionIsolation/EnforceABI.cpp)
- [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp](lib/FunctionIsolation/InvokeIsolatedFunctions.cpp)
- [lib/FunctionIsolation/IsolateFunctions.cpp](lib/FunctionIsolation/IsolateFunctions.cpp)
- [lib/FunctionIsolation/PromoteCSVs.cpp](lib/FunctionIsolation/PromoteCSVs.cpp)

</details>



## Purpose and Scope

The **Early Function Analysis and Isolation** phase bridges binary lifting and downstream canonicalization by recovering control flow graphs (CFGs), inferring calling conventions (ABIs), extracting isolated function bodies from the monolithic root module, and promoting global CPU State Variables (CSVs) into proper function parameters and local variables. 

This phase is divided into four major stages, each detailed in its respective child page:
1. **CFG Recovery and ABI Detection** ([CFG Recovery and ABI Detection](#5.1)) — Analyzing control flow and collecting function summaries.
2. **Function Isolation** ([Function Isolation](#5.2)) — Extracting functions from the root module using `Isolate` [include/revng/FunctionIsolation/IsolateFunctions.h:21-30]() and re-invoking them [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp:28-57]().
3. **ABI Enforcement** ([ABI Enforcement](#5.3)) — Rewriting function signatures to be ABI-compliant using `EnforceABI` [lib/FunctionIsolation/EnforceABI.cpp:45-97]().
4. **CSV Promotion and Lifting Artifact Removal** ([CSV Promotion and Lifting Artifact Removal](#5.4)) — Promoting global CSVs via `PromoteCSVs` [lib/FunctionIsolation/PromoteCSVs.cpp:62-86]() and cleaning helper calls [lib/BasicAnalyses/RemoveHelperCalls.cpp:22-35]().

Sources: [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](), [lib/FunctionIsolation/IsolateFunctions.cpp:33-52](), [lib/FunctionIsolation/EnforceABI.cpp:45-97](), [lib/FunctionIsolation/PromoteCSVs.cpp:62-86]()

---

## Pipeline Architecture and Code Entities

The following diagram illustrates how raw lifted LLVM modules flow through the early function analysis and isolation pipeline, bridging conceptual transformation stages to actual C++ classes and passes in the codebase.

Title: "Early Function Analysis and Isolation Pipeline Architecture"
```mermaid
graph TB
    subgraph NaturalLanguage["System Concepts"]
        CFG["CFG Recovery"]
        ABI["ABI Detection"]
        ISO["Function Isolation"]
        ENF["ABI Enforcement"]
        CSV["CSV Promotion"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CollectCFGPass["revng::pypeline::piperuns::CollectCFG<br/>lib/EarlyFunctionAnalysis/CollectCFG.cpp"]
        DetectABIPass["efa::DetectABI<br/>lib/EarlyFunctionAnalysis/DetectABI.cpp"]
        IsolatePass["revng::pypeline::piperuns::Isolate<br/>include/revng/FunctionIsolation/IsolateFunctions.h"]
        EnforceABIPass["EnforceABI<br/>lib/FunctionIsolation/EnforceABI.cpp"]
        PromoteCSVsPass["PromoteCSVs<br/>lib/FunctionIsolation/PromoteCSVs.cpp"]
    end

    CFG --> CollectCFGPass
    ABI --> DetectABIPass
    ISO --> IsolatePass
    ENF --> EnforceABIPass
    CSV --> PromoteCSVsPass
```
Sources: [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](), [lib/EarlyFunctionAnalysis/DetectABI.cpp:124-183](), [include/revng/FunctionIsolation/IsolateFunctions.h:21-65](), [lib/FunctionIsolation/EnforceABI.cpp:45-97](), [lib/FunctionIsolation/PromoteCSVs.cpp:62-86]()

---

## CFG Recovery and ABI Detection

The first stage recovers basic blocks, builds control flow graphs for each identified function, analyzes call sites, and tracks register/stack usage. `CollectCFG` uses `efa::CFGAnalyzer` and `efa::FunctionSummaryOracle` to query prototype data and explore function boundaries [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](). Meanwhile, `efa::DetectABI` executes fixed-point analyses to determine callee-saved registers, final stack offsets, and argument passing conventions [lib/EarlyFunctionAnalysis/DetectABI.cpp:160-183]().

For details, see [CFG Recovery and ABI Detection](#5.1).

Sources: [lib/EarlyFunctionAnalysis/CollectCFG.cpp:76-122](), [lib/EarlyFunctionAnalysis/DetectABI.cpp:160-183](), [lib/EarlyFunctionAnalysis/FunctionSummaryOracle.cpp:71-108]()

---

## Function Isolation

Once control flow graphs and call boundaries are known, the `Isolate` pass extracts individual functions from the monolithic root LLVM module [include/revng/FunctionIsolation/IsolateFunctions.h:52-73](). Using outlining facilities (`efa::Outliner`), it clones basic blocks into modular function representations (`LLVMFunctionContainer`) and manages function dispatchers for indirect branches [lib/FunctionIsolation/IsolateFunctions.cpp:33-52](), [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp:28-57]().

For details, see [Function Isolation](#5.2).

Sources: [lib/FunctionIsolation/IsolateFunctions.cpp:33-52](), [include/revng/FunctionIsolation/IsolateFunctions.h:21-73](), [lib/FunctionIsolation/InvokeIsolatedFunctions.cpp:28-75]()

---

## ABI Enforcement

Isolated functions initially retain a generic `void()` signature where state interactions occur via global CSV variables. The `EnforceABI` pass reads function prototypes and register usage metadata (`abi::FunctionType::UsedRegisters`) to transform these signatures into proper LLVM function prototypes with explicit arguments and return values [lib/FunctionIsolation/EnforceABI.cpp:45-97](). It inserts prologues and epilogues to marshal registers to and from global variables, and rewrites all call sites accordingly [lib/FunctionIsolation/EnforceABI.cpp:101-169]().

For details, see [ABI Enforcement](#5.3).

Sources: [lib/FunctionIsolation/EnforceABI.cpp:45-97](), [lib/FunctionIsolation/EnforceABI.cpp:101-169]()

---

## CSV Promotion and Lifting Artifact Removal

The final stage promotes global CPU State Variables (CSVs) into local `alloca` instructions inside each isolated function using monotone framework analyses (`PromoteCSVs`) [lib/FunctionIsolation/PromoteCSVs.cpp:62-86](). It also generates dedicated helper wrappers for helper functions that require CSV access and invokes cleanup passes like `RemoveHelperCallsPass` to strip lifting artifacts and replace helper invocations with opaque register clobbering [lib/BasicAnalyses/RemoveHelperCalls.cpp:22-35]().

For details, see [CSV Promotion and Lifting Artifact Removal](#5.4).

Sources: [lib/FunctionIsolation/PromoteCSVs.cpp:62-86](), [lib/BasicAnalyses/RemoveHelperCalls.cpp:22-35]()

---

