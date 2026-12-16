<!-- source: DeepWiki mcp.deepwiki.com · repo pionxzh/wakaru · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/core/src/driver/unpack/interop_report.rs](crates/core/src/driver/unpack/interop_report.rs)
- [crates/core/src/driver/unpack/phases.rs](crates/core/src/driver/unpack/phases.rs)
- [crates/core/src/facts.rs](crates/core/src/facts.rs)
- [crates/core/src/kept_require.rs](crates/core/src/kept_require.rs)
- [crates/core/src/provider_interface.rs](crates/core/src/provider_interface.rs)
- [crates/core/src/reexport_consolidation.rs](crates/core/src/reexport_consolidation.rs)
- [crates/core/src/rules/arrow_function.rs](crates/core/src/rules/arrow_function.rs)
- [crates/core/src/rules/mod.rs](crates/core/src/rules/mod.rs)
- [crates/core/src/rules/pipeline.rs](crates/core/src/rules/pipeline.rs)
- [crates/core/src/rules/transpiler_helper_utils/ts_helpers.rs](crates/core/src/rules/transpiler_helper_utils/ts_helpers.rs)
- [crates/core/src/rules/un_esm.rs](crates/core/src/rules/un_esm.rs)
- [crates/core/src/rules/un_esm/export_getters.rs](crates/core/src/rules/un_esm/export_getters.rs)
- [crates/core/src/rules/un_esm/export_storage.rs](crates/core/src/rules/un_esm/export_storage.rs)
- [crates/core/src/unpacker/emit_esm.rs](crates/core/src/unpacker/emit_esm.rs)
- [crates/core/src/unpacker/esbuild.rs](crates/core/src/unpacker/esbuild.rs)
- [crates/core/src/unpacker/esbuild/bindings.rs](crates/core/src/unpacker/esbuild/bindings.rs)
- [crates/core/src/unpacker/esbuild/emit.rs](crates/core/src/unpacker/esbuild/emit.rs)
- [crates/core/src/unpacker/esbuild/factories.rs](crates/core/src/unpacker/esbuild/factories.rs)
- [crates/core/src/unpacker/esbuild/glob_import.rs](crates/core/src/unpacker/esbuild/glob_import.rs)
- [crates/core/src/unpacker/esbuild/lazy_import.rs](crates/core/src/unpacker/esbuild/lazy_import.rs)
- [crates/core/src/unpacker/esbuild/ownership.rs](crates/core/src/unpacker/esbuild/ownership.rs)
- [crates/core/src/unpacker/esbuild/scope.rs](crates/core/src/unpacker/esbuild/scope.rs)
- [crates/core/src/unpacker/esbuild/scope_boundaries.rs](crates/core/src/unpacker/esbuild/scope_boundaries.rs)
- [crates/core/src/unpacker/esbuild/synthesis.rs](crates/core/src/unpacker/esbuild/synthesis.rs)
- [crates/core/src/unpacker/esbuild/tests.rs](crates/core/src/unpacker/esbuild/tests.rs)
- [crates/core/src/unpacker/scope_hoist.rs](crates/core/src/unpacker/scope_hoist.rs)
- [crates/core/src/unpacker/scope_hoist_tests.rs](crates/core/src/unpacker/scope_hoist_tests.rs)
- [crates/core/src/vue_recovery.rs](crates/core/src/vue_recovery.rs)
- [crates/core/src/vue_recovery/attrs.rs](crates/core/src/vue_recovery/attrs.rs)
- [crates/core/src/vue_recovery/context.rs](crates/core/src/vue_recovery/context.rs)
- [crates/core/src/vue_recovery/context/tests.rs](crates/core/src/vue_recovery/context/tests.rs)
- [crates/core/src/vue_recovery/expressions.rs](crates/core/src/vue_recovery/expressions.rs)
- [crates/core/src/vue_recovery/helpers.rs](crates/core/src/vue_recovery/helpers.rs)
- [crates/core/src/vue_recovery/imports.rs](crates/core/src/vue_recovery/imports.rs)
- [crates/core/src/vue_recovery/js_refs.rs](crates/core/src/vue_recovery/js_refs.rs)
- [crates/core/src/vue_recovery/nodes.rs](crates/core/src/vue_recovery/nodes.rs)
- [crates/core/src/vue_recovery/selection.rs](crates/core/src/vue_recovery/selection.rs)
- [crates/core/src/vue_recovery/tests.rs](crates/core/src/vue_recovery/tests.rs)
- [crates/core/src/vue_template.rs](crates/core/src/vue_template.rs)
- [crates/core/src/vue_template/emitter.rs](crates/core/src/vue_template/emitter.rs)
- [crates/core/tests/arrow_function_rule.rs](crates/core/tests/arrow_function_rule.rs)
- [crates/core/tests/bundle_unpack.rs](crates/core/tests/bundle_unpack.rs)
- [crates/core/tests/esbuild_unpack.rs](crates/core/tests/esbuild_unpack.rs)
- [crates/core/tests/facts_rule.rs](crates/core/tests/facts_rule.rs)
- [crates/core/tests/pipeline_helpers_rule.rs](crates/core/tests/pipeline_helpers_rule.rs)
- [crates/core/tests/un_esm_rule.rs](crates/core/tests/un_esm_rule.rs)
- [docs-site/content/docs/project/correctness.mdx](docs-site/content/docs/project/correctness.mdx)
- [docs/architecture.md](docs/architecture.md)
- [docs/cli-debug.md](docs/cli-debug.md)
- [docs/code-map.md](docs/code-map.md)
- [docs/fact-system.md](docs/fact-system.md)
- [docs/proposals/cjs-export-storage.md](docs/proposals/cjs-export-storage.md)
- [docs/rewrite-assumptions.md](docs/rewrite-assumptions.md)
- [docs/rule-dependency-inventory.md](docs/rule-dependency-inventory.md)
- [docs/unpacking.md](docs/unpacking.md)
- [scripts/repro/stats.json](scripts/repro/stats.json)
- [scripts/repro/tslib-helpers-matrix/README.md](scripts/repro/tslib-helpers-matrix/README.md)
- [scripts/repro/tslib-helpers-matrix/compare.mjs](scripts/repro/tslib-helpers-matrix/compare.mjs)
- [scripts/repro/tslib-helpers-matrix/compare.test.mjs](scripts/repro/tslib-helpers-matrix/compare.test.mjs)
- [scripts/repro/tslib-helpers-matrix/matrix.mjs](scripts/repro/tslib-helpers-matrix/matrix.mjs)
- [website/index.html](website/index.html)
- [website/styles.css](website/styles.css)

</details>



This page provides technical definitions, implementation details, and code pointers for Wakaru-specific terminology used across the codebase, documentation, and transformation pipeline.

---

## Pipeline and Rule Definitions

### RewriteLevel
Controls the aggressiveness of decompilation and source recovery [docs/rule-dependency-inventory.md:28-36]. Supported levels are `Minimal`, `Standard`, and `Aggressive`. 
- **Minimal**: Prefers direct, local, high-confidence rewrites aimed at runtime-equivalent output within dynamic-scope limits.
- **Standard** (Default): Recovers common generated-source patterns and standard ESM/transpiler idioms based on strong local evidence.
- **Aggressive**: Enables speculative recovery patterns.
- **Code Pointer**: Referenced in rule run contexts at `crates/core/src/rules/pipeline.rs:71-72` and `crates/core/src/rules/un_esm.rs:64`.

### RuleStage
An enum classifying transformation rules into distinct execution phases within the transformation pipeline [crates/core/src/rules/pipeline.rs:20-28].
- Stages include `Syntax`, `Helpers`, `Structural`, `Complex`, `Modernization`, and `Cleanup`.
- **Code Pointer**: Defined in `crates/core/src/rules/pipeline.rs:20-28`.

### RULE_DESCRIPTORS
The central static registry of all transformation rules, defining their execution stage, declared dependencies (`requires`), run function pointers, and enable gates [docs/rule-dependency-inventory.md:3-8, crates/core/src/rules/pipeline.rs:33-40].
- **Code Pointer**: Defined in `crates/core/src/rules/pipeline.rs:149-159`.

### DceMode
Configures dead code elimination (DCE) behavior during decompilation and unpack phases [crates/core/src/rules/pipeline.rs:114-116]. It determines whether dead declaration removal and unused import stripping are active.
- **Code Pointer**: Defined and checked in `crates/core/src/rules/pipeline.rs:114-116`.

### Barrier 0
The strict synchronization split point in Phase 1 of the multi-module unpack pipeline [docs/fact-system.md:41-57]. Every module is processed independently up to the point just before `UnEsm`, allowing `InterfacePlan` construction across all modules before any module crosses the CommonJS-to-ESM boundary.
- **Code Pointer**: Implemented in `crates/core/src/driver/unpack/phases.rs` and documented in `docs/fact-system.md:41-57`.

```mermaid
graph TD
    Phase1a["Phase_1a_Per_Module"] -->|"Barrier_0"| InterfacePlan["InterfacePlan_Built"]
    InterfacePlan --> Phase1b["Phase_1b_UnEsm_And_Facts"]
    Phase1b --> Barrier["ModuleFactsMap_Barrier"]
    Barrier --> Phase2["Phase_2_Late_Passes"]

    subcode ["Code Entities"]
    Phase1a --> collect_module_facts["collect_module_facts()"]
    InterfacePlan --> build_interface_plan["build_interface_plan()"]
    Phase1b --> UnEsm["UnEsm::new()"]
    Phase2 --> run_commonjs_default_object_composition["run_commonjs_default_object_composition()"]
    end
```
*Sources: [docs/fact-system.md:41-88](), [crates/core/src/driver/unpack/phases.rs]()*

---

## Module Unpacking and Facts

### ModuleFacts
Structured data extracted from a module representing its imports, exports, helper exports, re-exports, and import call edges [docs/fact-system.md:120-128]. These facts serve as the cross-module communication mechanism in Phase 2.
- **Code Pointer**: Defined in `crates/core/src/facts.rs`.

### InterfacePlan
A cross-module routing plan built at Barrier 0 that aggregates all `require()` edges, import tags, and helper exports across the entire bundle [docs/fact-system.md:56-57].
- **Code Pointer**: Defined in `crates/core/src/interface_plan.rs` (referenced in `crates/core/src/rules/pipeline.rs:81`).

### ProviderInterface
The proven set of properties or exports provided by a module that other modules consume via imports or interop wrappers [docs/fact-system.md:11-18].
- **Code Pointer**: Managed in `crates/core/src/facts.rs` and `crates/core/src/driver/unpack/phases.rs`.

### UnpackedModule
The internal representation of a single extracted module from a bundle before or during processing, carrying source text, original identifiers, and optional prepared AST data [docs/architecture.md:104-113].
- **Code Pointer**: Defined in `crates/core/src/types.rs` and `crates/core/src/driver/unpack/merge.rs:39`.

### Provenance
Metadata (`PreparedModuleProvenance`) tracking the origin of an unpacked module (e.g., bundler type, original file path, or synthetic container origin) [crates/core/src/driver/unpack/phases.rs:28].
- **Code Pointer**: Defined in `crates/core/src/types.rs`.

### Unpack Mode
User-facing options (`--unpack`, `--unpack=inspect`, `--unpack=strict`) controlling how bundles are detected, split, and whether heuristic fallback or strict boundaries are enforced [docs/unpacking.md:1-12, crates/architecture.md:93-98].
- **Code Pointer**: Handled in `crates/cli` and `crates/core/src/driver.rs`.

### Factory
A bundler wrapper function (such as webpack module factories or esbuild/Bun `__commonJS` / `__esm` wrappers) enclosing individual module code [docs/unpacking.md:16-54, crates/architecture.md:85-92].
- **Code Pointer**: Implemented across `crates/core/src/unpacker/`.

### Scope Hoisting
An optimization performed by bundlers like esbuild and Rollup where multiple modules are concatenated into a single scope, eliminating module wrapper functions [docs/unpacking.md:51-52]. Wakaru reverses this by splitting scope-hoisted bundles using union-find clustering and namespace boundary detection.
- **Code Pointer**: Implemented in `crates/core/src/unpacker/scope_hoist.rs`.

### Glob Collapse
The transformation where dynamic import or require globs (such as `import("./locale/" + name)`) are analyzed and collapsed into direct static `import()` calls or eliminated when mapping structures permit [docs/unpacking.md:58-75].
- **Code Pointer**: Implemented in `crates/core/src/unpacker/esbuild/lazy_import.rs`.

### Lazy Import Plan
A cross-module strategy for handling lazy-loaded chunks or dynamic imports (`import()`) and deferred module initializers during unpacking [docs/unpacking.md:58-69].
- **Code Pointer**: Implemented in `crates/core/src/unpacker/esbuild/lazy_import.rs`.

---

## Analysis and Transformation

### Export Storage Models
Strategies used by `UnEsm` to convert CommonJS `module.exports` assignments into ESM exports. Models include **Getter**, **Mirror**, **Property**, and **Unrecovered** storage depending on how exports are accessed and mutated [docs/rule-dependency-inventory.md:57-86].
- **Code Pointer**: Implemented in `crates/core/src/rules/un_esm/export_storage.rs`.

### BindingUseIndex
An analysis structure that indexes all reads, writes, and references for every binding in a module AST, enabling safe transformations, renames, and dead code elimination [crates/core/src/rules/un_esm.rs:22].
- **Code Pointer**: Defined in `crates/core/src/analysis/binding_uses.rs`.

### LocalHelperContext
A cached context containing detected transpiler helper identities (e.g., Babel, TypeScript, SWC, or esbuild runtime helpers) within a module, avoiding redundant helper scans during rule execution [crates/core/src/rules/pipeline.rs:76, crates/core/src/rules/transpiler_helper_utils.rs:17].
- **Code Pointer**: Defined in `crates/core/src/rules/transpiler_helper_utils.rs`.

### Callability Pinning
A cross-file or cross-module analysis mechanism where the callability and `this`-reference behavior of functions are pinned to ensure class and constructor recovery rules (`UnEs6Class`, `UnPrototypeClass`) do not break method receivers [docs/rewrite-assumptions.md:72-122, docs/fact-system.md:84-85].
- **Code Pointer**: Managed in `crates/core/src/rules/` class recovery passes.

### StateMachineProgram
The internal intermediate representation and decoder used by `UnRegenerator` and `UnAsyncAwait` to reconstruct structured control flow (loops, `try`/`catch`, `await`) from state-machine-lowered generator functions [docs/rule-dependency-inventory.md:116-118].
- **Code Pointer**: Implemented in async/generator rule modules under `crates/core/src/rules/`.

### TDZ Check
Temporal Dead Zone checks performed during output validation to ensure hoisted declarations and `let`/`const` initializations do not violate JavaScript runtime scoping rules [crates/architecture.md:52].
- **Code Pointer**: Implemented in `crates/core/src/driver/diagnostics.rs`.

### Alpha-Normalization
The process of standardizing or renaming binding identifiers to eliminate shadowing and resolve name collisions during AST transformation and scope restructuring [docs/rule-dependency-inventory.md:41-43].
- **Code Pointer**: Implemented in `crates/core/src/rules/rename_utils.rs`.

### Pattern Recovery
The high-confidence matching and rewriting of known compiler, bundler, or minifier output structures back into high-level source intent [docs/rewrite-assumptions.md:23-37, README.md:93-96].
- **Code Pointer**: Implemented across rule modules in `crates/core/src/rules/`.

---

## Frameworks and Verification

### VueSfc / VueHelper
Components and helpers for recovering Vue 3 Single File Components (`.vue` files) and template render functions (`_createElementBlock`, `_openBlock`, etc.) from compiled JavaScript output [crates/core/src/vue_recovery.rs:21, crates/core/src/vue_template.rs].
- **Code Pointer**: Implemented in `crates/core/src/vue_recovery.rs` and `crates/core/src/vue_template.rs`.

### Test262 Round Trip
A correctness harness and verification suite that runs tens of thousands of Test262 test cases through compilation, minification, and Wakaru decompilation to guarantee semantic preservation [README.md:91-95].
- **Code Pointer**: Documented in `docs/test262-roundtrip.md` and tested via workspace test suites.

```mermaid
graph TD
    Test262["Test262_Suite"] --> Compile["Compile_And_Minify"]
    Compile --> Wakaru["Wakaru_Decompile"]
    Wakaru --> SemanticCheck["Semantic_Round_Trip_Validation"]

    subcode ["Code Entities"]
    Wakaru --> apply_rules["apply_rules()"]
    SemanticCheck --> validate_output_modules["validate_output_modules()"]
    end
```
*Sources: [README.md:91-95](), [docs-site/content/docs/project/correctness.mdx]()*