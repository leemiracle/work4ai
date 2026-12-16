# Stage 11: Scalar Types

## What It Does
This stage infers the **scalar type** of each SSA value and memory partition: is it a `bool`, an `int`, a `pointer`, or just a raw machine `word`? It does this by looking at how values are used — comparisons, arithmetic, memory access patterns all provide type evidence. Note: this stage does **not** distinguish signed vs. unsigned integers — that distinction comes from how the value is used in comparisons (stage 14 range analysis refines this).

**Analogy:** If someone hands you a mystery box, you figure out what's inside by how people interact with it. If they compare it with `< 0`, it's probably an integer. If they use it as a memory address, it's probably a pointer.

## Key Concepts
- **Type evidence**: Each operation constrains its operands' types. A signed comparison (`INT_SLESS`) implies `int` operands. A LOAD address operand is a `pointer`. A conditional branch condition is `bool`. Shift/extend outputs are `int`.
- **Four scalar type kinds**: `bool` (comparison results, branch conditions), `int` (arithmetic/signed-comparison operands), `pointer` (memory address values), and `word` (fallback when evidence is insufficient or conflicting). These are the `ScalarTypeKind` enum values.
- **Union-find identity grouping**: SSA values and memory partitions that must share the same type are grouped via union-find — connected through COPY, phi nodes, and LOAD/STORE edges between values and partitions.
- **Evidence merging**: `word` is the weakest kind (yields to any stronger evidence). Conflicting precise kinds (e.g., `pointer` + `int` on the same group) degrade back to `word`. Same-kind evidence reinforces.
- **Relational fixpoint**: After direct evidence seeding, the stage iterates over `INT_ADD`/`INT_SUB` operations to propagate `pointer` and `int` evidence between operands and results until convergence.

## Source Files
- `tiny_dec/analysis/types/transform.py` — `analyze_program_scalar_types()` is the core analysis; the pipeline calls `build_program_scalar_type_facts()` which builds memory facts (stage 10) first, then invokes type recovery. Three-phase algorithm: `_build_scalar_identity()` (union-find grouping), `_build_direct_evidence()` (evidence seeding), and `_resolve_group_kinds()` (relational fixpoint).
- `tiny_dec/analysis/types/models.py` — `ProgramScalarTypeFacts`, `FunctionScalarTypeFacts`, `ScalarType`, `ScalarTypeKind`, `ValueScalarTypeFact`, `PartitionScalarTypeFact`.
- `tiny_dec/analysis/types/pretty.py` — pretty-printing formatters for type facts.

Look at `_build_direct_evidence()` to see which operations seed which type kinds, and `_add_additive_evidence()` to see how pointer/int evidence propagates through arithmetic.

## CLI Demonstration

```bash
# Before type inference
$ poetry run tiny-dec decompile tests/fixtures/bin/fixture_loop_O0_nopie.elf --stage memory --func sum_to_n

# After type inference
$ poetry run tiny-dec decompile tests/fixtures/bin/fixture_loop_O0_nopie.elf --stage scalar_types --func sum_to_n
```

Look for type annotations on SSA values and partitions (e.g., `int:4`, `pointer:4`, `bool:4`, `word:4`).

## Quiz

**Q1:** The instruction `blt x10, x11, <target>` (branch if less than, signed) tells you what about the types of x10 and x11?

<details>
<summary>Answer</summary>
Both x10 and x11 are signed integers. The "signed less than" comparison only makes sense for signed values — for unsigned values, the compiler would use `bltu` (branch if less than unsigned). This single instruction provides type evidence for two values.
</details>

**Q2:** Why can't the decompiler just assign `int32_t` to everything and call it done?

<details>
<summary>Answer</summary>
Incorrect types produce incorrect decompiled C. If a value is actually a pointer and you call it int32_t, pointer arithmetic and dereferences become nonsensical integer operations. If a value is unsigned and you call it signed, comparisons decompile incorrectly (`<` vs `< unsigned`). Type accuracy directly affects output readability and correctness.
</details>

## Dynamic Exercise

Run scalar types on the switch fixture:
```bash
$ poetry run tiny-dec decompile tests/fixtures/bin/fixture_switch_O0_nopie.elf --stage scalar_types --func dispatch
```
"What types does the analysis assign to the function parameters? Are the switch comparison values signed or unsigned? Check the C source to verify."

## Advanced Exercise (Modification)

```bash
$ git checkout -b learn/stage-11-types
```
Open `tiny_dec/analysis/types/transform.py`. Find `_add_additive_evidence()` (around line 398) — it generates type constraints from `INT_ADD` operations. Currently, there is no evidence generated from `INT_AND` with a small constant mask (e.g., `x & 0xFF`). Add a new rule: when you see `INT_AND` where one input is a constant like `0xFF`, `0xFFFF`, or `0xFFFFFF`, generate evidence that the other input is **unsigned** (since masking implies treating the value as a bag of bits, not a signed integer). Run on a fixture and check if your evidence appears in the type output.

**Why this matters:** Bitwise masks are a strong signal that a value is unsigned. Real decompilers use this heuristic extensively.

**Test idea:** Construct an `INT_AND` op with a `0xFF` mask and assert that the type inference marks the input as unsigned.

When done: `git checkout main`
