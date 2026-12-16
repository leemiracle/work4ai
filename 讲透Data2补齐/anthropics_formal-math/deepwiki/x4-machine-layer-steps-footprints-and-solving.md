<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · extra page Machine Layer: Steps, Footprints and Solving · fetched 2026-11-22 -->

# Machine Layer: Steps, Footprints and Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean](3sum-apsp/ThreeSumApsp/Machine/Footprint.lean)
- [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean](3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean)
- [3sum-apsp/ThreeSumApsp/Machine/Realized.lean](3sum-apsp/ThreeSumApsp/Machine/Realized.lean)
- [3sum-apsp/ThreeSumApsp/Machine/Solving.lean](3sum-apsp/ThreeSumApsp/Machine/Solving.lean)
- [3sum-apsp/ThreeSumApsp/Machine/Steps.lean](3sum-apsp/ThreeSumApsp/Machine/Steps.lean)

</details>



This page details the `ThreeSumApsp.Machine` module, which provides the foundational definitions and theorems for connecting compiled programs written in the `Lang` structured language to the `EndStatement` word RAM model. It covers how program execution is modeled in terms of steps and memory footprints, and how time bounds are established, including the crucial `PolylogIsLittleO` theorem that relates polylogarithmic factors to `n^{a+o(1)}` bounds.

## Word RAM: Steps and Configurations

The `ThreeSumApsp.Machine.Steps` module defines the core concepts of the word RAM model used in the `3sum-apsp` project. This includes the representation of words, machine configurations, and the execution of single steps and sequences of steps.

### Words and `InRange`

The word RAM operates on `BitVec W` values, where `W` is the word size. Integers are converted to `BitVec`s using `wd W v` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:56](). A key property is `InRange W v` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:53](), which asserts that an integer `v` can be represented as a signed `W`-bit word without overflow. If `v` is `InRange`, then converting it to a `BitVec` and back to an integer yields the original `v` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:59-63]().

```lean
/-- The integer v is the signed value of a W-bit word. -/
def InRange (W : ℕ) (v : ℤ) : Prop := -(2 : ℤ) ^ W ≤ 2 * v ∧ 2 * v < (2 : ℤ) ^ W

/-- The word of an integer. -/
abbrev wd (W : ℕ) (v : ℤ) : BitVec W := BitVec.ofInt W v

/-- The word of a number in the range of words, read as a signed number, is that number. -/
theorem toInt_wd {v : ℤ} (h : InRange W v) : (wd W v).toInt = v := by
  -- ...
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:53-63]()

### Configurations and Single Steps

A machine's state is captured by a `Cfg W` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:94-97](), which consists of a program counter (`pc`) and a memory map (`mem`). The `step` function [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:99-113]() defines how a single instruction modifies the configuration or produces a verdict (accept/reject).

```lean
/-- A configuration of the machine: the position of the next instruction and the memory. -/
structure Cfg (W : ℕ) where
  pc : ℕ
  mem : ℤ → BitVec W

/-- One step: the next configuration, or the verdict. -/
def step (P : List Instr) (c : Cfg W) : Cfg W ⊕ Bool :=
  -- ...
```

The `step` function handles various `Instr` types defined in `EndStatement`, such as arithmetic operations (`add`, `sub`, `mul`), memory access (`load`, `store`), control flow (`bltz`), and termination (`accept`, `reject`).

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:94-113]()

### Runs and `exec`

The `Steps P n c c'` predicate [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:117-120]() indicates that `n` steps of program `P` lead from configuration `c` to `c'`, without reaching a verdict. This is a recursive definition, building on `step`. The `exec` function from `EndStatement` is used to model the overall execution of a program for a given number of steps, returning an optional verdict and final memory state. Theorems like `exec_succ_of_verdict` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:153-155]() and `exec_succ_of_step` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:158-160]() connect `exec` to the `step` function, showing how `exec` progresses one step at a time.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:117-120]()
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:153-160]()

## Memory Footprints

The `ThreeSumApsp.Machine.Footprint` module analyzes the memory access patterns of word RAM programs. It establishes bounds on the number of cells read and written during execution.

### Single Step Footprint

A single `step` writes at most one cell [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:31-37]() and reads at most two cells [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:50-53](). The `reads` function [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:38-48]() precisely defines which memory cells an instruction might access. The `step_congr` theorem [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:56-71]() is crucial for reasoning about memory independence: if two configurations agree on the cells read by an instruction, their next states will also agree on those cells.

```lean
/-- The cells that an instruction reads. -/
def reads (m : ℤ → BitVec W) : Instr → Finset ℤ
  | .one _ => ∅
  | .add _ j k => {j, k}
  | .sub _ j k => {j, k}
  | .mul _ j k => {j, k}
  | .load _ j => {j, (m j).toInt}
  | .store i j => {i, j}
  | .bltz i _ => {i}
  | .accept => ∅
  | .reject => ∅

/-- An instruction reads at most two cells. -/
theorem card_reads_le (m : ℤ → BitVec W) (ins : Instr) : (reads m ins).card ≤ 2 := by
  -- ...
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:31-71]()

### Run Footprint

For a run of `t` steps:
* It changes at most `t` cells [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:76-93]() (`changed_cells`).
* It depends on at most `2t` cells [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:96-121]() (`exec_congr`). This means that if two initial memories agree on these `2t` cells, the execution will yield the same verdict and the modified memory will agree on the cells that were common to both initial memories.
* Two runs from the same configuration produce the same result (`exec_unique`) [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:123-128]().

These theorems are fundamental for establishing memory bounds and for proving correctness properties of programs, especially when considering memory isolation or data dependencies.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:76-128]()

## Solving and Time Bounds

The `ThreeSumApsp.Machine.Solving` module defines what it means for a program to "solve" a problem within certain time bounds, and provides monotonicity properties for these definitions.

### Problem Definition and `Bounded` Instances

The `EndStatement.Problem` type is extended to `ofEnd Q` [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:61-66]() which encapsulates instances with their size `n` and a bound `U` on the absolute values of their numbers. This `Bounded` structure [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:42-50]() is crucial because the word RAM model's behavior depends on the word size `W`, which in turn depends on `U`.

```lean
/-- A problem of the end statement as a `Problem`, read as `EndStatement.Problem.SolvedBy` reads it:
the size is the one parameter of the word size, it stands in cell 0 in front of the input, the
verdict has to be `accept` exactly if the answer is yes, and the output has to be right. -/
abbrev ofEnd (Q : EndStatement.Problem) : Problem where
  Inst := Bounded Q
  params x := [x.n]
  input x := (x.n : ℤ) :: Q.input x.x
  IsAnswer x verdict out := (verdict = true ↔ Q.yes x.x) ∧ Q.output x.x out
```

The `solvesWithin_iff` theorem [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:76-84]() connects the `EndStatement.Problem.SolvedBy` definition to the more general `Solves` predicate, which is used throughout the `ThreeSumApsp` library.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:42-66]()
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:76-84]()

### Monotonicity of Solving

The `Solves.mono` theorem [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:98-104]() states that if a program solves a problem with a certain slope `b`, domain `dom`, and time bound `T`, it will also solve it with a larger slope `b'`, a smaller domain `dom'`, and a larger time bound `T'`. Similar monotonicity holds for data structures (`IsDataStructure.mono`) [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:108-123](). These properties are essential for simplifying proofs and for showing that a program's performance holds under less strict conditions.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:98-123]()

### Bounds up to a Constant

The `exists_solves_of_dominated` theorem [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:129-136]() allows for changing the time bound function `f` to `f'` if `f` is asymptotically dominated by `f'` (i.e., `f = O(f')`). This is a standard technique in complexity theory to abstract away constant factors.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:129-136]()

## Realized Running Times

The `ThreeSumApsp.Machine.Realized` module defines what it means for a running time to be "realized" on the word RAM.

### `RealizedWithin` and `Realized`

`RealizedWithin` [3sum-apsp/ThreeSumApsp/Machine/Realized.lean:30-34]() asserts that for every exponent `κ`, there exists a program `P`, a slope `b`, and a constant `c` such that the problem `prob` is solved within `c * T x + c` steps for instances `x` where the numbers are bounded by `size x ^ κ`. This definition directly links the abstract time bound `T` to concrete word RAM steps.

`Realized` [3sum-apsp/ThreeSumApsp/Machine/Realized.lean:39-43]() is a specialized version of `RealizedWithin` for problems of the `EndStatement.Problem` type, where the bound `U` is `n^κ`.

```lean
/-- For every exponent `κ` some program solves the problem `prob` on all instances in `dom` of size
`n ≥ 1` whose numbers are bounded by `U = n^κ`, within `c T + c` steps for some constant `c ≥ 0`.

On the machine every number occupies one cell, and the slope of the word size is chosen after the
exponent `κ`.  The running-time claims allow for numbers that take several words; their bounds are
correspondingly larger, and hold all the more when a number fits into one word. -/
def RealizedWithin (prob : Problem) (size bound : prob.Inst → ℕ) (dom : prob.Inst → Prop)
    (T : prob.Inst → ℝ) : Prop :=
  ∀ κ : ℕ, ∃ (P : List Instr) (b : ℕ) (c : ℝ), 0 ≤ c ∧
    Solves prob P b (fun x => dom x ∧ 1 ≤ size x ∧ bound x = size x ^ κ) (fun x => c * T x + c)

/-- `RealizedWithin` for a problem of the form of `EndStatement.lean`, on the instances of all
sizes, 0 included: for every exponent `κ` some program solves all instances whose numbers are
bounded by `U = n^κ`, within `c max(T, 0) + c` steps. (A running time `T n U` says nothing at
`n = 0`.) -/
def Realized (Q : EndStatement.Problem) (T : ℕ → ℝ → ℝ) : Prop :=
  ∀ κ : ℕ, ∃ (P : List Instr) (b : ℕ) (c : ℝ), 0 ≤ c ∧
    Solves (ofEnd Q) P b (fun x => x.U = x.n ^ κ) (fun x => c * max (T x.n x.U) 0 + c)
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Realized.lean:30-43]()

## Polylogarithmic Factors and Little-O Notation

The `ThreeSumApsp.Machine.PolylogIsLittleO` module provides the crucial connection between polylogarithmic time bounds and the `n^{a+o(1)}` notation used in the paper.

### `SolvedInPolylogTime.solvedInLittleOTime`

This theorem [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean:24-57]() states that a problem `Q` solved in `O(n^a (log n)^{O(1)})` time (`SolvedInPolylogTime`) is also solved in `n^{a+o(1)}` time (`SolvedInLittleOTime`). The `logExponent` function [3sum-apsp/ThreeSumApsp/Util/Asymptotics/LogExponent.lean]() is used to define the `o(1)` term, which captures the polylogarithmic factors. This theorem is vital for matching the formalization's complexity bounds to the paper's asymptotic notation.

```lean
/-- A bound `O(n^a (log n)^{O(1)})` is a bound `n^{a+o(1)}`. -/
theorem SolvedInPolylogTime.solvedInLittleOTime {Q : EndStatement.Problem} {a : ℝ}
    (h : SolvedInPolylogTime Q a) : SolvedInLittleOTime Q a := by
  intro κ
  obtain ⟨e, P, b, C, hs⟩ := h κ
  refine ⟨P, b, 2 * max C 0, logExponent e, tendsto_logExponent e, ?_⟩
  -- ...
```

This theorem essentially shows that for any `e`, `n^a (log n)^e` is bounded by `n^(a + ε)` for any `ε > 0` when `n` is sufficiently large.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean:24-57]()

## System Architecture Diagram

The following diagram illustrates the relationship between the `Lang` structured language, its compiler, and the `ThreeSumApsp.Machine` components, ultimately connecting to the `EndStatement` word RAM model and the asymptotic time bounds.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Lang["Lang Structured Language (High-level algorithms)"]
        NL_Compiler["Compiler (Lowers Lang to Word RAM instructions)"]
        NL_WordRAM["Word RAM Model (EndStatement.lean)"]
        NL_TimeBounds["Asymptotic Time Bounds (e.g., n^(a+o(1)))"]
    end

    subgraph "Code Entity Space"
        subgraph "ThreeSumApsp.Lang"
            Lang_Syntax["Lang.Syntax (Expressions, Statements)"]
            Lang_Compiler["Lang.Compiler (WholeProgram, Simulation)"]
        end

        subgraph "ThreeSumApsp.Machine"
            Machine_Steps["Machine.Steps (Cfg, step, Steps, exec)"]
            Machine_Footprint["Machine.Footprint (reads, changed_cells, exec_congr)"]
            Machine_Solving["Machine.Solving (Problem, Bounded, Solves, SolvesWithin)"]
            Machine_Realized["Machine.Realized (RealizedWithin, Realized)"]
            Machine_Polylog["Machine.PolylogIsLittleO (SolvedInPolylogTime.solvedInLittleOTime)"]
        end

        EndStatement_Instr["EndStatement.Instr (Word RAM instructions)"]
        EndStatement_Exec["EndStatement.exec (Word RAM execution)"]
        EndStatement_Problem["EndStatement.Problem (Problem definitions)"]
        EndStatement_SolvedBy["EndStatement.SolvedBy (Problem solved by program)"]
    end

    NL_Lang --> Lang_Syntax
    Lang_Syntax --> Lang_Compiler
    Lang_Compiler -- "Generates" --> EndStatement_Instr
    EndStatement_Instr --> Machine_Steps
    Machine_Steps --> Machine_Footprint
    Machine_Steps --> Machine_Solving
    Machine_Solving -- "Uses" --> EndStatement_Problem
    Machine_Solving -- "Connects to" --> EndStatement_SolvedBy
    Machine_Realized -- "Relies on" --> Machine_Solving
    Machine_Realized -- "Connects to" --> EndStatement_SolvedBy
    Machine_Polylog -- "Transforms" --> NL_TimeBounds
    Machine_Polylog -- "Relies on" --> Machine_Solving
    Machine_Steps -- "Implements" --> EndStatement_Exec
    NL_Compiler --> Lang_Compiler
    NL_WordRAM --> EndStatement_Instr
    NL_WordRAM --> EndStatement_Exec
    NL_WordRAM --> EndStatement_Problem
    NL_TimeBounds --> Machine_Polylog
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Realized.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean]()
* [PaperStatements.lean]() (indirectly via `public import PaperStatements` in `Solving.lean`)
* [EndStatement.lean]() (indirectly via `public import EndStatement` in `Steps.lean`)

## Data Flow and Key Functions

The following diagram illustrates the data flow and interactions between the key functions and modules discussed on this page.

```mermaid
graph TD
    subgraph "Input & Problem Definition"
        A[("EndStatement.Problem")] --> B[("Machine.Solving.Bounded")]
        B --> C[("Machine.Solving.ofEnd")]
    end

    subgraph "Program Execution Model"
        D[("EndStatement.Instr (List)")] --> E[("Machine.Steps.Cfg")]
        E --> F[("Machine.Steps.step")]
        F --> G[("Machine.Steps.Steps")]
        F --> H[("EndStatement.exec")]
    end

    subgraph "Memory Analysis"
        F --> I[("Machine.Footprint.reads")]
        I --> J[("Machine.Footprint.card_reads_le")]
        F --> K[("Machine.Footprint.step_mem")]
        G --> L[("Machine.Footprint.changed_cells")]
        H --> M[("Machine.Footprint.exec_congr")]
        H --> N[("Machine.Footprint.exec_unique")]
    end

    subgraph "Solving & Time Bounds"
        C --> O[("Machine.Solving.Solves")]
        O --> P[("Machine.Solving.Solves.mono")]
        O --> Q[("Machine.Solving.exists_solves_of_dominated")]
        C --> R[("EndStatement.SolvedBy")]
        R --> S[("Machine.Solving.solvesWithin_iff")]
        S --> O
        O --> T[("Machine.Realized.RealizedWithin")]
        T --> U[("Machine.Realized.Realized")]
        U --> V[("Machine.PolylogIsLittleO.SolvedInPolylogTime.solvedInLittleOTime")]
    end

    subgraph "Word Representation"
        W[("Integer (ℤ)")] --> X[("Machine.Steps.wd")]
        X --> Y[("BitVec W")]
        W --> Z[("Machine.Steps.InRange")]
        Z --> X
    end

    D -- "Program P" --> F
    D -- "Program P" --> G
    D -- "Program P" --> H
    E -- "Initial Cfg" --> F
    E -- "Initial Cfg" --> G
    E -- "Initial Cfg" --> H
    Y -- "Memory values" --> E
    Y -- "Memory values" --> I
    Y -- "Memory values" --> K
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Realized.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean]()
* [EndStatement.lean]()

---

