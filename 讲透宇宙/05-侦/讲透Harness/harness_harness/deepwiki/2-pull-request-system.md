<!-- source: DeepWiki mcp.deepwiki.com · repo harness/harness · page 2 Pull Request System · fetched 2026-11-13 -->

# Pull Request System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/controller/pullreq/merge.go](app/api/controller/pullreq/merge.go)
- [app/api/controller/pullreq/pr_create.go](app/api/controller/pullreq/pr_create.go)
- [app/api/controller/pullreq/pr_state.go](app/api/controller/pullreq/pr_state.go)
- [app/api/controller/pullreq/pr_update.go](app/api/controller/pullreq/pr_update.go)
- [app/api/openapi/pullreq.go](app/api/openapi/pullreq.go)
- [app/api/openapi/space.go](app/api/openapi/space.go)
- [app/api/request/pullreq.go](app/api/request/pullreq.go)
- [app/services/pullreq/handlers_branch.go](app/services/pullreq/handlers_branch.go)
- [app/services/pullreq/handlers_mergeable.go](app/services/pullreq/handlers_mergeable.go)
- [app/services/pullreq/service.go](app/services/pullreq/service.go)
- [app/store/database/pullreq.go](app/store/database/pullreq.go)
- [types/enum/pullreq.go](types/enum/pullreq.go)
- [types/pullreq.go](types/pullreq.go)
- [types/pullreq_activity_payload.go](types/pullreq_activity_payload.go)
- [web/src/components/Changes/Changes.module.scss](web/src/components/Changes/Changes.module.scss)
- [web/src/components/Changes/Changes.module.scss.d.ts](web/src/components/Changes/Changes.module.scss.d.ts)
- [web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx](web/src/components/Changes/ReviewSplitButton/ReviewSplitButton.tsx)
- [web/src/framework/strings/stringTypes.ts](web/src/framework/strings/stringTypes.ts)
- [web/src/i18n/strings.en.yaml](web/src/i18n/strings.en.yaml)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.module.scss.d.ts)
- [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx](web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/PullRequestOverviewPanel.tsx)
- [web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx](web/src/pages/PullRequest/Conversation/PullRequestOverviewPanel/sections/BranchActionsSection.tsx)
- [web/src/pages/PullRequest/Conversation/SystemComment.tsx](web/src/pages/PullRequest/Conversation/SystemComment.tsx)
- [web/src/pages/PullRequest/PullRequestUtils.tsx](web/src/pages/PullRequest/PullRequestUtils.tsx)
- [web/src/services/code/index.tsx](web/src/services/code/index.tsx)
- [web/src/services/code/swagger.yaml](web/src/services/code/swagger.yaml)
- [web/src/utils/GitUtils.ts](web/src/utils/GitUtils.ts)
- [web/src/utils/Utils.ts](web/src/utils/Utils.ts)

</details>



## Purpose and Scope

The Pull Request System is a core subsystem that implements sophisticated workflows for code collaboration. It handles the complete pull request lifecycle from creation through merge, including:

- **Creation & Validation**: Pull request creation with source/target branch validation and merge-base calculation. [app/api/controller/pullreq/pr_create.go:82-172]()
- **Three-stage Merge Validation**: Rules check, mergeability check, and final merge execution. [app/api/controller/pullreq/merge.go:128-172]()
- **Code Review**: Real-time collaboration via Server-Sent Events (SSE), comment threading, and code suggestions. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:100-121]()
- **Branch Protection**: Enforcing approval requirements and status checks before allowing merges. [app/api/controller/pullreq/merge.go:139-147]()
- **Multiple Merge Strategies**: Support for merge, squash, rebase, and fast-forward. [web/src/utils/GitUtils.ts:238-243]()

For repository-level operations outside pull requests, see [Repository Management](#3).

## System Architecture Overview

The Pull Request System follows a layered architecture (Controller-Service-Store) with event-driven communication and optimistic locking for data consistency.

### Architecture Diagram: Component Interaction

```mermaid
graph TB
    subgraph "Frontend - React SPA"
        PRActions["PullRequestActionsBox.tsx"]
        PRUtils["PullRequestUtils.tsx"]
        PRStrings["stringTypes.ts"]
    end
    
    subgraph "Backend - API Controllers"
        PRCtrl["pullreq.Controller"]
        CreateAPI["pr_create.go: Create()"]
        UpdateAPI["pr_update.go: Update()"]
        MergeAPI["merge.go: Merge()"]
        StateAPI["pr_state.go: UpdateState()"]
    end
    
    subgraph "Services & Handlers"
        PRService["pullreq.Service"]
        BranchHandler["handlers_branch.go"]
        MergeableHandler["handlers_mergeable.go"]
        CodeOwners["codeowners.Service"]
    end
    
    subgraph "Data Layer"
        PRStore["types.PullReq"]
        DBStore["PullReqStore Interface"]
    end
    
    subgraph "Git Engine"
        GitSvc["git.Interface"]
        GitCmd["Git Command Builder"]
    end
    
    PRActions --> PRCtrl
    PRCtrl --> PRService
    PRCtrl --> DBStore
    PRService --> BranchHandler
    PRService --> MergeableHandler
    PRService --> GitSvc
    PRCtrl --> CodeOwners
```

**Key Components:**
- `pullreq.Controller`: Main API entry point handling requests for creation, updates, and merge operations. [app/api/controller/pullreq/pr_create.go:82-87]()
- `types.PullReq`: Central data structure representing a pull request, including state and merge status. [types/pullreq.go:25-81]()
- `pullreq.Service`: Manages background operations like mergeability checks and branch update events. [app/api/openapi/pullreq.go:24-24]()
- `EnumPullReqState`: Enum defining PR states: `open`, `merged`, and `closed`. [web/src/services/code/index.tsx:205-205]()

**Sources:** [app/api/controller/pullreq/pr_create.go:82-100](), [types/pullreq.go:25-81](), [web/src/services/code/index.tsx:205-205]()

## Pull Request Lifecycle and State Management

Pull requests transition through several states defined in `EnumPullReqState`. A boolean `is_draft` flag handles the draft state which blocks merging. [app/api/controller/pullreq/merge.go:200-204]()

### Lifecycle Diagram: Creation and State Transitions

```mermaid
graph TD
    Start["User Action"] --> Create["POST /pullreq"]
    Create --> Sanitize["CreateInput.Sanitize()"]
    Sanitize --> Verify["verifyBranchExistence()"]
    Verify --> MergeBase["git.MergeBase()"]
    MergeBase --> DBInsert["PullReqStore.Create()"]
    
    DBInsert --> IsDraft{is_draft?}
    IsDraft -->|Yes| Draft["State: Open (Draft)"]
    IsDraft -->|No| Open["State: Open"]
    
    Open --> BranchUpdate["Git Push to Source"]
    BranchUpdate --> TriggerSSE["SSE: pullreq_updated"]
    
    Open --> Merge["POST /merge"]
    Merge --> Merged["State: Merged"]
    
    Open --> Close["POST /state {state: closed}"]
    Close --> Closed["State: Closed"]
```

**State Management Details:**
- **Creation**: Validates that source and target branches exist and calculates the `merge_base_sha`. [app/api/controller/pullreq/pr_create.go:163-172]()
- **Optimistic Locking**: The backend uses versioning to prevent concurrent updates from overwriting each other. [types/pullreq.go:27-27]()
- **Mergeability**: The system tracks mergeability via `MergeCheckStatus` (e.g., `mergeable`, `conflict`, `unchecked`). [types/pullreq.go:65-68]()

For details, see [Pull Request Lifecycle and State Management](#2.2).

**Sources:** [app/api/controller/pullreq/pr_create.go:48-64](), [app/api/controller/pullreq/pr_create.go:163-172](), [types/pullreq.go:25-40](), [app/api/controller/pullreq/merge.go:200-204]()

## Data Model and Backend Services

The PR system relies on a structured data model centered around the `PullReq` type.

### Core Data Model

| Entity | Type | Description |
| :--- | :--- | :--- |
| **Pull Request** | `types.PullReq` | Contains branches, SHAs, state, and stats. [types/pullreq.go:25-81]() |
| **Merge Input** | `pullreq.MergeInput` | Payload for merge requests, including method and bypass options. [app/api/controller/pullreq/merge.go:46-57]() |
| **Reviewer** | `ReviewerAddInput` | User or Group assigned to review the PR. [app/api/openapi/pullreq.go:133-136]() |
| **Stats** | `PullReqStats` | Statistics including additions, deletions, and conversation counts. [types/pullreq.go:154-158]() |

**Backend Services:**
- **Merge Service**: Executes the actual Git merge, squash, or rebase operations. [app/api/controller/pullreq/merge.go:128-134]()
- **CodeOwners Service**: Resolves automatic reviewers based on repository configuration. [app/api/controller/pullreq/pr_create.go:218-225]()

For details, see [Pull Request Data Model and Backend Services](#2.1).

**Sources:** [types/pullreq.go:25-81](), [app/api/controller/pullreq/merge.go:46-57](), [app/api/openapi/pullreq.go:133-141]()

## Pull Request UI Components

The PR UI is a complex React interface providing listing, creation, and management capabilities.

- **Actions Box**: The primary interface for merging, closing, or rebasing a PR. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:100-121]()
- **Merge Strategy Selector**: Allows users to choose between `merge`, `squash`, `rebase`, and `fast-forward`. [web/src/utils/GitUtils.ts:238-243]()
- **Review Status**: Displays approval status, including code owner requirements. [web/src/framework/strings/stringTypes.ts:96-127]()
- **Branch Actions**: Buttons for deleting or restoring source branches after merge. [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:87-91]()

For details, see [Pull Request UI Components](#2.3).

**Sources:** [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:77-121](), [web/src/utils/GitUtils.ts:238-243]()

## Code Review: Diff Viewer and Comments

The code review system is the primary collaboration tool within the PR.

- **Diff View**: Displays changes between source and target branches. [app/api/openapi/pullreq.go:162-172]()
- **Comments**: Supports general comments and inline comments tied to specific file paths. [app/api/openapi/pullreq.go:87-100]()
- **Suggestions**: Reviewers can propose code changes that can be applied directly. [app/api/openapi/pullreq.go:92-95]()
- **Comment Status**: Tracking if conversations are `active` or `resolved`. [web/src/services/code/index.tsx:199-199]()

For details, see [Code Review: Diff Viewer and Comments](#2.4).

**Sources:** [app/api/openapi/pullreq.go:87-119](), [app/api/openapi/pullreq.go:162-172](), [web/src/services/code/index.tsx:199-199]()

## Branch Protection and Merge Process

Gitness enforces safety through branch protection rules and a rigorous merge execution pipeline.

- **Merge Verifier**: Backend logic that checks for rule violations before allowing a merge. [app/api/controller/pullreq/merge.go:128-134]()
- **Bypass System**: Authorized users can bypass rules by providing a bypass message. [app/api/controller/pullreq/merge.go:53-54]()
- **Dry Run**: Supports `dry_run` to validate a merge without executing it. [app/api/controller/pullreq/merge.go:55-56]()
- **Conflict Detection**: Identifies files with merge conflicts and surfaces them in the UI. [types/pullreq.go:66-68]()

For details, see [Branch Protection and Merge Process](#2.5).

**Sources:** [app/api/controller/pullreq/merge.go:46-57](), [types/pullreq.go:66-68](), [web/src/pages/PullRequest/Conversation/PullRequestActionsBox/PullRequestActionsBox.tsx:132-135]()

## Review System and Approvals

The review system tracks the decisions made by individuals and groups.

- **Reviewers**: Can be explicitly added or resolved via `codeowners`. [app/api/controller/pullreq/pr_create.go:58-59]()
- **Review Decisions**: Tracking `approved`, `changereq`, `pending`, or `reviewed` states. [web/src/services/code/index.tsx:201-201]()
- **Approval Backfilling**: Service to populate principal information for default reviewer approvals. [app/api/controller/pullreq/merge.go:92-115]()
- **User Groups**: Support for adding entire groups as reviewers with specific resolution logic. [app/api/openapi/pullreq.go:72-80]()

For details, see [Review System and Approvals](#2.6).

**Sources:** [app/api/controller/pullreq/pr_create.go:58-59](), [app/api/controller/pullreq/merge.go:92-115](), [web/src/services/code/index.tsx:201-201]()

---

