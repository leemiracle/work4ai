<!-- source: DeepWiki mcp.deepwiki.com · repo bkaradzic/bgfx · extra page Shader Toolchain Dependencies · fetched 2026-11-12 -->

# 4.1.1 Shader Toolchain Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- 3rdparty/glslang/SPIRV/GlslangToSpv.cpp
- 3rdparty/glslang/SPIRV/SpvBuilder.cpp
- 3rdparty/glslang/SPIRV/SpvBuilder.h
- 3rdparty/glslang/SPIRV/SpvTools.cpp
- 3rdparty/glslang/SPIRV/doc.cpp
- 3rdparty/glslang/StandAlone/StandAlone.cpp
- 3rdparty/glslang/glslang/CInterface/glslang_c_interface.cpp
- 3rdparty/glslang/glslang/Include/Types.h
- 3rdparty/glslang/glslang/Include/glslang_c_interface.h
- 3rdparty/glslang/glslang/Include/glslang_c_shader_types.h
- 3rdparty/glslang/glslang/Include/intermediate.h
- 3rdparty/glslang/glslang/MachineIndependent/Initialize.cpp
- 3rdparty/glslang/glslang/MachineIndependent/Intermediate.cpp
- 3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp
- 3rdparty/glslang/glslang/MachineIndependent/ShaderLang.cpp
- 3rdparty/glslang/glslang/MachineIndependent/Versions.cpp
- 3rdparty/glslang/glslang/MachineIndependent/Versions.h
- 3rdparty/glslang/glslang/MachineIndependent/iomapper.cpp
- 3rdparty/glslang/glslang/MachineIndependent/linkValidate.cpp
- 3rdparty/glslang/glslang/MachineIndependent/localintermediate.h
- 3rdparty/glslang/glslang/Public/ShaderLang.h
- 3rdparty/spirv-cross/main.cpp
- 3rdparty/spirv-cross/spirv_common.hpp
- 3rdparty/spirv-cross/spirv_cross.cpp
- 3rdparty/spirv-cross/spirv_cross.hpp
- 3rdparty/spirv-cross/spirv_cross_c.cpp
- 3rdparty/spirv-cross/spirv_cross_c.h
- 3rdparty/spirv-cross/spirv_cross_parsed_ir.cpp
- 3rdparty/spirv-cross/spirv_cross_parsed_ir.hpp
- 3rdparty/spirv-cross/spirv_glsl.cpp
- 3rdparty/spirv-cross/spirv_glsl.hpp
- 3rdparty/spirv-cross/spirv_hlsl.cpp
- 3rdparty/spirv-cross/spirv_hlsl.hpp
- 3rdparty/spirv-cross/spirv_msl.cpp
- 3rdparty/spirv-cross/spirv_msl.hpp
- 3rdparty/spirv-cross/spirv_parser.cpp
- 3rdparty/spirv-headers/include/spirv/spir-v.xml
- 3rdparty/spirv-headers/include/spirv/unified1/DebugInfo.h
- 3rdparty/spirv-headers/include/spirv/unified1/NonSemanticShaderDebugInfo.h
- 3rdparty/spirv-headers/include/spirv/unified1/NonSemanticShaderDebugInfo100.h
- 3rdparty/spirv-headers/include/spirv/unified1/OpenCLDebugInfo100.h
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.debuginfo.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.glsl.std.450.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.nonsemantic.shader.debuginfo.100.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.nonsemantic.shader.debuginfo.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.opencl.debuginfo.100.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/extinst.opencl.std.100.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.core.grammar.json
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.h
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.hpp11
- 3rdparty/spirv-headers/include/spirv/unified1/spirv.json
- 3rdparty/spirv-tools/include/generated/build-version.inc
- 3rdparty/spirv-tools/include/generated/generators.inc
- 3rdparty/spirv-tools/include/spirv-tools/libspirv.h
- 3rdparty/spirv-tools/include/spirv-tools/optimizer.hpp
- 3rdparty/spirv-tools/source/opt/folding_rules.cpp
- 3rdparty/spirv-tools/source/opt/optimizer.cpp
- 3rdparty/spirv-tools/source/opt/passes.h
- 3rdparty/spirv-tools/source/val/validate_annotation.cpp
- 3rdparty/spirv-tools/source/val/validate_builtins.cpp
- 3rdparty/spirv-tools/source/val/validate_cfg.cpp
- 3rdparty/spirv-tools/source/val/validate_decorations.cpp
- 3rdparty/spirv-tools/source/val/validate_extensions.cpp
- 3rdparty/spirv-tools/source/val/validate_image.cpp
- 3rdparty/spirv-tools/source/val/validate_memory.cpp
- 3rdparty/spirv-tools/source/val/validate_type.cpp
- 3rdparty/spirv-tools/source/val/validation_state.cpp
- 3rdparty/spirv-tools/source/val/validation_state.h

</details>



This page details the vendored third-party shader toolchain integrated into the bgfx library, focusing specifically on the components used by the shader compiler tool `shaderc`. It covers the front-end GLSL/ HLSL parsing and SPIR-V generation by **glslang**, SPIR-V validation and optimization via **SPIRV-Tools**, shader cross-compilation performed by **SPIRV-Cross**, and the use of SPIR-V header definitions from the **SPIR-V Headers**. The goal is to explain the architecture and data flow between these components, the key classes or functions involved, and how `shaderc` drives this entire process.

---

## Introduction

bgfx includes a bespoke shader compilation pipeline powered by several external libraries bundled (vendored) into its `3rdparty` folder. These shader toolchain dependencies allow bgfx to process high-level shader languages (GLSL, HLSL, Metal Shading Language) and produce optimized, platform-specific binary shader blobs. 

The tool `shaderc` acts as a driver that:
- Takes GLSL or HLSL shader source inputs.
- Parses and converts them into SPIR-V intermediate representation using glslang.
- Applies validation and optimization passes to the SPIR-V binary via SPIRV-Tools.
- Uses SPIRV-Cross to cross-compile SPIR-V into various target shading languages, such as GLSL, HLSL, Metal Shading Language (MSL), or others.
- Outputs platform-conforming shader binary artifacts consumable by bgfx renderer backends.

Each tool serves a focused role enabling bgfx to support multiple platforms and shading languages in a unified and efficient way.

---

## Vendor Components Overview

### 1. glslang — Front-End GLSL/HLSL Parser and SPIR-V Generator

- **Purpose**: Converts GLSL or HLSL shader text into an intermediate representation known as SPIR-V.
- **Integration**: bgfx ships with a vendored copy of the official Khronos `glslang` repository.
- **Key Classes/Functions**:
  - The parsing and compilation logic is handled primarily inside `glslang/MachineIndependent/ParseHelper.cpp` and its related headers and implementations.
  - The entry point `shaderc` interfaces with glslang to parse and compile shader sources.
  - Compilation options and SPIR-V code generation are configured and triggered here.

`glslang` handles:
- Lexical analysis and parsing.
- Syntax and semantic checking.
- Resolution of shader language versions and profiles.
- Conversion of the high-level source into `TIntermediate` representation.
- Final emission of SPIR-V binary using `GlslangToSpv.cpp`.

### 2. SPIRV-Tools — SPIR-V Validator and Optimizer

- **Purpose**: Validates and applies optimization transformations on SPIR-V intermediate representation.
- **Integration**: bgfx uses headers and source files from SPIRV-Tools vendored in `3rdparty/spirv-tools`.
- **Key Functions**:
  - Optimizer passes and validation are invoked on the SPIR-V binary generated by glslang before further use.
  - The `source/opt/optimizer.cpp` and `source/val/validation_state.cpp` contain main optimizer and validator logic.
- This ensures SPIR-V complies fully with spec and is efficient, ensuring compatibility with shader cross-compilation.

### 3. SPIRV-Cross — Cross-Compiler from SPIR-V to Target Shading Languages

- **Purpose**: Translates the SPIR-V binary to various target shading languages, including:
  - GLSL (OpenGL / Vulkan GLSL)
  - HLSL (Direct3D)
  - MSL (Metal Shading Language)
  - Others (e.g., WebGPU / Dawn WGSL)
- **Integration**: Vendored under `3rdparty/spirv-cross` with variant backends implemented as subclasses of the core `Compiler` class.
- **Key Classes**:
  - `CompilerGLSL` — Emits GLSL code [3rdparty/spirv-cross/spirv_glsl.hpp](#)
  - `CompilerHLSL` — Emits HLSL code, specialized shader stage and resource binding management [3rdparty/spirv-cross/spirv_hlsl.cpp](#)
  - `CompilerMSL` — Handles Metal Shading Language cross-compilation and resource binding [3rdparty/spirv-cross/spirv_msl.cpp](#)
- This component reads SPIR-V and maps all bindings, variables, and instructions into idiomatic, platform-specific shaders.

### 4. SPIR-V Headers — Shared SPIR-V Specifications and Enumerations

- **Purpose**: Defines SPIR-V opcodes, enumerations, constants, and data structures used by both glslang and SPIRV-Tools/SPIRV-Cross.
- **Integration**: The Khronos SPIR-V headers are vendored under `3rdparty/spirv-headers/include/spirv/unified1`.
- These headers are key in defining the SPIR-V binary format, shader execution models, memory models, decorations, and stage definitions that the compiler and tools rely upon [{3rdparty/spirv-headers/include/spirv/unified1/spirv.core.grammar.json}(), {3rdparty/spirv-headers/include/spirv/unified1/spirv.h}()].

---

## Data Flow and Interaction in Shader Compilation Pipeline

The typical shader compilation pipeline flow driven by `shaderc` can be summarized in the following steps:

```mermaid
flowchart TD
  A[Shader Source: GLSL/HLSL] -->|Parsed| B[glslang Frontend]
  B -->|Generate SPIR-V IR| C[SPIR-V Binary]
  C -->|Validate & Optimize| D[SPIRV-Tools Optimizer/Validator]
  D -->|Produce Optimized SPIR-V| E[Optimized SPIR-V]
  E -->|Cross-Compile to Target| F[SPIRV-Cross Compiler]
  F -->|Generate Target Shader| G[Target Shader Code (GLSL, HLSL, MSL, WGSL)]
  G -->|Use in bgfx Renderer| H[Platform-specific Shader Binary]
```

- **A → B**: High-level text source is parsed by glslang producing an intermediate SPIR-V module.
- **B → C**: SPIR-V binary bytecode is emitted.
- **C → D**: SPIRV-Tools validates correctness and applies optional optimization passes.
- **D → E**: Returns validated and improved SPIR-V binary.
- **E → F**: SPIRV-Cross translates the SPIR-V into shading language syntax for target platform.
- **F → G**: The generated shader code is compiled and linked on the target API by bgfx.
  
Sources:  
- [3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp:42-106]()  
- [3rdparty/glslang/SPIRV/GlslangToSpv.cpp:38-144]()  
- [3rdparty/spirv-tools/source/opt/optimizer.cpp:1-100]()  
- [3rdparty/spirv-tools/source/val/validation_state.cpp:1-100]()  
- [3rdparty/spirv-cross/spirv_glsl.cpp:1-236]()  
- [3rdparty/spirv-cross/spirv_hlsl.cpp:1-230]()  
- [3rdparty/spirv-cross/spirv_msl.cpp:1-203]()  
- [3rdparty/spirv-headers/include/spirv/unified1/spirv.core.grammar.json:1-170]()  


---

## Key Code Entities and their Roles

### glslang Entities

- `TParseContext` : Core class building a parse tree of GLSL/HLSL source. Located in `glslang/MachineIndependent/ParseHelper.cpp`. Responsible for managing version, profile, and parsing state.

- `GlslangToSpv` : Module responsible for transforming the internal intermediate representation (IR) of the shader into SPIR-V binary format.

### SPIRV-Tools Entities

- `optimizer.cpp` : Contains classes and functions for applying optimization passes on SPIR-V modules, e.g., dead code elimination, fold constants.

- `validation_state.cpp` : Maintains state during SPIR-V validation ensuring all instructions and decorations comply with the SPIR-V spec.

### SPIRV-Cross Entities

- Base `Compiler` class: Abstract base defining the interface for all cross-compilers.

- `CompilerGLSL`: Translates SPIR-V into GLSL code, handling GLSL-specific quirks and extensions.

- `CompilerHLSL`: Translates SPIR-V into HLSL code, managing resource bindings and HLSL-specific features.

- `CompilerMSL`: For Metal Shading Language, manages resource mappings, interface variables formatting, and binding translations to Metal.

Example: The `CompilerMSL` class maintains resource binding mappings to translate descriptor sets and binding points to Metal argument buffer indices. It defines structs like `MSLShaderInterfaceVariable` and `MSLResourceBinding` for describing interface variables and resources by location, format, and stage. This logic is found in `spirv_msl.cpp` (lines 39-203) and its header `spirv_msl.hpp` (lines 25-182) and manages alignment and padding peculiarities of MSL [3rdparty/spirv-cross/spirv_msl.cpp:39-203](), [3rdparty/spirv-cross/spirv_msl.hpp:24-182]().

The SPIR-V headers define enums like `SpvSourceLanguage` and `SpvExecutionModel` used consistently by all tools to represent shader kinds and source languages, ensuring compatibility [3rdparty/spirv-headers/include/spirv/unified1/spirv.h:40-175]().

---

## `shaderc` Role in the Toolchain

`shaderc` is the command-line tool in bgfx responsible for driving the entire shader process pipeline:

- Ingests GLSL or HLSL source files.
- Uses glslang facilities to parse and produce initial SPIR-V.
- Hands SPIR-V bytecode to SPIRV-Tools for validation and optimization.
- Invokes SPIRV-Cross with configuration to cross-compile for the target backend (e.g., Vulkan, Metal, D3D).
- Outputs processed shader binaries (.bin or embedded header files) ready to be consumed by bgfx.

Through this chain, `shaderc` ensures that graphics applications using bgfx can target a wide array of platforms and APIs without worrying about shader source incompatibilities.

### Diagram: `shaderc` Driving Third-Party Components

```mermaid
graph LR
  SC[shaderc] -->|Parse| GLSLANG[glslang Parser]
  GLSLANG -->|SPIR-V IR| SPIRV_TOOLS[SPIRV-Tools Validator/Optimizer]
  SPIRV_TOOLS -->|Optimized SPIR-V| SPIRV_CROSS[SPIRV-Cross Cross-Compiler]
  SPIRV_CROSS -->|Target Language Shader| OUTPUT[Compiled Shader Output]

  classDef tool fill:#f9f9f9,stroke:#aaa,stroke-width:1px;
  class GLSLANG,SPIRV_TOOLS,SPIRV_CROSS tool;
```

Sources:  
- [3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp:42-106]()  
- [3rdparty/spirv-tools/source/opt/optimizer.cpp:1-100]()  
- [3rdparty/spirv-cross/spirv_cross.hpp]() (implicit in integration)  


---

## Detailed SPIRV-Cross Backend Example: Metal Shading Language

The Metal backend in SPIRV-Cross (`CompilerMSL`) is intricate due to Metal’s unique concepts such as argument buffers, resource binding remaps, shader variable rates, and padding for alignment.

- The `CompilerMSL` class (defined in `spirv_msl.hpp`) declares structures like:
  - `MSLShaderInterfaceVariable` — stores location, component count, format, builtin flag, and rate (per-vertex etc.)
  - `MSLResourceBinding` — holds stage, descriptor set, binding, base type, and mapped buffer/texture/sampler indices.

- Functions such as `add_msl_resource_binding()` manage mappings of SPIR-V descriptor sets/bindings to Metal argument buffers, coordinating padding to ensure consistent layout across shaders.

- It tracks used inputs/outputs by location to optimize declarations.

- The backend converts SPIR-V instructions and decorations into Metal shader syntax, preparing resource- and stage-specific pipeline configurations.

This backend is critical for supporting Mac/iOS GPU rendering, enabling bgfx to output efficient Metal shaders targeted via cross-compilation.

---

## Summary

bgfx’s shader compilation pipeline relies heavily on a cohesive toolchain:

| Component      | Role                                          | Location (examples)                            |
|----------------|-----------------------------------------------|-----------------------------------------------|
| glslang        | Parse GLSL/HLSL source, generate SPIR-V IR    | 3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp |
| SPIRV-Tools    | Validate and optimize SPIR-V                    | 3rdparty/spirv-tools/source/opt/optimizer.cpp and source/val/* |
| SPIRV-Cross    | Cross-compile SPIR-V to target shading languages | 3rdparty/spirv-cross/spirv_glsl.cpp, spirv_hlsl.cpp, spirv_msl.cpp |
| SPIR-V Headers | Define SPIR-V enums and instructions           | 3rdparty/spirv-headers/include/spirv/unified1/spirv.* |

`shaderc` orchestrates these tools to transform shader source code into platform/ API-compatible binary blobs, empowering bgfx’s multi-backend rendering capabilities.

---

Sources:  
- [3rdparty/spirv-cross/spirv_msl.cpp:1-203]()  
- [3rdparty/spirv-cross/spirv_hlsl.cpp:1-230]()  
- [3rdparty/spirv-cross/spirv_glsl.cpp:1-236]()  
- [3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp:42-106]()  
- [3rdparty/spirv-tools/source/opt/optimizer.cpp:1-100]()  
- [3rdparty/spirv-headers/include/spirv/unified1/spirv.h:40-175]()  

---

# Additional Diagram: Mapping of System Components to Code Entities

```mermaid
graph TB
  bgfx_shader_pipeline["bgfx Shader Pipeline"]
  shaderc["shaderc Tool"]

  glslang["glslang"]
  parseContext["TParseContext (ParseHelper.cpp)"]
  spvGen["SPIR-V Generation (GlslangToSpv.cpp)"]

  spirvTools["SPIRV-Tools"]
  optimizer["Optimizer (optimizer.cpp)"]
  validator["Validator (validation_state.cpp)"]

  spirvCross["SPIRV-Cross"]
  compilerGLSL["CompilerGLSL (spirv_glsl.cpp)"]
  compilerHLSL["CompilerHLSL (spirv_hlsl.cpp)"]
  compilerMSL["CompilerMSL (spirv_msl.cpp)"]

  spirvHeaders["SPIR-V Headers (spirv/unified1)"]

  shaderc --> glslang
  glslang --> parseContext
  glslang --> spvGen
  spvGen --> spirvTools

  spirvTools --> optimizer
  spirvTools --> validator
  optimizer --> spirvCross
  validator --> spirvCross

  spirvCross --> compilerGLSL
  spirvCross --> compilerHLSL
  spirvCross --> compilerMSL

  spirvCross --> spirvHeaders
  glslang --> spirvHeaders
  spirvTools --> spirvHeaders

  bgfx_shader_pipeline --> shaderc
```

This diagram bridges the tools and corresponding main code files representing these components inside the bgfx shader toolchain.

---

# Conclusion

The shader toolchain dependencies within bgfx provide a robust, multi-stage pipeline to compile and optimize shaders from multiple high-level shading languages into platform-specific binaries. 

Understanding this stack—from glslang to SPIRV-Tools to SPIRV-Cross—and their associated code modules is critical for contributing to or maintaining the bgfx shader compilation infrastructure and for extending shader support to new platforms or shader languages.

---

End of wiki page.

---

