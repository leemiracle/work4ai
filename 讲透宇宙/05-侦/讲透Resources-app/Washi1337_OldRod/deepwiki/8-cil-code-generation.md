<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/OldRod · page 8 CIL Code Generation · fetched 2026-11-16 -->

# CIL Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/OldRod.Core/CodeGen/CilCodeGenerator.cs](src/OldRod.Core/CodeGen/CilCodeGenerator.cs)
- [src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs](src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs)
- [src/OldRod.Core/CodeGen/CodeGenerationContext.cs](src/OldRod.Core/CodeGen/CodeGenerationContext.cs)

</details>



## Purpose and Scope

The CIL Code Generation phase represents the final compilation step in OldRod's devirtualisation pipeline. It takes the lowered and optimized CIL Abstract Syntax Tree (`CilCompilationUnit`) produced by the CIL AST transform pipeline and emits valid, executable Common Intermediate Language (CIL) instructions, local variable declarations, and exception handlers into an AsmResolver `CilMethodBody`.

This page provides a high-level overview of how the code generator translates AST structures into physical method bodies. Detailed technical mechanics are delegated to the following child pages:
- **Method Body Generation** ([Method Body Generation](#8.1)) — Covers `CilMethodBodyGenerator`, the `CilCodeGenerator` visitor, variable binding, validation, and exception handler reconstruction.
- **Block Linearisation** ([Block Linearisation](#8.2)) — Covers block abstractions (`Block`, `BasicBlock`, `ScopeBlock`, `ExceptionHandlerBlock`), `BlockGenerator`, and the topological sorter.
- **VM Flag Emulation Helpers** ([VM Flag Emulation Helpers](#8.3)) — Covers the `VmHelper` runtime class, `VmHelperGenerator` injection, and `UpdateFL` flag-affecting expression emission.

---

## Architecture and Pipeline Overview

The process of emitting CIL code is orchestrated by `CilMethodBodyGenerator`, which instantiates a `CodeGenerationContext` and drives the `CilCodeGenerator` visitor over a `CilCompilationUnit`.

```mermaid
graph TD
    subgraph "Natural Language to Code Space"
        A["CompilationUnit"] -->|"CilMethodBodyGenerator.Compile"| B["CilMethodBody"]
        B -->|"Visitor Pattern"| C["CilCodeGenerator"]
        C -->|"Block Linearisation"| D["BlockGenerator"]
        C -->|"Context Management"| E["CodeGenerationContext"]
        E -->|"Flag Emulation"| F["UpdateFL"]
    end
```
*Diagram 1: High-level compilation flow from compilation unit to physical method body.*

Sources: `src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:26-88`, `src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-68`, `src/OldRod.Core/CodeGen/CodeGenerationContext.cs:30-52`

---

## 1. Method Body Compilation & Visitor Dispatch

The entry point for generating method code is `CilMethodBodyGenerator.Compile`, which coordinates the setup of the target method body, local variables, and exception handler validation [src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:49-88](). 

The traversal is implemented by `CilCodeGenerator`, which implements `ICilAstVisitor<IList<CilInstruction>>` [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-36](). It binds AST variables to physical local variables and parameters, generates linear instruction sequences via block generation, and reconstructs structured exception handlers from control flow subgraphs [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:54-68]().

For deep technical details on visitor implementation, variable binding rules, and exception handler mapping, see [Method Body Generation](#8.1).

```mermaid
graph TD
    CMBG["CilMethodBodyGenerator"] --> CCG["CilCodeGenerator"]
    CCG -->|BindVariables| CCX["CodeGenerationContext"]
    CCG -->|GenerateInstructions| BG["BlockGenerator"]
    CCG -->|CreateExceptionHandlers| EH["CilExceptionHandler"]
```
*Diagram 2: Method body generation components.*

Sources: `src/OldRod.Core/CodeGen/CilMethodBodyGenerator.cs:49-88`, `src/OldRod.Core/CodeGen/CilCodeGenerator.cs:35-68`

---

## 2. Block Linearisation and Control Flow

CIL bytecode requires a linear sequence of instructions with explicit branch targets, whereas the CIL AST represents control flow as graphs and structured control flow nodes. 

`CilCodeGenerator` delegates the conversion of control flow graphs into linear instruction lists to `BlockGenerator` and related block abstractions [src/OldRod.Core/CodeGen/CilCodeGenerator.cs:93-96](). Blocks are classified into basic blocks, scope blocks, and exception handler blocks, which are then topologically sorted and flattened.

For detailed information on block hierarchy, structuring algorithms, and label resolution, see [Block Linearisation](#8.2).

Sources: `src/OldRod.Core/CodeGen/CilCodeGenerator.cs:90-102`

---

## 3. VM Flag Emulation and Helper Injection

KoiVM executes arithmetic and logical operations that update CPU-like flags (such as carry, zero, overflow, and sign). Because native CIL instructions do not expose individual processor flags directly, OldRod emulates these flags using helper methods injected into the target module.

The `CodeGenerationContext` class provides emission helpers like `BuildFlagAffectingExpression32` which invoke the `UpdateFL` method on the injected `VmHelper` class [src/OldRod.Core/CodeGen/CodeGenerationContext.cs:116-184]().

For detailed information on the runtime helper class structure, cloning logic, and flag emission routines, see [VM Flag Emulation Helpers](#8.3).

Sources: `src/OldRod.Core/CodeGen/CodeGenerationContext.cs:116-214`

---

