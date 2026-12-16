<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 6 Error Handling System · fetched 2026-11-24 -->

# Error Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/Err.hs](src/lib/Err.hs)
- [src/lib/Imp.hs](src/lib/Imp.hs)
- [src/lib/Inference.hs](src/lib/Inference.hs)
- [src/lib/PPrint.hs](src/lib/PPrint.hs)
- [src/lib/Simplify.hs](src/lib/Simplify.hs)

</details>



## Purpose and Scope

This document describes Dex's error handling system, which provides mechanisms for detecting, representing, reporting, and recovering from errors throughout the compilation pipeline and runtime. The error handling system is designed to provide precise, context-aware error messages that help users diagnose and fix issues in their Dex programs.

This document focuses on the core error handling mechanisms themselves. For information about specific error detection logic within type inference, see [Type Inference](#2.2).

## Error Type Hierarchy

Dex uses a hierarchical error type system where different kinds of errors are organized into categories based on which compilation phase they originate from.

```mermaid
classDiagram
    class "Err" {
        +SearchFailure String
        +InternalErr String
        +ParseErr ParseErr
        +SyntaxErr SrcId SyntaxErr
        +NameErr SrcId NameErr
        +TypeErr SrcId TypeErr
        +RuntimeErr
        +MiscErr MiscErr
    }
    
    class "ParseErr" {
        +MiscParseErr String
    }
    
    class "SyntaxErr" {
        +MiscSyntaxErr String
        +TopLevelArrowBinder
        +IllegalPattern
        +UnexpectedBinder
        ...
    }
    
    class "NameErr" {
        +MiscNameErr String
        +UnboundVarErr String
        +RepeatedVarErr String
        +NotADataCon String
        ...
    }
    
    class "TypeErr" {
        +MiscTypeErr String
        +TypeMismatch String String
        +ArityErr Int Int
        +CantSynthDict String
        ...
    }
    
    class "MiscErr" {
        +MiscMiscErr String
        +ModuleImportErr String
        +CantFindModuleSource String
    }
    
    "Err" --> "ParseErr"
    "Err" --> "SyntaxErr"
    "Err" --> "NameErr"
    "Err" --> "TypeErr"
    "Err" --> "MiscErr"
```

Sources: [src/lib/Err.hs:62-71](), [src/lib/Err.hs:77-80](), [src/lib/Err.hs:81-100](), [src/lib/Err.hs:102-115](), [src/lib/Err.hs:117-155](), [src/lib/Err.hs:157-162]()

## Core Components

### Error Type and Variants

The central type in the error handling system is `Err`, which serves as the universal error type across the entire Dex codebase. It encapsulates various categories of errors that can occur during different phases of compilation and execution:

| Error Category | Description | Has Source Location | Common Examples |
|----------------|-------------|---------------------|-----------------|
| `SearchFailure` | Used for backtracking in alternatives | No | Failed pattern matches |
| `InternalErr` | Compiler bugs | No | Unexpected conditions |
| `ParseErr` | Lexing and parsing failures | No | Invalid syntax, unexpected tokens |
| `SyntaxErr` | Valid syntax but incorrect structure | Yes | Bad pattern, unexpected constraint |
| `NameErr` | Name resolution issues | Yes | Unbound variable, ambiguous reference |
| `TypeErr` | Type checking failures | Yes | Type mismatch, arity error |
| `RuntimeErr` | Errors during program execution | No | Division by zero |
| `MiscErr` | Miscellaneous errors | No | Module import failures |

Sources: [src/lib/Err.hs:62-71]()

### Source Location Tracking

Errors are associated with source locations to help users pinpoint where issues occur in their code. This is implemented using the `SrcId` type:

```mermaid
classDiagram
    class "SrcId" {
        +SrcId Int
    }
    
    class "HasSrcId" {
        +getSrcId(a): SrcId
    }
    
    class "Err" {
        +getErrSrcId(Err): Maybe SrcId
    }
    
    "HasSrcId" <|.. "Various AST nodes"
    "Err" --> "SrcId": references
```

- `SrcId` is a newtype wrapper around an `Int` that represents a location in the source code
- `rootSrcId` (SrcId 0) is reserved for errors without a specific location
- `HasSrcId` typeclass is implemented by AST nodes that have a source location
- `getErrSrcId` extracts the source ID from an error when available

Sources: [src/lib/Err.hs:39-44](), [src/lib/Err.hs:46-48](), [src/lib/Err.hs:49-58]()

### Error Handling Monads

Dex uses monadic error handling to propagate errors through the compilation pipeline. The core abstractions are:

```mermaid
flowchart TD
    subgraph "Error Handling Monads"
        Except["Except a"] --> |Success case| SuccessValue["Success a"]
        Except --> |Failure case| FailureValue["Failure Err"]
        
        ExceptT["ExceptT m a"] --> |runExceptT| MonadResult["m (Except a)"]
        
        HardFailM["HardFailM"] --> |throwErr| Error[Error with message]
    end
    
    subgraph "Type Classes"
        Fallible["Fallible"] --> |throwErr| ErrValue["Err → m a"]
        Catchable["Catchable"] --> |catchErr| Handler["m a → (Err → m a) → m a"]
    end
    
    HelperFunctions --> throw["throw :: SrcId → e → m a"]
    HelperFunctions --> liftExcept["liftExcept :: Except a → m a"]
    HelperFunctions --> catchErrExcept["catchErrExcept :: m a → m (Except a)"]
```

The key components are:

1. `Except a` - A simple sum type representing either success (`Success a`) or failure (`Failure Err`)
2. `ExceptT m a` - A monad transformer that adds error handling capabilities to an underlying monad `m`
3. `Fallible` - A typeclass for monads that can throw errors
4. `Catchable` - A typeclass for monads that can catch and handle errors
5. `HardFailM` - A monad that fails hard (crashes) when an error is thrown, used for trusted code paths

Sources: [src/lib/Err.hs:317-323](), [src/lib/Err.hs:343-395](), [src/lib/Err.hs:402-435](), [src/lib/Err.hs:441-475]()

### Error Reporting

Errors are converted to human-readable messages via the `PrintableErr` typeclass:

```mermaid
classDiagram
    class "PrintableErr" {
        +printErr(a): String
    }
    
    class "Err" {
        +printErr(Err): String
    }
    
    class "ParseErr" {
        +printErr(ParseErr): String
    }
    
    class "SyntaxErr" {
        +printErr(SyntaxErr): String
    }
    
    class "NameErr" {
        +printErr(NameErr): String
    }
    
    class "TypeErr" {
        +printErr(TypeErr): String
    }
    
    class "MiscErr" {
        +printErr(MiscErr): String
    }
    
    "PrintableErr" <|.. "Err"
    "PrintableErr" <|.. "ParseErr"
    "PrintableErr" <|.. "SyntaxErr"
    "PrintableErr" <|.. "NameErr"
    "PrintableErr" <|.. "TypeErr"
    "PrintableErr" <|.. "MiscErr"
```

- Error messages include context-specific information to help users understand what went wrong
- Type errors often include information about expected vs. actual types
- Name errors provide information about unbound or ambiguous variables

Sources: [src/lib/Err.hs:183-185](), [src/lib/Err.hs:186-196](), [src/lib/Err.hs:198-200](), [src/lib/Err.hs:202-226](), [src/lib/Err.hs:228-245](), [src/lib/Err.hs:247-305](), [src/lib/Err.hs:307-313]()

## Error Flow Through Compilation

The error handling system permeates all phases of compilation, with different error types corresponding to different compilation phases:

```mermaid
flowchart TB
    subgraph "Source"
        Parsing["Parser/Lexer"] --ParseErr--> AbstractSyntax["Abstract Syntax"]
        AbstractSyntax --SyntaxErr--> SourceRename["Source Renaming"]
    end
    
    subgraph "Type Checking"
        SourceRename --NameErr--> InferenceEngine["Type Inference"]
        InferenceEngine --TypeErr--> CoreIR["CoreIR"]
    end
    
    subgraph "IR Transformations"
        CoreIR --Errors--> Simplify["Simplification"]
        Simplify --Errors--> SimpIR["SimpIR"]
        SimpIR --Errors--> Lower["Lowering"]
    end
    
    subgraph "Backend"
        Lower --Errors--> ImpIR["ImpIR"]
        ImpIR --Errors--> LLVM["LLVM IR"]
        LLVM --RuntimeErr--> Execution["Execution"]
    end
    
    Error["Error Handling System"] -.-> Source
    Error -.-> TypeChecking
    Error -.-> IRTransformations
    Error -.-> Backend
```

Sources: [src/lib/Err.hs:62-71]()

### Type Inference Errors

Type inference is one of the most error-prone phases of compilation, with numerous opportunities for users to make mistakes. The `InfererM` monad is used to thread error handling through the inference process:

```mermaid
flowchart TD
    subgraph "InfererM"
        SubstReaderT["SubstReaderT Name"] --> ReaderT1["ReaderT1 InfState"]
        ReaderT1 --> BuilderT["BuilderT CoreIR"]
        BuilderT --> ExceptT["ExceptT"]
        ExceptT --> State["State TypingInfo"]
    end
    
    subgraph "Error Handling"
        TypeInfo["TypingInfo"] --> SrcId["SrcId"]
        SrcId --> TypeInfo["TypeInfo"]
        ExceptT --> throw["throw :: SrcId → TypeErr → InfererM i o a"]
        ExceptT --> emitTypeInfo["emitTypeInfo :: SrcId → TypeInfo → InfererM i o ()"]
    end
    
    subgraph "Common Type Errors"
        TypeMismatch["TypeMismatch expected actual"]
        OccursCheck["OccursCheckFailure var type"]
        ArityErr["ArityErr expected actual"]
        UnificationFailure["UnificationFailure expected actual vars"]
        AmbiguousInferenceVar["AmbiguousInferenceVar var ty desc"]
    end
```

The inference engine collects typing information as it goes, and reports errors with precise source locations and contextual information.

Sources: [src/lib/Inference.hs:147-161](), [src/lib/Inference.hs:354-362](), [src/lib/Inference.hs:578-581]()

### Runtime Error Handling

Runtime errors are handled differently, often using the runtime's exception mechanism. For example, in the Imp IR, errors may be thrown using the `IThrowError` operation:

```mermaid
flowchart LR
    subgraph "Simplify"
        SimplifyHof["simplifyHof"] --> CatchException["CatchException body"]
        CatchException --> exceptToMaybeExpr["exceptToMaybeExpr body"]
        exceptToMaybeExpr --> MaybeType["Maybe type result"]
    end
    
    subgraph "Imp"
        ThrowError["ThrowError resultTy"] --> emitStatement["emitStatement IThrowError"]
        emitStatement --> buildGarbageVal["buildGarbageVal resultTy"]
    end
```

The error handling system provides translation from Dex's exception handling into lower-level constructs, such as converting exceptions to `Maybe` types during the simplification pass.

Sources: [src/lib/Simplify.hs:847-856](), [src/lib/Simplify.hs:1026-1097](), [src/lib/Imp.hs:436-441]()

## Integration with Other Compiler Phases

The error handling system integrates with different parts of the compiler, each with their own specific error handling needs:

### Type Inference Integration

Type inference uses a specialized error handling pattern for variables that can't be inferred:

```mermaid
flowchart TD
    subgraph "Inference Error Handling"
        withFreshUnificationVar["withFreshUnificationVar"] --> AmbiguousInferenceVar["AmbiguousInferenceVar"]
        InfVarDesc["InfVarDesc"] --> ImplicitArgInfVar["ImplicitArgInfVar"]
        InfVarDesc --> AnnotationInfVar["AnnotationInfVar"]
        InfVarDesc --> TypeInstantiationInfVar["TypeInstantiationInfVar"]
        InfVarDesc --> MiscInfVar["MiscInfVar"]
    end
```

The inference engine uses detailed information about inference variables to provide helpful error messages when type inference fails.

Sources: [src/lib/Inference.hs:275-285](), [src/lib/Err.hs:164-170](), [src/lib/Err.hs:297-305]()

### Pattern Matching Errors

The `SearchFailure` error type is used to implement backtracking for alternatives, particularly in pattern matching:

```mermaid
flowchart TD
    subgraph "Alternative Implementation"
        empty["empty = throwErr $ SearchFailure \"\""]
        alt["m1 <|> m2"]
        alt --> catchSearchFailure["catchSearchFailure m1"]
        catchSearchFailure --> m2["Just x or m2"]
    end
```

This pattern allows failed pattern matches or other alternatives to be backtracked automatically, without treating them as hard errors.

Sources: [src/lib/Err.hs:372-378](), [src/lib/Err.hs:423-434](), [src/lib/Err.hs:326-330]()

## Error Reporting System

The error reporting system converts errors into human-readable messages with context:

| Error Type | Example Message |
|------------|----------------|
| `TypeMismatch` | "Expected: T1\nActual: T2" |
| `ArityErr` | "wrong number of positional arguments provided. Expected 3 but got 2" |
| `UnboundVarErr` | "variable not in scope: x" |
| `AmbiguousVarErr` | "ambiguous occurrence: x is defined: [in module A, in module B]" |
| `CantSynthDict` | "can't synthesize a class dictionary for: Ix (n+m)" |

The error messages are designed to help users understand what went wrong and how to fix it, including contextual information specific to each error type.

Sources: [src/lib/Err.hs:247-305]()

## Best Practices for Error Handling

When implementing new compiler phases or features, follow these guidelines for error handling:

1. **Use appropriate error types**: Choose the most specific error type for the situation
2. **Include source locations**: Always associate errors with source locations where possible
3. **Provide contextual information**: Include expected vs. actual values, names of variables, etc.
4. **Use `catchErr` judiciously**: Only catch errors when you can meaningfully recover
5. **Leverage the `Fallible` and `Catchable` typeclasses**: Use them instead of explicit pattern matching on `Except` values

Sources: [src/lib/Err.hs:183-313](), [src/lib/Err.hs:317-323]()

## Available Error Handling Functions

The error handling system provides a rich set of utility functions:

| Function | Type | Purpose |
|----------|------|---------|
| `throw` | `(ToErr e, Fallible m) => SrcId -> e -> m a` | Throw a typed error with source location |
| `throwErr` | `Fallible m => Err -> m a` | Throw a raw error |
| `catchErr` | `Catchable m => m a -> (Err -> m a) -> m a` | Catch and handle errors |
| `catchErrExcept` | `Catchable m => m a -> m (Except a)` | Convert a computation to `Except` |
| `liftExcept` | `Fallible m => Except a -> m a` | Convert `Except` to the monad |
| `assertEq` | `(Fallible m, Show a, Eq a) => a -> a -> String -> m ()` | Assert equality or throw |

These functions provide a convenient API for working with the error handling system throughout the codebase.

Sources: [src/lib/Err.hs:478-480](), [src/lib/Err.hs:324-325](), [src/lib/Err.hs:509-511](), [src/lib/Err.hs:524-528]()

---

