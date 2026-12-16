<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Register Allocation (LRA) and Reload · fetched 2026-11-17 -->

# Register Allocation (LRA) and Reload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/lra-assigns.cc](gcc/lra-assigns.cc)
- [gcc/lra-constraints.cc](gcc/lra-constraints.cc)
- [gcc/lra-int.h](gcc/lra-int.h)
- [gcc/lra.cc](gcc/lra.cc)
- [gcc/lra.h](gcc/lra.h)
- [gcc/testsuite/gcc.target/aarch64/pr127056.c](gcc/testsuite/gcc.target/aarch64/pr127056.c)
- [gcc/testsuite/gcc.target/aarch64/sve/pr105116-run.c](gcc/testsuite/gcc.target/aarch64/sve/pr105116-run.c)
- [gcc/testsuite/gcc.target/aarch64/sve/pr105116.c](gcc/testsuite/gcc.target/aarch64/sve/pr105116.c)
- [gcc/testsuite/gcc.target/i386/pr127244.c](gcc/testsuite/gcc.target/i386/pr127244.c)
- [gcc/testsuite/gcc.target/i386/pr127326.c](gcc/testsuite/gcc.target/i386/pr127326.c)
- [gcc/testsuite/gcc.target/m68k/pr120169.c](gcc/testsuite/gcc.target/m68k/pr120169.c)

</details>



The Local Register Allocator (LRA) is GCC's modern register allocator, serving as a complete replacement for the legacy reload pass `[gcc/lra.cc:22-26]`. LRA's primary architectural goals are to simplify the tasks required to satisfy machine description instruction and address constraints, minimize the number of target-dependent macros and hooks by relying directly on instruction constraint strings, and maintain an internal register transfer language (RTL) representation that remains fully synchronized with target transformations `[gcc/lra.cc:27-32]`.

---

## 1. LRA Architecture and Pass Flow

LRA operates through an iterative loop where instructions are repeatedly processed until all instruction and address constraints are satisfied, hard registers are assigned, and necessary spills or rematerializations are completed `[gcc/lra.cc:34-44]`. 

The driver function `lra()` coordinates the execution phases (`[gcc/lra.cc]`). Below is the architectural flow mapping LRA's conceptual sub-tasks to their corresponding codebase implementations:

```mermaid
graph TD
    Start["Start LRA"] --> RemoveScratches["Remove Scratches\n(gcc/lra.cc)"]
    RemoveScratches --> Constraints["Constraint Satisfaction Pass\n(gcc/lra-constraints.cc)"]
    Constraints -->|New Pseudos / Insns| Assigns["Hard Register Assignment\n(gcc/lra-assigns.cc)"]
    Assigns --> UpdateDisplacements["Update Virtual Register Displacements\n(gcc/lra.cc)"]
    UpdateDisplacements --> Inheritance["Inheritance & Live Range Splitting\n(gcc/lra-constraints.cc)"]
    Inheritance --> Remat["Rematerialization\n(gcc/lra-constraints.cc)"]
    Remat -->|Spilled Pseudos| SpillSub["Spilled Pseudo Substitution\n(gcc/lra-constraints.cc)"]
    SpillSub -->|No Substitutions| Finalize["Hard Reg Substitution &\nScratch Restoration (gcc/lra.cc)"]
    Inheritance -->|Undo Failed Splits| UndoTransform["Undo Inheritance/Splits\n(gcc/lra-constraints.cc)"]
    UndoTransform --> Coalesce["Memory-Memory Move Coalesce\n(gcc/lra-assigns.cc)"]
    Coalesce --> Constraints
    Finalize --> Finish["Finish LRA"]

    classDef default stroke:#000,fill:none;
```
*Sources: [gcc/lra.cc:45-80](), [gcc/lra-constraints.cc:22-105](), [gcc/lra-assigns.cc:22-66]()*

---

## 2. Core Data Structures and IR

To avoid the overhead of heavy infrastructure like Data Flow Analysis (DFA) frameworks during iterative constraint checking, LRA maintains a lightweight, highly optimized internal representation (IR) synchronized with the underlying RTL `[gcc/lra.cc:82-88]`.

### Register Information (`class lra_reg`)
Common and pseudo-specific information for every register (hard or pseudo) is tracked via `class lra_reg`, indexed by register number (`regno`) in the global array `lra_reg_info` `[gcc/lra-int.h:87-141]`:

```mermaid
classDiagram
    class lra_reg {
        +bitmap_head insn_bitmap
        +HARD_SET conflict_hard_regs
        +HARD_SET exclude_start_hard_regs
        +int preferred_hard_regno1
        +int preferred_hard_regno2
        +int nrefs
        +int freq
        +machine_mode biggest_mode
        +lra_live_range_t live_ranges
        +lra_copy_t copies
        +vec~dependent_filter~ dependent_filters
    }
    
    class lra_live_range {
        +int regno
        +int start
        +int finish
        +lra_live_range_t next
        +lra_live_range_t start_next
    }

    class lra_copy {
        +bool regno1_dest_p
        +int freq
        +int regno1, regno2
        +lra_copy_t regno1_next, regno2_next
    }

    lra_reg --> lra_live_range : "live_ranges"
    lra_reg --> lra_copy : "copies"
```
*Sources: [gcc/lra-int.h:57-138]*

- **`live_ranges`**: Defines the program point intervals where a pseudo is live, used for conflict detection `[gcc/lra-int.h:57-69]`.
- **`copies`**: Links pseudos connected by move instructions, facilitating thread assignment and move elimination `[gcc/lra-int.h:71-84]`.
- **`conflict_hard_regs`**: Bitmask of hard registers conflicting with the pseudo `[gcc/lra-int.h:94-95]`.

---

## 3. Constraint Satisfaction and Reload Generation

Implemented primarily in `[gcc/lra-constraints.cc]()`, the constraint pass is the largest and most complex component of LRA `[gcc/lra-constraints.cc:34]`. Its responsibilities include:

1. **Alternative Choosing**: Selecting the best instruction alternative based on target constraints and operand types `[gcc/lra-constraints.cc:28]`.
2. **Reload Generation**: Emitting *reload insns* (reloads) and creating *reload pseudos* when an operand fails to meet constraints (e.g., requiring a register when an operand is in memory or requires a specific register class) `[gcc/lra-constraints.cc:29-30]`.
3. **Equivalence Substitution**: Substituting pseudos with equivalent constant or stack values and removing initializing instructions when safe `[gcc/lra-constraints.cc:31-32]`.
4. **Early Clobbers**: Handling early-clobber operand constraints (`&`) to prevent output reload registers from overlapping with input operands `[gcc/lra-constraints.cc:40]`.

On the first iteration, every instruction is processed. On subsequent iterations, instructions are skipped if it can be verified that previous alternative choices remain valid `[gcc/lra-constraints.cc:50-54]`.

*Sources: [gcc/lra-constraints.cc:1-105]*

---

## 4. Hard Register Assignment and Spilling

Hard register assignment is handled in `[gcc/lra-assigns.cc]()`. The main objective is to assign a physical hard register to every reload pseudo, prioritizing pseudos with the fewest available hard registers first (`[gcc/lra-assigns.cc:22-29]`).

### Thread Formation and Allocation
Pseudos are grouped into *threads* using copy instructions (`lra_copy`) that connect reload and inheritance pseudos sharing the same set of available hard registers `[gcc/lra-assigns.cc:41-46]`. 

```mermaid
graph TD
    Init["init_regno_assign_info()\nInitialize reg assign structures"] --> CollectCopies["Collect lra_copy records\nfrom lra_reg_info"]
    CollectCopies --> FormThreads["process_copy_to_form_thread()\nMerge pseudo threads via copies"]
    FormThreads --> SortPseudos["Sort pseudos by fewest\navailable hard registers"]
    SortPseudos --> AssignHardRegs["find_hard_regno_for()\nAssign hard regs using cost models"]
    AssignHardRegs -->|Failure| SpillOther["spill_for()\nSpill non-reload pseudos to free hard regs"]
    SpillOther --> AssignHardRegs
```
*Sources: [gcc/lra-assigns.cc:28-46], [gcc/lra-assigns.cc:139-176]*

### Spilling Strategy
If `find_hard_regno_for()` cannot find an available hard register for a reload pseudo, `spill_for()` selects lower-priority non-reload pseudos to spill into memory, freeing their assigned hard registers `[gcc/lra-assigns.cc:30-36]`. If multiple hard registers have identical execution-frequency costs, LRA utilizes target-specific priorities via the `register_priority` target hook (e.g., favoring x86 registers without REX prefixes to generate shorter instruction encodings) `[gcc/lra-assigns.cc:51-58]`.

*Sources: [gcc/lra-assigns.cc:22-76]*

---

## 5. Inheritance and Live Range Splitting

Performed during the backward traversal of Extended Basic Blocks (EBBs) in `[gcc/lra-constraints.cc]()`, inheritance and live range splitting optimize register utilization across instruction boundaries `[gcc/lra-constraints.cc:55-57]`.

### Inheritance Transformation
Inheritance reuses values already residing in hard registers to eliminate redundant reloads:
```text
reload_p1 <- p           reload_p1 <- p
...               =>     new_p <- reload_p1
...                      ...
reload_p2 <- p           reload_p2 <- new_p
```
Where `p` is a spilled pseudo, `reload_p1` is the original pseudo, and `new_p` is the newly created inheritance pseudo `[gcc/lra-constraints.cc:58-70]`. If the subsequent assignment pass fails to assign a hard register to `new_p`, LRA invokes an undo pass to revert the code to its original state `[gcc/lra-constraints.cc:76-79]`.

### Live Range Splitting
Splitting breaks up long live ranges in EBBs with high register pressure by inserting save (`s <- r`) and restore (`r <- s`) instructions around call sites or high-pressure regions `[gcc/lra-constraints.cc:84-100]`.

*Sources: [gcc/lra-constraints.cc:55-105]*

---

