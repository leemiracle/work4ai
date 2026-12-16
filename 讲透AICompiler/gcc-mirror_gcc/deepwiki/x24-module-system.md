<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Module System · fetched 2026-11-17 -->

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/cp/call.cc](gcc/cp/call.cc)
- [gcc/cp/class.cc](gcc/cp/class.cc)
- [gcc/cp/constexpr.cc](gcc/cp/constexpr.cc)
- [gcc/cp/constraint.cc](gcc/cp/constraint.cc)
- [gcc/cp/cp-trait.def](gcc/cp/cp-trait.def)
- [gcc/cp/cp-tree.def](gcc/cp/cp-tree.def)
- [gcc/cp/cp-tree.h](gcc/cp/cp-tree.h)
- [gcc/cp/cxx-pretty-print.cc](gcc/cp/cxx-pretty-print.cc)
- [gcc/cp/decl.cc](gcc/cp/decl.cc)
- [gcc/cp/decl2.cc](gcc/cp/decl2.cc)
- [gcc/cp/metafns.gperf](gcc/cp/metafns.gperf)
- [gcc/cp/metafns.h](gcc/cp/metafns.h)
- [gcc/cp/module.cc](gcc/cp/module.cc)
- [gcc/cp/name-lookup.cc](gcc/cp/name-lookup.cc)
- [gcc/cp/name-lookup.h](gcc/cp/name-lookup.h)
- [gcc/cp/parser.cc](gcc/cp/parser.cc)
- [gcc/cp/pt.cc](gcc/cp/pt.cc)
- [gcc/cp/reflect.cc](gcc/cp/reflect.cc)
- [gcc/cp/semantics.cc](gcc/cp/semantics.cc)
- [gcc/cp/tree.cc](gcc/cp/tree.cc)
- [gcc/testsuite/g++.dg/contracts/cpp26/fold-pr125645.C](gcc/testsuite/g++.dg/contracts/cpp26/fold-pr125645.C)
- [gcc/testsuite/g++.dg/cpp0x/constexpr-memchr2.C](gcc/testsuite/g++.dg/cpp0x/constexpr-memchr2.C)
- [gcc/testsuite/g++.dg/cpp0x/initlist134.C](gcc/testsuite/g++.dg/cpp0x/initlist134.C)
- [gcc/testsuite/g++.dg/cpp0x/pr123692.C](gcc/testsuite/g++.dg/cpp0x/pr123692.C)
- [gcc/testsuite/g++.dg/cpp0x/ref-qual5.C](gcc/testsuite/g++.dg/cpp0x/ref-qual5.C)
- [gcc/testsuite/g++.dg/cpp26/within-lifetime13.C](gcc/testsuite/g++.dg/cpp26/within-lifetime13.C)
- [gcc/testsuite/g++.dg/cpp26/within-lifetime14.C](gcc/testsuite/g++.dg/cpp26/within-lifetime14.C)
- [gcc/testsuite/g++.dg/cpp2a/explicit21.C](gcc/testsuite/g++.dg/cpp2a/explicit21.C)
- [gcc/testsuite/g++.dg/lookup/builtin4.C](gcc/testsuite/g++.dg/lookup/builtin4.C)
- [gcc/testsuite/g++.dg/lookup/hidden-class10.C](gcc/testsuite/g++.dg/lookup/hidden-class10.C)
- [gcc/testsuite/g++.dg/modules/tpl-friend-22.C](gcc/testsuite/g++.dg/modules/tpl-friend-22.C)
- [gcc/testsuite/g++.dg/reflect/data_member_spec7.C](gcc/testsuite/g++.dg/reflect/data_member_spec7.C)
- [gcc/testsuite/g++.dg/reflect/eh1.C](gcc/testsuite/g++.dg/reflect/eh1.C)
- [gcc/testsuite/g++.dg/reflect/eh2.C](gcc/testsuite/g++.dg/reflect/eh2.C)
- [gcc/testsuite/g++.dg/reflect/members_of15.C](gcc/testsuite/g++.dg/reflect/members_of15.C)
- [gcc/testsuite/g++.dg/reflect/members_of8.C](gcc/testsuite/g++.dg/reflect/members_of8.C)
- [gcc/testsuite/g++.dg/reflect/ns12.C](gcc/testsuite/g++.dg/reflect/ns12.C)
- [gcc/testsuite/g++.dg/template/friend88.C](gcc/testsuite/g++.dg/template/friend88.C)
- [gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C](gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C)
- [libstdc++-v3/include/std/meta](libstdc++-v3/include/std/meta)

</details>



## Purpose and Scope

This document describes the C++20 modules implementation in GCC's C++ frontend. The module system enables separate compilation and improved dependency management through explicit module interfaces. For information about template processing (which interacts with modules), see [Template Processing System](3.1.2). For general C++ frontend architecture, see [C/C++ Frontend](3.1).

The implementation is primarily located in `gcc/cp/module.cc` and integrates with the parser, name lookup (`gcc/cp/name-lookup.cc`), and template instantiation systems.

Sources: [gcc/cp/module.cc:1-25](), [gcc/cp/pt.cc:22-27]()

## Architecture Overview and Code Entities

The module system introduces Compiled Module Interface (CMI) files that store serialized module content. The design uses lazy loading via memory mapping to minimize overhead and enable efficient incremental builds.

```mermaid
graph TB
    subgraph "SourceFiles"
        MOD_IF["SourceFile<br/>'export module foo;'"]
        MOD_IMPL["SourceFile<br/>'module foo;'"]
        MOD_USER["SourceFile<br/>'import foo;'"]
    end
    
    subgraph "CompilationPipeline"
        PARSE["cp_parser<br/>parser.cc"]
        MOD_STATE["module_state<br/>module.cc"]
        ENTITY_MGR["EntityManagement<br/>entity_ary / entity_map"]
        NAME_LOOKUP["find_namespace_slot<br/>name-lookup.cc"]
    end
    
    subgraph "CMISystem"
        CMI_WRITE["elf_out<br/>module.cc"]
        CMI_FILE["CMIFile<br/>ELRONDFormat"]
        CMI_READ["elf_in<br/>module.cc"]
    end
    
    subgraph "Storage"
        MAPPER["ModuleMapper<br/>Client/Server"]
        MMAP["mmapRegion<br/>Read-only backing"]
    end
    
    MOD_IF --> PARSE
    PARSE --> MOD_STATE
    MOD_STATE --> ENTITY_MGR
    MOD_STATE --> NAME_LOOKUP
    
    MOD_STATE --> CMI_WRITE
    CMI_WRITE --> CMI_FILE
    CMI_FILE --> MAPPER
    
    MOD_USER --> PARSE
    PARSE --> MAPPER
    MAPPER --> CMI_READ
    CMI_READ --> MMAP
    MMAP --> ENTITY_MGR
    ENTITY_MGR --> NAME_LOOKUP
```

**Diagram: Module Compilation Flow and Code Entities**

The system processes module declarations through the parser (`cp_parser`), manages state via `module_state` objects, and serializes/deserializes through the ELF-based CMI format using `elf_out` and `elf_in`.

Sources: [gcc/cp/module.cc:29-136](), [gcc/cp/name-lookup.cc:95-101]()

## CMI File Format: ELROND and Serialization

The CMI format is "Encapsulated Lazy Records Of Numbered Declarations" (ELROND), a custom ELF-like format using 32-bit section tables in host byte order.

```mermaid
graph LR
    subgraph "CMISession"
        HEADER["elf_header<br/>32-bit format"]
        SECT_TABLE["elf_section_table<br/>Named & Numbered"]
        
        subgraph "NamedSections"
            CONFIG["ConfigSection<br/>Version/Flags"]
            BINDING["BindingTable<br/>namespace::name → section"]
            MACROS["MacroDefinitions"]
        end
        
        subgraph "NumberedSections"
            SCC1["SCCSection0<br/>Dependency Group"]
            SCC2["SCCSection1"]
            SCCN["SCCSectionN"]
        end
    end
    
    HEADER --> SECT_TABLE
    SECT_TABLE --> CONFIG
    SECT_TABLE --> BINDING
    SECT_TABLE --> MACROS
    SECT_TABLE --> SCC1
    SECT_TABLE --> SCC2
    SECT_TABLE --> SCCN
```

**Diagram: ELROND CMI File Structure and Serialization Entities**

### Section Organization

The CMI file contains:
- **Named sections**: Store module-level metadata (version, bindings, macros).
- **Numbered sections**: Store declaration SCCs (Strongly Connected Components).
- **Binding table**: Maps `namespace::name` to defining section for lazy loading via `search_imported_binding_slot` [gcc/cp/name-lookup.cc:117-125]().
- **CRC checksums**: Validate data integrity.

Sources: [gcc/cp/module.cc:98-135](), [gcc/cp/name-lookup.cc:117-125]()

## Module State Management and Attributes

Each module (including the current translation unit and header units) is represented by a `module_state` object.

### Module Slots and Indices

The module array places an import's dependencies before the import itself, with slot zero reserved for the current translation unit. Each imported decl occupies an `entity_ary`, an array of `binding_slots` indexed by importing module and index.

### Module Attributes

Key flags stored on importable `DECL` nodes:
- `DECL_MODULE_EXPORT_P`: Declaration is exported from module.
- `DECL_MODULE_PURVIEW_P`: In module or header-unit purview.
- `DECL_MODULE_ATTACH_P`: Attached to named module.
- `DECL_MODULE_IMPORT_P`: Was imported into this TU.
- `DECL_MODULE_PARTITION_P`: Read from module partition.
- `DECL_MODULE_ENTITY_P`: Imported entity (even if matched locally).

Sources: [gcc/cp/module.cc:29-67]()

## Entity Management and Lazy Loading

The entity system maps imported declarations to their definitions, enabling lazy loading from CMI files.

```mermaid
graph TB
    subgraph "EntityMappingSpace"
        FLAT["entity_ary<br/>Flat array of binding_slots"]
        RANGE1["ModuleRange1<br/>[lwm1, lwm1+num1)"]
        RANGE2["ModuleRange2<br/>[lwm2, lwm2+num2)"]
        
        FLAT --> RANGE1
        FLAT --> RANGE2  
    end
    
    subgraph "EntityLookup"
        DECL_UID["DECL_UID<br/>Unique per decl"]
        ENTITY_MAP["entity_map<br/>UID → flat index"]
        SEARCH_FN["search_imported_binding_slot<br/>name-lookup.cc:117"]
    end
    
    subgraph "BindingSlotStates"
        LAZY["SectionNumber<br/>Not yet loaded"]
        LOADED["tree DECL<br/>Loaded declaration"]
    end
    
    DECL_UID --> ENTITY_MAP
    ENTITY_MAP --> SEARCH_FN
    SEARCH_FN --> FLAT
    
    FLAT -.Initial.-> LAZY
    LAZY -.After load.-> LOADED
```

**Diagram: Entity Array and Lazy Loading Code Entities**

### Entity Resolution Process

1. **Allocation**: Each module reserves a contiguous range of indices in `entity_ary`.
2. **Initial state**: Slots contain CMI section numbers for serialized declarations.
3. **Lazy loading**: On first access, the section is read and the tree constructed using `search_imported_binding_slot` [gcc/cp/name-lookup.cc:117]().
4. **Caching**: Slot updated with pointer to loaded `DECL` tree.

Sources: [gcc/cp/module.cc:35-47](), [gcc/cp/name-lookup.cc:117-163]()

## Name Lookup Integration

Module-aware name lookup uses a sparse array structure (`binding_vector`) hanging off name bindings in namespaces.

### Binding Slots and Functions

The `binding_slots` enum [gcc/cp/name-lookup.cc:49-58]() defines fixed positions in the binding vector:
- `BINDING_SLOT_CURRENT`: Slot for the current translation unit (`get_fixed_binding_slot` [gcc/cp/name-lookup.cc:210]()).
- `BINDING_SLOT_GLOBAL`: Slot for merged global module entities.
- `BINDING_SLOT_PARTITION`: Slot for merged partition entities or imported friends.

Lookup helper functions include `find_namespace_slot` [gcc/cp/name-lookup.cc:95]() and `search_imported_binding_slot` [gcc/cp/name-lookup.cc:117]().

Sources: [gcc/cp/name-lookup.cc:49-163](), [gcc/cp/name-lookup.cc:210-226]()

## Strongly Connected Components (SCC) and Dependency Tracking

The module system uses Tarjan's algorithm to identify SCCs among declarations, enabling efficient serialization and preventing load cycles.

### SCC Properties

- **Intra-module cycles**: All circularly dependent declarations grouped in one SCC, written to separate numbered sections.
- **Section ordering**: Dependent SCCs serialized before dependents.
- **Load safety**: Within a module, later sections never reference earlier ones.
- **Definitions**: Declarations and definitions are bundled together; referring to a declaration triggers loading its definition (template body, inline function, etc.).

Sources: [gcc/cp/module.cc:98-135]()

---

