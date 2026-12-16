<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Type Checking and Overload Resolution · fetched 2026-11-17 -->

# Type Checking and Overload Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/ast.nim](compiler/ast.nim)
- [compiler/sem.nim](compiler/sem.nim)
- [compiler/semcall.nim](compiler/semcall.nim)
- [compiler/semdata.nim](compiler/semdata.nim)
- [compiler/semexprs.nim](compiler/semexprs.nim)
- [compiler/seminst.nim](compiler/seminst.nim)
- [compiler/semstmts.nim](compiler/semstmts.nim)
- [compiler/semtypes.nim](compiler/semtypes.nim)
- [compiler/semtypinst.nim](compiler/semtypinst.nim)
- [compiler/sigmatch.nim](compiler/sigmatch.nim)
- [compiler/types.nim](compiler/types.nim)

</details>



Type checking and overload resolution are core components of Nim's semantic analysis phase. Type checking verifies that expressions and statements conform to type constraints, while overload resolution selects the appropriate procedure from multiple candidates based on argument types. This page covers the mechanics of type inference, signature matching, and the interplay between expressions, statements, and generic instantiation.

For information about effects analysis and data flow, see page 2.3.2. For detailed generic instantiation, see page 2.3.3.

## Overview

Type checking in Nim operates on the Abstract Syntax Tree (AST) after parsing, enriching nodes with type information and verifying semantic correctness. The process is handled primarily by `semexprs.nim` for expressions and `semstmts.nim` for statements, with `sigmatch.nim` providing overload resolution capabilities.

**Type Checking and Overload Resolution Process**

```mermaid
flowchart TD
    subgraph "Type Checking Pipeline"
        ParsedNode["Parsed AST Node<br/>(nkCall, nkIdent, etc.)"] --> CheckKind{"Node Kind?"}
        
        CheckKind --> |"nkCall/nkInfix"| CallAnalysis["semCall<br/>Call expression analysis"]
        CheckKind --> |"nkIdent"| SymLookup["qualifiedLookUp<br/>Symbol resolution"]
        CheckKind --> |"nkConv"| TypeConv["semConv<br/>Type conversion"]
        CheckKind --> |"Literal"| LiteralCheck["Type assignment<br/>setIntLitType, etc."]
        
        SymLookup --> |"Multiple symbols"| OverloadResolve["pickBestCandidate<br/>sigmatch.nim"]
        SymLookup --> |"Single symbol"| TypedNode["Typed Node<br/>with PType assigned"]
        
        CallAnalysis --> OverloadResolve
        OverloadResolve --> |"csMatch"| GenericCheck{"Generic?"}
        OverloadResolve --> |"csNoMatch"| TypeError["Type error<br/>presentFailedCandidates"]
        
        GenericCheck --> |"Yes"| InstantiateGeneric["generateInstance<br/>seminst.nim"]
        GenericCheck --> |"No"| TypedNode
        InstantiateGeneric --> TypedNode
        
        TypeConv --> TypedNode
        LiteralCheck --> TypedNode
    end
```

Sources: [compiler/semexprs.nim:1-63](), [compiler/semcall.nim:105-216](), [compiler/sigmatch.nim:105-218]()

## Core Type Checking Functions

Type checking is distributed across several key functions in `semexprs.nim` and `semstmts.nim`:

| Function | Module | Purpose |
|----------|--------|---------|
| `semExpr` | semexprs.nim | Main expression analysis entry point; dispatches based on node kind |
| `semExprWithType` | semexprs.nim | Ensures expression has valid type; derefs `var`/`lent` types |
| `semOperand` | semexprs.nim | Similar to `semExprWithType` but allows symbol choices for later resolution |
| `semStmt` | semstmts.nim | Statement-level semantic analysis; handles control flow, declarations |
| `semExprCheck` | semexprs.nim | Validates expression and reports detailed type errors |
| `semSymChoice` | semexprs.nim | Resolves `nkOpenSymChoice` or `nkClosedSymChoice` nodes |
| `semConv` | semexprs.nim | Handles explicit type conversions `T(expr)` |
| `semCast` | semexprs.nim | Handles unsafe type casts `cast[T](expr)` |

Sources: [compiler/semexprs.nim:51-112](), [compiler/semstmts.nim:10-40]()

## Overload Resolution via Signature Matching

When a call expression references an overloaded symbol (multiple procedures with the same name), the compiler uses `sigmatch.nim` to select the best match based on argument types. The central data structure is `TCandidate`, which tracks match quality.

**Overload Resolution Process**

```mermaid
flowchart TD
    subgraph "Overload Resolution in sigmatch.nim"
        CallNode["Call Node<br/>nkCall with arguments"] --> InitCandidates["pickBestCandidate<br/>Collect all overloads"]
        
        InitCandidates --> TypeBoundOps{"typeBoundOps<br/>feature enabled?"}
        TypeBoundOps --> |"Yes"| AddTypeBoundOps["addTypeBoundSymbols<br/>Add ops from argument types"]
        TypeBoundOps --> |"No"| IterateCandidates["Iterate candidates"]
        AddTypeBoundOps --> IterateCandidates
        
        IterateCandidates --> NextCandidate["Get next candidate<br/>PSym"]
        NextCandidate --> InitCandidate["initCandidate<br/>Create TCandidate"]
        InitCandidate --> Matches["matches<br/>Check each argument"]
        
        Matches --> ParamLoop["For each parameter"]
        ParamLoop --> TypeRel["typeRel<br/>Check type compatibility"]
        TypeRel --> |"isEqual"| IncExact["exactMatches++"]
        TypeRel --> |"isSubtype"| IncSubtype["subtypeMatches++"]
        TypeRel --> |"isConvertible"| IncConv["convMatches++"]
        TypeRel --> |"isNone"| SetNoMatch["state = csNoMatch"]
        
        IncExact --> UpdateCandidate["Update TCandidate"]
        IncSubtype --> UpdateCandidate
        IncConv --> UpdateCandidate
        UpdateCandidate --> NextParam{"More params?"}
        NextParam --> |"Yes"| ParamLoop
        NextParam --> |"No"| CheckState{"Candidate state?"}
        
        SetNoMatch --> NextCand2["Next candidate"]
        CheckState --> |"csMatch"| CompareBest["cmpCandidates<br/>Compare with best"]
        CheckState --> |"csNoMatch"| NextCand2
        
        CompareBest --> |"Better"| UpdateBest["best = candidate"]
        CompareBest --> |"Equal"| UpdateAlt["alt = candidate"]
        CompareBest --> |"Worse"| NextCand2
        
        UpdateBest --> NextCand2
        UpdateAlt --> NextCand2
        NextCand2 --> MoreCandidates{"More candidates?"}
        MoreCandidates --> |"Yes"| NextCandidate
        MoreCandidates --> |"No"| FinalCheck{"best.state?"}
        
        FinalCheck --> |"csMatch, alt != best"| Ambiguous["Ambiguity error"]
        FinalCheck --> |"csMatch, no alt"| Success["Return best match"]
        FinalCheck --> |"csNoMatch"| Failure["presentFailedCandidates<br/>Error message"]
    end
```

Sources: [compiler/sigmatch.nim:105-216](), [compiler/semcall.nim:105-216]()

### TCandidate Structure

The `TCandidate` type tracks the quality of a match between a call and a procedure signature:

| Field | Type | Purpose |
|-------|------|---------|
| `exactMatches` | int | Count of parameters with exact type match (`isEqual`) |
| `genericMatches` | int | Count of generic parameter matches |
| `subtypeMatches` | int | Count of subtype matches (`isSubtype`) |
| `intConvMatches` | int | Count of integer conversions (low cost) |
| `convMatches` | int | Count of general conversions (higher cost) |
| `state` | TCandidateState | `csEmpty`, `csMatch`, or `csNoMatch` |
| `callee` | PType | Procedure type being matched |
| `calleeSym` | PSym | Procedure symbol |
| `bindings` | LayeredIdTable | Generic type variable bindings |
| `firstMismatch` | MismatchInfo | Details of first parameter mismatch for error reporting |

The comparison function `cmpCandidates` uses these fields to determine which candidate is better, preferring candidates with higher `exactMatches`, then `genericMatches`, then `subtypeMatches`, etc.

Sources: [compiler/sigmatch.nim:47-91](), [compiler/sigmatch.nim:414-435]()

## Type Relation Checking

The `typeRel` function in `sigmatch.nim` determines the relationship between a formal parameter type and an actual argument type. It returns a `TTypeRelation` value indicating compatibility:

**Type Relation Hierarchy (most to least specific)**

```mermaid
flowchart TD
    subgraph "TTypeRelation Values"
        IsEqual["isEqual<br/>Types are identical"]
        IsFromIntLit["isFromIntLit<br/>Conversion from int literal"]
        IsGeneric["isGeneric<br/>Generic parameter match"]
        IsInferred["isInferred<br/>Generic type inferred"]
        IsInferredConv["isInferredConvertible<br/>Inferred with conversion"]
        IsBothMeta["isBothMetaConvertible<br/>Both are meta types"]
        IsSubrange["isSubrange<br/>Subrange of target"]
        IsSubtype["isSubtype<br/>Subtype relationship"]
        IsIntConv["isIntConv<br/>Integer conversion"]
        IsConvertible["isConvertible<br/>General conversion"]
        IsNone["isNone<br/>Incompatible types"]
        
        IsEqual --> |"Better than"| IsFromIntLit
        IsFromIntLit --> IsGeneric
        IsGeneric --> IsInferred
        IsInferred --> IsInferredConv
        IsInferredConv --> IsBothMeta
        IsBothMeta --> IsSubrange
        IsSubrange --> IsSubtype
        IsSubtype --> IsIntConv
        IsIntConv --> IsConvertible
        IsConvertible --> IsNone
    end
```

Sources: [compiler/types.nim:36-50](), [compiler/sigmatch.nim:138-172]()

### Key Type Checking Rules

The type relation checking implements several important rules:

1. **Exact Match**: If types are identical (same `id` and `flags`), return `isEqual`
2. **Generic Parameters**: When checking against `tyGenericParam`, bind the parameter to the argument type
3. **Subtyping**: Object types follow inheritance; `Derived` is subtype of `Base`
4. **Integer Literals**: Integer literals can convert to any integer type if in range → `isFromIntLit`
5. **Implicit Conversions**: User-defined converters are considered → `isConvertible`
6. **Var/Lent Parameters**: Require exact match or subtype (no implicit conversions)

Sources: [compiler/sigmatch.nim:138-316](), [compiler/types.nim:86-88]()

## Type Conversions and Coercions

Nim distinguishes between type conversions (`T(expr)`) and casts (`cast[T](expr)`). Conversions provide type safety through `checkConvertible`, while casts are unchecked.

**Conversion Checking Process**

```mermaid
flowchart TD
    subgraph "semConv: Type Conversion Analysis"
        ConvNode["nkConv Node<br/>T(expr)"] --> SemTarget["semTypeNode<br/>Analyze target type"]
        ConvNode --> SemSource["semExprWithType<br/>Analyze source expr"]
        
        SemTarget --> CheckTarget{"Target type kind?"}
        CheckTarget --> |"tyGenericParam"| MakeFromExpr["makeTypeFromExpr<br/>Defer to instantiation"]
        CheckTarget --> |"tyStatic"| EvalStatic["semStaticExpr<br/>Compile-time eval"]
        CheckTarget --> |"Normal"| CheckConvert["checkConvertible<br/>Verify legality"]
        
        SemSource --> CheckConvert
        CheckConvert --> Status{"Conversion status?"}
        
        Status --> |"convOK"| FitNode["fitNode<br/>Apply conversion"]
        Status --> |"convNotNeeded"| Warning["Hint: conversion not needed"]
        Status --> |"convNotLegal"| TryFitNode["fitNode with nil check<br/>May find implicit converter"]
        Status --> |"convNotInRange"| RangeError["Error: value not in range"]
        
        TryFitNode --> |"Success"| ConvertedExpr["Converted Expression"]
        TryFitNode --> |"Failure"| TypeError["Type error"]
        FitNode --> ConvertedExpr
    end
```

Sources: [compiler/semexprs.nim:380-478]()

### fitNode and Implicit Conversions

The `fitNode` function in `sem.nim` attempts to coerce an argument to match a formal parameter type. It searches for implicit converter procedures marked with the `converter` pragma. The process:

1. Check if types are already compatible via `indexTypesMatch`
2. If not, search for `converter` procedures in scope
3. Select best converter using overload resolution
4. Insert implicit conversion node (`nkHiddenStdConv` or `nkHiddenSubConv`)

Sources: [compiler/sem.nim:99-131]()

## Type Inference and Generic Instantiation

Type inference occurs when the compiler deduces types from context, particularly with generic parameters. The `typeRel` function performs inference by binding generic parameters during signature matching.

**Generic Parameter Binding During Type Matching**

```mermaid
flowchart TD
    subgraph "Type Inference in typeRel"
        FormalType["Formal: T<br/>(tyGenericParam)"]
        ActualType["Actual: int"]
        
        FormalType --> CheckBinding["lookup(bindings, T)"]
        CheckBinding --> |"Not bound"| Bind["put(bindings, T, int)<br/>Bind T to int"]
        CheckBinding --> |"Already bound to int"| MatchOK["Return isGeneric"]
        CheckBinding --> |"Bound to different type"| Conflict["Type conflict<br/>Return isNone"]
        
        Bind --> MatchOK
        ActualType --> CheckBinding
    end
```

Sources: [compiler/sigmatch.nim:141-171]()

### Generic Procedure Instantiation

When overload resolution selects a generic procedure, `generateInstance` in `seminst.nim` creates a concrete instance:

1. **Collect Bindings**: Extract generic parameter bindings from `TCandidate.bindings`
2. **Create Symbol**: `copySym` creates a new symbol for the instantiated procedure
3. **Instantiate Type**: `replaceTypeVarsT` in `semtypinst.nim` substitutes generic parameters with concrete types
4. **Instantiate Body**: `instantiateBody` applies type substitutions to the procedure body
5. **Cache Instance**: Store in `procInstCache` to avoid re-instantiation

Sources: [compiler/seminst.nim:122-171](), [compiler/semtypinst.nim:98-182]()

### replaceTypeVarsT: Type Substitution

The `replaceTypeVarsT` function recursively walks a type tree, replacing `tyGenericParam` nodes with concrete types from the binding table:

```mermaid
flowchart TD
    subgraph "replaceTypeVarsT in semtypinst.nim"
        TypeNode["PType node"] --> CheckKind{"Type kind?"}
        
        CheckKind --> |"tyGenericParam"| LookupBinding["lookup(cl.typeMap, t)"]
        LookupBinding --> |"Found"| ReturnBound["Return bound type"]
        LookupBinding --> |"Not found"| ReturnParam["Return tyGenericParam<br/>(unresolved)"]
        
        CheckKind --> |"tyGenericInst"| ReplaceInst["Recursively replace<br/>generic arguments"]
        CheckKind --> |"tyProc"| ReplaceProc["Replace param types<br/>and return type"]
        CheckKind --> |"tyObject"| ReplaceFields["Replace field types"]
        CheckKind --> |"Other"| RecurseKids["Recursively replace<br/>child types"]
        
        ReplaceInst --> NewType["New type with<br/>substitutions"]
        ReplaceProc --> NewType
        ReplaceFields --> NewType
        RecurseKids --> NewType
    end
```

Sources: [compiler/semtypinst.nim:83-182]()

## Statement-Level Type Checking

While expressions compute values, statements perform actions. The `semstmts.nim` module handles statement-level semantic analysis, which includes type checking for control flow, variable declarations, and assignments.

**Key Statement Checking Functions**

| Statement Kind | Function | Type Checking Behavior |
|----------------|----------|------------------------|
| `nkVarSection`, `nkLetSection` | `semVarOrLet` | Checks initializer type matches declared type; performs type inference if type omitted |
| `nkAsgn` | `semAsgn` | Verifies RHS type is assignable to LHS type; checks mutability |
| `nkIfStmt`, `nkIfExpr` | `semIf` | Checks condition is bool; computes common type for branches in expressions |
| `nkWhileStmt` | `semWhile` | Checks condition is bool |
| `nkCaseStmt` | `semCase` | Checks selector type is ordinal/string; verifies all branches are covered if required |
| `nkTryStmt` | `semTry` | Checks exception types; computes common type for branches in expressions |
| `nkReturnStmt` | `semReturn` | Checks return value type matches procedure return type |
| `nkCallKinds` | `semExpr` | Delegates to expression analysis for call overload resolution |

Sources: [compiler/semstmts.nim:53-120](), [compiler/semstmts.nim:307-451]()

### Common Type Computation

When an `if` or `case` is used as an expression, the compiler must compute a common type for all branches. The `commonType` function handles this:

- If one branch is `tyNil` or `tyUntyped`, use the other branch's type
- If both are `tySequence`/`tyArray`/`tySet` with one having `tyEmpty` element, use the non-empty element type
- For object types with inheritance, find common superclass
- Otherwise, types must match exactly

Sources: [compiler/sem.nim:138-216]()

## Type Bound Operations

The `typeBoundOps` feature allows procedures to be "attached" to types, enabling them to be found during overload resolution based on argument types. This is used for implementing operations like `=destroy`, `=copy`, `=sink` for ARC/ORC memory management.

**Type Bound Operation Resolution**

When `typeBoundOps` is enabled and overload resolution encounters a call:

1. **Extract Nominal Type**: For each typed argument, find its nominal root type (the original type definition)
2. **Search Module**: Look in the module where the type is defined for procedures with matching name
3. **Filter Attachable**: Check if procedure has a parameter of the nominal type (via `isAttachableRoutineTo`)
4. **Add to Candidates**: Include these procedures in overload resolution with lower priority than explicitly imported symbols

Sources: [compiler/semcall.nim:72-103]()

Example:
```nim
type MyType = object
  value: int

proc process(x: MyType) =  # Attachable to MyType
  echo x.value

# Later, in different scope:
var obj: MyType
obj.process()  # Found via type bound ops
```

### Type Checking for Special Constructs

Special language constructs require custom type checking:

- **`is` operator** (`semIs`): Checks if expression type matches or is subtype of given type
- **`typeof` expression** (`semTypeOf`): Returns the type of an expression as a `tyTypeDesc`
- **Static expressions** (`semStaticExpr`): Evaluates expression at compile-time and wraps result in `tyStatic`
- **Array/Seq construction** (`semArrayConstr`): Infers common element type from elements
- **Tuple construction** (`semTupleConstr`): Matches element types to tuple field types

Sources: [compiler/semexprs.nim:587-628](), [compiler/semexprs.nim:724-830]()

## Error Handling

Expression analysis includes detailed error reporting for various issues:

| Error Type | Description |
|------------|-------------|
| Type mismatch | Incompatible types in an expression |
| Undefined symbol | Reference to an undefined identifier |
| Ambiguous call | Call matching multiple overloads |
| Invalid conversion | Cannot convert between types |
| Non-callable | Attempt to call a non-callable value |

The expression analyzer provides detailed error messages to help developers understand and fix issues in their code.

Sources: [compiler/semexprs.nim:16-25](compiler/semexprs.nim:16-25), [compiler/sigmatch.nim:24-42](compiler/sigmatch.nim:24-42)

## Conclusion

Expression analysis is a core component of the Nim compiler's semantic checking phase. It ensures that expressions are well-formed, properly typed, and semantically correct. Through a recursive process, it analyzes expression nodes, resolves symbols, checks types, and evaluates constant expressions where possible.

Understanding expression analysis provides insight into how the Nim compiler processes code, detects errors, and prepares expressions for code generation.

---

