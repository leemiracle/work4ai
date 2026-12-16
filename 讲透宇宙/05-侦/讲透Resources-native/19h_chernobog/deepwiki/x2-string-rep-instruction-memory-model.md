<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · extra page String/REP Instruction Memory Model · fetched 2026-11-16 -->

# String/REP Instruction Memory Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/VMP_DIRECTION_FLAG_MEMORY.md](docs/VMP_DIRECTION_FLAG_MEMORY.md)
- [docs/VMP_DIRECTION_FLAG_MEMORY_EVIDENCE.json](docs/VMP_DIRECTION_FLAG_MEMORY_EVIDENCE.json)
- [docs/VMP_LODS_LOCAL_LOADS.md](docs/VMP_LODS_LOCAL_LOADS.md)
- [docs/VMP_LODS_LOCAL_LOADS_EVIDENCE.json](docs/VMP_LODS_LOCAL_LOADS_EVIDENCE.json)
- [docs/VMP_MOVS_FLAGS.md](docs/VMP_MOVS_FLAGS.md)
- [docs/VMP_MOVS_LOCAL_MEMORY.md](docs/VMP_MOVS_LOCAL_MEMORY.md)
- [docs/VMP_MOVS_LOCAL_MEMORY_EVIDENCE.json](docs/VMP_MOVS_LOCAL_MEMORY_EVIDENCE.json)
- [docs/VMP_REPEAT_INDEX_POSTCONDITIONS.md](docs/VMP_REPEAT_INDEX_POSTCONDITIONS.md)
- [docs/VMP_REPEAT_INDEX_POSTCONDITIONS_EVIDENCE.json](docs/VMP_REPEAT_INDEX_POSTCONDITIONS_EVIDENCE.json)
- [docs/VMP_REP_COMPARE_BOUNDED.md](docs/VMP_REP_COMPARE_BOUNDED.md)
- [docs/VMP_REP_COMPARE_BOUNDED_CAPTURE.json.gz](docs/VMP_REP_COMPARE_BOUNDED_CAPTURE.json.gz)
- [docs/VMP_REP_COMPARE_BOUNDED_EVIDENCE.json](docs/VMP_REP_COMPARE_BOUNDED_EVIDENCE.json)
- [docs/VMP_REP_LODS_BOUNDED.md](docs/VMP_REP_LODS_BOUNDED.md)
- [docs/VMP_REP_LODS_BOUNDED_EVIDENCE.json](docs/VMP_REP_LODS_BOUNDED_EVIDENCE.json)
- [docs/VMP_REP_MOVS_COUNT.md](docs/VMP_REP_MOVS_COUNT.md)
- [docs/VMP_STACK_TOP_STORES.md](docs/VMP_STACK_TOP_STORES.md)
- [docs/VMP_STRING_IO_FLAGS.md](docs/VMP_STRING_IO_FLAGS.md)
- [docs/VMP_STRING_REPEAT_COUNT.md](docs/VMP_STRING_REPEAT_COUNT.md)
- [docs/VMP_STRING_REPEAT_COUNT_EVIDENCE.json](docs/VMP_STRING_REPEAT_COUNT_EVIDENCE.json)
- [src/common/x86_string_memory.h](src/common/x86_string_memory.h)
- [tests/ida_direction_probe.py](tests/ida_direction_probe.py)
- [tests/ida_rep_compare_bounded_probe.py](tests/ida_rep_compare_bounded_probe.py)
- [tests/ida_rep_lods_bounded_probe.py](tests/ida_rep_lods_bounded_probe.py)
- [tests/ida_repeat_indices_probe.py](tests/ida_repeat_indices_probe.py)
- [tests/vmp_native/direction.S](tests/vmp_native/direction.S)
- [tests/vmp_native/direction_main.c](tests/vmp_native/direction_main.c)
- [tests/vmp_native/rep_lods_bounded.S](tests/vmp_native/rep_lods_bounded.S)
- [tests/vmp_native/rep_lods_bounded_main.c](tests/vmp_native/rep_lods_bounded_main.c)
- [tests/vmp_native/repeat_indices.S](tests/vmp_native/repeat_indices.S)
- [tests/vmp_native/repeat_indices_main.c](tests/vmp_native/repeat_indices_main.c)

</details>



This page details the implementation of bounded modeling for x86 string and `REP` instructions (`MOVS`, `LODS`, `SCAS`, `CMPS`) within the Chernobog static analysis framework. It covers how the direction flag is handled and the postconditions for repeat indices. The core logic resides in `x86_string_memory.h` [src/common/x86_string_memory.h:1-160]().

## Purpose and Scope

The primary purpose of this module is to accurately model the memory effects and register postconditions of x86 string manipulation instructions, especially when prefixed with `REP`. These instructions (`REP MOVS`, `REP LODS`, `REP SCAS`, `REP CMPS`) involve iterating over memory regions, and their behavior is influenced by the count register (`RCX`/`ECX`) and the direction flag (`DF`). The analysis is bounded to a finite number of repetitions to ensure tractability while still providing meaningful insights into the instruction's effects. This bounded modeling allows Chernobog to prove facts about memory accesses, register values, and control flow that would otherwise remain unresolved.

## Repeat Counts and Direction Flag Modeling

The `RepeatCounts` struct [src/common/x86_string_memory.h:11-15]() is used to represent a finite set of possible repeat counts. The `repeat_counts` function [src/common/x86_string_memory.h:17-31]() takes a `Word` (abstract representation of a register value) and the address size, then enumerates all possible concrete repeat counts up to a maximum of 8. This bound is a pragmatic choice to limit the combinatorial explosion of possible execution paths while still covering common small loop counts.

The direction flag (`DF`) determines whether string operations increment or decrement the source and destination pointers. When the `DF` is unknown, the analysis considers both forward (`CLD`) and backward (`STD`) execution paths. The `repeat_index` function [src/common/x86_string_memory.h:38-64]() calculates the common bits of the final index register (e.g., `RSI`, `RDI`) across all compatible repeat counts and `DF` values.

### RepeatCounts Structure and Derivation

The `RepeatCounts` structure stores an array of `unsigned` values and a `size` indicating how many valid counts are present.
The `repeat_counts` function determines these values:
1. It masks the `count.known` and `count.value` with the `address_bits` to ensure relevance to the current architecture.
2. It calculates `largest`, the maximum possible count given the known bits.
3. If `largest` exceeds 8, it returns `std::nullopt`, indicating that the count is too large to be finitely concretized within the chosen bound.
4. Otherwise, it iterates from 0 to `largest`, adding any `i` that is consistent with the `count.known` and `count.value` to the `result.values` array.

```mermaid
graph TD
    A[Word count, unsigned address_bits] --> B{address_bits != 32/64?};
    B -- Yes --> C[Return std::nullopt];
    B -- No --> D[mask = mask(address_bits)];
    D --> E[known = count.known & mask];
    E --> F[fixed = count.value & known];
    F --> G[largest = fixed | (mask & ~known)];
    G --> H{largest > 8?};
    H -- Yes --> C;
    H -- No --> I[Initialize RepeatCounts result];
    I --> J{For i from 0 to largest};
    J --> K{Is (i & known) == fixed?};
    K -- Yes --> L[Add i to result.values, increment result.size];
    K -- No --> J;
    L --> J;
    J -- End --> M[Return result];
```
**Figure 1: `repeat_counts` Data Flow**
Sources: [src/common/x86_string_memory.h:11-31]()

## StringRepeat Structure and Memory Modeling

The `StringRepeat` struct [src/common/x86_string_memory.h:66-74]() encapsulates the parameters for a string instruction:
- `address_bits`: The address size (e.g., 32 or 64).
- `element_bytes`: The size of each element being moved/compared (1, 2, 4, or 8 bytes).
- `move`: A boolean indicating if it's a `MOVS` instruction (reads from source before writing to destination).
- `destination`, `source`, `accumulator`: Optional concrete addresses or values for `RDI`, `RSI`, and `RAX`/`EAX` respectively.
- `reverse`: An optional boolean indicating the direction flag state (`true` for `STD`, `false` for `CLD`). `std::nullopt` means the `DF` is unknown.

The `repeat_string_memory` template function [src/common/x86_string_memory.h:81-159]() is the core of the memory modeling. It simulates the execution of a `REP` string instruction for all compatible repeat counts and direction flag values. It takes a `StringMemory` (a `std::map<uint64_t, uint8_t>`) representing the current memory state, the `Word` count, and the `StringRepeat` parameters. It also accepts `Readable` and `Writable` function objects to validate memory accesses.

For each combination of repeat count and direction:
1. It initializes a `state` memory map from the input `memory`.
2. It iterates `c` times (where `c` is the current repeat count).
3. In each iteration, it calculates the `destination` address based on the initial `destination`, `offset`, and `element_bytes`.
4. It validates the `destination` for writability using the `writable` callback. If validation fails, the entire domain is rejected.
5. If it's a `MOVS` instruction and a `source` is provided, it attempts to load `element_bytes` from the `source` address. This load uses the current `state` memory map, reflecting the "reads before writes" behavior of `MOVS`.
6. The loaded value (or `accumulator` for `LODS`/`STOS`) is then written to the `destination` in the `state` memory map. Unknown payloads erase the destination footprint.
7. After all iterations for a given count and direction, the resulting `state` is joined with a `common` memory map. The `common` map retains only those memory locations and values that are identical across all simulated paths.

```mermaid
graph TD
    A[StringMemory& memory, Word count, StringRepeat repeat] --> B{repeat_counts(count, address_bits) is null?};
    B -- Yes --> C[Return false];
    B -- No --> D{bytes invalid or memory.size() > 128?};
    D -- Yes --> C;
    D -- No --> E{count is 0?};
    E -- Yes --> F[Return true];
    E -- No --> G{destination invalid?};
    G -- Yes --> C;
    G -- No --> H[Initialize StringMemory common, first = true];
    H --> I{For each c in counts};
    I --> J{For each reverse in {0, 1}};
    J --> K{If repeat.reverse is set and doesn't match reverse, continue};
    K --> L[state = memory];
    L --> M{For i from 0 to c-1};
    M --> N[Calculate destination address];
    N --> O{writable(destination, bytes) fails?};
    O -- Yes --> C;
    O -- No --> P[Determine value to write (from source for MOVS, accumulator otherwise)];
    P --> Q[Write value to state memory];
    Q --> M;
    M -- End --> R{If first};
    R -- Yes --> S[common = state, first = false];
    R -- No --> T[Join state into common (intersecting identical entries)];
    S --> J;
    T --> J;
    J -- End --> U[memory = common];
    U --> V[Return true];
```
**Figure 2: `repeat_string_memory` Data Flow**
Sources: [src/common/x86_string_memory.h:81-159]()

### Bounded Analysis and Limitations

The analysis is bounded by several factors:
- **Repeat Count:** The `repeat_counts` function limits the maximum concrete repeat count to 8 [src/common/x86_string_memory.h:25](). This is a heuristic to manage complexity.
- **Memory Map Size:** The `StringMemory` map is limited to 128 entries [src/common/x86_string_memory.h:87](). If it exceeds this, the oldest entry is erased. This prevents unbounded growth of the memory model.
- **First-Use Comparisons:** For `REP` comparison instructions (`SCAS`, `CMPS`), the analysis replays up to 128 first-use comparisons [docs/VMP_REP_COMPARE_BOUNDED.md:12]().
- **Address Wraparound:** The transfer does not model address wraparound [docs/VMP_REP_COMPARE_BOUNDED.md:87](). Addresses crossing arithmetic bounds cause abstention.

These bounds are crucial for ensuring the tractability of the static analysis. While they might lead to abstention for complex or very long string operations, they allow for precise modeling of common, smaller-scale uses.

## Postconditions and Evidence

The goal of this modeling is to establish postconditions for registers and memory after `REP` string instructions. This includes:
- **Repeat Index Postconditions:** The `repeat_index` function [src/common/x86_string_memory.h:38-64]() determines the common bits of the final index register (e.g., `RSI`, `RDI`) across all possible execution paths. This is critical for understanding where the pointers end up after the operation.
- **Count Register (`RCX`/`ECX`) Postconditions:** For `REP MOVS` and `REP LODS` with natural address size, the count register is set to zero on normal completion [docs/VMP_REP_MOVS_COUNT.md:8](), [docs/VMP_REP_LODS_BOUNDED.md:17](). This is a significant fact that can prove targets even when the incoming count is unknown.
- **Memory State:** The `repeat_string_memory` function updates the `StringMemory` to reflect the common state of memory after the operation.
- **Flags:** For `MOVS` and `LODS`, status flags are generally preserved [docs/VMP_STRING_IO_FLAGS.md:17](), [docs/VMP_MOVS_FLAGS.md:13](). For `SCAS` and `CMPS`, flags are updated based on the final comparison [docs/VMP_REP_COMPARE_BOUNDED.md:9]().

### Example: `REP LODS` Bounded Analysis

The `VMP_REP_LODS_BOUNDED.md` document describes the bounded analysis for `REP LODS`.
- It enumerates every compatible count from zero through eight and both compatible direction-flag values for natural-address-size long-mode `REP LODS` [docs/VMP_REP_LODS_BOUNDED.md:10]().
- It verifies every accessed address for readability and against arithmetic wraparound [docs/VMP_REP_LODS_BOUNDED.md:13]().
- The final loaded element's value comes only from bytes written in the bounded local replay [docs/VMP_REP_LODS_BOUNDED.md:14]().
- The resulting accumulator words are joined across all count and direction alternatives [docs/VMP_REP_LODS_BOUNDED.md:15]().
- The `RCX` register is set to zero on normal completion, and `RSI` values are joined [docs/VMP_REP_LODS_BOUNDED.md:17]().

The `tests/vmp_native/rep_lods_bounded.S` [tests/vmp_native/rep_lods_bounded.S:1-151]() assembly fixture and `tests/ida_rep_lods_bounded_probe.py` [tests/ida_rep_lods_bounded_probe.py:1-204]() probe are used to verify this behavior. For instance, `_rep_lods_two_forward` [tests/vmp_native/rep_lods_bounded.S:4-14]() and `_rep_lods_three_reverse` [tests/vmp_native/rep_lods_bounded.S:18-30]() test forward and reverse byte reads, respectively. `_rep_lods_unknown_df` [tests/vmp_native/rep_lods_bounded.S:34-45]() tests scenarios where the direction flag is initially unknown.

```mermaid
graph TD
    A[REP LODS Instruction] --> B{Determine Repeat Count (RCX/ECX)};
    B --> C{Determine Direction Flag (DF)};
    C --> D{Enumerate (Count, DF) pairs <= 8 iterations};
    D --> E[Simulate each (Count, DF) path];
    E --> F[For each iteration:];
    F --> G[Calculate Source Address (RSI/ESI)];
    G --> H{Is Source Address readable and within bounds?};
    H -- No --> I[Path abstains];
    H -- Yes --> J[Load Element from Memory];
    J --> K[Update Accumulator (RAX/EAX)];
    K --> L[Update Source Address (RSI/ESI)];
    F --> F;
    E --> M[Collect final Accumulator and RSI values for path];
    M --> N[Join Accumulator values across all paths];
    N --> O[Join RSI values across all paths];
    O --> P[Set RCX/ECX to zero];
    P --> Q[Output: Final Accumulator, RSI, RCX, and unchanged Flags];
```
**Figure 3: `REP LODS` Bounded Analysis Flow**
Sources: [docs/VMP_REP_LODS_BOUNDED.md:10-18](), [src/common/x86_string_memory.h:38-64](), [src/common/x86_string_memory.h:81-159]()

## Key Functions and Classes

- `chernobog::x86_abstract::RepeatCounts` [src/common/x86_string_memory.h:11-15](): A struct to hold a finite set of possible repeat counts.
- `chernobog::x86_abstract::repeat_counts(const Word &count, unsigned address_bits)` [src/common/x86_string_memory.h:17-31](): Calculates the possible concrete repeat counts given an abstract `Word` and address size, bounded to a maximum of 8.
- `chernobog::x86_abstract::StringMemory` [src/common/x86_string_memory.h:33](): A `std::map<uint64_t, uint8_t>` representing the memory state.
- `chernobog::x86_abstract::repeat_index(const Word &count, std::optional<uint64_t> index, unsigned address_bits, unsigned element_bytes, std::optional<bool> reverse)` [src/common/x86_string_memory.h:38-64](): Determines the common bits of the final index register after a `REP` string operation, considering all compatible counts and direction flag values.
- `chernobog::x86_abstract::StringRepeat` [src/common/x86_string_memory.h:66-74](): A struct to configure the parameters for a `REP` string instruction simulation.
- `chernobog::x86_abstract::repeat_string_memory(StringMemory &memory, const Word &count, const StringRepeat &repeat, Readable readable, Writable writable)` [src/common/x86_string_memory.h:81-159](): The main template function that simulates `REP` string operations, updating the memory state and joining results across different execution paths.

Sources: [src/common/x86_string_memory.h:1-160]()

---

