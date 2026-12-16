# tasm-rs

[![CI](https://github.com/nktkt/tasm-rs/actions/workflows/ci.yml/badge.svg)](https://github.com/nktkt/tasm-rs/actions/workflows/ci.yml)

A Rust port of [`ton-blockchain/tasm`](https://github.com/ton-blockchain/tasm) — the assembler and
disassembler for TVM (TON Virtual Machine) bytecode.

The goal is a byte-for-byte compatible replacement: the same `.tasm` source must assemble to the
exact same BoC as the TypeScript original, down to the last bit of cell layout. Every one of the
959 conformance fixtures is the reference implementation's own output, replayed and required to
match exactly.

## Quick start

```bash
git clone https://github.com/nktkt/tasm-rs
cd tasm-rs
cargo test --workspace
cargo build --release -p tasm-cli
```

The fixtures are checked in, so nothing above needs the submodule, bun, or network access. Clone
with `--recurse-submodules` only to regenerate them — see [Working on it](#working-on-it).

```bash
target/release/tasm contract.tasm -o contract.boc
target/release/tdisasm contract.boc
```

## Layout

| Path | What |
|---|---|
| `crates/tvm-cell` | `BitString`, `Cell`, cell hashing, BoC, `Hashmap`. No external dependencies. |
| `crates/tasm-conformance` | Fixture-driven tests against the reference implementation. |
| `crates/tasm-spec` | The instruction set as tables: 938 opcodes, argument shapes, opcode dispatch. |
| `crates/tasm-core` | Instruction IR, encoding/decoding, cell layout, debug mappings. |
| `crates/tasm-text` | `.tasm` parser and printer. |
| `crates/tasm-fift` | Fift parser and compiler. |
| `crates/tasm-debug` | TVM log parsing, execution traces, coverage reports. |
| `crates/tasm-cli` | The `tasm`, `tdisasm` and `tfift` binaries. |
| `crates/tasm-capi` | C ABI, with a hand-written header. |
| `crates/tasm-napi` | Node addon. |
| `xtask` | Code generation and timing. |
| `conformance` | The reference harness: drives the upstream TypeScript to produce expected outputs. |
| `reference/tasm` | Upstream, pinned as a submodule. |

## Dependencies

`tvm-cell`, `tasm-core` and `tasm-text` have **no external crates**. SHA-256, CRC32C and the
267-bit integers used by `PUSHINT_LONG` are implemented here, which keeps the core auditable,
`no_std`-capable and trivial to compile to WASM.

So do `tasm-fift`, `tasm-debug`, `tasm-cli` and `tasm-capi`: the tools parse their own arguments
and implement their own hex and base64, so a build of everything except the Node addon pulls in
nothing at all.

The exceptions are `napi` for the Node addon, which is unavoidable, and `serde_json` for code
generation and for reading conformance fixtures — build- and test-time only, and never shipped.

## Working on it

```bash
cargo test --workspace           # unit and fixture tests
cargo xtask codegen              # regenerate instruction tables from the spec
cargo xtask codegen --check      # verify they are in sync (CI)
```

The tools take the same options as the originals:

```bash
cargo run --bin tasm -- contract.tasm -o contract.boc
cargo run --bin tdisasm -- contract.boc -f binary
cargo run --bin tasm -- -s 'PUSHINT_4 1' -f hex
cargo run --bin tfift -- contract.fif -f hex
```

Fixtures are checked in, so the tests above need neither bun nor network access. Regenerate them
after bumping the `reference/tasm` submodule:

```bash
bun install --cwd reference/tasm && bun install --cwd conformance
bun run conformance/dump-spec.ts      # instruction spec  -> crates/tasm-spec/spec
bun run conformance/gen-corpus.ts     # build the corpus  -> conformance/corpus
bun run conformance/gen-fixtures.ts   # expected outputs  -> conformance/fixtures
```

The fixtures cover what the library produces. What the *tools* do around it — standard output,
files, error messages, exit codes — is compared against the reference binaries directly:

```bash
cargo build -p tasm-cli && bun run conformance/cli-diff.ts
```

The Fift fixtures run under ts-node rather than bun, because bun cannot load the reference's
peggy-generated grammar:

```bash
NODE_PATH=reference/tasm/node_modules npx --prefix reference/tasm ts-node -T \
  --compilerOptions '{"module":"commonjs","moduleResolution":"node"}' \
  conformance/gen-fift-fixtures.cts
```

The corpus covers all 919 encodable instructions individually, plus real contracts (jetton minter,
escrow, wallet) that exercise dictionaries, deep reference trees and exotic cells.

## Bindings

A C ABI, and a Node addon.

```c
#include "tasm.h"

TasmBuffer boc = {0};
if (tasm_assemble(source, strlen(source), &boc) != TASM_OK) {
    fprintf(stderr, "%s\n", tasm_last_error());
}
tasm_buffer_free(boc);
```

```js
const tasm = require("@tasm-rs/node")
const boc = tasm.assemble("PUSHINT_4 1\nADD\n")
const text = tasm.disassemble(boc)
const {summary, html} = tasm.coverage(boc, executionLogs)
```

Both carry whole pipelines rather than the instruction representation: assembly is text and a bag
of cells is bytes, so there is no object model to keep in step across the boundary. `@ton/tasm`'s
instruction-level API — where `text.parse` hands back an `Instr[]` that `runtime.compileCell`
consumes — is deliberately not mirrored. Callers that need it should use the Rust crates.

```bash
cargo test -p tasm-capi                          # includes building and running a C program
cargo build --release -p tasm-napi
node crates/tasm-napi/test.mjs
```

## Timing

`cargo run --release -p xtask -- bench` times each stage over the contract corpus. On an M-series
laptop, per contract:

| | assemble | disassemble |
|---|---|---|
| `test_SimpleCounter` (253 bytes) | 50µs | 18µs |
| `jetton_minter` (1,894 bytes) | 1.8ms | 354µs |
| `WithExotic` (4,722 bytes) | 4.4ms | 819µs |

End to end, including process startup, that is 0.005s against the reference's 0.17s on the jetton
minter and 0.009s against 0.28s on `WithExotic` — and the bytes match exactly either way.

What is left to fix is a cliff rather than a slope. Laying out a continuation compiles it to see
how big it is, and when the result does not fit the cell being filled that work is thrown away and
the whole remaining tail is compiled again into a reference. One discard per level of nesting means
compile time doubles with depth: nesting continuations of 240 instructions each, every extra level
costs a clean 2.0× and depth 12 already takes 0.3s. Real contracts nest about 17 deep but with
small continuations, which is why they land in single-digit milliseconds — the shape of the curve
is still wrong. Not fixed, because anything touching the layout has to keep every one of the 959
fixtures byte-identical.

Note that `StoreOptions::skip_refs` — and with it `compile_inline_if`, `store_inline_if` and
`store_pushcont` — is never set anywhere in the workspace, so that path costs nothing today.

## License

[MIT](LICENSE), matching upstream, whose copyright notices are retained.
