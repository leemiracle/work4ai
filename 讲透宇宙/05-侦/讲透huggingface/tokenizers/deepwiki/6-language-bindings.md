> 来源: [https://deepwiki.com/huggingface/tokenizers/6-language-bindings](https://deepwiki.com/huggingface/tokenizers/6-language-bindings)
> DeepWiki huggingface/tokenizers

# Language Bindings

  Relevant source files 
 - [bindings/node/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml)
 - [bindings/node/index.d.ts](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/index.d.ts)
 - [bindings/node/index.js](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/index.js)
 - [bindings/node/package.json](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/package.json)
 - [bindings/node/src/pre_tokenizers.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/src/pre_tokenizers.rs)
 - [bindings/node/yarn.lock](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/yarn.lock)
 - [bindings/python/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml)
 - [bindings/python/src/decoders.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/decoders.rs)
 - [bindings/python/src/lib.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs)
 - [bindings/python/src/normalizers.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/normalizers.rs)
 - [bindings/python/src/pre_tokenizers.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/pre_tokenizers.rs)
 - [bindings/python/src/processors.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/processors.rs)
 - [tokenizers/Cargo.toml](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Cargo.toml)
 
  This page documents the Foreign Function Interface (FFI) strategy that exposes the Rust tokenization core to Python and Node.js ecosystems. The bindings maintain idiomatic APIs for each language while delegating all tokenization logic to the shared Rust implementation.

 For details on the actual tokenization components being exposed, see [Core Architecture](https://deepwiki.com/huggingface/tokenizers/2-core-architecture). For information about building and distributing the bindings, see [Building and Testing](https://deepwiki.com/huggingface/tokenizers/9.1-building-and-testing).

 
---

 
## Architecture Overview

 The repository provides language bindings through two separate FFI frameworks:

 
| Language | FFI Framework | Build Tool | Location |
|---|---|---|---|
| Python | PyO3 (0.29) | Maturin | bindings/python/ |
| Node.js | napi-rs (3.x) | @napi-rs/cli | bindings/node/ |

 
### Binding Strategy

 The following diagram illustrates how the language-specific wrapper classes (e.g., `PyTokenizer`, `PyNormalizer`) act as a bridge between the high-level language space and the low-level Rust `tokenizers` crate.

 
```

```

 **Sources:** [bindings/python/Cargo.toml17-25](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Cargo.toml#L17-L25) [bindings/node/Cargo.toml13-16](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml#L13-L16) [bindings/python/src/lib.rs51-81](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs#L51-L81)

 
---

 
## Python Bindings

 The Python bindings use **PyO3** to create a `tokenizers` extension module. It exposes Rust functionality as native Python objects while maintaining thread safety via Rust's synchronization primitives.

 For details, see [Python Bindings](https://deepwiki.com/huggingface/tokenizers/6.1-python-bindings).

 
### Module Structure

 The main entry point in `bindings/python/src/lib.rs` exports several submodules and classes using the `#[pymodule]` attribute:

 
 - **Core Classes**: `PyTokenizer`, `PyEncoding`, `PyAddedToken`, `PyToken`. [bindings/python/src/lib.rs55-62](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs#L55-L62)
 - **Submodules**: `models`, `pre_tokenizers`, `decoders`, `processors`, `normalizers`, `trainers`. [bindings/python/src/lib.rs70-80](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs#L70-L80)
 
 
### Wrapper and Subtype Resolution

 Python classes like `PyPreTokenizer` use a wrapper pattern to handle both single components and sequences of components. They also include logic to return the specific subtype (e.g., `PyWhitespace`) when accessed from Python. [bindings/python/src/pre_tokenizers.rs42-107](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/pre_tokenizers.rs#L42-L107)

 
### Async Support with TOKIO

 A global `TOKIO_RUNTIME` is initialized to handle asynchronous tasks, ensuring a runtime is always available for `tokio::task::spawn_blocking`. [bindings/python/src/lib.rs14-20](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs#L14-L20)

 
---

 
## Node.js Bindings

 The Node.js bindings are built using **napi-rs**, providing a high-performance bridge to the Rust core.

 For details, see [Node.js Bindings](https://deepwiki.com/huggingface/tokenizers/6.2-node.js-bindings).

 
### Architecture

 The Node.js layer focuses on providing an idiomatic JavaScript interface for the `Tokenizer` and `Encoding` classes.

 
 - **FFI Layer**: Uses `napi` and `napi-derive` to generate the native addon. [bindings/node/Cargo.toml13-14](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Cargo.toml#L13-L14)
 - **Class Definitions**: Native classes like `Tokenizer`, `Encoding`, and `AddedToken` are defined in the `index.d.ts` for TypeScript support. [bindings/node/index.d.ts3-103](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/index.d.ts#L3-L103)
 
 
### Distribution and Loading

 The Node.js bindings are distributed as multi-platform native addons. The `index.js` file contains complex logic to detect the platform (e.g., `isMusl`) and load the correct native binary (e.g., `tokenizers.win32-x64-msvc.node`). [bindings/node/index.js10-201](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/index.js#L10-L201)

 
---

 
## Key Design Principles

 
### Thread Safety and the GIL

 Because tokenization is often CPU-bound, the Python bindings are designed to release the GIL. By using `Arc<RwLock<>>` internally, multiple Python threads can safely call `encode()` on the same `Tokenizer` instance simultaneously. [bindings/python/src/pre_tokenizers.rs1](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/pre_tokenizers.rs#L1-L1)

 
### Serialization and Pickling

 All language bindings leverage the Rust core's `serde` implementation for persistence. In Python, `__getstate__` and `__setstate__` are implemented by serializing the internal Rust state to JSON via `serde_json`.

 
 - **PreTokenizer Pickling**: [bindings/python/src/pre_tokenizers.rs126-148](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/pre_tokenizers.rs#L126-L148)
 - **Decoder Pickling**: [bindings/python/src/decoders.rs88-109](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/decoders.rs#L88-L109)
 - **Normalizer Pickling**: [bindings/python/src/normalizers.rs125-146](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/normalizers.rs#L125-L146)
 
 
### Component-Specific Mapping

 The following diagram bridges the Python/Node API names to the internal Rust wrappers used in the bindings layer.

 
```

```

 **Sources:** [bindings/python/src/tokenizer.rs61](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/tokenizer.rs#L61-L61) [bindings/python/src/normalizers.rs53](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/normalizers.rs#L53-L53) [bindings/python/src/pre_tokenizers.rs42](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/pre_tokenizers.rs#L42-L42)

 
### Macro-Driven Boilerplate Reduction

 To maintain consistent APIs across many components, the project uses Rust macros for generating getters and setters that proxy calls to the underlying `RwLock`-protected Rust structs.

 
 - **Example**: `getter!` and `setter!` macros in `decoders.rs` [bindings/python/src/decoders.rs135-167](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/decoders.rs#L135-L167) and `processors.rs` [bindings/python/src/processors.rs182-199](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/processors.rs#L182-L199)
 
 
---

 
## Summary of Bindings Locations

 
| Component | Python Implementation | Node.js Implementation | Rust Core |
|---|---|---|---|
| Tokenizer | src/tokenizer.rs | index.d.ts | src/tokenizer/mod.rs |
| Models | src/models.rs | index.d.ts | src/models/mod.rs |
| Encoding | src/encoding.rs | index.d.ts | src/tokenizer/encoding.rs |
| Normalizers | src/normalizers.rs | index.d.ts | src/normalizers/mod.rs |

 **Sources:** [bindings/python/src/lib.rs21-30](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/src/lib.rs#L21-L30) [bindings/node/index.d.ts1-122](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/index.d.ts#L1-L122)
