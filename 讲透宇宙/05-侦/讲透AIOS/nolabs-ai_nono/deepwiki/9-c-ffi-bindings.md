<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 9 C FFI Bindings · fetched 2026-11-16 -->

# C FFI Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/c/include/nono.h](bindings/c/include/nono.h)
- [bindings/c/src/capability_set.rs](bindings/c/src/capability_set.rs)
- [bindings/c/src/lib.rs](bindings/c/src/lib.rs)
- [bindings/c/src/state.rs](bindings/c/src/state.rs)
- [bindings/c/src/types.rs](bindings/c/src/types.rs)
- [crates/nono/src/error.rs](crates/nono/src/error.rs)
- [crates/nono/src/state.rs](crates/nono/src/state.rs)

</details>



The `nono-ffi` crate (located in `bindings/c`) provides a stable C ABI for the `nono` capability-based sandboxing library. This interface allows non-Rust consumers—such as Go, Python, Swift, and Node.js—to construct capability sets, query sandbox policies, and apply irreversible sandboxing to the current process.

The FFI layer is defined in `bindings/c/src/lib.rs` and exposes an opaque pointer-based API to manage memory safely across the language boundary [bindings/c/src/lib.rs:1-19]().

### API Architecture and Memory Model

The C API follows a consistent pattern for object lifecycle and error handling. Opaque handles are used for core Rust types to prevent implementation details from leaking into the C header.

*   **Opaque Handles**: Types like `NonoCapabilitySet`, `NonoQueryContext`, and `NonoSandboxState` are heap-allocated in Rust and managed via pointers [bindings/c/src/lib.rs:8-10]().
*   **Memory Ownership**: Strings (`char*`) and opaque handles returned by the library are caller-owned and must be freed using dedicated functions like `nono_string_free` or `nono_capability_set_free` [bindings/c/src/lib.rs:12-16]().
*   **Error Handling**: Functions generally return a `NonoErrorCode`. Detailed error messages are stored in thread-local storage and can be retrieved via `nono_last_error()` [bindings/c/src/lib.rs:46-51]().
*   **Diagnostic Codes**: The FFI also exposes `NonoDiagnosticCode` to provide structured error categories such as `NONO_DIAGNOSTIC_CODE_SANDBOX_DENIED_PATH` or `NONO_DIAGNOSTIC_CODE_TRUST_VERIFICATION_FAILED` [bindings/c/include/nono.h:116-133]().

#### C FFI Type Mapping
| C Type (FFI) | Rust Equivalent | Purpose |
| :--- | :--- | :--- |
| `NonoCapabilitySet*` | `nono::CapabilitySet` | Collection of allowed FS and Network resources [bindings/c/src/capability_set.rs:12-14]() |
| `NonoSandboxState*` | `nono::SandboxState` | Serializable snapshot of capabilities [bindings/c/src/state.rs:13-15]() |
| `NonoQueryContext*` | `nono::query::QueryContext` | Interface for checking permissions without applying them [bindings/c/src/query.rs:15-17]() |
| `NonoErrorCode` | `nono::NonoError` | Enum mapping Rust errors to stable integers [bindings/c/src/types.rs:154-185]() |

Sources: [bindings/c/src/lib.rs:1-51](), [bindings/c/src/types.rs:154-185](), [bindings/c/src/capability_set.rs:8-15](), [bindings/c/include/nono.h:116-133]()

---

## 9.1 C API Reference

The C API surface is exposed via `nono.h`, generated automatically using `cbindgen`. It provides capability set construction, filesystem and socket capability bindings, sandbox application routines, and error translation logic [bindings/c/src/lib.rs:87-159]().

For detailed documentation of every `extern "C"` function, parameter validation rules, memory lifecycle guidelines, cdylib/staticlib build targets, and safe wrapper patterns, see [C API Reference](#9.1).

Sources: [bindings/c/include/nono.h:1-111](), [bindings/c/src/lib.rs:87-159]()

---

## 9.2 Language Binding Ecosystem

The C FFI bindings serve as the foundational interface for higher-level downstream language runtimes. The ecosystem includes official bindings for Python (`nono-py`), TypeScript (`nono-ts`), and Go (`nono-go`). 

For information on how these bindings are versioned, tested, and released in synchronization with the core library via repository dispatch events and automated scripts, see [Language Binding Ecosystem](#9.2).

Sources: [bindings/c/src/lib.rs:1-40]()

---

