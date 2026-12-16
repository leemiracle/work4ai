<!-- source: DeepWiki mcp.deepwiki.com · repo boricj/ghidra-delinker-extension · extra page Bundle Relocation Emitter · fetched 2026-11-16 -->

# Bundle Relocation Emitter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java](src/main/java/ghidra/app/analyzers/relocations/X86CodeRelocationSynthesizer.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java](src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java)
- [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java](src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java)

</details>



## Purpose and Scope

RISC instruction sets typically cannot embed a full pointer-sized integer constant within a single instruction. When a compiler avoids constant pools, pointers are loaded piecewise across multiple instructions, requiring coordinated relocations to fix up immediates. While Ghidra resolves these references via symbolic execution, the original relocation sites must be reconstructed for delinking. 

The `BundleRelocationEmitter` abstract class streamlines the processing of multi-instruction relocations by constructing register dependency graphs, maintaining basic-block state, and evaluating root instructions against known relocation targets [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:44-58]().

---

## Architecture of `BundleRelocationEmitter`

`BundleRelocationEmitter` implements the `FunctionInstructionSink` interface to process instructions within a function in ascending address order [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58](), [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:24-29]().

### The `Node` Data Structure

To track register lineage across instruction streams, `BundleRelocationEmitter` defines an inner `Node` class that represents a node in a register dependency graph [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:59-68](). Each `Node` encapsulates:
- An instruction (`Instruction instruction`) [src/main/java/ghidra/app/analyzon/relocations/emitters/BundleRelocationEmitter.java:60]().
- An output register (`Register output`) [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:61]().
- A list of child dependency nodes (`List<Node> children`) [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:62]().

It also provides a helper `dumpGraph(int indentLevel)` method for debugging and reporting dependency structures [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:82-100]().

```mermaid
graph TD
    classDef default font-family:monospace;
    
    NodeClass["Node (BundleRelocationEmitter.java:59)"] --> InstField["instruction: Instruction"]
    NodeClass --> RegField["output: Register"]
    NodeClass --> ChildrenField["children: List<Node>"]
    NodeClass --> DumpMethod["dumpGraph(int indentLevel)"]

    Sources: src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:59-101
```
Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:59-101]()

---

## Processing Flow and Basic-Block State

The emitter maintains basic-block boundaries using Ghidra's `BasicBlockModel` (`codeBlockModel`) and tracks register definition states per code block via `codeBlockRegisterNodes` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:111-113]().

When `process(Instruction instruction)` is invoked:
1. The register nodes for the instruction are fetched using `getRegisterNodesForInstruction(instruction)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:151]().
2. The emitter inspects all outgoing references from the instruction address via `program.getReferenceManager().getReferencesFrom(fromAddress)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:156]().
3. It filters interesting references using `isReferenceInteresting(reference, analyzer)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:157](), [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:31-40]().
4. For each valid relocation target, input and output operands are mapped to child dependency nodes [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:165-178]().
5. A root `Node` is instantiated and evaluated via `evaluateRoot(reference, target, node)` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:180-181]().
6. Results are recorded using `EvaluationReporter` [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:182-184](), and register states are updated [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:189]().

```mermaid
graph TD
    classDef default font-family:monospace;

    Process["BundleRelocationEmitter.process(Instruction)"] --> GetNodes["getRegisterNodesForInstruction"]
    Process --> CheckRefs["ReferenceManager.getReferencesFrom"]
    CheckRefs --> Filter["isReferenceInteresting"]
    Filter --> BuildDeps["Build Register Dependency Node Tree"]
    BuildDeps --> EvalRoot["evaluateRoot(Reference, RelocationTarget, Node)"]
    EvalRoot --> Report["EvaluationReporter.add"]
    EvalRoot --> UpdateState["updateRegisterNodes"]

    Sources: src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:149-192
```
Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:149-192]()

---

## Natural Language to Code Entity Mapping

The following diagram bridges the conceptual model of multi-instruction bundle relocation processing to concrete classes and methods in the codebase.

```mermaid
graph TB
    classDef default font-family:monospace;

    sub0["Conceptual: Sink Processing"] -->|implements| sub1["FunctionInstructionSink.process"]
    sub2["Conceptual: Bundle Relocation Emitter"] -->|extends| sub3["BundleRelocationEmitter"]
    sub4["Conceptual: Dependency Graph Node"] -->|defined as| sub5["BundleRelocationEmitter$Node"]
    sub6["Conceptual: Target Resolution"] -->|invokes| sub7["RelocationTarget.get"]
    sub8["Conceptual: MIPS HI16/LO16 Handling"] -->|extends| sub9["MIPS_HI16LO16_BundleRelocationEmitter"]

    Sources: src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58-68, src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:27-29, src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156
```
Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:58-68](), [src/main/java/ghidra/app/analyzers/relocations/emitters/FunctionInstructionSink.java:27-29](), [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156]()

---

## Subclass Implementation: MIPS HI16/LO16 Emitter

Architecture-specific extensions inherit from `BundleRelocationEmitter` to handle instruction pairs such as MIPS `lui` (load upper immediate) combined with `addiu`, `addu`, or load/store instructions using offset fields [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156-165](). 

`MIPS_HI16LO16_BundleRelocationEmitter` overrides `evaluateRoot` to inspect the instruction graph, verify register dependencies across the high and low parts, compute the appropriate addend, and emit high-pair relocations into the program's `RelocationTable`.

Sources: [src/main/java/ghidra/app/analyzers/relocations/emitters/BundleRelocationEmitter.java:44-193](), [src/main/java/ghidra/app/analyzers/relocations/MipsCodeRelocationSynthesizer.java:156-165]()

---

