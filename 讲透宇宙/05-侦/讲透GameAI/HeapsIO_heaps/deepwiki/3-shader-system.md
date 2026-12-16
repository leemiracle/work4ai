<!-- source: DeepWiki mcp.deepwiki.com · repo HeapsIO/heaps · page 3 Shader System · fetched 2026-11-12 -->

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/impl/RenderContext.hx
- h3d/shader/Buffers.hx
- hxsl/Ast.hx
- hxsl/Cache.hx
- hxsl/Checker.hx
- hxsl/Dce.hx
- hxsl/Eval.hx
- hxsl/Flatten.hx
- hxsl/GlslOut.hx
- hxsl/HlslOut.hx
- hxsl/Linker.hx
- hxsl/MacroParser.hx
- hxsl/Macros.hx
- hxsl/Printer.hx
- hxsl/RuntimeShader.hx
- hxsl/Serializer.hx
- hxsl/Shader.hx
- hxsl/SharedShader.hx
- hxsl/Splitter.hx
- hxsl/Types.hx

</details>



The Heaps Shader System is a sophisticated pipeline that transforms high-level shader code into platform-specific GLSL or HLSL. This system provides a unified shader programming interface that works across multiple rendering backends while optimizing shader code through various compilation passes.

## Shader Compilation Pipeline

The HXSL (Heaps Shader Language) system transforms high-level shader code into platform-specific GLSL or HLSL through a multi-stage compilation pipeline. Each stage is implemented as a separate class that processes the shader AST.

**Pipeline Architecture**

```mermaid
flowchart TD
    Input["Haxe Shader Source\n@:shader metadata"]
    Cache["hxsl.Cache\nCached RuntimeShader"]
    
    subgraph Compilation["Compilation Pipeline"]
        Parser["hxsl.MacroParser\nparseType(), parseExpr()"]
        Checker["hxsl.Checker\ncheck() -> ShaderData"]
        Linker["hxsl.Linker\nlink(Array<ShaderData>)"]
        Eval["hxsl.Eval\neval(ShaderData)"]
        Dce["hxsl.Dce\ndce(Array<ShaderData>)"]
        Splitter["hxsl.Splitter\nsplit(ShaderData)"]
        Flatten["hxsl.Flatten\nflatten(ShaderData, FunctionKind)"]
    end
    
    subgraph CodeGen["Code Generation"]
        GlslOut["hxsl.GlslOut\nrun(ShaderData) -> String"]
        HlslOut["hxsl.HlslOut\nrun(ShaderData) -> String"]
    end
    
    Output["Platform Shader Code\ncompiled by GPU driver"]
    
    Input --> Parser
    Parser --> Checker
    Checker --> Linker
    Linker --> Eval
    Eval --> Dce
    Dce --> Splitter
    Splitter --> Flatten
    Flatten --> GlslOut
    Flatten --> HlslOut
    GlslOut --> Cache
    HlslOut --> Cache
    Cache --> Output
```

Sources: [hxsl/Checker.hx:20-35](), [hxsl/Linker.hx:67-85](), [hxsl/Eval.hx:9-133](), [hxsl/Dce.hx:60-133](), [hxsl/Splitter.hx:18-213](), [hxsl/Flatten.hx:23-78](), [hxsl/GlslOut.hx:4-117](), [hxsl/HlslOut.hx:49-123]()

## AST Structure

The HXSL Abstract Syntax Tree (AST) is defined in [hxsl/Ast.hx]() and represents typed shader code. All compilation stages operate on this representation.

**Core AST Types**

```mermaid
classDiagram
    class ShaderData {
        +String name
        +Array~TVar~ vars
        +Array~TFunction~ funs
    }
    
    class TVar {
        +Int id
        +String name
        +Type type
        +VarKind kind
        +TVar parent
        +Array~VarQualifier~ qualifiers
    }
    
    class TFunction {
        +FunctionKind kind
        +TVar ref
        +Array~TVar~ args
        +Type ret
        +TExpr expr
    }
    
    class TExpr {
        +TExprDef e
        +Type t
        +Position p
    }
    
    class TExprDef {
        <<enumeration>>
        TVar(v)
        TConst(c)
        TBinop(op, e1, e2)
        TCall(e, args)
        TBlock(exprs)
        TSwiz(e, regs)
        ...
    }
    
    class Type {
        <<enumeration>>
        TVoid
        TInt, TBool, TFloat
        TVec(size, VecType)
        TMat2, TMat3, TMat4, TMat3x4
        TSampler(dim, isArray)
        TBuffer(t, size, kind)
        TStruct(vars)
        TArray(t, size)
    }
    
    class VarKind {
        <<enumeration>>
        Global
        Input
        Param
        Var
        Local
        Output
        Function
    }
    
    ShaderData --> "*" TVar
    ShaderData --> "*" TFunction
    TFunction --> TExpr
    TExpr --> TExprDef
    TExpr --> Type
    TVar --> Type
    TVar --> VarKind
```

**Key AST Properties**

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `ShaderData` | Root of compiled shader | `vars[]`, `funs[]` |
| `TVar` | Variable declaration | `id`, `type`, `kind`, `qualifiers` |
| `TFunction` | Function definition | `kind` (Vertex/Fragment/Main), `expr` |
| `TExpr` | Typed expression | `e` (definition), `t` (type), `p` (position) |
| `Type` | Type information | Variants for all shader types |
| `VarKind` | Variable classification | Determines data flow and storage |

Sources: [hxsl/Ast.hx:19-39](), [hxsl/Ast.hx:81-89](), [hxsl/Ast.hx:163-187](), [hxsl/Ast.hx:191-216](), [hxsl/Ast.hx:218-224](), [hxsl/Ast.hx:226-232]()

## Compilation Stages in Detail

For details on the multi-stage compilation process including parsing, type checking, and optimization passes, see [Shader Compilation](#3.1).

### 1. Macro Parsing and Type Checking

The system starts by parsing Haxe expressions into an untyped AST via `hxsl.MacroParser`. This is followed by `hxsl.Checker`, which resolves identifiers and ensures type safety.

- **Checker**: Resolves global functions like `sin`, `cos`, `texture`, and `mix` [hxsl/Checker.hx:41-160]().
- **Global Registry**: Built-in globals are initialized in `initGlobals` to provide type signatures for all shader operations [hxsl/Checker.hx:41-265]().

### 2. Shader Linking (Linker)

The `hxsl.Linker` class merges multiple shader modules into a single unified shader. It handles variable unification, ensuring that variables with the same name or qualifiers across different shader instances are correctly merged or kept unique [hxsl/Linker.hx:123-202]().

- **Variable Allocation**: The `allocVar` function manages the mapping between original shader variables and their merged counterparts in the linked output [hxsl/Linker.hx:123-202]().
- **Dependency Tracking**: It tracks reads and writes to variables to determine shader execution order and stage requirements [hxsl/Linker.hx:204-232]().

### 3. Optimization Passes

The pipeline includes several critical optimization passes:
- **Eval**: Performs constant substitution, unrolls loops, and inlines helper functions [hxsl/Eval.hx:9-13]().
- **DCE (Dead Code Elimination)**: Removes variables and expressions that do not contribute to the final shader output [hxsl/Dce.hx:60-133]().
- **Splitter**: Separates a unified shader into distinct vertex and fragment stages, creating varyings for inter-stage communication [hxsl/Splitter.hx:36-213]().
- **Flatten**: Flattens complex structures and arrays into `vec4` registers for optimal GPU packing [hxsl/Flatten.hx:38-78]().

Sources: [hxsl/Eval.hx:9-133](), [hxsl/Dce.hx:60-133](), [hxsl/Splitter.hx:36-213](), [hxsl/Flatten.hx:38-78]()

## Code Generation

The final stage translates the optimized HXSL AST into platform-specific code. For details on platform considerations and the shader cache, see [Code Generation](#3.2).

### GLSL Output (GlslOut)

The `hxsl.GlslOut` class generates GLSL code for OpenGL and WebGL. It handles version-specific syntax (e.g., `attribute` vs `in`) and provides fixes for specific hardware like Intel HD drivers [hxsl/GlslOut.hx:105-112]().

### HLSL Output (HlslOut)

The `hxsl.HlslOut` class generates HLSL for DirectX. It manages the separation of textures and samplers, and maps HXSL globals to HLSL equivalents like `lerp` for `mix` and `frac` for `fract` [hxsl/HlslOut.hx:57-91]().

Sources: [hxsl/GlslOut.hx:4-43](), [hxsl/HlslOut.hx:49-91]()

## Shader System Runtime

### Shared Shader Data

`hxsl.SharedShader` acts as a container for the original shader data and manages instances based on compile-time constants (`constBits`) [hxsl/SharedShader.hx:38-51]().

### Shader Cache

The `hxsl.Cache` class maintains a search map of linked shaders to avoid redundant compilation. It uses a `SearchMap` to quickly find existing `RuntimeShader` instances based on the combination of shaders being linked [hxsl/Cache.hx:71-91]().

**Runtime Linking Logic**

```mermaid
flowchart LR
    Shaders["hxsl.ShaderList"]
    Cache["hxsl.Cache"]
    Linker["hxsl.Linker"]
    Runtime["hxsl.RuntimeShader"]

    Shaders --> Cache
    Cache -- "Check SearchMap" --> CacheHit{Exists?}
    CacheHit -- "No" --> Linker
    Linker -- "Compile" --> Runtime
    CacheHit -- "Yes" --> Runtime
```

Sources: [hxsl/SharedShader.hx:38-84](), [hxsl/Cache.hx:32-69](), [hxsl/Cache.hx:218-238]()

---

