<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Name Resolution System · fetched 2026-11-17 -->

# Name Resolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/rust/resolve/rust-early-name-resolver-2.0.cc](gcc/rust/resolve/rust-early-name-resolver-2.0.cc)
- [gcc/rust/resolve/rust-early-name-resolver-2.0.h](gcc/rust/resolve/rust-early-name-resolver-2.0.h)
- [gcc/rust/resolve/rust-finalized-name-resolution-context.cc](gcc/rust/resolve/rust-finalized-name-resolution-context.cc)
- [gcc/rust/resolve/rust-finalized-name-resolution-context.h](gcc/rust/resolve/rust-finalized-name-resolution-context.h)
- [gcc/rust/resolve/rust-forever-stack.h](gcc/rust/resolve/rust-forever-stack.h)
- [gcc/rust/resolve/rust-forever-stack.hxx](gcc/rust/resolve/rust-forever-stack.hxx)
- [gcc/rust/resolve/rust-identifier-path.cc](gcc/rust/resolve/rust-identifier-path.cc)
- [gcc/rust/resolve/rust-identifier-path.h](gcc/rust/resolve/rust-identifier-path.h)
- [gcc/rust/resolve/rust-name-resolution-context.cc](gcc/rust/resolve/rust-name-resolution-context.cc)
- [gcc/rust/resolve/rust-name-resolution-context.h](gcc/rust/resolve/rust-name-resolution-context.h)
- [gcc/rust/resolve/rust-name-resolution-context.hxx](gcc/rust/resolve/rust-name-resolution-context.hxx)
- [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc](gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc)
- [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.h](gcc/rust/resolve/rust-toplevel-name-resolver-2.0.h)
- [gcc/testsuite/rust/compile/extern_type_item_resolve.rs](gcc/testsuite/rust/compile/extern_type_item_resolve.rs)
- [gcc/testsuite/rust/compile/glob_import_brace.rs](gcc/testsuite/rust/compile/glob_import_brace.rs)
- [gcc/testsuite/rust/compile/name_resolution28.rs](gcc/testsuite/rust/compile/name_resolution28.rs)
- [gcc/testsuite/rust/compile/name_resolution29.rs](gcc/testsuite/rust/compile/name_resolution29.rs)
- [gcc/testsuite/rust/compile/use_3.rs](gcc/testsuite/rust/compile/use_3.rs)
- [gcc/testsuite/rust/compile/use_self_alone_in_list.rs](gcc/testsuite/rust/compile/use_self_alone_in_list.rs)
- [gcc/testsuite/rust/execute/ident_pat_vs_path_1.rs](gcc/testsuite/rust/execute/ident_pat_vs_path_1.rs)
- [gcc/testsuite/rust/execute/ident_pat_vs_path_2.rs](gcc/testsuite/rust/execute/ident_pat_vs_path_2.rs)
- [gcc/testsuite/rust/execute/ident_pat_vs_path_3.rs](gcc/testsuite/rust/execute/ident_pat_vs_path_3.rs)
- [gcc/testsuite/rust/link/extern_crate_alias_0.rs](gcc/testsuite/rust/link/extern_crate_alias_0.rs)
- [gcc/testsuite/rust/link/extern_crate_alias_1.rs](gcc/testsuite/rust/link/extern_crate_alias_1.rs)
- [gcc/testsuite/rust/link/extern_crate_dup_0.rs](gcc/testsuite/rust/link/extern_crate_dup_0.rs)
- [gcc/testsuite/rust/link/extern_crate_dup_1.rs](gcc/testsuite/rust/link/extern_crate_dup_1.rs)
- [gcc/testsuite/rust/link/extern_crate_item_conflict_0.rs](gcc/testsuite/rust/link/extern_crate_item_conflict_0.rs)
- [gcc/testsuite/rust/link/extern_crate_item_conflict_1.rs](gcc/testsuite/rust/link/extern_crate_item_conflict_1.rs)

</details>



## Purpose and Scope

The Name Resolution System implements Rust's complex name resolution semantics for the GCC Rust frontend (`gcc/rust/resolve/`). It resolves identifiers to their definitions across multiple namespaces (values, types, macros, labels) using a multi-pass algorithm centered around the `ForeverStack` persistent scope management data structure [gcc/rust/resolve/rust-name-resolution-context.h:35-138](). This system handles module scoping, imports (including glob imports and rebinds), macro definitions and invocations, variable shadowing, pattern bindings, and lexical scope boundaries.

For information about the broader Rust frontend architecture, see [Rust Frontend](#3.4). For details on import and macro resolution specifically, see [Parsing, AST, and Macro Expansion](#3.4.2).

Sources: [gcc/rust/resolve/rust-name-resolution-context.h:35-138]()

## Architecture Overview

The name resolution system uses a three-pass architecture implemented via `TopLevel` [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.h:32-37](), `Early` [gcc/rust/resolve/rust-early-name-resolver-2.0.h:34-36](), and `Late` name resolvers. These passes operate on a persistent scope tracking data structure called `ForeverStack` [gcc/rust/resolve/rust-forever-stack.h:19-32](). Each pass builds upon the previous one, utilizing re-entrant scoping to revisit scopes created in earlier phases [gcc/rust/resolve/rust-name-resolution-context.h:74-115]().

Title: Three-Pass Name Resolution Flow
```mermaid
graph TB
    AST["ASTCrate[\"AST::Crate\"]"]
    
    subgraph Pass1 ["TopLevel Pass"]
        TL["TopLevelgo[\"TopLevel::go()\"]"]
        TL_Collect["CollectDefinitions[\"Collect Definitions\"]"]
        TL_Import["BuildImportList[\"Build Import List\"]"]
        TL_FS1["ForeverStack1[\"ForeverStack<br/>Build Scope Tree\"]"]
    end
    
    subgraph Pass2 ["Early Pass"]
        E["Earlygo[\"Early::go()\"]"]
        E_Import["ResolveImports[\"Resolve Imports\"]"]
        E_Macro["ResolveMacros[\"Resolve Macros\"]"]
        E_Textual["TextualScope[\"Textual Scope\"]"]
        E_FS2["ForeverStack2[\"ForeverStack<br/>Revisit Scopes\"]"]
    end
    
    subgraph Pass3 ["Late Pass"]
        L["Latego[\"Late::go()\"]"]
        L_Expr["ResolveExpressions[\"Resolve Expressions\"]"]
        L_Type["ResolveTypePaths[\"Resolve Type Paths\"]"]
        L_Label["ResolveLabels[\"Resolve Labels\"]"]
        L_FS3["ForeverStack3[\"ForeverStack<br/>Final Resolution\"]"]
    end
    
    AST --> TL
    TL --> TL_Collect
    TL_Collect --> TL_Import
    TL_Import --> TL_FS1
    
    TL_FS1 --> E
    E --> E_Import
    E --> E_Macro
    E_Macro --> E_Textual
    E_Import --> E_FS2
    E_Textual --> E_FS2
    
    E_FS2 --> L
    L --> L_Expr
    L --> L_Type
    L --> L_Label
    L_Expr --> L_FS3
    L_Type --> L_FS3
    L_Label --> L_FS3
    
    L_FS3 --> Mappings["AnalysisMappings[\"Analysis::Mappings<br/>Resolved Nodes\"]"]
```
Sources: [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.h:29-31](), [gcc/rust/resolve/rust-early-name-resolver-2.0.h:34-46](), [gcc/rust/resolve/rust-late-name-resolver-2.0.h:24-35]()

## ForeverStack: Persistent Scope Tracking

### Design Philosophy

The `ForeverStack` (`ForeverStack<N>`) is the core data structure enabling multi-pass name resolution [gcc/rust/resolve/rust-name-resolution-context.h:74-115](). Unlike traditional scope stacks that push and pop scopes destructively, `ForeverStack` maintains all scopes permanently in a tree of `Node` objects and uses a cursor reference (`cursor_reference`) to navigate between them [gcc/rust/resolve/rust-forever-stack.h:34-125](), [gcc/rust/resolve/rust-forever-stack.hxx:58-98](). This design allows later compiler passes (such as `Early` and `Late`) to revisit and augment scopes created during `TopLevel` resolution [gcc/rust/resolve/rust-name-resolution-context.h:74-115]().

Title: ForeverStack Structural Navigation
```mermaid
graph TB
    Root["RootNode[\"Root Node<br/>Crate Scope<br/>NodeId: crate_id\"]"]
    
    Foo["ModuleFoo[\"Module 'foo'<br/>NodeId: foo_id\"]"]
    Bar["ModuleBar[\"Module 'bar'<br/>NodeId: bar_id\"]"]
    
    Outer["FunctionOuter[\"Function 'outer'<br/>NodeId: outer_id\"]"]
    OuterAnon["AnonymousScope1[\"Anonymous Scope<br/>Function Body\"]"]
    
    Inner["FunctionInner[\"Function 'inner'<br/>NodeId: inner_id\"]"]
    InnerAnon["AnonymousScope2[\"Anonymous Scope<br/>Function Body\"]"]
    
    Another["FunctionAnother[\"Function 'another'<br/>NodeId: another_id\"]"]
    AnotherAnon["AnonymousScope3[\"Anonymous Scope<br/>Function Body\"]"]
    
    Root -->|"Link(foo_id, 'foo')"| Foo
    Foo -->|"Link(bar_id, 'bar')"| Bar
    Bar -->|"Link(outer_id, none)"| Outer
    Outer -->|"Link(ANON, none)"| OuterAnon
    OuterAnon -->|"Link(inner_id, none)"| Inner
    Inner -->|"Link(ANON, none)"| InnerAnon
    Outer -->|"Link(another_id, none)"| Another
    Another -->|"Link(ANON, none)"| AnotherAnon
    
    Cursor["CursorReference[\"Cursor Reference<br/>Current Position\"]"]
    Cursor -.-> Bar
```
Sources: [gcc/rust/resolve/rust-forever-stack.h:34-125](), [gcc/rust/resolve/rust-forever-stack.hxx:58-98]()

### Node and Rib Structure

Each node (`ForeverStackBase::Node`) in the `ForeverStack` hierarchy encapsulates:
- **Per-Namespace Ribs**: Distinct `Rib` instances for `Values`, `Types`, `Labels`, and `Macros` [gcc/rust/resolve/rust-name-resolution-context.cc:207-210]().
- **Children Map**: An unordered map of child nodes indexed by `Link` structs (`NodeId` and optional `Identifier`) [gcc/rust/resolve/rust-forever-stack.hxx:50-56]().
- **Parent Reference**: An optional reference to the parent node (`parent`) [gcc/rust/resolve/rust-forever-stack.hxx:32-35]().

Title: ForeverStack Node Composition
```mermaid
graph LR
    Node["ForeverStackNode[\"ForeverStack::Node\"]"]
    
    ValueRib["ValueRib[\"value_rib<br/>Rib::Kind\"]"]
    TypeRib["TypeRib[\"type_rib<br/>Rib::Kind\"]"]
    LabelRib["LabelRib[\"label_rib<br/>Rib::Kind\"]"]
    MacroRib["MacroRib[\"macro_rib<br/>Rib::Kind\"]"]
    
    Children["ChildrenMap[\"children<br/>map&lt;Link, Node&gt;\"]"]
    
    Link["LinkStruct[\"Link<br/>(NodeId, optional&lt;Identifier&gt;)\"]"]
    
    Node --> ValueRib
    Node --> TypeRib
    Node --> LabelRib
    Node --> MacroRib
    Node --> Children
    
    Children --> Link
    Link --> Node
```
Sources: [gcc/rust/resolve/rust-forever-stack.h:458-534](), [gcc/rust/resolve/rust-name-resolution-context.cc:202-212]()

## Namespace System

Rust name resolution operates across four distinct namespaces (`Namespace`), managed via `NameResolutionContext` [gcc/rust/resolve/rust-name-resolution-context.cc:207-210]():

| Namespace | Contains | Shadowing Allowed | Resolution Rules |
|-----------|----------|-------------------|------------------|
| **Values** | Functions, constants, statics, local variables, function parameters | Yes (for locals) | Cannot cross function boundaries |
| **Types** | Structs, enums, unions, traits, type aliases, modules, type parameters | No (except generics) | Can reference across scopes |
| **Macros** | `macro_rules!`, proc macros, derive macros | Yes | Textual + path-based scoping |
| **Labels** | Loop labels, block labels | Yes | Cannot cross function boundaries |

Sources: [gcc/rust/resolve/rust-name-resolution-context.cc:214-230](), [gcc/rust/resolve/rust-name-resolution-context.h:172-185]()

### Rib Definition Types

Each `Rib` holds definitions categorized into three precedence levels via `Rib::Definition` [gcc/rust/resolve/rust-rib.h:106-169]():
- **Shadowable**: Highest priority (e.g., local variables).
- **Non-Shadowable**: Medium priority (e.g., item declarations).
- **Globbed**: Lowest priority (e.g., items brought in via glob imports).

Title: Rib Definition Lookup Precedence
```mermaid
graph TB
    Lookup["NameLookup[\"Name Lookup\"]"]
    
    Shadowable["ShadowableDefs[\"Shadowable Definitions<br/>ids_shadowable<br/>(Highest Priority)\"]"]
    NonShadowable["NonShadowableDefs[\"Non-Shadowable Definitions<br/>ids_non_shadowable<br/>(Medium Priority)\"]"]
    Globbed["GlobbedDefs[\"Globbed Definitions<br/>ids_globbed<br/>(Lowest Priority)\"]"]
    
    Lookup --> Shadowable
    Shadowable -->|"if empty"| NonShadowable
    NonShadowable -->|"if empty"| Globbed
    
    Shadowable --> Result["ReturnDefinition[\"Return Definition\"]"]
    NonShadowable --> Result
    Globbed --> Result
```
Sources: [gcc/rust/resolve/rust-forever-stack.hxx:127-158](), [gcc/rust/resolve/rust-rib.h:106-169]()

## Pass 1: TopLevel Resolution

### Overview

The `TopLevel` resolver (`TopLevel`) traverses the crate AST once to collect all item definitions and build the initial scope tree structure inside `ForeverStack` [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc:91-105](). It does not perform path resolution or use resolution during this pass [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc:103-115]().

### Key Responsibilities

1. Insert item definitions into their respective namespaces [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc:90-99]().
2. Construct scope nodes using `DefaultResolver` callbacks [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc:109-130]().
3. Collect import declarations (`UseDeclaration`) into `imports_to_resolve` for processing in the `Early` pass [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.h:164-167]().

Title: TopLevel Dispatch Logic
```mermaid
graph TB
    Start["TopLevelGo[\"TopLevel::go(crate)\"]"]
    
    Visit["VisitASTItems[\"Visit AST Items\"]"]
    
    Module["VisitModule[\"visit(Module)\"]"]
    Function["VisitFunction[\"visit(Function)\"]"]
    Struct["VisitStruct[\"visit(StructStruct)\"]"]
    Enum["VisitEnum[\"visit(Enum)\"]"]
    Use["VisitUse[\"visit(UseDeclaration)\"]"]
    Macro["VisitMacro[\"visit(MacroRulesDefinition)\"]"]
    
    ModuleInsert["InsertModule[\"Insert into Types namespace<br/>Push new Rib\"]"]
    FunctionInsert["InsertFunction[\"Insert into Values namespace\"]"]
    StructInsert["InsertStruct[\"Insert into Types namespace<br/>Unit struct: also Values\"]"]
    EnumInsert["InsertEnum[\"Insert into Types namespace<br/>Visit variants\"]"]
    UseCollect["CollectUse[\"Flatten UseTree<br/>Build ImportKind list\"]"]
    MacroInsert["InsertMacro[\"Insert into Macros namespace<br/>If #[macro_export], insert at root\"]"]
    
    Start --> Visit
    Visit --> Module
    Visit --> Function
    Visit --> Struct
    Visit --> Enum
    Visit --> Use
    Visit --> Macro
    
    Module --> ModuleInsert
    Function --> FunctionInsert
    Struct --> StructInsert
    Enum --> EnumInsert
    Use --> UseCollect
    Macro --> MacroInsert
```
Sources: [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc:108-128](), [gcc/rust/resolve/rust-toplevel-name-resolver-2.0.cc:210-230]()

## Pass 2: Early Resolution

### Overview

The `Early` resolver (`Early`) processes import declarations and macro invocations [gcc/rust/resolve/rust-early-name-resolver-2.0.cc:67-87](). It operates in a fixed-point loop alongside macro expansion to handle interdependent imports and generated macros [gcc/rust/resolve/rust-early-name-resolver-2.0.cc:67-87]().

### Import Resolution Process

Title: Early Pass Import Resolution
```mermaid
graph TB
    Start["EarlyGo[\"Early::go(crate)\"]"]
    
    TopLevel["RunTopLevel[\"Run TopLevel::go()<br/>Build scope tree\"]"]
    
    Imports["GetImports[\"Get imports_to_resolve<br/>from TopLevel\"]"]
    
    Resolve["ForUseDec[\"For each UseDeclaration\"]"]
    
    BuildMapping["BuildMapping[\"build_import_mapping()\"]"]
    
    Simple["ResolveSimple[\"resolve_simple_import()<br/>Resolve in all namespaces\"]"]
    Glob["ResolveGlob[\"resolve_glob_import()<br/>Find container module/enum\"]"]
    Rebind["ResolveRebind[\"resolve_rebind_import()<br/>Resolve with alias\"]"]
    
    Finalize["FinalizeImports[\"Finalize imports\"]"]
    
    SimpleFinalize["FinalizeSimple[\"finalize_simple_import()<br/>Insert into Rib\"]"]
    GlobFinalize["FinalizeGlob[\"finalize_glob_import()<br/>GlobbingVisitor\"]"]
    RebindFinalize["FinalizeRebind[\"finalize_rebind_import()<br/>Insert with new name\"]"]
    
    Visit["VisitMacros[\"Visit for macros<br/>textual_scope.push()\"]"]
    
    Start --> TopLevel
    TopLevel --> Imports
    Imports --> Resolve
    Resolve --> BuildMapping
    
    BuildMapping --> Simple
    BuildMapping --> Glob
    BuildMapping --> Rebind
    
    Simple --> Finalize
    Glob --> Finalize
    Rebind --> Finalize
    
    Finalize --> SimpleFinalize
    Finalize --> GlobFinalize
    Finalize --> RebindFinalize
    
    RebindFinalize --> Visit
```
Sources: [gcc/rust/resolve/rust-early-name-resolver-2.0.cc:116-131](), [gcc/rust/resolve/rust-early-name-resolver-2.0.cc:198-232]()

### Textual Macro Scoping

Macros are resolved using a combination of path resolution and textual scoping. `Early::TextualScope` manages a lexical stack of macro definitions (`scopes`), allowing inner macro definitions to shadow outer ones lexically [gcc/rust/resolve/rust-early-name-resolver-2.0.cc:221-252](), [gcc/rust/resolve/rust-early-name-resolver-2.0.h:191-202]().

Sources: [gcc/rust/resolve/rust-early-name-resolver-2.0.h:191-202](), [gcc/rust/resolve/rust-early-name-resolver-2.0.cc:79-83]()

## Pass 3: Late Resolution

### Overview

The `Late` resolver (`Late`) performs full name resolution for expressions, statements, type paths, and labels, validating scoping rules, variable usage, and pattern bindings [gcc/rust/resolve/rust-late-name-resolver-2.0.cc:44-49]().

### Pattern Binding Tracking

The `Late` pass utilizes `BindingLayer` to track pattern bindings across product and or-patterns (`|`), verifying that variables are bound consistently and across all pattern alternatives [gcc/rust/resolve/rust-late-name-resolver-2.0.cc:28-126]().

Title: Late Pass Pattern Resolution
```mermaid
graph TB
    Pattern["PatternNode[\"Pattern Node\"]"]
    
    Enter["EnterBinding[\"ctx.bindings.enter(source)\"]"]
    
    Source["BindingSource[\"BindingSource<br/>Match, Let, IfLet, WhileLet, For, Param\"]"]
    
    Visit["VisitPattern[\"Visit pattern\"]"]
    
    IdentPat["IdentifierPattern[\"IdentifierPattern\"]"]
    AltPat["AltPattern[\"AltPattern (|)\"]"]
    
    CheckDup["CheckBound[\"is_and_bound()?<br/>Error E0415/E0416\"]"]
    Insert["InsertIdent[\"insert_ident(name, locus, is_ref, is_mut)\"]"]
    
    AltEnter["AltPush[\"push(Binding::Kind::Or)\"]"]
    AltExit["AltMerge[\"merge()<br/>Check consistent bindings\"]"]
    
    Exit["ExitBinding[\"ctx.bindings.exit()\"]"]
    
    Pattern --> Enter
    Enter --> Source
    Source --> Visit
    
    Visit --> IdentPat
    Visit --> AltPat
    
    IdentPat --> CheckDup
    CheckDup --> Insert
    
    AltPat --> AltEnter
    AltEnter --> AltExit
    
    Insert --> Exit
    AltExit --> Exit
```
Sources: [gcc/rust/resolve/rust-late-name-resolver-2.0.cc:91-103](), [gcc/rust/resolve/rust-late-name-resolver-2.0.cc:217-227](), [gcc/rust/resolve/rust-name-resolution-context.cc:28-71]()

## Path Resolution Algorithm

### Segment Resolution

`NameResolutionContext::resolve_path` implements path traversal across `ForeverStack` nodes, handling path prefixes (`crate`, `self`, `super`, and lang items) [gcc/rust/resolve/rust-name-resolution-context.hxx:53-190]().

Title: Path Resolution Logic
```mermaid
graph TB
    Start["ResolvePath[\"resolve_path(segments)\"]"]
    
    SingleSeg["SingleSegment[\"segments.size() == 1?\"]"]
    
    GetDirect["GetDirect[\"get(segment)<br/>then get_lang_prelude()\"]"]
    
    StartPoint["FindStartingPoint[\"find_starting_point()<br/>Handle crate/self/super\"]"]
    
    Crate["CratePath[\"'crate' -> root\"]"]
    Self["SelfPath[\"'self' -> closest module\"]"]
    Super["SuperPath[\"'super' -> parent module<br/>Can have multiple\"]"]
    
    ResolveSegs["ResolveSegments[\"resolve_segments()<br/>Walk children and ribs\"]"]
    
    FinalSeg["ResolveFinalSeg[\"resolve_final_segment()\"]"]
    
    Result["ReturnDef[\"Return Definition\"]"]
    
    Start --> SingleSeg
    
    SingleSeg -->|"yes"| GetDirect
    SingleSeg -->|"no"| StartPoint
    
    StartPoint --> Crate
    StartPoint --> Self
    StartPoint --> Super
    
    Crate --> ResolveSegs
    Self --> ResolveSegs
    Super --> ResolveSegs
    
    ResolveSegs --> FinalSeg
    FinalSeg --> Result
    
    GetDirect --> Result
```
Sources: [gcc/rust/resolve/rust-name-resolution-context.hxx:138-190](), [gcc/rust/resolve/rust-name-resolution-context.hxx:192-221]()

## NameResolutionContext API

### Core Operations

The `NameResolutionContext` class provides the central API used by resolvers and subsequent compiler passes [gcc/rust/resolve/rust-name-resolution-context.h:188-212](), [gcc/rust/resolve/rust-finalized-name-resolution-context.h:42-97]():

| Operation | Purpose | Namespace-Specific |
|-----------|---------|-------------------|
| `insert(name, id, ns)` | Insert non-shadowable definition | Yes [gcc/rust/resolve/rust-name-resolution-context.cc:214-230]() |
| `insert_shadowable(name, id, ns)` | Insert shadowable definition | Yes [gcc/rust/resolve/rust-name-resolution-context.cc:243-259]() |
| `insert_variant(name, id)` | Insert enum variant | No [gcc/rust/resolve/rust-name-resolution-context.cc:233-240]() |
| `resolve_path(path, ns)` | Resolve a path to its definition | Yes [gcc/rust/resolve/rust-name-resolution-context.hxx:53-64]() |

Sources: [gcc/rust/resolve/rust-name-resolution-context.h:188-212](), [gcc/rust/resolve/rust-name-resolution-context.cc:201-212]()

---

