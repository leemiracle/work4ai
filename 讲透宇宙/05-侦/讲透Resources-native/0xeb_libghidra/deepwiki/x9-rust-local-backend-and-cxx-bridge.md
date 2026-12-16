<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Rust Local Backend and CXX Bridge · fetched 2026-11-16 -->

# Rust Local Backend and CXX Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/bindings/include/libghidra/rust_bridge.hpp](cpp/bindings/include/libghidra/rust_bridge.hpp)
- [cpp/embed_specs.py](cpp/embed_specs.py)
- [rust/build.rs](rust/build.rs)
- [rust/src/local_ffi.rs](rust/src/local_ffi.rs)

</details>



The Rust local backend enables offline, in-process interaction with Ghidra program databases by embedding the native C++ libghidra engine directly inside the Rust application. This is achieved via the `cxx` crate integration, translating high-level Rust requests into C++ engine calls through a narrow FFI boundary and serializing complex domain models via JSON payloads.

---

## 1. CXX Bridge Specification and `local_ffi.rs`

The bridge module `local_ffi.rs` defines the FFI boundary using the `#[cxx::bridge]` macro under the namespace `libghidra::ffi` [rust/src/local_ffi.rs:16-17]. It coordinates the passing of configuration parameters via the `CreateOptions` struct and declares the opaque `LocalClientHandle` type along with its remote-equivalent methods [rust/src/local_ffi.rs:21-34].

```rust
struct CreateOptions {
    ghidra_root: String,
    state_path: String,
    default_arch: String,
    pool_size: i32,
}
```
* `CreateOptions` mirrors the configuration structure required by the underlying C++ initialization engine [rust/src/local_ffi.rs:18-26].

Methods exposed on `LocalClientHandle` cover session management, health diagnostics, function discovery, decompilation, symbol tables, memory manipulation, and type analysis [rust/src/local_ffi.rs:36-180]. Each batch retrieval or complex object method returns a `Result<String>` containing a JSON-encoded payload, which the outer Rust layer parses into strongly typed models [rust/src/local_ffi.rs:11-15].

Sources: [rust/src/local_ffi.rs:1-182]()

---

## 2. C++ Bridge Implementation and JSON Serialization

The corresponding C++ declarations in `rust_bridge.hpp` define `LocalClientHandle`, which encapsulates a standard `std::unique_ptr<libghidra::client::IClient>` instance [cpp/bindings/include/libghidra/rust_bridge.hpp:39-44]. 

To avoid the overhead and complexity of hand-mirroring dozens of record structures (such as functions, symbols, and basic blocks) across the CXX boundary, complex responses are returned as `rust::String` instances containing serialized JSON [cpp/bindings/include/libghidra/rust_bridge.hpp:12-15]. The Rust wrappers deserialize these strings directly into native data models. Errors thrown as standard exceptions (`std::runtime_error`) on the C++ side are automatically caught by the CXX runtime and mapped into Rust `Err(...)` variants [cpp/bindings/include/libghidra/rust_bridge.hpp:17, 142-143].

Sources: [cpp/bindings/include/libghidra/rust_bridge.hpp:1-147]()

---

## 3. Build Script Integration and `LIBGHIDRA_PREBUILT_DIR`

The build script `rust/build.rs` orchestrates both protobuf stub compilation and conditional compilation of the C++ local bridge [rust/build.rs:29-32]. When the `local` cargo feature is enabled (`CARGO_FEATURE_LOCAL`), `build_local_bridge()` executes [rust/build.rs:14-16, 134-137].

The build script inspects environment variables to locate prebuilt C++ engine artifacts and headers:
* `LIBGHIDRA_PREBUILT_DIR`: A single root directory containing both `include/` and `lib/` subfolders [rust/build.rs:18, 160-166].
* `LIBGHIDRA_INCLUDE_DIR` and `LIBGHIDRA_LIB_DIR`: Overrides to specify include paths and library paths separately [rust/build.rs:19-20, 161-166].
* `LIBGHIDRA_NO_LINK`: Bypasses linker directive emission when checking or testing partial builds [rust/build.rs:23-25, 168].

If the required environment variables are missing while the `local` feature is active, a cargo warning is emitted, allowing `cargo check` to succeed while deferring link errors to final executable linking [rust/build.rs:23-25, 170-176].

Sources: [rust/build.rs:1-176]()

---

## 4. Architecture and Request Data Flow

The following diagrams map natural language concepts to their concrete code entities within the Rust crate and CXX bridge layers.

### Bridge Initialization Flow

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Rust Local Client Creation"] --> B["Configure Ghidra Engine Paths"]
    end

    subgraph CodeEntity["Code Entity Space"]
        C["rust/build.rs::build_local_bridge"] --> D["rust/src/local_ffi.rs::ffi::CreateOptions"]
        D --> E["cpp/bindings/include/libghidra/rust_bridge.hpp::create_local_client"]
        E --> F["libghidra::client::IClient"]
    end

    A ==> C
    B ==> D
```
*Sources: [rust/build.rs:134-176](), [rust/src/local_ffi.rs:21-34](), [cpp/bindings/include/libghidra/rust_bridge.hpp:144]()*

### Method Execution and JSON Roundtrip

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        G["Query Function Details"] --> H["Receive JSON Payload & Parse"]
    end

    subgraph CodeEntity["Code Entity Space"]
        I["rust/src/local_ffi.rs::LocalClientHandle::get_function_json"] --> J["cpp/bindings/include/libghidra/rust_bridge.hpp::LocalClientHandle::get_function_json"]
        J --> K["libghidra::client::IClient::get_function"]
        K --> L["Return rust::String JSON"]
    end

    G ==> I
    H ==> L
```
*Sources: [rust/src/local_ffi.rs:59](), [cpp/bindings/include/libghidra/rust_bridge.hpp:66]()*

---

