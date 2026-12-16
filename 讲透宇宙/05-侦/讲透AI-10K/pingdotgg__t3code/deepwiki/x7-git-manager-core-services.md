<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Git Manager & Core Services · fetched 2026-11-19 -->

# Git Manager & Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/mobile/src/features/threads/turnThreadIntoProject.ts](apps/mobile/src/features/threads/turnThreadIntoProject.ts)
- [apps/mobile/src/lib/assetImageSource.test.ts](apps/mobile/src/lib/assetImageSource.test.ts)
- [apps/mobile/src/lib/assetImageSource.ts](apps/mobile/src/lib/assetImageSource.ts)
- [apps/server/src/assets/sourceControlMediaResponse.ts](apps/server/src/assets/sourceControlMediaResponse.ts)
- [apps/server/src/git/GitManager.test.ts](apps/server/src/git/GitManager.test.ts)
- [apps/server/src/git/GitManager.ts](apps/server/src/git/GitManager.ts)
- [apps/server/src/git/GitWorkflowService.ts](apps/server/src/git/GitWorkflowService.ts)
- [apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts](apps/server/src/orchestration-v2/RunFinalizationQueue.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.test.ts](apps/server/src/orchestration-v2/RunFinalizationService.test.ts)
- [apps/server/src/orchestration-v2/RunFinalizationService.ts](apps/server/src/orchestration-v2/RunFinalizationService.ts)
- [apps/server/src/processRunner.test.ts](apps/server/src/processRunner.test.ts)
- [apps/server/src/processRunner.ts](apps/server/src/processRunner.ts)
- [apps/server/src/project/ManagedProjectFolders.test.ts](apps/server/src/project/ManagedProjectFolders.test.ts)
- [apps/server/src/project/ManagedProjectFolders.ts](apps/server/src/project/ManagedProjectFolders.ts)
- [apps/server/src/project/RepositoryIdentityResolver.test.ts](apps/server/src/project/RepositoryIdentityResolver.test.ts)
- [apps/server/src/project/RepositoryIdentityResolver.ts](apps/server/src/project/RepositoryIdentityResolver.ts)
- [apps/server/src/project/ScratchThreadPromotion.ts](apps/server/src/project/ScratchThreadPromotion.ts)
- [apps/server/src/testUtils/processProbe.ts](apps/server/src/testUtils/processProbe.ts)
- [apps/server/src/vcs/GitVcsDriver.test.ts](apps/server/src/vcs/GitVcsDriver.test.ts)
- [apps/server/src/vcs/GitVcsDriver.ts](apps/server/src/vcs/GitVcsDriver.ts)
- [apps/server/src/vcs/GitVcsDriverCore.test.ts](apps/server/src/vcs/GitVcsDriverCore.test.ts)
- [apps/server/src/vcs/GitVcsDriverCore.ts](apps/server/src/vcs/GitVcsDriverCore.ts)
- [apps/server/src/vcs/VcsProcess.test.ts](apps/server/src/vcs/VcsProcess.test.ts)
- [apps/server/src/vcs/VcsProcess.ts](apps/server/src/vcs/VcsProcess.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.test.ts](apps/server/src/vcs/VcsStatusBroadcaster.test.ts)
- [apps/server/src/vcs/VcsStatusBroadcaster.ts](apps/server/src/vcs/VcsStatusBroadcaster.ts)
- [apps/server/src/vcs/checkpointUntrackedBlobs.ts](apps/server/src/vcs/checkpointUntrackedBlobs.ts)
- [packages/client-runtime/src/pullRequestLinkInput.test.ts](packages/client-runtime/src/pullRequestLinkInput.test.ts)
- [packages/client-runtime/src/pullRequestLinkInput.ts](packages/client-runtime/src/pullRequestLinkInput.ts)
- [packages/client-runtime/src/threadPullRequests.test.ts](packages/client-runtime/src/threadPullRequests.test.ts)
- [packages/contracts/src/git.test.ts](packages/contracts/src/git.test.ts)
- [packages/contracts/src/git.ts](packages/contracts/src/git.ts)
- [packages/contracts/src/vcs.ts](packages/contracts/src/vcs.ts)
- [packages/shared/src/git.test.ts](packages/shared/src/git.test.ts)
- [packages/shared/src/git.ts](packages/shared/src/git.ts)
- [packages/shared/src/path.test.ts](packages/shared/src/path.test.ts)
- [packages/shared/src/path.ts](packages/shared/src/path.ts)
- [packages/source-control-azure-devops/src/shared/definition.test.ts](packages/source-control-azure-devops/src/shared/definition.test.ts)
- [packages/source-control-azure-devops/src/shared/definition.ts](packages/source-control-azure-devops/src/shared/definition.ts)
- [packages/source-control-core/src/server/SourceControlProvider.test.ts](packages/source-control-core/src/server/SourceControlProvider.test.ts)
- [packages/source-control-core/src/server/SourceControlProvider.ts](packages/source-control-core/src/server/SourceControlProvider.ts)
- [packages/source-control-core/src/shared/definition.ts](packages/source-control-core/src/shared/definition.ts)
- [packages/source-control-core/src/shared/threadPullRequests.ts](packages/source-control-core/src/shared/threadPullRequests.ts)
- [packages/source-control-definitions/src/registry.ts](packages/source-control-definitions/src/registry.ts)
- [packages/source-control-forgejo/src/shared/definition.test.ts](packages/source-control-forgejo/src/shared/definition.test.ts)
- [packages/source-control-forgejo/src/shared/definition.ts](packages/source-control-forgejo/src/shared/definition.ts)
- [packages/source-control-gitcafe/src/shared/definition.test.ts](packages/source-control-gitcafe/src/shared/definition.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.test.ts)
- [packages/source-control-github/src/server/GitHubSourceControlProvider.ts](packages/source-control-github/src/server/GitHubSourceControlProvider.ts)
- [packages/source-control-github/src/server/gitHubMediaFetch.test.ts](packages/source-control-github/src/server/gitHubMediaFetch.test.ts)
- [packages/source-control-github/src/server/gitHubMediaFetch.ts](packages/source-control-github/src/server/gitHubMediaFetch.ts)
- [packages/source-control-github/src/shared/definition.test.ts](packages/source-control-github/src/shared/definition.test.ts)
- [packages/source-control-github/src/shared/definition.ts](packages/source-control-github/src/shared/definition.ts)
- [packages/source-control-github/src/shared/gitHubMedia.ts](packages/source-control-github/src/shared/gitHubMedia.ts)
- [packages/source-control-gitlab/src/shared/definition.test.ts](packages/source-control-gitlab/src/shared/definition.test.ts)
- [packages/source-control-gitlab/src/shared/definition.ts](packages/source-control-gitlab/src/shared/definition.ts)

</details>



This page details the server-side Version Control System (VCS) architecture of the T3Code codebase. The system employs a multi-tiered layering strategy that abstracts low-level Git and hosting CLI processes behind robust Effect services, high-level workflow managers, reactive status broadcasters, repository identity resolvers, managed project folders, and shared git helpers.

---

## 1. VCS Process Management & Concurrency Control

The bottom layer of the VCS architecture handles low-level process spawning, environment normalization, concurrency limitation, and error classification.

### `VcsProcess` & Concurrency Semaphores
`VcsProcess` governs the execution of external Git CLI commands through Effect's `ChildProcessSpawner` [apps/server/src/vcs/VcsProcess.ts](). To prevent resource exhaustion under heavy agent activity or rapid status polling, concurrency is strictly throttled using Effect semaphores defined in `GitVcsDriverCore.ts`:
- **Foreground Git Processes**: `gitProcesses = Semaphore.makeUnsafe(8)` limits concurrent interactive or user-triggered commands [apps/server/src/vcs/GitVcsDriverCore.ts:79]().
- **Background Git Processes**: `backgroundGitProcesses = Semaphore.makeUnsafe(2)` isolates background fetches and auto-refresh tasks so they never block user operations [apps/server/src/vcs/GitVcsDriverCore.ts:80]().

Environment sanitization is enforced via helpers such as `explicitBareRepositoryEnv`, `gitConfigEnv`, and `unsetInheritedRepositoryEnv` to ensure consistent command execution across varying host operating systems [apps/server/src/vcs/GitVcsDriverCore.ts:51-54]().

### Error Classification
Git stderr outputs are parsed and classified to distinguish fatal non-repository states from temporary locking conflicts or command syntax errors. Functions like `isNonRepositoryGitStderr` recognize fatal indicators such as `fatal: not a git repository` or `fatal: gitfile does not point to a valid repository` [apps/server/src/vcs/GitVcsDriverCore.test.ts:142-151]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Process Execution & Safety"
        A["Subprocess Spawning"] --> B["Concurrency Control"]
        B --> C["Environment Normalization"]
        C --> D["Error Classification"]
    end

    subgraph "CodeEntitySpace: Identifiers & Semaphores"
        E["ChildProcessSpawner"] --> F["gitProcesses (Semaphore: 8)"]
        F --> G["backgroundGitProcesses (Semaphore: 2)"]
        G --> H["explicitBareRepositoryEnv / gitConfigEnv"]
        H --> I["isNonRepositoryGitStderr / GitCommandError"]
    end

    A -.-> E
    B -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
```

Sources:
- [apps/server/src/vcs/VcsProcess.ts]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:51-54]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:79-80]()
- [apps/server/src/vcs/GitVcsDriverCore.test.ts:142-151]()

---

## 2. Git Driver Core & Specialized Drivers

Above `VcsProcess` sit `GitVcsDriverCore` and `GitVcsDriver`, translating high-level driver requests into porcelain Git commands.

### `GitVcsDriverCore`
`GitVcsDriverCore` implements core capabilities including:
- **Timeouts**: Enforcing limits like `DEFAULT_TIMEOUT_MS` (30s) and extended timeouts for large worktree operations (`FETCH_REMOTE_TIMEOUT_MS`, `WORKTREE_REMOVE_TIMEOUT_MS`) [apps/server/src/vcs/GitVcsDriverCore.ts:67-85]().
- **Porcelain Parsing**: Parsing `git status --porcelain=2` output and patch data.
- **LRU Caching**: Caching repository paths, ref snapshots, and upstream divergence metrics with bounded capacities and TTLs (`REPOSITORY_PATHS_CACHE_CAPACITY`, `LIST_REFS_SNAPSHOT_CACHE_TTL`) [apps/server/src/vcs/GitVcsDriverCore.ts:130-137]().

### `GitVcsDriver`
`GitVcsDriver` wraps core operations into the unified `VcsDriver` interface, supporting worktree provisioning (`CreateWorktreeOptions`), diff generation (`ReviewDiffPreviewInput`), remote listing, and checkout/branch actions [apps/server/src/vcs/GitVcsDriver.ts:54-157]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Git Driver Layer"
        J["Driver Registration"] --> K["Core Porcelain Execution"]
        K --> L["Timeout & TTL Caching"]
        L --> M["Worktree & Diff Operations"]
    end

    subgraph "CodeEntitySpace: Classes & Functions"
        N["VcsDriverRegistry"] --> O["makeGitVcsDriverCore()"]
        O --> P["DEFAULT_TIMEOUT_MS / FETCH_REMOTE_TIMEOUT_MS"]
        P --> Q["GitVcsDriver.execute() / CreateWorktreeOptions"]
    end

    J -.-> N
    K -.-> O
    L -.-> P
    M -.-> Q
```

Sources:
- [apps/server/src/vcs/GitVcsDriverCore.ts:67-85]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:130-137]()
- [apps/server/src/vcs/GitVcsDriver.ts:54-157]()

---

## 3. High-Level Git Services (`GitManager` & `GitWorkflowService`)

Higher-level orchestration of repository workflows is handled by `GitManager` and `GitWorkflowService`.

### `GitManager`
`GitManager` is an Effect service responsible for coordinating complex Git and hosting provider interactions [apps/server/src/git/GitManager.ts:128-171](). Key methods include:
- `status` and `localStatus` / `remoteStatus`: Retrieves combined local working tree status and remote divergence or pull request associations [apps/server/src/git/GitManager.ts:135-145]().
- `branchPullRequest`: Resolves and refreshes pull requests bound to the current branch [apps/server/src/git/GitManager.ts:148-158]().
- `runStackedAction`: Executes multi-step Git workflows (such as staging, committing, pushing, and opening pull requests) while publishing real-time updates via `GitActionProgressReporter` [apps/server/src/git/GitManager.ts:96-103](), [apps/server/src/git/GitManager.ts:151-154]().

### `GitWorkflowService`
`GitWorkflowService` acts as a service layer bridging `GitManager` with lower-level drivers and workspace locks. It exposes functions like `currentBranch`, `upstreamDivergence`, `pullCurrentBranch`, `createWorktree`, and `deleteLocalBranch` [apps/server/src/git/GitWorkflowService.ts:37-152]().

```mermaid
graph LR
    Client["ClientRPC"] --> GitManager["GitManager"]
    GitManager --> GitWorkflow["GitWorkflowService"]
    GitWorkflow --> Driver["GitVcsDriver"]
    Driver --> Core["GitVcsDriverCore"]
    Core --> Proc["VcsProcess"]
```

Sources:
- [apps/server/src/git/GitManager.ts:96-103]()
- [apps/server/src/git/GitManager.ts:128-171]()
- [apps/server/src/git/GitManager.ts:135-158]()
- [apps/server/src/git/GitWorkflowService.ts:37-152]()

---

## 4. Reactive Status Broadcasting (`VcsStatusBroadcaster`)

`VcsStatusBroadcaster` manages live status streaming to connected clients [apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210](). 

Key implementation aspects:
- Uses Effect `PubSub` and `SubscriptionRef` primitives to broadcast `VcsStatusStreamEvent` payloads over WebSocket channels.
- Coordinates with `VcsAutomaticFetchInterval` and `VcsAutoPullPolicy` to schedule background fetches and optional auto-pulls [apps/server/src/vcs/VcsStatusBroadcaster.ts:167-190]().
- Implements exponential backoff for remote refresh failures (`VCS_STATUS_REFRESH_FAILURE_BASE_DELAY`, `VCS_STATUS_REFRESH_FAILURE_MAX_DELAY`) to avoid hammering remote hosting providers [apps/server/src/vcs/VcsStatusBroadcaster.ts:38-39]().

Sources:
- [apps/server/src/vcs/VcsStatusBroadcaster.ts:38-39]()
- [apps/server/src/vcs/VcsStatusBroadcaster.ts:167-190]()
- [apps/server/src/vcs/VcsStatusBroadcaster.ts:206-210]()

---

## 5. Repository Identity Resolution & Managed Project Folders

Repository identity and project folder structures are managed to provide consistent scoping across multi-root workspaces.

- **`RepositoryIdentityResolver`**: Inspects repository remotes and workspace paths to derive stable repository identifiers (`canonicalKey`, provider, owner, name, and locator) [apps/server/src/project/RepositoryIdentityResolver.ts](). It correctly normalizes protocol variants (HTTPS, SSH, SCP-style, IPv6 hosts) and handles partial clones and custom remote names.
- **Managed Project Folders**: Coordinates workspace folder lifecycles, project configuration files (`T3_PROJECT_FILE_NAME`, commonly known as `t3.json`), and cascading project settings [apps/server/src/vcs/GitVcsDriverCore.ts:30-44]().

Sources:
- [apps/server/src/project/RepositoryIdentityResolver.ts]()
- [apps/server/src/vcs/GitVcsDriverCore.ts:30-44]()

---

## 6. Shared Git Helpers

Low-level pure utilities are shared across client and server packages in `@t3tools/shared/git` [packages/shared/src/git.ts:1-142]().

- **URL Normalization**: `normalizeGitRemoteUrl` strips `.git` suffixes, normalizes casing via `canonicalRepositoryPath`, and standardizes SSH/HTTPS/SCP remote URLs [packages/shared/src/git.ts:125-188]().
- **Branch Naming**: `sanitizeFeatureBranchName`, `sanitizeBranchFragment`, and `resolveAutoFeatureBranchName` ensure branch names generated for features or temporary worktrees are sanitized and collision-free [packages/shared/src/git.ts:22-93]().

Sources:
- [packages/shared/src/git.ts:22-142]()
- [packages/shared/src/git.ts:125-188]()

---

