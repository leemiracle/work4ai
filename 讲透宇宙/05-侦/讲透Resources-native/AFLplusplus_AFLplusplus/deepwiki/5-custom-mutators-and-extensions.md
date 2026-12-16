<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 5 Custom Mutators and Extensions · fetched 2026-11-16 -->

# Custom Mutators and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_mutators/README.md](custom_mutators/README.md)
- [docs/custom_mutators.md](docs/custom_mutators.md)
- [src/afl-fuzz-mutators.c](src/afl-fuzz-mutators.c)
- [src/afl-fuzz-python.c](src/afl-fuzz-python.c)

</details>



This page introduces AFL++'s custom mutator system: its purpose, how it slots into the core fuzzing loop, and how the loading and lifecycle machinery works. For the complete API reference, see page [Custom Mutator API](#5.1). For walkthroughs of the bundled example mutators (autotokens, grammar mutator, symqemu, etc.), see page [Example Custom Mutators](#5.2). For the core fuzzing loop that invokes custom mutators, see page [Main Fuzzing Loop and Mutation Strategies](#3.1).

---

## What the Custom Mutator System Does

AFL++'s built-in mutation engine (bit flips, arithmetic, havoc, splice) treats test cases as opaque byte arrays. This works well for many formats but is insufficient when the target expects structured or grammar-constrained input. A custom mutator is a plugin that replaces or augments AFL++'s mutations with format-aware logic [docs/custom_mutators.md:1-5](), [docs/custom_mutators.md:16-20]().

Custom mutators can:

- Replace the main `fuzz` stage with structure-aware mutation (e.g., protobuf, ASN.1, grammar trees) [docs/custom_mutators.md:147-158]().
- Inject additional mutations into the `havoc` stage via a stacked mutation hook [docs/custom_mutators.md:166-172]().
- Post-process every test case before it reaches the target (e.g., fix checksums or convert from an internal representation to the wire format) [docs/custom_mutators.md:173-189]().
- Implement a custom trim routine that understands the input format [docs/custom_mutators.md:190-197]().
- Filter which queue entries the mutator is willing to handle [docs/custom_mutators.md:126-130]().
- Deliver test cases to the target through custom IPC instead of a file or stdin [docs/custom_mutators.md:61]().

---

## Integration Points in the Fuzzing Loop

Custom mutators are not called in a single place. They are invoked at several distinct points in `afl-fuzz`'s main loop.

**Custom Mutator Lifecycle and Hook Points**

```mermaid
flowchart TD
    A["afl-fuzz startup"] --> B["setup_custom_mutators()"]
    B --> C["load_custom_mutator() per .so"]
    B --> D["load_custom_mutator_py() if AFL_PYTHON_MODULE"]
    C --> E["dlopen + dlsym all symbols"]
    D --> F["Py_Initialize + import module"]
    E --> G["afl_custom_init()"]
    F --> G

    G --> H["Main fuzzing loop"]
    H --> I["afl_custom_queue_get() — skip entry?"]
    I --> J["afl_custom_fuzz_count() — how many iterations?"]
    J --> K["afl_custom_fuzz() — mutation stage"]
    K --> L["afl_custom_post_process() — transform before send"]
    L --> M["afl_custom_fuzz_send() — optional custom delivery"]
    M --> N["target execution"]
    N --> O["afl_custom_post_run() — after each run"]
    O --> P{"new queue entry?"}
    P -- yes --> Q["run_afl_custom_queue_new_entry()"]
    P -- no --> H

    H --> R["havoc stage"]
    R --> S["afl_custom_havoc_mutation() stacked in havoc"]

    H --> T["trim stage"]
    T --> U["afl_custom_init_trim()"]
    U --> V["afl_custom_trim() loop"]
    V --> W["afl_custom_post_trim()"]

    H --> X["shutdown"]
    X --> Y["destroy_custom_mutators() calls afl_custom_deinit()"]
```

Sources: [src/afl-fuzz-mutators.c:36-73](), [src/afl-fuzz-mutators.c:75-137](), [src/afl-fuzz-mutators.c:139-163](), [docs/custom_mutators.md:121-222]()

---

## How Mutators Are Loaded

`setup_custom_mutators()` in [src/afl-fuzz-mutators.c:75-137]() runs once at AFL++ startup. It reads two environment variables:

| Variable | Type | Purpose |
|---|---|---|
| `AFL_CUSTOM_MUTATOR_LIBRARY` | Path(s) to `.so` files | Loads C/C++ shared-library mutators [src/afl-fuzz-mutators.c:79]() |
| `AFL_PYTHON_MODULE` | Python module name | Loads a Python mutator via the embedded interpreter [src/afl-fuzz-mutators.c:118]() |

### C/C++ Loading (`load_custom_mutator`)

[src/afl-fuzz-mutators.c:165-276]() calls `dlopen` on the shared library, then uses `dlsym` to resolve each API symbol. `afl_custom_init` is required [src/afl-fuzz-mutators.c:191-196](); `afl_custom_fuzz` (or the legacy `afl_custom_mutator`) is also required for the mutation stage [src/afl-fuzz-mutators.c:199-220](). `afl_custom_deinit` is also required [src/afl-fuzz-mutators.c:250-255](). If any of the three trim symbols (`afl_custom_init_trim`, `afl_custom_trim`, `afl_custom_post_trim`) is absent, the entire trim API is disabled for that mutator [src/afl-fuzz-mutators.c:271-300]().

### Python Loading (`load_custom_mutator_py`)

[src/afl-fuzz-python.c:216-280]() (referenced in [src/afl-fuzz-mutators.c:122]()) calls `Py_Initialize`, imports the named module via `PyImport_Import`, then looks up each function name [src/afl-fuzz-python.c:233-251](). The resolved Python functions are wrapped in thin C shims (e.g., `fuzz_py` [src/afl-fuzz-python.c:79-156](), `custom_describe_py` [src/afl-fuzz-python.c:158-214]()) that handle argument marshalling between C types and Python `bytearray` or `bytes` objects.

**Symbol Resolution Flow (C/C++ mutator)**

```mermaid
flowchart LR
    so[".so file"]
    so --> init["dlsym: afl_custom_init — REQUIRED"]
    so --> fuzz["dlsym: afl_custom_fuzz — REQUIRED"]
    so --> deinit["dlsym: afl_custom_deinit — REQUIRED"]
    so --> count["dlsym: afl_custom_fuzz_count — optional"]
    so --> desc["dlsym: afl_custom_describe — optional"]
    so --> post["dlsym: afl_custom_post_process — optional"]
    so --> itrim["dlsym: afl_custom_init_trim — optional*"]
    so --> trim["dlsym: afl_custom_trim — optional*"]
    so --> ptrim["dlsym: afl_custom_post_trim — optional*"]
    so --> havoc["dlsym: afl_custom_havoc_mutation — optional"]
    so --> hprob["dlsym: afl_custom_havoc_mutation_probability — optional"]
    so --> qget["dlsym: afl_custom_queue_get — optional"]
    so --> send["dlsym: afl_custom_fuzz_send — optional"]
    so --> prun["dlsym: afl_custom_post_run — optional"]
    so --> qnew["dlsym: afl_custom_queue_new_entry — optional"]
    so --> splopt["dlsym: afl_custom_splice_optout — optional"]
    so --> intros["dlsym: afl_custom_introspection — optional"]

    note["* All three trim symbols must be present\nor all three are disabled"]
```

Sources: [src/afl-fuzz-mutators.c:165-300](), [src/afl-fuzz-python.c:216-280]()

---

## Multiple Mutators

AFL++ supports loading more than one custom mutator simultaneously. Multiple library paths are separated by `;`, `:`, or `,` in `AFL_CUSTOM_MUTATOR_LIBRARY` [src/afl-fuzz-mutators.c:84-112]():

```bash
export AFL_CUSTOM_MUTATOR_LIBRARY="full/path/to/mutator_first.so;full/path/to/mutator_second.so"
```

Each loaded mutator is appended to `afl->custom_mutator_list` (a linked list) [src/afl-fuzz-mutators.c:89](). When the engine calls a hook, it iterates over the entire list using `LIST_FOREACH` [src/afl-fuzz-mutators.c:43-55](). For example, `run_afl_custom_queue_new_entry` notifies every mutator when a new test case is added to the queue [src/afl-fuzz-mutators.c:36-73](). Each mutator maintains its own private state via the `data` pointer returned by `afl_custom_init` [docs/custom_mutators.md:49]().

---

## The `custom_mutator` Struct

Every loaded mutator (whether C/C++ or Python) is represented by `struct custom_mutator`. Key fields:

| Field | Type | Description |
|---|---|---|
| `data` | `void *` | Opaque state pointer returned by `afl_custom_init` [src/afl-fuzz-mutators.c:145-146]() |
| `dh` | `void *` | `dlopen` handle (C/C++ only) [src/afl-fuzz-mutators.c:185-188]() |
| `name_short` | `char *` | Truncated display name for the UI [src/afl-fuzz-mutators.c:170-180]() |
| `afl_custom_fuzz` | function pointer | Hook for the main mutation stage [src/afl-fuzz-mutators.c:199-220]() |
| `post_process_buf` | `u8 *` | Internal buffer for post-process output [src/afl-fuzz-mutators.c:150-155]() |

Sources: [src/afl-fuzz-mutators.c:165-300]()

---

## Key Environment Variables

| Variable | Effect |
|---|---|
| `AFL_CUSTOM_MUTATOR_LIBRARY` | List of `.so` paths to load [docs/custom_mutators.md:22-25]() |
| `AFL_PYTHON_MODULE` | Name of the Python module to import [src/afl-fuzz-mutators.c:118]() |
| `AFL_CUSTOM_MUTATOR_ONLY` | Disables all of AFL++'s built-in mutation stages; only custom mutators run [docs/custom_mutators.md:36-38]() |
| `AFL_DEBUG` | Combined with `afl->not_on_tty`, enables verbose custom mutator processing messages [src/afl-fuzz-mutators.c:98-99]() |

---

## Memory Management Contract

C/C++ mutators that need to grow an output buffer **must** use `afl_realloc()` if they want AFL++ to manage the memory, or maintain their own buffers within the `data` state struct [docs/custom_mutators.md:41-44](). Using plain `malloc` for buffers passed back to AFL++ can lead to crashes if AFL++ attempts to free them using its internal allocator logic.

---

## Mutator Incompatibilities

- **MOpt and custom mutators are mutually exclusive.** Enabling MOpt alongside custom mutators causes a fatal error in the core fuzzer initialization logic.
- **Trim API is all-or-nothing.** If any one of the three trim functions (`init_trim`, `trim`, `post_trim`) is missing, the custom trimming capability for that mutator is disabled [src/afl-fuzz-mutators.c:271-300]().
- **`afl_custom_splice_optout` is a signal.** Its presence in the symbol table tells the engine not to provide a second buffer (`add_buf`) to `afl_custom_fuzz`, saving time on splicing data preparation [docs/custom_mutators.md:140-146]().

---

For the complete description of each API function and its memory contract, continue to page [Custom Mutator API](#5.1). For concrete examples of how real mutators implement these hooks, see page [Example Custom Mutators](#5.2).

---

