<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Generic Instantiation · fetched 2026-11-17 -->

# Generic Instantiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/ada/accessibility.adb](gcc/ada/accessibility.adb)
- [gcc/ada/accessibility.ads](gcc/ada/accessibility.ads)
- [gcc/ada/aspects.ads](gcc/ada/aspects.ads)
- [gcc/ada/contracts.adb](gcc/ada/contracts.adb)
- [gcc/ada/einfo.ads](gcc/ada/einfo.ads)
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

This document describes the **Generic Instantiation** system in GNAT, the Ada frontend for GCC. It covers how Ada generic units (generic packages and subprograms) are processed from declaration through instantiation, using a macro-expansion approach. The system handles the analysis of generic declarations, the instantiation process that creates concrete instances from generic templates, and the complex mapping between generic formals and actuals.

For information about Ada semantic analysis in general, see [3.2.1](). For code expansion mechanisms, see [3.2.2]().

**Sources**: [gcc/ada/sem_ch12.adb:90-183]()

---

## Macro-Expansion Implementation Approach

GNAT implements Ada generics through **macro expansion** rather than shared instantiations. Each instantiation creates a complete copy of the generic template with mappings applied. This approach ensures that:

- No two instantiations share code, allowing each to be independently optimized.
- The expander can be called on each instance with different generic actuals.
- Type checking is performed separately for each instance with actual types.

The implementation avoids expansion during generic declaration analysis. Instead, expansion happens separately for each instantiation after mapping generic formals to actuals.

**Sources**: [gcc/ada/sem_ch12.adb:93-100]()

---

## Tree Structure and Copying

### Generic Declaration Tree Maintenance

When analyzing a generic unit, GNAT maintains two tree structures:

Diagram: Generic Tree Relationship and Copying
```mermaid
graph TB
    Original["Original Generic Unit (source tree)"]
    Semantic["sem_ch12.adb: Semantic Copy (analyzed tree)"]
    Inst1["Instance 1 (instantiation)"]
    Inst2["Instance 2 (instantiation)"]
    
    Original -->|"creates during analysis"| Semantic
    Semantic ==>|"global references"| Original
    Original -.->|"copied via Copy_Generic_Node"| Inst1
    Original -.->|"copied via Copy_Generic_Node"| Inst2
    Semantic -->|"template for"| Inst1
    Semantic -->|"template for"| Inst2
```
Sources: [gcc/ada/sem_ch12.adb:99-121]()

The **original tree** remains unmodified and serves as the template for all instantiations. The **semantic copy** undergoes all semantic analysis and tree modifications, maintaining links back to the original tree for non-local references.

**Sources**: [gcc/ada/sem_ch12.adb:99-121]()

### Instantiation Tree Construction

Each instantiation performs these steps:

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Copy original tree | Create instance-specific syntax tree |
| 2 | Insert mapping declarations | Bind generic formals to actuals |
| 3 | Analyze mappings | Establish visibility and type checking |
| 4 | Analyze instance body | Complete semantic processing |
| 5 | Call expander | Generate runtime code |

**Sources**: [gcc/ada/sem_ch12.adb:122-129]()

---

## Key Instantiation Procedures

### Main Entry Points

The analysis procedures are defined in `Sem_Ch12`:

Diagram: Instantiation Pipeline Code Entities
```mermaid
graph LR
    subgraph "Main Entry Points"
        APD["Sem_Ch12.Analyze_Package_Instantiation"]
        ASD["Sem_Ch12.Analyze_Subprogram_Instantiation"]
    end

    subgraph "Body Instantiation"
        IPB["Sem_Ch12.Instantiate_Package_Body"]
        ISB["Sem_Ch12.Instantiate_Subprogram_Body"]
    end

    subgraph "Core Utilities"
        CGN["Sem_Ch12.Copy_Generic_Node"]
        SGR["Sem_Ch12.Save_Global_References"]
    end
    
    APD -->|"deferred body"| IPB
    ASD -->|"deferred body"| ISB
    
    APD -->|"calls"| CGN
    ASD -->|"calls"| CGN
    IPB -->|"calls"| CGN
    ISB -->|"calls"| CGN
    
    CGN -->|"uses"| SGR
```
Sources: [gcc/ada/sem_ch12.adb:1-183]()

- `Analyze_Package_Instantiation`: Handles instantiation of generic packages [gcc/ada/sem_ch12.adb:526-531]().
- `Analyze_Subprogram_Instantiation`: Handles instantiation of generic subprograms [gcc/ada/sem_ch12.adb:526-531]().
- `Instantiate_Package_Body`: Creates the body of a package instance [gcc/ada/sem_ch12.adb:131-136]().
- `Instantiate_Subprogram_Body`: Creates the body of a subprogram instance [gcc/ada/sem_ch12.adb:137-142]().

**Sources**: [gcc/ada/sem_ch12.adb:1-183](), [gcc/ada/sem_ch12.adb:526-531]()

### Generic Node Copying

`Copy_Generic_Node` is the core recursive function that duplicates the generic template tree for each instantiation. It handles:

- Preservation of entity references.
- Node-by-node duplication.
- List processing for compound structures.
- Special handling for defining identifiers.

**Sources**: [gcc/ada/sem_ch12.adb:122-129]()

---

## Formal-to-Actual Mapping

### Mapping Declaration Insertion

For each generic formal parameter, GNAT creates a declaration in the instance that maps the formal to the actual:

| Formal Kind | Mapping Mechanism | Declaration Type |
|-------------|-------------------|------------------|
| `IN` parameter | Constant declaration | `constant T := actual` |
| `IN OUT` parameter | Object renaming | `X : T renames actual` |
| `OUT` parameter | Object renaming | `X : T renames actual` |
| Type formal | Subtype declaration | `subtype T is actual_type` |
| Subprogram formal | Subprogram renaming | `procedure/function ... renames actual` |
| Package formal | Package renaming | `package ... renames actual` |

**Sources**: [gcc/ada/sem_ch12.adb:122-136]()

### Checking Generic Actuals

The validation and instantiation procedures ensure that:
- Actuals match the constraints of formals.
- Mode conformance is correct.
- Type compatibility is verified.
- Default values are applied when actuals are missing.

**Sources**: [gcc/ada/sem_ch12.adb:90-183]()

---

## Visibility Management

### Package vs Subprogram Instantiation

The visibility strategy differs between package and subprogram instantiations:

#### Package Instantiation Visibility
The mapping renamings are inserted into the package specification **before** the visible declarations. This ensures:
- Renamings are analyzed first.
- Generic parameters are visible throughout the instance.
- Outside the instance, generic parameters denote their actuals.

**Sources**: [gcc/ada/sem_ch12.adb:128-136]()

#### Subprogram Instantiation Visibility
For generic subprogram instantiations, GNAT creates a **container package**:
1. Creates a wrapper package around the subprogram.
2. Places mapping renamings in the package.
3. Analyzes the package to make renamings visible.
4. Adjusts the subprogram's defining entity to appear in the current scope.

**Sources**: [gcc/ada/sem_ch12.adb:137-146]()

---

## Private View Handling

### Private Type View Exchange

Generic instantiation must handle cases where the visibility of private types differs between generic declaration and instantiation. The `Has_Private_View` flag marks identifiers in the generic unit that require checking.

1. Check whether the generic view and instance view are consistent.
2. Exchange declarations if necessary to restore correct visibility.
3. After completing instantiation, restore current visibility.

**Sources**: [gcc/ada/sem_ch12.adb:152-166]()

---

## Nested Generic Units

### Nested Visibility Handling

Nested generic units require special visibility management. The semantic copy of the nested generic references entities from the **semantic copy** of the outer generic. During instantiation, references in the nested generic must resolve to the **instance** of the outer generic.

**Sources**: [gcc/ada/sem_ch12.adb:168-183]()

---

## Global Reference Tracking

### Save and Restore Mechanism

To handle non-local references in generic units, GNAT implements a save-and-restore system:

1. **During generic analysis**: `Save_Global_References` identifies and saves references to entities outside the generic [gcc/ada/sem_ch12.adb:102-108]().
2. **In generic template**: Global references are preserved with sufficient information for later resolution.
3. **During instantiation**: `Restore_Global_References` resolves these references in the actual context.

**Sources**: [gcc/ada/sem_ch12.adb:102-112]()

---

## Key Data Structures and Functions

### System Name to Code Entity Mapping

This table maps natural language concepts to the specific GNAT entities used in generic processing.

| Natural Language Concept | Code Entity / Symbol | Location |
| :--- | :--- | :--- |
| **Generic Analysis Pass** | `Analyze_Generic_Subprogram_Body` | [gcc/ada/sem_ch6.adb:116-119]() |
| **Generic Template Copying** | `Copy_Generic_Node` | [gcc/ada/sem_ch12.adb:122-129]() |
| **Actual Parameter Validation** | `Check_Generic_Actuals` | [gcc/ada/sem_ch12.adb:90-183]() |
| **Subprogram Conformance** | `Check_Conformance` | [gcc/ada/sem_ch6.adb:137-157]() |
| **Private View Flag** | `Has_Private_View` | [gcc/ada/sem_ch12.adb:152-166]() |

**Sources**: [gcc/ada/sem_ch12.adb:90-183](), [gcc/ada/sem_ch6.adb:116-157]()

---

## Integration with Other Compiler Phases

### Interaction with Semantic Analysis

The instantiation system integrates with:
- **Sem_Ch3**: For type declaration analysis in instances [gcc/ada/sem_ch3.adb:97-161]().
- **Sem_Ch6**: For subprogram analysis and conformance checks [gcc/ada/sem_ch6.adb:137-157]().
- **Freeze**: To finalize entities after instantiation [gcc/ada/sem_ch12.adb:37]().

**Sources**: [gcc/ada/sem_ch12.adb:26-88](), [gcc/ada/sem_ch3.adb:97-161](), [gcc/ada/sem_ch6.adb:137-157]()

---

