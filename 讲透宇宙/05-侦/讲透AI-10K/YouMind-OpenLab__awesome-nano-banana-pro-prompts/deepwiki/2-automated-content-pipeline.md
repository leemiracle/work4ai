<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-nano-banana-pro-prompts · page 2 Automated Content Pipeline · fetched 2026-11-19 -->

# Automated Content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [.github/workflows/update-readme.yml](.github/workflows/update-readme.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/generate-readme.ts](scripts/generate-readme.ts)
- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)
- [scripts/utils/image-uploader.ts](scripts/utils/image-uploader.ts)

</details>



This page describes the two automated flows that keep the repository's content synchronized: the **README generation pipeline** and the **CMS sync pipeline**. Both flows are driven by GitHub Actions workflows and TypeScript scripts under `scripts/`.

For details on how individual scripts work internally, see [Script Reference](#4). For the contributor-facing view of the submission process, see [Contributing Prompts](#3).

---

## Overview

The repository never requires hand-editing of README files or manual CMS data entry. Two independent pipelines handle these concerns:

| Pipeline | Trigger | Entry Script | Output |
|---|---|---|---|
| README generation | Schedule (every 4 h), push to `scripts/**`, or manual | `scripts/generate-readme.ts` | `README.md` + 15 localized variants |
| CMS sync | `approved` label added to a `prompt-submission` issue | `scripts/sync-approved-to-cms.ts` | New/updated prompt record in Payload CMS |

Both pipelines share the same CMS as their source of truth. The CMS sync pipeline writes data **into** the CMS; the README generation pipeline reads data **out of** it.

Sources: [.github/workflows/update-readme.yml:1-49](), [.github/workflows/sync-approved-to-cms.yml:1-59](), [scripts/generate-readme.ts:1-57](), [scripts/sync-approved-to-cms.ts:1-246]()

---

## Pipeline Topology

**Diagram: End-to-End Automation Flow (code entities)**

```mermaid
graph TD
    subgraph "GitHub Actions"
        WF1[".github/workflows/update-readme.yml"]
        WF2[".github/workflows/sync-approved-to-cms.yml"]
    end

    subgraph "scripts/"
        GEN["generate-readme.ts\n(main)"]
        SYNC["sync-approved-to-cms.ts\n(main)"]
        IMG["utils/image-uploader.ts\n(uploadImageToCMS)"]
        CMS_C["utils/cms-client.ts\n(fetchAllPrompts, createPrompt, updatePrompt)"]
        MDGEN["utils/markdown-generator.ts\n(generateMarkdown)"]
        I18N["utils/i18n.ts\n(t)"]
    end

    subgraph "External"
        CMS["Payload CMS\n(CMS_HOST/api/...)"]
        GH_ISSUES["GitHub Issues"]
        REPO["README*.md files\n(16 locales)"]
    end

    WF1 -->|"npx tsx"| GEN
    WF2 -->|"npx tsx"| SYNC

    GEN --> CMS_C
    GEN --> MDGEN
    MDGEN --> I18N
    CMS_C -->|"GET /api/prompts"| CMS
    GEN -->|"fs.writeFileSync"| REPO

    SYNC --> IMG
    SYNC --> CMS_C
    IMG -->|"POST /api/media"| CMS
    CMS_C -->|"POST/PUT /api/prompts"| CMS
    SYNC -->|"close + comment"| GH_ISSUES
```

Sources: [scripts/generate-readme.ts:1-12](), [scripts/sync-approved-to-cms.ts:1-6](), [scripts/utils/image-uploader.ts:32-38]()

---

## README Generation Pipeline

The `update-readme.yml` workflow runs `scripts/generate-readme.ts` and commits the resulting files back to the repository.

### Triggers

```
Schedule : cron '0 */4 * * *'   (every 4 hours)
Push     : branches=[main], paths=['scripts/**', '.github/workflows/update-readme.yml']
Manual   : workflow_dispatch
```

[.github/workflows/update-readme.yml:3-11]()

### Workflow Steps

| Step | Detail |
|---|---|
| Checkout | `actions/checkout@v4` with write token |
| Setup pnpm + Node | pnpm v9, Node 20 |
| `pnpm install --frozen-lockfile` | Installs dependencies |
| `npx tsx scripts/generate-readme.ts` | Runs the generation script |
| Commit & push | Stages `README*.md`, commits with `[skip ci]`, pushes |

[.github/workflows/update-readme.yml:17-48]()

### Environment Variables

| Variable | Source |
|---|---|
| `CMS_HOST` | Repository secret |
| `CMS_API_KEY` | Repository secret |

### Script Execution Flow

The `main()` function in `scripts/generate-readme.ts` iterates over every entry in `SUPPORTED_LANGUAGES` (imported from `markdown-generator.ts`) and, for each language:

1. Calls `fetchPromptCategories(lang.code)` → retrieves category tree from CMS
2. Calls `fetchAllPrompts(lang.code, allCategories)` → retrieves all prompts for that locale
3. Calls `sortPrompts(prompts, total)` → splits into `featured` and regular arrays
4. Calls `generateMarkdown({ ...sorted, categories }, total, lang.code)` → produces Markdown string
5. Writes the Markdown to `lang.readmeFileName` via `fs.writeFileSync`

[scripts/generate-readme.ts:13-55]()

**Diagram: generate-readme.ts execution — function call sequence**

```mermaid
sequenceDiagram
    participant "main()" as MAIN
    participant "cms-client.ts" as CMS
    participant "markdown-generator.ts" as MDGEN
    participant "i18n.ts" as I18N
    participant "fs (disk)" as FS

    loop "for each lang in SUPPORTED_LANGUAGES"
        MAIN->>"cms-client.ts": fetchPromptCategories(lang.code)
        "cms-client.ts"-->>MAIN: "{ allCategories }"
        MAIN->>"cms-client.ts": fetchAllPrompts(lang.code, allCategories)
        "cms-client.ts"-->>MAIN: "{ docs: prompts, total }"
        MAIN->>"cms-client.ts": sortPrompts(prompts, total)
        "cms-client.ts"-->>MAIN: "{ featured, regular, stats }"
        MAIN->>"markdown-generator.ts": generateMarkdown(sorted, total, lang.code)
        "markdown-generator.ts"->>"i18n.ts": "t(key, lang.code)"
        "i18n.ts"-->>"markdown-generator.ts": "translated string"
        "markdown-generator.ts"-->>MAIN: "markdown string"
        MAIN->>"fs (disk)": writeFileSync(lang.readmeFileName, markdown)
    end
```

Sources: [scripts/generate-readme.ts:13-55](), [.github/workflows/update-readme.yml:36-48]()

---

## CMS Sync Pipeline

The `sync-approved-to-cms.yml` workflow fires when the `approved` label is applied to an issue that already carries the `prompt-submission` label. It parses the issue body, uploads any referenced images, and creates or updates a prompt record in the CMS.

### Trigger Condition

The workflow uses an `issues: [labeled]` event with a guard condition:

```
github.event.label.name == 'approved'
AND
contains(join(github.event.issue.labels.*.name, ' '), 'prompt-submission')
```

Both labels must be present; adding `approved` to a non-submission issue is a no-op.

[.github/workflows/sync-approved-to-cms.yml:4-22]()

### Workflow Steps

| Step | Detail |
|---|---|
| Checkout | `actions/checkout@v4` |
| Setup pnpm + Node | pnpm v9, Node 20 |
| `pnpm install --frozen-lockfile` | Installs dependencies |
| `npx tsx scripts/sync-approved-to-cms.ts` | Parses issue and writes to CMS |
| Post confirmation comment | `actions/github-script@v7` posts a success comment on the issue |

[.github/workflows/sync-approved-to-cms.yml:24-59]()

### Environment Variables

| Variable | Source | Used by |
|---|---|---|
| `CMS_HOST` | Repository secret | `cms-client.ts`, `image-uploader.ts` |
| `CMS_API_KEY` | Repository secret | `cms-client.ts`, `image-uploader.ts` |
| `GITHUB_TOKEN` | Provided by Actions | `sync-approved-to-cms.ts` (Octokit) |
| `GITHUB_REPOSITORY` | `github.repository` context | `sync-approved-to-cms.ts` |
| `ISSUE_NUMBER` | `github.event.issue.number` | `sync-approved-to-cms.ts` |
| `ISSUE_BODY` | `github.event.issue.body` | `sync-approved-to-cms.ts` |

[.github/workflows/sync-approved-to-cms.yml:40-47]()

### Script Execution Flow

**Diagram: sync-approved-to-cms.ts — main() execution**

```mermaid
flowchart TD
    A["main()"]
    B["octokit.issues.get(ISSUE_NUMBER)"]
    C{"has 'prompt-submission' label?"}
    D["exit 0 (skip)"]
    E["parseIssue(ISSUE_BODY)\n→ IssueFields"]
    F["extract image URLs from\nfields.image_urls"]
    G["uploadImageToCMS(url)\nper image URL\n(image-uploader.ts)"]
    H["findPromptByGitHubIssue(issueNumber)\n(cms-client.ts)"]
    I{"existing prompt?"}
    J["updatePrompt(id, promptData)\n(cms-client.ts)"]
    K["createPrompt(promptData)\n(cms-client.ts)"]
    L["octokit.issues.update(state=closed)"]
    M["github-script: createComment (workflow)"]

    A --> B
    B --> C
    C -->|"no"| D
    C -->|"yes"| E
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|"yes"| J
    I -->|"no"| K
    J --> L
    K --> L
    L --> M
```

Sources: [scripts/sync-approved-to-cms.ts:116-246](), [.github/workflows/sync-approved-to-cms.yml:49-58]()

### Issue Body Parsing

`parseIssue()` in `scripts/sync-approved-to-cms.ts` reads the GitHub issue body line by line, splitting on `### ` headings (the format produced by `submit-prompt.yml`). Each heading becomes a field key (lowercased, spaces replaced with `_`).

[scripts/sync-approved-to-cms.ts:71-114]()

`FIELD_NAME_MAP` normalizes alternate field names produced by different versions of the issue template:

| Raw key | Normalized to |
|---|---|
| `generated_image_urls` | `image_urls` |
| `original_author` | `author_name` |
| `author_profile_link` | `author_link` |
| `prompt_language` | `language` |
| `need_reference_images_` | `need_reference_images` |

[scripts/sync-approved-to-cms.ts:27-33]()

`cleanFieldValue()` strips GitHub's `_No response_` placeholder and trims whitespace, returning `undefined` for empty fields.

[scripts/sync-approved-to-cms.ts:62-69]()

### Image Upload

For each URL found in `fields.image_urls`, `uploadImageToCMS()` from `scripts/utils/image-uploader.ts`:

1. Downloads the image via `fetch(imageUrl)`
2. Constructs a `FormData` payload with the image `Blob`
3. `POST`s to `${CMS_HOST}/api/media` with `Authorization: users API-Key ${CMS_API_KEY}`
4. Returns the `Media` object; its `.id` is stored in `uploadedMediaIds`

Upload failures are caught and logged per-image; remaining images continue to be processed.

[scripts/utils/image-uploader.ts:12-56]()

### Prompt Record

After image uploads, the script assembles a `Partial<Prompt>` object and either calls `createPrompt()` or `updatePrompt()` depending on whether `findPromptByGitHubIssue()` returns an existing record. The `sourceMeta.github_issue` field is always set to the issue number, which is how `findPromptByGitHubIssue` identifies duplicates.

[scripts/sync-approved-to-cms.ts:172-225]()

### Confirmation Comment

After the CMS write succeeds, the workflow's final step posts a comment on the issue via `actions/github-script@v7`, confirming the sync and noting that the README will reflect the new prompt within 4 hours (the schedule interval of `update-readme.yml`).

[.github/workflows/sync-approved-to-cms.yml:49-58]()

---

## Shared Infrastructure

Both pipelines depend on the same two repository secrets and the same `pnpm`-managed dependency tree defined in `package.json`.

| npm script | Maps to |
|---|---|
| `generate` | `tsx scripts/generate-readme.ts` |
| `sync` | `tsx scripts/sync-approved-to-cms.ts` |

[package.json:6-9]()

The TypeScript runtime used in both workflows is `tsx` (via `npx tsx`), which transpiles and executes `.ts` files without a separate compilation step.

Sources: [package.json:1-22](), [.github/workflows/update-readme.yml:40](), [.github/workflows/sync-approved-to-cms.yml:47]()

---

