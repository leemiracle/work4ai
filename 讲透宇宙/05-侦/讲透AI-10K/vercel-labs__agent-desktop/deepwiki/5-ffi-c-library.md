<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 5 FFI C Library · fetched 2026-11-19 -->

# FFI C Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [crates/core/src/actionability/evaluate.rs](crates/core/src/actionability/evaluate.rs)
- [crates/core/src/actionability/gates.rs](crates/core/src/actionability/gates.rs)
- [crates/core/src/actionability/requirements.rs](crates/core/src/actionability/requirements.rs)
- [crates/ffi/Cargo.toml](crates/ffi/Cargo.toml)
- [crates/ffi/include/agent_desktop.h](crates/ffi/include/agent_desktop.h)
- [crates/ffi/src/adapter.rs](crates/ffi/src/adapter.rs)
- [crates/ffi/src/commands/mod.rs](crates/ffi/src/commands/mod.rs)
- [crates/ffi/src/convert/string.rs](crates/ffi/src/convert/string.rs)
- [crates/ffi/src/types/policy_kind.rs](crates/ffi/src/types/policy_kind.rs)
- [crates/ffi/tests/c_abi_passthrough.rs](crates/ffi/tests/c_abi_passthrough.rs)
- [crates/macos/src/tree/query/child_read.rs](crates/macos/src/tree/query/child_read.rs)
- [crates/macos/src/tree/query/child_read_budget.rs](crates/macos/src/tree/query/child_read_budget.rs)

</details>



The `agent-desktop-ffi` crate (`crates/ffi/`) provides a stable C-ABI surface (`cdylib`) enabling non-Rust consumers—such as Python processes, C/C++ applications, and other foreign runtimes—to initialize platform adapters, observe accessibility trees, execute actions, and manage desktop automation sessions.

Sources: [crates/ffi/Cargo.toml:1-14](), [crates/ffi/include/agent_desktop.h:7-40]()

## Architecture and Overview

The FFI layer acts as a thin translation boundary between foreign callers and `agent-desktop-core`. It manages opaque handles (`AdAdapter`), enforces memory safety and string length bounds (`AD_MAX_STRING_BYTES`), traps Rust panics across FFI boundaries, and serializes command results into JSON envelopes or error codes (`AdResult`).

```mermaid
graph TD
    sub:Foreign["Foreign Client (Python/C)"] --> ffi["agent-desktop-ffi C-ABI (crates/ffi/src/adapter.rs)"]
    ffi --> core["agent-desktop-core"]
    core --> macos["agent-desktop-macos"]
    core --> windows["agent-desktop-windows"]
    core --> linux["agent-desktop-linux"]
```
*Diagram 1: FFI Architectural Routing and Boundaries*

Sources: [crates/ffi/src/adapter.rs:19-156](), [crates/ffi/include/agent_desktop.h:184-206]()

---

## 5.1 C API Reference and ABI Versioning

For details, see [C API Reference and ABI Versioning](#5.1).

The C API surface consists of `ad_*` prefixed functions covering adapter lifecycle management (`ad_adapter_create`, `ad_adapter_destroy`), snapshot observation (`ad_snapshot`), and element interaction (`ad_execute_by_ref`). Runtime compatibility is secured via the `AD_ABI_VERSION_MAJOR` constant and the `ad_init` handshake, protecting against header/dylib drift. 

Struct layouts are pinned via explicit byte size constants (e.g., `AD_ACTION_SIZE`, `AD_WAIT_ARGS_SIZE`) and verified through cbindgen header generation (`crates/ffi/include/agent_desktop.h`). Foreign strings are strictly bounded by `AD_MAX_STRING_BYTES` to prevent hostile memory traversal, and non-null allocated output strings must be explicitly freed using `ad_free_string()`.

Sources: [crates/ffi/include/agent_desktop.h:55-171](), [crates/ffi/src/adapter.rs:158-193](), [crates/ffi/src/convert/string.rs:56-64]()

---

## 5.2 FFI Testing and Build/Link Guidance

For details, see [FFI Testing and Build/Link Guidance](#5.2).

Testing the FFI crate involves layout assertions, roundtrip validation of C structs, panic-unwind safety probes, and stub-adapter passthrough test suites (`c_abi_passthrough.rs`). Integration is commonly tested via Python `ctypes` binding scripts.

The crate builds as both a `cdylib` and an `rlib`, allowing native linking into embedders or standalone dynamic library distribution. Development workflows rely on workspace pre-commit hooks to verify header synchronisation via `cbindgen --verify`.

```mermaid
graph TD
    rustSrc["Rust Source files (crates/ffi/src/)"] --> cbindgen["cbindgen Tooling"]
    cbindgen --> header["C Header (crates/ffi/include/agent_desktop.h)"]
    cargoBuild["Cargo Build (cdylib)"] --> dylib["libagent_desktop_ffi"]
    header --> ctypes["Python ctypes / Foreign Bindings"]
    dylib --> ctypes
```
*Diagram 2: FFI Build, Header Generation, and Binding Pipeline*

Sources: [crates/ffi/Cargo.toml:8-13](), [crates/ffi/tests/c_abi_passthrough.rs:1-35](), [.githooks/pre-commit:134-154]()

---

