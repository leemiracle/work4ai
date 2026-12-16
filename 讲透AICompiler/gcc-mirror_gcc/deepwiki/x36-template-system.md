<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page Template System · fetched 2026-11-17 -->

# Template System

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
- [gcc/cp/mangle.cc](gcc/cp/mangle.cc)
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
- [gcc/testsuite/g++.dg/diagnostic/ptrtomem5.C](gcc/testsuite/g++.dg/diagnostic/ptrtomem5.C)
- [gcc/testsuite/g++.dg/diagnostic/ptrtomem6.C](gcc/testsuite/g++.dg/diagnostic/ptrtomem6.C)
- [gcc/testsuite/g++.dg/ext/builtin-bitreverseg-1.C](gcc/testsuite/g++.dg/ext/builtin-bitreverseg-1.C)
- [gcc/testsuite/g++.dg/ext/builtin-bswapg-1.C](gcc/testsuite/g++.dg/ext/builtin-bswapg-1.C)
- [gcc/testsuite/g++.dg/lookup/builtin4.C](gcc/testsuite/g++.dg/lookup/builtin4.C)
- [gcc/testsuite/g++.dg/lookup/hidden-class10.C](gcc/testsuite/g++.dg/lookup/hidden-class10.C)
- [gcc/testsuite/g++.dg/modules/tpl-friend-22.C](gcc/testsuite/g++.dg/modules/tpl-friend-22.C)
- [gcc/testsuite/g++.dg/reflect/data_member_spec5.C](gcc/testsuite/g++.dg/reflect/data_member_spec5.C)
- [gcc/testsuite/g++.dg/reflect/data_member_spec6.C](gcc/testsuite/g++.dg/reflect/data_member_spec6.C)
- [gcc/testsuite/g++.dg/reflect/data_member_spec7.C](gcc/testsuite/g++.dg/reflect/data_member_spec7.C)
- [gcc/testsuite/g++.dg/reflect/define_aggregate9.C](gcc/testsuite/g++.dg/reflect/define_aggregate9.C)
- [gcc/testsuite/g++.dg/reflect/display_string_of1.C](gcc/testsuite/g++.dg/reflect/display_string_of1.C)
- [gcc/testsuite/g++.dg/reflect/eh1.C](gcc/testsuite/g++.dg/reflect/eh1.C)
- [gcc/testsuite/g++.dg/reflect/eh2.C](gcc/testsuite/g++.dg/reflect/eh2.C)
- [gcc/testsuite/g++.dg/reflect/mangle1.C](gcc/testsuite/g++.dg/reflect/mangle1.C)
- [gcc/testsuite/g++.dg/reflect/mangle9.C](gcc/testsuite/g++.dg/reflect/mangle9.C)
- [gcc/testsuite/g++.dg/reflect/members_of15.C](gcc/testsuite/g++.dg/reflect/members_of15.C)
- [gcc/testsuite/g++.dg/reflect/members_of8.C](gcc/testsuite/g++.dg/reflect/members_of8.C)
- [gcc/testsuite/g++.dg/reflect/ns12.C](gcc/testsuite/g++.dg/reflect/ns12.C)
- [gcc/testsuite/g++.dg/reflect/u8display_string_of1.C](gcc/testsuite/g++.dg/reflect/u8display_string_of1.C)
- [gcc/testsuite/g++.dg/template/friend88.C](gcc/testsuite/g++.dg/template/friend88.C)
- [gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C](gcc/testsuite/g++.dg/warn/Wsubobject-linkage-6.C)
- [libstdc++-v3/include/std/meta](libstdc++-v3/include/std/meta)

</details>



## Purpose and Scope

The Template System handles C++ template processing within the GCC C++ frontend (`gcc/cp/`). This encompasses parsing template declarations, managing template parameters, performing template argument deduction and unification, instantiating class, function, variable, and alias templates, and managing explicit/partial specializations and name mangling.

For related subsystems, consult:
- Module system and CMI streaming: see [Module System](#3.1.3)
- Compile-time constant expression evaluation of template instantiations: see [Constexpr Evaluation and Reflection](#3.1.4)
- Core parsing and type representation: see [Parsing and Type System](#3.1.1)
- Reflection implementation: see `[gcc/cp/reflect.cc:1-107]()`

Sources: `[gcc/cp/pt.cc:1-20]()`, `[gcc/cp/reflect.cc:1-107]()`

---

## Core Architecture and Code Entity Mapping

The template engine is structured around core data containers and transformation routines located primarily in `[gcc/cp/pt.cc:1-20]`. The following diagram bridges abstract template processing concepts (Natural Language Space) directly to their implementing classes, structs, and functions in the compiler codebase (Code Entity Space).

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        InstantiationEngine["Template Instantiation Engine"]
        ArgumentDeduction["Template Argument Deduction"]
        SpecializationCache["Specialization Cache Management"]
        LocalParameterMapping["Local Parameter Mapping Stack"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        SubstFn["tsubst() / tsubst_decl() <br/>[gcc/cp/pt.cc]"]
        UnifyFn["unify() / type_unification_real() <br/>[gcc/cp/pt.cc:151-165]"]
        SpecHash["decl_specializations & type_specializations <br/>[gcc/cp/pt.cc:121-124]"]
        LocalSpec["local_specialization_stack <br/>[gcc/cp/pt.cc:85-108]"]
    end

    InstantiationEngine --> SubstFn
    ArgumentDeduction --> UnifyFn
    SpecializationCache --> SpecHash
    LocalParameterMapping --> LocalSpec
```

Sources: `[gcc/cp/pt.cc:85-124]`, `[gcc/cp/pt.cc:151-190]`

---

## Core Data Structures and Layout

Templates rely on specialized tree structures (`TREE_VEC`, `TEMPLATE_DECL`, `TEMPLATE_INFO`) and hash tables to maintain template arguments and avoid redundant instantiations.

```mermaid
graph TB
    subgraph Natural_Language_Space ["Natural Language Space"]
        TemplateInfo["Template Metadata Node"]
        PendingQueue["Deferred Instantiation Queue"]
        CanonicalParms["Canonical Template Parameters"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        TInfoStruct["TEMPLATE_INFO / DECL_TEMPLATE_INFO <br/>[gcc/cp/cp-tree.h]"]
        PendingStruct["struct pending_template <br/>[gcc/cp/pt.cc:62-66]"]
        CanonicalVec["canonical_template_parms <br/>[gcc/cp/pt.cc:129]"]
    end

    TemplateInfo --> TInfoStruct
    PendingQueue --> PendingStruct
    CanonicalParms --> CanonicalVec
```

Sources: `[gcc/cp/pt.cc:62-70]`, `[gcc/cp/pt.cc:129]`, `[gcc/cp/cp-tree.h:247-248]`

### Specialization Hash Tables

Instantiated declarations and types are cached in hash tables utilizing `spec_hasher` (`[gcc/cp/pt.cc:113-118]()`):

| Hash Table | Target Entities | Pointer in Codebase |
|------------|-----------------|---------------------|
| `decl_specializations` | Function and variable template specializations | `[gcc/cp/pt.cc:122]()` |
| `type_specializations` | Class template specializations | `[gcc/cp/pt.cc:123]()` |

Sources: `[gcc/cp/pt.cc:113-124]`

---

## Template Processing Pipeline

### Declaration and Parameter Processing

The parser interfaces with `[gcc/cp/pt.cc]()` via `[gcc/cp/parser.cc]()` to open template scopes and process template parameter lists (`TEMPLATE_TYPE_PARM`, `TEMPLATE_PARM_INDEX`).

```mermaid
graph LR
    A["cp_parser_template_declaration <br/>[gcc/cp/parser.cc]"] --> B["note_template_header <br/>[gcc/cp/pt.cc:166]"]
    B --> C["build_template_parm_index <br/>[gcc/cp/pt.cc:173-183]"]
    C --> D["Process TEMPLATE_DECL"]
```

Sources: `[gcc/cp/pt.cc:166-183]`, `[gcc/cp/parser.cc:1-50]`

### Instantiation and Substitution (`tsubst`)

When a template is instantiated with concrete arguments, `tsubst` routines recursively descend into the AST, applying the argument substitution map managed by `local_specialization_stack` (`[gcc/cp/pt.cc:85-108]()`). Deferred instantiations are appended to `pending_templates` (`[gcc/cp/pt.cc:68-69]()`).

Sources: `[gcc/cp/pt.cc:62-108]`, `[gcc/cp/pt.cc:151-165]`

---

## Template Argument Deduction and Unification

Template argument deduction matches function template parameters against call arguments by invoking `unify()` (`[gcc/cp/pt.cc:151]()`) and `type_unification_real()` (`[gcc/cp/pt.cc:162-165]()`).

### Unification Flags

Unification behavior is governed by bitmask flags defined in `[gcc/cp/pt.cc:131-138]()`:
- `UNIFY_ALLOW_NONE` (`0`): Strict matching required.
- `UNIFY_ALLOW_MORE_CV_QUAL` (`1`): Argument can have tighter cv-qualifiers.
- `UNIFY_ALLOW_DERIVED` (`4`): Argument can be a derived class.
- `UNIFY_ALLOW_INTEGER` (`8`): Allow integer conversions.

Sources: `[gcc/cp/pt.cc:131-165]`

---

## Modern Extensions: Reflection and Metafunctions

C++26 reflection features integrate with the template system via `[gcc/cp/reflect.cc]()`. The reflection type `std::meta::info` is initialized at startup:

```c
void init_reflection ()
{
  meta_info_type_node = make_node (LANG_TYPE);
  // ...
  record_builtin_type (RID_MAX, "decltype(^^int)", meta_info_type_node);
}
```
Reflections of template entities are produced using `get_location()` and `get_reflection()` (`[gcc/cp/reflect.cc:140-142]()`).

Sources: `[gcc/cp/reflect.cc:58-81]`, `[gcc/cp/reflect.cc:140-142]`

---

## Error Detection and Diagnostics

To prevent infinite compilation loops resulting from recursive template instantiations, GCC enforces a maximum depth check governed by `excessive_deduction_depth` (`[gcc/cp/pt.cc:111]()`). Constexpr qualification of template instantiations is validated via `is_instantiation_of_constexpr()` (`[gcc/cp/constexpr.cc:60-67]()`).

Sources: `[gcc/cp/pt.cc:111]`, `[gcc/cp/constexpr.cc:60-67]`

---

