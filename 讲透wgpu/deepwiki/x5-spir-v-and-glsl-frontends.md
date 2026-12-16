<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · extra page SPIR-V and GLSL Frontends · fetched 2026-11-18 -->

# SPIR-V and GLSL Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [naga/build.rs](naga/build.rs)
- [naga/fuzz/build.rs](naga/fuzz/build.rs)
- [naga/fuzz/fuzz_targets/glsl_parser.rs](naga/fuzz/fuzz_targets/glsl_parser.rs)
- [naga/fuzz/fuzz_targets/ir.rs](naga/fuzz/fuzz_targets/ir.rs)
- [naga/fuzz/fuzz_targets/spv_parser.rs](naga/fuzz/fuzz_targets/spv_parser.rs)
- [naga/fuzz/fuzz_targets/wgsl_parser.rs](naga/fuzz/fuzz_targets/wgsl_parser.rs)
- [naga/src/front/glsl/builtins.rs](naga/src/front/glsl/builtins.rs)
- [naga/src/front/glsl/context.rs](naga/src/front/glsl/context.rs)
- [naga/src/front/glsl/functions.rs](naga/src/front/glsl/functions.rs)
- [naga/src/front/glsl/parser.rs](naga/src/front/glsl/parser.rs)
- [naga/src/front/glsl/parser/declarations.rs](naga/src/front/glsl/parser/declarations.rs)
- [naga/src/front/glsl/parser/functions.rs](naga/src/front/glsl/parser/functions.rs)
- [naga/src/front/glsl/parser/types.rs](naga/src/front/glsl/parser/types.rs)
- [naga/src/front/spv/function.rs](naga/src/front/spv/function.rs)
- [naga/src/front/spv/image.rs](naga/src/front/spv/image.rs)
- [naga/src/front/spv/mod.rs](naga/src/front/spv/mod.rs)
- [naga/tests/in/glsl/5246-dual-iteration.frag](naga/tests/in/glsl/5246-dual-iteration.frag)
- [naga/tests/in/glsl/931-constant-emitting.frag](naga/tests/in/glsl/931-constant-emitting.frag)
- [naga/tests/in/glsl/constant-array-size.frag](naga/tests/in/glsl/constant-array-size.frag)
- [naga/tests/in/glsl/expressions.frag](naga/tests/in/glsl/expressions.frag)
- [naga/tests/in/glsl/fma.frag](naga/tests/in/glsl/fma.frag)
- [naga/tests/in/glsl/functions_call.frag](naga/tests/in/glsl/functions_call.frag)
- [naga/tests/in/glsl/images.frag](naga/tests/in/glsl/images.frag)
- [naga/tests/in/glsl/sampler-functions.frag](naga/tests/in/glsl/sampler-functions.frag)
- [naga/tests/in/glsl/samplers.frag](naga/tests/in/glsl/samplers.frag)
- [naga/tests/in/glsl/statements.frag](naga/tests/in/glsl/statements.frag)
- [naga/tests/in/glsl/vector-functions.frag](naga/tests/in/glsl/vector-functions.frag)
- [naga/tests/in/spv/gather-cmp.slang](naga/tests/in/spv/gather-cmp.slang)
- [naga/tests/in/spv/gather-cmp.spvasm](naga/tests/in/spv/gather-cmp.spvasm)
- [naga/tests/in/spv/gather.slang](naga/tests/in/spv/gather.slang)
- [naga/tests/in/spv/gather.spvasm](naga/tests/in/spv/gather.spvasm)
- [naga/tests/out/wgsl/glsl-images.frag.wgsl](naga/tests/out/wgsl/glsl-images.frag.wgsl)
- [naga/tests/out/wgsl/glsl-samplers.frag.wgsl](naga/tests/out/wgsl/glsl-samplers.frag.wgsl)
- [naga/tests/out/wgsl/spv-gather-cmp.wgsl](naga/tests/out/wgsl/spv-gather-cmp.wgsl)
- [naga/tests/out/wgsl/spv-gather.wgsl](naga/tests/out/wgsl/spv-gather.wgsl)

</details>



This page documents the non-WGSL shader frontends provided by the Naga shader compiler (`naga::front::spv` and `naga::front::glsl`). It details how binary SPIR-V modules and text-based GLSL shaders are parsed, mapped to Naga’s intermediate representation (IR) via lookup tables and context structures, handled for image/sampling operations, and verified through dedicated fuzzing targets.

---

## 1. SPIR-V Frontend Architecture

The SPIR-V parser transforms standard portable intermediate representation binary blobs into Naga `Module` IR (`[naga/src/front/spv/mod.rs:1-28]()`). Because SPIR-V identifies types, constants, variables, and instructions using numerical IDs (`spirv::Word`), while Naga relies on strongly typed `Handle` indices into `Arena` and `UniqueArena` collections, the SPIR-V frontend maintains extensive lookup tables (`[naga/src/front/spv/mod.rs:4-11]()`).

### ID Lookups and State Tracking
The parser validates instruction sequencing against the SPIR-V specification using a `ModuleState` automaton (`[naga/src/front/spv/mod.rs:145-160]`). Lookups from `spirv::Word` to IR handles use helper traits that return structured parser errors (`[naga/src/front/spv/mod.rs:162-172]`).

```mermaid
graph TD
  A["SPIR-V Binary Stream"] --> B["Instruction Iterator"]
  B --> C["ModuleState Validation\nnaga::front::spv::ModuleState"]
  C --> D["ID Lookup Maps\nFastHashMap<spirv::Word, T>"]
  D --> E["Function Processing\nnaga::front::spv::parse_function"]
  E --> F["Naga Arena / UniqueArena\ncrate::Module"]

  subgraph "Code Entities"
    C
    D
    E
    F
  end
```
*Sources: `[naga/src/front/spv/mod.rs:103-172]()`, `[naga/src/front/spv/function.rs:28-66]()`*

### Function and Block Handling
Functions are scanned sequentially. Instructions like `OpFunction` and `OpFunctionParameter` are mapped into function arguments and local variables (`[naga/src/front/spv/function.rs:28-113]()`). Control flow blocks (`OpLabel`) are processed via `BlockContext` structures (`[naga/src/front/spv/function.rs:120-156]()`). Entry points wrap internal functions to manage return statements cleanly (`[naga/src/front/spv/mod.rs:14-18]()`).

Row-major matrices are handled transparently: instead of native runtime support, `OpAccessChain` accesses on row-major matrices generate parallel expressions that load and transpose values dynamically (`[naga/src/front/spv/mod.rs:20-25]`).

### Image and Sampling Operations
Image queries, coordinate extraction, projection division, and sampling operations are implemented in `naga::front::spv::image` (`[naga/src/front/spv/image.rs:10-94]()`). The helper `extract_image_coordinates` separates texture coordinates from array layers and projection components (`[naga/src/front/spv/image.rs:66-178]()`).

```
| Operation Type   | SPIR-V Instruction Focus        | Naga IR Mapping                          |
|------------------|---------------------------------|------------------------------------------|
| Sampled Image    | `OpSampledImage`, `OpImage`     | `Expression::SampledImage`               |
| Texture Sample   | `OpImageSample*`                | `Expression::ImageSample`                |
| Image Fetch      | `OpImageFetch`                  | `Expression::ImageFetch`                 |
| Coordinate Ext.  | `OpAccessChain`                 | `Expression::AccessIndex` / `Compose`    |
```
*Sources: `[naga/src/front/spv/image.rs:10-182]()`*

---

## 2. GLSL Frontend Architecture

The GLSL frontend parses human-readable GLSL source text, processing preprocessor directives, maintaining symbol tables, and building high-level intermediate expressions (`HirExpr`) that lower into Naga IR statements (`[naga/src/front/glsl/context.rs:47-87]()`, `[naga/src/front/glsl/parser.rs:24-38]()`).

### Parsing, Context, and Expressions
The parser (`ParsingContext`) manages token streams, lookaheads, backtracking, and external declarations (`[naga/src/front/glsl/parser.rs:24-116]()`). Context management (`Context`) tracks expressions, local variables, function arguments, parameter metadata, typifiers, and statement emission blocks (`[naga/src/front/glsl/context.rs:47-87]()`).

```mermaid
graph TD
  A["GLSL Source / Lexer\nnaga::front::glsl::lex::Lexer"] --> B["ParsingContext\nnaga::front::glsl::ParsingContext"]
  B --> C["External Declarations\nnaga::front::glsl::ParsingContext::parse_external_declaration"]
  C --> D["Context Execution\nnaga::front::glsl::Context"]
  D --> E["Typifier & Emitter\nnaga::front::Typifier / Emitter"]
  E --> F["Naga Module IR\ncrate::Module"]

  subgraph "Code Entities"
    B
    C
    D
    E
    F
  end
```
*Sources: `[naga/src/front/glsl/context.rs:47-127]()`, `[naga/src/front/glsl/parser.rs:24-183]()`*

### Expressions and Position Tracking
During parsing and lowering, expressions are categorized by position (`ExprPos`), which differentiates left-hand side assignment targets, right-hand side values, and array access bases (`[naga/src/front/glsl/context.rs:19-45]()`). Type constructors handle scalar conversions, vector resizing, matrix construction, and struct/array composition (`[naga/src/front/glsl/functions.rs:34-187]()`).

### Built-in Injection
GLSL built-in functions (such as texture sampling variants, mathematical functions, and derivatives) are not loaded upfront to avoid startup overhead; instead, they are lazily injected via `inject_builtin` (`[naga/src/front/glsl/builtins.rs:78-101]()`). Texture variations (proj, offset, shadow, level type) are dynamically instantiated to match standard GLSL overloads (`[naga/src/front/glsl/builtins.rs:102-177]()`).

---

## 3. Fuzzing Targets

To ensure robustness against malformed or malicious shader inputs, Naga maintains dedicated fuzzing targets for its frontends under the `naga/fuzz/` directory.

| Fuzz Target File | Target Frontend / Component | Description |
|------------------|-----------------------------|-------------|
| `naga/fuzz/fuzz_targets/spv_parser.rs` | SPIR-V Parser (`naga::front::spv`) | Feeds arbitrary byte streams into `naga::front::spv::parse_u8_slice` to verify safety against panics. |
| `naga/fuzz/fuzz_targets/glsl_parser.rs` | GLSL Parser (`naga::front::glsl`) | Feeds arbitrary text streams into GLSL frontend parsing routines. |
| `naga/fuzz/fuzz_targets/wgsl_parser.rs` | WGSL Parser (`naga::front::wgsl`) | Validates WGSL text parsing resilience. |
| `naga/fuzz/fuzz_targets/ir.rs` | Naga IR Validation | Direct mutation and validation of Naga module IR structures. |

*Sources: `[naga/fuzz/build.rs:1-7]()`*

---

