<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · page 4 Shader Compilation · fetched 2026-11-18 -->

# Shader Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [naga/src/back/glsl/features.rs](naga/src/back/glsl/features.rs)
- [naga/src/back/glsl/mod.rs](naga/src/back/glsl/mod.rs)
- [naga/src/back/hlsl/writer.rs](naga/src/back/hlsl/writer.rs)
- [naga/src/back/msl/writer.rs](naga/src/back/msl/writer.rs)
- [naga/src/back/spv/block.rs](naga/src/back/spv/block.rs)
- [naga/src/back/spv/image.rs](naga/src/back/spv/image.rs)
- [naga/src/back/spv/index.rs](naga/src/back/spv/index.rs)
- [naga/src/back/spv/mod.rs](naga/src/back/spv/mod.rs)
- [naga/src/back/spv/subgroup.rs](naga/src/back/spv/subgroup.rs)
- [naga/src/back/spv/writer.rs](naga/src/back/spv/writer.rs)
- [naga/src/back/wgsl/writer.rs](naga/src/back/wgsl/writer.rs)
- [naga/src/diagnostic_filter.rs](naga/src/diagnostic_filter.rs)
- [naga/src/front/wgsl/error.rs](naga/src/front/wgsl/error.rs)
- [naga/src/front/wgsl/lower/construction.rs](naga/src/front/wgsl/lower/construction.rs)
- [naga/src/front/wgsl/lower/conversion.rs](naga/src/front/wgsl/lower/conversion.rs)
- [naga/src/front/wgsl/lower/mod.rs](naga/src/front/wgsl/lower/mod.rs)
- [naga/src/front/wgsl/mod.rs](naga/src/front/wgsl/mod.rs)
- [naga/src/front/wgsl/parse/ast.rs](naga/src/front/wgsl/parse/ast.rs)
- [naga/src/front/wgsl/parse/directive/enable_extension.rs](naga/src/front/wgsl/parse/directive/enable_extension.rs)
- [naga/src/front/wgsl/parse/lexer.rs](naga/src/front/wgsl/parse/lexer.rs)
- [naga/src/front/wgsl/parse/mod.rs](naga/src/front/wgsl/parse/mod.rs)
- [naga/src/front/wgsl/tests.rs](naga/src/front/wgsl/tests.rs)
- [naga/src/lib.rs](naga/src/lib.rs)
- [naga/src/proc/constant_evaluator.rs](naga/src/proc/constant_evaluator.rs)
- [naga/src/proc/index.rs](naga/src/proc/index.rs)
- [naga/src/proc/mod.rs](naga/src/proc/mod.rs)
- [naga/src/proc/type_methods.rs](naga/src/proc/type_methods.rs)
- [naga/src/valid/compose.rs](naga/src/valid/compose.rs)
- [naga/src/valid/expression.rs](naga/src/valid/expression.rs)
- [naga/tests/naga/validation.rs](naga/tests/naga/validation.rs)
- [naga/tests/naga/wgsl_errors.rs](naga/tests/naga/wgsl_errors.rs)

</details>



This page introduces `naga`, the shader compiler and validator used by wgpu. It covers the supported shader languages, the high-level compilation pipeline, and how naga integrates with `wgpu-core` during pipeline creation. 

For architectural detail on the IR and internal pipeline, see [Naga Architecture](#4.1). For the WGSL frontend specifically, see [WGSL Frontend](#4.2). For backend translation details, see [Shader Translation](#4.3). For validation internals, see [Shader Validation](#4.4). For CLI tooling and CI validation, see [Shader Tools](#4.5).

---

## What naga does

`naga` is a pure-Rust, `no_std`-compatible shader compilation and validation library. It provides parsing of various shader source languages into a unified intermediate representation (`ir::Module`), validation of this IR against WebGPU and language specifications via `valid::Validator`, and translation into native target shading languages using backend `Writer` implementations [naga/src/lib.rs:1-60]().

It serves as the single chokepoint through which all shader code passes in wgpu, ensuring safety, portability, and correct resource layout translation across disparate graphics APIs.

Sources: [naga/src/lib.rs:1-60]()

---

## Supported Languages

The set of active frontends and backends is controlled by Cargo feature flags on the `naga` crate. The compiler supports multiple input formats and can emit code for multiple target environments.

| Direction | Language | Feature flag | Key module |
|-----------|----------|--------------|------------|
| **Frontend** | WGSL | `wgsl-in` | `naga::front::wgsl` |
| **Frontend** | SPIR-V | `spv-in` | `naga::front::spv` |
| **Frontend** | GLSL | `glsl-in` | `naga::front::glsl` |
| **Backend** | SPIR-V | `spv-out` | `naga::back::spv` |
| **Backend** | MSL | `msl-out` | `naga::back::msl` |
| **Backend** | HLSL | `hlsl-out` | `naga::back::hlsl` |
| **Backend** | GLSL | `glsl-out` | `naga::back::glsl` |
| **Backend** | WGSL | `wgsl-out` | `naga::back::wgsl` |

Sources: [naga/src/lib.rs:11-13](), [naga/src/back/wgsl/writer.rs:9-20](), [naga/src/back/msl/writer.rs:16-34](), [naga/src/back/hlsl/writer.rs:11-25](), [naga/src/back/glsl/mod.rs:46-48]()

---

## High-Level Pipeline

All shader inputs follow a standardized three-phase path: parsing into IR, structural and semantic validation, and backend translation. 

**Naga Compilation Pipeline Integration**
```mermaid
flowchart LR
  WGSL["WGSL source"]
  SPIRVIN["SPIR-V binary"]
  GLSLIN["GLSL source"]

  subgraph "naga"
    FW["front::wgsl::parse_str"]
    FS["front::spv::Frontend"]
    FG["front::glsl::Frontend"]
  end

  IR["ir::Module"]

  subgraph "validation and backends"
    VAL["valid::Validator::validate"]
    BSP["back::spv::Writer"]
    BMS["back::msl::Writer"]
    BHL["back::hlsl::Writer"]
    BGL["back::glsl::Writer"]
    BWG["back::wgsl::Writer"]
  end

  SPIRVOUT["SPIR-V binary"]
  MSLOUT["MSL source"]
  HLSLOUT["HLSL source"]
  GLSLOUT["GLSL source"]
  WGSLOUT["WGSL source"]

  WGSL --> FW --> IR
  SPIRVIN --> FS --> IR
  GLSLIN --> FG --> IR
  IR --> VAL --> BSP --> SPIRVOUT
  VAL --> BMS --> MSLOUT
  VAL --> BHL --> HLSLOUT
  VAL --> BGL --> GLSLOUT
  VAL --> BWG --> WGSLOUT
```
Sources: [naga/src/lib.rs:13-66](), [naga/src/back/spv/writer.rs:68-124](), [naga/src/back/msl/writer.rs:189-200](), [naga/src/back/hlsl/writer.rs:154-172](), [naga/src/back/wgsl/writer.rs:142-160]()

---

## The Intermediate Representation: `naga::Module`

The central data structure is `ir::Module`. Every frontend produces a `Module` and every backend consumes one. It holds arenas for types, constants, global variables, and functions to ensure memory safety and efficient lookup.

**Module IR Data Structures**
```mermaid
classDiagram
  class Module["ir::Module"] {
    +UniqueArena~Type~ types
    +Arena~Constant~ constants
    +Arena~Override~ overrides
    +Arena~GlobalVariable~ global_variables
    +Arena~Function~ functions
    +Vec~EntryPoint~ entry_points
    +Arena~Expression~ global_expressions
  }
  class Function["ir::Function"] {
    +Vec~FunctionArgument~ arguments
    +Option~FunctionResult~ result
    +Arena~LocalVariable~ local_variables
    +Arena~Expression~ expressions
    +Block body
  }
  class EntryPoint["ir::EntryPoint"] {
    +ShaderStage stage
    +String name
    +Function function
    +u32[3] workgroup_size
  }
  class Type["ir::Type"] {
    +Option~String~ name
    +TypeInner inner
  }
  class Expression["ir::Expression"] {
    <<enum>>
  }

  Module --> Function
  Module --> EntryPoint
  Module --> Type
  EntryPoint --> Function
  Function --> Expression
```
Sources: [naga/src/lib.rs:125-135](), [naga/src/front/wgsl/lower/mod.rs:101-109](), [naga/src/front/wgsl/lower/mod.rs:185-189]()

---

## Child Pages

For more detailed information on specific subsystems of Naga, refer to the following child pages:

- **[Naga Architecture](#4.1)** — Describe naga's overall architecture: the Module IR, arenas and handles, frontend/backend pipeline, module compaction, spans/errors, naga-types and wgpu-naga-bridge integration.
- **[WGSL Frontend](#4.2)** — Document the WGSL frontend: Lexer, Parser/ast::TranslationUnit, Lowerer contexts, conversions and construction, enable extensions, diagnostic filters, constant evaluation, and ParseError reporting.
- **[Shader Translation](#4.3)** — Document naga's backends: the Writer pattern across MSL, HLSL, GLSL, SPIR-V, WGSL and DOT; pipeline constants/override processing; namer and keyword lists; backend-specific concerns.
- **[Shader Validation](#4.4)** — Document naga validation: Validator, ValidationFlags, Capabilities, ModuleInfo, the analyzer (uniformity, global usage), type/expression/function/interface/handle validation and error types.
- **[Shader Tools](#4.5)** — Document the naga-cli tool and the naga-xtask validation system used in CI with external validators (spirv-val, xcrun, glslangValidator, dxc/fxc), plus snapshot test outputs.

Sources: [naga/src/lib.rs:1-100]()

---

