<!-- source: DeepWiki mcp.deepwiki.com · repo dafny-lang/dafny · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/DafnyCore/AST/Cloner.cs](Source/DafnyCore/AST/Cloner.cs)
- [Source/DafnyCore/AST/Substituter.cs](Source/DafnyCore/AST/Substituter.cs)
- [Source/DafnyCore/AST/Types/Types.cs](Source/DafnyCore/AST/Types/Types.cs)
- [Source/DafnyCore/Dafny.atg](Source/DafnyCore/Dafny.atg)
- [Source/DafnyCore/Resolver/ModuleResolver.cs](Source/DafnyCore/Resolver/ModuleResolver.cs)
- [Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs](Source/DafnyCore/Resolver/NameResolutionAndTypeInference/NameResolutionAndTypeInference.cs)
- [Source/DafnyCore/Resolver/PreType/PreType.cs](Source/DafnyCore/Resolver/PreType/PreType.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs](Source/DafnyCore/Resolver/PreType/PreTypeAdvice.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs](Source/DafnyCore/Resolver/PreType/PreTypeConstraints.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Expressions.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.Statements.cs)
- [Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs](Source/DafnyCore/Resolver/PreType/PreTypeResolve.cs)
- [Source/DafnyCore/Rewriters/RefinementTransformer.cs](Source/DafnyCore/Rewriters/RefinementTransformer.cs)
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
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy)
- [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect](Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect)
- [docs/DafnyRef/Attributes.md](docs/DafnyRef/Attributes.md)
- [docs/DafnyRef/DafnyRef.md](docs/DafnyRef/DafnyRef.md)
- [docs/DafnyRef/Expressions.md](docs/DafnyRef/Expressions.md)
- [docs/DafnyRef/Grammar.md](docs/DafnyRef/Grammar.md)
- [docs/DafnyRef/GrammarDetails.md](docs/DafnyRef/GrammarDetails.md)
- [docs/DafnyRef/Introduction.md](docs/DafnyRef/Introduction.md)
- [docs/DafnyRef/Modules.md](docs/DafnyRef/Modules.md)
- [docs/DafnyRef/Programs.md](docs/DafnyRef/Programs.md)
- [docs/DafnyRef/Refinement.md](docs/DafnyRef/Refinement.md)
- [docs/DafnyRef/Specifications.md](docs/DafnyRef/Specifications.md)
- [docs/DafnyRef/Statements.md](docs/DafnyRef/Statements.md)
- [docs/DafnyRef/SyntaxTests.md](docs/DafnyRef/SyntaxTests.md)
- [docs/DafnyRef/Topics.md](docs/DafnyRef/Topics.md)
- [docs/DafnyRef/Types.md](docs/DafnyRef/Types.md)
- [docs/DafnyRef/UserGuide.md](docs/DafnyRef/UserGuide.md)

</details>



This page provides technical definitions for Dafny-specific terms, jargon, abbreviations, and architectural domain concepts encountered throughout the Dafny compiler, verifier, language server, and reference manual.

## Core Concepts and Jargon

### Ghost Code and Ghost Variables
Code, variables, functions, and methods annotated with the `ghost` keyword that are used exclusively for program specification, invariants, and formal verification. Ghost entities are completely erased prior to code generation and do not exist in compiled target executables.
Sources: `docs/DafnyRef/Introduction.md` [docs/DafnyRef/UserGuide.md:1-20]()

### Dynamic Frames
A formal verification methodology used in Dafny for reasoning about mutable heap allocations and state modification without relying on strict object ownership hierarchies. Frame expressions specify which memory locations a method may `reads` or `modifies` (`Repr`).
Sources: `docs/DafnyRef/Attributes.md:38-44` [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:18-32]()

### PreType and PreType Resolution (`PreType`)
An intermediate constraint-based typing system used during the early phases of name and type resolution before strict type-checking is finalized. `PreType` variables collect type constraints which are later solved to infer omitted type arguments or local variable types.
Sources: `Source/DafnyCore/Resolver/ModuleResolver.cs:47-48` [docs/DafnyRef/Topics.md:43-55]()

### Dafny Output Object (`.doo`)
A binary-serialized, pre-verified library artifact introduced in Dafny 4.1. A `.doo` file packages verified module signatures and metadata, allowing separate compilation and reuse without requiring re-verification of the underlying source files (`.dfy`).
Sources: `docs/DafnyRef/UserGuide.md:105-122` [docs/DafnyRef/UserGuide.md:105-118]()

### DAST (Dafny Abstract Syntax Tree / Code Generation IR)
The intermediate representation used by the code generation subsystem (`SinglePassCodeGenerator`) to abstract target-independent program structures before emitting code for backends like C#, Go, Java, or JavaScript.
Sources: `docs/DafnyRef/UserGuide.md:13-19` [Source/DafnyCore/Verifier/BoogieGenerator.cs:47-65]()

### RAST (Rust AST Pipeline)
The specialized internal syntax tree and code generation pipeline used specifically by the Dafny-written Rust backend to translate Dafny constructs into idiomatic Rust code.
Sources: `docs/DafnyRef/UserGuide.md:13-20` [Source/DafnyCore/Verifier/BoogieGenerator.Methods.cs:13-42]()

### Lit Tests (`LitTests`)
The file-based integration testing framework utilized in the Dafny test suite. Lit tests pair `.dfy` source files with `.expect` output files to validate compiler, verifier, and CLI behavior against expected standard output and error messages.
Sources: `Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy` [Source/IntegrationTests/TestFiles/LitTests/LitTest/git-issues/git-issue-5972.dfy.expect]()

### Fuel and Fuel Setting (`fuelContext`)
A verification control parameter that determines how many times recursive functions and universally quantified axioms are unrolled or instantiated by the SMT solver (Z3) during Boogie verification.
Sources: `Source/DafnyCore/Verifier/BoogieGenerator.cs:140-144` [Source/DafnyCore/Verifier/BoogieGenerator.ExpressionTranslator.cs:50-54]()

### Triggers (`{:trigger}`)
Logical sub-expressions within quantifiers or axioms that dictate when the SMT solver instantiates a quantified formula. Dafny automatically selects triggers or accepts manual overrides via the `{:trigger}` attribute.
Sources: `docs/DafnyRef/Attributes.md:25-32` [Source/DafnyCore/Verifier/BoogieGenerator.cs:58-82]()

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language domain concepts to their concrete code implementations within the Dafny repository.

### Diagram 1: Verification Artifacts and Library Backend
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Dafny Source Files (.dfy)"] --> B["Library Backend (.doo)"]
        B --> C["Pre-verified Compilation"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["UserGuide.md (sec-doo-files)"] --> E["ModuleResolver.cs (ResolveModuleDeclaration)"]
        E --> F["BoogieGenerator.cs (BoogieGenerator)"]
        F --> G["BatchErrorReporter"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: `docs/DafnyRef/UserGuide.md:105-122` [Source/DafnyCore/Resolver/ModuleResolver.cs:182-185]() [Source/DafnyCore/Verifier/BoogieGenerator.cs:94-114]()

### Diagram 2: Type Inference and Resolution Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        H["Type Inference & PreTypes"] --> I["Constraint Solving"]
        I --> J["Type-Checked AST"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        K["ModuleResolver.cs (ModuleResolver)"] --> L["NameResolutionAndTypeInference.cs"]
        L --> M["PreTypeResolve.cs"]
        M --> N["Types.cs (Type)"]
    end

    H -.-> K
    I -.-> L
    J -.-> N
```
Sources: `docs/DafnyRef/Topics.md:43-55` [Source/DafnyCore/Resolver/ModuleResolver.cs:89-100` [Source/DafnyCore/AST/Types/Types.cs]()