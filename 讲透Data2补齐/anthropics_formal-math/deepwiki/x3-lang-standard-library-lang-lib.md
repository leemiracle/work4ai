<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · extra page Lang Standard Library (Lang/Lib) · fetched 2026-11-22 -->

# Lang Standard Library (Lang/Lib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Seg.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Seg.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Sieve.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Sieve.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Sqrt.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Sqrt.lean)

</details>



## Purpose and scope

`ThreeSumApsp/Lang/Lib` provides reusable routines expressed as Lang statements, together with specifications and proofs relating their memory effects and step bounds to those statements. The visible modules cover array predicates, passes, copying and filling, sorting, pair and digit iteration, power tables, logarithms, and integer remainder. The supplied file contents do not include the implementations or contracts for `Sieve` and `Sqrt`, nor the complete files needed to report some of the step bounds; those limits are called out below rather than inferred. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:11-25](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:11-18](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:11-18](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:12-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:12-23](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:12-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:12-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:14-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27]()

## Library map: names to Lang entities

The library connects named routines to `Stmt` definitions, specifications, and supporting memory predicates. The diagram maps the documented routine names to the code entities visible in the supplied sources; where a routine delegates to another, the call composition is shown. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:67-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:69-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-58](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:50-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65]()

**Diagram: routine names and Lang definitions**

```mermaid
flowchart LR
  ArrayAt["ArrayAt"] --> ArrayAtTypes["ListAt / ArrayAt / IndexAt"]
  Pass["pass"] --> PassStmt["Ends.pass"]
  Copy["copyBody"] --> Pass
  Fill["fillBody"] --> Pass
  CountSort["countSortBody"] --> Phases["csZero / csCount / csPrefix / csPlace / csShift"]
  Merge["mergeBody"] --> MergeSteps["mergeTakeLeft / mergeTakeRight"]
  MergeSort["sortBody"] --> Calls["half / sort / merge / copy"]
  RadixPass["radixPass"] --> CountSort
  RadixPass --> Copy
  Odometer["incStmt"] --> IncDigits["ThreeSumApsp.incDigits"]
  NextPair["nextPair"] --> PairRule["Ends.nextPair"]
  PowTable["powTableBody"] --> PowRound["powTableRound"]
  Emod["emodBody"] --> EmodPhases["emodTable / emodReduce / emodSign"]
  Logs["log2Body / clog2Body"] --> LogsProofs["log2_meets / clog2_meets"]
```

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:67-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:69-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-58](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:50-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65]()

## Contracts and step bounds at a glance

The table collects only bounds and postconditions stated in the supplied source excerpts. A bound marked “not available” cannot be established from the lines provided. [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:12-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-74](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:80-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:50-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:98-113]()

| Routine | Contract / result | Step bound available in supplied lines |
|---|---|---|
| `pass` | Writes the value for each counter position into the destination segment, changing no other memory. | `n * (e.cost + 12) + 6` [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53]() |
| `copy` | Copies `n` cells from `src` to disjoint `dst`; preserves memory outside the destination segment. | `copyTime n = 16 * n + 6` [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53]() |
| `fill` | Writes the repeated value into `n` destination cells; preserves memory outside them. | `fillTime n = 13 * n + 6` [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:71-85]() |
| `countSort` | Stable key sort into `dst`; counter cell `cnt[t]` records the number of items with key below `t`; only `dst` and `cnt` may change. | Not available in the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:148-170]() |
| `merge` | Writes `List.merge` to the destination segment; output region is disjoint from both inputs. | `mergeTime n = 40 * n + 12`, where `n` is total input length. [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-105](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160]() |
| `sort` (`MergeSort`) | Sorts the input in place; result is a permutation in ascending order, with cells below the scratch pointer outside the input preserved. | `sortTime n = 61 * (n * Nat.clog 2 n) + 74 * (n - 1) + 4`. [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:60-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:99-103]() |
| `radixPass` | Replaces an index list with a stable pass under a parameterized key; records bucket starts and confines changes to a declared region. | Not available in the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101]() |
| `incStmt` (`Odometer`) | Increments a fixed-length, least-significant-digit-first base-`n` digit list; carry past the last digit is dropped. | At most `14 * len + 5`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47]() |
| `nextPair` | Advances pair number `t` to `t + 1`, maintaining quotient and remainder locals for the pair index. | The rule is stated for `T ≥ 14`; no exact time function is shown. [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35]() |
| `powTable` | Writes `1, b, …, b^(L-1)` into `L` cells; leaves other memory unchanged. | `powTableTime L = 17 * L + 8`. [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113]() |
| `emod` | Computes the remainder of an integer modulo positive `M`; uses a scratch table of powers-of-two multiples and corrects the sign. | `emodTime a M = 43 * emodRounds a M + 34`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:80-84]() |
| `log2` | Returns `Nat.log 2 x` and leaves memory unchanged. | `log2Time x = 14 * Nat.log 2 x + 12`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:50-65]() |
| `clog2` | Returns `Nat.clog 2 x` and leaves memory unchanged. | `clog2Time x = 12 * Nat.clog 2 x + 10`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:98-113]() |
| `cbrtCeil`, `half` | The module overview specifies rounded-up cube root and rounded-up half routines. | Not available in the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27]() |
| `Sieve`, `Sqrt` | File names are listed among additional files, but their definitions and contracts are not included. | Not available in the supplied content. |

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:71-85](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:148-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-105](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:60-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:99-103](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:80-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:50-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:98-113]()

## Memory contracts: `Seg`, `ListAt`, `ArrayAt`, and `IndexAt`

The array predicates make the memory interpretation explicit. `ListAt μ a l N top` records that list `l` occupies `N` cells beginning at address `a`, that the memory segment agrees with the list, and that the segment ends at or below `top`. `ArrayAt` adds an absolute-value bound `U` on entries. `IndexAt` represents a list of natural-number indices with every entry below a bound `p`. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:14-25](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:107-113]()

The accompanying lemmas support routine preconditions and postconditions: `keep` transports a segment fact across memory changes that do not touch the array; `mono` permits a larger `top` (and for `ArrayAt`, a larger entry bound); `read` identifies a memory cell with the corresponding list element; and `drop_take` packages a subrange as another segment predicate. `ArrayAt.abs_read_le` gives the entry bound for an individual read. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:52-71](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:77-103](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:119-138]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:14-25](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:52-71](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:77-103](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:107-138]()

## Primitive memory loops: `pass`, `copy`, and `fill`

`pass c len dst e` is a `Stmt.for` loop whose counter `c` ranges over the requested length and whose body stores expression `e` at `dst + c`. Its generic rule, `Ends.pass`, proves the loop by giving a safe expression and its value for each round, then concluding the resulting segment and unchanged memory elsewhere. The stated cost is `n * (e.cost + 12) + 6`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53]()

`copyBody` specializes this pattern: local variables `Src`, `Dst`, `Len`, and `Idx` identify the source, destination, length, and loop counter; round `i` stores the value read from `Src + Idx` at `Dst + Idx`. `copy_meets` requires the two ranges to be disjoint and within memory, and guarantees the copied values plus `SameOutside` for the destination range. `fillBody` uses the same pass structure to write a constant value, with the analogous segment and frame condition. [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:28-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:61-85]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:28-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:61-85]()

## Stable sorting pipeline: `CountSort`, `RadixPass`, `Merge`, and `MergeSort`

### `CountSort`

`countSortBody` is a sequential composition of five loops. `csZero` clears `nb + 1` counter cells; `csCount` increments the cell one past each item’s key; `csPrefix` accumulates counts so each bucket has a start position; `csPlace` writes each item at its bucket’s next free position; and `csShift` restores the counter array so `cnt[t]` denotes the start of bucket `t`. Keys are read indirectly from `key + item * stride + off`, and the documented routine is stable. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:15-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:48-108]()

The argument structure includes the item count, source and destination, key base, stride, offset, bucket count, and counter-array base. `CountSort.Pre` captures the memory bounds, item and key interpretations, key range, and separation conditions needed to avoid overwriting sources or keys. `CountSort.Post` states that each item is placed at `sortPos`, each counter gives `cntLt`, and all memory except destination and counters is preserved. The supplied excerpt does not show the time definition or the final `countSort_meets` theorem. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:114-170]()

### `RadixPass`

`radixPass` composes `countSort` and `copy`: count sort writes the sorted indices into the `w` cells immediately after the current permutation, and copy moves that result back. Its key expressions are parameters, allowing a caller to choose which key field is used. `RadixPass.Pre` requires indices to be in range, key data to precede the permutation, and counter scratch space to lie within the declared writable region. `RadixPass.Post` specifies a stable pass and bucket starts while limiting changed memory to the declared region. [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:13-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:42-77](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-155]()

### `Merge` and `MergeSort`

`mergeBody` maintains two consumed-prefix counters, `DoneA` and `DoneB`. At each iteration it writes the next selected item to `Dest + DoneA + DoneB`, taking from the second list only when its current head is smaller than the first list’s head; otherwise it takes from the first. The proof invariant relates the already written output prefix to the merge of the remaining input suffixes. `merge_meets` guarantees the merged segment and preservation outside it; the source defines `mergeTime n = 40 * n + 12`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:57-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-116](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160]()

`sortBody` handles lists of length at most one without recursive work. Otherwise it calls `half` to compute the rounded-up half length, recursively sorts both adjacent subsegments, merges the sorted halves into the scratch range starting at `Free`, then copies the result back into the input range. Its `Sorted` predicate captures permutation, ascending pairwise order, and preservation outside the sorted input. The time function is stated as `sortTime n = 61 * (n * Nat.clog 2 n) + 74 * (n - 1) + 4`; the module describes recursion depth as `Nat.clog 2 n + 1`. [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:15-23](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:34-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:85-103]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:15-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:48-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:114-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:13-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:42-77](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-155](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:57-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-116](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:15-23](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:34-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:85-103]()

## Iteration helpers: `Odometer` and `NextPair`

`incStmt vb vn j len` is generated recursively for a statically known number of digits, so it has no runtime loop. For each digit, it increments if the result is below the base; otherwise it resets that digit to zero and continues the carry into the next position. `incStmt_ends` relates this memory update to the pure `ThreeSumApsp.incDigits` model and bounds the cost by `14 * len + 5`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47]()

`nextPair A B N` increments `B`; when the increment reaches `N`, it resets `B` and increments `A`. The accompanying `Ends.nextPair` rule uses the identities for successor quotient and remainder to show that locals `A` and `B` represent the next pair number. Its stated bound is a premise that the supplied time `T` is at least 14; no separate exact time function is shown in the excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35]()

## Numeric helpers: `PowTable`, `Emod`, and `Logs`

`powTableBody` initializes a local power to one and, for each exponent below `L`, stores the current power and multiplies it by the base. `powTable_meets` specifies the resulting `powList` segment and preservation outside the destination range. Its precondition includes address bounds and a word-size bound for powers through exponent `L`. [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:25-32](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:68-74](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113]()

`emodBody` avoids division by constructing a scratch table of `M, 2M, 4M, …` while the next multiple is no greater than `|x|`. It then tries those multiples from largest to smallest, subtracting each when possible, and applies a sign correction to obtain the remainder for negative inputs. `emodRounds a M` is defined using `Nat.size (a / M)`, and `emodTime` is linear in that round count. The precondition requires `M ≥ 1`, word capacity for the stated values, and enough scratch space; the supplied lines establish a logarithmic upper bound on the number of rounds in terms of a value bound `V`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:90-95](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:115-125]()

`Logs` is a group of local-variable-only routines: the module overview also names `cbrtCeil` and `half`, while the supplied definitions show `log2Body` and `clog2Body`. `log2Body` doubles a power from two while it remains at most the argument, then returns the candidate; `clog2Body` starts at one and doubles while below the argument. Their specifications return `Nat.log 2 x` and `Nat.clog 2 x` respectively, leaving memory unchanged, with the time functions shown in the table. The implementations and time bounds for `cbrtCeil` and `half` are outside the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:96-113]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:25-32](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:68-74](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:90-95](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:115-125](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:96-113]()

## Composition and proof data flow

The routines expose contracts in terms of memory segments, bounds, frame conditions, and step allowances. Higher-level specifications reuse lower-level facts: `MergeSort` proves its join by calling `merge_meets` and `copy_meets`; `RadixPass` derives the `CountSort.Pre` conditions from its own layout and combines the sorting and copying results into a stable-pass postcondition. [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:132-150](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:105-127](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-146]()

**Diagram: contract composition from Lang statements to routine guarantees**

```mermaid
flowchart TD
  Seg["Seg / SegN memory facts"] --> Preconditions["Preconditions and separation"]
  Preconditions --> CountSortPre["CountSort.Pre"]
  CountSortPre --> CountSortBody["countSortBody"]
  CountSortBody --> CountSortPost["CountSort.Post"]
  CountSortPost --> RadixPass["radixPass"]
  RadixPass --> StablePost["RadixPass.Post: stable pass"]
  SortedInputs["Sorted input halves"] --> MergeBody["mergeBody"]
  MergeBody --> MergeGuarantee["merge_meets"]
  MergeGuarantee --> SortJoin["sortJoin: merge then copy"]
  CopyBody["copyBody"] --> SortJoin
  SortJoin --> SortedResult["MergeSort.Sorted"]
```

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:148-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:107-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:165-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:105-127](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-146](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-58](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:132-150]()

## Source coverage note

The supplied material shows only part of `CountSort.lean` and `RadixPass.lean`, and identifies `Seg.lean`, `Sieve.lean`, and `Sqrt.lean` without giving their contents. Accordingly, this page does not claim step counts or implementation details that are absent from the excerpts. In particular, details for `Sieve`, `Sqrt`, `CountSort`’s final time theorem, `RadixPass`’s final time theorem, and the `cbrtCeil` and `half` bodies require the corresponding source lines. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:1-179](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:1-155]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:1-179](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:1-155](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27]()

---

