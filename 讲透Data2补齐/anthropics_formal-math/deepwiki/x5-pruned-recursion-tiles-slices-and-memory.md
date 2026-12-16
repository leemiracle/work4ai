<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · extra page Pruned Recursion: Tiles, Slices and Memory · fetched 2026-11-22 -->

# Pruned Recursion: Tiles, Slices and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean)

</details>



This page details the implementation of the pruned recursive solver, focusing on how it processes "tiles" and "slices" of data, and its memory management discipline within the `3sum-apsp` project. The pruned recursion is a core component of the Section 2 Theorem 5 program family, specifically located in `ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/`. It describes how the algorithm handles the encoding of instances into band arrays and the subsequent recursive computations.

## Overview of Pruned Recursion

The pruned recursion algorithm, as described in Section 2.4.4 of the associated paper, operates on "tiles" of data. A tile `T` is processed if its associated set `W_T` is non-empty. The overall process involves iterating through all tiles, and for each tile with wanted positions, calling the `pruned` recursion on the encodings of row and column bands. The results are then stored in specific memory cells.

The implementation is structured around several key concepts:
*   **Tiles**: Represented by `AllTiles.lean`, this module orchestrates the processing of all tiles. It defines the `runTiles` procedure, which iterates over row and column bands, calling the `pruned` recursion for relevant tiles.
*   **Slices**: Handled in `Slices.lean` and `SliceFacts.lean`, slices are segments of the input code list. The `segBounds` procedure divides an increasing list of codes into ten slices based on their first digit.
*   **Memory Discipline**: `Memory.lean` formally specifies the memory invariants and conditions that must hold before and after each round of the `pruned` recursion. This ensures correct memory usage and data integrity.
*   **Recursion**: `Recursion.lean` implements the `pruned` recursive function itself, detailing its base case (n=0) and the recursive steps involving slicing, merging, and restricting.
*   **Restriction (`pick`)**: `Restrict.lean` implements the `pick` operation, which restricts an array of values to a subset of codes. This is used in step (4) of the `pruned` recursion.
*   **Union (`mergeUnion`)**: `Union.lean` implements the `mergeUnion` operation, which merges two sorted lists of codes. This is used to combine slices in step (2) of the `pruned` recursion.
*   **Contract**: `Contract.lean` provides the top-level specification and proof that the `pruned` recursion, along with its helper procedures, adheres to its defined contract regarding correctness and step counts.

### Data Flow and Key Procedures

The overall flow begins with `runTiles` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:153-156](), which iterates through all possible tiles. For each tile, it determines if there are "wanted positions" by checking `START[t] < START[t+1]` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:139-140](). If so, it invokes the `pPruned` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:141]() (the pruned recursion).

The `pruned` recursion itself (`prunedBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:124-129]()) has two main cases:
1.  **Base Case (n=0)**: If `n = 0`, it computes the product of two numbers looked up from the encodings and fills the output array [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:125-126]().
2.  **Recursive Case (n > 0)**:
    *   It first calls `pSegBounds` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:112]() to divide the input codes into ten slices.
    *   It then iterates ten times (for `LAM` from 0 to 9) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:128](), representing the ten terms of Schönhage's identity. In each iteration (`prunedRound` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:102-106]()):
        *   It determines the position and length of the current slice (`prunedSlice` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:90-93]()).
        *   It calls `pUnion` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:104]() to merge the current slice with the slice at `z₀` to form the `childList`.
        *   If the `childList` is not empty, it makes a recursive call to `pPruned` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:96]() for the child.
        *   Finally, it calls `pPick` twice [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:98-99]() to restrict the results and update the output array, once for writing and once for adding.

```mermaid
graph TD
    subgraph "Pruned Recursion (pPruned)"
        A[prunedBody(n, ea, eb, l, len, out, sp, p10)] --> B{n = 0?}
        B -- Yes --> C[Compute product: M(PA) * M(PB)]
        C --> D[Call pFill(OUT, LEN, PW)]
        B -- No --> E[prunedSetup]
        E --> F[Loop LAM from 0 to 9]
        F --> G[prunedRound]
        G --> H[prunedSlice]
        G --> I[Call pUnion(COD + POS, NPOS, COD + Z0, NZ0, CH) -> NCH]
        I --> J{NCH > 0?}
        J -- Yes --> K[prunedChild]
        K --> L[Call pPruned(NN-1, PA + LAM*PW, PB + LAM*PW, CH, NCH, VAL, NXT, P10)]
        K --> M[Call pPick(COD + POS, NPOS, CH, NCH, VAL, OUT + POS, 0)]
        K --> N[Call pPick(COD + Z0, NZ0, CH, NCH, VAL, OUT + Z0, 1)]
        D --> O[Return]
        N --> O
    end

    subgraph "Helper Procedures"
        pFill["pFill (from LibraryContracts)"]
        pSegBounds["pSegBounds (from Slices)"]
        pUnion["pUnion (from Union)"]
        pPick["pPick (from Restrict)"]
    end

    E --> pSegBounds
    I --> pUnion
    L --> A
    M --> pPick
    N --> pPick
```
**Diagram: Pruned Recursion Control Flow**

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:139-141]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:90-129]()

## Tiles: Orchestrating the Solver

The `AllTiles.lean` module defines the top-level procedures for iterating through all tiles and invoking the pruned recursion.

### `TilesArgs` and `TilesPre`

The `TilesArgs` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:48-51]() encapsulates all necessary arguments for the `runTiles` procedure, including:
*   `nB`, `L`: Number of bands and levels.
*   `enca`, `encb`: Base addresses for row and column band encodings.
*   `start`, `sc`, `sv`, `sp`: Memory addresses for `START` array, sorted codes, values, and stack pointer.
*   `w`: Total number of wanted positions.
*   `EA`, `EB`: Functions mapping band indices to encoding lists.
*   `s`: Function mapping tile index to `START` value.
*   `codes`: Function mapping tile index to list of codes for that tile.
*   `A`, `B`: Bounds for numbers in encodings.

The `TilesPre` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:54-81]() defines the preconditions that must hold before `runTiles` is called. These include:
*   Memory segment validity for `p10`, `EA`, `EB`, `start`, `codes`.
*   Length constraints for `EA`, `EB`, `codes`.
*   Monotonicity and bounds for `start` values.
*   Sorted and small values for `codes`.
*   Bounds for `A` and `B`.
*   Memory room and word size limits.

### `runTiles` Program Structure

The `runTiles` program is composed of nested loops:
*   `runTiles_entry`: The main entry point, which calls `runTilesBody`.
*   `runTilesBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:153-156](): Initializes `CB` (current row band) to 0 and loops while `CB < NB`, calling `runBand`.
*   `runBand` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:149-152](): Initializes `CC` (current column band) to 0 and `PEB` (pointer to column encoding) to `ENCB`, then loops while `CC < NB`, calling `runTilesInner`. It then increments `CB` and updates `PEA` (pointer to row encoding).
*   `runTilesInner` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:145-146](): Loops while `CC < NB`, calling `runTile`.
*   `runTile` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:137-143](): This is the core tile processing logic. It reads `START[t]` and `START[t+1]`. If `START[t] < START[t+1]` (meaning there are wanted positions for this tile), it calls `pPruned` with the relevant arguments. It then increments `CC`, `PEB`, and `PST`.

```mermaid
graph TD
    A[runTiles_entry] --> B[runTilesBody]
    B --> C{CB < NB?}
    C -- Yes --> D[runBand]
    D --> E[Set CC = 0, PEB = ENCB]
    E --> F{CC < NB?}
    F -- Yes --> G[runTile]
    G --> H[Set S0 = M(PST), S1 = M(PST + 1)]
    H --> I{S0 < S1?}
    I -- Yes --> J[Call pPruned(LL, PEA, PEB, SC + S0, S1 - S0, SV + S0, SP, P10)]
    I -- No --> K[Skip]
    J --> L[Set CC = CC + 1, PEB = PEB + TT, PST = PST + 1]
    K --> L
    L --> F
    F -- No --> M[Set CB = CB + 1, PEA = PEA + TT]
    M --> C
    C -- No --> N[End]
```
**Diagram: `runTiles` Program Flow**

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:48-81]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:137-156]()

## Slices: Segmenting Codes

The `Slices.lean` module, along with `SliceFacts.lean`, handles the logic for dividing a list of codes into ten slices based on their first digit. This is performed by the `segBounds` procedure.

### `segBounds` Program Structure

The `segBoundsBody` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:72-82]() iterates through the input `codes` list, identifying the boundaries of slices.
*   It initializes `CI` (current index in codes) to 0, `CZ` (current first digit) to 0, `LO` to 0, and `HI` to `PW` (10^n).
*   It stores the initial bound `0` at `BND`.
*   It loops while `CZ < 10`:
    *   If `CI < LEN` (there are still codes to process):
        *   If `M(PL + CI) < HI` (the current code belongs to the current slice `CZ`): it calls `segCopy` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:60]() to write the code (without its first digit) and increments `CI`.
        *   Else (the current code belongs to the next slice or beyond): it calls `segAdvance` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:65]() to update `CZ`, store `CI` as the new bound, and update `LO` and `HI`.
    *   Else (all codes processed, but `CZ < 10`): it calls `segAdvance` to update `CZ` and store `CI` as the new bound.

```mermaid
graph TD
    A[segBoundsBody(l, len, pw, bnd)] --> B[Set CI=0, CZ=0, LO=0, HI=PW]
    B --> C[Store 0 at BND]
    C --> D{CZ < 10?}
    D -- Yes --> E{CI < LEN?}
    E -- Yes --> F{M(PL + CI) < HI?}
    F -- Yes --> G[segCopy: Store M(PL + CI) - LO at BND + 11 + CI, CI = CI + 1]
    F -- No --> H[segAdvance: CZ = CZ + 1, Store CI at BND + CZ, LO = HI, HI = HI + PW]
    E -- No --> H
    G --> D
    H --> D
    D -- No --> I[End]
```
**Diagram: `segBounds` Program Flow**

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:60-82]()

### `SliceFacts` and Mathematical Properties

`SliceFacts.lean` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:1-351]() provides the mathematical foundation for slicing. It defines:
*   `prunedValue`: The value associated with a code at a specific vertex [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:40-42]().
*   `prunedList_eq_map`: States that `prunedList` is equivalent to mapping `prunedValue` over the input codes [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:45-52]().
*   `sliceList n z l`: The codes of `l` with first digit `z`, without that digit.
*   `childList n t l`: The list of codes passed to a child recursive call, formed by merging `firstList` and `sliceList n 9 l` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:81-83]().
*   `segStart n l z`: The starting position of slice `z` within the original list `l` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:119-120]().
*   Theorems like `segStart_ten` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:123-126]() and `segStart_mono` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:129-131]() prove properties about slice boundaries.

## Memory Discipline

The `Memory.lean` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean:1-367]() is crucial for ensuring the correctness of the recursive `pruned` algorithm by formally defining and proving memory invariants.

### `PrunedInv`

The `PrunedInv` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean:37-47]() describes the memory state before each round `t` of the main loop in the `pruned` recursion (for `n ≥ 1`). It asserts:
*   `bounds`: The bounds of the ten slices are correctly stored in the frame.
*   `segs`: The codes without their first digits (slices) are correctly stored in the frame.
*   `done`: Results for terms `s < t` are already written to the output.
*   `acc`: The accumulated sum for `z₀` (slice 9) is correct.
*   `frame`: The memory outside the output and stack remains unchanged.

### `RoundSizes`

The `RoundSizes` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean:106-114]() defines size constraints that must hold for each round `t` of the `pruned` recursion. These include:
*   `first`: The first list (slice `t`) fits before slice 9.
*   `nine`: Slice 9 completes the `codes` list.
*   `child`: The `childList` length is bounded by the sum of `firstList` and `sliceList 9`.
*   `stack`: The child's stack space is bounded by the parent's stack space.
*   `room`: Sufficient memory space is available for the stack.
*   `part`: Constraints on the base address for encodings.

These invariants and size properties are critical for proving that memory accesses are valid and that the recursive calls do not corrupt memory outside their designated regions.

## Restriction (`pick`) and Union (`mergeUnion`)

These are two fundamental helper procedures used within the `pruned` recursion.

### `pick` (Restrict.lean)

The `pick` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:69-74]() takes a `big` list of codes with associated values and a `small` sublist of codes. It writes (or adds) the values corresponding to the `small` list into a destination array.
*   `pickBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:69-74]() iterates through both lists, advancing `CI` (small list index) and `CJ` (big list index).
*   If `M(PU + CJ) = M(PSUB + CI)` (codes match), it calls `pickTake` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:60-65]() to write/add the value and advance both indices.
*   Otherwise, it advances `CJ` (skipping the code in the big list).
*   `PickInv` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:85-91]() is the invariant maintained by the loop, ensuring that the processed parts of the lists are correct and the remaining parts satisfy the restriction property.

### `union` (Union.lean)

The `union` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:85-89]() merges two sorted lists (`ListA`, `ListB`) into a `Dest` list, returning the length of the merged list.
*   `unionBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:85-89]() uses two `while` loops.
*   The first loop (`while (v TakenA <' v LenA)`) processes elements as long as `ListA` has elements. Inside, if `ListB` also has elements (`v TakenB <' v LenB`), it calls `unionBoth` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:62-72]() to compare heads and write the smaller (or one if equal). Otherwise, it calls `unionLeft` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:75-77]() to simply append remaining elements from `ListA`.
*   The second loop (`while (v TakenB <' v LenB)`) appends any remaining elements from `ListB` using `unionRight` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:80-82]().
*   `UnionInv` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:100-106]() is the invariant for these loops, ensuring that the `done` list is a correct prefix of the merged result and memory outside the output is preserved.

## Contract and Correctness

The `Contract.lean` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:1-45]() provides the top-level proof of correctness for the `pruned` recursion.
*   `pruned_entry` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:32-43]() is a theorem stating that the `pruned` procedure, when implemented with its specified helper procedures (`fill`, `segBounds`, `union`, `pick`), satisfies the `PrunedSpec`.
*   `PrunedSpec` (defined in `Recursion.lean` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:144-146]()) specifies that a call to `pPruned` writes the correct `prunedList` values to the output, only modifies the output and stack memory, and completes within a specified number of steps (`prunedTime`).
*   The proof relies on `PrunedCtx.entry` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:36]() which is an inductive proof over the recursion depth `n`. Each helper procedure also has its own contract (e.g., `FillSpec`, `SegBoundsSpec`, `UnionSpec`, `PickSetSpec`, `PickAddSpec`) which are used as assumptions within `PrunedCtx`.

This rigorous approach ensures that the complex recursive algorithm correctly computes the desired values while adhering to strict memory and performance bounds.

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:60-91]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:62-106]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:1-45]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:144-146]()

---

