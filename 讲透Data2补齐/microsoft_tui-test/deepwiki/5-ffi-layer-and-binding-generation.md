<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 5 FFI Layer and Binding Generation · fetched 2026-11-22 -->

# FFI Layer and Binding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-ffi/include/tui_test.h](crates/tui-test-ffi/include/tui_test.h)
- [crates/tui-test-ffi/src/lib.rs](crates/tui-test-ffi/src/lib.rs)

</details>



## Purpose and Scope

The FFI layer provides a stable C ABI boundary that enables high-performance language bindings (JavaScript/TypeScript, Python, and Go) to interact directly with the Rust core engine without spawning intermediate CLI processes for every operation. This section provides a high-level overview of the `tui-test-ffi` crate, the generated C header contract (`tui_test.h`), and the binding generation tooling that maintains synchronization between the core engine and foreign language adapters.

For deep technical dives, refer to the child pages:
- [tui-test-ffi Crate](#5.1)
- [Bindgen Tool and Generated Artifacts](#5.2)

---

## 5.1 tui-test-ffi Crate

The `tui-test-ffi` crate defines the FFI surface exposed by the native compiled library, implementing thread-owned asynchronous tasks, structured output encodings, memory ownership boundaries, and robust panic-catching wrappers [crates/tui-test-ffi/src/lib.rs:1-44](). Foreign language bindings invoke exported C functions (such as `tui_open`, `tui_run`, and viewport queries) which marshal arguments across the ABI boundary and delegate execution to the underlying session runtime [crates/tui-test-ffi/src/lib.rs:66-175]().

Memory ownership is strictly divided: input buffers must remain valid for the duration of the call, while output structures (returned via pointers like `*mut TuiResult`) belong exclusively to Rust until they are explicitly released by the caller via `tui_result_free` [crates/tui-test-ffi/src/lib.rs:111-113](). Panic safety is enforced at every boundary crossing using `catch_unwind`, transforming unexpected panics into internal FFI error results [crates/tui-test-ffi/src/lib.rs:21-27]().

```mermaid
graph TD
    A["Foreign Caller (JS/Python/Go)"] -->|Calls C ABI| B["tui_open / tui_run / tui_get_viewport"]
    B -->|boundary() / catch_unwind| C["crates/tui-test-ffi/src/lib.rs:execute()"]
    C -->|Delegates Operation| D["tui_test Engine Core"]
    D -->|Returns OperationResult| E["crates/tui-test-ffi/src/output.rs"]
    E -->|Allocates *mut TuiResult| A
    A -->|Releases via tui_result_free| F["crates/tui-test-ffi/src/lib.rs:tui_result_free"]
```
*Sources: `crates/tui-test-ffi/src/lib.rs` (1-113)*

For details, see [tui-test-ffi Crate](#5.1).

---

## 5.2 Bindgen Tool and Generated Artifacts

To maintain strict alignment between Rust type definitions and foreign language wrappers, the project utilizes the `tui-test-bindgen` tool. This utility inspects the Rust boundary definitions, emits the C header `tui_test.h` [crates/tui-test-ffi/include/tui_test.h:1-2], generates helper bindings (`tasks_generated.rs`), and produces interface stubs for JavaScript/TypeScript and other consumers [crates/tui-test-ffi/src/lib.rs:15-16]().

Continuous integration pipelines enforce synchronization by running `bindgen --check` during validation checks, failing builds if generated artifacts drift from the canonical source code. This eliminates manual synchronization overhead and guards against ABI version mismatches (governed by `ABI_VERSION = 5`) [crates/tui-test-ffi/include/tui_test.h:11] [crates/tui-test-ffi/src/lib.rs:18].

```mermaid
graph TD
    sub52["Bindgen Pipeline"]
    A["Rust Boundary Types (tui-test-ffi)"] -->|Inspected by| B["tools/bindgen (tui-test-bindgen)"]
    B -->|Emits C Header| C["crates/tui-test-ffi/include/tui_test.h"]
    B -->|Emits Rust Helpers| D["crates/tui-test-ffi/src/tasks_generated.rs"]
    B -->|Emits Language Stubs| E["Language Bindings (TS/Python/Go)"]
    C -->|Validated in CI| F["cargo run -p tui-test-bindgen --check"]
```
*Sources: `crates/tui-test-ffi/include/tui_test.h` (1-11), `crates/tui-test-ffi/src/lib.rs` (15-18)*

For details, see [Bindgen Tool and Generated Artifacts](#5.2).

---

