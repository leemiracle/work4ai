<!-- source: DeepWiki mcp.deepwiki.com · repo rust-lang/rust · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ghcr.yml](.github/workflows/ghcr.yml)
- [.github/workflows/post-merge.yml](.github/workflows/post-merge.yml)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [COPYRIGHT](COPYRIGHT)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [LICENSES/Unicode-3.0.txt](LICENSES/Unicode-3.0.txt)
- [README.md](README.md)
- [REUSE.toml](REUSE.toml)
- [compiler/rustc/Cargo.toml](compiler/rustc/Cargo.toml)
- [compiler/rustc/build.rs](compiler/rustc/build.rs)
- [compiler/rustc/src/main.rs](compiler/rustc/src/main.rs)
- [compiler/rustc_ast/Cargo.toml](compiler/rustc_ast/Cargo.toml)
- [compiler/rustc_ast_lowering/Cargo.toml](compiler/rustc_ast_lowering/Cargo.toml)
- [compiler/rustc_ast_passes/Cargo.toml](compiler/rustc_ast_passes/Cargo.toml)
- [compiler/rustc_ast_pretty/Cargo.toml](compiler/rustc_ast_pretty/Cargo.toml)
- [compiler/rustc_attr_parsing/Cargo.toml](compiler/rustc_attr_parsing/Cargo.toml)
- [compiler/rustc_builtin_macros/Cargo.toml](compiler/rustc_builtin_macros/Cargo.toml)
- [compiler/rustc_codegen_cranelift/example/gen_block_iterate.rs](compiler/rustc_codegen_cranelift/example/gen_block_iterate.rs)
- [compiler/rustc_codegen_cranelift/rustfmt.toml](compiler/rustc_codegen_cranelift/rustfmt.toml)
- [compiler/rustc_codegen_llvm/Cargo.toml](compiler/rustc_codegen_llvm/Cargo.toml)
- [compiler/rustc_codegen_llvm/src/back/owned_mc_subtarget_info.rs](compiler/rustc_codegen_llvm/src/back/owned_mc_subtarget_info.rs)
- [compiler/rustc_codegen_ssa/Cargo.toml](compiler/rustc_codegen_ssa/Cargo.toml)
- [compiler/rustc_data_structures/Cargo.toml](compiler/rustc_data_structures/Cargo.toml)
- [compiler/rustc_data_structures/src/aligned.rs](compiler/rustc_data_structures/src/aligned.rs)
- [compiler/rustc_driver/Cargo.toml](compiler/rustc_driver/Cargo.toml)
- [compiler/rustc_driver/build.rs](compiler/rustc_driver/build.rs)
- [compiler/rustc_driver_impl/Cargo.toml](compiler/rustc_driver_impl/Cargo.toml)
- [compiler/rustc_error_codes/src/error_codes/E0580.md](compiler/rustc_error_codes/src/error_codes/E0580.md)
- [compiler/rustc_errors/Cargo.toml](compiler/rustc_errors/Cargo.toml)
- [compiler/rustc_expand/Cargo.toml](compiler/rustc_expand/Cargo.toml)
- [compiler/rustc_infer/Cargo.toml](compiler/rustc_infer/Cargo.toml)
- [compiler/rustc_interface/Cargo.toml](compiler/rustc_interface/Cargo.toml)
- [compiler/rustc_llvm/Cargo.toml](compiler/rustc_llvm/Cargo.toml)
- [compiler/rustc_llvm/build.rs](compiler/rustc_llvm/build.rs)
- [compiler/rustc_metadata/Cargo.toml](compiler/rustc_metadata/Cargo.toml)
- [compiler/rustc_middle/Cargo.toml](compiler/rustc_middle/Cargo.toml)
- [compiler/rustc_middle/src/ptrauth/discriminator.rs](compiler/rustc_middle/src/ptrauth/discriminator.rs)
- [compiler/rustc_middle/src/ptrauth/llvm_siphash/llvm_siphash_vectors.rs](compiler/rustc_middle/src/ptrauth/llvm_siphash/llvm_siphash_vectors.rs)
- [compiler/rustc_middle/src/ptrauth/llvm_siphash/mod.rs](compiler/rustc_middle/src/ptrauth/llvm_siphash/mod.rs)
- [compiler/rustc_middle/src/ptrauth/llvm_siphash/tests.rs](compiler/rustc_middle/src/ptrauth/llvm_siphash/tests.rs)
- [compiler/rustc_middle/src/ptrauth/mod.rs](compiler/rustc_middle/src/ptrauth/mod.rs)
- [compiler/rustc_next_trait_solver/Cargo.toml](compiler/rustc_next_trait_solver/Cargo.toml)
- [compiler/rustc_parse/Cargo.toml](compiler/rustc_parse/Cargo.toml)
- [compiler/rustc_parse_format/Cargo.toml](compiler/rustc_parse_format/Cargo.toml)
- [compiler/rustc_proc_macro/Cargo.toml](compiler/rustc_proc_macro/Cargo.toml)
- [compiler/rustc_query_impl/Cargo.toml](compiler/rustc_query_impl/Cargo.toml)
- [compiler/rustc_resolve/Cargo.toml](compiler/rustc_resolve/Cargo.toml)
- [compiler/rustc_sanitizers/Cargo.toml](compiler/rustc_sanitizers/Cargo.toml)
- [compiler/rustc_serialize/Cargo.toml](compiler/rustc_serialize/Cargo.toml)
- [compiler/rustc_session/Cargo.toml](compiler/rustc_session/Cargo.toml)
- [compiler/rustc_symbol_mangling/Cargo.toml](compiler/rustc_symbol_mangling/Cargo.toml)
- [compiler/rustc_symbol_mangling/src/lib.rs](compiler/rustc_symbol_mangling/src/lib.rs)
- [compiler/rustc_target/Cargo.toml](compiler/rustc_target/Cargo.toml)
- [compiler/rustc_trait_selection/Cargo.toml](compiler/rustc_trait_selection/Cargo.toml)
- [compiler/rustc_type_ir/Cargo.toml](compiler/rustc_type_ir/Cargo.toml)
- [compiler/rustc_windows_rc/Cargo.toml](compiler/rustc_windows_rc/Cargo.toml)
- [compiler/rustc_windows_rc/rustc.rc.in](compiler/rustc_windows_rc/rustc.rc.in)
- [compiler/rustc_windows_rc/src/lib.rs](compiler/rustc_windows_rc/src/lib.rs)
- [library/Cargo.lock](library/Cargo.lock)
- [library/alloc/Cargo.toml](library/alloc/Cargo.toml)
- [library/core/Cargo.toml](library/core/Cargo.toml)
- [library/core/src/ffi/c_double.md](library/core/src/ffi/c_double.md)
- [library/core/src/ffi/primitives.rs](library/core/src/ffi/primitives.rs)
- [library/proc_macro/Cargo.toml](library/proc_macro/Cargo.toml)
- [library/profiler_builtins/Cargo.toml](library/profiler_builtins/Cargo.toml)
- [library/profiler_builtins/src/lib.rs](library/profiler_builtins/src/lib.rs)
- [library/std/Cargo.toml](library/std/Cargo.toml)
- [library/stdarch/crates/intrinsic-test/README.md](library/stdarch/crates/intrinsic-test/README.md)
- [library/sysroot/Cargo.toml](library/sysroot/Cargo.toml)
- [license-metadata.json](license-metadata.json)
- [rustfmt.toml](rustfmt.toml)
- [src/bootstrap/src/utils/proc_macro_deps.rs](src/bootstrap/src/utils/proc_macro_deps.rs)
- [src/bootstrap/src/utils/tests/git.rs](src/bootstrap/src/utils/tests/git.rs)
- [src/build_helper/Cargo.toml](src/build_helper/Cargo.toml)
- [src/build_helper/src/git.rs](src/build_helper/src/git.rs)
- [src/build_helper/src/stage0_parser.rs](src/build_helper/src/stage0_parser.rs)
- [src/ci/scripts/verify-channel.sh](src/ci/scripts/verify-channel.sh)
- [src/doc/rustc-dev-guide/src/tests/intro.md](src/doc/rustc-dev-guide/src/tests/intro.md)
- [src/doc/rustc/book.toml](src/doc/rustc/book.toml)
- [src/doc/rustc/src/platform-support/openharmony.md](src/doc/rustc/src/platform-support/openharmony.md)
- [src/doc/rustdoc/src/read-documentation/in-doc-settings.md](src/doc/rustdoc/src/read-documentation/in-doc-settings.md)
- [src/doc/style-guide/book.toml](src/doc/style-guide/book.toml)
- [src/doc/unstable-book/book.toml](src/doc/unstable-book/book.toml)
- [src/doc/unstable-book/src/language-features/type-alias-impl-trait.md](src/doc/unstable-book/src/language-features/type-alias-impl-trait.md)
- [src/librustdoc/build.rs](src/librustdoc/build.rs)
- [src/librustdoc/html/static/COPYRIGHT.txt](src/librustdoc/html/static/COPYRIGHT.txt)
- [src/librustdoc/html/static/fonts/Fira-LICENSE.txt](src/librustdoc/html/static/fonts/Fira-LICENSE.txt)
- [src/librustdoc/html/static/fonts/SourceSerif4-Semibold.ttf.woff2](src/librustdoc/html/static/fonts/SourceSerif4-Semibold.ttf.woff2)
- [src/librustdoc/html/static_files.rs](src/librustdoc/html/static_files.rs)
- [src/stage0](src/stage0)
- [src/tools/bump-stage0/Cargo.toml](src/tools/bump-stage0/Cargo.toml)
- [src/tools/bump-stage0/src/main.rs](src/tools/bump-stage0/src/main.rs)
- [src/tools/clippy/Cargo.toml](src/tools/clippy/Cargo.toml)
- [src/tools/clippy/clippy_dev/Cargo.toml](src/tools/clippy/clippy_dev/Cargo.toml)
- [src/tools/clippy/src/driver.rs](src/tools/clippy/src/driver.rs)
- [src/tools/compiletest/Cargo.toml](src/tools/compiletest/Cargo.toml)
- [src/tools/error_index_generator/Cargo.toml](src/tools/error_index_generator/Cargo.toml)
- [src/tools/features-status-dump/Cargo.toml](src/tools/features-status-dump/Cargo.toml)
- [src/tools/features-status-dump/src/main.rs](src/tools/features-status-dump/src/main.rs)
- [src/tools/lint-docs/Cargo.toml](src/tools/lint-docs/Cargo.toml)
- [src/tools/publish_toolstate.py](src/tools/publish_toolstate.py)
- [src/tools/run-make-support/Cargo.toml](src/tools/run-make-support/Cargo.toml)
- [src/tools/rust-installer/README.md](src/tools/rust-installer/README.md)
- [src/tools/rustbook/.gitignore](src/tools/rustbook/.gitignore)
- [src/tools/rustbook/Cargo.lock](src/tools/rustbook/Cargo.lock)
- [src/tools/rustbook/Cargo.toml](src/tools/rustbook/Cargo.toml)
- [src/tools/rustbook/src/main.rs](src/tools/rustbook/src/main.rs)
- [src/tools/rustdoc/main.rs](src/tools/rustdoc/main.rs)
- [src/tools/test-float-parse/Cargo.toml](src/tools/test-float-parse/Cargo.toml)
- [src/tools/test-float-parse/README.md](src/tools/test-float-parse/README.md)
- [src/tools/test-float-parse/src/gen_/fuzz.rs](src/tools/test-float-parse/src/gen_/fuzz.rs)
- [src/tools/test-float-parse/src/gen_/many_digits.rs](src/tools/test-float-parse/src/gen_/many_digits.rs)
- [src/tools/test-float-parse/src/lib.rs](src/tools/test-float-parse/src/lib.rs)
- [src/tools/test-float-parse/src/ui.rs](src/tools/test-float-parse/src/ui.rs)
- [src/tools/tidy/Cargo.toml](src/tools/tidy/Cargo.toml)
- [src/tools/tidy/Readme.md](src/tools/tidy/Readme.md)
- [src/tools/tidy/config/requirements.in](src/tools/tidy/config/requirements.in)
- [src/tools/tidy/config/requirements.txt](src/tools/tidy/config/requirements.txt)
- [src/tools/tidy/config/ruff.toml](src/tools/tidy/config/ruff.toml)
- [src/tools/tidy/src/alphabetical.rs](src/tools/tidy/src/alphabetical.rs)
- [src/tools/tidy/src/alphabetical/tests.rs](src/tools/tidy/src/alphabetical/tests.rs)
- [src/tools/tidy/src/arg_parser.rs](src/tools/tidy/src/arg_parser.rs)
- [src/tools/tidy/src/arg_parser/tests.rs](src/tools/tidy/src/arg_parser/tests.rs)
- [src/tools/tidy/src/bins.rs](src/tools/tidy/src/bins.rs)
- [src/tools/tidy/src/codegen.rs](src/tools/tidy/src/codegen.rs)
- [src/tools/tidy/src/deps.rs](src/tools/tidy/src/deps.rs)
- [src/tools/tidy/src/diagnostics.rs](src/tools/tidy/src/diagnostics.rs)
- [src/tools/tidy/src/extdeps.rs](src/tools/tidy/src/extdeps.rs)
- [src/tools/tidy/src/extra_checks/mod.rs](src/tools/tidy/src/extra_checks/mod.rs)
- [src/tools/tidy/src/extra_checks/rustdoc_js.rs](src/tools/tidy/src/extra_checks/rustdoc_js.rs)
- [src/tools/tidy/src/extra_checks/tests.rs](src/tools/tidy/src/extra_checks/tests.rs)
- [src/tools/tidy/src/filenames.rs](src/tools/tidy/src/filenames.rs)
- [src/tools/tidy/src/issues.txt](src/tools/tidy/src/issues.txt)
- [src/tools/tidy/src/lib.rs](src/tools/tidy/src/lib.rs)
- [src/tools/tidy/src/main.rs](src/tools/tidy/src/main.rs)
- [src/tools/tidy/src/pal.rs](src/tools/tidy/src/pal.rs)
- [src/tools/tidy/src/rustdoc_json.rs](src/tools/tidy/src/rustdoc_json.rs)
- [src/tools/tidy/src/style.rs](src/tools/tidy/src/style.rs)
- [src/tools/tidy/src/style/directive.rs](src/tools/tidy/src/style/directive.rs)
- [src/tools/tidy/src/style/tests.rs](src/tools/tidy/src/style/tests.rs)
- [src/tools/tidy/src/tests_placement.rs](src/tools/tidy/src/tests_placement.rs)
- [src/tools/tidy/src/triagebot.rs](src/tools/tidy/src/triagebot.rs)
- [src/tools/tidy/src/ui_tests.rs](src/tools/tidy/src/ui_tests.rs)
- [src/tools/tidy/src/walk.rs](src/tools/tidy/src/walk.rs)
- [tests/codegen-llvm/ergonomic-clones/closure.rs](tests/codegen-llvm/ergonomic-clones/closure.rs)
- [tests/codegen-llvm/private-const-fn-only-used-in-const-eval.rs](tests/codegen-llvm/private-const-fn-only-used-in-const-eval.rs)
- [tests/run-make/compiler-lookup-paths/rmake.rs](tests/run-make/compiler-lookup-paths/rmake.rs)
- [tests/run-make/dump-mono-stats/rmake.rs](tests/run-make/dump-mono-stats/rmake.rs)
- [tests/run-make/invalid-library/rmake.rs](tests/run-make/invalid-library/rmake.rs)
- [tests/run-make/prune-link-args/rmake.rs](tests/run-make/prune-link-args/rmake.rs)
- [tests/ui/README.md](tests/ui/README.md)
- [tests/ui/codegen/custom-target-invalid-llvm-target.json](tests/ui/codegen/custom-target-invalid-llvm-target.json)
- [tests/ui/codegen/custom-target-invalid-llvm-target.rs](tests/ui/codegen/custom-target-invalid-llvm-target.rs)
- [tests/ui/codegen/custom-target-invalid-llvm-target.stderr](tests/ui/codegen/custom-target-invalid-llvm-target.stderr)
- [tests/ui/generic-const-items/def-site-eval.fail.stderr](tests/ui/generic-const-items/def-site-eval.fail.stderr)
- [tests/ui/generic-const-items/def-site-eval.rs](tests/ui/generic-const-items/def-site-eval.rs)
- [tests/ui/generic-const-items/def-site-mono.rs](tests/ui/generic-const-items/def-site-mono.rs)
- [tests/ui/generic-const-items/trivially-unsatisfied-bounds.mentioned.stderr](tests/ui/generic-const-items/trivially-unsatisfied-bounds.mentioned.stderr)
- [tests/ui/generic-const-items/trivially-unsatisfied-bounds.rs](tests/ui/generic-const-items/trivially-unsatisfied-bounds.rs)
- [tests/ui/generic-const-items/trivially-unsatisfied-bounds.unmentioned.stderr](tests/ui/generic-const-items/trivially-unsatisfied-bounds.unmentioned.stderr)
- [tests/ui/higher-ranked/trait-bounds/higher-trait-bounds-ice-60218.rs](tests/ui/higher-ranked/trait-bounds/higher-trait-bounds-ice-60218.rs)
- [tests/ui/higher-ranked/trait-bounds/higher-trait-bounds-ice-60218.stderr](tests/ui/higher-ranked/trait-bounds/higher-trait-bounds-ice-60218.stderr)
- [tests/ui/lint/must_not_suspend/mutex-guard-dropped-before-await.rs](tests/ui/lint/must_not_suspend/mutex-guard-dropped-before-await.rs)
- [tests/ui/parser/auxiliary/tuple-index-suffix-proc-macro-aux.rs](tests/ui/parser/auxiliary/tuple-index-suffix-proc-macro-aux.rs)
- [tests/ui/parser/tuple-index-suffix-proc-macro.rs](tests/ui/parser/tuple-index-suffix-proc-macro.rs)
- [tests/ui/parser/tuple-index-suffix-proc-macro.stderr](tests/ui/parser/tuple-index-suffix-proc-macro.stderr)
- [tests/ui/parser/tuple-index-suffix.rs](tests/ui/parser/tuple-index-suffix.rs)
- [tests/ui/parser/tuple-index-suffix.stderr](tests/ui/parser/tuple-index-suffix.stderr)
- [triagebot.toml](triagebot.toml)

</details>



## Purpose and Scope

The `rust-lang/rust` repository brings together the Rust compiler, standard library, and development tools. Its root Cargo workspace includes the compiler entry crate, build helpers, and tools such as Clippy, Miri, rustdoc, rustfmt, compiletest, and tidy. Some components—including bootstrap, Cranelift, GCC, and Cargo—are excluded from that root workspace or maintained as separately checked workspaces. [Cargo.toml:1-61]()

For a map of directories and repository governance files, see [Repository Layout, Licensing, and Governance Files](#1.1). For contributor build, test, and documentation entry points, see [Getting Started for Contributors (Build/Test/Docs)](#1.2).

Sources: [Cargo.toml:1-61]()

## Repository Organization

The repository’s major areas align with the principal components named in the root workspace: `compiler/` contains the compiler workspace member; `library/` holds the standard library; and `src/` contains build helpers and many tools. Tests are maintained in `tests/`, while the root workspace excludes selected directories and separately managed projects. [Cargo.toml:1-61]()

| Area | High-level role | Repository evidence |
|---|---|---|
| `compiler/` | Compiler crates and selected code-generation backends | `compiler/rustc` is a root workspace member; Cranelift and GCC backends are excluded. [Cargo.toml:3-6]()[Cargo.toml:53-61]() |
| `library/` | Standard-library crates and related components | The `std` manifest depends on `core` and `alloc`. [library/std/Cargo.toml:15-26]() |
| `src/` | Build helpers, bootstrap, and development tools | The workspace includes `src/build_helper` and numerous `src/tools/*` crates; `src/bootstrap` is excluded. [Cargo.toml:3-50]()[Cargo.toml:53-61]() |
| `tests/` | Test suites and test-related workspace support | The root workspace excludes `tests/rustdoc-gui`. [Cargo.toml:53-61]() |
| `LICENSES/` | Repository licensing materials | The supplied excerpts do not show this directory’s contents. |
| `.github/` | Repository automation configuration | The supplied excerpts do not show workflow contents; `triagebot.toml` documents triage automation. [triagebot.toml:1-3]() |

For more on top-level directories, `LICENSES/`, governance, and contribution workflows, see [Repository Layout, Licensing, and Governance Files](#1.1).

Sources: [Cargo.toml:1-61](), [library/std/Cargo.toml:15-26](), [triagebot.toml:1-3]()

## Major Systems

### Bootstrap Build System

The root workspace excludes `src/bootstrap`, while the repository includes a `src/stage0` file. These are signs that building the repository involves infrastructure beyond simply invoking Cargo on the root workspace; this overview does not detail bootstrap stages or commands. [Cargo.toml:53-61]()

For contributor-oriented build and test guidance, see [Getting Started for Contributors (Build/Test/Docs)](#1.2).

Sources: [Cargo.toml:53-61]()

### Compiler Pipeline

The compiler’s workspace presence and backend-related crates are visible in the root manifest. At a high level, the compiler translates Rust programs into compiled outputs; the detailed phase sequence and the crates responsible for each phase belong in [Compilation Pipeline](#2). The root workspace also includes the `compiler/rustc` member and excludes the Cranelift and GCC code-generation backends. [Cargo.toml:3-6]()[Cargo.toml:53-61]()

Sources: [Cargo.toml:3-6](), [Cargo.toml:53-61]()

### Standard Library

The standard library is layered around `core`, `alloc`, and `std`: `alloc` depends on `core`, and `std` depends on both. The `std` manifest also lists panic and unwinding components among its dependencies. [library/alloc/Cargo.toml:17-20]()[library/std/Cargo.toml:15-26]()

For the library architecture and its platform-specific details, see [Standard Library](#4).

Sources: [library/alloc/Cargo.toml:17-20](), [library/std/Cargo.toml:15-26]()

## System Architecture Diagram

**Repository components and selected code entities**

```mermaid
graph TB
    Root["Cargo.toml"]
    Compiler["compiler/rustc"]
    Library["library"]
    Core["library/core"]
    Alloc["library/alloc"]
    Std["library/std"]
    BuildHelper["src/build_helper"]
    ToolX["src/tools/x"]
    Tidy["src/tools/tidy"]
    Miri["src/tools/miri"]
    Clippy["src/tools/clippy"]
    Rustdoc["src/tools/rustdoc"]
    Rustfmt["src/tools/rustfmt"]
    Compiletest["src/tools/compiletest"]

    Root --> Compiler
    Root --> Library
    Library --> Core
    Library --> Alloc
    Library --> Std
    Root --> BuildHelper
    Root --> ToolX
    Root --> Tidy
    Root --> Miri
    Root --> Clippy
    Root --> Rustdoc
    Root --> Rustfmt
    Root --> Compiletest
```

The diagram maps repository-level system names to paths listed as workspace members or library dependencies. [Cargo.toml:3-50]()[library/alloc/Cargo.toml:17-20]()[library/std/Cargo.toml:15-26]()

Sources: [Cargo.toml:3-50](), [library/alloc/Cargo.toml:17-20](), [library/std/Cargo.toml:15-26]()

## Workspace and Dependency Management

The root `Cargo.toml` declares a resolver-2 workspace with a listed set of members, and explicitly excludes directories including `src/bootstrap`, `compiler/rustc_codegen_cranelift`, and `compiler/rustc_codegen_gcc`. The standard library has its own `library/Cargo.lock`, and tidy’s dependency-check configuration separately identifies workspaces such as the root, `library`, `library/stdarch`, and the compiler backends. [Cargo.toml:1-61]()[library/Cargo.lock:1-3]()[src/tools/tidy/src/deps.rs:127-185]()

The root manifest notes that a local Git dependency should also be added to tidy’s `ALLOWED_SOURCES` in `src/tools/tidy/src/extdeps.rs`. Tidy maintains license allowlists and workspace-specific dependency policies, including separate policies for the root and standard-library workspaces. [Cargo.toml:87-89]()[src/tools/tidy/src/deps.rs:34-103]()[src/tools/tidy/src/deps.rs:129-151]()

For the workspace layout, licensing, and governance files, see [Repository Layout, Licensing, and Governance Files](#1.1).

Sources: [Cargo.toml:1-61](), [Cargo.toml:87-89](), [library/Cargo.lock:1-3](), [src/tools/tidy/src/deps.rs:34-103](), [src/tools/tidy/src/deps.rs:127-185]()

### Licensing

Tidy defines one license allowlist for dependencies used broadly, including runtime dependencies, and another for dependencies allowed for compiler and tool use but not runtime use. Its configuration also associates exceptions and dependency policies with particular workspaces. [src/tools/tidy/src/deps.rs:34-103]()[src/tools/tidy/src/deps.rs:129-185]()

The supplied excerpts do not show the contents of `LICENSES/` or the full license-check implementation. For repository-level licensing and governance details, see [Repository Layout, Licensing, and Governance Files](#1.1).

Sources: [src/tools/tidy/src/deps.rs:34-103](), [src/tools/tidy/src/deps.rs:129-185]()

### Git Submodules

Tidy’s workspace configuration explicitly lists `src/tools/cargo` as a workspace with that path in its `submodules` field. The supplied excerpts do not establish the complete list of Git submodules or their contents. [src/tools/tidy/src/deps.rs:181-185]()

For the repository’s submodule and layout details, see [Repository Layout, Licensing, and Governance Files](#1.1).

Sources: [src/tools/tidy/src/deps.rs:181-185]()

## CI/CD Infrastructure

`triagebot.toml` configures repository issue and pull-request automation, including label handling, review-related labels, backport nomination, and notification groups. The root workspace includes `tidy` and `compiletest`; tidy contains checks for dependency licenses and repository style. Details of CI workflows and test execution are outside this overview. [triagebot.toml:1-3]()[triagebot.toml:9-73]()[Cargo.toml:14-45]()[src/tools/tidy/src/deps.rs:1-13]()[src/tools/tidy/src/style.rs:1-17]()

**Automation and validation: code-entity map**

```mermaid
graph LR
    TriageConfig["triagebot.toml"]
    Relabel["relabel"]
    ReviewSubmitted["review-submitted"]
    Backport["backport.t-compiler-beta-backport"]
    TidyManifest["Cargo.toml"]
    TidyDeps["src/tools/tidy/src/deps.rs"]
    TidyStyle["src/tools/tidy/src/style.rs"]
    CompiletestManifest["src/tools/compiletest"]
    Checks["Repository checks"]

    TriageConfig --> Relabel
    TriageConfig --> ReviewSubmitted
    TriageConfig --> Backport
    TidyManifest --> TidyDeps
    TidyManifest --> TidyStyle
    TidyManifest --> CompiletestManifest
    TidyDeps --> Checks
    TidyStyle --> Checks
```

This diagram connects repository automation and quality-check names to configuration sections and tool paths. [triagebot.toml:9-73]()[Cargo.toml:14-45]()[src/tools/tidy/src/deps.rs:1-13]()[src/tools/tidy/src/style.rs:1-17]()

Sources: [triagebot.toml:9-73](), [Cargo.toml:14-45](), [src/tools/tidy/src/deps.rs:1-13](), [src/tools/tidy/src/style.rs:1-17]()

## Navigation Guide

The wiki’s child pages provide deeper descriptions of repository organization and contributor setup:

- [Repository Layout, Licensing, and Governance Files](#1.1) — directory layout, licensing, and governance.
- [Getting Started for Contributors (Build/Test/Docs)](#1.2) — contributor build, test, and documentation entry points.

Other major topics in the wider wiki include the compilation pipeline, compiler infrastructure, standard library, development infrastructure, integrated developer tools, and glossary. [Cargo.toml:3-50]()[library/std/Cargo.toml:15-26]()

Sources: [Cargo.toml:3-50](), [library/std/Cargo.toml:15-26]()

---

