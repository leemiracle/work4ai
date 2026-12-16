<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-nano-banana-pro-prompts · page 5 GitHub Workflows · fetched 2026-11-19 -->

# GitHub Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labels.yml](.github/labels.yml)
- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [.github/workflows/sync-labels.yml](.github/workflows/sync-labels.yml)
- [.github/workflows/update-readme.yml](.github/workflows/update-readme.yml)

</details>



This page documents the three GitHub Actions workflows that automate content updates in this repository. It covers each workflow's triggers, job steps, required secrets, and the conditions under which each runs.

For context on the scripts invoked by these workflows, see the Script Reference ([4](#4)). For details on the overall automation pipeline architecture, see Automated Content Pipeline ([2](#2)).

---

## Workflow Overview

All three workflow files live in `.github/workflows/`. Each serves a distinct automation function:

| Workflow file | Purpose | Primary trigger |
|---|---|---|
| `update-readme.yml` | Regenerates all 16 localized README files from CMS data | Schedule (every 4 hours), push, manual |
| `sync-approved-to-cms.yml` | Syncs an approved prompt submission issue to the CMS | Issue labeled `approved` |
| `sync-labels.yml` | Keeps GitHub issue labels in sync with `.github/labels.yml` | Push to `labels.yml`, manual |

**Trigger overview diagram:**

```mermaid
graph TD
    T1["Push to main\n(scripts/** or update-readme.yml changed)"] --> WF1["update-readme.yml"]
    T2["Schedule: cron '0 */4 * * *'"] --> WF1
    T3["workflow_dispatch"] --> WF1

    T4["Issue labeled event\n(label.name == 'approved'\nAND issue has 'prompt-submission')"] --> WF2["sync-approved-to-cms.yml"]

    T5["Push to main\n(.github/labels.yml changed)"] --> WF3["sync-labels.yml"]
    T6["workflow_dispatch"] --> WF3
```

Sources: [.github/workflows/update-readme.yml:1-12](), [.github/workflows/sync-approved-to-cms.yml:1-22](), [.github/workflows/sync-labels.yml:1-9]()

---

## `update-readme.yml` — README Generation

### Triggers

The workflow fires on three conditions (any one is sufficient):

1. **Push to `main`** — only when files matching `scripts/**` or `.github/workflows/update-readme.yml` are changed [.github/workflows/update-readme.yml:7-11]()
2. **Scheduled run** — cron expression `0 */4 * * *` (every 4 hours at minute 0) [.github/workflows/update-readme.yml:5-6]()
3. **Manual dispatch** — `workflow_dispatch` with no inputs required [.github/workflows/update-readme.yml:6]()

### Permissions

The job requires `contents: write` to push the updated README files back to the repository [.github/workflows/update-readme.yml:13-14]().

### Job: `update`

Runs on `ubuntu-latest`. The steps are:

| Step | Action / Command | Notes |
|---|---|---|
| Checkout | `actions/checkout@v4` | Uses `GITHUB_TOKEN` to allow the subsequent push |
| Setup pnpm | `pnpm/action-setup@v2` (version 9) | Required before Node caching can work |
| Setup Node | `actions/setup-node@v4` (Node 20, cache: pnpm) | — |
| Install deps | `pnpm install --frozen-lockfile` | Ensures reproducible installs |
| Generate README | `npx tsx scripts/generate-readme.ts` | Injects `CMS_HOST` and `CMS_API_KEY` as env vars |
| Commit changes | `git add README*.md` + conditional commit | Skips commit if no changes; message: `docs: auto-update README [skip ci]` |
| Push | `git push` | — |

Sources: [.github/workflows/update-readme.yml:16-48]()

### Environment Variables

| Variable | Source | Used by |
|---|---|---|
| `CMS_HOST` | Repository secret `CMS_HOST` | `scripts/generate-readme.ts` → `cms-client.ts` |
| `CMS_API_KEY` | Repository secret `CMS_API_KEY` | `scripts/generate-readme.ts` → `cms-client.ts` |

The `[skip ci]` tag in the commit message prevents this push from re-triggering the workflow in an infinite loop [.github/workflows/update-readme.yml:47]().

### Step flow diagram

```mermaid
flowchart TD
    A["actions/checkout@v4\n(token: GITHUB_TOKEN)"] --> B["pnpm/action-setup@v2\n(version 9)"]
    B --> C["actions/setup-node@v4\n(node 20, cache: pnpm)"]
    C --> D["pnpm install --frozen-lockfile"]
    D --> E["npx tsx scripts/generate-readme.ts\n(env: CMS_HOST, CMS_API_KEY)"]
    E --> F{"git diff --quiet\nand --staged --quiet?"}
    F -- "changes exist" --> G["git commit -m 'docs: auto-update README skip-ci'"]
    G --> H["git push"]
    F -- "no changes" --> I["Skip commit and push"]
```

Sources: [.github/workflows/update-readme.yml:16-48]()

---

## `sync-approved-to-cms.yml` — Approved Prompt Sync

### Trigger and Label Guard

The workflow listens to the `issues` event, `labeled` type [.github/workflows/sync-approved-to-cms.yml:3-8](). The `labeled` event fires whenever any label is added to an issue, including on closed issues.

The job runs only when **both** conditions are true [.github/workflows/sync-approved-to-cms.yml:20-22]():

```
github.event.label.name == 'approved'
AND
contains(join(github.event.issue.labels.*.name, ' '), 'prompt-submission')
```

This means: the label being added right now must be `approved`, and the issue must already carry the `prompt-submission` label. Adding `prompt-submission` to an already-approved issue will not trigger the sync.

### Permissions

| Permission | Level |
|---|---|
| `issues` | `write` — needed to post the confirmation comment |
| `contents` | `read` — no README writes happen in this workflow |

[.github/workflows/sync-approved-to-cms.yml:11-13]()

### Job: `sync`

| Step | Action / Command | Notes |
|---|---|---|
| Checkout | `actions/checkout@v4` | Read-only; no push required |
| Setup pnpm | `pnpm/action-setup@v2` (version 9) | — |
| Setup Node | `actions/setup-node@v4` (Node 20, cache: pnpm) | — |
| Install deps | `pnpm install --frozen-lockfile` | — |
| Parse and sync | `npx tsx scripts/sync-approved-to-cms.ts` | Parses issue body, uploads images, writes to CMS |
| Confirmation comment | `actions/github-script@v7` | Posts success comment to the issue |

Sources: [.github/workflows/sync-approved-to-cms.yml:14-58]()

### Environment Variables

| Variable | Source | Used by |
|---|---|---|
| `CMS_HOST` | Repository secret `CMS_HOST` | `sync-approved-to-cms.ts` → `cms-client.ts` |
| `CMS_API_KEY` | Repository secret `CMS_API_KEY` | `sync-approved-to-cms.ts` → `cms-client.ts` |
| `GITHUB_TOKEN` | Automatic (`secrets.GITHUB_TOKEN`) | `sync-approved-to-cms.ts` (closes issue, API calls) |
| `GITHUB_REPOSITORY` | `github.repository` context | `sync-approved-to-cms.ts` |
| `ISSUE_NUMBER` | `github.event.issue.number` | `sync-approved-to-cms.ts` (`parseIssue`) |
| `ISSUE_BODY` | `github.event.issue.body` | `sync-approved-to-cms.ts` (`parseIssue`) |

[.github/workflows/sync-approved-to-cms.yml:40-47]()

### Confirmation Comment

After the sync script completes, the workflow posts a comment on the issue using `actions/github-script@v7` [.github/workflows/sync-approved-to-cms.yml:49-58]():

> 🎉 Congratulations! Your prompt has been approved and synced to CMS.
>
> ✅ It will appear in the README within 4 hours.
>
> 🌐 View on: youmind.com/nano-banana-pro-prompts
>
> Thank you for your contribution! 🙏

The 4-hour window referenced in the comment corresponds to the `update-readme.yml` schedule.

### Event flow diagram

```mermaid
sequenceDiagram
    participant M as "Maintainer"
    participant GH as "GitHub Issues"
    participant WF as "sync-approved-to-cms.yml"
    participant SC as "sync-approved-to-cms.ts"
    participant CMS as "Payload CMS (CMS_HOST)"

    M->>GH: "Adds 'approved' label to issue\n(issue already has 'prompt-submission')"
    GH->>WF: "issues:labeled event\n(condition: label.name == 'approved'\nAND labels contain 'prompt-submission')"
    WF->>SC: "npx tsx scripts/sync-approved-to-cms.ts\n(ISSUE_NUMBER, ISSUE_BODY, CMS_HOST, CMS_API_KEY,\nGITHUB_TOKEN, GITHUB_REPOSITORY)"
    SC->>CMS: "Upload images + create/update prompt record"
    CMS-->>SC: "Confirmation"
    SC-->>GH: "Close issue (via GITHUB_TOKEN)"
    WF->>GH: "Post confirmation comment\n(actions/github-script@v7)"
```

Sources: [.github/workflows/sync-approved-to-cms.yml:1-58]()

---

## `sync-labels.yml` — Label Synchronization

### Triggers

1. **Push to `main`** — only when `.github/labels.yml` changes [.github/workflows/sync-labels.yml:5-9]()
2. **Manual dispatch** — `workflow_dispatch` [.github/workflows/sync-labels.yml:4]()

### Permissions

`issues: write` — required to create and update repository labels [.github/workflows/sync-labels.yml:12-13]().

### Job: `sync-labels`

| Step | Action | Notes |
|---|---|---|
| Checkout | `actions/checkout@v4` | Reads `.github/labels.yml` |
| Sync labels | `actions/github-script@v7` (inline script) | Parses YAML, reconciles with existing labels |

[.github/workflows/sync-labels.yml:14-107]()

### `labels.yml` Schema and Parsing

The `.github/labels.yml` file uses a flat YAML array. Each label entry has three fields:

| Field | Type | Example |
|---|---|---|
| `name` | string | `approved` |
| `color` | hex string | `#65e00d` |
| `description` | string | `This prompt has been approved by the official authority.` |

[.github/labels.yml:1-44]()

The inline script in `sync-labels.yml` implements a simple line-by-line YAML parser — it does not use an external YAML library [.github/workflows/sync-labels.yml:31-63]().

### Label Reconciliation Logic

After parsing `.github/labels.yml`, the script compares names against the list returned by `github.rest.issues.listLabelsForRepo` [.github/workflows/sync-labels.yml:66-72]():

```mermaid
flowchart TD
    A["Read .github/labels.yml"] --> B["Parse lines into label objects\n(name, color, description)"]
    B --> C["Call github.rest.issues.listLabelsForRepo\nto get existingLabelNames Set"]
    C --> D{"For each label in labels.yml"}
    D --> E{"existingLabelNames\n.has(labelName)?"}
    E -- "yes" --> F["github.rest.issues.updateLabel\n(name, color, description)"]
    E -- "no" --> G["github.rest.issues.createLabel\n(name, color, description)"]
    F --> H["console.log: Updated label"]
    G --> I["console.log: Created label"]
    H --> D
    I --> D
    D -- "done" --> J["console.log: Labels sync completed!"]
```

Note: labels present in the repository but absent from `labels.yml` are **not deleted**.

### Labels Defined in `labels.yml`

| Label name | Color | Description |
|---|---|---|
| `approved` | `#65e00d` | This prompt has been approved by the official authority. |
| `prompt-submission` | `#3f74ea` | This is a prompt submission. |
| `bug` | `#d73a4a` | Something isn't working |
| `documentation` | `#0075ca` | Improvements or additions to documentation |
| `duplicate` | `#cfd3d7` | This issue or pull request already exists |
| `enhancement` | `#a2eeef` | New feature or request |
| `good first issue` | `#7057ff` | Good for newcomers |
| `help wanted` | `#008672` | Extra attention is needed |
| `invalid` | `#e99695` | This doesn't seem right |
| `question` | `#d876e3` | Further information is requested |
| `wontfix` | `#ffffff` | This will not be worked on |

Sources: [.github/labels.yml:1-44](), [.github/workflows/sync-labels.yml:66-104]()

---

## Required Repository Secrets

Both `update-readme.yml` and `sync-approved-to-cms.yml` depend on repository-level secrets. `GITHUB_TOKEN` is provided automatically by GitHub Actions.

| Secret | Used by workflows | Purpose |
|---|---|---|
| `CMS_HOST` | `update-readme.yml`, `sync-approved-to-cms.yml` | Base URL of the Payload CMS instance |
| `CMS_API_KEY` | `update-readme.yml`, `sync-approved-to-cms.yml` | Authentication key for CMS API requests |
| `GITHUB_TOKEN` | `sync-approved-to-cms.yml` (auto-provided), `update-readme.yml` (checkout) | GitHub API access and repo write permissions |

For local development equivalents, see Configuration and Setup ([6](#6)).

---

