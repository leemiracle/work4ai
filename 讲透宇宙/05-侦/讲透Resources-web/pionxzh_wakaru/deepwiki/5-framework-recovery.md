<!-- source: DeepWiki mcp.deepwiki.com · repo pionxzh/wakaru · page 5 Framework Recovery · fetched 2026-11-16 -->

# Framework Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [crates/core/src/vue_recovery/tests/es5_lowered.rs](crates/core/src/vue_recovery/tests/es5_lowered.rs)
- [crates/core/src/vue_template.rs](crates/core/src/vue_template.rs)
- [crates/core/src/vue_template/emitter.rs](crates/core/src/vue_template/emitter.rs)
- [docs/vue-decompile.md](docs/vue-decompile.md)
- [docs/vue-sfc-recovery-status.md](docs/vue-sfc-recovery-status.md)
- [scripts/repro/amd-umd-unpack-matrix/README.md](scripts/repro/amd-umd-unpack-matrix/README.md)
- [scripts/repro/amd-umd-unpack-matrix/matrix.mjs](scripts/repro/amd-umd-unpack-matrix/matrix.mjs)
- [scripts/repro/lib/vue-sfc-compare.mjs](scripts/repro/lib/vue-sfc-compare.mjs)
- [scripts/repro/lib/vue-sfc-compare.test.mjs](scripts/repro/lib/vue-sfc-compare.test.mjs)
- [scripts/repro/vue-docs-examples/README.md](scripts/repro/vue-docs-examples/README.md)
- [scripts/repro/vue-docs-examples/run.mjs](scripts/repro/vue-docs-examples/run.mjs)
- [scripts/repro/vue-docs-examples/run.test.mjs](scripts/repro/vue-docs-examples/run.test.mjs)
- [scripts/repro/vue-render-matrix/README.md](scripts/repro/vue-render-matrix/README.md)
- [scripts/repro/vue-render-matrix/matrix.mjs](scripts/repro/vue-render-matrix/matrix.mjs)

</details>



Wakaru includes specialized decompilation paths for framework-generated code, with primary support for recovering **Vue 3 Single File Components (SFCs)** from compiled JavaScript render functions and runtime helper calls [docs/vue-decompile.md:1-6](). Because Wakaru operates without source maps [docs/vue-decompile.md:3](), framework recovery relies on structural pattern matching against standard Vue compiler outputs (such as `createElementVNode`, `toDisplayString`, and script setup markers) to reconstruct `.vue` template, script, and script-setup blocks [docs/vue-decompile.md:67-94]().

```mermaid
graph TD
    A["Compiled JS Input"] --> B["wakaru-cli / Decompile Driver"]
    B --> C["recover_vue_sfc_from_js()"]
    C --> D["collect_context()"]
    C --> E["recover_render_root()"]
    D & E --> F["VueSfc Struct"]
    F --> G["VueSfc::print()"]
```

Sources: [docs/vue-decompile.md:1-6](), [crates/core/src/vue_recovery.rs:65-120]()

---

## 5.1 Vue SFC Recovery Pipeline

The Vue SFC recovery pipeline transforms standard JavaScript modules containing compiled Vue render code into structured `VueSfc` representations [crates/core/src/vue_template.rs:10-14](). The pipeline operates in distinct phases: collecting top-level binding contexts and helper references [crates/core/src/vue_recovery.rs:65-120](), identifying render sources and script setup blocks [crates/core/src/vue_recovery/context.rs:60-127](), reconstructing AST nodes and attributes (`recover_render_root`) [crates/core/src/vue_recovery/nodes.rs:31-44](), cleaning template expressions [crates/core/src/vue_recovery/expressions.rs:19-68](), and serializing the final artifact via the template emitter [crates/core/src/vue_template/emitter.rs:6-40]().

For deep technical details on the internal algorithms, visitor passes, expression transformations, and SFC emission rules, see the child page [Vue SFC Recovery Pipeline](#5.1).

Sources: [crates/core/src/vue_recovery.rs:65-120](), [crates/core/src/vue_recovery/context.rs:60-127](), [crates/core/src/vue_recovery/nodes.rs:31-44](), [crates/core/src/vue_recovery/expressions.rs:19-68](), [crates/core/src/vue_template.rs:10-14](), [crates/core/src/vue_template/emitter.rs:6-40]()

---

## 5.2 Vue Recovery Status and Corpora

Framework recovery is an experimental, best-effort capability [docs/vue-decompile.md:3-7](). Coverage spans standard Vue 3 compiler profiles, conditional branching (`v-if`), list iteration (`v-for`), component resolution, slot definitions, and directive bindings [docs/vue-decompile.md:67-94](). To validate correctness against evolving toolchains, Wakaru maintains regression matrices, official Vue documentation example harnesses, and public corpus evaluation scripts [docs/vue-decompile.md:106-110]().

For a complete breakdown of current code coverage, known limitations, the Vue render test matrix, and corpus comparison tools, see the child page [Vue Recovery Status and Corpora](#5.2).

Sources: [docs/vue-decompile.md:3-7](), [docs/vue-decompile.md:67-110](), [scripts/repro/vue-render-matrix/matrix.mjs:33-191]()

---

