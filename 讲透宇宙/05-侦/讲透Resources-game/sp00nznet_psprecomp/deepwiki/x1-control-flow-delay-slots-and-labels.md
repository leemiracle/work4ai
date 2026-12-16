<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/psprecomp · extra page Control Flow, Delay Slots and Labels · fetched 2026-11-16 -->

# Control Flow, Delay Slots and Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_emit.c](tests/test_emit.c)
- [tools/allegrexrecomp/emit.c](tools/allegrexrecomp/emit.c)

</details>



## Purpose and Scope

This section details how the static recompiler (`tools/allegrexrecomp`) translates MIPS/Allegrex control flow instructions—such as conditional branches, unconditional jumps, function calls, returns, and delay slots—into valid, sequential C code. It covers label marking (`mark_labels`), interior label thunks, tail transfers, and runtime shadow-stack guard macros that prevent host stack exhaustion during deep recursion or tight guest loops.

Sources: `[tools/allegrexrecomp/emit.c:1-158]()`, `[tests/test_emit.c:1-158]()`

---

## Emitter Context and Label Tracking

The core state of the C emitter is encapsulated in the `ectx` structure, which tracks the output file stream, analysis metadata, current function definition, and per-word flags for labels and delay slots (`is_label`, `is_slot`, and `entries`) [tools/allegrexrecomp/emit.c:21-29]().

```mermaid
graph TD
    sub5["Code Entity Space"]
    ECTX["ectx Structure\ntools/allegrexrecomp/emit.c"] --> OUT["FILE *out"]
    ECTX --> AN["const a_analysis *an"]
    ECTX --> FUNC["const a_func *func"]
    ECTX --> IS_LABEL["uint8_t *is_label"]
    ECTX --> IS_SLOT["uint8_t *is_slot"]
    ECTX --> ENTRIES["uint32_t *entries"]

    style ECTX fill:#fff,stroke:#000,stroke-width:2px
    style OUT fill:#fff,stroke:#000,stroke-width:1px
    style AN fill:#fff,stroke:#000,stroke-width:1px
    style FUNC fill:#fff,stroke:#000,stroke-width:1px
    style IS_LABEL fill:#fff,stroke:#000,stroke-width:1px
    style IS_SLOT fill:#fff,stroke:#000,stroke-width:1px
    style ENTRIES fill:#fff,stroke:#000,stroke-width:1px
```

Interior labels that cannot be translated directly via local C labels (for instance, when jumped to from outside the current function body) are tracked via `entry_push()` and assigned dispatch thunks [tools/allegrexrecomp/emit.c:31-40]().

Sources: `[tools/allegrexrecomp/emit.c:21-40]()`

---

## Branches, Delay Slots, and Execution Order

Allegrex architectures feature a branch delay slot where the instruction immediately following a branch or jump executes regardless of whether the branch is taken. The recompiler ensures correctness by evaluating branch conditions into temporaries *before* the delay slot runs [tests/test_emit.c:8-13](). This prevents bugs where a delay slot modifies a register that the preceding branch condition read.

When a branch leaves its body, its delay slot may belong to an adjacent body or function entry [tests/test_emit.c:113-125](). The emitter manages these boundaries to prevent missing instructions or incorrect stack pointer accounting [tests/test_emit.c:120-130]().

Sources: `[tools/allegrexrecomp/emit.c:97-150]()`, `[tests/test_emit.c:1-13]()`, `[tests/test_emit.c:113-130]()`

---

## Interior Label Thunks and Tail Transfers

When control flow transfers between bodies, regular calls allocate a new frame check. However, fall-outs into subsequent functions or terminal jumps use `emit_static_call_tail()` to avoid frame bloat [tools/allegrexrecomp/emit.c:116-150]().

```mermaid
graph TD
    sub6["Code Entity Space"]
    CALL["emit_static_call()\ntools/allegrexrecomp/emit.c"] --> IMPORT1["psp_import_%08X()"]
    CALL --> FUNC1["psp_func_%08X() + PSP_SP_CALL"]
    CALL --> DISP1["psp_dispatch()"]

    TAIL["emit_static_call_tail()\ntools/allegrexrecomp/emit.c"] --> IMPORT2["psp_import_%08X()"]
    TAIL --> FUNC2["psp_func_%08X() (Terminal)"]
    TAIL --> DISP2["psp_dispatch()"]

    style CALL fill:#fff,stroke:#000,stroke-width:2px
    style TAIL fill:#fff,stroke:#000,stroke-width:2px
    style IMPORT1 fill:#fff,stroke:#000,stroke-width:1px
    style FUNC1 fill:#fff,stroke:#000,stroke-width:1px
    style DISP1 fill:#fff,stroke:#000,stroke-width:1px
    style IMPORT2 fill:#fff,stroke:#000,stroke-width:1px
    style FUNC2 fill:#fff,stroke:#000,stroke-width:1px
    style DISP2 fill:#fff,stroke:#000,stroke-width:1px
```

By keeping terminal transfers free of post-call instructions, the host compiler can optimize the call into a direct branch (`b callee`), preventing host stack exhaustion during long-running guest loops [tools/allegrexrecomp/emit.c:120-140]().

Sources: `[tools/allegrexrecomp/emit.c:116-150]()`

---

## Shadow Stack and Stack Balance Validation

To catch stack imbalances early—such as when a callee consumes stack space and fails to restore it—the recompiler wraps static calls with stack-checking macros like `PSP_SP_CALL` [tools/allegrexrecomp/emit.c:101-114]().

| Macro / Function | Role | Source Location |
| :--- | :--- | :--- |
| `emit_static_call` | Emits a checked call with `PSP_SP_CALL` validation | `[tools/allegrexrecomp/emit.c:97-114]()` |
| `emit_static_call_tail` | Emits a terminal call for tail optimization | `[tools/allegrexrecomp/emit.c:142-150]()` |
| `entry_push` | Records interior labels requiring dispatch thunks | `[tools/allegrexrecomp/emit.c:31-40]()` |

Sources: `[tools/allegrexrecomp/emit.c:31-150]()`, `[tests/test_emit.c:1-158]()`

---

