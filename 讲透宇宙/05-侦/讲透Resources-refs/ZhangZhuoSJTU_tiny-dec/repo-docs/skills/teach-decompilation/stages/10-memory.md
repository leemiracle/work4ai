# Stage 10: Memory

## What It Does
This stage partitions all memory accesses into **abstract partitions** — grouping accesses that share the same base address expression. Each partition collects LOAD/STORE operations that provably touch the same logical region (a stack slot, a constant address, or a value-root pointer dereference). Accesses in different partitions are independent.

**Analogy:** Imagine a mailroom with many mailboxes. This stage figures out which deliveries go to which mailbox by looking at the address label — stack-relative addresses go to stack mailboxes, constant addresses go to fixed mailboxes, and pointer-based addresses go to pointer mailboxes.

## Key Concepts
- **Memory partitions**: Groups of memory accesses sharing the same base address. A partition might be "all accesses to stack slot at frame offset -12" or "all accesses through value root x10_0 at offset +4". Each partition has a kind, size, and ordered list of accesses.
- **Three partition kinds**: `STACK_SLOT` (sp/fp-relative accesses matched to stage-9 stack slots), `ABSOLUTE` (constant-address accesses), and `VALUE` (pointer dereferences with an SSA value as the root, plus a constant offset). These are the `MemoryPartitionKind` enum values.
- **Symbolic address propagation**: The stage uses fixpoint iteration to track address expressions through the SSA graph — propagating through `COPY`, `INT_ADD`, `INT_SUB`, and `INT_LEFT` (scaled index). Phi nodes are resolved when all incoming values agree on the same tracked form.
- **Scaled-index pointer walks**: Recognizes patterns like `base + (index << k) + offset` for array-style accesses. The dynamic index is dropped from partition identity so all elements group together.

## Source Files
- `tiny_dec/analysis/memory/transform.py` — `analyze_program_memory()` is the core analysis; the pipeline calls `build_program_memory_facts()` which builds stack facts (stage 09) first, then invokes memory partitioning. The key algorithm is fixpoint propagation of tracked address expressions through SSA.
- `tiny_dec/analysis/memory/models.py` — `ProgramMemoryFacts`, `FunctionMemoryFacts`, `MemoryPartition`, `MemoryAccess`, `MemoryPartitionKind`, `MemoryAccessKind`.
- `tiny_dec/analysis/memory/pretty.py` — pretty-printing formatters for memory facts.

Read how `_recover_tracked_values()` propagates address expressions to a fixpoint, and how `_recover_partition_key()` classifies each resolved address into a partition kind.

## CLI Demonstration

```bash
# Memory partitioning for the struct fixture (pointer access patterns)
$ poetry run tiny-dec decompile tests/fixtures/bin/fixture_struct_O0_nopie.elf --stage memory --func parse_record
```

Look for partition annotations on LOAD and STORE operations.

## Quiz

**Q1:** Why does the decompiler need to partition memory instead of treating all LOAD/STORE operations uniformly?

<details>
<summary>Answer</summary>
Without partitioning, the decompiler must assume any store might affect any load (they might alias). This kills all memory-related optimizations and analysis. By proving that stack accesses and pointer accesses are independent, later stages can track them separately — enabling accurate variable recovery and type inference.
</details>

**Q2:** Function `parse_record` takes a pointer parameter. How does the decompiler know that stores through this pointer don't clobber the function's own local variables on the stack?

<details>
<summary>Answer</summary>
Stack accesses use addresses relative to sp/fp, which point into the current function's frame. Pointer arguments point to caller-provided memory elsewhere in the address space. The memory partitioning stage recognizes this distinction: sp/fp-based accesses are in a "stack" partition and pointer-based accesses are in a separate "parameter pointer" partition. They can't alias because they address different regions.
</details>

## Dynamic Exercise

Compare memory for a simple function vs. one with pointers:
```bash
$ poetry run tiny-dec decompile tests/fixtures/bin/fixture_basic_O0_nopie.elf --stage memory --func helper
$ poetry run tiny-dec decompile tests/fixtures/bin/fixture_struct_O0_nopie.elf --stage memory --func parse_record
```
**Before running the second command, predict:** `parse_record` takes a pointer argument (`agg_8* records`). The `helper` function has no pointer parameters. How do you think the memory partitions will differ? Now compare — do you see separate partitions for stack vs. pointer accesses in `parse_record`? Run through to the variables stage (`--stage variables`) on both and see how the partition difference affects variable recovery.

## Advanced Exercise (Modification)

```bash
$ git checkout -b learn/stage-10-memory
```
Open `tiny_dec/analysis/memory/transform.py`. Find the logic that classifies an access as stack vs. pointer. What criteria does it use? What happens if you force all accesses to be classified as "stack"? Run it on `fixture_struct_O0_nopie.elf` and observe how it affects later stages.

When done: `git checkout main`
