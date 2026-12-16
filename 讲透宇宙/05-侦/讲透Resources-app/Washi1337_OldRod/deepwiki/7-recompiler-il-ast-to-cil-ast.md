<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 7 Recompiler: IL AST to CIL AST · fetched 2026-11-16 -->

# Recompiler: IL AST to CIL AST

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/OldRod.Core.csproj](src/OldRod.Core/OldRod.Core.csproj)
- [src/OldRod.Core/Recompiler/ILToCilRecompiler.cs](src/OldRod.Core/Recompiler/ILToCilRecompiler.cs)
- [src/OldRod.Core/Recompiler/RecompilerService.cs](src/OldRod.Core/Recompiler/RecompilerService.cs)

</details>



## Purpose and Scope

This page provides a high-level overview of the recompilation layer in OldRod, which translates the high-level IL Abstract Syntax Tree (IL AST) into a Common Intermediate Language Abstract Syntax Tree (CIL AST). This phase bridges OldRod's internal virtual machine architecture model and standard .NET CIL instructions, applying necessary type system transforms and optimizations along the way.

As a parent page, this section summarizes the sub-components and links to child pages for deep technical details.

---

## Architecture Overview

The translation process is orchestrated by `ILToCilRecompiler`, which accepts an `ILCompilationUnit`, visits its control flow graph and nodes, and applies a series of passes and transformations to yield a `CilCompilationUnit` [src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:33-76]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IL AST Compilation Unit"] --> B["ILToCilRecompiler Visitor"]
        B --> C["CIL AST Transformation Pipeline"]
        C --> D["Final CilCompilationUnit"]
    end
    subgraph "CodeEntitySpace"
        A1["ILCompilationUnit\nOldRod.Core.Ast.IL"] --> B1["ILToCilRecompiler\nsrc/OldRod.Core/Recompiler/ILToCilRecompiler.cs"]
        B1 --> C1["ICilAstTransform\nsrc/OldRod.Core/Recompiler/Transform/"]
        C1 --> D1["CilCompilationUnit\nOldRod.Core.Ast.Cil"]
    end
    A -.-> A1
    B -.-> B1
    C -.-> C1
    D -.-> D1
```
*Figure 7.1: High-level mapping of the IL-to-CIL AST recompiler flow.*

Sources: `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:33-76`

---

## Recompiler Service and Dispatch Context

To convert individual IL instructions and virtual calls into corresponding CIL structures, OldRod relies on lookup registries. The `RecompilerService` initializes static dispatch tables (`OpCodeRecompilers` and `VCallRecompilers`) mapping `ILCode` and `VMCalls` enums to concrete recompiler implementations [src/OldRod.Core/Recompiler/RecompilerService.cs:26-38](). The `RecompilerContext` class maintains state across the recompilation process, such as method signatures, target modules, parameters, variables, and the virtual machine flag variable (`FL`).

For details, see [RecompilerService and Context](#7.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Opcode Lookup"] --> B["IOpCodeRecompiler Instances"]
        C["VCall Lookup"] --> D["IVCallRecompiler Instances"]
    end
    subgraph "CodeEntitySpace"
        A --> A2["RecompilerService.OpCodeRecompilers\nsrc/OldRod.Core/Recompiler/RecompilerService.cs"]
        A2 --> B2["NopRecompiler / PushRecompiler / SimpleOpCodeRecompiler"]
        C --> C2["RecompilerService.VCallRecompilers\nsrc/OldRod.Core/Recompiler/RecompilerService.cs"]
        C2 --> D2["IVCallRecompiler Implementations"]
    end
```
*Figure 7.2: Dispatch registry structure for opcodes and virtual calls.*

Sources: `src/OldRod.Core/Recompiler/RecompilerService.cs:26-151`, `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:41-46`

---

## Opcode and VCall Recompilers

Virtual machine opcodes and VCall instructions require specialized translation rules into standard .NET CIL AST nodes:
- **Opcode Recompilers**: Handle stack pushes, arithmetic (`ADD`, `SUB`, `MUL`, `DIV`), bitwise operations, comparisons, conditional jumps, and indirect loads/stores (`lind`/`sind`) [src/OldRod.Core/Recompiler/RecompilerService.cs:40-151](). For details, see [Opcode Recompilers](#7.2).
- **VCall Recompilers**: Handle complex VM service calls such as object boxing/unboxing (`BOX`/`UNBOX`), type casting (`CAST`), external environment calls (`ECALL`), field accesses (`LDFLD`/`STFLD`), method tokens (`LDFTN`, `TOKEN`), array sizing (`SIZEOF`), exception throwing (`THROW`), and local allocations (`LOCALLOC`). For details, see [VCall Recompilers](#7.3).

Sources: `src/OldRod.Core/Recompiler/RecompilerService.cs:40-151`

---

## Type Inference and CIL AST Transforms

Once the initial CIL AST is generated, OldRod executes a modular pipeline of AST transformations (`ICilAstTransform`) to refine types, simplify array accesses, insert conversions, and minimize unnecessary boxing operations [src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:78-97]().

```csharp
var transforms = new ICilAstTransform[]
{
    new TypeInference(),
    new ArrayAccessTransform(),
    new TypeConversionInsertion(),
    new BoxMinimizer(), 
};
```
*[src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:80-86]*

For details on the mechanics of type propagation, helpers, and individual transforms, see [Type Inference and CIL AST Transforms](#7.4).

Sources: `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:78-97`

---

## CIL AST Node Model

The output of the recompilation and transformation pipeline is represented by the CIL AST node hierarchy. This includes compilation units (`CilCompilationUnit`), control blocks, expressions, statements, local variables, parameters, and special constructs like `CilUnboxToVmExpression` along with dedicated visitors and formatters.

For details, see [CIL AST Node Model](#7.5).

Sources: `src/OldRod.Core/Recompiler/ILToCilRecompiler.cs:33-175`

---

