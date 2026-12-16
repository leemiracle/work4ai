<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 10 Branch and Release Management · fetched 2026-11-13 -->

# Branch and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml](Megatron-LM/.github/workflows/cherry-pick-release-commit.yml)
- [Megatron-LM/.github/workflows/mirror-to-main.yml](Megatron-LM/.github/workflows/mirror-to-main.yml)

</details>



This page provides a high-level overview of the branch strategy and automated release management workflows used within the OpenClaw-RL repository, specifically focusing on the Megatron-LM sub-project. These workflows automate the synchronization of code between development, production, and versioned release branches.

## Branch Strategy

The repository follows a tiered branch structure to separate active development from stable production releases. Automated workflows facilitate the movement of code between these tiers based on labels and push events.

| Branch Type | Name/Pattern | Purpose |
| :--- | :--- | :--- |
| **Development** | `dev` | Primary branch for active feature development and experimentation. |
| **Production** | `main` | Stable branch representing the current production-ready state. |
| **Release** | `core_(*dev_)?r[0-9]+\.[0-9]+\.[0-9]+` | Version-specific branches for maintenance and historical releases. |

### Code Flow Architecture

The following diagram illustrates how code moves between branches using automated GitHub Actions, bridging the workflow logic to specific branch entities.

**Branch Synchronization Flow**
```mermaid
graph TD
    subgraph "Development Space"
        DEV["branch: dev"]
        PR_DEV["pull-request/[0-9]+"]
    end

    subgraph "Production Space"
        MAIN["branch: main"]
        MIRROR_ACTION["mirror-to-main.yml"]
    end

    subgraph "Release Space"
        REL_PATTERN["core_(*dev_)?r[0-9]+\.[0-9]+\.[0-9]+"]
        CHERRY_ACTION["cherry-pick-release-commit.yml"]
    end

    PR_DEV -- "labeled: mirror-to-main" --> MIRROR_ACTION
    MIRROR_ACTION -- "git checkout -b cherry-pick-PR_NUMBER-into-main" --> MAIN
    DEV -- "push event" --> CHERRY_ACTION
    MAIN -- "push event" --> CHERRY_ACTION
    CHERRY_ACTION -- "uses: _cherry_pick.yml" --> REL_PATTERN
```

**Sources:**
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:18-20]()
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:27-27]()
- [Megatron-LM/.github/workflows/mirror-to-main.yml:18-19]()
- [Megatron-LM/.github/workflows/mirror-to-main.yml:53-53]()

## Cherry-Picking to Release Branches

The `cherry-pick-release-commit.yml` workflow ensures that bug fixes and critical updates merged into `main` or `dev` are propagated to active release branches. This automation reduces the manual overhead of maintaining multiple supported versions.

When a push occurs on `main` or `dev` [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:17-20](), the system identifies all branches matching the release pattern `core_(*dev_)?r[0-9]+\.[0-9]+\.[0-9]+` [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:27-27](). It then uses the `_cherry_pick.yml` template from `NVIDIA-NeMo/FW-CI-templates` [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:24-24]() to create individual pull requests for each matching branch.

For details, see [Cherry-Picking to Release Branches](#10.1).

**Sources:**
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:14-31]()

## Mirroring Dev to Main

The `mirror-to-main.yml` workflow allows developers to promote changes from the `dev` branch to `main` selectively. This is controlled by applying the `mirror-to-main` label to a pull request targeting the `dev` branch.

### Automated PR Creation Logic

The workflow monitors pushes to PR branches [Megatron-LM/.github/workflows/mirror-to-main.yml:17-19](). If the `mirror-to-main` label is detected [Megatron-LM/.github/workflows/mirror-to-main.yml:52-52](), the `cherry-pick-to-main` job [Megatron-LM/.github/workflows/mirror-to-main.yml:22-22]() performs the following:

**Mirroring Execution Logic**
```mermaid
graph TD
    START["Step: get-pr-info"] --> CHECK_LABEL{"Label == 'mirror-to-main'?"}
    CHECK_LABEL -- "No" --> EXIT["Exit 0"]
    CHECK_LABEL -- "Yes" --> CHECK_BASE{"Base == 'dev'?"}
    CHECK_BASE -- "Yes" --> GIT_RANGE["git merge-base origin/dev HEAD"]
    GIT_RANGE --> CP_EXEC["git cherry-pick START..END"]
    CP_EXEC -- "Success" --> PR_CREATE["gh pr create --base main"]
    CP_EXEC -- "Failure" --> PR_COMMENT["gh pr comment 'Cherry-pick failed'"]
```

1. **Range Identification**: Calculates the commit range using `git merge-base origin/dev HEAD` [Megatron-LM/.github/workflows/mirror-to-main.yml:92-93]().
2. **Branch Preparation**: Creates a temporary branch named `cherry-pick-$PR_NUMBER-into-main` from `main` [Megatron-LM/.github/workflows/mirror-to-main.yml:53-53](), [Megatron-LM/.github/workflows/mirror-to-main.yml:97-98]().
3. **Conflict Handling**: Attempts to `git cherry-pick` the identified commits [Megatron-LM/.github/workflows/mirror-to-main.yml:101-101](). If conflicts occur, it posts a failure comment on the original PR [Megatron-LM/.github/workflows/mirror-to-main.yml:103-115]().
4. **PR Submission**: Opens a new PR against `main` with the `cherry-pick` label and assigns the original author as a reviewer [Megatron-LM/.github/workflows/mirror-to-main.yml:122-128]().

For details, see [Mirroring Dev to Main](#10.2).

**Sources:**
- [Megatron-LM/.github/workflows/mirror-to-main.yml:44-130]()

## Release Permissions and Security

Release management workflows require specific permissions to interact with the repository's content and pull requests.

*   **Permissions**: The mirroring workflow explicitly requires `contents: write` and `pull-requests: write` [Megatron-LM/.github/workflows/mirror-to-main.yml:24-26]().
*   **Secrets**: Both workflows utilize a Personal Access Token (`PAT`) to bypass standard `GITHUB_TOKEN` limitations when creating PRs that trigger further CI workflows [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:29-29](), [Megatron-LM/.github/workflows/mirror-to-main.yml:33-33]().
*   **Notification**: The release cherry-pick workflow integrates with Slack via `SLACK_WEBHOOK` and `SLACK_WEBHOOK_ADMIN` for status updates [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:30-31]().

**Sources:**
- [Megatron-LM/.github/workflows/cherry-pick-release-commit.yml:28-31]()
- [Megatron-LM/.github/workflows/mirror-to-main.yml:23-26]()

---

