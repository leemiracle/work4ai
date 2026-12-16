<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · page 7 File Formats and Object Files · fetched 2026-11-17 -->

# File Formats and Object Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmcomp/afl_instrument.ml](asmcomp/afl_instrument.ml)
- [asmcomp/cmm_helpers.ml](asmcomp/cmm_helpers.ml)
- [asmcomp/cmm_helpers.mli](asmcomp/cmm_helpers.mli)
- [asmcomp/strmatch.ml](asmcomp/strmatch.ml)
- [asmcomp/strmatch.mli](asmcomp/strmatch.mli)
- [file_formats/cmo_format.mli](file_formats/cmo_format.mli)
- [file_formats/cmt_format.ml](file_formats/cmt_format.ml)
- [file_formats/cmt_format.mli](file_formats/cmt_format.mli)
- [file_formats/cmx_format.mli](file_formats/cmx_format.mli)
- [file_formats/cmxs_format.mli](file_formats/cmxs_format.mli)
- [middle_end/compilenv.ml](middle_end/compilenv.ml)
- [middle_end/compilenv.mli](middle_end/compilenv.mli)
- [runtime/caml/gc_stats.h](runtime/caml/gc_stats.h)
- [runtime/caml/globroots.h](runtime/caml/globroots.h)
- [runtime/dynlink_nat.c](runtime/dynlink_nat.c)
- [runtime/gc_stats.c](runtime/gc_stats.c)
- [runtime/globroots.c](runtime/globroots.c)
- [testsuite/tests/shapes/aliases.ml](testsuite/tests/shapes/aliases.ml)
- [testsuite/tests/shapes/comp_units.ml](testsuite/tests/shapes/comp_units.ml)
- [testsuite/tests/shapes/functors.ml](testsuite/tests/shapes/functors.ml)
- [testsuite/tests/shapes/incl_md_typeof.ml](testsuite/tests/shapes/incl_md_typeof.ml)
- [testsuite/tests/shapes/more_func.ml](testsuite/tests/shapes/more_func.ml)
- [testsuite/tests/shapes/nested_types.ml](testsuite/tests/shapes/nested_types.ml)
- [testsuite/tests/shapes/open_arg.ml](testsuite/tests/shapes/open_arg.ml)
- [testsuite/tests/shapes/open_struct.ml](testsuite/tests/shapes/open_struct.ml)
- [testsuite/tests/shapes/recmodules.ml](testsuite/tests/shapes/recmodules.ml)
- [testsuite/tests/shapes/rotor_example.ml](testsuite/tests/shapes/rotor_example.ml)
- [testsuite/tests/shapes/shape_size_blowup.ml](testsuite/tests/shapes/shape_size_blowup.ml)
- [testsuite/tests/shapes/simple.ml](testsuite/tests/shapes/simple.ml)
- [testsuite/tests/shapes/typeof_include.ml](testsuite/tests/shapes/typeof_include.ml)
- [tools/objinfo.ml](tools/objinfo.ml)
- [typing/shape.ml](typing/shape.ml)
- [typing/shape.mli](typing/shape.mli)

</details>



The OCaml compiler system employs a set of binary file formats designed to store compiled interfaces, bytecode and native-code objects, and rich typing and semantic metadata. These artifacts form the backbone of the compilation process and support advanced tooling by providing persistent type information and structure descriptions.

This page provides a high-level overview of these file formats, their roles, and how they relate to one another in the OCaml toolchain. For detailed technical explanations, including binary layout, header formats, and exact serialization semantics, see the child pages:
- [Compiled Interface and Object Formats](#7.1)
- [Shapes and UIDs](#7.2)

---

## Overview of OCaml Binary Artifacts

The OCaml compiler produces several key file formats during compilation. These files serve as inputs and outputs for the bytecode and native code compilers, and as metadata stores for development tools such as Merlin and odoc.

| Extension | Description               | Typical Contents                         |
|-----------|---------------------------|----------------------------------------|
| `.cmi`    | Compiled interface         | Exported signatures, type information  |
| `.cmo`    | Bytecode object            | Bytecode instructions, linking info    |
| `.cma`    | Bytecode library archive   | Archive of multiple `.cmo` units        |
| `.cmx`    | Native-code object         | Native code, cross-module optimization |
| `.cmxa`   | Native-code library        | Archive of `.cmx` and `.o/.obj` files   |
| `.cmxs`   | Native plugin (shared object) | Dynamically loadable native code       |
| `.cmt`/`.cmti` | Typedtree and semantic metadata | Typed AST, environment, shapes, UIDs  |

### Magic Numbers

Each OCaml binary file format starts with a *magic number*—a unique string to identify the format and version compatibility. These magic numbers are defined and maintained in the `Config` module and ensure that files are decoded correctly only by matching OCaml tool versions [file_formats/cmt_format.ml:28-30]().

---

## Compiler Artifact Generation Flow

The following diagram summarizes how the OCaml frontend and compiler drivers produce these various binary artifacts:

```mermaid
title "OCaml Compiler Artifact Generation Flow"
graph TD
  subgraph frontend[Frontend (Parsing & Typing)]
    MLI["Interface Source (.mli)"]
    ML["Implementation Source (.ml)"]
  end

  subgraph driver["Compiler Drivers"]
    OCAMLC["ocamlc (Bytecode Compiler)"]
    OCAMLOPT["ocamlopt (Native-Compile Driver)"]
  end

  subgraph binary["Binary Artifacts"]
    CMI[".cmi (Compiled Interface)"]
    CMO[".cmo (Bytecode Object)"]
    CMX[".cmx (Native Object)"]
    CMT[".cmt / .cmti (Typedtree and Metadata)"]
    CMA[".cma (Bytecode Library)"]
    CMXA[".cmxa (Native Archive)"]
    CMXS[".cmxs (Native Plugin)"]
  end

  MLI -->|Typechecking & Interface Generation| OCAMLC
  MLI --> OCAMLOPT
  ML -->|Typed & Compiled| OCAMLC
  ML --> OCAMLOPT

  OCAMLC --> CMI
  OCAMLC --> CMO
  OCAMLC --> CMT

  OCAMLOPT --> CMI
  OCAMLOPT --> CMX
  OCAMLOPT --> CMT

  CMO --> CMA
  CMX --> CMXA
  CMX --> CMXS
```

This flow highlights the production of compiled interface files `.cmi` early in both compilation modes, object files `.cmo` (bytecode) or `.cmx` (native), and auxiliary typedtree metadata `.cmt` (or `.cmti` for interfaces). Archive files `.cma` and `.cmxa` bundle these objects for linking and distribution.

Sources: [tools/objinfo.ml:18-32](), [file_formats/cmt_format.mli:20-32]()

---

## Compiled Interface and Object Formats

Compiled interface (`.cmi`), bytecode object (`.cmo`), and native object (`.cmx`) files are the core products of OCaml compilation.

- **Compiled Interface Files (`.cmi`)**:  
  Store the exported signature of a compilation unit including type declarations, type abbreviations, and related metadata. The primary record is `cmi_infos` that contains the unit name and CRC hashes of imported interfaces to detect inconsistencies [tools/objinfo.ml:96-101]().  

- **Bytecode Object Files (`.cmo`)**:  
  Contain the bytecode instructions for a single compilation unit plus linking metadata. These hold a `compunit` record recording unit name, imports, required globals, and any primitives defined in the module [tools/objinfo.ml:59-72]().  

- **Native Object Files (`.cmx`)**:  
  Contain the native code generated along with cross-module optimization results and approximation data aiding global optimizations. Native archives (`.cmxa`) collect multiple `.cmx`s along with compiled C objects.  

For more extensive details on layout, headers, magic numbers, and reading/writing these files, see [Compiled Interface and Object Formats](#7.1).

Sources: [tools/objinfo.ml:59-101](), [file_formats/cmt_format.mli:20-32]()

---

## Typedtree Metadata: `.cmt` and `.cmti`

To support tooling needs such as IDE semantic analysis, jump-to-definition, and documentation extraction, OCaml generates `.cmt` and `.cmti` files containing the typed abstract syntax tree (Typedtree) and additional semantic shape information.

- `.cmt` files accompany implementation files and `.cmti` files accompany interface files.
- These files store a rich `cmt_infos` record which includes:
  - Module name
  - Typedtree annotations (`binary_annots`)
  - The initial typing environment from the compiler (`Env.t`)
  - Source file paths and compilation flags
  - Shape representation of the implementation (`Shape.t option`)
  - Occurrence indexes for semantic navigation
  - UID-to-declaration mappings for tooling references
  - Lists of dependencies between UIDs

**Overview of `.cmt` Metadata Components**

```mermaid
classDiagram
  class cmt_infos {
    +string cmt_modname
    +binary_annots cmt_annots
    +Env.t cmt_initial_env
    +Shape.t option cmt_impl_shape
    +item_declaration Tbl cmt_uid_to_decl
    +(string * Location.t)[] cmt_comments
    +string[] cmt_args
    +Load_path.paths cmt_loadpath
    +Digest.BLAKE128.t option cmt_source_digest
    +(Uid.Deps.kind * Uid.t * Uid.t)[] cmt_declaration_dependencies
    +(Longident.t Location.loc * Shape_reduce.result)[] cmt_ident_occurrences
  }

  class Shape_Uid {
    +Compilation_unit(string)
    +Item{comp_unit:string; id:int; from: Unit_info.intf_or_impl}
    +Local_opaque_item{comp_unit:string; id:int}
    +Internal
    +Predef(string)
  }

  class binary_annots {
    <<union>>
    Implementation(structure)
    Interface(signature)
    Partial_implementation(array)
    Partial_interface(array)
    Packed(Types.signature, string list)
  }

  cmt_infos "1" --> "*" Shape_Uid : "UIDs for definitions and dependencies"
  cmt_infos "1" --> "1" binary_annots : "Typedtree AST"
  cmt_infos "1" --> "1" Env.t : "Initial environment"
```

These metadata files enable tools like Merlin, `ocaml-index`, and odoc to provide precise semantic services. They use the **Shape** system to track module implementations abstractly, and **UIDs** (Unique Identifiers) to distinguish individual definitions and declarations consistently across compilation units.

Sources: [file_formats/cmt_format.ml:49-67](), [file_formats/cmt_format.mli:20-32](), [typing/shape.ml:16-191]()

---

## Shapes and UIDs for Semantic Navigation

The **Shape** and **UID** systems form an advanced semantic layer linking source-level entities to their definitions and types as compiled.

### Unique Identifiers (UIDs)

The `Shape.Uid` module provides unique tags for every significant definition (values, types, modules, classes, labels, etc.) in the program. These UIDs encode the compilation unit and an internal identifier, and distinguish between items from compiled units, local opaque items, predefined entities, or internal compiler artifacts [typing/shape.ml:16-90]().

UID dependencies are recorded during compilation and stored in `.cmt` files to enable cross-referencing and dependency tracking.

### Shape Representations

Shapes represent the abstract "structure" of module implementations and signatures. They allow tracking of how individual components (types, values, submodules) relate and reduce through module expressions such as functor applications or aliases [typing/shape.ml:179-191](). This abstraction is crucial for tooling to model complex modules without loading full implementations eagerly.

### Leveraging Shapes and UIDs

External tools use the shape system to:

- Build shapes for a path prefix, resolving semantic meanings bound to names.
- Reduce shapes fully to understand actual definitions.
- Access the declaration locations via UID-to-declaration tables in `.cmt` files.
- Track dependencies and enable precise refactoring and navigation features.

See [Shapes and UIDs](#7.2) for detailed technical exposition.

---

## Runtime Interaction and Native Plugins

The OCaml runtime interacts with these compiled artifacts primarily during dynamic linking and loading of plugins.

- Native plugins (`.cmxs`) are shared objects dynamically loaded at runtime.
- The runtime's dynamic linker registers global roots, frametables, and symbols for garbage collection and exception handling.
- Functions such as `caml_register_dyn_globals` in the runtime's `globroots.c` manage registered global roots from dynamically loaded native code [runtime/globroots.c:200-205]().
- The native toplevel and dynamic linker (`dynlink_nat.c`) facilitate loading and executing code from `.cmxs` files [runtime/dynlink_nat.c:73-160]().

---

# Summary

OCaml's binary file formats encapsulate various stages and facets of compilation from typing information to executable code and rich typed metadata. The `.cmi`, `.cmo`, `.cmx`, and archive files represent core compiled outputs, while `.cmt` and `.cmti` files provide the typedtree and semantic shapes system vital for tooling integration. The runtime system uses these artifacts dynamically during native code loading and linking.

For comprehensive technical details on file headers, serialization formats, the exact content of compiled interfaces and objects, and the intricate shape and UID schemes, consult the child pages:

- [Compiled Interface and Object Formats](#7.1)  
- [Shapes and UIDs](#7.2)

---

## Sources

- tools/objinfo.ml:18-101  
- file_formats/cmt_format.ml:28-67  
- file_formats/cmt_format.mli:20-32  
- typing/shape.ml:16-191  
- runtime/globroots.c:200-205  
- runtime/dynlink_nat.c:73-160

---

