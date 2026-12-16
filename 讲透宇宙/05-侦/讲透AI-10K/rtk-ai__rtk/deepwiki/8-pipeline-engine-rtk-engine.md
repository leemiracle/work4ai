<!-- source: DeepWiki mcp.deepwiki.com · repo rtk-ai/rtk · page 8 Pipeline Engine (rtk-engine) · fetched 2026-11-19 -->

# Pipeline Engine (rtk-engine)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/guide/pipelines/errors.md](docs/guide/pipelines/errors.md)
- [docs/guide/pipelines/writing-pipelines.md](docs/guide/pipelines/writing-pipelines.md)
- [docs/guide/resources/editions.md](docs/guide/resources/editions.md)
- [engine/src/pipeline/eval.rs](engine/src/pipeline/eval.rs)
- [engine/src/pipeline/validate.rs](engine/src/pipeline/validate.rs)
- [release-please-config.json](release-please-config.json)
- [src/cmds/dotnet/binlog.rs](src/cmds/dotnet/binlog.rs)
- [src/cmds/dotnet/dotnet_trx.rs](src/cmds/dotnet/dotnet_trx.rs)
- [src/core/pipeline_cmd.rs](src/core/pipeline_cmd.rs)
- [src/core/pipeline_config.rs](src/core/pipeline_config.rs)

</details>



The `rtk-engine` crate (`engine/`) provides the declarative pipeline, rule evaluation, compression methods, and delegation task framework that powers RTK's token reduction capabilities [Cargo.toml:1-4](). Licensed under the Business Source License (BUSL-1.1) with an Additional Use Grant permitting free production use when linked into the main `rtk` binary, the engine operates as a path-agnostic core invoked by the CLI proxy and hook systems [Cargo.toml:1-4](), [src/core/pipeline_config.rs:1-4]().

For detailed documentation on the subsystems outlined below, refer to the following child pages:
- [Pipeline Configuration Format](#8.1) — Document pipeline.toml structure: rules, conditions, directives, commands, shapes and markers (`engine/src/pipeline/`, `src/core/pipeline_config.rs`, `docs/guide/pipelines/`)
- [Compression Methods](#8.2) — Explain `engine/src/methods/`: ansi, cap, dedup, rle, minify_json, toon, md_slim, truncate, grep_group, base64_elide, web_md, lockfile, progress, strip_line_numbers and the method registry/chain/strategy model
- [Pipeline CLI Commands](#8.3) — Document `src/core/pipeline_cmd.rs` and `task_cmd.rs`: `rtk pipeline show`/`validate`/`add`/`promote`/`eval`, shadow installs, secret scanning, and `examples/pipelines/`

---

## 8.1. Pipeline Configuration Format

Pipelines are declared in `pipeline.toml` files located within user configuration directories (`~/.config/rtk/`) or project-local `.rtk/` directories [docs/guide/pipelines/writing-pipelines.md:14-25](). The configuration schema supports sections for `[pipeline]`, rule declarations grouped by site, event, and subject (e.g., `[[hook.after_tool.shell]]`), directives, custom methods, classifiers, and delegation tasks [docs/guide/pipelines/writing-pipelines.md:36-50]().

File loading, trust gating, and fallback mechanisms are managed by `src/core/pipeline_config.rs`, while AST parsing and semantic validation are handled by `engine/src/pipeline/validate.rs` [src/core/pipeline_config.rs:1-13](), [engine/src/pipeline/validate.rs:53-176](). Errors fail closed to prevent invalid state execution, whereas transform rules fail open to ensure agent continuity [docs/guide/pipelines/errors.md:20-25]().

```mermaid
graph TD
    UserConfig["~/.config/rtk/pipeline.toml"] --> LoadPaths["src/core/pipeline_config.rs::load_paths()"]
    ProjectConfig[".rtk/pipeline.toml"] --> LoadPaths
    LoadPaths --> ParseEngine["rtk_engine::pipeline::parse()"]
    ParseEngine --> ValidateEngine["rtk_engine::pipeline::validate::validate()"]
    ValidateEngine --> ResolvedPipeline["rtk_engine::pipeline::resolve::Resolved"]
```
*Sources: [src/core/pipeline_config.rs:131-151](), [engine/src/pipeline/validate.rs:53-65]() *

---

## 8.2. Compression Methods

The engine implements a rich taxonomy of stateless and stateful compression methods inside `engine/src/methods/`. These methods handle ANSI sequence stripping, output capping with tail preservation, duplicate line elimination (dedup), JSON minification, markdown slimming, and language-aware code structure extraction. 

Methods are organized through a method registry and chain execution model that evaluates strategies based on cost classes (`CostClass`) and token budget constraints [engine/src/pipeline/validate.rs:8-10](). Custom filters integrate seamlessly with this pipeline via `src/core/toml_filter.rs` [src/core/pipeline_config.rs:95-96]().

```mermaid
graph TD
    RawOutput["Raw Command Output"] --> MethodRegistry["rtk_engine::registry"]
    MethodRegistry --> AnsiMethod["ansi method"]
    MethodRegistry --> CapMethod["cap method"]
    MethodRegistry --> DedupMethod["dedup method"]
    MethodRegistry --> CustomMethod["toml_filter::command_matches_filter()"]
    AnsiMethod --> CompressedStream["Compressed Output Stream"]
    CapMethod --> CompressedStream
    DedupMethod --> CompressedStream
    CustomMethod --> CompressedStream
```
*Sources: [src/core/pipeline_config.rs:91-97](), [engine/src/pipeline/validate.rs:9-10]() *

---

## 8.3. Pipeline CLI Commands

The CLI surface exposes introspection, verification, and evaluation utilities for pipelines through `src/core/pipeline_cmd.rs` and associated task command modules [src/core/pipeline_cmd.rs:1-2](). Users can inspect active configurations, validate pipeline syntax, perform shadow installs, and run secret scanning across command boundaries [src/core/pipeline_cmd.rs:22-184]().

```mermaid
graph TD
    CLIInvoke["rtk pipeline command"] --> RouteCmd["src/core/pipeline_cmd.rs"]
    RouteCmd --> ShowAction["run_show()"]
    RouteCmd --> ValidateAction["run_validate()"]
    ShowAction --> LoadCLI["pipeline_config::load_for_cli()"]
    ValidateAction --> LoadCLI
    LoadCLI --> EngineValidate["rtk_engine::pipeline::validate"]
```
*Sources: [src/core/pipeline_cmd.rs:13-20](), [src/core/pipeline_cmd.rs:22-184]() *

---

