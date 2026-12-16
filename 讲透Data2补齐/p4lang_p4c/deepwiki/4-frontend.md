<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/p4c · page 4 Frontend · fetched 2026-11-22 -->

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/bmv2/common/annotations.h](backends/bmv2/common/annotations.h)
- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [bazel/bison.bzl](bazel/bison.bzl)
- [bazel/flex.bzl](bazel/flex.bzl)
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/p4-14/fromv1.0/converters.h](frontends/p4-14/fromv1.0/converters.h)
- [frontends/p4-14/fromv1.0/programStructure.h](frontends/p4-14/fromv1.0/programStructure.h)
- [frontends/p4/dontcareArgs.h](frontends/p4/dontcareArgs.h)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/parseAnnotations.cpp](frontends/p4/parseAnnotations.cpp)
- [frontends/p4/parseAnnotations.h](frontends/p4/parseAnnotations.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [frontends/parsers/p4/abstractP4Lexer.hpp](frontends/parsers/p4/abstractP4Lexer.hpp)
- [frontends/parsers/p4/p4AnnotationLexer.cpp](frontends/parsers/p4/p4AnnotationLexer.cpp)
- [frontends/parsers/p4/p4AnnotationLexer.hpp](frontends/parsers/p4/p4AnnotationLexer.hpp)
- [frontends/parsers/p4/p4lexer.ll](frontends/parsers/p4/p4lexer.ll)
- [frontends/parsers/p4/p4parser.ypp](frontends/parsers/p4/p4parser.ypp)
- [frontends/parsers/parserDriver.cpp](frontends/parsers/parserDriver.cpp)
- [frontends/parsers/parserDriver.h](frontends/parsers/parserDriver.h)
- [frontends/parsers/v1/v1lexer.ll](frontends/parsers/v1/v1lexer.ll)
- [frontends/parsers/v1/v1parser.ypp](frontends/parsers/v1/v1parser.ypp)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/source_file.cpp](lib/source_file.cpp)
- [lib/source_file.h](lib/source_file.h)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/remove_dontcare_args_test.cpp](test/gtest/remove_dontcare_args_test.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples/localize_action_dont_care_args.p4](testdata/p4_16_samples/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples/slice1.p4](testdata/p4_16_samples/slice1.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-first.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-frontend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args-midend.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4)
- [testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr](testdata/p4_16_samples_outputs/localize_action_dont_care_args.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [testdata/p4_16_samples_outputs/slice1-first.p4](testdata/p4_16_samples_outputs/slice1-first.p4)
- [testdata/p4_16_samples_outputs/slice1-frontend.p4](testdata/p4_16_samples_outputs/slice1-frontend.p4)
- [testdata/p4_16_samples_outputs/slice1-midend.p4](testdata/p4_16_samples_outputs/slice1-midend.p4)
- [testdata/p4_16_samples_outputs/slice1.p4](testdata/p4_16_samples_outputs/slice1.p4)
- [testdata/p4_16_samples_outputs/slice1.p4-stderr](testdata/p4_16_samples_outputs/slice1.p4-stderr)

</details>



## Purpose and Scope

The Frontend is responsible for parsing P4 source code (both P4-14 and P4-16) and performing semantic analysis to produce a well-typed intermediate representation (IR) suitable for optimization and code generation. The frontend encompasses lexical analysis, syntactic parsing, symbol resolution, type inference, and various semantic validation passes.

For information about the Intermediate Representation data structures, see [Intermediate Representation (IR)](#3). For information about optimization passes that occur after the frontend, see [Build System](#2). For details about individual frontend subsystems, see the sub-pages: [Parsing and Lexing](#4.1), [Type Checking System](#4.2), [P4-14 to P4-16 Conversion](#4.3), [Definition-Use Analysis](#4.4), and [Frontend Pipeline](#4.5).

## Overview

The frontend transforms textual P4 source code into a typed, validated IR tree. It operates in several phases:

1.  **Lexical Analysis**: Tokenizes source files using Flex-generated lexers
2.  **Syntactic Analysis**: Parses token streams into an Abstract Syntax Tree (AST) using Bison-generated parsers
3.  **Semantic Analysis**: Performs type checking, symbol resolution, and various validation passes
4.  **IR Transformation**: Applies numerous transformation passes to normalize and validate the program

The entry point for the frontend is the `FrontEnd::run()` method in [frontends/p4/frontend.cpp:180-337](), which orchestrates all frontend passes through a `PassManager`.

```mermaid
graph TB
    subgraph "Input"
        P4_14["P4-14 Source<br/>.p4 files"]
        P4_16["P4-16 Source<br/>.p4 files"]
    end

    subgraph "Lexical Layer"
        V1Lexer["V1Lexer<br/>v1lexer.ll"]
        P4Lexer["P4Lexer<br/>p4lexer.ll"]
        Preprocessor["C Preprocessor"]
    end

    subgraph "Syntactic Layer"
        V1Parser["V1Parser<br/>v1parser.ypp"]
        P4Parser["P4Parser<br/>p4parser.ypp"]
        ParserDriver["P4ParserDriver<br/>parserDriver.cpp"]
    end

    subgraph "Semantic Layer"
        TypeInference["TypeInferenceBase<br/>typeChecker.cpp"]
        TypeMap["TypeMap<br/>typeMap.cpp"]
        ReferenceMap["ReferenceMap<br/>resolveReferences.cpp"]
        FromV1["FromV1<br/>programStructure.cpp"]
    end

    subgraph "Pass Management"
        FrontEnd["FrontEnd::run()<br/>frontend.cpp"]
        PassManager["PassManager<br/>pass_manager.h"]
    end

    subgraph "Output"
        TypedIR["IR::P4Program<br/>Typed IR"]
    end

    P4_14 --> Preprocessor
    P4_16 --> Preprocessor
    Preprocessor --> V1Lexer
    Preprocessor --> P4Lexer

    V1Lexer --> V1Parser
    P4Lexer --> P4Parser

    V1Parser --> ParserDriver
    P4Parser --> ParserDriver

    ParserDriver --> FromV1
    FromV1 --> TypeInference
    ParserDriver --> TypeInference

    TypeInference --> TypeMap
    TypeInference --> ReferenceMap

    FrontEnd --> PassManager
    PassManager --> TypeInference
    PassManager --> TypedIR
```

**Sources:** [frontends/p4/frontend.cpp:180-337](), [frontends/parsers/p4/p4parser.ypp](), [frontends/parsers/v1/v1parser.ypp](), [frontends/p4/typeChecking/typeChecker.cpp]()

## Frontend Architecture

The frontend is organized around several key abstractions and components:

```mermaid
graph TB
    subgraph "Parser Infrastructure"
        AbstractP4Lexer["AbstractP4Lexer<br/>Base lexer interface"]
        P4ParserDriver["P4ParserDriver<br/>Manages parsing state"]
        InputSources["InputSources<br/>Tracks source locations"]
        SourceInfo["SourceInfo<br/>Position information"]
    end

    subgraph "Type System"
        TypeInferenceBase["TypeInferenceBase<br/>Base type checker"]
        TypeChecking["TypeChecking<br/>PassManager wrapper"]
        TypeMap["TypeMap<br/>Expression → Type"]
        ReferenceMap["ReferenceMap<br/>Name → Declaration"]
        TypeVariableSubstitution["TypeVariableSubstitution<br/>Type unification results"]
    end

    subgraph "IR Construction"
        IRNode["IR::Node<br/>Base IR class"]
        P4Program["IR::P4Program<br/>Top-level AST"]
        Declaration["IR::Declaration<br/>Named entities"]
        Expression["IR::Expression<br/>Expressions with types"]
        Statement["IR::Statement<br/>Control flow"]
    end

    subgraph "Frontend Passes"
        ValidateParsedProgram["ValidateParsedProgram<br/>Basic checks"]
        CreateBuiltins["CreateBuiltins<br/>Add built-in types"]
        ConstantFolding["ConstantFolding<br/>Evaluate constants"]
        TypeInference["TypeInference<br/>Infer expression types"]
        SpecializeGenericTypes["SpecializeGenericTypes<br/>Type specialization"]
        SimplifyControlFlow["SimplifyControlFlow<br/>Remove dead code"]
    end

    P4ParserDriver --> InputSources
    P4ParserDriver --> P4Program

    P4Program --> ValidateParsedProgram
    ValidateParsedProgram --> CreateBuiltins
    CreateBuiltins --> ConstantFolding
    ConstantFolding --> TypeInference

    TypeInference --> TypeMap
    TypeInference --> ReferenceMap
    TypeInference --> TypeVariableSubstitution

    TypeInference --> SpecializeGenericTypes
    SpecializeGenericTypes --> SimplifyControlFlow

    InputSources --> SourceInfo

    P4Program --> IRNode
    IRNode --> Declaration
    IRNode --> Expression
    IRNode --> Statement
```

**Sources:** [frontends/p4/frontend.cpp](), [frontends/parsers/parserDriver.h](), [frontends/p4/typeChecking/typeChecker.h](), [frontends/p4/typeMap.h]()

## Lexical and Syntactic Analysis

The frontend uses Flex and Bison to generate lexers and parsers for both P4-14 and P4-16. For details, see [Parsing and Lexing](#4.1).

| Language | Lexer | Parser | Purpose |
|----------|-------|--------|---------|
| P4-16 | [frontends/parsers/p4/p4lexer.ll]() | [frontends/parsers/p4/p4parser.ypp]() | Modern P4 language |
| P4-14 | [frontends/parsers/v1/v1lexer.ll]() | [frontends/parsers/v1/v1parser.ypp]() | Legacy P4 version |

The parsing process is coordinated by `P4ParserDriver` [frontends/parsers/parserDriver.cpp:1-300](), which:
-   Manages lexer and parser instances
-   Tracks source file locations through `InputSources` [lib/source_file.cpp:83-140]()
-   Maintains a symbol table during parsing via `structure` field
-   Collects parsed IR nodes in the `nodes` vector

The parser outputs an `IR::P4Program` containing a vector of top-level declarations [ir/ir.def:438-445]().

**Sources:** [frontends/parsers/p4/p4parser.ypp:1-100](), [frontends/parsers/parserDriver.cpp](), [frontends/parsers/parserDriver.h](), [lib/source_file.h]()

## Type Checking System

Type checking is the most complex part of the frontend, implementing bidirectional type inference with support for generics and type variables. For details, see [Type Checking System](#4.2).

```mermaid
graph LR
    subgraph "Type Checking Entry"
        TypeChecking["TypeChecking<br/>PassManager"]
        ClearTypeMap["ClearTypeMap<br/>Reset if changed"]
    end

    subgraph "Core Type Inference"
        TypeInferenceBase["TypeInferenceBase<br/>Base visitor"]
        ReadOnlyTypeInference["ReadOnlyTypeInference<br/>No IR changes"]
        TypeInference["TypeInference<br/>May insert casts"]
    end

    subgraph "Type Information"
        TypeMap["TypeMap<br/>Node → Type<br/>isLeftValue<br/>isCompileTimeConstant"]
        ReferenceMap["ReferenceMap<br/>Path → Declaration<br/>Scope tracking"]
    end

    subgraph "Type System Implementation"
        TypeUnification["Type Unification<br/>unify(), unifyCast()"]
        TypeSubstitution["TypeVariableSubstitution<br/>Type variable bindings"]
        TypeConstraints["TypeConstraints<br/>Constraint solving"]
        Canonicalize["canonicalize()<br/>Normalize types"]
    end

    subgraph "Specialization"
        SpecializeGenericTypes["SpecializeGenericTypes<br/>Type<T>→Type<int>"]
        SpecializeGenericFunctions["SpecializeGenericFunctions<br/>Function specialization"]
        BindTypeVariables["BindTypeVariables<br/>Bind unresolved vars"]
    end

    TypeChecking --> ClearTypeMap
    TypeChecking --> TypeInference
    TypeChecking --> ReferenceMap

    TypeInference --> TypeInferenceBase
    ReadOnlyTypeInference --> TypeInferenceBase

    TypeInferenceBase --> TypeMap
    TypeInferenceBase --> TypeUnification
    TypeUnification --> TypeSubstitution
    TypeUnification --> TypeConstraints
    TypeInferenceBase --> Canonicalize

    TypeInference --> SpecializeGenericTypes
    TypeInference --> SpecializeGenericFunctions
    TypeInference --> BindTypeVariables
```

**Sources:** [frontends/p4/typeChecking/typeChecker.h](), [frontends/p4/typeChecking/typeChecker.cpp](), [frontends/p4/typeMap.h]()

### Type Inference Process

The `TypeInferenceBase` class [frontends/p4/typeChecking/typeChecker.h:80-250]() traverses the IR and:

1.  **Assigns initial types** to literals and simple expressions
2.  **Propagates types bottom-up** from operands to operators (`InferExpressionsBottomUp`)
3.  **Propagates types top-down** from context to expressions (`InferExpressionsTopDown`)
4.  **Unifies types** when expressions appear in typed contexts
5.  **Inserts explicit casts** where implicit conversions are needed

The type checker maintains several key data structures:
-   `TypeMap` [frontends/p4/typeMap.cpp](): Maps IR nodes to their inferred types
-   `ReferenceMap` [frontends/common/resolveReferences/referenceMap.cpp](): Maps `PathExpression` nodes to their declarations
-   `TypeVariableSubstitution` [frontends/p4/typeChecking/typeSubstitution.h](): Records bindings for type variables during unification

**Sources:** [frontends/p4/typeChecking/typeChecker.cpp:52-481](), [frontends/p4/typeMap.h]()

## Frontend Pass Pipeline

The `FrontEnd::run()` method [frontends/p4/frontend.cpp:180-337]() constructs a `PassManager` with the following major pass groups. For details, see [Frontend Pipeline](#4.5).

| Pass Group | Purpose | Key Passes |
|------------|---------|------------|
| Parse Annotations | Extract structured annotations | `ParseAnnotationBodies` |
| Validate | Basic program structure checks | `ValidateParsedProgram`, `CheckShadowing` |
| Constant Folding | Evaluate compile-time constants | `ConstantFolding` |
| Type Checking | Infer and check types | `TypeInference`, `BindTypeVariables` |
| Specialization | Instantiate generics | `SpecializeGenericTypes`, `SpecializeGenericFunctions` |
| Simplification | Normalize program structure | `SimplifyControlFlow`, `SimplifyParsers` |
| Def-Use | Data flow analysis | `SimplifyDefUse` |
| Inlining | Inline functions/actions | `Inline`, `InlineActions` |
| Final Cleanup | Remove dead code, deduplicate | `RemoveAllUnusedDeclarations`, `HierarchicalNames` |

The pipeline uses `PassRepeated` [ir/pass_manager.h]() to iterate passes until convergence. For example, specialization and type inference are repeated because each can enable the other:

```cpp
new PassRepeated({
    new SpecializeGenericTypes(&typeMap),
    new DefaultArguments(&typeMap),
    new TypeInference(&typeMap, false),
    new SpecializeGenericFunctions(&typeMap),
})
```

**Sources:** [frontends/p4/frontend.cpp:193-321]()

## Key Frontend Classes

### TypeInferenceBase

The base class for type checking [frontends/p4/typeChecking/typeChecker.h:80-250]() provides:
-   `getType()`, `setType()`: Access to type information
-   `unify()`, `unifyCast()`: Type unification with and without implicit casts
-   `assignment()`: Handle assignment type checking and conversions
-   `canonicalize()`: Normalize types to canonical form
-   `cloneWithFreshTypeVariables()`: Create fresh type variables for generic instantiation

### TypeMap

Maps IR nodes to their types [frontends/p4/typeMap.h](). Key methods:
-   `getType(node)`: Retrieve the type of an expression or declaration
-   `setType(node, type)`: Record a type for a node
-   `isLeftValue(expr)`: Check if expression can be assigned to
-   `isCompileTimeConstant(expr)`: Check if expression is compile-time constant
-   `equivalent(type1, type2)`: Compare types for equivalence

### ReferenceMap

Resolves name references [frontends/common/resolveReferences/referenceMap.h]():
-   `getDeclaration(path)`: Find the declaration a `PathExpression` refers to
-   `setDeclaration(path, decl)`: Record a name binding
-   Tracks scoping rules and name visibility

**Sources:** [frontends/p4/typeChecking/typeChecker.h:80-250](), [frontends/p4/typeMap.h](), [frontends/common/resolveReferences/referenceMap.h]()

## P4-14 to P4-16 Conversion

For P4-14 programs, the frontend includes a conversion layer that translates legacy constructs to P4-16 equivalents. For details, see [P4-14 to P4-16 Conversion](#4.3).

```mermaid
graph LR
    V1Program["P4-14 IR::P4Program"]
    FromV1["FromV1<br/>programStructure.cpp"]
    Converter["ProgramStructure<br/>Accumulates declarations"]
    V1Model["V1Model architecture<br/>Standard_metadata_t etc."]
    P416Program["P4-16 IR::P4Program"]

    V1Program --> FromV1
    FromV1 --> Converter
    Converter --> V1Model
    Converter --> P416Program
```

The conversion process:
1.  Parses P4-14 using `V1Parser` [frontends/parsers/v1/v1parser.ypp]()
2.  Builds a `ProgramStructure` that accumulates declarations
3.  Converts P4-14-specific constructs (e.g., `header_type`, `field_list`) to P4-16 equivalents
4.  Inserts architecture-specific declarations for v1model

**Sources:** [frontends/p4-14/fromv1.0/programStructure.cpp](), [frontends/parsers/v1/v1parser.ypp]()

## Constant Folding

The `DoConstantFolding` pass [frontends/common/constantFolding.cpp:55-850]() evaluates compile-time constant expressions. It:
-   Evaluates binary operations on constants [frontends/common/constantFolding.cpp:501-584]()
-   Handles unary operations [frontends/common/constantFolding.cpp:281-340]()
-   Folds constant array/tuple indexing [frontends/common/constantFolding.cpp:201-242]()
-   Substitutes named constants with their values [frontends/common/constantFolding.cpp:92-109]()

The pass maintains a map from `Declaration_Constant` to their evaluated values and operates in two modes:
1.  Early constant folding (before type checking): Conservative, may skip some expressions
2.  Late constant folding (after type checking): Can use type information for more aggressive folding

**Sources:** [frontends/common/constantFolding.cpp]()

## Validation Passes

The frontend includes numerous validation passes to check program correctness:

| Pass | File | Purpose |
|------|------|---------|
| `ValidateParsedProgram` | [frontends/p4/validateParsedProgram.h]() | Check basic AST structure |
| `CheckShadowing` | [frontends/p4/validateParsedProgram.h]() | Detect shadowed names |
| `ValidateMatchAnnotations` | [frontends/p4/validateMatchAnnotations.h]() | Check table key annotations |
| `ValidateValueSets` | [frontends/p4/validateValueSets.h]() | Validate parser value sets |
| `CheckConstants` | [frontends/p4/checkConstants.h]() | Verify constant expressions |
| `CheckCoreMethods` | [frontends/p4/checkCoreMethods.h]() | Validate built-in method calls |
| `CheckNamedArgs` | [frontends/p4/checkNamedArgs.h]() | Check named arguments |

**Sources:** [frontends/p4/frontend.cpp:193-234]()

## Integration with IR System

The frontend produces and manipulates IR nodes defined in the `.def` files:

-   **Base structures**: [ir/base.def]() defines `Node`, `Declaration`, `Expression`, `Statement`
-   **Types**: [ir/type.def]() defines the type hierarchy (`Type_Bits`, `Type_Struct`, etc.)
-   **Expressions**: [ir/expression.def]() defines operators and literals
-   **Declarations**: [ir/ir.def]() defines program-level constructs (`P4Parser`, `P4Control`, etc.)

The IR uses the Visitor pattern [ir/visitor.h]() for traversal. The frontend primarily uses:
-   `Inspector`: Read-only traversal for analysis
-   `Transform`: Modification with node replacement
-   `Modifier`: In-place modification (with cloning)

**Sources:** [ir/base.def](), [ir/type.def](), [ir/expression.def](), [ir/ir.def]()

## Build System Integration

The frontend is built as a library `libfrontend.a` configured in [frontends/CMakeLists.txt](). Key source files:

| Component | Sources |
|-----------|---------|
| Type Checking | `typeChecking/bindVariables.cpp`, `typeChecking/syntacticEquivalence.cpp`, `typeChecking/typeChecker.cpp`, `typeChecking/typeCheckDecl.cpp`, `typeChecking/typeCheckExpr.cpp`, `typeChecking/typeCheckStmt.cpp`, `typeChecking/typeCheckTypes.cpp`, `typeChecking/typeConstraints.cpp`, `typeChecking/typeSubstitution.cpp`, `typeChecking/typeSubstitutionVisitor.cpp`, `typeChecking/typeUnification.cpp`, `typeChecking/typeInference.cpp`, `typeChecking/readOnlyTypeInference.cpp` |
| Passes | `actionsInlining.cpp`, `callGraph.cpp`, `checkConstants.cpp`, `checkCoreMethods.cpp`, `checkNamedArgs.cpp`, `createBuiltins.cpp`, `def_use.cpp`, `defaultArguments.cpp`, `defaultValues.cpp`, `deprecated.cpp`, `directCalls.cpp`, `dontcareArgs.cpp`, `enumInstance.cpp`, `entryPriorities.cpp`, `frontend.cpp`, `functionsInlining.cpp`, `hierarchicalNames.cpp`, `duplicateActionControlPlaneNameCheck.cpp`, `inlining.cpp`, `localizeActions.cpp`, `methodInstance.cpp`, `moveConstructors.cpp`, `moveDeclarations.cpp`, `parameterSubstitution.cpp`, `parseAnnotations.cpp`, `parserCallGraph.cpp`, `parserControlFlow.cpp`, `reassociation.cpp`, `redundantParsers.cpp`, `removeParameters.cpp`, `removeReturns.cpp`, `reservedWords.cpp`, `resetHeaders.cpp`, `setHeaders.cpp`, `sideEffects.cpp`, `simplify.cpp`, `simplifyDefUse.cpp`, `simplifyParsers.cpp`, `simplifySwitch.cpp`, `specialize.cpp`, `specializeGenericFunctions.cpp`, `specializeGenericTypes.cpp`, `strengthReduction.cpp`, `structInitializers.cpp`, `switchAddDefault.cpp`, `symbol_table.cpp`, `tableApply.cpp`, `tableKeyNames.cpp`, `ternaryBool.cpp`, `toP4/toP4.cpp`, `typeMap.cpp`, `uniqueNames.cpp`, `unusedDeclarations.cpp`, `uselessCasts.cpp`, `validateParsedProgram.cpp`, `metrics/metricsPassManager.cpp`, `metrics/linesOfCodeMetric.cpp`, `metrics/cyclomaticComplexity.cpp`, `metrics/unusedCodeMetric.cpp`, `metrics/nestingDepthMetric.cpp`, `metrics/halsteadMetrics.cpp`, `metrics/headerMetrics.cpp`, `metrics/headerPacketMetrics.cpp`, `metrics/matchActionTableMetrics.cpp`, `metrics/parserMetrics.cpp`, `metrics/inlinedActionsMetric.cpp`, `metrics/externalObjectsMetric.cpp`, `metrics/exportMetrics.cpp` |
| Evaluation | `evaluator/evaluator.cpp`, `evaluator/substituteParameters.cpp` |
| P4-14 Conversion | `p4-14/typecheck.cpp`, `p4-14/header_type.cpp`, `p4-14/v1.cpp`, `p4-14/fromv1.0/converters.cpp`, `p4-14/fromv1.0/programStructure.cpp`, `p4-14/fromv1.0/v1model.cpp` |
| Parsers | `parsers/parserDriver.cpp`, `parsers/p4/p4AnnotationLexer.cpp` |

The frontend links against:
-   `libir.a`: IR classes and visitor framework
-   `libp4ctoolkit.a`: Utilities (error reporting, options, etc.)
-   `libfrontends_common.a`: Shared frontend code (constant folding, reference resolution)

**Sources:** [frontends/CMakeLists.txt:7-91](), [frontends/CMakeLists.txt:184-241]()

## Output and Pretty Printing

The frontend can output the processed program in several forms:

1.  **IR Tree**: The canonical `IR::P4Program` structure ready for the midend
2.  **P4 Source**: The `ToP4` pass [frontends/p4/toP4/toP4.cpp]() converts IR back to readable P4 source
3.  **Debug Output**: When `showIR` is enabled, `ToP4` annotates output with IR structure

The `PrettyPrint` pass [frontends/p4/frontend.cpp:94-114]() runs early in the pipeline to save the parsed program before transformations.

**Sources:** [frontends/p4/toP4/toP4.cpp](), [frontends/p4/toP4/toP4.h](), [frontends/p4/frontend.cpp:94-114]()

---

