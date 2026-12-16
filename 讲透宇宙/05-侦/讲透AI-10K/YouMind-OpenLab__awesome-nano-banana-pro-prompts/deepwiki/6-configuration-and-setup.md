<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-nano-banana-pro-prompts · page 6 Configuration and Setup · fetched 2026-11-19 -->

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [.github/labels.yml](.github/labels.yml)
- [.github/workflows/sync-labels.yml](.github/workflows/sync-labels.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page covers everything needed to run the repository's automation scripts locally: installing dependencies, configuring environment variables, invoking the two runnable scripts, and understanding the GitHub label definitions that drive the prompt review workflow.

For background on *what* the scripts do, see the [Automated Content Pipeline](#2) page. For workflow-level configuration (triggers, steps, CI secrets), see [GitHub Workflows](#5).

---

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Node.js | ≥ 18.0.0 | Required by `tsx` and all esbuild targets |
| pnpm | 9.15.9 | Pinned in `package.json` via `packageManager` field |
| CMS access | — | A valid `CMS_HOST` URL and `CMS_API_KEY` from the Payload CMS instance |

The `packageManager` field is set at [package.json:21]().

---

## Installation

Clone the repository and install dependencies using `pnpm`:

```sh
git clone https://github.com/YouMind-OpenLab/awesome-nano-banana-pro-prompts.git
cd awesome-nano-banana-pro-prompts
pnpm install
```

The lockfile at [pnpm-lock.yaml:1-10]() pins all transitive dependencies. The key runtime packages installed are:

| Package | Purpose |
|---|---|
| `node-fetch` | HTTP requests to the CMS API |
| `qs-esm` | Query string serialization for CMS filter parameters |
| `@octokit/rest` | GitHub API calls (posting comments, closing issues) |
| `dotenv` | Loading `.env` into `process.env` locally |
| `tsx` | Executes TypeScript files directly without a separate compile step |

---

## Environment Variables

Both scripts and both GitHub Actions workflows require two environment variables. Copy `.env.example` and fill in the values:

```sh
cp .env.example .env
```

The example file [.env.example:1-3]() defines:

| Variable | Description | Example |
|---|---|---|
| `CMS_HOST` | Base URL of the Payload CMS instance | `https://cms-assets.youmind.com` |
| `CMS_API_KEY` | API key used in the `Authorization` header for all CMS requests | `your-api-key-here` |

These are consumed by `scripts/utils/cms-client.ts` and `scripts/image-uploader.ts`. In GitHub Actions, they are injected as repository secrets (see [GitHub Workflows](#5)).

The `sync` script additionally requires two more variables that are provided automatically by GitHub Actions but must be set manually for local runs:

| Variable | Description |
|---|---|
| `GITHUB_TOKEN` | Personal access token with `issues: write` scope |
| `ISSUE_NUMBER` | The numeric ID of the GitHub issue to process |
| `ISSUE_BODY` | The raw body text of that issue |

---

## Running Scripts Locally

The two runnable npm scripts are defined in [package.json:6-9]():

**Diagram: npm script → TypeScript entry point mapping**

```mermaid
graph LR
    PKG["package.json\n'scripts'"]
    PKG -->|"generate"| GEN["scripts/generate-readme.ts\nmain()"]
    PKG -->|"sync"| SYNC["scripts/sync-approved-to-cms.ts\nmain()"]
    GEN -->|"reads"| ENV1[".env\nCMS_HOST\nCMS_API_KEY"]
    SYNC -->|"reads"| ENV2[".env\nCMS_HOST\nCMS_API_KEY\nGITHUB_TOKEN\nISSUE_NUMBER\nISSUE_BODY"]
```

Sources: [package.json:6-9](), [.env.example:1-3]()

### `generate` — Rebuild all README files

```sh
pnpm generate
```

Invokes `tsx scripts/generate-readme.ts`. Fetches all prompts and categories from the CMS, generates Markdown for all 16 supported locales, and writes the output files to the repository root. Requires only `CMS_HOST` and `CMS_API_KEY`.

### `sync` — Sync a single approved issue to the CMS

```sh
GITHUB_TOKEN=ghp_... ISSUE_NUMBER=42 ISSUE_BODY="$(cat issue_body.txt)" pnpm sync
```

Invokes `tsx scripts/sync-approved-to-cms.ts`. Parses the issue body, uploads any images, and creates or updates the prompt record in the CMS. Then posts a confirmation comment on the GitHub issue and closes it. All five environment variables must be present.

---

## Dependency Overview

**Diagram: script module → package dependency**

```mermaid
graph TD
    GEN["scripts/generate-readme.ts"]
    SYNC["scripts/sync-approved-to-cms.ts"]
    CMS["scripts/utils/cms-client.ts"]
    IMGUP["scripts/image-uploader.ts"]
    I18N["scripts/utils/i18n.ts"]
    MDGEN["scripts/utils/markdown-generator.ts"]

    GEN --> CMS
    GEN --> MDGEN
    MDGEN --> I18N
    MDGEN --> CMS
    SYNC --> CMS
    SYNC --> IMGUP

    CMS -->|"HTTP"| NODEFETCH["node-fetch"]
    CMS -->|"query serialization"| QS["qs-esm"]
    IMGUP -->|"HTTP"| NODEFETCH
    SYNC -->|"GitHub API"| OCTOKIT["@octokit/rest"]
    GEN -->|"env loading"| DOTENV["dotenv"]
    SYNC -->|"env loading"| DOTENV
```

Sources: [package.json:10-21](), [pnpm-lock.yaml:9-33]()

---

## GitHub Repository Labels

Labels are the mechanism that drives the CMS sync pipeline. When a maintainer applies the `approved` label to an issue that also carries `prompt-submission`, the `sync-approved-to-cms.yml` workflow fires.

All labels are declared in [.github/labels.yml:1-44]() and are synced to the repository via the `sync-labels.yml` workflow (see [GitHub Workflows](#5)).

### Label definitions

| Name | Color | Purpose |
|---|---|---|
| `approved` | `#65e00d` | Triggers the CMS sync pipeline for a prompt submission |
| `prompt-submission` | `#3f74ea` | Identifies issues created from the `submit-prompt.yml` template |
| `bug` | `#d73a4a` | Standard bug report label |
| `documentation` | `#0075ca` | Documentation improvement |
| `duplicate` | `#cfd3d7` | Issue already exists |
| `enhancement` | `#a2eeef` | New feature or request |
| `good first issue` | `#7057ff` | Suitable for new contributors |
| `help wanted` | `#008672` | Extra attention needed |
| `invalid` | `#e99695` | Issue does not seem valid |
| `question` | `#d876e3` | Requests further information |
| `wontfix` | `#ffffff` | Will not be addressed |

The two labels that matter to the automation are `approved` and `prompt-submission`. The `sync-approved-to-cms.yml` workflow checks for the presence of **both** labels before running the sync job. The `prompt-submission` label is applied automatically by the issue template at [.github/ISSUE_TEMPLATE/submit-prompt.yml:4]().

**Diagram: label state → workflow trigger**

```mermaid
stateDiagram-v2
    [*] --> "issue opened": "contributor submits\nsubmit-prompt.yml"
    "issue opened" --> "prompt-submission labeled": "applied automatically\nby issue template"
    "prompt-submission labeled" --> "approved labeled": "maintainer reviews\nand adds 'approved'"
    "approved labeled" --> "sync-approved-to-cms.yml triggered": "GitHub labeled event"
    "sync-approved-to-cms.yml triggered" --> "sync-approved-to-cms.ts runs": "pnpm install + npx tsx"
    "sync-approved-to-cms.ts runs" --> "CMS updated + issue closed": "createPrompt or updatePrompt"
```

Sources: [.github/labels.yml:1-7](), [.github/ISSUE_TEMPLATE/submit-prompt.yml:4](), [.github/workflows/sync-labels.yml:1-10]()

### Syncing labels to the repository

The label definitions in `.github/labels.yml` are the source of truth. Running the `sync-labels.yml` workflow (manually via `workflow_dispatch`, or automatically on push to `.github/labels.yml`) reads the YAML file and calls the GitHub REST API to either create new labels or update the color and description of existing ones.

The parsing logic in the workflow script handles the simple `- name: / color: / description:` array format used in [.github/labels.yml:1-44]() and strips surrounding quotes from values before sending them to the API.

Sources: [.github/workflows/sync-labels.yml:25-106](), [.github/labels.yml:1-44]()