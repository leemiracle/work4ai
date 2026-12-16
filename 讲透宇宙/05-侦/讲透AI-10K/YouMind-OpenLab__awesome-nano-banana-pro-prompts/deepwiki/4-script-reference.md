<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-nano-banana-pro-prompts · page 4 Script Reference · fetched 2026-11-19 -->

# Script Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/generate-readme.ts](scripts/generate-readme.ts)
- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)
- [scripts/utils/image-uploader.ts](scripts/utils/image-uploader.ts)

</details>



This section documents the TypeScript scripts in the `scripts/` directory: their purpose, how they are invoked, and how the modules relate to each other. These scripts power the two automated pipelines described in the [Automated Content Pipeline](#2) section.

This page covers the `scripts/` directory layout and the two runnable entry points. For full API documentation of each module, see the sub-pages: [cms-client.ts](#4.1), [markdown-generator.ts](#4.2), [i18n.ts](#4.3), and [sync-approved-to-cms.ts / image-uploader.ts](#4.4).

For the GitHub Actions workflows that invoke these scripts in CI, see [GitHub Workflows](#5).

---

## Directory Layout

| File | Role |
|---|---|
| `scripts/generate-readme.ts` | Entry point: generates all 16 localized README files |
| `scripts/sync-approved-to-cms.ts` | Entry point: syncs an approved GitHub issue to the CMS |
| `scripts/utils/cms-client.ts` | CMS API wrapper (fetch, create, update prompts and categories) |
| `scripts/utils/markdown-generator.ts` | Builds Markdown output per locale |
| `scripts/utils/i18n.ts` | 16-language string catalog and `t()` translation function |
| `scripts/utils/image-uploader.ts` | Downloads an image URL and uploads it to the CMS media endpoint |

Sources: [scripts/generate-readme.ts:1-12](), [scripts/sync-approved-to-cms.ts:1-5](), [scripts/utils/image-uploader.ts:1-5]()

---

## Runnable npm Scripts

Both entry points are registered in `package.json` and executed with `tsx`, which runs TypeScript directly without a separate compilation step.

[package.json:6-9]()

| npm script | Command | Entry point |
|---|---|---|
| `generate` | `tsx scripts/generate-readme.ts` | [scripts/generate-readme.ts]() |
| `sync` | `tsx scripts/sync-approved-to-cms.ts` | [scripts/sync-approved-to-cms.ts]() |

Both scripts load environment variables via `dotenv/config` at startup and require `CMS_HOST` and `CMS_API_KEY` to be set. The `sync` script additionally requires `GITHUB_TOKEN`, `ISSUE_NUMBER`, and `ISSUE_BODY`. See [Configuration and Setup](#6) for details.

Sources: [package.json:1-22](), [scripts/generate-readme.ts:1](), [scripts/sync-approved-to-cms.ts:1]()

---

## Module Dependency Map

The diagram below maps script module names to their actual file paths and the key exported symbols each module provides.

**Figure: Script module dependencies and exported symbols**

```mermaid
graph TD
    GEN["scripts/generate-readme.ts\nmain()"]
    SYNC["scripts/sync-approved-to-cms.ts\nmain()"]

    CMS["scripts/utils/cms-client.ts\nfetchAllPrompts\nfetchPromptCategories\nsortPrompts\ncreatePrompt\nupdatePrompt\nfindPromptByGitHubIssue"]

    MDGEN["scripts/utils/markdown-generator.ts\ngenerateMarkdown\nSUPPORTED_LANGUAGES"]

    I18N["scripts/utils/i18n.ts\nt()\nTranslation\nI18N"]

    IMGUP["scripts/utils/image-uploader.ts\nuploadImageToCMS"]

    GEN -->|"fetchAllPrompts\nfetchPromptCategories\nsortPrompts"| CMS
    GEN -->|"generateMarkdown\nSUPPORTED_LANGUAGES"| MDGEN
    MDGEN -->|"t()"| I18N
    MDGEN -->|"Prompt\nPromptCategory"| CMS
    SYNC -->|"createPrompt\nupdatePrompt\nfindPromptByGitHubIssue"| CMS
    SYNC -->|"uploadImageToCMS"| IMGUP
    IMGUP -->|"Media"| CMS
```

Sources: [scripts/generate-readme.ts:1-12](), [scripts/sync-approved-to-cms.ts:1-5](), [scripts/utils/image-uploader.ts:1-2]()

---

## Entry Point: `generate` Script

[scripts/generate-readme.ts:13-57]()

The `main()` function in `generate-readme.ts` iterates over every locale in `SUPPORTED_LANGUAGES` (exported from `markdown-generator.ts`). For each locale it:

1. Calls `fetchPromptCategories(lang.code)` to retrieve the category tree.
2. Calls `fetchAllPrompts(lang.code, allCategories)` to retrieve all prompts for that locale.
3. Calls `sortPrompts(prompts, total)` to split results into featured and regular sets.
4. Calls `generateMarkdown(...)` to produce the Markdown string.
5. Writes the result to `lang.readmeFileName` with `fs.writeFileSync`.

Each locale produces one output file (e.g., `README.md` for English, `README_ja-JP.md` for Japanese).

Sources: [scripts/generate-readme.ts:13-57]()

---

## Entry Point: `sync` Script

[scripts/sync-approved-to-cms.ts:116-246]()

The `main()` function in `sync-approved-to-cms.ts` processes a single approved GitHub issue. Its steps are:

1. Reads `ISSUE_NUMBER` and `ISSUE_BODY` from environment variables.
2. Fetches the issue via Octokit to verify the `prompt-submission` label is present.
3. Calls `parseIssue(issueBody)` to extract structured `IssueFields` from the Markdown issue body.
4. Iterates over image URLs and calls `uploadImageToCMS(url)` for each one.
5. Calls `findPromptByGitHubIssue(issueNumber)` to check if a CMS record already exists.
6. Calls either `createPrompt(promptData)` or `updatePrompt(id, promptData)` accordingly.
7. Closes the GitHub issue via Octokit if it is still open.

Sources: [scripts/sync-approved-to-cms.ts:116-246]()

---

## Pipeline Assignment

**Figure: Which entry point belongs to which automated pipeline**

```mermaid
flowchart LR
    subgraph "update-readme.yml"
        WF1["schedule / push trigger"]
        WF1 --> GEN["generate\nnpm script\n→ generate-readme.ts"]
    end

    subgraph "sync-approved-to-cms.yml"
        WF2["issue labeled: approved"]
        WF2 --> SYNC["sync\nnpm script\n→ sync-approved-to-cms.ts"]
    end

    GEN --> CMS_READ["CMS (read)\nfetchAllPrompts\nfetchPromptCategories"]
    GEN --> FILES["README files ×16"]
    SYNC --> CMS_WRITE["CMS (write)\ncreatePrompt\nupdatePrompt"]
    SYNC --> MEDIA["CMS media\nPOST /api/media"]
```

Sources: [package.json:6-9](), [scripts/generate-readme.ts:1-12](), [scripts/sync-approved-to-cms.ts:1-10]()

---

## Sub-pages

| Page | Module(s) covered |
|---|---|
| [cms-client.ts](#4.1) | `scripts/utils/cms-client.ts` — all interfaces and exported functions |
| [markdown-generator.ts](#4.2) | `scripts/utils/markdown-generator.ts` — `SUPPORTED_LANGUAGES`, `generateMarkdown`, section builders |
| [i18n.ts](#4.3) | `scripts/utils/i18n.ts` — `Translation` interface, `I18N` map, `t()` function and fallback logic |
| [sync-approved-to-cms.ts and image-uploader.ts](#4.4) | `scripts/sync-approved-to-cms.ts` + `scripts/utils/image-uploader.ts` — `IssueFields`, `parseIssue`, `uploadImageToCMS` |

---

