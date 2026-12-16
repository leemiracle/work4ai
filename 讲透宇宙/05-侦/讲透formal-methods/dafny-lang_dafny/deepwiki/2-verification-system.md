<!-- source: DeepWiki mcp.deepwiki.com · repo dafny-lang/dafny · page 2 Verification System · fetched 2026-11-19 -->

# Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs](Source/DafnyCore/Verifier/BoogieGenerator.BoogieFactory.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs](Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs](Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs](Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs](Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs](Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs](Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.Types.cs](Source/DafnyCore/Verifier/BoogieGenerator.Types.cs)
- [Source/DafnyCore/Verifier/BoogieGenerator.cs](Source/DafnyCore/Verifier/BoogieGenerator.cs)
- [Source/DafnyCore/Verifier/ProofObligationDescription.cs](Source/DafnyCore/Verifier/ProofObligationDescription.cs)

</details>



The Dafny verification system is responsible for translating Dafny programs into Boogie, an intermediate verification language, which is then processed by the Z3 SMT solver to verify that programs adhere to their specifications. This page describes the architecture and operation of this verification system, which is a core component of Dafny.

For details on specific sub-topics, see the child pages:
- [Parsing and Grammar](#2.1) — Dafny.atg grammar, Coco/R parser/scanner generation, AST structure, printer, formatter and binary syntax serialization
- [Module Resolution](#2.2) — Name resolution and type inference: PreTypeResolver, ModuleResolver, ProgramResolver, scopes and constraints
- [Type System](#2.3) — Value vs reference types, subset types, newtypes, type inference flows and the PreType system
- [Boogie Translation](#2.4) — How BoogieGenerator translates the typed AST into Boogie, including the prelude, proof obligations, decreases and fuel
- [Verification Pipeline](#2.5) — End-to-end verification flow via Compilation, CliCompilation, ExecutionEngine, result logging and proof dependencies
- [Rewriters and Auditing](#2.6) — AST rewriters (opaque members, auto-reveal, induction, linters), the auditor, and trigger selection
- [Counterexamples and Test Generation](#2.7) — Counterexample extraction from SMT models and the DafnyTestGeneration subsystem for automated test synthesis and coverage

## Verification Pipeline

The Dafny verification pipeline converts Dafny source code into verification conditions that can be checked by the Z3 SMT solver:

```mermaid
flowchart TD
    DafnySource["Dafny Source Code (.dfy)"] --> Parser
    Parser --> AST["Dafny AST"]
    AST --> Resolver["Name & Type Resolver"]
    Resolver --> ResolvedAST["Resolved AST"]
    ResolvedAST --> BoogieGenerator["BoogieGenerator"]
    BoogieGenerator --> BoogieProgram["Boogie Program (.bpl)"]
    BoogieProgram --> BoogieVerifier["Boogie Verifier"]
    BoogieVerifier --> Z3["Z3 SMT Solver"]
    Z3 --> VerificationResults["Verification Results"]
```

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:89-96](), [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](), [Source/DafnyCore/DafnyOptions.cs:882-887]()

## Key Components of the Verification System

### BoogieGenerator

The `BoogieGenerator` class is the core of the verification system, responsible for translating Dafny code into Boogie:

```mermaid
classDiagram
    class BoogieGenerator {
        +PredefinedDecls Predef
        +DafnyOptions Options
        +ProofDependencyManager proofDependencies
        +BoogieGenerator(ErrorReporter reporter, ProofDependencyManager depManager)
        +void SetReporter(ErrorReporter reporter)
        +void AddMethod_Top(MethodOrConstructor m, bool isByMethod, bool includeAllMethods)
        +void AddFunction_Top(Function f, bool includeAllMethods)
    }
    
    class ExpressionTranslator {
        +Boogie.Expr HeapExpr
    }
    
    class ProofObligationDescription {
        +string SuccessDescription
        +string FailureDescription
        +string ShortDescription
        +Expression GetAssertedExpr(DafnyOptions options)
    }
    
    BoogieGenerator --> ExpressionTranslator : uses
    BoogieGenerator --> ProofObligationDescription : generates
```

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs:30-145](), [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:14-180](), [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13-67]()

### Component Organization

The `BoogieGenerator` implementation is split across multiple source files under `Source/DafnyCore/Verifier/`, each handling different aspects of translation and verification:

| File | Purpose |
|------|---------|
| `BoogieGenerator.cs` | Core functionality and initialization [Source/DafnyCore/Verifier/BoogieGenerator.cs]() |
| `BoogieGenerator.ExpressionTranslator.cs` | Translation of Dafny expressions to Boogie [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs]() |
| `BoogieGenerator.Methods.cs` | Translation of methods and constructors [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs]() |
| `BoogieGenerator.Functions.cs` | Translation of functions and function axioms [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs]() |
| `BoogieGenerator.Fields.cs` | Translation of fields and field axioms [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs]() |
| `BoogieGenerator.Types.cs` | Translation of types and type axioms [Source/DafnyCore/Verifier/BoogieGenerator.Types.cs]() |
| `BoogieGenerator.ExpressionWellformed.cs` | Wellformedness checking for expressions [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs]() |
| `BoogieGenerator.Iterators.cs` | Translation of iterators [Source/DafnyCore/Verifier/BoogieGenerator.Iterators.cs]() |
| `BoogieGenerator.Extremes.cs` | Translation of least and greatest predicates [Source/DafnyCore/Verifier/BoogieGenerator.Extremes.cs]() |

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.Functions.cs](), [Source/DafnyCore/Verifier/BoogieGenerator.Fields.cs]()

## Translation Process

### Expression Translation

The `ExpressionTranslator` class converts Dafny expressions into equivalent Boogie expressions [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:13-143](). For details on how specific expressions and operators are lowered, see [Boogie Translation](#2.4).

### Method and Function Translation

Methods and functions are translated via `AddMethod_Top` and `AddFunction_Top` [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:84-87](), establishing verification scopes, fuel contexts, and generating appropriate Boogie procedures and axioms. For more details, see [Boogie Translation](#2.4) and [Verification Pipeline](#2.5).

### Wellformedness Checking

Before verifying a program, the system checks that expressions are well-formed via `CheckWellformedAndAssume` and `WFOptions` [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionWellformed.cs:38-153](), generating proof obligations for operations like division by zero or null dereferences.

## Proof Obligations

The verification system generates various proof obligations, represented by subclasses of `ProofObligationDescription` [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13-69](), such as `DivisorNonZero` [Source/DafnyCore/Verifier/ProofObligationDescription.cs:73-91]() and floating-point pre-conditions [Source/DafnyCore/Verifier/ProofObligationDescription.cs:93-164]().

Sources: [Source/DafnyCore/Verifier/ProofObligationDescription.cs:13-69]()

## Related Child Pages

- For grammar and parser details, see [Parsing and Grammar](#2.1).
- For module name resolution and scoping, see [Module Resolution](#2.2).
- For type rules and PreTypes, see [Type System](#2.3).
- For Boogie translation rules, prelude, and fuel, see [Boogie Translation](#2.4).
- For the end-to-end execution engine, see [Verification Pipeline](#2.5).
- For AST rewriters and trigger selection, see [Rewriters and Auditing](#2.6).
- For counterexample extraction and test generation, see [Counterexamples and Test Generation](#2.7).

Sources: [Source/DafnyCore/Verifier/BoogieGenerator.cs]()

---

