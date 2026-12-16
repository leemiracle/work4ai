<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Git Operations, Status & Pull Requests · fetched 2026-11-19 -->

# Git Operations, Status & Pull Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/lib/trpc/routers/changes/git-operations.test.ts](apps/desktop/src/lib/trpc/routers/changes/git-operations.test.ts)
- [apps/desktop/src/lib/trpc/routers/changes/git-operations.ts](apps/desktop/src/lib/trpc/routers/changes/git-operations.ts)
- [apps/desktop/src/lib/trpc/routers/changes/git-utils.ts](apps/desktop/src/lib/trpc/routers/changes/git-utils.ts)
- [apps/desktop/src/lib/trpc/routers/changes/utils/existing-pr-push-target.ts](apps/desktop/src/lib/trpc/routers/changes/utils/existing-pr-push-target.ts)
- [apps/desktop/src/lib/trpc/routers/changes/utils/git-push.ts](apps/desktop/src/lib/trpc/routers/changes/utils/git-push.ts)
- [apps/desktop/src/lib/trpc/routers/changes/utils/merge-pull-request.ts](apps/desktop/src/lib/trpc/routers/changes/utils/merge-pull-request.ts)
- [apps/desktop/src/lib/trpc/routers/changes/utils/pull-request-discovery.ts](apps/desktop/src/lib/trpc/routers/changes/utils/pull-request-discovery.ts)
- [apps/desktop/src/lib/trpc/routers/changes/utils/worktree-status-caches.ts](apps/desktop/src/lib/trpc/routers/changes/utils/worktree-status-caches.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/cache.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/cache.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/cache.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/cache.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/comments.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/comments.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/github.test.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/github.test.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/github.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/github.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/index.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/index.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/repo-context.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/repo-context.ts)
- [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/types.ts](apps/desktop/src/lib/trpc/routers/workspaces/utils/github/types.ts)
- [apps/desktop/src/renderer/hooks/host-service/useDiffStats/useDiffStats.ts](apps/desktop/src/renderer/hooks/host-service/useDiffStats/useDiffStats.ts)
- [apps/desktop/src/renderer/hooks/host-service/useGitStatus/useGitStatus.ts](apps/desktop/src/renderer/hooks/host-service/useGitStatus/useGitStatus.ts)
- [apps/desktop/src/renderer/lib/host-service-auth.ts](apps/desktop/src/renderer/lib/host-service-auth.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/AddRepositoryModals/components/NewProjectModal/NewProjectModal.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/AddRepositoryModals/components/NewProjectModal/NewProjectModal.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useChangeset/useChangeset.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/hooks/useChangeset/useChangeset.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/providers/WorkspaceGitStatusProvider/WorkspaceGitStatusProvider.tsx](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/providers/WorkspaceGitStatusProvider/WorkspaceGitStatusProvider.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/providers/WorkspaceGitStatusProvider/index.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/v2-workspace/$workspaceId/providers/WorkspaceGitStatusProvider/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/settings/projects/$projectId/page.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/projects/$projectId/page.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/v2-project/$projectId/components/V2ProjectSettings/V2ProjectSettings.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/v2-project/$projectId/components/V2ProjectSettings/V2ProjectSettings.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/utils/projectCreateError/index.ts](apps/desktop/src/renderer/routes/_authenticated/utils/projectCreateError/index.ts)
- [apps/desktop/src/renderer/routes/_authenticated/utils/projectCreateError/projectCreateError.ts](apps/desktop/src/renderer/routes/_authenticated/utils/projectCreateError/projectCreateError.ts)
- [apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/ChangesView/components/ReviewPanel/ReviewPanel.tsx](apps/desktop/src/renderer/screens/main/components/WorkspaceView/RightSidebar/ChangesView/components/ReviewPanel/ReviewPanel.tsx)
- [docs/V2_WORKSPACE_DIFF_VIEWS.md](docs/V2_WORKSPACE_DIFF_VIEWS.md)
- [docs/design/v2-host-project-paths.md](docs/design/v2-host-project-paths.md)
- [packages/cli/src/lib/host-target/resolveHostTarget.test.ts](packages/cli/src/lib/host-target/resolveHostTarget.test.ts)
- [packages/cli/src/lib/host-target/resolveHostTarget.ts](packages/cli/src/lib/host-target/resolveHostTarget.ts)
- [packages/host-service/drizzle/meta/_journal.json](packages/host-service/drizzle/meta/_journal.json)
- [packages/host-service/src/app.ts](packages/host-service/src/app.ts)
- [packages/host-service/src/chat-v3/agentEnv.ts](packages/host-service/src/chat-v3/agentEnv.ts)
- [packages/host-service/src/db/schema.ts](packages/host-service/src/db/schema.ts)
- [packages/host-service/src/events/git-watcher-failure.test.ts](packages/host-service/src/events/git-watcher-failure.test.ts)
- [packages/host-service/src/projects/deleted-project-visibility.test.ts](packages/host-service/src/projects/deleted-project-visibility.test.ts)
- [packages/host-service/src/projects/local-project-store.ts](packages/host-service/src/projects/local-project-store.ts)
- [packages/host-service/src/projects/project-deletion.ts](packages/host-service/src/projects/project-deletion.ts)
- [packages/host-service/src/runtime/filesystem/filesystem.ts](packages/host-service/src/runtime/filesystem/filesystem.ts)
- [packages/host-service/src/runtime/git/index.ts](packages/host-service/src/runtime/git/index.ts)
- [packages/host-service/src/runtime/git/refs.test.ts](packages/host-service/src/runtime/git/refs.test.ts)
- [packages/host-service/src/runtime/git/refs.ts](packages/host-service/src/runtime/git/refs.ts)
- [packages/host-service/src/runtime/project-backfill.ts](packages/host-service/src/runtime/project-backfill.ts)
- [packages/host-service/src/runtime/pull-requests/pull-requests.test.ts](packages/host-service/src/runtime/pull-requests/pull-requests.test.ts)
- [packages/host-service/src/runtime/pull-requests/pull-requests.ts](packages/host-service/src/runtime/pull-requests/pull-requests.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.test.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.test.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/index.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/index.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/types.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/types.ts)
- [packages/host-service/src/tag-folders/tag-folder-store.ts](packages/host-service/src/tag-folders/tag-folder-store.ts)
- [packages/host-service/src/trpc/router/git/discard-changes.test.ts](packages/host-service/src/trpc/router/git/discard-changes.test.ts)
- [packages/host-service/src/trpc/router/git/git.ts](packages/host-service/src/trpc/router/git/git.ts)
- [packages/host-service/src/trpc/router/git/staging-status.test.ts](packages/host-service/src/trpc/router/git/staging-status.test.ts)
- [packages/host-service/src/trpc/router/git/utils/base-ref-freshness.test.ts](packages/host-service/src/trpc/router/git/utils/base-ref-freshness.test.ts)
- [packages/host-service/src/trpc/router/git/utils/base-ref-freshness.ts](packages/host-service/src/trpc/router/git/utils/base-ref-freshness.ts)
- [packages/host-service/src/trpc/router/git/utils/classify-git-error.test.ts](packages/host-service/src/trpc/router/git/utils/classify-git-error.test.ts)
- [packages/host-service/src/trpc/router/git/utils/classify-git-error.ts](packages/host-service/src/trpc/router/git/utils/classify-git-error.ts)
- [packages/host-service/src/trpc/router/git/utils/git-helpers.integration.test.ts](packages/host-service/src/trpc/router/git/utils/git-helpers.integration.test.ts)
- [packages/host-service/src/trpc/router/git/utils/git-helpers.test.ts](packages/host-service/src/trpc/router/git/utils/git-helpers.test.ts)
- [packages/host-service/src/trpc/router/git/utils/git-helpers.ts](packages/host-service/src/trpc/router/git/utils/git-helpers.ts)
- [packages/host-service/src/trpc/router/git/utils/git-status-partial/git-status-partial.integration.test.ts](packages/host-service/src/trpc/router/git/utils/git-status-partial/git-status-partial.integration.test.ts)
- [packages/host-service/src/trpc/router/git/utils/git-status-store/git-status-store.test.ts](packages/host-service/src/trpc/router/git/utils/git-status-store/git-status-store.test.ts)
- [packages/host-service/src/trpc/router/git/utils/git-status-store/git-status-store.ts](packages/host-service/src/trpc/router/git/utils/git-status-store/git-status-store.ts)
- [packages/host-service/src/trpc/router/git/utils/git-status.integration.test.ts](packages/host-service/src/trpc/router/git/utils/git-status.integration.test.ts)
- [packages/host-service/src/trpc/router/git/utils/git-status.ts](packages/host-service/src/trpc/router/git/utils/git-status.ts)
- [packages/host-service/src/trpc/router/git/v2-diff-surfaces.integration.test.ts](packages/host-service/src/trpc/router/git/v2-diff-surfaces.integration.test.ts)
- [packages/host-service/src/trpc/router/project/handlers.ts](packages/host-service/src/trpc/router/project/handlers.ts)
- [packages/host-service/src/trpc/router/project/project-import.test.ts](packages/host-service/src/trpc/router/project/project-import.test.ts)
- [packages/host-service/src/trpc/router/project/project.ts](packages/host-service/src/trpc/router/project/project.ts)
- [packages/host-service/src/trpc/router/project/utils/git-remote.ts](packages/host-service/src/trpc/router/project/utils/git-remote.ts)
- [packages/host-service/src/trpc/router/project/utils/persist-project.ts](packages/host-service/src/trpc/router/project/utils/persist-project.ts)
- [packages/host-service/src/trpc/router/project/utils/resolve-repo.test.ts](packages/host-service/src/trpc/router/project/utils/resolve-repo.test.ts)
- [packages/host-service/src/trpc/router/project/utils/resolve-repo.ts](packages/host-service/src/trpc/router/project/utils/resolve-repo.ts)
- [packages/host-service/src/trpc/router/pull-requests/procedures/get-diff.ts](packages/host-service/src/trpc/router/pull-requests/procedures/get-diff.ts)
- [packages/host-service/src/trpc/router/pull-requests/procedures/get-linked-workspace.ts](packages/host-service/src/trpc/router/pull-requests/procedures/get-linked-workspace.ts)
- [packages/host-service/src/trpc/router/pull-requests/procedures/get-threads.ts](packages/host-service/src/trpc/router/pull-requests/procedures/get-threads.ts)
- [packages/host-service/src/trpc/router/pull-requests/pull-requests.ts](packages/host-service/src/trpc/router/pull-requests/pull-requests.ts)
- [packages/host-service/src/trpc/router/router.ts](packages/host-service/src/trpc/router/router.ts)
- [packages/host-service/src/trpc/router/workspace-creation/utils/resolve-start-point.test.ts](packages/host-service/src/trpc/router/workspace-creation/utils/resolve-start-point.test.ts)
- [packages/host-service/src/trpc/router/workspace-creation/utils/resolve-start-point.ts](packages/host-service/src/trpc/router/workspace-creation/utils/resolve-start-point.ts)
- [packages/host-service/src/trpc/router/workspace-creation/workspace-creation.ts](packages/host-service/src/trpc/router/workspace-creation/workspace-creation.ts)
- [packages/host-service/src/trpc/router/workspace/workspace.ts](packages/host-service/src/trpc/router/workspace/workspace.ts)
- [packages/host-service/src/types.ts](packages/host-service/src/types.ts)
- [packages/host-service/test/pull-requests-scaling.test.ts](packages/host-service/test/pull-requests-scaling.test.ts)
- [packages/host-service/test/pull-requests.test.ts](packages/host-service/test/pull-requests.test.ts)

</details>



## Purpose & Scope
This page details the git integration architecture within the Paradev host service and desktop layers. It covers the reactive git status store, off-loop worker diff computation, environmental and user-space error classification, branch/commit mutations across isolated worktrees, GitHub CLI integration, and the `PullRequestRuntimeManager` background sync and review data pipeline.

---

## 1. Git Status Store & Diff Statistics

The host service manages repository state through asynchronous worker tasks and caching layers designed to prevent blocking the event loop during heavy git operations.

- **`gitStatusStore`**: Acts as an in-memory change tracker that coordinates workspace status invalidations and change events [packages/host-service/src/app.ts:69](), [packages/host-service/src/trpc/router/git/utils/git-status-store/git-status-store.ts]().
- **`gitStatusRefreshLimiter`**: Throttles and prioritizes status refresh requests (foreground vs. background) to avoid saturating host resources [packages/host-service/src/trpc/router/git/git.ts:50]().
- **Host Worker Pool**: Heavy git tasks—such as `gitStatusSnapshotTask`, `gitDiffBulkTask`, and `gitDiffPatchTask`—are offloaded to dedicated workers via `getHostWorkerPool()` [packages/host-service/src/trpc/router/git/git.ts:11-22]().

```mermaid
graph TD
    Client["Renderer / Desktop Client"] -->|calls status procedure| Router["git.ts Router"]
    Router -->|invokes limiter| Limiter["gitStatusRefreshLimiter"]
    Limiter -->|queues task| WorkerPool["getHostWorkerPool()"]
    WorkerPool -->|runs task| SnapshotTask["gitStatusSnapshotTask"]
    SnapshotTask -->|reads git repo| Worktree["Git Worktree Path"]
    Router -->|updates store| StatusStore["gitStatusStore"]
```
*Sources: [packages/host-service/src/app.ts:69](), [packages/host-service/src/trpc/router/git/git.ts:11-51](), [packages/host-service/src/trpc/router/git/git.ts:144-160]()*

---

## 2. Git Error Classification & Recovery

Git failures are categorized into two buckets: *environmental errors* (e.g., missing repositories, deleted worktrees, unreadable indexes) and *expected user failures* (e.g., merge conflicts, push rejections, missing upstream branches).

- **`rethrowEnvironmentalGitError`**: Inspects standard error output streams for specific patterns like `CWD_GONE_PATTERN`, `NOT_GIT_REPO_PATTERN`, and `XCODE_SELECT_NO_TOOLS_PATTERN`, translating them into typed TRPC errors (`NOT_FOUND`, `PRECONDITION_FAILED`) with specific cause codes [packages/host-service/src/trpc/router/git/utils/classify-git-error.ts:7-65]().
- **`classifyExpectedGitFailure`**: Intercepts operational git failures in desktop routers to surface precondition errors like `MERGE_CONFLICT`, `PUSH_REJECTED`, or `UPSTREAM_MISSING` [apps/desktop/src/lib/trpc/routers/changes/git-operations.ts:73-90]().

```mermaid
graph TD
    GitOp["Git Command Execution"] -->|catches error| Catch["Catch Error Block"]
    Catch -->|evaluates stderr| Classifier["rethrowEnvironmentalGitError()"]
    Classifier -->|matches CWD_GONE_PATTERN| ErrMissing["TRPCError NOT_FOUND / WORKTREE_MISSING"]
    Classifier -->|matches XCODE_SELECT_NO_TOOLS_PATTERN| ErrEnv["TRPCError PRECONDITION_FAILED / GIT_ENVIRONMENT"]
    Classifier -->|unmatched| OpClassifier["classifyExpectedGitFailure()"]
    OpClassifier -->|matches isMergeConflictError| ErrConflict["TRPCError PRECONDITION_FAILED / MERGE_CONFLICT"]
```
*Sources: [packages/host-service/src/trpc/router/git/utils/classify-git-error.ts:7-100](), [apps/desktop/src/lib/trpc/routers/changes/git-operations.ts:73-109]()*, [packages/host-service/src/trpc/router/git/utils/classify-git-error.test.ts:23-50]()*

---

## 3. Branch & Commit Operations

Branch and commit workflows combine path security validations with simple-git wrappers executing inside isolated worktrees.

- **Path Validation**: `assertRegisteredWorktree` ensures that mutations target verified worktree boundaries before running shell-path git commands [apps/desktop/src/lib/trpc/routers/changes/git-operations.ts:125]().
- **Commit Mutation**: The `commit` procedure captures exit codes via custom error hooks and delegates to `git.commit()`, clearing status caches on success [apps/desktop/src/lib/trpc/routers/changes/git-operations.ts:116-148]().
- **Push / Pull Operations**: Handlers verify upstream tracking branches using `hasUpstreamBranch` and invoke `pushCurrentBranch` or `pushWithResolvedUpstream` [apps/desktop/src/lib/trpc/routers/changes/git-operations.ts:162-182]().

```mermaid
graph TD
    DesktopReq["Desktop tRPC Request (commit/push)"] -->|validates path| Assert["assertRegisteredWorktree()"]
    Assert -->|runs operation| GitOp["runGitOperation()"]
    GitOp -->|spawns simple-git| SimpleGit["getSimpleGitWithShellPath()"]
    SimpleGit -->|executes git binary| GitBin["Git CLI / Worktree"]
    GitBin -->|clears cache| CacheClear["clearStatusCacheForWorktree()"]
```
*Sources: [apps/desktop/src/lib/trpc/routers/changes/git-operations.ts:116-206]()*

---

## 4. GitHub CLI Integration & Remote Resolution

GitHub integration relies heavily on the `gh` CLI tool and REST/GraphQL octokit clients to query PR status, deploy previews, and inspect reviews.

- **`parseGitHubRemote`**: Extracts owner and repository name from remote URLs [packages/host-service/src/runtime/pull-requests/pull-requests.ts:4]().
- **`GitHubAvailabilityGate`**: Guards against network unreachability and handles degradation when GitHub APIs are down [packages/host-service/src/runtime/pull-requests/utils/github-availability.ts]().
- **Status Fetching**: `fetchGitHubPRStatus` combines git remote inspections, upstream ref resolution, and `gh` CLI querying to assemble a unified `GitHubStatus` object [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/github.ts:103-202]().

```mermaid
graph TD
    PRStatus["fetchGitHubPRStatus()"] -->|gets repo context| RepoCtx["getRepoContext()"]
    RepoCtx -->|parses upstream ref| Upstream["parseUpstreamRef()"]
    Upstream -->|queries PR info| PRQuery["getPRForBranch()"]
    PRQuery -->|queries deployment URL| DeployQuery["fetchPreviewDeploymentUrl()"]
    DeployQuery -->|returns state| GitHubStatusResult["GitHubStatus Snapshot"]
```
*Sources: [apps/desktop/src/lib/trpc/routers/workspaces/utils/github/github.ts:103-206](), [packages/host-service/src/runtime/pull-requests/pull-requests.ts:4-25]*

---

## 5. Pull Request Runtime & Review Data

The `PullRequestRuntimeManager` coordinates background synchronization of pull requests, tracking reviews, check runs, and merge queue states across workspaces.

- **Caching & TTLs**: Repository-level PR queries use `REPO_PULL_REQUEST_CACHE_TTL_MS` (60 seconds) with exponential backoff for failing fetches up to `REPO_PULL_REQUEST_CACHE_MAX_TTL_MS` (30 minutes) [packages/host-service/src/runtime/pull-requests/pull-requests.ts:72-79]().
- **Database Schema**: The `pullRequests` and `workspacePullRequests` tables persist review decisions, check statuses (`checksStatus`, `checksJson`), draft states, and timestamps [packages/host-service/src/db/schema.ts:148-167](), [packages/host-service/src/runtime/pull-requests/pull-requests.ts:98-136]().

```mermaid
graph TD
    Manager["PullRequestRuntimeManager"] -->|runs background sweep| Sweep["Safety Net Interval (5m)"]
    Sweep -->|reads workspace refs| Refs["readWorkspaceRefs()"]
    Refs -->|fetches repo PRs| GHClient["ConditionalGh / GitHub API"]
    GHClient -->|normalizes state| Mapper["coercePullRequestState / mapReviewDecision"]
    Mapper -->|persists to db| DB["HostDb (pullRequests table)"]
```
*Sources: [packages/host-service/src/runtime/pull-requests/pull-requests.ts:63-136](), [packages/host-service/src/db/schema.ts:148-167]()*

---

