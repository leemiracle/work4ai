<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Semantic Analysis and Type Resolution · fetched 2026-11-17 -->

# Semantic Analysis and Type Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/ada/accessibility.adb](gcc/ada/accessibility.adb)
- [gcc/ada/accessibility.ads](gcc/ada/accessibility.ads)
- [gcc/ada/aspects.ads](gcc/ada/aspects.ads)
- [gcc/ada/contracts.adb](gcc/ada/contracts.adb)
- [gcc/ada/einfo.ads](gcc/ada/einfo.ads)
- [gcc/ada/err_vars.ads](gcc/ada/err_vars.ads)
- [gcc/ada/errid-diagnostic_repository.ads](gcc/ada/errid-diagnostic_repository.ads)
- [gcc/ada/errid-restriction_repository.ads](gcc/ada/errid-restriction_repository.ads)
- [gcc/ada/errid-switch_repository.adb](gcc/ada/errid-switch_repository.adb)
- [gcc/ada/errid-switch_repository.ads](gcc/ada/errid-switch_repository.ads)
- [gcc/ada/errid.adb](gcc/ada/errid.adb)
- [gcc/ada/errid.ads](gcc/ada/errid.ads)
- [gcc/ada/errout.adb](gcc/ada/errout.adb)
- [gcc/ada/errout.ads](gcc/ada/errout.ads)
- [gcc/ada/erroutc-pretty_emitter.adb](gcc/ada/erroutc-pretty_emitter.adb)
- [gcc/ada/erroutc-sarif_emitter.adb](gcc/ada/erroutc-sarif_emitter.adb)
- [gcc/ada/erroutc-sarif_emitter.ads](gcc/ada/erroutc-sarif_emitter.ads)
- [gcc/ada/erroutc.adb](gcc/ada/erroutc.adb)
- [gcc/ada/erroutc.ads](gcc/ada/erroutc.ads)
- [gcc/ada/errutil.adb](gcc/ada/errutil.adb)
- [gcc/ada/exp_attr.adb](gcc/ada/exp_attr.adb)
- [gcc/ada/exp_ch3.adb](gcc/ada/exp_ch3.adb)
- [gcc/ada/exp_ch4.adb](gcc/ada/exp_ch4.adb)
- [gcc/ada/exp_ch4.ads](gcc/ada/exp_ch4.ads)
- [gcc/ada/exp_ch5.adb](gcc/ada/exp_ch5.adb)
- [gcc/ada/exp_ch6.adb](gcc/ada/exp_ch6.adb)
- [gcc/ada/exp_ch6.ads](gcc/ada/exp_ch6.ads)
- [gcc/ada/exp_ch7.adb](gcc/ada/exp_ch7.adb)
- [gcc/ada/exp_disp.adb](gcc/ada/exp_disp.adb)
- [gcc/ada/exp_intr.adb](gcc/ada/exp_intr.adb)
- [gcc/ada/exp_util.adb](gcc/ada/exp_util.adb)
- [gcc/ada/exp_util.ads](gcc/ada/exp_util.ads)
- [gcc/ada/expander.adb](gcc/ada/expander.adb)
- [gcc/ada/freeze.adb](gcc/ada/freeze.adb)
- [gcc/ada/freeze.ads](gcc/ada/freeze.ads)
- [gcc/ada/gcc-interface/Make-lang.in](gcc/ada/gcc-interface/Make-lang.in)
- [gcc/ada/gcc-interface/Makefile.in](gcc/ada/gcc-interface/Makefile.in)
- [gcc/ada/gen_il-fields.ads](gcc/ada/gen_il-fields.ads)
- [gcc/ada/gen_il-gen-gen_entities.adb](gcc/ada/gen_il-gen-gen_entities.adb)
- [gcc/ada/gen_il-gen-gen_nodes.adb](gcc/ada/gen_il-gen-gen_nodes.adb)
- [gcc/ada/gen_il-gen.adb](gcc/ada/gen_il-gen.adb)
- [gcc/ada/gen_il-internals.adb](gcc/ada/gen_il-internals.adb)
- [gcc/ada/ghost.adb](gcc/ada/ghost.adb)
- [gcc/ada/ghost.ads](gcc/ada/ghost.ads)
- [gcc/ada/libgnarl/s-interr.adb](gcc/ada/libgnarl/s-interr.adb)
- [gcc/ada/libgnat/a-tags.ads](gcc/ada/libgnat/a-tags.ads)
- [gcc/ada/rtsfind.adb](gcc/ada/rtsfind.adb)
- [gcc/ada/sem_attr.adb](gcc/ada/sem_attr.adb)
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
- [gcc/ada/sem_prag.adb](gcc/ada/sem_prag.adb)
- [gcc/ada/sem_res.adb](gcc/ada/sem_res.adb)
- [gcc/ada/sem_res.ads](gcc/ada/sem_res.ads)
- [gcc/ada/sem_type.adb](gcc/ada/sem_type.adb)
- [gcc/ada/sem_util.adb](gcc/ada/sem_util.adb)
- [gcc/ada/sem_util.ads](gcc/ada/sem_util.ads)
- [gcc/ada/sem_warn.adb](gcc/ada/sem_warn.adb)
- [gcc/ada/sinfo.ads](gcc/ada/sinfo.ads)
- [gcc/ada/tbuild.adb](gcc/ada/tbuild.adb)
- [gcc/ada/treepr.adb](gcc/ada/treepr.adb)
- [gcc/ada/treepr.ads](gcc/ada/treepr.ads)
- [gcc/testsuite/gnat.dg/generic_inst21.adb](gcc/testsuite/gnat.dg/generic_inst21.adb)
- [gcc/testsuite/gnat.dg/iter7.adb](gcc/testsuite/gnat.dg/iter7.adb)
- [gcc/testsuite/gnat.dg/protected_deref1.adb](gcc/testsuite/gnat.dg/protected_deref1.adb)
- [gcc/testsuite/gnat.dg/protected_subtype2.adb](gcc/testsuite/gnat.dg/protected_subtype2.adb)
- [gcc/testsuite/gnat.dg/renaming20.adb](gcc/testsuite/gnat.dg/renaming20.adb)
- [gcc/testsuite/gnat.dg/specs/aggr11.ads](gcc/testsuite/gnat.dg/specs/aggr11.ads)
- [gcc/testsuite/gnat.dg/specs/generic_inst7.ads](gcc/testsuite/gnat.dg/specs/generic_inst7.ads)
- [gcc/testsuite/gnat.dg/specs/generic_inst8.ads](gcc/testsuite/gnat.dg/specs/generic_inst8.ads)

</details>



## Purpose and Scope

This document describes the semantic analysis and type resolution system in the GNAT Ada compiler frontend. It covers the analysis of type declarations, type derivation, discriminated types, overload resolution, semantic checking in `Sem_Ch3` [gcc/ada/sem_ch3.adb:1-100]() and `Sem_Res` [gcc/ada/sem_res.adb:1-111](), and error reporting via `Errout` [gcc/ada/errout.ads:1-50]().

For information about the subsequent freezing phase that finalizes type properties, see [Freezing and Code Expansion](#3.2.2). For generic instantiation and type substitution, see [Generic Instantiation](#3.2.3).

Sources: [gcc/ada/sem_ch3.adb:1-100](), [gcc/ada/sem_res.adb:1-111](), [gcc/ada/errout.ads:1-50]()

---

## Semantic Analysis Architecture

The semantic analysis phase in GNAT processes type and object declarations, performing legality checks, establishing type relationships, and populating the symbol table with entity information. The analysis is performed on the Abstract Syntax Tree (AST) after parsing but before expansion.

```mermaid
graph TB
    subgraph "Entry_Points"
        AC["Sem_Ch3.Analyze_Declarations"]
        AFT["Sem_Ch3.Analyze_Full_Type_Declaration"]
        AST["Sem_Ch3.Analyze_Subtype_Declaration"]
    end
    
    subgraph "Type_Analysis_sem_ch3_adb"
        RTD["Sem_Ch3.Record_Type_Declaration"]
        DTD["Sem_Ch3.Derived_Type_Declaration"]
        ETD["Sem_Ch3.Enumeration_Type_Declaration"]
        FPT["Sem_Ch3.Floating_Point_Type_Declaration"]
        SIT["Sem_Ch3.Signed_Integer_Type_Declaration"]
    end
    
    subgraph "Derived_Type_Processing"
        BDT["Sem_Ch3.Build_Derived_Type"]
        BDRT["Sem_Ch3.Build_Derived_Record_Type"]
        BDAT["Sem_Ch3.Build_Derived_Array_Type"]
        BDET["Sem_Ch3.Build_Derived_Enumeration_Type"]
    end
    
    subgraph "Constraint_Processing"
        CDT["Sem_Ch3.Constrain_Discriminated_Type"]
        BDC["Sem_Ch3.Build_Discriminant_Constraints"]
        CCC["Sem_Ch3.Create_Constrained_Components"]
    end
    
    subgraph "Support_Systems"
        SU["Sem_Util"]
        FREEZE["Freeze"]
        EINFO["Einfo.Entities"]
        ERR["Errout"]
    end
    
    AC --> AFT
    AC --> AST
    
    AFT --> RTD
    AFT --> DTD
    AFT --> ETD
    AFT --> FPT
    AFT --> SIT
    
    DTD --> BDT
    BDT --> BDRT
    BDT --> BDAT
    BDT --> BDET
    
    RTD --> CDT
    DTD --> CDT
    CDT --> BDC
    CDT --> CCC
    
    RTD --> EINFO
    DTD --> EINFO
    CDT --> EINFO
    
    BDT --> FREEZE
    CDT --> FREEZE
    
    All["All_Analysis"] --> SU
    All --> ERR
```

**Diagram: Semantic Analysis Component Architecture**

Sources: [gcc/ada/sem_ch3.adb:100-760](), [gcc/ada/sem.adb:1-500]()

---

## Type Declaration Processing

### Core Analysis Routines

The primary type declaration analysis is performed by specialized routines for each type category:

| Routine | Type Category | Key Responsibilities |
|---------|---------------|---------------------|
| `Record_Type_Declaration` | Record types | Component analysis, discriminant processing |
| `Derived_Type_Declaration` | Derived types | Parent type validation, inheritance |
| `Enumeration_Type_Declaration` | Enumeration types | Literal creation, representation |
| `Signed_Integer_Type_Declaration` | Integer types | Range validation, base type creation |
| `Floating_Point_Type_Declaration` | Floating-point types | Precision validation, base type creation |
| `Array_Type_Declaration` | Array types | Index and component type validation |
| `Access_Definition` | Access types | Designated type resolution |

Each routine follows a common pattern:
1. Create the type entity and set initial attributes using `New_Entity` [gcc/ada/sem_ch3.adb:760-1000]().
2. Analyze and validate type-specific properties.
3. Process constraints and representation clauses in `Sem_Ch13` [gcc/ada/sem_ch13.adb:1-100]().
4. Establish inheritance relationships (for derived types) via `Build_Derived_Type` [gcc/ada/sem_ch3.adb:108-113]().
5. Register the type for later freezing.

Sources: [gcc/ada/sem_ch3.adb:500-750](), [gcc/ada/sem_ch3.adb:20000-21000](), [gcc/ada/sem_ch13.adb:1-100]()

### Entity Creation and Management

```mermaid
graph LR
    subgraph "Type_Entity_Creation"
        NT["Atree.New_Entity"]
        SET["Einfo.Entities.Set_Ekind"]
        INIT["Sem_Ch3.Initialize_Type_Entity"]
    end
    
    subgraph "Entity_Attributes_einfo"
        BT["Einfo.Entities.Base_Type"]
        ET["Einfo.Entities.Etype"]
        SZ["Einfo.Entities.Size_Info"]
        AL["Einfo.Entities.Alignment"]
        DL["Einfo.Entities.Discriminant_Constraint"]
        SC["Einfo.Entities.Stored_Constraint"]
    end
    
    subgraph "Symbol_Table"
        CS["Sem.Current_Scope"]
        ENT["Einfo.Entities.Entity_Chain"]
        VT["Sem_Ch8.Visibility_Tables"]
    end
    
    NT --> SET
    SET --> INIT
    INIT --> BT
    INIT --> ET
    INIT --> SZ
    INIT --> AL
    
    INIT --> CS
    CS --> ENT
    ENT --> VT
    
    DL --> SC
```

**Diagram: Entity Creation and Attribute Management**

Sources: [gcc/ada/einfo.ads:1-100](), [gcc/ada/sem_ch3.adb:760-1000](), [gcc/ada/gen_il-gen-gen_entities.adb:1-100]()

---

## Derived Type Processing

### Build_Derived_Type Overview

The `Build_Derived_Type` procedure is the central routine for derived type processing [gcc/ada/sem_ch3.adb:108-132](). It handles all Ada type categories:

```mermaid
graph TB
    BDT["Sem_Ch3.Build_Derived_Type"]
    
    BDT --> CHK["Sem_Ch3.Check_Parent"]
    CHK --> PRIV{"Is_Private_Type"}
    
    PRIV -->|Yes| BDPT["Sem_Ch3.Build_Derived_Private_Type"]
    PRIV -->|No| CAT{"Type_Category"}
    
    CAT -->|Record| BDRT["Sem_Ch3.Build_Derived_Record_Type"]
    CAT -->|Array| BDAT["Sem_Ch3.Build_Derived_Array_Type"]
    CAT -->|Enumeration| BDET["Sem_Ch3.Build_Derived_Enumeration_Type"]
    CAT -->|Numeric| BDNT["Sem_Ch3.Build_Derived_Numeric_Type"]
    CAT -->|Access| BDACT["Sem_Ch3.Build_Derived_Access_Type"]
    CAT -->|Concurrent| BDCT["Sem_Ch3.Build_Derived_Concurrent_Type"]
    
    BDRT --> IC["Sem_Ch3.Inherit_Components"]
    BDRT --> DSP["Sem_Ch6.Derive_Subprograms"]
    
    IC --> CCC["Sem_Ch3.Create_Constrained_Components"]
    
    BDAT --> CBS["Sem_Ch3.Convert_Scalar_Bounds"]
    
    BDET --> DSC["Sem_Ch3.Derived_Standard_Character"]
    
    BDNT --> CBS
    
    DSP --> PRIM["Sem_Disp.Build_Primitive_Operations"]
```

**Diagram: Derived Type Processing Flow**

Sources: [gcc/ada/sem_ch3.adb:110-197](), [gcc/ada/sem_ch3.adb:13000-14000]()

### Record Type Derivation

Record type derivation is handled by `Build_Derived_Record_Type` [gcc/ada/sem_ch3.adb:184-197]():

**Process Steps:**
1. **Parent Type Validation** - Verify parent is a valid record type.
2. **Component Inheritance** - Call `Inherit_Components` to copy component list.
3. **Discriminant Mapping** - Map parent discriminants to derived discriminants.
4. **Extension Components** - Process new components in type extension via `Add_Interface_Tag_Components` [gcc/ada/sem_ch3.adb:103-106]().
5. **Primitive Derivation** - Call `Derive_Subprograms` to inherit operations.
6. **Tagged Type Handling** - For tagged types, manage dispatch table entries via `Exp_Disp`.

Sources: [gcc/ada/sem_ch3.adb:103-197](), [gcc/ada/sem_ch3.adb:16000-18000]()

---

## Discriminated Types and Constraints

### Discriminant Processing

Discriminants provide parameterization for types. The semantic analysis validates discriminant usage and processes constraints:

```mermaid
graph TB
    subgraph "Discriminant_Declaration"
        COPD["Sem_Ch3.Check_Or_Process_Discriminants"]
        BD["Sem_Ch3.Build_Discriminal"]
        DL["Sem_Ch3.Discriminant_List"]
    end
    
    subgraph "Constraint_Validation"
        BDC["Sem_Ch3.Build_Discriminant_Constraints"]
        VDC["Sem_Ch3.Validate_Discriminant_Constraints"]
        CDC["Sem_Ch3.Check_Discriminant_Conformance"]
    end
    
    subgraph "Constrained_Subtype"
        CDT["Sem_Ch3.Constrain_Discriminated_Type"]
        BDS["Sem_Ch3.Build_Discriminated_Subtype"]
        ETSC["Sem_Ch3.Expand_To_Stored_Constraint"]
    end
    
    subgraph "Component_Constraint"
        CCC["Sem_Ch3.Create_Constrained_Components"]
        CCT["Sem_Ch3.Constrain_Component_Type"]
    end
    
    COPD --> BD
    BD --> DL
    
    DL --> BDC
    BDC --> VDC
    BDC --> CDC
    
    VDC --> CDT
    CDT --> BDS
    BDS --> ETSC
    
    CDT --> CCC
    CCC --> CCT
```

**Diagram: Discriminant Processing and Constraint Validation**

Sources: [gcc/ada/sem_ch3.adb:199-240](), [gcc/ada/exp_ch3.adb:106-115]()

### Discriminant Constraints

The `Build_Discriminant_Constraints` routine validates discriminant constraint syntax and semantics. The validated constraint list is stored in the `Discriminant_Constraint` attribute of the subtype entity.

Sources: [gcc/ada/sem_ch3.adb:207-219](), [gcc/ada/sem_ch3.adb:5000-6000]()

---

## Overload Resolution and Semantic Checking (`Sem_Res`)

Overload resolution and bottom-up/top-down type checking are implemented in `Sem_Res` [gcc/ada/sem_res.adb:105-111](). While the first pass (e.g., `Sem_Ch4`) establishes initial types and resolves non-overloaded nodes, `Sem_Res.Resolve` propagates the expected context type (`Typ`) downward to descendants, selecting the correct overloaded subprogram or operator.

```mermaid
graph TB
    subgraph "Resolution_Engine"
        RES["Sem_Res.Resolve"]
        RATTR["Sem_Attr.Resolve_Attribute"]
        ROUT["Sem_Res.Check_For_Visible_Operator"]
    end
    
    subgraph "Type_Validation"
        STYPE["Sem_Type.Compatible_Types"]
        SCON["Sem_Ch6.Check_Conformance"]
        SCAL["Sem_Eval.Is_Static_Expression"]
    end
    
    subgraph "Error_Sink"
        ERR["Errout.Error_Msg_N"]
    end
    
    RES --> RATTR
    RES --> ROUT
    RES --> STYPE
    STYPE --> SCON
    STYPE --> SCAL
    STYPE -->|Mismatch| ERR
```

**Diagram: Overload Resolution and Checking Flow**

Sources: [gcc/ada/sem_res.adb:100-135](), [gcc/ada/sem_type.adb:1-100]()

---

## Error Reporting via Errout

Semantic violations detected in `Sem_Ch3`, `Sem_Res`, and related analysis packages are reported via the central error reporting framework provided by `Errout` [gcc/ada/errout.ads:1-60](). 

Key subprograms in `Errout` include:
- `Error_Msg_N` — Attach an error message to a specific AST node position [gcc/ada/errout.ads:100-130]().
- `Error_Msg_NE` — Attach a message referencing an entity name [gcc/ada/errout.ads:131-150]().
- `Error_Msg_CRT` — Report restriction violations.

Messages can include insertion characters (e.g., `&` for entity names, `$` for operator names) which are expanded using local context before formatting output.

Sources: [gcc/ada/errout.ads:1-200](), [gcc/ada/errout.adb:1-100]()

---

## Integration with Other Phases

### Freezing and Expansion

Semantic analysis creates entities, but final properties are finalized during freezing [gcc/ada/freeze.adb:1-100](). Expansion then transforms these into low-level IR:

- **Record Initialization**: `Build_Record_Init_Proc` [gcc/ada/exp_ch3.adb:139-141]().
- **Array Initialization**: `Build_Array_Init_Proc` [gcc/ada/exp_ch3.adb:92-95]().
- **Attribute Resolution**: Handled in `Sem_Attr` [gcc/ada/sem_attr.adb:93-112]().

Sources: [gcc/ada/freeze.adb:1-100](), [gcc/ada/exp_ch3.adb:80-150](), [gcc/ada/sem_attr.adb:93-112]()

### Ghost Code and Aspects

GNAT handles `Ghost` entities by marking them during semantic analysis [gcc/ada/ghost.adb:139-146](). Aspect specifications (like `User_Aspect`) are analyzed in `Sem_Ch13` [gcc/ada/sem_ch13.adb:111-115]().

Sources: [gcc/ada/ghost.adb:139-146](), [gcc/ada/sem_ch13.adb:111-115]()

---

## Key Data Structures

### Entity Attributes

Type entities store semantic information in fields defined by the `Einfo` package [gcc/ada/einfo.ads:1-100]():

- `Base_Type`: Ultimate base type.
- `Etype`: Type of the entity.
- `Discriminant_Constraint`: List of discriminant constraints.
- `Primitive_Operations`: List of primitive subprograms for tagged types.

Sources: [gcc/ada/einfo.ads:1-100](), [gcc/ada/gen_il-gen-gen_entities.adb:1-100]()

---

