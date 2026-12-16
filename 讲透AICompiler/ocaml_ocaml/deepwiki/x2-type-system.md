<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · extra page Type System · fetched 2026-11-17 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [testsuite/tests/formats-transition/ignored_scan_counters.ml](testsuite/tests/formats-transition/ignored_scan_counters.ml)
- [testsuite/tests/printing-types/disambiguation.ml](testsuite/tests/printing-types/disambiguation.ml)
- [testsuite/tests/typing-extensions/cast.ml](testsuite/tests/typing-extensions/cast.ml)
- [testsuite/tests/typing-extensions/disambiguation.ml](testsuite/tests/typing-extensions/disambiguation.ml)
- [testsuite/tests/typing-extensions/extensions.ml](testsuite/tests/typing-extensions/extensions.ml)
- [testsuite/tests/typing-extensions/open_types.ml](testsuite/tests/typing-extensions/open_types.ml)
- [testsuite/tests/typing-fstclassmod/errors.ml](testsuite/tests/typing-fstclassmod/errors.ml)
- [testsuite/tests/typing-fstclassmod/nondep_instance.ml](testsuite/tests/typing-fstclassmod/nondep_instance.ml)
- [testsuite/tests/typing-fstclassmod/scope_escape.ml](testsuite/tests/typing-fstclassmod/scope_escape.ml)
- [testsuite/tests/typing-gadts/return_type.ml](testsuite/tests/typing-gadts/return_type.ml)
- [testsuite/tests/typing-immediate/immediate.ml](testsuite/tests/typing-immediate/immediate.ml)
- [testsuite/tests/typing-misc/pr14603.ml](testsuite/tests/typing-misc/pr14603.ml)
- [testsuite/tests/typing-misc/pr7937.ml](testsuite/tests/typing-misc/pr7937.ml)
- [testsuite/tests/typing-misc/records.ml](testsuite/tests/typing-misc/records.ml)
- [testsuite/tests/typing-misc/variant.ml](testsuite/tests/typing-misc/variant.ml)
- [testsuite/tests/typing-missing-cmi-3/middle.ml](testsuite/tests/typing-missing-cmi-3/middle.ml)
- [testsuite/tests/typing-missing-cmi-3/original.ml](testsuite/tests/typing-missing-cmi-3/original.ml)
- [testsuite/tests/typing-missing-cmi-3/user.ml](testsuite/tests/typing-missing-cmi-3/user.ml)
- [testsuite/tests/typing-modular-explicits/general.ml](testsuite/tests/typing-modular-explicits/general.ml)
- [testsuite/tests/typing-modular-explicits/typedefs.ml](testsuite/tests/typing-modular-explicits/typedefs.ml)
- [testsuite/tests/typing-modules/Test.ml](testsuite/tests/typing-modules/Test.ml)
- [testsuite/tests/typing-modules/applicative_functor_type.ml](testsuite/tests/typing-modules/applicative_functor_type.ml)
- [testsuite/tests/typing-modules/extension_constructors_errors_test.ml](testsuite/tests/typing-modules/extension_constructors_errors_test.ml)
- [testsuite/tests/typing-modules/firstclass.ml](testsuite/tests/typing-modules/firstclass.ml)
- [testsuite/tests/typing-modules/functors.ml](testsuite/tests/typing-modules/functors.ml)
- [testsuite/tests/typing-modules/pr6394.ml](testsuite/tests/typing-modules/pr6394.ml)
- [testsuite/tests/typing-modules/records_errors_test.ml](testsuite/tests/typing-modules/records_errors_test.ml)
- [testsuite/tests/typing-modules/variants_errors_test.ml](testsuite/tests/typing-modules/variants_errors_test.ml)
- [testsuite/tests/typing-objects-bugs/pr4018_bad.compilers.reference](testsuite/tests/typing-objects-bugs/pr4018_bad.compilers.reference)
- [testsuite/tests/typing-private/private.compilers.principal.reference](testsuite/tests/typing-private/private.compilers.principal.reference)
- [testsuite/tests/typing-private/private.compilers.reference](testsuite/tests/typing-private/private.compilers.reference)
- [testsuite/tests/typing-short-paths/cycles.ml](testsuite/tests/typing-short-paths/cycles.ml)
- [testsuite/tests/typing-short-paths/errors.ml](testsuite/tests/typing-short-paths/errors.ml)
- [testsuite/tests/typing-warnings/records.ml](testsuite/tests/typing-warnings/records.ml)
- [typing/btype.ml](typing/btype.ml)
- [typing/btype.mli](typing/btype.mli)
- [typing/ctype.ml](typing/ctype.ml)
- [typing/ctype.mli](typing/ctype.mli)
- [typing/datarepr.ml](typing/datarepr.ml)
- [typing/datarepr.mli](typing/datarepr.mli)
- [typing/env.ml](typing/env.ml)
- [typing/env.mli](typing/env.mli)
- [typing/envaux.ml](typing/envaux.ml)
- [typing/errortrace.ml](typing/errortrace.ml)
- [typing/errortrace.mli](typing/errortrace.mli)
- [typing/errortrace_report.ml](typing/errortrace_report.ml)
- [typing/gprinttyp.ml](typing/gprinttyp.ml)
- [typing/ident.ml](typing/ident.ml)
- [typing/ident.mli](typing/ident.mli)
- [typing/includecore.ml](typing/includecore.ml)
- [typing/includecore.mli](typing/includecore.mli)
- [typing/includemod.ml](typing/includemod.ml)
- [typing/includemod.mli](typing/includemod.mli)
- [typing/includemod_errorprinter.ml](typing/includemod_errorprinter.ml)
- [typing/mtype.ml](typing/mtype.ml)
- [typing/mtype.mli](typing/mtype.mli)
- [typing/oprint.ml](typing/oprint.ml)
- [typing/out_type.ml](typing/out_type.ml)
- [typing/out_type.mli](typing/out_type.mli)
- [typing/outcometree.mli](typing/outcometree.mli)
- [typing/path.ml](typing/path.ml)
- [typing/path.mli](typing/path.mli)
- [typing/predef.ml](typing/predef.ml)
- [typing/predef.mli](typing/predef.mli)
- [typing/printtyp.ml](typing/printtyp.ml)
- [typing/printtyp.mli](typing/printtyp.mli)
- [typing/rawprinttyp.ml](typing/rawprinttyp.ml)
- [typing/subst.ml](typing/subst.ml)
- [typing/subst.mli](typing/subst.mli)
- [typing/typeclass.ml](typing/typeclass.ml)
- [typing/typecore.ml](typing/typecore.ml)
- [typing/typecore.mli](typing/typecore.mli)
- [typing/typedecl.ml](typing/typedecl.ml)
- [typing/typedecl.mli](typing/typedecl.mli)
- [typing/typedecl_immediacy.ml](typing/typedecl_immediacy.ml)
- [typing/typedecl_immediacy.mli](typing/typedecl_immediacy.mli)
- [typing/typedecl_properties.ml](typing/typedecl_properties.ml)
- [typing/typedecl_properties.mli](typing/typedecl_properties.mli)
- [typing/typedecl_unboxed.ml](typing/typedecl_unboxed.ml)
- [typing/typedecl_unboxed.mli](typing/typedecl_unboxed.mli)
- [typing/typedecl_variance.mli](typing/typedecl_variance.mli)
- [typing/typemod.ml](typing/typemod.ml)
- [typing/typemod.mli](typing/typemod.mli)
- [typing/typeopt.ml](typing/typeopt.ml)
- [typing/typeopt.mli](typing/typeopt.mli)
- [typing/types.ml](typing/types.ml)
- [typing/types.mli](typing/types.mli)
- [typing/typetexp.ml](typing/typetexp.ml)
- [typing/typetexp.mli](typing/typetexp.mli)

</details>



This page describes OCaml's type system implementation in the compiler. It explains how types are represented, unified, checked, and manipulated throughout the compilation process, covering the core type system, unification, generalization, GADT support, the module system type-checker, and the environment.

## Overview

OCaml's type system is based on the Hindley-Milner framework, extended to support features like polymorphic variants, objects, and Generalized Algebraic Data Types (GADTs). It performs automatic type inference via a constraint-based algorithm that derives the most general type for expressions and patterns without explicit annotations.

The core components of the type system include:

- **Core type representations:** The internal representation of types is defined mainly in `Types` and manipulated in `Btype`.
- **Unification and checking:** Type equality, unification, and subtyping checks are implemented in `Ctype`.
- **Type inference of expressions and patterns:** Logic for typing expressions/patterns is implemented in `Typecore` and `Typetexp`.
- **Type environments:** The typing environment `Env` tracks identifiers and their types in a persistent functional structure.
- **Module system type-checker:** Handling modules, signatures, and functors is done by `Typemod` and inclusion checks by `Includemod`.

Sources: [typing/ctype.ml:16-62](), [typing/typecore.ml:16-43](), [typing/env.ml:16-32]()

---

## Type Representation

### Core Type Structure

OCaml represents types via the `type_expr` data structure, which wraps a `type_desc` variant describing the kind of the type. Each `type_expr` carries metadata such as levels and scopes that govern generalization and unification behavior.

```mermaid
classDiagram
    class type_expr {
        +type_desc desc
        +int level
        +int scope
        +int id
    }

    class type_desc {
      <<enumeration>>
      Tvar(string option)
      Tarrow(arg_label, type_expr, type_expr, commutable)
      Ttuple(type_expr list)
      Tconstr(Path.t, type_expr list, abbrev_memo ref)
      Tobject(type_expr, type_expr option ref)
      Tfield(string, field_kind, type_expr, type_expr)
      Tnil
      Tlink(type_expr)
      Tsubst(type_expr, type_expr option)
      Tvariant(row_desc)
      Tunivar(string option)
      Tpoly(type_expr, type_expr list)
      Tpackage(package)
    }

    type_expr *-- type_desc
```

- `Tvar` represents a type variable such as `'a`.
- `Tarrow` represents function types with argument labels.
- `Tconstr` is a type constructor applied to parameters (e.g., `int`, `'a list`).
- `Tlink` is used internally during unification to link type variables to their representatives.
- `Tpoly` represents polymorphic types with explicit quantification.
- Various other constructors support objects, polymorphic variants, packages, and extensible rows.

This structure supports sharing via mutable indirections (`Tlink`) and tracking of abstraction levels.

Sources: [typing/types.ml:21-52](), [typing/types.mli:16-37]()

### Type Levels and Generalization

A crucial concept in OCaml's type system is the *level* associated with each type node, which controls *generalization*—deciding when types can become polymorphic or must remain monomorphic:

- **current_level:** The depth level during typing, incremented when entering scopes.
- **nongen_level:** Marks the minimal level for non-generalizable types (e.g., those affected by the value restriction).
- **generic_level:** The maximum level, indicating fully generalizable, universally quantified types.

Levels decrease when going deeper. Variables and types with level equal to `generic_level` are fully polymorphic and can be instantiated freely.

The compiler raises and lowers these levels during typing to control whether free variables can be generalized or locked at a monomorphic level.

Sources: [typing/ctype.ml:42-62](), [typing/ctype.ml:187-195]()

---

## Type Unification and Checking

### Unification Algorithm

The unification algorithm is the core operation of type inference, combining two types by finding a substitution that makes them structurally equal. It is implemented primarily in `ctype.ml`.

Key points:

- Unification tries to prove *equality* between type expressions.
- If either side is a type variable (`Tvar`), the algorithm links it to the other, performing an occurs check to avoid infinite types.
- For constructed types `Tconstr`, it checks path equality and unifies parameters.
- For functions `Tarrow`, tuple `Ttuple`, objects, variants, etc., unification is done recursively on their components.
- On mismatch, unification raises exceptions with rich traces to report detailed error messages.

```mermaid
flowchart TD
    unify["ctype.ml: unify env ty1 ty2"] --> check_eq{"Are ty1 and ty2 equal?"}
    check_eq -->|"Yes"| success["Return successfully"]
    check_eq -->|"No"| is_var{"Is one a Tvar (type variable)?"}
    is_var -->|"Yes"| update_level["update_level(ty1, ty2)"]
    update_level --> occur_check{"Perform occurs check"}
    occur_check --> link["Link Tvar to counterpart (via Tlink)"]
    is_var -->|"No"| match_desc{"Match type_desc constructors"}
    match_desc -->|"Tarrow"| unify_args["Recursively unify argument labels and types"]
    match_desc -->|"Tconstr"| unify_params["Check Paths and unify parameters recursively"]
    match_desc -->|"Mismatch"| raise_unify["Raise Unify exception with trace"]
```

Unification also respects type levels for generalization and happens with exception handling to build detailed error traces.

Sources: [typing/ctype.ml:80-106](), [typing/ctype.ml:800-1100]()

### Type Environments (`Env`)

The typing environment `Env.t` holds all information about visible declarations: types, values, modules, classes, extensions, and so on.

- Functional persistent data structure enabling undo and reuse.
- Provides lookup functions by paths (`Path.t`) or long identifiers (`Longident.t`).
- Tracks imported modules and opened signatures.
- Manages shadowing, freshness of identifiers, and marks usage for warnings/errors.

Important functions include:

- `Env.lookup_value`: Finds a value description for a given identifier.
- `Env.find_type`: Finds type declarations by path.
- `Env.add_type`: Inserts new type declarations, supporting polymorphism and visibility.
- `Env.open_signature`: Extends the environment by opening a module signature.
- Environment interaction involves normalization of paths and expansion of manifest types.

```mermaid
graph TD
    Env["Env.t"]
    Env --> Lookup["lookup_value / find_type / find_module"]
    Env --> Add["add_type / add_value"]
    Env --> OpenSig["open_signature"]
```

Sources: [typing/env.ml:146-178](), [typing/env.mli:85-95]()

---

## Module System Type-Checker

The module system enforces typing rules on modules, module types, functors, and signatures.

- The main module typing driver is `Typemod`.
- Inclusion and subtyping checks between signatures are done by `Includemod`.
- `Includecore` assists with core inclusion checks of individual signature components like values, types, and extensions.

### Signature Inclusion

`Includemod.signatures` checks whether one signature is included in (is a subtype of) another. This includes:

- Matching signature items by identifiers.
- Checking value descriptions with variance and subtyping via `Includecore.value_descriptions`.
- Checking type declarations for compatibility, including manifest types and variance.
- Recursive checks of submodules and functor parameters.

```mermaid
flowchart LR
    incl[Includemod.signatures]
    incl --> match["Match signature items"]
    match --> val_check[Includecore.value_descriptions]
    match --> ty_check[Includecore.type_declarations]
    val_check --> unify_test[Ctype.moregen (check implementation generality)]
    ty_check --> variant_check[Check variance and manifest compatibility]
```

The module system uses the environment to resolve paths, normalize types, and enforce aliasing and sharing constraints.

Sources: [typing/includemod.ml:22-41](), [typing/typemod.ml:100-115]()

---

## Type Inference Process

### Typetexp and Typecore

- **Typetexp** converts syntactic type expressions (`Parsetree.core_type`) into internal types (`Types.type_expr`), handling scoping of type variables and genericity via `TyVarEnv`.
- **Typecore** performs the main typing of expressions, patterns, and top-level bindings.
- Typing is expressed by functions such as `type_expression` and `type_binding` which take an environment and return typed trees (`Typedtree`).

```mermaid
sequenceDiagram
    participant P as Parsetree
    participant TC as Typecore.ml
    participant TE as Typetexp.ml
    participant CT as Ctype.ml
    participant T as Typedtree

    P->>TC: type_expression(env, expr)
    TC->>TE: transl_type(env, core_type)
    TE-->>TC: type_expr
    TC->>CT: unify(env, inferred_ty, expected_ty)
    CT-->>TC: success / exception
    TC->>T: Build typed expression node (Texp_apply, Texp_function, ...)
```

This sequence shows the flow from source code parsing to internal typed tree construction.

Sources: [typing/typecore.ml:115-132](), [typing/typetexp.ml:18-51]()

### GADT Support

Generalized Algebraic Data Types enrich OCaml's type system by allowing constructors to refine the return types of sum types with local existential constraints.

- When a GADT constructor pattern is matched, `Typecore` extracts existential variables and related type equations.
- The environment tracks these local constraints (using `Env.has_local_constraints`) to prevent unsound type generalization.
- The unification system (`Ctype`) respects these constraints during checking.
- OCaml emits warnings and errors if GADT constraints are violated or if unification fails with existential variables.

```mermaid
flowchart TD
    GADTConstructor["Matching a GADT constructor"]
    GADTConstructor --> ExtractExistentials["Typecore: extract existential vars and equations"]
    ExtractExistentials --> EnvAddConstraints["Add constraints to Env"]
    EnvAddConstraints --> Unify["Unification in Ctype aware of GADT constraints"]
    Unify --> Success["Typing success or detailed error"]
```

GADT support is tightly coupled with existentials and the environment constraint management to ensure sound typing.

Sources: [typing/typecore.ml:79-82](), [typing/ctype.ml:162-174]()

---

## Error Handling and Printing

OCaml's type system produces detailed error messages enriched with context:

- The `type_forcing_context` variant explains why a type was expected, e.g., condition of an `if`, body of a `while`.
- Unification errors produce traces (`Errortrace`) showing the steps leading to the mismatch.
- `Printtyp` converts internal types and module types back to readable forms with alpha-renaming and namespace disambiguation.
- Error messages specifically mention inconsistent labels, wrong arities, and unsound usages enabled by precise tracking in `typecore` and `ctype`.

```mermaid
classDiagram
    class type_forcing_context {
      <<enumeration>>
      If_conditional
      If_no_else_branch
      While_loop_conditional
      While_loop_body
      For_loop_start_index
      For_loop_stop_index
      For_loop_body
      Assert_condition
      Sequence_left_hand_side
      When_guard
    }

    class Errortrace {
      +unification_trace
      +contextual_errors
    }

    class Printtyp {
      +type_expr: type_expr -> string
      +module_type: module_type -> string
      +value_desc: value_description -> string
    }
```

This machinery provides highly informative and user-friendly diagnostics.

Sources: [typing/typecore.ml:32-43](), [typing/printtyp.ml:32-54](), [typing/ctype.ml:66-78]()

---

# Summary Mermaid Diagrams Bridging Natural Language to Code Entities

### OCaml Type System Core Components and Code Modules

```mermaid
graph LR
    Types["Types module (type_expr, type_desc)"]
    Btype["Btype (basic type constructors, substitution)"]
    Ctype["Ctype (type unification, subtyping)"]
    Typecore["Typecore (expression and pattern typing)"]
    Typetexp["Typetexp (translates Parsetree types to Types)"]
    Env["Env (typing environment)"]
    Typemod["Typemod (module system typing)"]
    Includemod["Includemod (signature inclusion checks)"]

    Types --> Btype
    Btype --> Ctype
    Ctype --> Typecore
    Typetexp --> Typecore
    Env --> Typecore
    Env --> Typemod
    Typemod --> Includemod
```

This diagram shows dependencies and flow among key code modules for the type system.

---

### Expression Typing Flow from Syntax to Typedtree

```mermaid
sequenceDiagram
    participant Parsetree
    participant Typetexp as Typetexp.ml
    participant Typecore as Typecore.ml
    participant Ctype as Ctype.ml
    participant Typedtree

    Parsetree->>Typetexp: Convert core_type -> type_expr
    Typetexp-->>Typecore: type_expr
    Typecore->>Ctype: unify(inferred_type, expected_type)
    Ctype-->>Typecore: unification result or error
    Typecore->>Typedtree: Build typed expression node
```

This sequence captures the main data flow of type inference.

---

# References by Source Files

- `typing/ctype.ml` — type unification, core operations, exception tracing.
- `typing/typecore.ml` — inference on core expressions and patterns, error contexts.
- `typing/env.ml` — environment management, lookup, and usage tracking.
- `typing/typemod.ml` — module typing and environment extension.
- `typing/includemod.ml` — module signature inclusion and subtyping checks.
- `typing/typetexp.ml` — translating parsed type expressions to internal representations.
- `typing/printtyp.ml` — printing and pretty-printing types and signatures.
- `typing/typecore.mli` and `.ml` — interface and implementation of core typechecking.
- `typing/ctype.mli` and `.ml` — interface and implementation of core type operations.

---

This page provided a technical deep dive into OCaml's type system implementation, revealing the components, their interactions, and the key code entities driving type representation, checking, generalization, GADT handling, module typing, and error handling.

---

