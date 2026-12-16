<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page Sync, Push/Pull and Metadata Generation · fetched 2026-11-13 -->

# Sync, Push/Pull and Metadata Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-079e1dab42a783a1e5e4cba5faa854b4b727b1fab89e42f2efaf97c63dad6384.json](backend/.sqlx/query-079e1dab42a783a1e5e4cba5faa854b4b727b1fab89e42f2efaf97c63dad6384.json)
- [backend/parsers/windmill-parser-wasm/src/lib.rs](backend/parsers/windmill-parser-wasm/src/lib.rs)
- [cli/build.sh](cli/build.sh)
- [cli/gen_wm_client.sh](cli/gen_wm_client.sh)
- [cli/src/commands/app/app.ts](cli/src/commands/app/app.ts)
- [cli/src/commands/app/app_metadata.ts](cli/src/commands/app/app_metadata.ts)
- [cli/src/commands/app/dev.ts](cli/src/commands/app/dev.ts)
- [cli/src/commands/app/lint.ts](cli/src/commands/app/lint.ts)
- [cli/src/commands/app/raw_apps.ts](cli/src/commands/app/raw_apps.ts)
- [cli/src/commands/audit/audit.ts](cli/src/commands/audit/audit.ts)
- [cli/src/commands/dev/dev.ts](cli/src/commands/dev/dev.ts)
- [cli/src/commands/docs/docs.ts](cli/src/commands/docs/docs.ts)
- [cli/src/commands/flow/flow.ts](cli/src/commands/flow/flow.ts)
- [cli/src/commands/flow/flow_metadata.ts](cli/src/commands/flow/flow_metadata.ts)
- [cli/src/commands/generate-metadata/generate-metadata.ts](cli/src/commands/generate-metadata/generate-metadata.ts)
- [cli/src/commands/job/job.ts](cli/src/commands/job/job.ts)
- [cli/src/commands/schedule/schedule.ts](cli/src/commands/schedule/schedule.ts)
- [cli/src/commands/script/script.ts](cli/src/commands/script/script.ts)
- [cli/src/commands/sync/sync.ts](cli/src/commands/sync/sync.ts)
- [cli/src/commands/trigger/trigger.ts](cli/src/commands/trigger/trigger.ts)
- [cli/src/commands/workspace/fork.ts](cli/src/commands/workspace/fork.ts)
- [cli/src/commands/workspace/workspace.ts](cli/src/commands/workspace/workspace.ts)
- [cli/src/core/conf.ts](cli/src/core/conf.ts)
- [cli/src/core/context.ts](cli/src/core/context.ts)
- [cli/src/core/specific_items.ts](cli/src/core/specific_items.ts)
- [cli/src/types.ts](cli/src/types.ts)
- [cli/src/utils/git.ts](cli/src/utils/git.ts)
- [cli/src/utils/metadata.ts](cli/src/utils/metadata.ts)
- [cli/src/utils/resource_folders.ts](cli/src/utils/resource_folders.ts)
- [cli/src/utils/utils.ts](cli/src/utils/utils.ts)
- [cli/src/utils/yaml.ts](cli/src/utils/yaml.ts)
- [cli/test.nu](cli/test.nu)
- [cli/test/app_dev_path_schema_fetch.test.ts](cli/test/app_dev_path_schema_fetch.test.ts)
- [cli/test/app_dev_wmill_dts_unit.test.ts](cli/test/app_dev_wmill_dts_unit.test.ts)
- [cli/test/case_insensitive_collisions_unit.test.ts](cli/test/case_insensitive_collisions_unit.test.ts)
- [cli/test/dev_server.test.ts](cli/test/dev_server.test.ts)
- [cli/test/git_unit.test.ts](cli/test/git_unit.test.ts)
- [cli/test/gitsync_promotion.test.ts](cli/test/gitsync_promotion.test.ts)
- [cli/test/headers_env_var.test.ts](cli/test/headers_env_var.test.ts)
- [cli/test/inline_scripts_failure_preprocessor_unit.test.ts](cli/test/inline_scripts_failure_preprocessor_unit.test.ts)
- [cli/test/job_commands.test.ts](cli/test/job_commands.test.ts)
- [cli/test/mixed_case_paths.test.ts](cli/test/mixed_case_paths.test.ts)
- [cli/test/new_commands_helpers.ts](cli/test/new_commands_helpers.ts)
- [cli/test/preview.test.ts](cli/test/preview.test.ts)
- [cli/test/preview_path_unit.test.ts](cli/test/preview_path_unit.test.ts)
- [cli/test/push_diff_convergence_unit.test.ts](cli/test/push_diff_convergence_unit.test.ts)
- [cli/test/raw_app_sync.test.ts](cli/test/raw_app_sync.test.ts)
- [cli/test/sync_pull_push.test.ts](cli/test/sync_pull_push.test.ts)
- [cli/test/test_fixtures.ts](cli/test/test_fixtures.ts)
- [cli/test/unified_generate_metadata.test.ts](cli/test/unified_generate_metadata.test.ts)
- [cli/test/workspace_deps_filter.test.ts](cli/test/workspace_deps_filter.test.ts)
- [cli/test/yaml_inline_tag.test.ts](cli/test/yaml_inline_tag.test.ts)
- [cli/windmill-utils-internal/README.md](cli/windmill-utils-internal/README.md)
- [cli/windmill-utils-internal/package-lock.json](cli/windmill-utils-internal/package-lock.json)
- [cli/windmill-utils-internal/package.json](cli/windmill-utils-internal/package.json)
- [cli/windmill-utils-internal/remove-ts-ext.sh](cli/windmill-utils-internal/remove-ts-ext.sh)
- [cli/windmill-utils-internal/src/config/index.ts](cli/windmill-utils-internal/src/config/index.ts)
- [cli/windmill-utils-internal/src/index.ts](cli/windmill-utils-internal/src/index.ts)
- [cli/windmill-utils-internal/src/inline-scripts/extractor.ts](cli/windmill-utils-internal/src/inline-scripts/extractor.ts)
- [cli/windmill-utils-internal/src/inline-scripts/index.ts](cli/windmill-utils-internal/src/inline-scripts/index.ts)
- [cli/windmill-utils-internal/src/inline-scripts/replacer.ts](cli/windmill-utils-internal/src/inline-scripts/replacer.ts)
- [cli/windmill-utils-internal/src/parse/index.ts](cli/windmill-utils-internal/src/parse/index.ts)
- [cli/windmill-utils-internal/src/parse/parse-schema.ts](cli/windmill-utils-internal/src/parse/parse-schema.ts)
- [cli/windmill-utils-internal/src/path-utils/index.ts](cli/windmill-utils-internal/src/path-utils/index.ts)
- [cli/windmill-utils-internal/src/path-utils/path-assigner.ts](cli/windmill-utils-internal/src/path-utils/path-assigner.ts)
- [frontend/src/lib/infer.ts](frontend/src/lib/infer.ts)

</details>



### Purpose and Scope
This document details the architecture and implementation of Windmill's local synchronization subsystem (`wmill sync`, `push`, and `pull`), local filesystem layouts, diffing and conflict resolution strategies, inline script extraction via `windmill-utils-internal`, metadata and lockfile generation, and configuration/git-sync settings mapping.

Sources: `[cli/src/commands/sync/sync.ts:1-50]()`, `[cli/src/utils/metadata.ts:1-65]()`

---

## 1. Local File Layout & Path Conventions

The Windmill CLI organizes workspace state on the local filesystem into a human-readable directory hierarchy. Resources map to specific file extensions and folder naming conventions [v]:

* **Scripts**: Composed of a code file (e.g., `.py`, `.ts`, `.go`, `.sql`) paired with a metadata manifest (`.script.yaml`) [v].
* **Flows**: Placed inside folders ending with `.flow` (or non-dotted directory variants), containing a `flow.yaml` file alongside inline script files referenced via `!inline` [cli/test/sync_pull_push.test.ts:112-145]().
* **Apps & Raw Apps**: Stored in directories with `.app` or `.raw_app` suffixes, enclosing `app.yaml` or raw runnables within an internal `backend/` folder [cli/test/sync_pull_push.test.ts:151-207]().
* **Resources & Variables**: Serialized as `.resource.yaml`, `.variable.yaml`, and `.schedule.yaml` files [cli/src/types.ts:10-28]().

The path resolution and transformation between remote workspace paths and local directory structures are handled by path utility modules [cli/windmill-utils-internal/src/path-utils/path-assigner.ts:1-45]().

Sources: `[cli/test/sync_pull_push.test.ts:112-207]()`, `[cli/windmill-utils-internal/src/path-utils/path-assigner.ts:1-45]()`

---

## 2. The Sync Engine (`wmill sync`, `push`, `pull`)

The sync engine orchestrates bidirectional state reconciliation between the local filesystem and the Windmill API server. 

### Core Orchestration
The main entry point for synchronization is implemented in `[cli/src/commands/sync/sync.ts]()`. The engine traverses local codebases using `FSFSElement` and `readDirRecursiveWithIgnore` to construct an in-memory representation of local resources [cli/src/commands/script/script.ts:50-70](). 

```mermaid
graph TD
    subgraph "Execution Space"
    A["wmill sync"] --> B["resolveWorkspace"]
    B --> C["FSFSElement traverse"]
    C --> D["generateFlowLockInternal"]
    C --> E["generateAppLocksInternal"]
    D --> F["pushObj"]
    E --> F["pushObj"]
    F --> G["wmill API Server"]
    end
```
*Figure 1: Sync engine execution pipeline bridging CLI commands to remote API operations.*

Sources: `[cli/src/commands/sync/sync.ts:1-50]`, `[cli/src/commands/script/script.ts:50-70]()`

---

## 3. Diffing, Conflict Resolution and Safety

Before pushing or pulling changes, the engine compares local states against remote entities or local lockfiles to prevent unintended overwrites.

### Diffing and Superset Verification
* **`showDiff`**: Computes line-by-line diffs using `diff` primitives, outputting insertions (green) and deletions (red) to the console [cli/src/types.ts:108-135]().
* **`showConflict`**: Triggered when concurrent modifications or version mismatches occur, printing conflicting local and remote states [cli/src/types.ts:137-152]().
* **`isSuperset`**: Validates whether local object properties form a valid superset of remote properties during policy checks [cli/src/types.ts:85-106]().

Sources: `[cli/src/types.ts:85-152]()`

---

## 4. Inline Script Extraction (`windmill-utils-internal`)

Flows and apps frequently embed inline scripts (e.g., within module definitions). The CLI relies on packages under `windmill-utils-internal` to extract, isolate, and replace these scripts during packaging and lock generation.

```mermaid
graph TD
    subgraph "Extraction Space"
    H["FlowValue modules"] --> I["extractInlineScriptsForFlows"]
    I --> J["InlineScriptInfo array"]
    J --> K["filterWorkspaceDependenciesForScripts"]
    K --> L["DoubleLinkedDependencyTree"]
    L --> M["generateFlowLockInternal"]
    end
```
*Figure 2: Inline script processing and dependency resolution pipeline.*

### Key Extraction Functions
* **`extractInlineScripts`**: Scans flow or app structures to isolate embedded scripts [cli/src/commands/sync/sync.ts:150-152]().
* **`replaceInlineScripts`**: Replaces inline code blocks with `!inline` pointers pointing to discrete files during pull operations [cli/src/commands/flow/flow.ts:184-188]().
* **`newPathAssigner`**: Determines correct relative disk paths for extracted inline scripts based on language and entry point rules [cli/src/commands/flow/flow_metadata.ts:23-23]().

Sources: `[cli/src/commands/sync/sync.ts:150-152]()`, `[cli/src/commands/flow/flow.ts:184-188]()`, `[cli/src/commands/flow/flow_metadata.ts:23-23]()`

---

## 5. Metadata and Lockfile Generation (`metadata.ts`)

Metadata manifests and lockfiles (`.lock`) ensure reproducibility and track file hashes to skip redundant deployments.

### Hashing and Staleness Validation
* **`generateScriptHash`**: Computes cryptographic hashes over script content and its metadata [cli/src/commands/script/script.ts:36-37]().
* **`checkifMetadataUptodate`**: Compares current file hashes against stored lockfile entries to determine if re-generation or re-deployment is required [cli/src/utils/metadata.ts:103-105]().
* **`loadParser`**: Dynamically loads WASM parsers (`windmill_parser_wasm_bg.wasm`) bound via `createRequire` for syntax validation and schema inference [cli/src/utils/metadata.ts:51-65]().

Sources: `[cli/src/utils/metadata.ts:51-120]`, `[cli/src/commands/script/script.ts:35-41]()`

---

## 6. Configuration and Git-Sync Settings Conversion

Workspace synchronization behaviors, environment overrides, and git-sync settings are configured via `wmill.yaml` and parsed into strongly-typed interfaces.

### Configuration Structures
* **`SyncOptions`**: Defines granular flags controlling synchronization scope (e.g., `skipVariables`, `skipResources`, `dryRun`, `stateful`) [cli/src/core/conf.ts:68-118]().
* **`WorkspacesConfig`**: Maps logical workspace names to `WorkspaceEntryConfig` instances containing target URLs, workspace IDs, and branch mappings [cli/src/core/conf.ts:40-44]().
* **`parseSyncBehavior`**: Parses versioned sync protocol identifiers (e.g., `v1`) from configuration files [cli/src/core/conf.ts:61-66]().

Sources: `[cli/src/core/conf.ts:40-118]()`

---

