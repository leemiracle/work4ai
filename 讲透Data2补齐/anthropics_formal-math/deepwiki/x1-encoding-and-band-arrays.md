<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · extra page Encoding and Band Arrays · fetched 2026-11-22 -->

# Encoding and Band Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean)

</details>



This page details the encoding of instances into band arrays, focusing on the `Encode` module within the `3sum-apsp` project. It covers the `BandArray`, `BandArrayFacts`, `AllBands`, `Contract`, `Meaning`, `Recursion`, and `Step` components, explaining how instances are transformed into band arrays and the correctness of this process.

## Overview of Band Array Encoding

The core idea is to represent parts of the input matrices (X and Y) as "band arrays." These band arrays are then encoded into a more compact form. This process is crucial for the efficiency of the 3SUM/APSP algorithms.

The encoding involves several steps:
1.  **Forming the input array of a band**: For each band, an input array is constructed. This array contains entries from the original matrix at specific positions determined by string codes, with zeros elsewhere. This is handled by `bandArray`.
2.  **Encoding the band array**: The constructed band array is then encoded into a smaller representation. This is handled by `encode`.
3.  **Processing all bands**: The `encodeBands` procedure iterates through all relevant bands, performing the above two steps for each.

### From Natural Language to Code Entities

The following diagram illustrates the relationship between the high-level concepts described in the paper and the Lean code entities that implement them.

```mermaid
graph TD
    subgraph "Paper Concepts (Section 2.4.1)"
        A[("Input Arrays of All Row/Column Bands")] --> B("bandArray: Forms input array for a band")
        B --> C("encode: Encodes the band array")
        C --> D("Encodings of All Bands")
    end

    subgraph "Lean Code Entities"
        E["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.AllBands"] -- "Orchestrates" --> F["Light.Sec2.encodeBandsBody"]
        F -- "Calls for each band" --> G["Light.Sec2.pBandArray (defined in BandArray.lean)"]
        F -- "Calls for each band" --> H["Light.Sec2.pEncode (defined in Recursion.lean)"]
        G -- "Implements" --> I["Light.Sec2.bandArrayBody"]
        H -- "Implements" --> J["Light.Sec2.encodeBody"]
        I -- "Uses facts from" --> K["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.BandArrayFacts"]
        J -- "Uses definitions from" --> L["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.Meaning"]
        J -- "Uses step from" --> M["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.Step"]
        L -- "Relates to" --> N["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.Contract"]
    end

    B --> G
    C --> H
    D --> F
```
Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:11-22](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:11-32](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:11-29]()

## `BandArray`: Forming the Input Array of a Band

The `bandArray` procedure is responsible for constructing the input array for a single band. This array is populated with entries from the original matrix (X or Y) at positions derived from string codes, with all other cells initialized to zero.

The process involves several nested loops:
1.  **Clearing the array**: The destination array (`Dest`) is first cleared to zeros using `bandZeroLoop` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:131](). This uses the `pass` utility from `ThreeSumApsp.Lang.Lib.Pass`.
2.  **Iterating through block products**: The `bandGLoop` and `bandHLoop` iterate over `g` and `h` respectively, representing block products `(g, h)` of a tile [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:127-128]().
3.  **Determining the block index**: Inside `bandBlock`, the `BlockIdx` is set based on whether it's a row band of X (`side = 0`) or a column band of Y [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:119-122]().
4.  **Iterating through rows of a block**: `bandRowLoop` iterates over `Offset` (r) within a block [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:113](). `bandRow` calculates the actual `Row` number and skips rows beyond the matrix bounds [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:107-109]().
5.  **Iterating through columns**: `bandColLoop` iterates over `Col` (k) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:104]().
6.  **Computing string code and copying entry**: `bandCell` computes the code of the string digit by digit using `bandCodeLoop` and then stores the corresponding matrix entry into the destination array at the computed code position [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:96-101]().
7.  **Code computation**: `bandCodeLoop` iterates over `CurLevel` (levels) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:93](). `bandLevel` applies Horner's rule in base 7, combining outer and inner digits based on a mask [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:87-90]().

The local variables used by `bandArray` are defined in the `Band` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:41-80]().

### `BandArrayFacts`: Properties of String Codes and Sizes

This module provides mathematical facts and definitions crucial for proving the correctness of `bandArray`. It defines how string codes are constructed and their properties.

*   `codeUpTo`: Represents the code of the first `l` levels of a string, built using Horner's rule in base 7 [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:42-43]().
*   `codeUpTo_succ`: Describes how `codeUpTo` progresses with one more level [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:46-52]().
*   `codeUpTo_lt`: Proves that the code of `l` levels is less than `7^l` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:55-60]().
*   `codeUpTo_unrank`: Connects `codeUpTo` to `Spec.gluedCode`, which is the paper's definition of the string code [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:65-69]().
*   `BandArgs`: A structure encapsulating all arguments passed to `bandArray`, including parameters `p` (of type `Par`), band number `β`, `side` (0 for X, 1 for Y), matrix address `aA`, strides `sI`, `sK`, and addresses of various tables and the destination array `arr` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:82-102]().
*   `BandArgs.blockNo`, `BandArgs.rowNo`, `BandArgs.maskRow`, `BandArgs.code`: These definitions within `BandArgs` specify how block numbers, row numbers, mask addresses, and string codes are derived from the arguments [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:109-121]().
*   `BandArgs.code_lt`: Proves that a computed code is less than `7^L` (which is `A.p.S7`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:123-124]().
*   `BandArgs.rowNo_lt`: Ensures that row numbers and block numbers remain within reasonable bounds [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:128-151]().

Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:34-134](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:35-159]()

## `Encode`: Encoding the Band Array

The `encode` procedure takes a band array (generated by `bandArray`) and transforms it into a more compact encoding. This is a recursive process.

The main logic is in `encodeBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:66-71]():
*   **Base case (L=0)**: If the level `L` is 0, it simply stores the value from the source (`Src`) to the output (`Out`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:68]().
*   **Recursive step (L > 0)**:
    *   It retrieves `Len7` (7^(L-1)) and `Len10` (10^(L-1)) from precomputed power tables (`Pow7`, `Pow10`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:69-70]().
    *   It then loops `10` times (for `TermNo` from 0 to 9), calling `encodeTerm` for each iteration [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:71]().

`encodeTerm` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:59-62]() performs two key operations for each term `λ`:
1.  **`encStep`**: Calls `pS` (which is `encStepBody`) to compute `A_λ` (a sum of weighted slices of the input array) and stores it in a scratch area (`Scr`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:60]().
2.  **Recursive `encode` call**: Calls `pE` (which is `encodeBody` itself) recursively to encode `A_λ` from the scratch area into a specific part of the output (`Out + TermNo * Len10`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:61-62]().

The local variables for `encode` are defined in the `Encode` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:41-52]().

### `Step`: One Encoding Step (`encStep`)

The `encStep` procedure (implemented by `encStepBody`) computes `A_λ` for a given term `λ`. This corresponds to step (2) of the Full algorithm in Section 2.3.1 of the paper.

`encStepBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:60]() iterates over `Cell` (from 0 to `Len-1`) and for each cell, it:
1.  Initializes an accumulator `Acc` to 0 [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:57]().
2.  Calls `encStepSum` to compute the sum for the current cell [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:57]().
3.  Stores the final `Acc` value into the destination array (`Dest + Cell`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:57]().

`encStepSum` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:54]() iterates over `Var` (from 0 to 6) and for each `Var` (representing `s` in the paper's notation), it:
*   Adds `tab[7 * lam + s] * src[s * n + j]` to `Acc` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:50-51]().

The local variables for `encStep` are defined in the `EncStep` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:35-43]().

### `Meaning`: What `encode` Computes

This module formally links the recursive `encode` procedure to the mathematical definition of encoding from the paper.

*   `encSlice`: Defines the array `A_λ` (from step (2) of the paper) in terms of positions in arrays. It's a sum over `s` of `c(7*lam + s) * a(s*7^L + j)` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:78-79]().
*   `encIdx`: Defines what `encode` computes recursively.
    *   Base case `L=0`: `a 0` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:83]().
    *   Recursive step `L+1`: `encIdx c L (encSlice c a L (i / 10^L)) (i % 10^L)` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:84]().
*   `encIdx_eq_computeEncoding`: This crucial theorem proves that `encIdx` (the code's recursive definition) is equivalent to `computeEncoding` (the paper's definition of the encoding procedure) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean:42-71](). This bridges the gap between the implementation and the mathematical specification.
*   `encode_str`: This theorem provides the main specification for `encode`. It states that if the input `src` holds an array `A` on strings, `tab` holds coefficients, and power tables are correctly set, then `encode` will produce `arrT (computeEncoding coef L A)` in `out`, and only `out` and `scr` will change [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean:102-124]().

### `Contract`: Specifications for Callers of `encode`

This module defines the contracts that callers of `encode` must satisfy and the guarantees that `encode` provides.

*   `EncodePlaces.layout`: Proves that the memory layout provided by callers (defined by `EncodePlaces`) satisfies the requirements for `EncodeLayout` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:39-44]().
*   `encode_entry`: This is a general specification for `encode`, applicable to any alphabet of seven variables. It states that if the preconditions (`EncodePlaces`, `Seg` for tables and source, bounds on values) are met, `encode` will correctly compute the encoding (`computeEncoding`) and store it in `dst`, with specific memory regions remaining unchanged [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:52-72]().
*   `encodeL_entry` and `encodeR_entry`: These are specific instances of `encode_entry` for the left variables (matrix X, using `phi` forms) and right variables (matrix Y, using `psi` forms) respectively [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:75-86](). These are the specifications that other parts of the program (like `encodeBands`) will assume when calling `encode`.

Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:31-160](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:24-61](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean:35-124](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:39-86]()

## `AllBands`: Orchestrating the Encoding of All Bands

The `AllBands` module defines the `encodeBands` procedure, which orchestrates the encoding of all row bands (for matrix X) or all column bands (for matrix Y).

The `encodeBandsBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:73-77]() consists of a single loop:
*   It iterates `BandNo` (β) from 0 to `NumBands-1`.
*   Inside the loop, for each band `β`:
    1.  It calls `pBandArray` (the `bandArray` procedure) to form the input array for the current band at `Arr` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:74-75]().
    2.  It then calls `pEncode` (the `encode` procedure) to encode this array from `Arr` into the destination `Enc + β * Leaves` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:76-77]().

The local variables for `encodeBands` are defined in the `Bands` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:41-64]().

### Preconditions and Postconditions for `encodeBands`

*   `BandsArgs`: A structure defining the arguments for `encodeBands`, including addresses for various tables, scratch areas, and the output encoding area [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:97-99]().
*   `BandsPre`: Specifies the preconditions for `encodeBands`. This includes memory layout (e.g., `x.enc + p.nB * p.T ≤ x.arr`), bounds on values (`V_nonneg`, `word`), and the presence of various tables (`tables`, `coef`, `p7`, `p10`) in memory [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:109-122]().
*   `encodeBands_proc`: This theorem states the correctness of `encodeBands`. It asserts that if `bandArray` (`HB`) and `encode` (`HE`) meet their respective specifications for each band, then `encodeBands` will correctly compute and store the encoded lists `E β` for all bands `β` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:130-140]().

### Time Complexity

The `encodeBands_time` theorem provides an upper bound on the running time of `encodeBands`. It states that the time is approximately `p.nB * (cB * bandArrayShape p + cE * 10^p.L + 50) + 6`, where `cB` and `cE` are constants related to the `bandArray` and `encode` procedures respectively [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:80-91]().

```mermaid
graph TD
    subgraph "encodeBands (AllBands.lean)"
        EB["Light.Sec2.encodeBandsBody"]
        EB -- "Loop β from 0 to NumBands-1" --> CallBandArray
        CallBandArray["Call pBandArray (BandArray.lean)"]
        CallBandArray -- "Output: Input array for band β at Arr" --> CallEncode
        CallEncode["Call pEncode (Recursion.lean)"]
        CallEncode -- "Output: Encoded list E β at Enc + β * Leaves" --> EB
    end

    subgraph "bandArray (BandArray.lean)"
        BA["Light.Sec2.bandArrayBody"]
        BA -- "Clears Dest" --> BZ["bandZeroLoop"]
        BZ -- "Then iterates" --> BGL["bandGLoop"]
        BGL -- "Iterates g" --> BHL["bandHLoop"]
        BHL -- "Iterates h" --> BB["bandBlock"]
        BB -- "Sets BlockIdx" --> BRs["bandRows"]
        BRs -- "Sets MaskRow" --> BRL["bandRowLoop"]
        BRL -- "Iterates r" --> BR["bandRow"]
        BR -- "Sets Row, checks bounds" --> BCL["bandColLoop"]
        BCL -- "Iterates k" --> BC["bandCell"]
        BC -- "Sets CodeAcc, Outer, Inner" --> BCLp["bandCodeLoop"]
        BCLp -- "Iterates CurLevel" --> BL["bandLevel"]
        BL -- "Computes CodeAcc" --> BC
        BC -- "Stores M(Source + Row*StepRow + Col*StepCol) to Dest + CodeAcc" --> BCL
    end

    subgraph "encode (Recursion.lean)"
        ENC["Light.Sec2.encodeBody"]
        ENC -- "If L = 0" --> ENC_BASE["Store M(Src) to Out"]
        ENC -- "If L > 0" --> ENC_REC["Set Len7, Len10; Loop TermNo from 0 to 9"]
        ENC_REC -- "Calls for each TermNo" --> ET["encodeTerm"]
        ET -- "Calls pS (encStep)" --> ES["Light.Sec2.encStepBody (Step.lean)"]
        ET -- "Calls pE (encodeBody recursively)" --> ENC
    end

    subgraph "encStep (Step.lean)"
        ES["Light.Sec2.encStepBody"]
        ES -- "Loop Cell from 0 to Len-1" --> ESC["encStepCell"]
        ESC -- "Set Acc to 0" --> ESS["encStepSum"]
        ESS -- "Loop Var from 0 to 6" --> ESA["encStepAdd"]
        ESA -- "Acc := Acc + M(Table + 7*TermNo + Var) * M(Src + Var*Len + Cell)" --> ESS
        ESS -- "Store Acc to Dest + Cell" --> ESC
    end

    CallBandArray --> BA
    CallEncode --> ENC
    ES --> ET
```
Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:24-140](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:34-134](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:31-72](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:24-61]()

---

