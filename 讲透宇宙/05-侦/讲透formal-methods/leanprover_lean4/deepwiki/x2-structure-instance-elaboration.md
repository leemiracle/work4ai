<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · extra page Structure Instance Elaboration · fetched 2026-11-19 -->

# Structure Instance Elaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Lean/Elab/App.lean](src/Lean/Elab/App.lean)
- [src/Lean/Elab/Coinductive.lean](src/Lean/Elab/Coinductive.lean)
- [src/Lean/Elab/DeclModifiers.lean](src/Lean/Elab/DeclModifiers.lean)
- [src/Lean/Elab/Declaration.lean](src/Lean/Elab/Declaration.lean)
- [src/Lean/Elab/DefView.lean](src/Lean/Elab/DefView.lean)
- [src/Lean/Elab/Inductive.lean](src/Lean/Elab/Inductive.lean)
- [src/Lean/Elab/LetRec.lean](src/Lean/Elab/LetRec.lean)
- [src/Lean/Elab/MutualInductive.lean](src/Lean/Elab/MutualInductive.lean)
- [src/Lean/Elab/StructInst.lean](src/Lean/Elab/StructInst.lean)
- [src/Lean/Elab/Structure.lean](src/Lean/Elab/Structure.lean)
- [src/Lean/Elab/Term/TermElabM.lean](src/Lean/Elab/Term/TermElabM.lean)
- [src/Lean/IdentifierSuggestion.lean](src/Lean/IdentifierSuggestion.lean)
- [src/Lean/Meta/Constructions/CasesOn.lean](src/Lean/Meta/Constructions/CasesOn.lean)
- [src/Lean/Meta/Constructions/NoConfusion.lean](src/Lean/Meta/Constructions/NoConfusion.lean)
- [src/Lean/Meta/Injective.lean](src/Lean/Meta/Injective.lean)
- [src/Lean/Meta/SizeOf.lean](src/Lean/Meta/SizeOf.lean)
- [src/Lean/Meta/Structure.lean](src/Lean/Meta/Structure.lean)
- [src/Lean/Meta/Tactic/NormCast.lean](src/Lean/Meta/Tactic/NormCast.lean)
- [src/Lean/MonadEnv.lean](src/Lean/MonadEnv.lean)
- [src/Lean/Structure.lean](src/Lean/Structure.lean)
- [tests/elab/issue13373.lean](tests/elab/issue13373.lean)
- [tests/elab/versoDocCoinductive.lean](tests/elab/versoDocCoinductive.lean)

</details>



## Purpose and Scope

This page documents the specialized elaboration for structure instance notation such as `{ x := 2, y := true }`, `{ s with cache := c' }`, and `{ s with values[2] := v }`. Structure instance notation is the preferred way to construct structure values in Lean, as it automatically handles implementation details including parent structure fields, field inheritance, default values, and field ordering.

Structure instance elaboration is invoked as part of the general [Term Elaboration](#2.3.1) pipeline through the `@[builtin_term_elab structInst]` elaborator registered in [src/Lean/Elab/StructInst.lean:1127](). The elaboration process requires interaction with several subsystems:

- **Type Inference** (see [Type Inference and WHNF](#3.2)): Used to determine the structure type from expected type or field types.
- **Type Class Resolution** (see [Type Class Resolution](#3.4)): Synthesizes instance implicit parameters in structure constructors.
- **Definitional Equality** (see [Definitional Equality](#3.3)): Checks if field values match default values for omission.

Sources: [src/Lean/Elab/StructInst.lean:15-29](), [src/Lean/Elab/StructInst.lean:1127]()

## Structure Instance Syntax

Structure instances support several syntactic forms. The `where` syntax in structure definitions and `let rec` blocks also macros expand into structure instance notation.

| Syntax Form | Example | Description |
|------------|---------|-------------|
| Basic field assignment | `{ x := 2, y := 3 }` | Assigns values to fields. |
| With-clause | `{ s with cache := c' }` | Copies fields from source `s`, overriding some. |
| Multiple sources | `{ s₁, s₂ with x := v }` | Merges fields from multiple sources. |
| Nested field paths | `{ x.y.z := v }` | Assigns to nested subobject fields. |
| Array indexing | `{ arr[3] := v }` | Modifies array element (becomes `modifyOp`). |
| Ellipsis | `{ s with x := v .. }` | Allows missing fields (ellipsis mode). |
| Type ascription | `{ x := v : T }` | Specifies expected structure type. |
| Field abbreviation | `{ x }` | Expands to `{ x := x }`. |
| Binders and types | `{ f n : Nat := n + 1 }` | Expands to `{ f := fun n => (n + 1 : Nat) }`. |

Sources: [src/Lean/Elab/StructInst.lean:37-64](), [src/Lean/Elab/StructInst.lean:108-115](), [src/Lean/Elab/StructInst.lean:119-122]()

## Elaboration Pipeline Overview

```mermaid
graph TB
    Input["Structure Instance Syntax<br/>`{ s with x := v }`"]
    Macro["Macro Expansion<br/>expandStructInstExpectedType<br/>expandStructInstFields"]
    Parse["Parse Structure View<br/>mkStructView<br/>getStructSources"]
    ModCheck["Check Modify Op<br/>isModifyOp?"]
    ModElab["Elaborate Modify Op<br/>elabModifyOp"]
    Header["Create Constructor Header<br/>mkCtorHeader"]
    Normalize["Normalize Fields<br/>normalizeField"]
    Expand["Expand Fields<br/>expandFields"]
    AddSrc["Add Source Fields<br/>addSourceFields"]
    ElabLoop["Elaborate Fields Loop<br/>loop in StructInstM"]
    Default["Process Default Values<br/>propagateExpectedType"]
    Synth["Synthesize Instances<br/>synthesizeAppInstMVars"]
    Output["Elaborated Expression<br/>mkAppN ctorFn fields"]
    
    Input --> Macro
    Macro --> Parse
    Parse --> ModCheck
    ModCheck -->|"is modify op"| ModElab
    ModCheck -->|"not modify op"| Header
    ModElab --> Output
    Header --> Normalize
    Normalize --> Expand
    Expand --> AddSrc
    AddSrc --> ElabLoop
    ElabLoop --> Default
    Default --> Synth
    Synth --> Output
```

**Elaboration Pipeline for Structure Instances**

The elaboration proceeds in phases:

1. **Macro Expansion**: Transform type ascriptions (`expandStructInstExpectedType`) and expand field syntax like abbreviations or equations (`expandStructInstFields`) [src/Lean/Elab/StructInst.lean:70-132]().
2. **View Creation**: Parse sources and fields into structured views [src/Lean/Elab/StructInst.lean:311-383]().
3. **Modify Op Check**: Detect array indexing operations which are handled as a special case [src/Lean/Elab/StructInst.lean:185-256]().
4. **Constructor Setup**: Determine structure type and flat constructor [src/Lean/Elab/StructInst.lean:385-429]().
5. **Field Normalization**: Convert field indices to names and handle parent projections [src/Lean/Elab/StructInst.lean:432-474]().
6. **Field Expansion**: Process nested fields and duplicate detection [src/Lean/Elab/StructInst.lean:503-546]().
7. **Source Integration**: Add fields from `with` sources [src/Lean/Elab/StructInst.lean:548-573]().
8. **Field Elaboration**: Elaborate each field in `StructInstM` monad [src/Lean/Elab/StructInst.lean:698-915]().
9. **Default Value Processing**: Fill in omitted fields with defaults [src/Lean/Elab/StructInst.lean:917-1024]().
10. **Instance Synthesis**: Synthesize instance implicit parameters using `synthesizeAppInstMVars` [src/Lean/Elab/App.lean:75-80]().

Sources: [src/Lean/Elab/StructInst.lean:70-132](), [src/Lean/Elab/StructInst.lean:1081-1127](), [src/Lean/Elab/App.lean:75-80]()

## Key Data Structures

```mermaid
graph TB
    subgraph "Input Views"
        ESV["ExplicitSourceView<br/>stx: Syntax<br/>fvar: Expr<br/>structName: Name"]
        SV["SourcesView<br/>explicit: Array ExplicitSourceView<br/>implicit: Option Syntax"]
        FV["FieldView<br/>ref: Syntax<br/>lhs: List FieldLHS<br/>val: Term"]
        SIV["StructInstView<br/>ref: Syntax<br/>fields: Array FieldView<br/>sources: SourcesView"]
    end
    
    subgraph "Field LHS Components"
        FLHS["FieldLHS"]
        FN["fieldName<br/>ref + name"]
        PFN["parentFieldName<br/>ref + structName + name"]
        FI["fieldIndex<br/>ref + idx"]
        MO["modifyOp<br/>ref + index"]
    end
    
    subgraph "Expanded Fields"
        EFV["ExpandedFieldVal"]
        T["term stx"]
        P["proj fvarId + stx + parentStructName"]
        S["source fvar"]
        N["nested fieldViews + sources"]
        
        EF["ExpandedField<br/>ref: Syntax<br/>name: Name<br/>val: ExpandedFieldVal"]
        
        EFS["ExpandedFields<br/>(NameMap ExpandedField)"]
    end
    
    subgraph "Elaboration Context & State"
        SIC["StructInstContext<br/>view: StructInstView<br/>ellipsis: Bool<br/>structName: Name<br/>structType: Expr<br/>levels: List Level<br/>params: Array Expr<br/>val: Expr (flat ctor)<br/>fieldViews: ExpandedFields"]
        
        SIS["StructInstState<br/>type: Expr<br/>structNameSet: NameSet<br/>fieldMap: NameMap Expr<br/>fields: Array Expr<br/>instMVars: Array MVarId<br/>liftedFVars: Array Expr"]
    end
    
    SIV --> ESV
    SIV --> SV
    SIV --> FV
    FV --> FLHS
    FLHS --> FN
    FLHS --> PFN
    FLHS --> FI
    FLHS --> MO
    
    EF --> EFV
    EFV --> T
    EFV --> P
    EFV --> S
    EFV --> N
    
    SIC --> SIV
    SIC --> EFS
    EFS --> EF
```

**Data Structure Hierarchy for Structure Instance Elaboration**

- **`StructInstView`**: The initial parsed representation, containing raw syntax for fields and sources [src/Lean/Elab/StructInst.lean:287-292]().
- **`ExpandedFields`**: A `NameMap` of `ExpandedField`, created after normalizing field LHS components and detecting nested fields [src/Lean/Elab/StructInst.lean:485-485]().
- **`ExpandedFieldVal`**: Represents the source of a field value, which can be a raw term, a projection from a parent, an explicit source, or nested field views [src/Lean/Elab/StructInst.lean:476-483]().
- **`StructInstContext`**: Provides read-only context including the structure name, constructor, and expanded fields [src/Lean/Elab/StructInst.lean:575-585]().
- **`StructInstState`**: Tracks mutable state including elaborated fields, instance metavariables, and fields with default values [src/Lean/Elab/StructInst.lean:587-603]().

Sources: [src/Lean/Elab/StructInst.lean:287-309](), [src/Lean/Elab/StructInst.lean:476-608]()

## Field Processing

### Field LHS Normalization

Field left-hand sides (LHS) undergo normalization to handle various syntactic forms:

1. **Numeric indices**: Converted to field names using the structure's field list.
2. **Non-atomic names**: Split into multiple field name components (e.g., `A.B.x` → `[A, B, x]`).
3. **Parent projections**: Consumed if they match a parent projection field, continuing normalization with the parent structure type.

The `normalizeField` function transforms these components into a standardized list for the elaborator [src/Lean/Elab/StructInst.lean:432-474]().

Sources: [src/Lean/Elab/StructInst.lean:432-474]()

### Field Expansion

Field expansion processes the normalized fields to handle nested structures and detect conflicts. The `expandFields` function handles three key scenarios:

1. **Simple fields**: Direct field assignments like `{ x := 5 }`.
2. **Nested fields**: Multi-component paths like `{ x.y := 5 }` where `x` is a parent structure field.
3. **Parent fields**: When assigning to an entire parent like `{ toParent := p }`.

For parent fields, all fields of the parent structure are expanded as `ExpandedFieldVal.proj` entries, using a shared `FVarId` to ensure the parent is elaborated only once [src/Lean/Elab/StructInst.lean:503-546]().

Sources: [src/Lean/Elab/StructInst.lean:503-546]()

## Source Handling

Sources provide fields via the `with` clause. The `addSourceFields` function integrates fields from explicit sources:

1. **Rule**: A missing field comes from the **first** source that can provide it.
2. **Existing fields**: If a field is already assigned, sources are skipped for that field.
3. **Nested fields**: Sources are appended to existing nested field entries for recursive structure instance elaboration.

Sources must be local variables (fvars) and are type-checked to ensure they are of a structure type [src/Lean/Elab/StructInst.lean:135-183](), [src/Lean/Elab/StructInst.lean:548-573]().

Sources: [src/Lean/Elab/StructInst.lean:135-183](), [src/Lean/Elab/StructInst.lean:548-573]()

## Field Elaboration Monad

Field elaboration proceeds in the `StructInstM` monad, which is a stack of `ReaderT StructInstContext`, `StateRefT StructInstState`, and `TermElabM` [src/Lean/Elab/StructInst.lean:605-608]().

Key operations:
- **`loop`**: Traverses structure constructor fields in order, elaborating each [src/Lean/Elab/StructInst.lean:700-720]().
- **`elabStructField`**: Elaborates a single field, handling `ExpandedFieldVal` cases like terms, projections, or nested views [src/Lean/Elab/StructInst.lean:722-774]().
- **`addStructField`**: Records elaborated field and updates the constructor type to allow subsequent fields to depend on it [src/Lean/Elab/StructInst.lean:776-805]().

Sources: [src/Lean/Elab/StructInst.lean:605-608](), [src/Lean/Elab/StructInst.lean:698-805]()

## Default Value Handling

Default values require special treatment due to Lean's support for overridden defaults and forward references.

1. **Collection**: During field elaboration, fields with default values are added to `optParamFields` [src/Lean/Elab/StructInst.lean:592-594]().
2. **Type Propagation**: `propagateExpectedType` uses the structure constructor type to create metavariables for missing fields, allowing defaults to reference other fields [src/Lean/Elab/StructInst.lean:917-951]().
3. **Effective Default**: `getEffectiveDefaultFnForField?` finds the default value, considering overrides in child structures [src/Lean/Meta/Structure.lean:394-449]().
4. **Instantiation**: `instantiateStructDefaultValueFn?` instantiates the default function with universe levels and parameters, providing already-elaborated field values [src/Lean/Elab/StructInst.lean:953-1024]().

Sources: [src/Lean/Elab/StructInst.lean:917-1024](), [src/Lean/Meta/Structure.lean:394-449]()

## Array Modify Operations

Structure instances with array indexing `{ s with arr[i] := v }` are detected by `isModifyOp?` [src/Lean/Elab/StructInst.lean:185-212]().

If detected, the elaborator transforms the syntax into a call to `modifyOp`:
1. **Transformation**: Converted to `s.modifyOp (idx := i) (fun s => v)` [src/Lean/Elab/StructInst.lean:214-256]().
2. **Nested case**: If there are additional LHS components after the array ref, it creates a nested structure instance for the value.

Sources: [src/Lean/Elab/StructInst.lean:185-256]()

## Constructor Selection

The `mkCtorHeader` function sets up the flat constructor for elaboration [src/Lean/Elab/StructInst.lean:385-429]().

1. **Flat constructor**: Uses `<StructName>.mk.flat` to ensure all fields (including parent fields) are explicit parameters.
2. **Universe instantiation**: Creates fresh universe metavariables for the structure's universe parameters.
3. **Parameter processing**: Creates metavariables for structure parameters and unifies with the expected type if provided.
4. **Instance synthesis**: Registers instance implicit metavariables for later synthesis via `synthesizeAppInstMVars` [src/Lean/Elab/App.lean:75-80]().

Sources: [src/Lean/Elab/StructInst.lean:385-429](), [src/Lean/Elab/App.lean:75-80]()

---

