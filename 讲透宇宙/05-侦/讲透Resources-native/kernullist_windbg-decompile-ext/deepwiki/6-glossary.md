<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [include/decomp/analyzer.h](include/decomp/analyzer.h)
- [include/decomp/pseudo_tokens.h](include/decomp/pseudo_tokens.h)
- [include/decomp/types.h](include/decomp/types.h)
- [include/decomp/verifier.h](include/decomp/verifier.h)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, architectural concepts, data structures, and external integrations used throughout `windbg-decompile-ext`. Each entry links to relevant definitions, files, and classes within the codebase to serve as a technical reference for developers working with the extension and shared analysis library (`decomp_shared`).

Sources: `README.md:1-46` [README.md:1-46]

---

## 1. Core Analyzer & Fact Structures

### AnalysisFacts
`AnalysisFacts` is the primary aggregate data structure produced by the local analysis pipeline. It encapsulates all recovered metadata for a target function, including basic blocks, disassembled instructions, stack frame facts, memory accesses, type hints, call targets, and evidence graphs.
- **Defined in**: `[include/decomp/types.h:1-279]()`
- **Builder**: `BuildAnalysisFacts(...)` in `[include/decomp/analyzer.h:11-20]()`

### EvidenceGraph
A unified graph structure that links high-signal analyzer facts, PDB metadata, and observed debugger behavior back to specific instruction addresses and basic blocks (`BasicBlock`). Nodes and edges represent semantic relationships, enabling the verifier and prompt generator to cross-reference claims against concrete code sites.
- **Defined in**: `[ROADMAP.md:52-57]()`, `[README.md:34]()`
- **Refresher**: `RefreshEvidenceGraph(AnalysisFacts& facts)` in `[include/decomp/analyzer.h:23-23]()`

### SSA-lite
A lightweight static single assignment (SSA) style recovery mechanism tailored for x64 assembly. It tracks incoming register arguments, stack-slot locals, merge candidates (`ValueMerge`), and normalized branch conditions without full-blown SSA dominance frontier computation.
- **Referenced in**: `[README.md:23-23]()`, `[ROADMAP.md:21-21]()`

### ir_values
Low-level intermediate representation (IR) value facts generated during analysis. Each `IrValue` captures definition sites, target registers/locals, expression strings, canonicalized copies/constants, and use-def chain linkages (`uses`).
- **Defined in**: `[include/decomp/types.h:217-231]()`
- **Referenced in**: `[README.md:24-24]()`

### block_value_states
Per-block reaching definitions maintaining `LiveIn` and `LiveOut` sets of register and stack-slot values (`ReachingValue`). This structure tracks converged variable states across basic block boundaries to assist alias analysis and verifier checks.
- **Defined in**: `[include/decomp/types.h:242-249]()`
- **Referenced in**: `[ROADMAP.md:63-63]()`

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Concept"]
    A["Per-Block Reaching Definitions"] --> B["Live-In and Live-Out Variables"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
    C["decomp::BlockValueState"] --> D["std::vector<decomp::ReachingValue> LiveIn"]
    C --> E["std::vector<decomp::ReachingValue> LiveOut"]
    D --> F["decomp::ReachingValue"]
    E --> F
    end
    A -.-> C
    Sources: [include/decomp/types.h:233-249](), [ROADMAP.md:59-65]()
```

Sources: `[include/decomp/analyzer.h:11-23]()`, `[include/decomp/types.h:217-249]()`, `[README.md:23-34]()`, `[ROADMAP.md:52-65]()`

---

## 2. Control Flow, ABI, and Semantics

### control_flow regions
Dominator-backed control flow structures representing natural loops, if/else branch candidates, switch statements, and irreducible control flow. Rather than relying solely on raw basic block jumps, control flow regions structure the CFG hierarchically.
- **Referenced in**: `[README.md:26-26]()`, `[ROADMAP.md:67-70]()`

### ABI facts
Metadata capturing the Microsoft x64 calling convention mechanics. This includes shadow/home slots, stack pointer deltas (`StackPointerFact`), prolog/epilog recognition, tail calls, thunks, import-wrapper candidates, and SIMD/FP argument registers (`xmm0` through `xmm3`).
- **Defined in**: `[include/decomp/types.h:71-88]()`
- **Referenced in**: `[README.md:27-28]()`

### type_hints
Inferred type constraints associated with pointer-like values, stack locals, structure field offsets, scaled-index arrays, enum-like comparisons, bitflag tests, and vtable access patterns.
- **Referenced in**: `[README.md:29-29]()`, `[ROADMAP.md:72-74]()`

### idioms
Recognized assembly patterns and library signatures, including memory/string helper routines, security cookies (`__security_cookie`), stack probes (`__chkstk`), heap allocators, aggregate initializers, and RIP-relative global/import loads.
- **Referenced in**: `[README.md:30-30]()`

### callee_summaries & CallTargetInfo
`CallTargetInfo` and interprocedural callee summaries describe direct calls, register/memory indirect calls, virtual call targets, return types, parameter models, side effects, memory effects, and ownership hints.
- **Referenced in**: `[README.md:31-31]()`, `[ROADMAP.md:77-79]()`

Sources: `[include/decomp/types.h:71-138]()`, `[README.md:26-31]()`, `[ROADMAP.md:67-79]()`

---

## 3. Presentation, Processing, and Verification

### pseudo tokens
Lexed structural elements of generated pseudo-C code (`PseudoCodeToken`). Used by the extension and DML renderers for syntax highlighting and symbol navigation.
- **Defined in**: `[include/decomp/pseudo_tokens.h:9-11]()`
- **Referenced in**: `[README.md:36-36]()`

### DML
Desktop Markup Language used by WinDbg to render clickable hyperlinks, colored text, and structured tables in the debugger output window. The extension uses DML for entry point, basic block, evidence, and call-target navigation.
- **Referenced in**: `[README.md:36-36]()`, `[ROADMAP.md:41-41]()`

### DbgEng
Microsoft's Debugger Engine API (`dbgeng.h`, `dbghelp.h`) used by `src/extension` to interact with live memory, symbols, stack frames, and modules in WinDbg.
- **Referenced in**: `[README.md:20-20]()`, `[README.md:50-55]()`

### TTD
Time Travel Debugging. Observed behavior facts derived from execution history, such as register argument samples, memory write hotspots, and query suggestions when debugging under a TTD trace.
- **Referenced in**: `[README.md:40-40]()`, `[ROADMAP.md:80-83]()`

### Zydis & Zycore
`Zydis` is the vendored x86/x64 disassembler library used to decode instruction bytes into stable mnemonics and operands (`DisassembledInstruction`). `Zycore` is Zydis's foundational support library providing vector, string, status, and allocator primitives.
- **Referenced in**: `[README.md:15-21]()`, `[ROADMAP.md:17-17]()`

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Concept"]
    A["LLM Output Verification"] --> B["Detecting Pseudo-C Rule Violations"]
    end
    subgraph CodeEntitySpace ["Code Entity Space"]
    C["decomp::VerifyResponse"] --> D["decomp::VerifyReport"]
    E["decomp::BuildSuggestedFixes"] --> D
    F["decomp::VerifyResponse VerifyResponse"] --> C
    end
    A -.-> C
    Sources: [include/decomp/verifier.h:9-12]()
```

### OLLVM deobfuscation
Analysis capabilities targeting OLLVM-style control-flow flattening, bogus control-flow predicates, and scalar instruction substitution idioms. Controlled via `/deobf:on|off`.
- **Referenced in**: `[README.md:32-33]()`, `[ROADMAP.md:27-28, 88-93]()`

### chunked pass
A multi-pass analysis and prompting strategy used for large functions that exceed single-prompt token limits or instruction thresholds, breaking analysis into block chunks and merging results.
- **Referenced in**: `[README.md:83-83]()`, `[ROADMAP.md:29-29]()`

### verifier issues
Errors, warnings, or confidence penalties produced by `VerifyResponse` when generated pseudo-C violates recovered constraints (e.g., mismatching call arity, use-before-def, dead stores, broken return paths, or invalid branch targets).
- **Defined in**: `[include/decomp/verifier.h:9-9]()`
- **Referenced in**: `[README.md:45-45]()`, `[ROADMAP.md:84-86]()`

### /fix overrides
User correction command switches (`/fix:type`, `/fix:field`, `/fix:rename`, `/fix:noreturn`) that inject high-confidence constraints into the analysis pipeline to override heuristics or private PDB gaps.
- **Referenced in**: `[README.md:38-38]()`, `[ROADMAP.md:73-73]()`

### artifact cache
Local caching layer for analysis results, prompts, and callee summaries, enabling fast replay via `/view:last:*` and persistent cache lookups.
- **Referenced in**: `[README.md:83-83]()`, `[ROADMAP.md:77-79]()`

### decomp.llm.json
The external configuration file governing LLM client settings, including API endpoints, provider types, model names, request timeouts, chunking thresholds, and UI display themes.
- **Referenced in**: `[README.md:65-65]()`

### doctor mode
A diagnostic command mode invoked via `!decomp /doctor` or `!decomp /doctor:net` that inspects extension load status, configuration paths, provider parameters, DML support, and session attributes without executing target analysis or calling network endpoints.
- **Referenced in**: `[README.md:58-65]()`

Sources: `[include/decomp/pseudo_tokens.h:9-11]()`, `[include/decomp/verifier.h:9-12]()`, `[README.md:15-83]()`, `[ROADMAP.md:27-86]()`