<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page Script Parsers and Metadata Inference · fetched 2026-11-13 -->

# Script Parsers and Metadata Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/parsers/windmill-parser-bash/src/lib.rs](backend/parsers/windmill-parser-bash/src/lib.rs)
- [backend/parsers/windmill-parser-go/src/lib.rs](backend/parsers/windmill-parser-go/src/lib.rs)
- [backend/parsers/windmill-parser-graphql/src/lib.rs](backend/parsers/windmill-parser-graphql/src/lib.rs)
- [backend/parsers/windmill-parser-php/src/lib.rs](backend/parsers/windmill-parser-php/src/lib.rs)
- [backend/parsers/windmill-parser-py-asset/Cargo.toml](backend/parsers/windmill-parser-py-asset/Cargo.toml)
- [backend/parsers/windmill-parser-py-asset/src/lib.rs](backend/parsers/windmill-parser-py-asset/src/lib.rs)
- [backend/parsers/windmill-parser-py-imports/Cargo.toml](backend/parsers/windmill-parser-py-imports/Cargo.toml)
- [backend/parsers/windmill-parser-py-imports/src/lib.rs](backend/parsers/windmill-parser-py-imports/src/lib.rs)
- [backend/parsers/windmill-parser-py-imports/tests/tests.rs](backend/parsers/windmill-parser-py-imports/tests/tests.rs)
- [backend/parsers/windmill-parser-py/Cargo.toml](backend/parsers/windmill-parser-py/Cargo.toml)
- [backend/parsers/windmill-parser-py/src/lib.rs](backend/parsers/windmill-parser-py/src/lib.rs)
- [backend/parsers/windmill-parser-py/src/pydantic_parser.rs](backend/parsers/windmill-parser-py/src/pydantic_parser.rs)
- [backend/parsers/windmill-parser-sql-asset/src/asset_parser.rs](backend/parsers/windmill-parser-sql-asset/src/asset_parser.rs)
- [backend/parsers/windmill-parser-sql-asset/src/asset_parser_utils.rs](backend/parsers/windmill-parser-sql-asset/src/asset_parser_utils.rs)
- [backend/parsers/windmill-parser-ts-asset/src/lib.rs](backend/parsers/windmill-parser-ts-asset/src/lib.rs)
- [backend/parsers/windmill-parser-ts/src/lib.rs](backend/parsers/windmill-parser-ts/src/lib.rs)
- [backend/parsers/windmill-parser-ts/tests/tests.rs](backend/parsers/windmill-parser-ts/tests/tests.rs)
- [backend/parsers/windmill-parser-wac/Cargo.toml](backend/parsers/windmill-parser-wac/Cargo.toml)
- [backend/parsers/windmill-parser-wac/src/python.rs](backend/parsers/windmill-parser-wac/src/python.rs)
- [backend/parsers/windmill-parser-wac/tests/python_tests.rs](backend/parsers/windmill-parser-wac/tests/python_tests.rs)
- [backend/parsers/windmill-parser-wasm/Cargo.lock](backend/parsers/windmill-parser-wasm/Cargo.lock)
- [backend/parsers/windmill-parser-wasm/Cargo.toml](backend/parsers/windmill-parser-wasm/Cargo.toml)
- [backend/parsers/windmill-parser-wasm/tests/wasm.rs](backend/parsers/windmill-parser-wasm/tests/wasm.rs)
- [backend/parsers/windmill-parser/src/lib.rs](backend/parsers/windmill-parser/src/lib.rs)
- [backend/windmill-worker/loader.bun.js](backend/windmill-worker/loader.bun.js)
- [backend/windmill-worker/loader.bun.windows.js](backend/windmill-worker/loader.bun.windows.js)
- [backend/windmill-worker/src/pwsh_executor.rs](backend/windmill-worker/src/pwsh_executor.rs)
- [cli/src/utils/dependency_tree.ts](cli/src/utils/dependency_tree.ts)
- [cli/test/dependency_tree_unit.test.ts](cli/test/dependency_tree_unit.test.ts)
- [cli/test/sync_push_auto_metadata_repro.test.ts](cli/test/sync_push_auto_metadata_repro.test.ts)
- [docs/pipeline-local-dev.md](docs/pipeline-local-dev.md)
- [frontend/src/lib/ata/apis.test.ts](frontend/src/lib/ata/apis.test.ts)
- [frontend/src/lib/ata/apis.ts](frontend/src/lib/ata/apis.ts)
- [frontend/src/lib/ata/edgeCases.ts](frontend/src/lib/ata/edgeCases.ts)
- [frontend/src/lib/ata/index.ts](frontend/src/lib/ata/index.ts)
- [frontend/src/lib/relative_imports.ts](frontend/src/lib/relative_imports.ts)

</details>



## Purpose and Scope

This page documents Windmill's script parsing and metadata inference subsystem. It covers the modular Rust parser crates (`windmill-parser-*`), language-specific AST inspection using Ruff (Python) and SWC (TypeScript), import and dependency extraction pipelines, and the WebAssembly (`windmill-parser-wasm`) bundle consumed by the frontend editor for real-time signature and type inference.

---

## 1. Parser Crate Ecosystem and Workspace Layout

Windmill decouples language parsing from both the backend execution workers and the API server by organizing parsers into dedicated Rust crates under `backend/parsers/`. Each crate targets a specific language or asset type, providing pure-Rust AST analysis without heavy runtime dependencies.

| Crate Name | Target Language / Asset | Primary Parser Library / Strategy |
| :--- | :--- | :--- |
| `windmill-parser` | Core Types | Shared AST types (`Arg`, `Typ`, `MainArgSignature`) |
| `windmill-parser-py` | Python | `ruff_python_parser`, `ruff_python_ast` |
| `windmill-parser-py-imports` | Python Imports | Ruff parser + custom `NImport` classifier |
| `windmill-parser-ts` | TypeScript / JS | `swc_ecma_parser`, SWC Visitors |
| `windmill-parser-bash` | Bash & PowerShell | Custom regex and block scanners |
| `windmill-parser-sql` | SQL | Custom statement / argument binders |
| `windmill-parser-wasm` | Frontend Bundle | `wasm-bindgen` glue wrapping enabled crates |

Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`

### Diagram: Parser Ecosystem Flow (Natural Language Space to Code Entity Space)

```mermaid
graph TD
    UserScript[""Raw Source Code (Natural/Code Space)""] --> ParserWasm[""WASM Parser Bundle (windmill_parser_wasm)""]
    ParserWasm --> PyParser[""Python Parser (windmill_parser_py: parse_module)""]
    ParserWasm --> TsParser[""TypeScript Parser (windmill_parser_ts: parse_expr_for_imports)""]
    ParserWasm --> BashParser[""Bash/PowerShell Parser (windmill_parser_bash: parse_powershell_sig)""]
    
    PyParser --> SigOutput[""MainArgSignature & Imports""]
    TsParser --> SigOutput
    BashParser --> SigOutput
```
Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`, `backend/parsers/windmill-parser-py/src/lib.rs`, `backend/parsers/windmill-parser-ts/src/lib.rs`, `backend/parsers/windmill-parser-bash/src/lib.rs`

---

## 2. The WASM Parser Bundle (`windmill-parser-wasm`)

The `windmill-parser-wasm` crate compiles the Rust parser ecosystem into a WebAssembly module (`cdylib`) consumed directly by the SvelteKit frontend. Because it utilizes nightly-only features like `-Z build-std` and `cargo-features = ["panic-immediate-abort"]`, it is intentionally excluded from the parent backend workspace and maintains an independent workspace root.

```toml
[lib]
crate-type = ["cdylib"]
name = "windmill_parser_wasm"
path = "./src/lib.rs"

[features]
default = []
py-parser = [ "dep:windmill-parser-py" ]
ts-parser = [ "dep:windmill-parser-ts" ]
bash-parser = [ "dep:windmill-parser-bash" ]
sql-parser = [ "dep:windmill-parser-sql" ]
```
Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`

The bundle uses conditional compilation features to let downstream consumers compile only the language parsers they require, reducing the final `.wasm` binary size for browser delivery.

Sources: `backend/parsers/windmill-parser-wasm/Cargo.toml`

---

## 3. Language-Specific Parsers and Signature Inference

### Python Parser (`windmill-parser-py`)
The Python parser leverages `ruff_python_parser` to build an Abstract Syntax Tree (AST) of user scripts. It performs a fast string prepass (`should_parse_for_models` and `filter_relevant_statements`) to avoid full AST overhead unless Pydantic models, dataclasses, or enums are detected.

```mermaid
graph TD
    RawCode[""Python Source Code (code)""] --> Prepass[""Filter Statements (filter_relevant_statements)""]
    Prepass --> CheckModels[""Check Models & Enums (should_parse_for_models)""]
    CheckModels --> RuffParse[""Parse AST (ruff_python_parser::parse_module)""]
    RuffParse --> ExtractMeta[""Extract Metadata (extract_code_metadata)""]
    ExtractMeta --> FinalSig[""MainArgSignature & Arg List""]
```
Sources: `backend/parsers/windmill-parser-py/src/lib.rs`

Key functions inspect function signatures, type annotations (including `list[T]` unions), and docstrings (e.g. `Args:` blocks) to construct the script's schema without executing code.

Sources: `backend/parsers/windmill-parser-py/src/lib.rs`

### TypeScript/JavaScript Parser (`windmill-parser-ts`)
The TypeScript parser utilizes the SWC compiler infrastructure (`swc_ecma_parser` and `swc_ecma_visit`) to analyze module exports, function declarations (`export function main`), and default parameter values.

```rust
pub fn parse_expr_for_imports(code: &str, skip_type_only: bool) -> anyhow::Result<Vec<String>>
```
Sources: `backend/parsers/windmill-parser-ts/src/lib.rs`

It extracts literal defaults, object structures, and array types, mapping them into Windmill's internal `Typ` and `Arg` representations.

Sources: `backend/parsers/windmill-parser-ts/tests/tests.rs`

### Bash and PowerShell Parsers (`windmill-parser-bash`)
Bash scripts are scanned using regular expressions (`RE_BASH`) to identify environment variable parameter bindings (e.g., `FOO="${1:-default}"`). PowerShell scripts extract parameter blocks via `parse_powershell_file` and automatically filter out common parameters introduced by `[CmdletBinding()]`.

```rust
pub fn parse_powershell_sig(code: &str) -> anyhow::Result<MainArgSignature>
```
Sources: `backend/parsers/windmill-parser-bash/src/lib.rs`

---

## 4. Import and Asset Parsers

Dependency extraction is critical for packaging scripts and resolving relative module paths across a workspace.

### Python Imports (`windmill-parser-py-imports`)
The Python import parser parses import statements and categorizes them using the `NImport` enum:

```rust
pub enum NImport {
    Repin { pin: ImportPin, key: String },
    Pin { pins: Vec<ImportPin>, key: String },
    Auto { pkg: String, key: Option<String> },
    Relative(String),
}
```
Sources: `backend/parsers/windmill-parser-py-imports/src/lib.rs`

It handles inline `# pin:` and `# repin:` directives, maps shorthand module names via `FULL_IMPORTS_MAP` and `SHORT_IMPORTS_MAP`, and resolves relative module paths against workspace folder structures.

Sources: `backend/parsers/windmill-parser-py-imports/src/lib.rs`

### TypeScript Imports (`windmill-parser-ts`)
The TypeScript import scanner implements the `Visit` trait via `ImportsFinder` to locate `import`, `export ... from`, and dynamic `import()` statements while optionally skipping type-only imports (`import type`).

```rust
struct ImportsFinder {
    imports: HashSet<String>,
    skip_type_only: bool,
}
```
Sources: `backend/parsers/windmill-parser-ts/src/lib.rs`

Sources: `backend/parsers/windmill-parser-ts/src/lib.rs`

---

## 5. Frontend Integration and Type Acquisition (ATA)

The frontend editor integrates these parsing capabilities to provide intelligent autocompletion and type checking inside the Monaco editor. Type Acquisition (`ATA`) resolves third-party npm dependencies and local workspace files.

```mermaid
graph TD
    EditorInput[""Monaco Editor Code Input""] --> AtaBootstrap[""Setup Type Acquisition (setupTypeAcquisition)""]
    AtaBootstrap --> DepsParser[""Parse Dependencies (config.depsParser)""]
    DepsParser --> CheckSource[""Preferred Source Check (fromPreferredSource)""]
    CheckSource --> CdnFetch[""Fetch jsdelivr CDN (.d.ts)""]
    CheckSource --> ProxyFetch[""Fetch Workspace npm Proxy (/api/w/.../npm_proxy)""]
    CdnFetch --> VirtualFS[""Populate Virtual File System""]
    ProxyFetch --> VirtualFS
```
Sources: `frontend/src/lib/ata/index.ts`, `frontend/src/lib/ata/apis.ts`

The ATA module inspects whether an instance-specific local npm registry is configured via `isRegistryConfigured()`. If configured, requests route through the backend proxy (`/api/w/{workspace}/npm_proxy`); otherwise, they fall back to public CDN sources (`jsdelivr.net`) to gather TypeScript declaration (`.d.ts`) files.

Sources: `frontend/src/lib/ata/apis.ts`

---

