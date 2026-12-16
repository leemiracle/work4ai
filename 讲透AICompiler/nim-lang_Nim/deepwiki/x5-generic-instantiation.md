<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · extra page Generic Instantiation · fetched 2026-11-17 -->

# Generic Instantiation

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



This document describes generic instantiation in the Nim compiler, which creates concrete types and procedures from generic definitions by binding type variables to actual types. Generic instantiation is a key mechanism enabling Nim's compile-time polymorphism.

## Generic Instantiation in Compiler Pipeline

Generic instantiation occurs during semantic analysis when the compiler encounters uses of generic types or calls to generic procedures:

```mermaid
flowchart TD
    Source["Generic Definition\nproc foo[T](x: T)"] --> SemAnalysis["Semantic Analysis"]
    
    Call["Generic Call\nfoo(42)"] --> SigMatch["Signature Matching\nsigmatch.nim"]
    
    SigMatch --> TypeInference["Type Inference\nBind T -> int"]
    TypeInference --> CheckCache{"Instantiation\nCached?"}
    
    CheckCache -->|"Yes"| UseCache["Use Cached Instance"]
    CheckCache -->|"No"| GenType["Generate Type Instance\nsemtypinst.nim"]
    
    GenType --> GenProc["Generate Proc Instance\nseminst.nim"]
    GenProc --> ReplaceVars["Replace Type Variables\nTReplTypeVars"]
    ReplaceVars --> SemBody["Semantically Check Body"]
    SemBody --> Cache["Cache Instance"]
    
    Cache --> CodeGen["Code Generation"]
    UseCache --> CodeGen
```

Sources: [compiler/semtypinst.nim:1-20](), [compiler/seminst.nim:1-11](), [compiler/sigmatch.nim:1-23]()

## Key Concepts

### Generic Parameters and Type Variables

Generic definitions introduce type parameters that act as placeholders for concrete types:

```mermaid
flowchart LR
    GenericDef["proc map[T, S](xs: seq[T], f: T->S): seq[S]"]
    
    GenericDef --> TypeParam1["T: tyGenericParam\n(input element type)"]
    GenericDef --> TypeParam2["S: tyGenericParam\n(output element type)"]
    
    Call["map(@[1,2,3], proc(x: int): string = $x)"]
    Call --> Bind1["T -> int"]
    Call --> Bind2["S -> string"]
    
    Bind1 --> Instance["proc map(xs: seq[int], f: int->string): seq[string]"]
    Bind2 --> Instance
```

Sources: [compiler/ast.nim:194](), [compiler/semtypinst.nim:67-81]()

### Type Variable Binding

Type variable binding is the process of mapping generic parameters to concrete types. This is tracked using `LayeredIdTable` which maps `PType` (generic param) to `PType` (concrete type):

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| **LayeredIdTable** | Maps type parameters to bound types | Layered mapping allowing nested scopes |
| **TReplTypeVars** | Context for type variable replacement | `typeMap`, `symMap`, `localCache`, `allowMetaTypes` |
| **TCandidate** | Candidate match during overload resolution | `bindings`, `exactMatches`, `genericMatches` |

Sources: [compiler/semtypinst.nim:67-81](), [compiler/sigmatch.nim:47-91](), [compiler/layeredtable.nim]()

## Type Variable Replacement Structure

The `TReplTypeVars` structure is central to generic instantiation, managing the replacement of type variables with concrete types:

```mermaid
classDiagram
    class TReplTypeVars {
        c: PContext
        typeMap: LayeredIdTable
        symMap: SymMapping
        localCache: TypeMapping
        info: TLineInfo
        allowMetaTypes: bool
        skipTypedesc: bool
        isReturnType: bool
        owner: PSym
        recursionLimit: int
    }
    
    class LayeredIdTable {
        topLayer: TypeMapping
        nextLayer: LayeredIdTable
    }
    
    TReplTypeVars --> "1" LayeredIdTable: type bindings
    TReplTypeVars --> "1" PContext: compilation context
```

Sources: [compiler/semtypinst.nim:67-81]()

## Generic Type Instantiation Process

Generic type instantiation creates a concrete type from a generic type definition by replacing type parameters with concrete types:

```mermaid
flowchart TD
    GenericUse["Generic Type Use\nseq[int]"] --> SearchCache["searchInstTypes()\nCheck if already instantiated"]
    
    SearchCache --> CacheHit{"Cache Hit?"}
    CacheHit -->|"Yes"| ReturnCached["Return cached instance"]
    CacheHit -->|"No"| CreateInst["Create tyGenericInst node"]
    
    CreateInst --> InitReplVars["Initialize TReplTypeVars\nwith type bindings"]
    InitReplVars --> OpenScope["Open scope for generic params"]
    OpenScope --> AddParams["Add generic params to scope"]
    AddParams --> ReplaceTypes["replaceTypeVarsT()\nReplace type variables"]
    
    ReplaceTypes --> HandleKind{"Type Kind?"}
    HandleKind -->|"tyGenericParam"| LookupBinding["Lookup in typeMap"]
    HandleKind -->|"tyGenericInst"| RecursiveReplace["Recursively replace children"]
    HandleKind -->|"tyObject/tyTuple"| ReplaceFields["Replace field types"]
    HandleKind -->|"tyProc"| ReplaceParams["Replace param/return types"]
    
    LookupBinding --> CloseScope["Close scope"]
    RecursiveReplace --> CloseScope
    ReplaceFields --> CloseScope
    ReplaceParams --> CloseScope
    
    CloseScope --> CacheResult["cacheTypeInst()\nStore in cache"]
    CacheResult --> ReturnInstance["Return instantiated type"]
```

Sources: [compiler/semtypinst.nim:34-58](), [compiler/semtypinst.nim:98-100](), [compiler/semtypinst.nim:178-215]()

### Type Variable Replacement Algorithm

The `replaceTypeVarsT` function recursively replaces type variables throughout a type tree:

1. **Base Case**: If type is `tyGenericParam`, lookup concrete type in `typeMap`
2. **Recursive Cases**: 
   - For `tyGenericInst`, `tyAlias`, `tySink`, `tyInferred`: Skip modifier and recurse
   - For container types (`tyArray`, `tySequence`, etc.): Replace element types
   - For `tyObject`: Replace field types and base class
   - For `tyProc`: Replace parameter and return types
3. **Special Handling**:
   - `tyStatic`: If has value, use that; otherwise treat as type parameter
   - `tyTypeDesc`: Handle type description wrapping
   - Preserve type flags where appropriate

Sources: [compiler/semtypinst.nim:98-100](), [compiler/semtypinst.nim:260-470]()

## Generic Procedure Instantiation Process

Generic procedure instantiation creates a concrete procedure from a generic definition:

```mermaid
flowchart TD
    GenericCall["Generic Proc Call\nmap(@[1,2], f)"] --> SigMatch["Signature Matching\nmatchGenericParams()"]
    
    SigMatch --> InferTypes["Infer type parameters\nfrom arguments"]
    InferTypes --> CheckCache["genericCacheGet()\nCheck proc cache"]
    
    CheckCache --> Found{"Found?"}
    Found -->|"Yes"| UseExisting["Return existing instance"]
    Found -->|"No"| GenerateInstance["generateInstance()"]
    
    GenerateInstance --> CreateSym["Create new PSym\nfor instantiated proc"]
    CreateSym --> InstType["instantiateProcType()\nInstantiate signature"]
    
    InstType --> IterParams["For each parameter:"]
    IterParams --> ReplaceParamType["replaceTypeVarsT(param.typ)"]
    ReplaceParamType --> HandleDefault["Handle default values"]
    HandleDefault --> CopyParam["Create new param symbol"]
    
    CopyParam --> InstBody["instantiateBody()\nInstantiate proc body"]
    InstBody --> FreshGenSyms["freshGenSyms()\nCreate fresh gensym'd symbols"]
    FreshGenSyms --> SemBody["semProcBody()\nSemantically check body"]
    
    SemBody --> AddToCache["Add to proc cache"]
    AddToCache --> AddToGenerics["Add to c.generics queue"]
    AddToGenerics --> ReturnProc["Return instantiated proc"]
```

Sources: [compiler/seminst.nim:37-76](), [compiler/seminst.nim:122-154](), [compiler/seminst.nim:225-371]()

### Instantiation Context Management

During instantiation, the compiler maintains several pieces of state:

| Component | Purpose | Location |
|-----------|---------|----------|
| **c.generics** | Queue of pending generic instantiations to process | [compiler/semdata.nim:153]() |
| **Proc cache** | Cache of instantiated procs per generic symbol | [compiler/modulegraphs.nim]() |
| **Type cache** | Cache of instantiated types per generic type | [compiler/modulegraphs.nim]() |
| **c.inGenericInst** | Counter tracking instantiation depth | [compiler/semdata.nim:122]() |
| **c.instCounter** | Counter to prevent infinite instantiation | [compiler/semdata.nim:115]() |

Sources: [compiler/semdata.nim:95-179](), [compiler/seminst.nim:89-95]()

## Matching and Binding During Overload Resolution

Generic instantiation is tightly coupled with overload resolution. The `sigmatch` module determines type bindings:

```mermaid
flowchart TD
    Call["Overloaded Call"] --> InitCandidates["Initialize TCandidate\nfor each overload"]
    
    InitCandidates --> MatchArgs["matches()\nMatch arguments"]
    MatchArgs --> IterParams["For each parameter:"]
    
    IterParams --> ParamMatch["paramTypesMatch()\nCheck parameter compatibility"]
    ParamMatch --> TypeRel["typeRel()\nCompute type relation"]
    
    TypeRel --> IsGeneric{"Is generic param?"}
    IsGeneric -->|"Yes"| Bind["put(candidate.bindings, T, concreteType)"]
    IsGeneric -->|"No"| Compare["Compare types directly"]
    
    Bind --> UpdateScore["Update candidate scores:\nexactMatches, genericMatches, etc."]
    Compare --> UpdateScore
    
    UpdateScore --> NextParam["Next parameter"]
    NextParam --> IterParams
    
    UpdateScore --> AllMatched{"All params\nmatched?"}
    AllMatched -->|"Yes"| SetMatch["candidate.state = csMatch"]
    AllMatched -->|"No"| SetNoMatch["candidate.state = csNoMatch"]
    
    SetMatch --> BestCandidate["Select best candidate\nvia cmpCandidates()"]
    SetNoMatch --> BestCandidate
    
    BestCandidate --> Instantiate["Instantiate generic\nif best is generic"]
```

Sources: [compiler/sigmatch.nim:110-276](), [compiler/sigmatch.nim:414-435]()

### Type Relation Calculation

The `typeRel` function computes how closely two types match, which is critical for both overload resolution and determining if generic instantiation is needed:

| Relation | Meaning | Example |
|----------|---------|---------|
| **isEqual** | Types are identical | `int` matches `int` |
| **isGeneric** | One type is a generic parameter | `T` can bind to `int` |
| **isSubtype** | Subtype relationship | `Dog` is subtype of `Animal` |
| **isConvertible** | Implicit conversion exists | `int32` convertible to `int` |
| **isNone** | No relation | `int` doesn't match `string` |

Sources: [compiler/sigmatch.nim:138-139](), [compiler/types.nim:36-50]()

## Caching and Optimization

Generic instantiation is expensive, so the compiler employs aggressive caching:

### Type Instance Cache

```mermaid
flowchart LR
    GenericType["Generic Type Symbol\nseq"] --> TypeCache["typeInstCache\nTable per generic symbol"]
    
    TypeCache --> Check["searchInstTypes()\nLinear search through instances"]
    Check --> Compare["Compare generic args:\nseq[int] vs seq[string]"]
    
    Compare --> Match{"Match found?"}
    Match -->|"Yes"| Reuse["Return cached PType"]
    Match -->|"No"| Create["Create new instance"]
    
    Create --> Store["addToGenericCache()\nStore in cache"]
    Store --> Return["Return new PType"]
```

Sources: [compiler/semtypinst.nim:34-58](), [compiler/semtypinst.nim:60-65]()

### Procedure Instance Cache

```mermaid
flowchart LR
    GenericProc["Generic Proc Symbol\nmap[T,S]"] --> ProcCache["procInstCache\nTable per generic proc"]
    
    ProcCache --> Check["genericCacheGet()\nLinear search"]
    Check --> Compare["sameInstantiation():\nCompare concrete types"]
    
    Compare --> Match{"Match found?"}
    Match -->|"Yes"| Reuse["Return cached PSym"]
    Match -->|"No"| Create["Generate new instance"]
    
    Create --> Store["Add to cache"]
    Store --> Return["Return new PSym"]
```

Sources: [compiler/seminst.nim:78-95](), [compiler/modulegraphs.nim]()

### Cache Lookup Strategy

Both caches use linear search with `sameType` or `compareTypes` to find matching instantiations. Key comparison flags include:

- `ExactGenericParams`: Generic parameters must match exactly
- `ExactTypeDescValues`: TypeDesc values must be identical  
- `PickyCAliases`: Distinguish between different C aliases

Sources: [compiler/seminst.nim:78-87](), [compiler/semtypinst.nim:42-57]()

## Special Template Processing Cases

### Template Parameters and Identity

Template parameters are tracked using the `sfTemplateParam` flag, which distinguishes them from regular parameters or genSym'd symbols:

```nim
for i in 1..<s.typ.n.len:
  let param = s.typ.n[i].sym
  if param.name.id != ord(wUnderscore):
    param.flags.incl sfTemplateParam
    param.flags.excl sfGenSym
```

Sources: [compiler/semtempl.nim:724-732]()

### Template Dirtyness

For performance reasons, templates marked with the `sfDirty` flag undergo a simpler, "dirty" analysis with `semTemplBodyDirty`, which performs less comprehensive checks:

```mermaid
flowchart TD
    TemplateAnalysis["Template Analysis"] --> CheckDirty{"Is template\nmarked dirty?"}
    CheckDirty -->|"Yes"| DirtyAnalysis["semTemplBodyDirty()\nSimpler analysis"]
    CheckDirty -->|"No"| FullAnalysis["semTemplBody()\nFull analysis"]
```

Sources: [compiler/semtempl.nim:656-682](), [compiler/semtempl.nim:773-776]()

## Conclusion

The template analysis phase in Nim's compiler is responsible for making templates work correctly, ensuring hygiene, proper symbol binding, and correct expansion. It processes templates by analyzing their structure, managing symbols, and preparing them for expansion when called. The hygienic nature of templates, combined with flexible binding mechanisms, makes them a powerful metaprogramming feature in Nim.

---

