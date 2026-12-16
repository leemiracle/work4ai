<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · extra page Control Flow Reconstruction (BJL, Loops, Case, Try) · fetched 2026-11-16 -->

# Control Flow Reconstruction (BJL, Loops, Case, Try)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Decompiler.pas](Decompiler.pas)

</details>



## Purpose and Scope
This section details the control flow reconstruction subsystem within the IDR (Interactive Delphi Reconstructor) decompiler engine. It covers the analysis of jump structures (`BJL` - Branch-Jump-Loop), loop detection, `case` statement reconstruction, and structured exception handling (`try/finally/except`) as implemented in `Decompiler.pas`.

---

## 1. BJL (Branch-Jump-Loop) Analysis Infrastructure

The decompiler transforms flat assembly instruction sequences into structured control flow blocks using an internal representation known as `BJL`. The core classes responsible for tracking loop boundaries, iteration variables, and control flow paths are defined in `Decompiler.pas`.

### Loop and Branch Metadata Classes
- `TForInfo`: Tracks `for` loop states, including whether a loop variable is present (`NoVar`), direction (`Down`), start/stop addresses, and variable/counter indices (`[Decompiler.pas:9-19]`).
- `TWhileInfo`: Tracks `while` loop conditions, specifically handling conditions like `while true` (`[Decompiler.pas:21-25]`).
- `TLoopInfo`: Encapsulates loop metadata (`Kind`: `'F'`, `'W'`, `'T'`, `'R'`), continue/break addresses, and inner loop constructs (`[Decompiler.pas:27-36]`).
- `TDecompileEnv`: Manages the environment context for decompilation, including lists of BJL sequences (`BJLseq`), BJL items (`BJLlist`), and recursive nesting parameters (`[Decompiler.pas:49-101]`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        LoopDetection["Loop Detection Logic"]
        BranchAnalysis["Branch Target Analysis"]
        SequenceBuilding["Control Flow Sequencing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TLoopInfo["Decompiler.pas:TLoopInfo"]
        TForInfo["Decompiler.pas:TForInfo"]
        TWhileInfo["Decompiler.pas:TWhileInfo"]
        TDecompileEnvBJL["Decompiler.pas:TDecompileEnv.BJLAnalyze"]
        GetBJLRange["Decompiler.pas:TDecompileEnv.GetBJLRange"]
        CreateSeq["Decompiler.pas:TDecompileEnv.CreateBJLSequence"]
    end

    LoopDetection --> TLoopInfo
    LoopDetection --> TForInfo
    LoopDetection --> TWhileInfo
    BranchAnalysis --> TDecompileEnvBJL
    BranchAnalysis --> GetBJLRange
    SequenceBuilding --> CreateSeq
```
*Figure 1: Mapping high-level control flow concepts to `Decompiler.pas` entities.*

Sources: `[Decompiler.pas:9-101]()`

---

## 2. Loop Detection and Reconstruction

Loop reconstruction relies on identifying backward jumps and matching them against structured loop signatures. `TDecompiler` provides methods to query loop characteristics and extract iteration parameters.

### Key Loop Reconstruction Methods
- `TDecompiler.GetLoopInfo(fromAdr:Integer):TLoopInfo`: Scans instructions starting at `fromAdr` to determine if they form a recognized loop structure (`[Decompiler.pas:136]`).
- `TDecompiler.GetCycleFrom`: Formats the initialization or starting expression of a detected loop (`[Decompiler.pas:130]`).
- `TDecompiler.GetCycleTo`: Formats the terminating condition or bound expression of a loop (`[Decompiler.pas:132]`).
- `TDecompiler.GetCycleIdx`: Extracts loop counter and limit index references using `TDisInfo` (`[Decompiler.pas:131]`).

Sources: `[Decompiler.pas:130-136]()`

---

## 3. Case / Switch Statement Reconstruction

Delphi compilers typically generate two types of `case` statement constructs: jump tables for dense ordinal ranges (enum/integer cases) and sequence-of-conditional jumps for sparse or non-ordinal cases. IDR handles these via dedicated enumeration and general case decompilation methods.

### Case Decompilation Methods
- `TDecompiler.DecompileCaseEnum(fromAdr:Integer; Q:Integer; loopInfo:TLoopInfo):Integer`: Reconstructs enumerated or indexed jump-table `case` blocks (`[Decompiler.pas:120]`).
- `TDecompiler.DecompileGeneralCase(fromAdr, markAdr:Integer; loopInfo:TLoopInfo; Q:Integer):Integer`: Reconstructs sparse or nested conditional `case` statements (`[Decompiler.pas:121]`).
- `TDecompiler.MarkCaseEnum(fromAdr:Integer)`: Pre-marks jump table targets for enumeration cases (`[Decompiler.pas:143]`).
- `TDecompiler.MarkGeneralCase(fromAdr:Integer)`: Pre-marks block targets for general conditional `case` statements (`[Decompiler.pas:144]`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DenseSwitch["Dense Enum Jump Table"]
        SparseSwitch["Sparse Conditional Case"]
        TryFinallyBlock["Try-Finally / Except Block"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MarkEnum["Decompiler.pas:TDecompiler.MarkCaseEnum"]
        DecEnum["Decompiler.pas:TDecompiler.DecompileCaseEnum"]
        MarkGen["Decompiler.pas:TDecompiler.MarkGeneralCase"]
        DecGen["Decompiler.pas:TDecompiler.DecompileGeneralCase"]
        DecTry["Decompiler.pas:TDecompiler.DecompileTry"]
    end

    DenseSwitch --> MarkEnum
    DenseSwitch --> DecEnum
    SparseSwitch --> MarkGen
    SparseSwitch --> DecGen
    TryFinallyBlock --> DecTry
```
*Figure 2: Mapping switch and exception constructs to `TDecompiler` methods.*

Sources: `[Decompiler.pas:120-121]`, `[Decompiler.pas:143-144]()`

---

## 4. Try / Finally / Except Exception Handling

Delphi's exception handling relies on compiler-generated try-frames registered in the procedure stack frame, pointing to cleanup and exception-handler addresses.

### Exception Handling Methods
- `TDecompiler.DecompileTry(fromAdr:Integer; flags:TDecomCset; loopInfo:TLoopInfo):Integer`: Analyzes try-frame registration blocks, parsing protected code ranges, `finally` cleanup blocks, and `except` filter/handler chains (`[Decompiler.pas:122]`).

Sources: `[Decompiler.pas:122]()`

---

