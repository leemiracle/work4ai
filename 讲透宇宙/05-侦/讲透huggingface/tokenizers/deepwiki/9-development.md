> 来源: [https://deepwiki.com/huggingface/tokenizers/9-development](https://deepwiki.com/huggingface/tokenizers/9-development)
> DeepWiki huggingface/tokenizers

# Development

  Relevant source files 
 - [.gitignore](https://github.com/huggingface/tokenizers/blob/d5827816/.gitignore)
 - [CONTRIBUTING.md](https://github.com/huggingface/tokenizers/blob/d5827816/CONTRIBUTING.md?plain=1)
 - [bindings/node/Makefile](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/node/Makefile)
 - [bindings/python/Makefile](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Makefile)
 - [bindings/python/pyproject.toml](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/pyproject.toml)
 - [bindings/python/tests/__init__.py](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/tests/__init__.py)
 - [bindings/python/tests/bindings/__init__.py](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/tests/bindings/__init__.py)
 - [bindings/python/tests/utils.py](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/tests/utils.py)
 - [bindings/python/tools/stub-gen/src/main.rs](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/tools/stub-gen/src/main.rs)
 - [tokenizers/Makefile](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Makefile)
 
  This section provides comprehensive information for developers contributing to or working with the `tokenizers` library codebase. It covers the development workflow, build systems, testing frameworks, and continuous integration processes that support the multi-language tokenizers ecosystem.

 For specific details about building and testing procedures, see [Building and Testing](https://deepwiki.com/huggingface/tokenizers/9.1-building-and-testing). For comprehensive coverage of the automated build and release infrastructure, see [CI/CD Pipelines](https://deepwiki.com/huggingface/tokenizers/9.2-cicd-pipelines).

 
## Development Workflow Overview

 The tokenizers library follows a multi-language development model with a Rust core and language-specific bindings. The core Rust crate is located in `tokenizers/` (not the repository root), and most development commands are orchestrated via `Makefiles` within their respective subdirectories.

 
### System Mapping: Natural Language to Code Entities

 The following diagram maps high-level development concepts to the specific files and tools used in the repository.

 
```

```

 **Sources:** [CONTRIBUTING.md1-20](https://github.com/huggingface/tokenizers/blob/d5827816/CONTRIBUTING.md?plain=1#L1-L20) [tokenizers/Makefile1-30](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Makefile#L1-L30) [bindings/python/Makefile1-30](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Makefile#L1-L30) [bindings/python/tools/stub-gen/src/main.rs1-22](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/tools/stub-gen/src/main.rs#L1-L22)

 
## Build System Architecture

 The build system uses different tools for each component while maintaining consistency through shared `Makefiles`. The Rust core uses standard `cargo` commands, while the bindings use specialized build tools like `maturin` (Python) and `napi-rs` (Node.js) that integrate with the Rust compilation process.

 
### Binding Integration Architecture

 
```

```

 **Sources:** [bindings/python/pyproject.toml39-47](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/pyproject.toml#L39-L47) [bindings/python/tools/stub-gen/src/main.rs142-144](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/tools/stub-gen/src/main.rs#L142-L144) [CONTRIBUTING.md53-65](https://github.com/huggingface/tokenizers/blob/d5827816/CONTRIBUTING.md?plain=1#L53-L65)

 
## Testing Framework Structure

 The testing infrastructure spans multiple levels and languages. A critical aspect of the development workflow is the automatic downloading of test data via the `huggingface_hub` CLI (aliased as `hf`) when running `make test` or `make bench`.

 
| Component | Test Command | Primary Tool | Data Management |
|---|---|---|---|
| Rust Core | make test | cargo test | Fetches from hf-internal-testing/tokenizers-test-data to tokenizers/data/ tokenizers/Makefile48-56 |
| Python | make test | pytest | Uses huggingface_hub for fixture downloads bindings/python/tests/utils.py13-15 |
| Node.js | npm run test | jest | Fetches resources to bindings/node/data/ bindings/node/Makefile21-33 |

 **Sources:** [tokenizers/Makefile29-32](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Makefile#L29-L32) [bindings/python/Makefile44-47](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Makefile#L44-L47) [bindings/python/tests/utils.py9-15](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/tests/utils.py#L9-L15)

 
## Benchmarking System

 The library includes comprehensive benchmarking infrastructure using the `criterion` crate. These benchmarks are essential for ensuring that performance optimizations do not regress the high-speed tokenization goals of the library.

 
### Benchmark Execution

 Benchmarks expect data files in `tokenizers/data/`. If running `cargo bench` directly, developers must first ensure data is present using `make bench` which triggers the `HF_TEST_REPO` download [tokenizers/Makefile45-56](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Makefile#L45-L56)

 Specific benchmarks can be targeted individually:

 
 - `cargo bench --bench bpe_benchmark`
 - `cargo bench --bench bert_benchmark`
 - `cargo bench --bench llama3_benchmark`
 
 **Sources:** [CONTRIBUTING.md66-82](https://github.com/huggingface/tokenizers/blob/d5827816/CONTRIBUTING.md?plain=1#L66-L82) [tokenizers/Makefile7-9](https://github.com/huggingface/tokenizers/blob/d5827816/tokenizers/Makefile#L7-L9)

 
## Development Prerequisites

 To contribute to the project, the following tools are required:

 
 - **Rust (stable):** For the core library and FFI logic [CONTRIBUTING.md23](https://github.com/huggingface/tokenizers/blob/d5827816/CONTRIBUTING.md?plain=1#L23-L23)
 - **Python 3.10+:** For building and testing Python bindings [bindings/python/pyproject.toml3](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/pyproject.toml#L3-L3)
 - **huggingface_hub (hf CLI):** Used to fetch test/benchmark data [CONTRIBUTING.md25](https://github.com/huggingface/tokenizers/blob/d5827816/CONTRIBUTING.md?plain=1#L25-L25)
 - **maturin:** For building the Python bindings [bindings/python/pyproject.toml40](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/pyproject.toml#L40-L40)
 
 
### Platform Specifics

 On macOS, when using `uv` to manage Python, developers must set `DYLD_FALLBACK_LIBRARY_PATH` and `PYTHONHOME` to avoid library loading errors during `cargo test` [CONTRIBUTING.md96-104](https://github.com/huggingface/tokenizers/blob/d5827816/CONTRIBUTING.md?plain=1#L96-L104) The `bindings/python/Makefile` handles this automatically [bindings/python/Makefile12-20](https://github.com/huggingface/tokenizers/blob/d5827816/bindings/python/Makefile#L12-L20)

 For detailed setup instructions, see [Building and Testing](https://deepwiki.com/huggingface/tokenizers/9.1-building-and-testing).
