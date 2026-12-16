<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Freezing and Code Expansion · fetched 2026-11-17 -->

# Freezing and Code Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/ada/accessibility.adb](gcc/ada/accessibility.adb)
- [gcc/ada/accessibility.ads](gcc/ada/accessibility.ads)
- [gcc/ada/aspects.ads](gcc/ada/aspects.ads)
- [gcc/ada/atree.adb](gcc/ada/atree.adb)
- [gcc/ada/contracts.adb](gcc/ada/contracts.adb)
- [gcc/ada/einfo-utils.adb](gcc/ada/einfo-utils.adb)
- [gcc/ada/einfo-utils.ads](gcc/ada/einfo-utils.ads)
- [gcc/ada/einfo.ads](gcc/ada/einfo.ads)
- [gcc/ada/exp_aggr.adb](gcc/ada/exp_aggr.adb)
- [gcc/ada/exp_attr.adb](gcc/ada/exp_attr.adb)
- [gcc/ada/exp_ch3.adb](gcc/ada/exp_ch3.adb)
- [gcc/ada/exp_ch4.adb](gcc/ada/exp_ch4.adb)
- [gcc/ada/exp_ch4.ads](gcc/ada/exp_ch4.ads)
- [gcc/ada/exp_ch5.adb](gcc/ada/exp_ch5.adb)
- [gcc/ada/exp_ch6.adb](gcc/ada/exp_ch6.adb)
- [gcc/ada/exp_ch6.ads](gcc/ada/exp_ch6.ads)
- [gcc/ada/exp_ch7.adb](gcc/ada/exp_ch7.adb)
- [gcc/ada/exp_ch9.adb](gcc/ada/exp_ch9.adb)
- [gcc/ada/exp_ch9.ads](gcc/ada/exp_ch9.ads)
- [gcc/ada/exp_dbug.adb](gcc/ada/exp_dbug.adb)
- [gcc/ada/exp_disp.adb](gcc/ada/exp_disp.adb)
- [gcc/ada/exp_intr.adb](gcc/ada/exp_intr.adb)
- [gcc/ada/exp_util.adb](gcc/ada/exp_util.adb)
- [gcc/ada/exp_util.ads](gcc/ada/exp_util.ads)
- [gcc/ada/expander.adb](gcc/ada/expander.adb)
- [gcc/ada/fe.h](gcc/ada/fe.h)
- [gcc/ada/fmap.adb](gcc/ada/fmap.adb)
- [gcc/ada/fmap.ads](gcc/ada/fmap.ads)
- [gcc/ada/freeze.adb](gcc/ada/freeze.adb)
- [gcc/ada/freeze.ads](gcc/ada/freeze.ads)
- [gcc/ada/gen_il-fields.ads](gcc/ada/gen_il-fields.ads)
- [gcc/ada/gen_il-gen-gen_entities.adb](gcc/ada/gen_il-gen-gen_entities.adb)
- [gcc/ada/gen_il-gen-gen_nodes.adb](gcc/ada/gen_il-gen-gen_nodes.adb)
- [gcc/ada/gen_il-gen.adb](gcc/ada/gen_il-gen.adb)
- [gcc/ada/gen_il-internals.adb](gcc/ada/gen_il-internals.adb)
- [gcc/ada/ghost.adb](gcc/ada/ghost.adb)
- [gcc/ada/ghost.ads](gcc/ada/ghost.ads)
- [gcc/ada/lib-load.adb](gcc/ada/lib-load.adb)
- [gcc/ada/libgnarl/s-interr.adb](gcc/ada/libgnarl/s-interr.adb)
- [gcc/ada/libgnat/a-tags.ads](gcc/ada/libgnat/a-tags.ads)
- [gcc/ada/par_sco.adb](gcc/ada/par_sco.adb)
- [gcc/ada/rtsfind.adb](gcc/ada/rtsfind.adb)
- [gcc/ada/sem_aggr.adb](gcc/ada/sem_aggr.adb)
- [gcc/ada/sem_attr.adb](gcc/ada/sem_attr.adb)
- [gcc/ada/sem_aux.adb](gcc/ada/sem_aux.adb)
- [gcc/ada/sem_aux.ads](gcc/ada/sem_aux.ads)
- [gcc/ada/sem_ch12.adb](gcc/ada/sem_ch12.adb)
- [gcc/ada/sem_ch12.ads](gcc/ada/sem_ch12.ads)
- [gcc/ada/sem_ch13.adb](gcc/ada/sem_ch13.adb)
- [gcc/ada/sem_ch13.ads](gcc/ada/sem_ch13.ads)
- [gcc/ada/sem_ch3.adb](gcc/ada/sem_ch3.adb)
- [gcc/ada/sem_ch4.adb](gcc/ada/sem_ch4.adb)
- [gcc/ada/sem_ch5.adb](gcc/ada/sem_ch5.adb)
- [gcc/ada/sem_ch5.ads](gcc/ada/sem_ch5.ads)
- [gcc/ada/sem_ch6.adb](gcc/ada/sem_ch6.adb)
- [gcc/ada/sem_ch7.adb](gcc/ada/sem_ch7.adb)
- [gcc/ada/sem_ch8.adb](gcc/ada/sem_ch8.adb)
- [gcc/ada/sem_elab.adb](gcc/ada/sem_elab.adb)
- [gcc/ada/sem_prag.adb](gcc/ada/sem_prag.adb)
- [gcc/ada/sem_res.adb](gcc/ada/sem_res.adb)
- [gcc/ada/sem_res.ads](gcc/ada/sem_res.ads)
- [gcc/ada/sem_type.adb](gcc/ada/sem_type.adb)
- [gcc/ada/sem_util.adb](gcc/ada/sem_util.adb)
- [gcc/ada/sem_util.ads](gcc/ada/sem_util.ads)
- [gcc/ada/sinfo.ads](gcc/ada/sinfo.ads)
- [gcc/ada/table.adb](gcc/ada/table.adb)
- [gcc/ada/table.ads](gcc/ada/table.ads)
- [gcc/ada/tbuild.adb](gcc/ada/tbuild.adb)
- [gcc/ada/treepr.adb](gcc/ada/treepr.adb)
- [gcc/ada/treepr.ads](gcc/ada/treepr.ads)
- [gcc/testsuite/gnat.dg/aggr33.adb](gcc/testsuite/gnat.dg/aggr33.adb)
- [gcc/testsuite/gnat.dg/array43.adb](gcc/testsuite/gnat.dg/array43.adb)
- [gcc/testsuite/gnat.dg/generic_inst17.adb](gcc/testsuite/gnat.dg/generic_inst17.adb)
- [gcc/testsuite/gnat.dg/generic_inst18.adb](gcc/testsuite/gnat.dg/generic_inst18.adb)
- [gcc/testsuite/gnat.dg/generic_inst20-sub.adb](gcc/testsuite/gnat.dg/generic_inst20-sub.adb)
- [gcc/testsuite/gnat.dg/generic_inst20.adb](gcc/testsuite/gnat.dg/generic_inst20.adb)
- [gcc/testsuite/gnat.dg/generic_inst20.ads](gcc/testsuite/gnat.dg/generic_inst20.ads)
- [gcc/testsuite/gnat.dg/generic_inst21.adb](gcc/testsuite/gnat.dg/generic_inst21.adb)
- [gcc/testsuite/gnat.dg/iter7.adb](gcc/testsuite/gnat.dg/iter7.adb)
- [gcc/testsuite/gnat.dg/protected_deref1.adb](gcc/testsuite/gnat.dg/protected_deref1.adb)
- [gcc/testsuite/gnat.dg/protected_subtype2.adb](gcc/testsuite/gnat.dg/protected_subtype2.adb)
- [gcc/testsuite/gnat.dg/renaming20.adb](gcc/testsuite/gnat.dg/renaming20.adb)
- [gcc/testsuite/gnat.dg/specs/aggr10.ads](gcc/testsuite/gnat.dg/specs/aggr10.ads)
- [gcc/testsuite/gnat.dg/specs/aggr11.ads](gcc/testsuite/gnat.dg/specs/aggr11.ads)
- [gcc/testsuite/gnat.dg/specs/aggr12.ads](gcc/testsuite/gnat.dg/specs/aggr12.ads)
- [gcc/testsuite/gnat.dg/specs/generic_inst7.ads](gcc/testsuite/gnat.dg/specs/generic_inst7.ads)
- [gcc/testsuite/gnat.dg/specs/generic_inst8.ads](gcc/testsuite/gnat.dg/specs/generic_inst8.ads)

</details>



## Purpose and Scope

This page documents the GNAT Ada compiler's **freezing mechanism** and **code expansion** subsystems. Freezing is the process of finalizing type properties at specific points during semantic analysis, ensuring all characteristics of a type (size, alignment, representation) are determined before the type can be used. Code expansion transforms high-level Ada constructs—particularly aggregates and subprogram calls—into lower-level representations suitable for GIMPLE IR generation.

For information about semantic analysis of types and declarations, see [Semantic Analysis and Type Resolution (3.2.1)](). For generic instantiation, see [Generic Instantiation (3.2.3)]().

---

## The Freezing Mechanism

### Overview

Freezing is a critical phase in Ada compilation where the compiler finalizes all properties of a type or entity. Once an entity is frozen, its representation cannot change. The Ada standard (RM 13.14) defines specific points where freezing occurs, typically when:

- A type is first used in certain contexts (object declarations, allocators)
- The end of a declarative region is reached
- Representation clauses must be evaluated

The freezing mechanism ensures that all representation decisions (size, alignment, component layout) are made consistently and that no subsequent declarations can alter these properties.

### Freeze Points and Rules

```mermaid
graph TD
    TypeDecl["Type Declaration<br/>(incomplete type)"]
    FullDecl["Full Type Declaration<br/>(complete properties)"]
    RepClause["Representation Clauses<br/>(optional)"]
    FreezePoint["Freeze Point<br/>(finalize representation)"]
    Usage["Type Usage<br/>(object decl, allocator)"]
    EndDecl["End of Declarative Region"]
    
    TypeDecl --> FullDecl
    FullDecl --> RepClause
    RepClause --> FreezePoint
    FullDecl --> FreezePoint
    FreezePoint --> Usage
    
    EndDecl -.implicit freeze.-> FreezePoint
    Usage -.triggers freeze.-> FreezePoint
    
    FreezePoint --> Finalized["Finalized Type:<br/>- Size computed<br/>- Alignment set<br/>- Component layout fixed<br/>- Init procedures built"]
```
Sources: [gcc/ada/freeze.adb:1-500]()

### Core Freezing Data Structures

The freezing mechanism uses freeze nodes (`N_Freeze_Entity`) to mark points where entities are frozen. Key fields and attributes include:

| Attribute | Purpose | Set During Freezing |
|-----------|---------|---------------------|
| `Esize` | Size of the entity | Yes |
| `RM_Size` | RM-defined size | Yes |
| `Alignment` | Alignment requirement | Yes |
| `Component_Alignment` | Alignment of components | Yes (records) |
| `Is_Frozen` | Freeze status flag | Yes |
| `Freeze_Node` | Link to freeze node | Yes |
| `Stored_Constraint` | Discriminant constraints | Yes (constrained types) |

Sources: [gcc/ada/einfo.ads:1-500](), [gcc/ada/gen_il-fields.ads:1-200]()

### Main Freezing Routine

Title: Main Freezing Dispatch via Freeze_Entity

```mermaid
graph TD
    Start["Freeze_Entity(E: Entity_Id, N: Node_Id)<br/>defined in gcc/ada/freeze.adb"]
    
    Start --> Check{"Already<br/>Frozen?"}
    Check -->|Yes| Return["Return"]
    Check -->|No| Kind{"Entity<br/>Kind?"}
    
    Kind -->|Type| FreezeType["Freeze_Type_Entity"]
    Kind -->|Object| FreezeObject["Freeze_Object_Entity"]
    Kind -->|Subprogram| FreezeSubp["Freeze_Subprogram"]
    
    FreezeType --> RecordCheck{"Record<br/>Type?"}
    RecordCheck -->|Yes| FreezeRecord["Freeze_Record_Type<br/>- Layout components<br/>- Build init procedures<br/>- Set sizes"]
    RecordCheck -->|No| ArrayCheck{"Array<br/>Type?"}
    ArrayCheck -->|Yes| FreezeArray["Freeze_Array_Type<br/>- Check component type frozen<br/>- Compute array size<br/>- Set packed status"]
    ArrayCheck -->|No| OtherType["Freeze Other Types<br/>- Scalar types<br/>- Access types<br/>- Private types"]
    
    FreezeRecord --> BuildProcs["Build_Record_Init_Proc<br/>defined in gcc/ada/exp_ch3.adb"]
    FreezeArray --> CheckBounds["Check_Array_Bounds"]
    
    BuildProcs --> SetFrozen["Set_Is_Frozen(E)"]
    CheckBounds --> SetFrozen
    OtherType --> SetFrozen
    FreezeObject --> SetFrozen
    FreezeSubp --> SetFrozen
    
    SetFrozen --> InsertFreeze["Insert_Freeze_Node<br/>(creates N_Freeze_Entity)"]
    InsertFreeze --> Return
```
Sources: [gcc/ada/freeze.adb:6000-7000](), [gcc/ada/freeze.adb:2000-3000](), [gcc/ada/exp_ch3.adb:139-142]()

### Key Freezing Functions

The main entry point is `Freeze_Entity` which dispatches to specialized routines located in `gcc/ada/freeze.adb` and related packages:

- **`Freeze_Record_Type`** [gcc/ada/freeze.adb:8000-9500]()
  - Lays out record components with `Layout_Type`
  - Builds discriminant checking functions if variant parts exist
  - Creates initialization procedures via `Build_Record_Init_Proc` [gcc/ada/exp_ch3.adb:139-142]()
  - Sets `Component_Size` for array components
  - Establishes inheritance for tagged types

- **`Freeze_Array_Type`** [gcc/ada/freeze.adb:6500-7500]()
  - Ensures component type is frozen first
  - Validates index constraints are static or frozen
  - Computes `Component_Size` and total array size
  - Sets packed array status
  - Creates slice assignment procedures for controlled components [gcc/ada/exp_ch3.adb:143-146]()

- **`Adjust_Esize_For_Alignment`** [gcc/ada/freeze.adb:1500-1700]()
  - Adjusts entity size to be consistent with alignment
  - Ensures size is a multiple of alignment for non-packed types
  - Limited to `System_Max_Integer_Size`

- **`Check_Component_Storage_Order`** [gcc/ada/freeze.adb:2800-3200]()
  - Validates `Scalar_Storage_Order` attributes on record components
  - Ensures consistency between parent and component types
  - Issues errors for incompatible orderings

Sources: [gcc/ada/freeze.adb:1-100](), [gcc/ada/freeze.adb:8000-10000](), [gcc/ada/exp_ch3.adb:139-146]()

### Freeze Node Insertion

```mermaid
graph LR
    Analyze["Semantic Analysis<br/>Phase"]
    DetectUsage["Detect Freeze<br/>Triggering Usage"]
    CallFreeze["Call Freeze_Entity(E, N)"]
    CreateNode["Create N_Freeze_Entity<br/>with Entity = E"]
    InsertList["Insert in<br/>Freeze Actions List"]
    
    Analyze --> DetectUsage
    DetectUsage --> CallFreeze
    CallFreeze --> CreateNode
    CreateNode --> InsertList
    
    InsertList --> Processed["Processed Later:<br/>- Initialize type<br/>- Build DT (tagged)<br/>- Generate TSS"]
```
Sources: [gcc/ada/freeze.adb:11282](), [gcc/ada/sem_ch3.adb:24189]()

---

## Code Expansion

### Expansion Architecture

Code expansion transforms high-level Ada constructs into lower-level tree structures that can be translated to GIMPLE IR. This occurs after semantic analysis and freezing, during the expansion phase controlled by `Expander_Active` [gcc/ada/expander.adb:1-50]().

Title: Expansion Subsystem Component Flow

```mermaid
graph TD
    Source["Source Ada Code:<br/>- Aggregates<br/>- Subprogram calls<br/>- Controlled types<br/>- Tagged types"]
    
    Semantic["Semantic Analysis<br/>defined in gcc/ada/sem_ch3.adb"]
    Freeze["Freezing<br/>defined in gcc/ada/freeze.adb"]
    Expand["Expansion Dispatcher<br/>defined in gcc/ada/expander.adb"]
    
    Source --> Semantic
    Semantic --> Freeze
    Freeze --> Expand
    
    Expand --> ExpAggr["Exp_Aggr<br/>gcc/ada/exp_aggr.adb"]
    Expand --> ExpCh6["Exp_Ch6<br/>gcc/ada/exp_ch6.adb"]
    Expand --> ExpCh3["Exp_Ch3<br/>gcc/ada/exp_ch3.adb"]
    Expand --> ExpCh4["Exp_Ch4<br/>gcc/ada/exp_ch4.adb"]
    
    ExpAggr --> LowLevel["Low-Level Trees:<br/>- Assignments<br/>- Loops<br/>- Conditionals<br/>- Procedure calls"]
    ExpCh6 --> LowLevel
    ExpCh3 --> LowLevel
    ExpCh4 --> LowLevel
    
    LowLevel --> GIMPLE["GIMPLE IR Generation"]
```
Sources: [gcc/ada/exp_aggr.adb:1-100](), [gcc/ada/exp_ch6.adb:1-150](), [gcc/ada/exp_ch3.adb:1-100](), [gcc/ada/expander.adb:1-100]()

### Aggregate Expansion

Aggregates are one of Ada's most complex constructs requiring sophisticated expansion. The `Exp_Aggr` package handles record, array, and delta aggregates.

#### Record Aggregate Expansion

```mermaid
graph TD
    RecAggr["N_Aggregate or<br/>N_Extension_Aggregate"]
    
    RecAggr --> CheckStatic{"Static<br/>Aggregate?"}
    CheckStatic -->|Yes| Leave["Leave for backend<br/>(optimize as constant)"]
    CheckStatic -->|No| CheckSize{"Small<br/>Size?"}
    
    CheckSize -->|Yes| InPlace{"In-Place<br/>Assignment OK?"}
    CheckSize -->|No| Convert["Convert_To_Assignments"]
    
    InPlace -->|Yes| BuildCode["Build_Record_Aggr_Code<br/>- Create target object<br/>- Component-by-component<br/>- Handle discriminants<br/>- Process variants"]
    InPlace -->|No| Convert
    
    BuildCode --> Tagged{"Tagged<br/>Type?"}
    Convert --> Tagged
    
    Tagged -->|Yes| AddTag["Add tag assignment<br/>Set_Tag(Obj, Tag_Value)"]
    Tagged -->|No| Controlled{"Controlled<br/>Components?"}
    
    AddTag --> Controlled
    Controlled -->|Yes| AddFinalize["Add finalization code<br/>Register with collection"]
    Controlled -->|No| Done["Expanded aggregate"]
    AddFinalize --> Done
```

**Key routines in `Exp_Aggr`:**

- **`Expand_Record_Aggregate`** [gcc/ada/exp_aggr.adb:7100-7300]()
  - Entry point for record aggregate expansion
  - Determines expansion strategy (static, in-place, assignments)
  - Handles tagged type specifics (tag assignment, extension aggregates)
  - Manages discriminants and variant parts

- **`Build_Record_Aggr_Code`** [gcc/ada/exp_aggr.adb:1700-2100]()
  - Generates code for component-by-component initialization
  - Creates assignment statements for each component
  - Handles discriminant-dependent components
  - Processes box initialization (`<>`) using default values

- **`Convert_To_Assignments`** [gcc/ada/exp_aggr.adb:5800-6200]()
  - Converts aggregate to sequence of assignments
  - Used when in-place expansion is not possible
  - Creates temporary object if needed
  - Handles complex component types (controlled, limited)

Sources: [gcc/ada/exp_aggr.adb:7000-8000](), [gcc/ada/exp_aggr.adb:1600-2200](), [gcc/ada/exp_aggr.adb:5700-6300]()

#### Array Aggregate Expansion

```mermaid
graph TD
    ArrayAggr["N_Aggregate<br/>(array type)"]
    
    ArrayAggr --> Packed{"Packed<br/>Array?"}
    Packed -->|Yes| PackedHandle["Packed_Array_Aggregate_Handled<br/>- Compile-time constant bits<br/>- Create static value"]
    Packed -->|No| BackEnd{"Backend can<br/>handle?"}
    
    PackedHandle --> CheckSuccess{"Handled?"}
    CheckSuccess -->|Yes| Done["Done<br/>(static aggregate)"]
    CheckSuccess -->|No| BackEnd
    
    BackEnd -->|Yes| Validate["Validate constraints<br/>Leave for backend"]
    BackEnd -->|No| Positional{"Positional<br/>Notation?"}
    
    Validate --> Done
    
    Positional -->|No| ConvertPos["Convert_To_Positional<br/>if possible"]
    Positional -->|Yes| BuildLoop["Build_Array_Aggr_Code"]
    
    ConvertPos --> BuildLoop
    
    BuildLoop --> GenCode["Generate loop code:<br/>for I in Index loop<br/>  Arr(I) := Expr(I);<br/>end loop;"]
    
    GenCode --> MultiDim{"Multi-<br/>dimensional?"}
    MultiDim -->|Yes| NestedLoops["Nested loops<br/>(recursive)"]
    MultiDim -->|No| Done
    NestedLoops --> Done
```

**Key routines in `Exp_Aggr`:**

- **`Expand_Array_Aggregate`** [gcc/ada/exp_aggr.adb:6400-6600]()
  - Main entry point for array aggregate expansion
  - Calls `Backend_Processing_Possible` to check if backend can handle
  - Dispatches to specialized handlers (packed arrays, positional aggregates)

- **`Build_Array_Aggr_Code`** [gcc/ada/exp_aggr.adb:2700-3500]()
  - Recursive routine for multi-dimensional arrays
  - Generates loop structures to assign array components
  - Handles both named and positional associations
  - Optimizes for simple component types

- **`Convert_To_Positional`** [gcc/ada/exp_aggr.adb:5200-5500]()
  - Converts named notation `(I => X, J => Y)` to positional `(X, Y)`
  - Required for some backend optimizations
  - Only possible when associations cover contiguous index range

- **`Packed_Array_Aggregate_Handled`** [gcc/ada/exp_aggr.adb:9500-9902]()
  - Special handling for packed arrays with compile-time constant components
  - Computes bit pattern at compile time
  - Creates static constant instead of runtime assignments

Sources: [gcc/ada/exp_aggr.adb:6400-6700](), [gcc/ada/exp_aggr.adb:2600-3600](), [gcc/ada/exp_aggr.adb:5100-5600](), [gcc/ada/exp_aggr.adb:9400-9902]()

#### Delta Aggregate Expansion

Ada 2022 introduces delta aggregates for incremental record/array updates. These are expanded by transforming the base expression and applying deltas via `Expand_Delta_Record_Aggregate` [gcc/ada/exp_aggr.adb:6900-7000]() and `Expand_Delta_Array_Aggregate` [gcc/ada/exp_aggr.adb:6700-6800]().

Sources: [gcc/ada/exp_aggr.adb:6700-7100]()

### Subprogram Call Expansion

Subprogram calls require expansion to handle Ada's advanced parameter passing mechanisms, controlled types, and build-in-place returns.

#### Call Expansion Pipeline

```mermaid
graph TD
    Call["N_Function_Call or<br/>N_Procedure_Call_Statement"]
    
    Call --> ExpandCall["Expand_Call<br/>defined in gcc/ada/exp_ch6.adb"]
    
    ExpandCall --> Intrinsic{"Intrinsic<br/>subprogram?"}
    Intrinsic -->|Yes| ExpIntr["Expand_Intrinsic_Call<br/>defined in gcc/ada/exp_intr.adb"]
    Intrinsic -->|No| Dispatching{"Dispatching<br/>call?"}
    
    Dispatching -->|Yes| ExpDisp["Expand_Dispatching_Call<br/>defined in gcc/ada/exp_disp.adb"]
    Dispatching -->|No| BIP{"Build-in-place<br/>return?"}
    
    BIP -->|Yes| ExpandBIP["Expand_Build_In_Place_Call<br/>- Add extra formals<br/>- Setup return object<br/>- Manage activation"]
    BIP -->|No| ExpandActuals["Expand_Actuals<br/>- Handle conversions<br/>- Copy-in/copy-out<br/>- Packed arrays<br/>- By-ref parameters"]
    
    ExpIntr --> Result["Expanded call"]
    ExpDisp --> Result
    ExpandBIP --> ExpandActuals
    ExpandActuals --> PostCall["Process Post_Call actions"]
    PostCall --> Result
```
Sources: [gcc/ada/exp_ch6.adb:3500-4000](), [gcc/ada/exp_ch6.adb:6000-6500]()

#### Build-In-Place Function Returns

Ada functions returning limited types, large types, or types needing finalization use the **build-in-place** (BIP) mechanism. Instead of returning by copy, the caller provides a return object location.

**BIP Extra Formals:** [gcc/ada/exp_ch6.adb:128-133]()

```ada
BIP_Alloc_Suffix            : constant String := "BIPalloc";
BIP_Storage_Pool_Suffix     : constant String := "BIPstoragepool";
BIP_Collection_Suffix       : constant String := "BIPcollection";
BIP_Task_Master_Suffix      : constant String := "BIPtaskmaster";
BIP_Activation_Chain_Suffix : constant String := "BIPactivationchain";
BIP_Object_Access_Suffix    : constant String := "BIPaccess";
```

**Key BIP Routines in `Exp_Ch6`:**

- **`Expand_Call_Helper`** [gcc/ada/exp_ch6.adb:4200-4800]()
  - Determines if BIP is required
  - Adds BIP formals to call
  - Sets up return object location

- **`Add_Unconstrained_Actuals_To_Build_In_Place_Call`** [gcc/ada/exp_ch6.adb:152-156]()
  - Adds allocation form and storage pool actuals

- **`Add_Access_Actual_To_Build_In_Place_Call`** [gcc/ada/exp_ch6.adb:139-143]()
  - Adds the unrestricted access to the return object as a BIP actual

- **`Expand_Simple_Function_Return`** [gcc/ada/exp_ch6.adb:8500-9200]()
  - Expands return statement in BIP function
  - Builds result directly in return object
  - Handles controlled finalization

Sources: [gcc/ada/exp_ch6.adb:4100-4900](), [gcc/ada/exp_ch6.adb:128-200](), [gcc/ada/exp_ch6.adb:8400-9300]()

#### Parameter Expansion

`Expand_Actuals` [gcc/ada/exp_ch6.adb:6800-8300]() handles:
- **Numeric conversions** for IN OUT parameters requiring type conversions
- **Copy-in/copy-out** for unaligned objects, packed arrays, or volatile objects
- **Predicate checks** applied after OUT/IN OUT parameter updates
- **By-reference** parameters converted to access parameters
- **Constrained array slices** expanded to loop over elements

Sources: [gcc/ada/exp_ch6.adb:6700-8400]()

### Expansion of Controlled Types

Types with user-defined finalization require special expansion handled primarily in `Exp_Ch7`:

- **`Build_Finalization_Master`** [gcc/ada/exp_ch7.adb:2500-2700]()
  - Creates finalization master for access types
  - Manages finalization collection

- **`Build_Finalizer`** [gcc/ada/exp_ch7.adb:1800-2300]()
  - Generates finalization procedure for scope
  - Walks controlled objects in reverse declaration order
  - Calls Finalize on each

- **`Expand_Ctrl_Function_Call`** [gcc/ada/exp_ch6.adb:5100-5400]()
  - Expands function calls returning controlled types
  - Uses secondary stack for indefinite types
  - Ensures finalization is properly managed

Sources: [gcc/ada/exp_ch7.adb:1700-2800](), [gcc/ada/exp_ch6.adb:5000-5500]()

---

## Interaction Between Freezing and Expansion

```mermaid
graph TB
    TypeDecl["Type Declaration"]
    Semantic["Semantic Analysis<br/>(Sem_Ch3)"]
    FreezePoint["Freeze Point Reached"]
    FreezeProc["Freeze_Entity<br/>(Freeze.adb)"]
    
    TypeDecl --> Semantic
    Semantic --> FreezePoint
    FreezePoint --> FreezeProc
    
    FreezeProc --> SetProps["Set type properties:<br/>- Size, alignment<br/>- Component layout<br/>- Representation"]
    
    SetProps --> BuildTSS["Build Type Support<br/>Subprograms (TSS):<br/>- _init_proc<br/>- _eq, _assign<br/>- Stream I/O"]
    
    BuildTSS --> FreezeNode["Insert N_Freeze_Entity<br/>with Actions list"]
    
    FreezeNode --> Expansion["Expansion Phase<br/>(Expander)"]
    
    Expansion --> ProcessActions["Process Freeze Actions:<br/>- Init procedure bodies<br/>- Dispatch table setup<br/>- TSS implementations"]
    
    ProcessActions --> ExpandUsage["Expand type usage:<br/>- Object declarations<br/>- Aggregates<br/>- Calls"]
    
    ExpandUsage --> GIMPLE["GIMPLE IR<br/>Generation"]
```

**Key Integration Points:**

1. **Initialization Procedures**: Built during freezing (`Build_Record_Init_Proc` [gcc/ada/exp_ch3.adb:139-142]() in `Freeze_Record_Type`), then used during expansion of object declarations.
2. **Type Support Subprograms (TSS)**: Created at freeze time for equality, assignment, streaming, etc., then called during expansion of operations.
3. **Representation Information**: Finalized at freeze time (component offsets, sizes), used during aggregate and object expansion to generate correct memory layouts.
4. **Controlled Types**: Finalization masters created at freeze time, finalization calls inserted during expansion.

Sources: [gcc/ada/freeze.adb:8000-9000](), [gcc/ada/exp_ch3.adb:7000-8000](), [gcc/ada/exp_aggr.adb:7000-7500]()

---

## Summary

The freezing and code expansion subsystems form the bridge between Ada's high-level semantic analysis and low-level code generation:
- **Freezing** ensures all type properties are finalized before use, creating freeze nodes with attached actions.
- **Aggregate expansion** transforms complex aggregate expressions into efficient component-by-component initialization code.
- **Subprogram expansion** handles Ada's sophisticated calling conventions, including build-in-place returns and controlled type management.
- **Integration** between freezing and expansion ensures type support subprograms built at freeze time are properly used during expansion.

Sources: [gcc/ada/freeze.adb:1-500](), [gcc/ada/exp_aggr.adb:1-300](), [gcc/ada/exp_ch6.adb:1-300](), [gcc/ada/exp_ch3.adb:1-200]()

---

