<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/OpenClaw-RL · page 9 Automation and Bots · fetched 2026-11-13 -->

# Automation and Bots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Megatron-LM/.github/workflows/auto-swap-labels.yml](Megatron-LM/.github/workflows/auto-swap-labels.yml)
- [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml](Megatron-LM/.github/workflows/close-inactive-issue-pr.yml)

</details>



This page provides an overview of the automated workflows and bots that handle PR lifecycle management, repository health, and community interactions in the OpenClaw-RL repository (specifically within the Megatron-LM sub-project). These systems manage access control, CI queue throughput, stale content, and community tracking to maintain repository health at scale.

Detailed documentation for individual automation components is split across three sub-pages:
- [PR Automation](#9.1) — Covers `copy-pr-bot`, automated milestone assignment, and label swapping logic.
- [Repository Maintenance Bots](#9.2) — Covers stale-issue closing, review reminders, and community project board management.
- [Dependency Management](#9.3) — Covers Dependabot integration and the `_update_dependencies.yml` workflow.

---

## Bot Inventory

The following table lists the primary automated workflows, their triggers, and their responsibilities.

| Workflow File | Trigger | Cadence / Event | Primary Purpose |
|---|---|---|---|
| `auto-update-copy-pr-bot.yml` | `schedule`, `workflow_dispatch` | Daily 00:00 UTC | Syncs `trustees_override` in `copy-pr-bot.yaml` from team membership |
| `auto-reminder-bot.yml` | `schedule`, `workflow_dispatch` | Daily 12:00 UTC | Posts review reminders to GitHub and Slack |
| `auto-swap-labels.yml` | `pull_request_review` | On submission | Swaps PR labels automatically when a review is approved |
| `close-inactive-issue-pr.yml` | `schedule` | Daily 01:30 UTC | Closes stale issues and PRs using shared templates |
| `cicd-approve-test-queue.yml` | `schedule`, `workflow_dispatch` | Every 5 minutes | Approves pending CI deployments up to `MAX_CONCURRENCY` |
| `community-bot.yml` | `issues`, `issue_comment` | Issue/Comment events | Tracks issues in a community project board |
| `copy-pr-bot.yaml` | (Config file) | Consumed by App | Declares PR sync settings and trusted contributors |

Sources: [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:1-64](), [Megatron-LM/.github/workflows/auto-reminder-bot.yml:1-35](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:1-34](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:1-23](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:1-195](), [Megatron-LM/.github/workflows/community-bot.yml:1-30](), [Megatron-LM/.github/copy-pr-bot.yaml:1-5]()

---

## Automation Architecture

The automation layer is divided between scheduled maintenance tasks and event-driven community interactions.

### Scheduled vs. Event-Driven Workflows

```mermaid
graph TD
    subgraph "Scheduled_Maintenance"
        UPDATEBOT["auto-update-copy-pr-bot.yml\n00:00 UTC daily"]
        REMINDER["auto-reminder-bot.yml\n12:00 UTC daily"]
        STALE["close-inactive-issue-pr.yml\n01:30 UTC daily"]
        QUEUE["cicd-approve-test-queue.yml\nevery 5 minutes"]
    end

    subgraph "Event_Driven_Interactions"
        COMMUNITY["community-bot.yml\nissues + issue_comment events"]
        MILESTONE["auto-assign-milestone.yml\non PR push"]
        SWAPLABELS["auto-swap-labels.yml\non PR review approved"]
    end

    subgraph "Configuration_Entities"
        COPYPRBOT_CFG["copy-pr-bot.yaml\nauto_sync_ready: true"]
    end

    UPDATEBOT -->|"updates trustees_override"| COPYPRBOT_CFG
    COPYPRBOT_CFG -->|"consumed by"| COPYPRBOTAPP["copy-pr-bot GitHub App"]
    SWAPLABELS -->|"executes script"| SWAPSCRIPT["swap_pr_labels.py"]
```

Sources: [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:6-8](), [Megatron-LM/.github/workflows/auto-reminder-bot.yml:6-8](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:4-7](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:15-17](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:17-19](), [Megatron-LM/.github/workflows/community-bot.yml:17-21]()

---

## System Integration and Data Flow

The bots interact with GitHub Teams, the GitHub Actions API, and external communication tools like Slack.

### Code-to-Entity Mapping

```mermaid
flowchart LR
    subgraph "GitHub_Org_Teams"
        ENGINEERS["mcore-engineers"]
        REVIEWERS["mcore-reviewers"]
    end

    subgraph "auto-update-copy-pr-bot.yml"
        FETCH["gh api /orgs/NVIDIA/teams/..."]
        YQ["yq .trustees_override"]
    end

    subgraph "auto-swap-labels.yml"
        TRIGGER["Review Approved"]
        PYTHON["swap_pr_labels.py"]
    end

    subgraph "copy-pr-bot.yaml"
        TRUSTEES["trustees_override: [...]"]
    end

    subgraph "cicd-approve-test-queue.yml"
        QUEUELOGIC["Python script\nfilter: name == 'CICD Megatron-LM'"]
        APPROVE["POST /pending_deployments"]
    end

    subgraph "External_Templates"
        STALE_TEMPLATE["_close_inactive_issue_pr.yml\nv0.44.0"]
        COMM_TEMPLATE["_community_bot.yml\nv0.65.10"]
    end

    ENGINEERS --> FETCH
    REVIEWERS --> FETCH
    FETCH --> YQ
    YQ -->|"git push"| TRUSTEES
    TRUSTEES -->|"Configures"| COPYAPP["copy-pr-bot App"]

    TRIGGER --> PYTHON
    PYTHON -->|"Updates labels via PyGithub"| GH_PR["GitHub Pull Request"]

    QUEUELOGIC --> APPROVE
    APPROVE -->|"Triggers"| GH_ACTIONS["GitHub Actions Runner"]

    STALE_TEMPLATE -->|"Logic Delegation"| FW_CI["FW-CI-templates"]
    COMM_TEMPLATE -->|"Logic Delegation"| FW_CI
```

Sources: [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:17-63](), [Megatron-LM/.github/copy-pr-bot.yaml:1-5](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:12-33](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:49-178](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:19-23](), [Megatron-LM/.github/workflows/community-bot.yml:23-29]()

---

## Core Operational Logic

### Repository Guard Condition
To prevent bots from running on forks and consuming external resources or failing due to missing secrets, all workflows utilize a strict repository guard:
`if: github.repository == 'NVIDIA/Megatron-LM'`
This check is present at the job level in all maintenance and community workflows.

Sources: [Megatron-LM/.github/workflows/auto-reminder-bot.yml:15](), [Megatron-LM/.github/workflows/auto-update-copy-pr-bot.yml:12](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:15](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:26](), [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:21](), [Megatron-LM/.github/workflows/community-bot.yml:27]()

### Label Management
The `auto-swap-labels.yml` workflow automates the transition of PR states. When a review is submitted with an `approved` state, it triggers a Python script `swap_pr_labels.py` located in `tests/test_utils/python_scripts/`. This script uses `PyGithub` to modify the PR labels based on the approval status.

Sources: [Megatron-LM/.github/workflows/auto-swap-labels.yml:5-15](), [Megatron-LM/.github/workflows/auto-swap-labels.yml:27-33]()

### CI Queue Management
The `cicd-approve-test-queue.yml` workflow manages CI concurrency by monitoring the state of the `CICD Megatron-LM` workflow. It calculates available slots based on a `MAX_CONCURRENCY` variable (defaulting to 1 if not set) and approves `waiting` deployments for specific branch buckets (`main`, `dev`, `others`).

Sources: [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:46-48](), [Megatron-LM/.github/workflows/cicd-approve-test-queue.yml:179-194]()

### Template Delegation
The repository leverages reusable workflows from `NVIDIA-NeMo/FW-CI-templates` for standardized tasks:
- **Stale Management**: `close-inactive-issue-pr.yml` delegates to `_close_inactive_issue_pr.yml@v0.44.0`.
- **Community Interaction**: `community-bot.yml` delegates to `_community_bot.yml@v0.65.10`.

Sources: [Megatron-LM/.github/workflows/close-inactive-issue-pr.yml:22](), [Megatron-LM/.github/workflows/community-bot.yml:24]()

---

For detailed implementation of PR-specific logic, see [PR Automation](#9.1). For stale closing and reminder bot details, see [Repository Maintenance Bots](#9.2). For dependency update workflows, see [Dependency Management](#9.3).

---

