<!-- source: DeepWiki mcp.deepwiki.com · repo boricj/ghidra-delinker-extension · page 3 Relocation Synthesis · fetched 2026-11-16 -->

# Relocation Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java](src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java)
- [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/DataRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java)

</details>



## Purpose and Scope

Relocation synthesis is the core analytical phase responsible for inspecting a compiled, stripped Ghidra `Program` and inferring the relocation entries required to delink it back into a relocatable object file. This phase bridges absolute memory addresses, raw operand values, and program references back to symbolic relocation records stored in the program's relocation table. 

As a parent page, this section provides a high-level overview of the analyzer coordination, architecture-specific instruction emitters, and data relocation synthesizers. For deep technical specifications, refer to the linked child sections.

### Relocation Synthesis Pipeline Architecture

```mermaid
graph TD
    A["RelocationTableSynthesizerAnalyzer"] -->|Discovers| B["CodeRelocationSynthesizer"]
    A -->|Discovers| C["DataRelocationSynthesizer"]
    B -->|Adapts Sinks| D["FunctionInstructionSinkCodeRelocationSynthesizer"]
    C -->|Creates Data Relocs| E["AbsoluteDataRelocationSynthesizer"]
```

Sources: `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-149`, `src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-60`

---

## 3.1 RelocationTableSynthesizerAnalyzer

The `RelocationTableSynthesizerAnalyzer` is a Ghidra byte analyzer that orchestrates the overall relocation synthesis lifecycle [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:53-156]. It manages user-configurable analysis options such as relocatable address ranges, thunk redirection policies, and evaluation reporting behavior [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:106-123]. 

During execution, the analyzer discovers available code and data synthesizers dynamically using Ghidra's extension point mechanism (`ClassSearcher`), filtering them based on processor compatibility (`canAnalyze`) [src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-149]. It then traverses functions and data pointers within the program memory to emit synthesized relocations.

For details, see [RelocationTableSynthesizerAnalyzer](#3.1).

Sources: `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:53-184`

---

## 3.2 Instruction Relocation Emitters

Code relocation analysis relies on template patterns and instruction sinks to evaluate instructions within functions. The `FunctionInstructionSinkCodeRelocationSynthesizer` acts as an adapter that bridges individual `FunctionInstructionSink` implementations to code relocation processing [src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-92].

### Instruction Processing Sink Integration

```mermaid
graph TD
    I["Instruction"] -->|Iterated via Listing| F["FunctionInstructionSinkCodeRelocationSynthesizer"]
    F -->|Matches References| S["FunctionInstructionSink"]
    S -->|Logs Evaluation| E["EvaluationReporter"]
```

Sources: `src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-92`, `src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java:28-33`

Instruction relocation emitters handle absolute, symbol-relative, and PC-relative relocations using operand matchers and multi-instruction dependency graphs (bundle relocation emitters).

For details, see [Instruction Relocation Emitters](#3.2).

Sources: `src/main/java/ghidra/app/analyzers/relocations/synthesizers/FunctionInstructionSinkCodeRelocationSynthesizer.java:38-92`, `src/main/java/ghidra/app/analyzers/relocations/synthesizers/CodeRelocationSynthesizer.java:28-33`

---

## 3.3 Architecture Synthesizers

Different CPU architectures require specialized relocation rules due to varying instruction encoding schemes, addressing modes, and register conventions. Architecture-specific synthesizers handle complex patterns such as MIPS split-immediates (`HI16`/`LO16`), absolute jumps (`MIPS26`), global pointer relative addressing (`GPREL16`), branch delay slots, and x86-specific relative/absolute addressing variants.

For details, see [Architecture Synthesizers](#3.3).

Sources: `src/main/java/ghidra/app/analyzers/RelocationTableSynthesizerAnalyzer.java:137-149`

---

## 3.4 Data Relocation Synthesis & Utilities

Data pointers and initialized constants are processed independently from code instructions. The `AbsoluteDataRelocationSynthesizer` evaluates initialized memory data pointers, resolving target addresses and emitting absolute data relocations [src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-60]. 

This subsystem also provides utility classes such as `RelocationTarget` for mapping pointer destinations, `EvaluationReporter` for debugging failed synthesis passes, and various relocation predicates.

For details, see [Data Relocation Synthesis & Utilities](#3.4).

Sources: `src/main/java/ghidra/app/analyzers/relocations/AbsoluteDataRelocationSynthesizer.java:27-60`

---

