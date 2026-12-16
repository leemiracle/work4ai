<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-nano-banana-pro-prompts · page 3 Contributing Prompts · fetched 2026-11-19 -->

# Contributing Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [README.md](README.md)
- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)
- [scripts/utils/image-uploader.ts](scripts/utils/image-uploader.ts)

</details>



This page explains the full lifecycle of a community prompt submission: how to fill out the issue template, what labels are involved, what automated processing occurs after approval, and where the prompt appears once published. For details on the automation scripts that run after approval, see [Automated Content Pipeline](#2) and specifically the [CMS Sync Pipeline](#2.2).

---

## Overview

Prompts are submitted via a structured GitHub Issue template. Once a maintainer applies the `approved` label, automation takes over: the issue body is parsed, images are uploaded to the CMS, a prompt record is created or updated, and the README files update within 4 hours.

**End-to-end flow diagram:**

```mermaid
sequenceDiagram
    actor Contributor
    participant "GitHub Issues" as GH
    participant "Maintainer" as Maintainer
    participant "sync-approved-to-cms.yml" as WF
    participant "sync-approved-to-cms.ts" as Script
    participant "image-uploader.ts" as Uploader
    participant "Payload CMS" as CMS
    participant "update-readme.yml" as ReadmeWF
    participant "README files" as README

    Contributor->>"GitHub Issues": Opens issue via submit-prompt.yml\n(auto-labeled: prompt-submission)
    Maintainer->>"GitHub Issues": Adds approved label
    "GitHub Issues"->>"sync-approved-to-cms.yml": issues labeled event fires
    "sync-approved-to-cms.yml"->>"sync-approved-to-cms.ts": runs with ISSUE_NUMBER, ISSUE_BODY
    "sync-approved-to-cms.ts"->>"sync-approved-to-cms.ts": parseIssue()
    "sync-approved-to-cms.ts"->>"image-uploader.ts": uploadImageToCMS() per URL
    "image-uploader.ts"->>"Payload CMS": POST /api/media
    "sync-approved-to-cms.ts"->>"Payload CMS": findPromptByGitHubIssue()
    "sync-approved-to-cms.ts"->>"Payload CMS": createPrompt() or updatePrompt()
    "sync-approved-to-cms.ts"->>"GitHub Issues": close issue + post comment
    Note over "update-readme.yml": runs every 4 hours
    "update-readme.yml"->>"README files": regenerates all 16 locale files
```

Sources: [.github/ISSUE_TEMPLATE/submit-prompt.yml:1-130](), [.github/workflows/sync-approved-to-cms.yml:1-59](), [scripts/sync-approved-to-cms.ts:116-246]()

---

## The Submission Form

Submissions use the issue template at [.github/ISSUE_TEMPLATE/submit-prompt.yml](), which GitHub renders as a structured form. The template automatically applies the `prompt-submission` label to every new issue created through it.

### Form Fields

| Field ID | Label in Form | Type | Required | Notes |
|---|---|---|---|---|
| `title` | Prompt Title | Input | ✅ | Max 80 characters |
| `prompt` | Prompt | Textarea | ✅ | Full prompt text |
| `description` | Description | Textarea | ✅ | What the prompt does and when to use it |
| `need_reference_images` | Need Reference Images | Dropdown | ❌ | Options: `"false"` or `"true"` |
| `image_urls` | Generated Image URLs | Textarea | ✅ | One URL per line; becomes `image_urls` in `IssueFields` |
| `author_name` | Original Author | Input | ✅ | Author name or nickname |
| `author_link` | Author Profile Link | Input | ❌ | Twitter/X profile or personal site URL |
| `source_link` | Source Link | Input | ❌ | Original tweet or post URL |
| `language` | Prompt Language | Dropdown | ✅ | 16 options; see language table below |
| `terms` | License Agreement | Checkboxes | ✅ | Two required confirmations (rights + CC BY 4.0) |

Sources: [.github/ISSUE_TEMPLATE/submit-prompt.yml:22-130]()

### Supported Languages

The `language` dropdown maps display names to locale codes via `LANGUAGE_MAP` in [scripts/sync-approved-to-cms.ts:36-53]():

| Display Name | Locale Code |
|---|---|
| English | `en` |
| Chinese (中文) | `zh` |
| Traditional Chinese (繁體中文) | `zh-TW` |
| Japanese (日本語) | `ja-JP` |
| Korean (한국어) | `ko-KR` |
| Thai (ไทย) | `th-TH` |
| Vietnamese (Tiếng Việt) | `vi-VN` |
| Hindi (हिन्दी) | `hi-IN` |
| Spanish (Español) | `es-ES` |
| Latin American Spanish (Español Latinoamérica) | `es-419` |
| German (Deutsch) | `de-DE` |
| French (Français) | `fr-FR` |
| Italian (Italiano) | `it-IT` |
| Brazilian Portuguese (Português do Brasil) | `pt-BR` |
| European Portuguese (Português) | `pt-PT` |
| Turkish (Türkçe) | `tr-TR` |

Sources: [scripts/sync-approved-to-cms.ts:36-53]()

### License Agreement

The form includes two required checkbox confirmations before submission is allowed:
- "I confirm I have the right to submit this content"
- "I agree to license it under CC BY 4.0"

All prompts in the collection are shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Sources: [.github/ISSUE_TEMPLATE/submit-prompt.yml:120-130]()

---

## Maintainer Review

After a contributor opens an issue, a maintainer reviews the submission. No automated check runs at this point. The maintainer manually evaluates the content and, if acceptable, applies the `approved` label.

**Label requirements for automation to fire:**

| Label | Source | Purpose |
|---|---|---|
| `prompt-submission` | Applied automatically by issue template | Identifies the issue type |
| `approved` | Applied manually by maintainer | Triggers the sync workflow |

The workflow condition in [.github/workflows/sync-approved-to-cms.yml:20-22]() requires **both** labels to be present:

```
github.event.label.name == 'approved'
AND
contains(join(github.event.issue.labels.*.name, ' '), 'prompt-submission')
```

This means applying `approved` to an issue that lacks `prompt-submission` is a no-op.

Sources: [.github/workflows/sync-approved-to-cms.yml:14-23]()

---

## Automated Processing After Approval

The following diagram maps each processing step to the function or code construct that implements it:

```mermaid
flowchart TD
    A["issues: labeled event\n(approved + prompt-submission)"] --> B["sync-approved-to-cms.yml\nJob: sync"]
    B --> C["npx tsx scripts/sync-approved-to-cms.ts"]
    C --> D["parseIssue(issueBody)\n→ IssueFields"]
    D --> E["cleanFieldValue()\nstrips _No response_ / empty strings"]
    E --> F["FIELD_NAME_MAP lookup\ngenerated_image_urls → image_urls\noriginal_author → author_name\nauthor_profile_link → author_link\nprompt_language → language"]
    F --> G["split image_urls by newline\nfilter http URLs"]
    G --> H["uploadImageToCMS(url)\nper image URL"]
    H --> I["POST /api/media\nreturns Media.id"]
    I --> J["findPromptByGitHubIssue(issueNumber)"]
    J --> K{"Prompt exists\nin CMS?"}
    K -- "No" --> L["createPrompt(promptData)"]
    K -- "Yes" --> M["updatePrompt(id, promptData)"]
    L --> N["close issue\npost confirmation comment"]
    M --> N
```

Sources: [scripts/sync-approved-to-cms.ts:116-246](), [.github/workflows/sync-approved-to-cms.yml:24-58]()

### Issue Parsing

`parseIssue()` ([scripts/sync-approved-to-cms.ts:71-114]()) splits the issue body on lines beginning with `### `. Each heading becomes a field key (lowercased, spaces replaced with `_`). The raw field names from the issue template do not always match the `IssueFields` interface keys, so `FIELD_NAME_MAP` ([scripts/sync-approved-to-cms.ts:27-33]()) translates them:

| Raw key from issue body | Mapped to `IssueFields` key |
|---|---|
| `generated_image_urls` | `image_urls` |
| `original_author` | `author_name` |
| `author_profile_link` | `author_link` |
| `prompt_language` | `language` |
| `need_reference_images_` | `need_reference_images` |

`cleanFieldValue()` ([scripts/sync-approved-to-cms.ts:62-69]()) removes GitHub's `_No response_` placeholder and trims whitespace, returning `undefined` for empty/skipped optional fields.

### Image Uploading

For each URL extracted from the `image_urls` field, `uploadImageToCMS()` in [scripts/utils/image-uploader.ts:12-56]() performs:

1. `fetch(imageUrl)` — downloads the image
2. Wraps it in `FormData` as a `Blob`
3. `POST /api/media` to the CMS with `Authorization: users API-Key <CMS_API_KEY>`
4. Returns the `Media` object containing the assigned `id`

If an individual image upload fails, the error is logged and processing continues for the remaining images. The returned media IDs are stored in `promptData.media` as a relation array.

Sources: [scripts/utils/image-uploader.ts:1-56]()

### CMS Record Creation / Update

The assembled `promptData` object (of type `Partial<Prompt>`) contains:

| Field | Value |
|---|---|
| `model` | `"nano-banana-pro"` (hardcoded) |
| `title` | From `fields.prompt_title` |
| `content` | From `fields.prompt` |
| `description` | From `fields.description` |
| `sourceMedia` | Original image URLs (string array) |
| `media` | Uploaded CMS media IDs (relation array) |
| `author.name` | From `fields.author_name` |
| `author.link` | From `fields.author_link` (omitted if empty) |
| `language` | Resolved via `LANGUAGE_MAP` |
| `sourcePublishedAt` | Issue `created_at` timestamp |
| `sourceMeta.github_issue` | Issue number string |
| `sourceLink` | From `fields.source_link` (omitted if empty) |
| `needReferenceImages` | Boolean parsed from `"true"`/`"false"` string |

`findPromptByGitHubIssue()` checks the CMS for an existing record with the same issue number. If found, `updatePrompt()` is called; otherwise `createPrompt()` is called.

Sources: [scripts/sync-approved-to-cms.ts:172-225]()

### Confirmation Comment

After the CMS write succeeds, the workflow posts a comment to the issue ([.github/workflows/sync-approved-to-cms.yml:49-58]()) and closes it if still open. The comment text is:

> 🎉 Congratulations! Your prompt has been approved and synced to CMS.
> ✅ It will appear in the README within 4 hours.
> 🌐 View on: youmind.com/nano-banana-pro-prompts

Sources: [.github/workflows/sync-approved-to-cms.yml:49-58](), [scripts/sync-approved-to-cms.ts:227-238]()

---

## Where the Prompt Appears

Once synced to the CMS, the prompt becomes visible through two channels:

| Channel | Timing | Notes |
|---|---|---|
| **YouMind Web Gallery** (`youmind.com/…/nano-banana-pro-prompts`) | Immediately after CMS write | Full search, filtering, one-click generation |
| **README files** (all 16 locale variants) | Within 4 hours | `update-readme.yml` runs on schedule every 4 hours and regenerates all README files from CMS data |

For full details on how README generation works, see [README Generation Pipeline](#2.1). For details on the web gallery and prompt metadata structure, see [Prompt Collection](#1.1).

Sources: [.github/workflows/sync-approved-to-cms.yml:57](), [README.md:29-38]()

---

