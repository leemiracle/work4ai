<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page Git Sync Integration · fetched 2026-11-13 -->

# Git Sync Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json](backend/.sqlx/query-adbe6ce27d46ba0d2d3ce87d875f60c179e5bccc54a36c8d5dcf04fd84445309.json)
- [backend/tests/protection_rules.rs](backend/tests/protection_rules.rs)
- [backend/tests/workspace_export.rs](backend/tests/workspace_export.rs)
- [backend/windmill-api-workspaces/src/workspaces.rs](backend/windmill-api-workspaces/src/workspaces.rs)
- [backend/windmill-api-workspaces/src/workspaces_extra.rs](backend/windmill-api-workspaces/src/workspaces_extra.rs)
- [backend/windmill-api/src/embeddings.rs](backend/windmill-api/src/embeddings.rs)
- [backend/windmill-api/src/workspaces.rs](backend/windmill-api/src/workspaces.rs)
- [backend/windmill-api/src/workspaces_export.rs](backend/windmill-api/src/workspaces_export.rs)
- [backend/windmill-common/src/workspaces.rs](backend/windmill-common/src/workspaces.rs)
- [backend/windmill-git-sync/src/git_sync_oss.rs](backend/windmill-git-sync/src/git_sync_oss.rs)
- [backend/windmill-git-sync/src/lib.rs](backend/windmill-git-sync/src/lib.rs)
- [backend/windmill-queue/src/tags.rs](backend/windmill-queue/src/tags.rs)
- [cli/TESTING.md](cli/TESTING.md)
- [cli/src/commands/gitsync-settings/converter.ts](cli/src/commands/gitsync-settings/converter.ts)
- [cli/src/commands/gitsync-settings/types.ts](cli/src/commands/gitsync-settings/types.ts)
- [cli/src/commands/shared_ui.ts](cli/src/commands/shared_ui.ts)
- [cli/src/core/settings.ts](cli/src/core/settings.ts)
- [cli/test/gitsync_converter_unit.test.ts](cli/test/gitsync_converter_unit.test.ts)
- [cli/test/instance_configs_unit.test.ts](cli/test/instance_configs_unit.test.ts)
- [cli/test/mock_services.ts](cli/test/mock_services.ts)
- [cli/test/push_workspace_key_unit.test.ts](cli/test/push_workspace_key_unit.test.ts)
- [cli/test/push_workspace_settings_auto_invite_unit.test.ts](cli/test/push_workspace_settings_auto_invite_unit.test.ts)
- [cli/test/push_workspace_settings_identity_unit.test.ts](cli/test/push_workspace_settings_identity_unit.test.ts)
- [cli/test/raw_app_push_policy_unit.test.ts](cli/test/raw_app_push_policy_unit.test.ts)
- [cli/test/schedule_push_permissioned_as_unit.test.ts](cli/test/schedule_push_permissioned_as_unit.test.ts)
- [cli/test/settings_unit.test.ts](cli/test/settings_unit.test.ts)
- [cli/test/shared_ui_diff_unit.test.ts](cli/test/shared_ui_diff_unit.test.ts)
- [docs/fork-object-storage.md](docs/fork-object-storage.md)
- [frontend/src/lib/components/ChannelSelector.svelte](frontend/src/lib/components/ChannelSelector.svelte)
- [frontend/src/lib/components/ConnectionSection.svelte](frontend/src/lib/components/ConnectionSection.svelte)
- [frontend/src/lib/components/DevWorkspaceSetting.svelte](frontend/src/lib/components/DevWorkspaceSetting.svelte)
- [frontend/src/lib/components/ErrorOrRecoveryHandler.svelte](frontend/src/lib/components/ErrorOrRecoveryHandler.svelte)
- [frontend/src/lib/components/GitDiffPreview.svelte](frontend/src/lib/components/GitDiffPreview.svelte)
- [frontend/src/lib/components/TeamSelector.svelte](frontend/src/lib/components/TeamSelector.svelte)
- [frontend/src/lib/components/git_sync/DetectionFlow.svelte](frontend/src/lib/components/git_sync/DetectionFlow.svelte)
- [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts](frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts)
- [frontend/src/lib/components/git_sync/GitSyncModalManager.svelte](frontend/src/lib/components/git_sync/GitSyncModalManager.svelte)
- [frontend/src/lib/components/git_sync/GitSyncModeDisplay.svelte](frontend/src/lib/components/git_sync/GitSyncModeDisplay.svelte)
- [frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte](frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte)
- [frontend/src/lib/components/git_sync/GitSyncSection.svelte](frontend/src/lib/components/git_sync/GitSyncSection.svelte)
- [frontend/src/lib/components/git_sync/GitSyncSuccessModal.svelte](frontend/src/lib/components/git_sync/GitSyncSuccessModal.svelte)
- [frontend/src/lib/components/git_sync/PullWorkspaceModal.svelte](frontend/src/lib/components/git_sync/PullWorkspaceModal.svelte)
- [frontend/src/lib/components/git_sync/PushWorkspaceModal.svelte](frontend/src/lib/components/git_sync/PushWorkspaceModal.svelte)
- [frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte](frontend/src/lib/components/workspaceSettings/CreateWorkspaceInner.svelte)
- [frontend/src/lib/components/workspaceSettings/FilterList.svelte](frontend/src/lib/components/workspaceSettings/FilterList.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDatatableSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte](frontend/src/lib/components/workspaceSettings/ForkDucklakeSection.svelte)
- [frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte](frontend/src/lib/components/workspaceSettings/ForkStorageSection.svelte)
- [frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte](frontend/src/lib/components/workspaceSettings/GitSyncFilterSettings.svelte)
- [frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte](frontend/src/lib/components/workspaceSettings/RulesetEditor.svelte)
- [frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceRulesets.svelte)
- [frontend/src/lib/hub.ts](frontend/src/lib/hub.ts)
- [frontend/src/lib/hubPaths.json](frontend/src/lib/hubPaths.json)
- [frontend/src/lib/services/JobManager.ts](frontend/src/lib/services/JobManager.ts)
- [frontend/src/lib/workspaceProtectionRules.svelte.ts](frontend/src/lib/workspaceProtectionRules.svelte.ts)
- [frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte](frontend/src/routes/(root)/(logged)/workspace_settings/+page.svelte)

</details>



## Purpose and Scope

This page documents the architecture and implementation of Windmill's Workspace Git Sync subsystem. It covers the backend `windmill-git-sync` crate, `DeployedObject` change tracking, repository configuration models (`WorkspaceGitSyncSettings` and `GitRepositorySettings`), path and type filtering rules, the frontend state management (`GitSyncContext.svelte.ts`) alongside push/pull modal interfaces, and the CLI `gitsync-settings` utility.

---

## 1. Backend Git Sync Engine (`windmill-git-sync`)

The `windmill-git-sync` backend crate manages the synchronization state between a Windmill workspace and external Git repositories. It tracks modifications through the `DeployedObject` enum, which represents version-controlled entities such as scripts, flows, apps, resources, variables, schedules, and triggers [backend/windmill-git-sync/src/lib.rs:39-140]().

The core engine maps each `DeployedObject` variant to a repository path using `get_path()` and repo-relative sync paths via `get_git_sync_path()` [backend/windmill-git-sync/src/lib.rs:142-190](). It also determines whether objects bypass path-based filters via `get_ignore_regex_filter()` [backend/windmill-git-sync/src/lib.rs:192-198]().

```mermaid
graph TD
    A["WorkspaceMutation"] --> B["handle_deployment_metadata"]
    B --> C["DeployedObjectEnum"]
    C --> D["get_path"]
    C --> E["get_git_sync_path"]
    C --> F["get_ignore_regex_filter"]
    D --> G["git_sync_oss or git_sync_ee"]
    E --> G

    classDef default stroke:#000,fill:none;
```
*Figure 1: `DeployedObject` processing pipeline mapping mutations to sync handlers.*

Sources: `[backend/windmill-git-sync/src/lib.rs:39-198]()`

---

## 2. Repository Settings and Filters

Workspace Git synchronization is configured via `WorkspaceGitSyncSettings` and individual repository parameters stored in `GitRepositorySettings` [backend/windmill-common/src/workspaces.rs:163-173]().

### Configuration Schema

* `include_path`: Optional list of string paths to restrict synchronization scope.
* `include_type`: Optional list of `ObjectType` filters.
* `repositories`: Collection of active `GitRepositorySettings` instances tied to the workspace.
* `exclude_path`: Optional list of paths excluded from synchronization.
* `extra_include_path`: Optional auxiliary paths included during pushes and pulls.

```mermaid
graph TD
    WS["WorkspaceGitSyncSettings"] --> IP["include_path"]
    WS --> IT["include_type"]
    WS --> REPO["repositories: Vec<GitRepositorySettings>"]
    WS --> EP["exclude_path"]
    WS --> EIP["extra_include_path"]

    REPO --> GRP["git_repo_resource_path"]
    REPO --> SP["script_path"]
    REPO --> UIB["use_individual_branch"]
    REPO --> AP["auto_pull"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data structure hierarchy for `WorkspaceGitSyncSettings`.*

Sources: `[backend/windmill-common/src/workspaces.rs:163-173]()`, `[backend/windmill-api-workspaces/src/workspaces.rs:45-55]()`

---

## 3. Frontend Management & Modals

The frontend git sync configuration relies on Svelte 5 runes and a context manager defined in `GitSyncContext.svelte.ts` [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:1-75]().

### Context and State Management

`createGitSyncContext` tracks active repositories, validation states, legacy import flags, and modal visibility (`push`, `pull`, `success`) [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:46-75](). It validates repository paths, checks for duplicate configurations, and detects unsaved modifications against initial repository snapshots [frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:107-182]().

```mermaid
graph TD
    CFG["createGitSyncContext"] --> REPOS["repositories: GitSyncRepository[]"]
    CFG --> INIT["initialRepositories: GitSyncRepository[]"]
    CFG --> MODALS["activeModals: ModalState"]
    MODALS --> PUSH["push modal"]
    MODALS --> PULL["pull modal"]
    MODALS --> SUC["success modal"]

    REPOS --> VAL["validateRepository"]
    REPOS --> CHK["checkChanges"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Frontend state architecture in `GitSyncContext.svelte.ts`.*

Sources: `[frontend/src/lib/components/git_sync/GitSyncContext.svelte.ts:1-198]()`, `[frontend/src/lib/components/git_sync/GitSyncRepositoryCard.svelte:28-53]()`

---

## 4. CLI `gitsync-settings` & Metadata Conversion

The Windmill CLI provides commands under `cli/src/commands/gitsync-settings/` to inspect, convert, and push/pull repository and workspace git sync settings without using the browser UI.

### Conversion and Sync Engine

The sync engine handles file layout mapping, diffing algorithms, inline script extraction via `windmill-utils-internal`, and lockfile generation. The `gitsync-settings` modules translate local YAML configurations into the backend payloads expected by `WorkspaceService.editGitSyncConfig` and `WorkspaceService.editGitSyncRepository`.

```mermaid
graph TD
    CLI["CLI gitsync-settings"] --> CONV["converter.ts"]
    CONV --> PAYLOAD["WorkspaceGitSyncSettings"]
    PAYLOAD --> API["WorkspaceService API Routes"]
    API --> DB["PostgreSQL Database"]

    classDef default stroke:#000,fill:none;
```
*Figure 4: CLI settings conversion and API persistence flow.*

Sources: `[backend/windmill-common/src/workspaces.rs:163-173](), [cli/src/commands/gitsync-settings/converter.ts]()`

---

