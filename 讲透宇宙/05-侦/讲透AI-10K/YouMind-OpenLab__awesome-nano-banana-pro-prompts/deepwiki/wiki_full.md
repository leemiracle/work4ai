# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [public/images/nano-banana-pro-prompts-cover-en.png](public/images/nano-banana-pro-prompts-cover-en.png)
- [public/images/nano-banana-pro-prompts-cover-zh.png](public/images/nano-banana-pro-prompts-cover-zh.png)

</details>



This page describes the purpose, structure, and major systems of the `YouMind-OpenLab/awesome-nano-banana-pro-prompts` repository. It covers what the collection is, the external services it connects to, and how its automation layer keeps everything in sync.

For a detailed description of the prompt collection itself (taxonomy, metadata fields, Raycast arguments), see [Prompt Collection](#1.1).
For details on the 16-language README files, see [Multilingual READMEs](#1.2).
For the full automation pipeline documentation, see [Automated Content Pipeline](#2).

---

## What This Repository Is

`awesome-nano-banana-pro-prompts` is a community-curated collection of image generation prompts for **Nano Banana Pro**, Google's multimodal AI model. It serves as both a GitHub-native browsable list and the source of truth for a wider content platform.

The repository's primary artifacts are auto-generated Markdown files (`README.md` and 15 localized variants). These files are **not hand-edited**; they are produced by a TypeScript script that reads from an external Payload CMS instance. Contributors submit prompts via GitHub Issues, which flow through an approval and sync pipeline before appearing in the README files and the web gallery.

Sources: [README.md:1-15](), [package.json:1-22]()

---

## Key Systems and Their Roles

| System | Role |
|--------|------|
| **GitHub Repository** | Hosts README files (×16 languages), GitHub Issue templates, and automation workflows |
| **Payload CMS** (`cms-assets.youmind.com`) | Authoritative data store for all prompt records and media assets |
| **YouMind Web Gallery** (`youmind.com/*/nano-banana-pro-prompts`) | End-user browsing interface with search, filtering, and one-click AI generation |
| **Nano Banana Pro** | Google AI model that the prompts target |
| **Agent Skill** (`nano-banana-pro-prompts-recommend-skill`) | Separate GitHub project that provides AI-powered prompt recommendations linked to the gallery |
| **Raycast Snippets** | Local tool that supports dynamic argument injection in compatible prompts |
| **GitHub Actions** | Three workflows that automate README generation and CMS synchronization |

Sources: [README.md:2-50]()

---

## Platform Topology

**Diagram: Overall Platform Topology (`awesome-nano-banana-pro-prompts`)**

```mermaid
graph TD
    subgraph "Community"
        CONTRIB["Community Contributors (Twitter/X)"]
    end

    subgraph "GitHub (YouMind-OpenLab/awesome-nano-banana-pro-prompts)"
        ISSUES["GitHub Issues\nsubmit-prompt.yml template"]
        REPO["Repository\nREADME.md × 16 languages"]
        GHA_SYNC[".github/workflows/sync-approved-to-cms.yml\nTriggered on 'approved' label"]
        GHA_README[".github/workflows/update-readme.yml\nRuns every 4 hours or on push"]
    end

    subgraph "scripts/ (TypeScript)"
        SYNC_SCRIPT["scripts/sync-approved-to-cms.ts\nparseIssue → createPrompt / updatePrompt"]
        GEN_SCRIPT["scripts/generate-readme.ts\nIterates SUPPORTED_LANGUAGES"]
        CMS_CLIENT["scripts/utils/cms-client.ts\nfetchAllPrompts, fetchPromptCategories"]
        MD_GEN["scripts/utils/markdown-generator.ts\ngenerateMarkdown"]
        I18N["scripts/utils/i18n.ts\nt() — 16-locale string catalog"]
        IMG_UP["scripts/utils/image-uploader.ts\nuploadImageToCMS"]
    end

    subgraph "External Services"
        CMS["Payload CMS\ncms-assets.youmind.com"]
        WG["YouMind Web Gallery\nyoumind.com/locale/nano-banana-pro-prompts"]
        NBP["Nano Banana Pro\nGoogle AI Model"]
        RC["Raycast Snippets\ndynamic arg substitution"]
        AS["nano-banana-pro-prompts-recommend-skill\nAgent Skill"]
    end

    USER["End User"]

    CONTRIB -->|"opens Issue via submit-prompt.yml"| ISSUES
    ISSUES -->|"maintainer adds 'approved' label"| GHA_SYNC
    GHA_SYNC --> SYNC_SCRIPT
    SYNC_SCRIPT --> IMG_UP
    SYNC_SCRIPT --> CMS_CLIENT
    IMG_UP -->|"POST /api/media"| CMS
    CMS_CLIENT --> CMS

    GHA_README --> GEN_SCRIPT
    GEN_SCRIPT --> CMS_CLIENT
    CMS_CLIENT -->|"fetchAllPrompts, fetchPromptCategories"| CMS
    GEN_SCRIPT --> MD_GEN
    MD_GEN --> I18N
    GEN_SCRIPT -->|"writes README files"| REPO

    CMS -->|"images embedded in"| REPO
    CMS -->|"prompt data + images"| WG
    REPO -->|"content sync"| WG

    USER -->|"browse"| REPO
    USER -->|"browse + search + generate"| WG
    WG -->|"one-click generate"| NBP
    RC -->|"dynamic arg injection"| NBP
    AS -->|"recommends prompts via"| WG
```

Sources: [README.md:2-50](), [package.json:6-8]()

---

## Collection Scale

As reflected in the generated README statistics block:

| Metric | Value |
|--------|-------|
| Total Prompts | ~9,896 |
| Featured Prompts | 9 |
| Languages (README variants) | 16 |
| Prompt Categories (axes) | 3 (Use Cases, Style, Subjects) |

The README displays only a capped subset of regular prompts. The full collection is accessible through the web gallery at `youmind.com`.

Sources: [README.md:132-143]()

---

## Two Automation Flows

There are exactly two automation flows that keep content current:

**Diagram: Automation Flows and Their Entry Points**

```mermaid
flowchart TD
    subgraph "Flow 1: README Generation"
        T1["Push to main\n(scripts/** changed)"]
        T2["Schedule: every 4 hours"]
        T3["workflow_dispatch"]
        WF1[".github/workflows/update-readme.yml"]
        MAIN["scripts/generate-readme.ts\nmain()"]
        CMS1["scripts/utils/cms-client.ts\nfetchAllPrompts()\nfetchPromptCategories()"]
        MDGEN["scripts/utils/markdown-generator.ts\ngenerateMarkdown()"]
        I18N["scripts/utils/i18n.ts\nt()"]
        OUT["README.md\nREADME_zh.md\n... (16 total)"]
        T1 --> WF1
        T2 --> WF1
        T3 --> WF1
        WF1 -->|"npx tsx"| MAIN
        MAIN --> CMS1
        MAIN --> MDGEN
        MDGEN --> I18N
        MAIN --> OUT
    end

    subgraph "Flow 2: CMS Sync"
        T4["Issue labeled 'approved'\n+ 'prompt-submission'"]
        WF2[".github/workflows/sync-approved-to-cms.yml"]
        SYNC["scripts/sync-approved-to-cms.ts\nmain()"]
        PARSE["parseIssue()\nIssueFields"]
        UPLOAD["scripts/utils/image-uploader.ts\nuploadImageToCMS()"]
        CMS2["scripts/utils/cms-client.ts\ncreatePrompt() / updatePrompt()"]
        CMSSVC["Payload CMS\ncms-assets.youmind.com"]
        T4 --> WF2
        WF2 -->|"npx tsx"| SYNC
        SYNC --> PARSE
        SYNC --> UPLOAD
        SYNC --> CMS2
        UPLOAD -->|"POST /api/media"| CMSSVC
        CMS2 --> CMSSVC
    end
```

Sources: [package.json:6-8]()

---

## Repository Structure at a Glance

```
awesome-nano-banana-pro-prompts/
├── README.md                        # Primary (English) generated README
├── README_zh.md                     # Localized variant (Simplified Chinese)
├── README_*.md                      # 14 additional locale variants
├── public/
│   └── images/                      # Cover images per locale (e.g. nano-banana-pro-prompts-cover-en.png)
├── scripts/
│   ├── generate-readme.ts           # Entry point: Flow 1
│   ├── sync-approved-to-cms.ts      # Entry point: Flow 2
│   └── utils/
│       ├── cms-client.ts            # CMS API wrapper (reads + writes)
│       ├── markdown-generator.ts    # Assembles per-locale Markdown
│       ├── i18n.ts                  # 16-locale translation map + t()
│       └── image-uploader.ts        # Downloads and re-uploads images to CMS
├── .github/
│   ├── workflows/
│   │   ├── update-readme.yml        # Flow 1 workflow
│   │   ├── sync-approved-to-cms.yml # Flow 2 workflow
│   │   └── sync-labels.yml          # Label management workflow
│   ├── ISSUE_TEMPLATE/
│   │   └── submit-prompt.yml        # Structured prompt submission form
│   └── labels.yml                   # Canonical label definitions
└── package.json                     # npm scripts: "generate" and "sync"
```

Sources: [package.json:1-22](), [README.md:1-20]()

---

## GitHub Actions Workflows Summary

| Workflow File | Trigger | Invokes | Output |
|---|---|---|---|
| `update-readme.yml` | Push to `scripts/**`, schedule (4h), manual | `scripts/generate-readme.ts` | Commits updated `README*.md` files |
| `sync-approved-to-cms.yml` | Issue labeled `approved` (requires `prompt-submission`) | `scripts/sync-approved-to-cms.ts` | Creates/updates CMS record; closes issue with comment |
| `sync-labels.yml` | Push to `.github/labels.yml`, manual | GitHub Script (inline) | Syncs repository labels from `labels.yml` |

Required environment variables for the automation scripts:

| Variable | Used By | Purpose |
|---|---|---|
| `CMS_HOST` | `cms-client.ts`, `image-uploader.ts` | Base URL of the Payload CMS instance |
| `CMS_API_KEY` | `cms-client.ts`, `image-uploader.ts` | API key for authenticating CMS requests |
| `GITHUB_TOKEN` | `sync-approved-to-cms.ts` | Posts confirmation comment and closes the issue |
| `ISSUE_NUMBER` | `sync-approved-to-cms.ts` | Identifies the GitHub Issue being processed |
| `ISSUE_BODY` | `sync-approved-to-cms.ts` | Raw issue body passed to `parseIssue()` |

Sources: [package.json:6-8]()

---

# Page: Prompt Collection

# Prompt Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_fr-FR.md](README_fr-FR.md)
- [README_it-IT.md](README_it-IT.md)
- [README_pt-BR.md](README_pt-BR.md)
- [README_pt-PT.md](README_pt-PT.md)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)

</details>



This page describes the structure of individual prompt entries — their metadata fields, content formats, and category classification — and the surfaces through which users discover and use them. For details on how these prompts are submitted and ingested into the CMS, see [CMS Sync Pipeline](#2.2). For how the README files that render this content are generated, see [README Generation Pipeline](#2.1).

---

## What a Prompt Entry Represents

Each item in the collection is a single image-generation instruction intended for Google's Nano Banana Pro model. Entries are authored by community members, stored in Payload CMS, and surfaced through the GitHub README files and the YouMind web gallery.

A prompt entry may be:
- A short plain-text instruction
- A multi-section markdown document with subject, environment, camera, and negative-prompt headers
- A JSON object with explicit `prompt`, `style`, `camera`, `details`, and `mood` keys
- A parameterized template using Raycast argument syntax for dynamic substitution

Sources: [README.md:150-643]()

---

## Prompt Metadata Fields

The canonical shape of a prompt is defined by the `Prompt` interface in the CMS client.

| Field | Type | Description |
|---|---|---|
| `id` | `number` | Unique CMS identifier; used in web gallery deep links (`?id=...`) |
| `model` | `string` | Always `"nano-banana-pro"` for this collection |
| `title` | `string` | Short display name |
| `description` | `string` | Human-readable explanation of what the prompt does |
| `content` | `string` | The raw prompt text sent to the model |
| `translatedContent` | `string` | Locale-specific translation of `content`, if available |
| `language` | `string` | ISO tag of the original submission language (e.g. `zh`, `en`, `ja`) |
| `author.name` | `string` | Credit name |
| `author.link` | `string` | Link to author profile (usually Twitter/X) |
| `sourceLink` | `string` | URL of the original community post |
| `sourcePublishedAt` | `string` | ISO 8601 date of original publication |
| `sourceMedia` | `string[]` | URLs of example output images hosted on CMS |
| `media` | `Media[]` | Full CMS `Media` objects (resolved when `depth ≥ 1`) |
| `featured` | `boolean` | Whether the prompt is hand-picked for the featured section |
| `sort` | `number` | Manual ordering override within non-featured results |
| `needReferenceImages` | `boolean` | Indicates the prompt requires the user to supply input images |
| `imageCategories` | object | Classification on three axes: `useCases`, `styles`, `subjects` |
| `sourceMeta` | `Record<string, any>` | Arbitrary metadata; `sourceMeta.github_issue` stores the originating issue number |

Sources: [scripts/utils/cms-client.ts:104-133]()

---

## Prompt Content Formats

The `content` field is free-form text. In practice three patterns appear in the collection.

**Plain text** — a single prose block:
```
Generate a map of Germany in watercolor style, on which all federal states are labeled in ballpoint pen.
```

**Markdown-structured** — uses `###` headers to organize complex multi-variable scenes (common for photorealistic prompts):
```
### Scene
Mirror selfie in an otaku-style computer corner, blue color tone.

### Subject
* Gender expression: female
...

### Camera
* Mode: smartphone rear camera shooting via the mirror
...

### Negative prompts
* Any appearance of pink/magenta anywhere
```

**JSON-structured** — passes explicit keys to drive model behavior:
```json
{
  "prompt": "Aesthetic mirror selfie...",
  "style": "photorealistic, candid, lifestyle",
  "camera": { "type": "smartphone front camera", ... },
  "details": [...],
  "mood": "calm, intimate, casual",
  "resolution": "high"
}
```

**Parameterized (Raycast)** — uses `{argument name="..." default="..."}` tokens:
```
A wide quote card featuring a famous person...
"{argument name="famous_quote" default="Stay Hungry, Stay Foolish"}"
—{argument name="author" default="Steve Jobs"}
```

The `cleanPromptContent` function in `markdown-generator.ts` strips surrounding code-block markers from `content` before embedding it in the README.

Sources: [README.md:160-640](), [scripts/utils/cms-client.ts:104-133]()

---

## Three-Axis Category Taxonomy

Every prompt can be tagged on up to three independent category axes. These correspond to the three keys inside `Prompt.imageCategories` and to the three top-level parent categories in the CMS (`use-cases`, `style`, `subjects`).

**Taxonomy of categories**

```mermaid
graph TD
  ROOT["imageCategories (Prompt field)"]
  ROOT --> UC["useCases (parent slug: use-cases)"]
  ROOT --> ST["styles (parent slug: style)"]
  ROOT --> SB["subjects (parent slug: subjects)"]

  UC --> UC1["profile-avatar"]
  UC --> UC2["social-media-post"]
  UC --> UC3["infographic-edu-visual"]
  UC --> UC4["youtube-thumbnail"]
  UC --> UC5["comic-storyboard"]
  UC --> UC6["product-marketing"]
  UC --> UC7["ecommerce-main-image"]
  UC --> UC8["game-asset"]
  UC --> UC9["poster-flyer"]
  UC --> UC10["app-web-design"]

  ST --> ST1["photography"]
  ST --> ST2["cinematic-film-still"]
  ST --> ST3["anime-manga"]
  ST --> ST4["illustration"]
  ST --> ST5["sketch-line-art"]
  ST --> ST6["3d-render"]
  ST --> ST7["pixel-art"]
  ST --> ST8["oil-painting"]
  ST --> ST9["watercolor"]
  ST --> ST10["cyberpunk-sci-fi"]

  SB --> SB1["portrait-selfie"]
  SB --> SB2["character"]
  SB --> SB3["product"]
  SB --> SB4["food-drink"]
  SB --> SB5["animal-creature"]
  SB --> SB6["landscape-nature"]
  SB --> SB7["architecture-interior"]
  SB --> SB8["cityscape-street"]
  SB --> SB9["abstract-background"]
```

The full lists contain 10 use-case categories, 16 style categories, and 15 subject categories.

In the CMS client, categories are fetched by the `fetchPromptCategories` function and returned as two typed structures: `FilterCategory` (flat, with `parentSlug` resolved) and `CategoryGroup` (grouped by parent). The `fetchAllPrompts` function uses the `parentSlug === "use-cases"` filter to iterate over use-case categories and populate the README sections.

Sources: [README.md:43-88](), [scripts/utils/cms-client.ts:402-508]()

---

## How Categories Map to Code Types

**Category data model**

```mermaid
classDiagram
  class PromptCategory {
    +id: number
    +title: string
    +slug: string
    +parent: PromptCategory
    +featured: boolean
    +sort: number
  }

  class FilterCategory {
    +id: number
    +title: string
    +slug: string
    +parentId: number
    +parentSlug: string
    +featured: boolean
    +sort: number
  }

  class CategoryGroup {
    +parentId: number
    +parentTitle: string
    +parentSlug: string
    +children: FilterCategory[]
  }

  class Prompt {
    +imageCategories.useCases: PromptCategory[]
    +imageCategories.styles: PromptCategory[]
    +imageCategories.subjects: PromptCategory[]
  }

  PromptCategory --> FilterCategory : "transformed by fetchPromptCategories()"
  FilterCategory --> CategoryGroup : "grouped"
  Prompt --> PromptCategory : "embedded"
```

`fetchPromptCategories` fetches from `/api/prompt-categories` using a `campaign` filter that contains `"nano-banana-pro-prompts"`. The response is normalized into the `FilterCategory` shape by resolving the nested `parent` object into `parentId` and `parentSlug` strings.

Sources: [scripts/utils/cms-client.ts:402-508]()

---

## Featured Prompts

Featured prompts are entries where `featured === true` on the CMS record. They are curated manually by the maintainer team and always appear first in both the README and web gallery.

The `fetchFeaturedPrompts` function queries the CMS sorted by `["-featured", "sort", "-sourcePublishedAt"]` and then filters client-side for `p.featured === true`. The `sortPrompts` function separates the full list into `featured` and `regular` arrays before rendering.

At the time of last README generation, there were **9 featured prompts** out of **9,896 total** entries.

Prompts displayed in the README "Featured" section receive wider images (700 px) compared to the regular section (600 px), as set in the `generateFeaturedSection` and `generateAllPromptsSection` helpers in `markdown-generator.ts`.

Sources: [README.md:146-642](), [scripts/utils/cms-client.ts:161-196](), [scripts/utils/cms-client.ts:292-305]()

---

## Raycast Dynamic Arguments

Some prompts are tagged as "Raycast Friendly" (indicated by the `🚀 Raycast_Friendly` badge in the README). These use the [Raycast Snippets](https://raycast.com/help/snippets) argument syntax to make prompts reusable without manual editing.

**Syntax:**
```
{argument name="<param_name>" default="<default_value>"}
```

When a snippet is triggered in Raycast, the application presents an input dialog for each argument. The user fills in the values and the substituted text is pasted into Nano Banana Pro.

Examples from the featured set:
- `{argument name="famous_quote" default="Stay Hungry, Stay Foolish"}` — substitutes the quote text
- `{argument name="author" default="Steve Jobs"}` — substitutes the attribution
- `{argument name="invention" default="INVENTION"}` — substitutes the subject of a patent illustration
- `{argument name="modern scene" default="a busy Shibuya scramble crossing"}` — substitutes the scene description

The presence of Raycast syntax in `content` does not affect CMS storage or README generation; the raw tokens are rendered verbatim. Detection of Raycast-compatible prompts for the badge is handled at display time.

Sources: [README.md:118-128](), [README.md:162-163](), [README.md:406](), [README.md:607-612]()

---

## Prompt Entry Lifecycle and Surfaces

**How a prompt flows from submission to display**

```mermaid
sequenceDiagram
  participant Issue as "GitHub Issue (submit-prompt.yml)"
  participant CMS as "Payload CMS (/api/prompts)"
  participant REPO as "README.md files (×16 langs)"
  participant WG as "YouMind Web Gallery"
  participant RC as "Raycast Snippets"
  participant AS as "nano-banana-pro-prompts-recommend-skill"

  Issue->>CMS: "sync-approved-to-cms.ts: createPrompt() or updatePrompt()"
  CMS->>REPO: "generate-readme.ts: fetchAllPrompts() → generateMarkdown()"
  CMS->>WG: "direct data + media sync"
  WG->>RC: "user copies prompt with {argument} tokens"
  AS->>WG: "recommends prompts by category/intent"
```

Sources: [scripts/utils/cms-client.ts:347-397](), [README.md:1-30]()

---

## Web Gallery Interface

The YouMind web gallery at `youmind.com/<locale>/nano-banana-pro-prompts` provides features not available in the GitHub README:

| Feature | GitHub README | Web Gallery |
|---|---|---|
| Layout | Linear list | Masonry grid |
| Search | Browser Ctrl+F | Full-text search with filters |
| AI generation | None | One-click send to Nano Banana Pro |
| Category navigation | Anchor links | Filter sidebar with slugs |
| Mobile | Basic | Fully responsive |
| Deep linking | None | `?id=<prompt.id>` per entry |
| Language | Locale-specific file | URL path locale prefix |

The gallery is linked per-locale. The locale prefix in the URL path corresponds to the `locale` parameter used by `fetchAllPrompts` and `fetchPromptCategories` when building the README.

Sources: [README.md:21-88]()

---

## Agent Skill

The `nano-banana-pro-prompts-recommend-skill` (a separate repository linked from the README header) is an AI agent skill that can recommend prompts from the gallery given a natural-language intent description. It routes users to the web gallery with appropriate category filters pre-applied. Its internal implementation is outside the scope of this repository.

Sources: [README.md:2]()

---

# Page: Multilingual READMEs

# Multilingual READMEs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_de-DE.md](README_de-DE.md)
- [README_es-419.md](README_es-419.md)
- [README_es-ES.md](README_es-ES.md)
- [README_fr-FR.md](README_fr-FR.md)
- [README_hi-IN.md](README_hi-IN.md)
- [README_it-IT.md](README_it-IT.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)
- [README_pt-BR.md](README_pt-BR.md)
- [README_pt-PT.md](README_pt-PT.md)
- [README_th-TH.md](README_th-TH.md)
- [README_tr-TR.md](README_tr-TR.md)
- [README_vi-VN.md](README_vi-VN.md)
- [README_zh-TW.md](README_zh-TW.md)
- [README_zh.md](README_zh.md)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



This page covers the 16 language-specific README files in the repository root: which locales are supported, how the files are named, what content is translated versus left in its original form, and how the files relate to each other. These files are the primary browsing surface for GitHub visitors.

For how these files are regenerated automatically, see [README Generation Pipeline](#2.1). For the translation string catalog powering the UI labels, see [i18n.ts](#4.3). For the markdown assembly logic, see [markdown-generator.ts](#4.2).

---

## Overview

The repository maintains exactly 16 README files — one per supported locale. They are **auto-generated build artifacts** produced by `scripts/generate-readme.ts` and committed back to the repository on each run of the `update-readme.yml` workflow (every 4 hours and on push). They are never manually edited.

The `SUPPORTED_LANGUAGES` constant in `scripts/utils/markdown-generator.ts` is the single authoritative definition of which locales exist and which file each locale writes to. Its type is `LanguageConfig[]`.

The `LanguageConfig` interface has three fields:

| Field | Purpose |
|---|---|
| `code` | Locale identifier passed to the CMS API and to the `t()` i18n function |
| `name` | Human-readable display name used in the language navigation bar |
| `readmeFileName` | Output filename written to the repository root |

Sources: [scripts/utils/markdown-generator.ts:15-19]()

---

## Supported Languages

The table below lists all 16 entries from `SUPPORTED_LANGUAGES`:

| `code` | `name` | `readmeFileName` |
|---|---|---|
| `en` | English | `README.md` |
| `zh` | 简体中文 | `README_zh.md` |
| `zh-TW` | 繁體中文 | `README_zh-TW.md` |
| `ja-JP` | 日本語 | `README_ja-JP.md` |
| `ko-KR` | 한국어 | `README_ko-KR.md` |
| `th-TH` | ไทย | `README_th-TH.md` |
| `vi-VN` | Tiếng Việt | `README_vi-VN.md` |
| `hi-IN` | हिन्दी | `README_hi-IN.md` |
| `es-ES` | Español | `README_es-ES.md` |
| `es-419` | Español (Latinoamérica) | `README_es-419.md` |
| `de-DE` | Deutsch | `README_de-DE.md` |
| `fr-FR` | Français | `README_fr-FR.md` |
| `it-IT` | Italiano | `README_it-IT.md` |
| `pt-BR` | Português (Brasil) | `README_pt-BR.md` |
| `pt-PT` | Português | `README_pt-PT.md` |
| `tr-TR` | Türkçe | `README_tr-TR.md` |

Sources: [scripts/utils/markdown-generator.ts:21-38]()

### File naming

The English locale (`code: 'en'`) is the only locale that writes to `README.md` — the default file GitHub renders for repository visitors. All other locales follow the pattern `README_<code>.md`. The `readmeFileName` field in `LanguageConfig` is what `generate-readme.ts` uses to determine the output path; there is no derived naming logic.

Sources: [scripts/utils/markdown-generator.ts:22]()

---

## Diagram: `LanguageConfig` to Repository Files

**`SUPPORTED_LANGUAGES` entries and their output files**

```mermaid
graph LR
    SUPP["SUPPORTED_LANGUAGES\nLanguageConfig[]"]

    SUPP --> EN["code: en\nreadmeFileName: README.md"]
    SUPP --> ZH["code: zh\nreadmeFileName: README_zh.md"]
    SUPP --> ZHTW["code: zh-TW\nreadmeFileName: README_zh-TW.md"]
    SUPP --> MORE["... 12 more entries ..."]

    EN --> F1["README.md\n(primary, GitHub default)"]
    ZH --> F2["README_zh.md"]
    ZHTW --> F3["README_zh-TW.md"]
    MORE --> F4["README_ja-JP.md\nREADME_ko-KR.md\nREADME_th-TH.md\nREADME_vi-VN.md\nREADME_hi-IN.md\nREADME_es-ES.md\nREADME_es-419.md\nREADME_de-DE.md\nREADME_fr-FR.md\nREADME_it-IT.md\nREADME_pt-BR.md\nREADME_pt-PT.md\nREADME_tr-TR.md"]
```

Sources: [scripts/utils/markdown-generator.ts:21-38]()

---

## Structure of Each README

All 16 files share an identical section layout. Each section is produced by a dedicated generator function called inside `generateMarkdown` in `scripts/utils/markdown-generator.ts`.

**Diagram: Sections assembled by `generateMarkdown`**

```mermaid
graph TD
    GM["generateMarkdown(prompts, locale, language)"]

    GM --> S1["generateHeader()"]
    GM --> S2["generateLanguageNavigation()"]
    GM --> S3["generateGalleryCTA()"]
    GM --> S4["generateTOC()"]
    GM --> S5["generateStats()"]
    GM --> S6["generateFeaturedSection()"]
    GM --> S7["generateAllPromptsSection()"]
    GM --> S8["generateContribute()"]
    GM --> S9["generateFooter()"]

    S6 --> PS["generatePromptSection()"]
    S7 --> PS

    PS --> CLEAN["cleanPromptContent()"]
```

Sources: [scripts/utils/markdown-generator.ts]()

---

## What Is and Is Not Translated

The translation boundary is important to understand. The `t()` function from `scripts/utils/i18n.ts` translates all UI-layer strings. Prompt content itself is never translated — it appears in the language it was originally submitted in, regardless of which README file is being read.

| Content | Translated? | Mechanism |
|---|---|---|
| Section headings, labels, descriptions | ✅ Yes | `t()` function with locale key |
| Prompt `description` field | ✅ Yes | CMS stores per-locale description text |
| Web gallery links | ✅ Yes | URL prefix set from `language.code` (e.g. `/de-DE/`) |
| Category names in the TOC section | ✅ Yes | CMS returns locale-specific category names |
| Language navigation badge strip | ✅ Yes | Current locale badge marked "Current" in green |
| `promptContent` (the actual prompt text) | ❌ No | Displayed verbatim as submitted |
| Prompt titles | ❌ No | Displayed verbatim as submitted |
| Author name and source URL | ❌ No | Pass-through from CMS fields |
| Sample image URLs | ❌ No | Same `cms-assets.youmind.com` URLs in all files |

The `t()` function in `scripts/utils/i18n.ts` applies the following fallback chain when a locale is missing a key:
- `es-419` → falls back to `es-ES`
- `pt-PT` → falls back to `pt-BR`
- Any remaining → falls back to `en`

Sources: [scripts/utils/markdown-generator.ts](), [scripts/utils/i18n.ts](), [README_de-DE.md:1-50](), [README_es-419.md:1-50]()

---

## Language Navigation Bar

Every README includes an inline badge strip near the top linking to all 16 language variants. The badge for the file's own locale uses the label `Current` with a `brightgreen` background; all other locales use the label `Click to View` with a `lightgrey` background. This ensures a reader landing on any one file can navigate to any other locale directly.

Example — the badge line in `README_de-DE.md` marks German as current:

```
[![Deutsch](https://img.shields.io/badge/Deutsch-Current-brightgreen)](README_de-DE.md)
[![Français](https://img.shields.io/badge/Fran%C3%A7ais-Click%20to%20View-lightgrey)](README_fr-FR.md)
```

The `generateLanguageNavigation` function in `scripts/utils/markdown-generator.ts` produces this strip by iterating `SUPPORTED_LANGUAGES` and comparing each entry's `code` to the current locale being rendered.

Sources: [README.md:17](), [README_de-DE.md:17](), [scripts/utils/markdown-generator.ts]()

---

## Auto-Generation

The README files are fully managed by the pipeline and must not be edited by hand. Any manual changes will be overwritten on the next scheduled run of `update-readme.yml`.

The files are regenerated whenever:
- The workflow runs on its 4-hour schedule.
- A push to `main` touches files under `scripts/**` or the workflow file itself.
- The workflow is manually dispatched.

After generation, `update-readme.yml` commits and pushes the changed files back to the repository using a bot commit.

For the full mechanics of this pipeline, see [README Generation Pipeline](#2.1).

Sources: [README.md:8](), [scripts/utils/markdown-generator.ts:21-38]()

---

# Page: Automated Content Pipeline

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

# Page: README Generation Pipeline

# README Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-readme.yml](.github/workflows/update-readme.yml)
- [scripts/generate-readme.ts](scripts/generate-readme.ts)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



This page describes how the repository's 16 localized README files are automatically generated from CMS data. It covers the workflow trigger, the script orchestration loop, CMS data fetching, Markdown assembly, the display cap, and how the web gallery link handles overflow. For information about how prompts are submitted and written into the CMS in the first place, see [CMS Sync Pipeline](#2.2). For a reference of the individual modules used here, see [cms-client.ts](#4.1), [markdown-generator.ts](#4.2), and [i18n.ts](#4.3).

---

## Trigger: `update-readme.yml`

The workflow file [.github/workflows/update-readme.yml:1-48]() defines three triggers:

| Trigger | Condition |
|---|---|
| `schedule` | Every 4 hours (`0 */4 * * *`) |
| `push` | Changes to `scripts/**` or the workflow file itself on `main` |
| `workflow_dispatch` | Manual trigger from the GitHub Actions UI |

When triggered, the workflow runs a single job (`update`) on `ubuntu-latest`. After checking out the repository and setting up Node.js 20 with pnpm 9, it executes:

```
npx tsx scripts/generate-readme.ts
```

The two required environment variables are injected from repository secrets:

- `CMS_HOST` — base URL of the Payload CMS instance
- `CMS_API_KEY` — API key for authenticating CMS requests

After the script completes, the job commits any modified `README*.md` files back to the repository using the `github-actions[bot]` identity. The commit message is `docs: auto-update README [skip ci]` to prevent a recursive workflow trigger.

Sources: [.github/workflows/update-readme.yml:1-48]()

---

## Orchestration: `generate-readme.ts`

The entry point is `main()` in [scripts/generate-readme.ts:13-55](). Its structure is a sequential `for` loop over every entry in `SUPPORTED_LANGUAGES`. For each language:

1. Call `fetchPromptCategories(lang.code)` → get `allCategories`
2. Call `fetchAllPrompts(lang.code, allCategories)` → get `prompts` and `total`
3. Call `sortPrompts(prompts, total)` → get `sorted` (featured vs regular split)
4. Call `generateMarkdown({ ...sorted, categories: allCategories }, total, lang.code)` → get Markdown string
5. Write the string to `lang.readmeFileName` via `fs.writeFileSync`

**Per-language orchestration flow**

```mermaid
flowchart TD
    MAIN["main()"]
    LOOP["for lang of SUPPORTED_LANGUAGES"]
    FETCH_CAT["fetchPromptCategories(lang.code)"]
    FETCH_PROMPTS["fetchAllPrompts(lang.code, allCategories)"]
    SORT["sortPrompts(prompts, total)"]
    GEN["generateMarkdown(sorted+categories, total, lang.code)"]
    WRITE["fs.writeFileSync(lang.readmeFileName, markdown)"]

    MAIN --> LOOP
    LOOP --> FETCH_CAT
    FETCH_CAT --> FETCH_PROMPTS
    FETCH_PROMPTS --> SORT
    SORT --> GEN
    GEN --> WRITE
    WRITE --> LOOP
```

Sources: [scripts/generate-readme.ts:13-55]()

---

## Supported Languages

`SUPPORTED_LANGUAGES` is defined in [scripts/utils/markdown-generator.ts:21-38]() as an array of `LanguageConfig` objects. Each entry has three fields:

| Field | Purpose |
|---|---|
| `code` | Locale string passed to CMS and `t()` |
| `name` | Display name used in log output |
| `readmeFileName` | Output file written to the repository root |

| `code` | `name` | `readmeFileName` |
|---|---|---|
| `en` | English | `README.md` |
| `zh` | 简体中文 | `README_zh.md` |
| `zh-TW` | 繁體中文 | `README_zh-TW.md` |
| `ja-JP` | 日本語 | `README_ja-JP.md` |
| `ko-KR` | 한국어 | `README_ko-KR.md` |
| `th-TH` | ไทย | `README_th-TH.md` |
| `vi-VN` | Tiếng Việt | `README_vi-VN.md` |
| `hi-IN` | हिन्दी | `README_hi-IN.md` |
| `es-ES` | Español | `README_es-ES.md` |
| `es-419` | Español (Latinoamérica) | `README_es-419.md` |
| `de-DE` | Deutsch | `README_de-DE.md` |
| `fr-FR` | Français | `README_fr-FR.md` |
| `it-IT` | Italiano | `README_it-IT.md` |
| `pt-BR` | Português (Brasil) | `README_pt-BR.md` |
| `pt-PT` | Português | `README_pt-PT.md` |
| `tr-TR` | Türkçe | `README_tr-TR.md` |

Sources: [scripts/utils/markdown-generator.ts:21-38]()

---

## CMS Data Fetching

### `fetchPromptCategories`

Defined in [scripts/utils/cms-client.ts:442-508](). Fetches all prompt categories filtered by the `nano-banana-pro-prompts` campaign tag, sorted by their `sort` field. Returns two arrays:

- `allCategories` — flat list of `FilterCategory` objects with resolved `parentId` and `parentSlug`
- `featuredCategories` — subset where `featured === true` and the category has no children

These categories serve two purposes in the pipeline:
1. Passed to `fetchAllPrompts` to identify which `use-cases` subcategories to query
2. Passed to `generateMarkdown` to render the "Browse by Category" section

### `fetchAllPrompts`

Defined in [scripts/utils/cms-client.ts:251-285](). This function is the main data aggregation step. It executes three sub-operations:

1. **Featured prompts** — calls `fetchFeaturedPrompts(locale)`, which queries `/api/prompts` with `model = nano-banana-pro` and filters to only prompts where `featured === true` that have at least one image in `sourceMedia`.

2. **Category prompts** — iterates over the `use-cases` child categories (those where `parentSlug === "use-cases"`) and calls `fetchPromptsByCategory(category.id, category.title, locale)` for each. Each call queries `/api/prompts` filtered by both `model = nano-banana-pro` and membership in that `imageCategories.useCases` array.

3. **Deduplication** — uses a `seenIds` `Set` initialized from the featured prompt IDs. Any prompt that has already appeared (featured or in an earlier category) is skipped.

The function returns `{ docs, total }` where `docs` is the combined unique list and `total` is the `totalDocs` count from the featured query (representing the true collection size in the CMS).

**Data flow inside `fetchAllPrompts`**

```mermaid
flowchart TD
    FAP["fetchAllPrompts(locale, allCategories)"]
    FFP["fetchFeaturedPrompts(locale)"]
    FILTER["filter: parentSlug === 'use-cases'"]
    FBC["fetchPromptsByCategory(id, title, locale)\nper category"]
    DEDUP["seenIds Set\n(deduplication)"]
    RETURN["return { docs, total }"]

    FAP --> FFP
    FAP --> FILTER
    FILTER --> FBC
    FFP --> DEDUP
    FBC --> DEDUP
    DEDUP --> RETURN
```

Sources: [scripts/utils/cms-client.ts:161-196](), [scripts/utils/cms-client.ts:201-243](), [scripts/utils/cms-client.ts:251-285]()

### `sortPrompts`

Defined in [scripts/utils/cms-client.ts:292-305](). Splits the `docs` array into `featured` (where `prompt.featured === true`) and `regular` (all others). Returns a `SortedPrompts`-shaped object with `all`, `featured`, `regular`, and `stats` fields. The `total` parameter is passed through to `stats.total`, preserving the true CMS count even when the fetched list is smaller.

Sources: [scripts/utils/cms-client.ts:292-305]()

---

## Markdown Assembly: `generateMarkdown`

Defined in [scripts/utils/markdown-generator.ts:93-111](). Takes the sorted prompt data, the true `total`, and a `locale` string. Assembles the README by concatenating the output of these section-generator functions in order:

| Function | README Section |
|---|---|
| `generateHeader` | Title, badges, subtitle, copyright notice |
| `generateLanguageNavigation` | Row of shields.io language badges |
| `generateGalleryCTA` | Gallery feature comparison table + category list |
| `generateTOC` | Table of contents |
| `generateWhatIs` | Nano Banana Pro description + Raycast integration note |
| `generateStats` | Stats table (total, featured, last updated) |
| `generateFeaturedSection` | Featured prompt entries |
| `generateAllPromptsSection` | Regular prompt entries (capped) + overflow CTA |
| `generateContribute` | Contribution instructions |
| `generateFooter` | License, acknowledgements, star history |

Every section function receives the `locale` string and calls `t(key, locale)` from `i18n.ts` to resolve translated strings.

**Module dependency map**

```mermaid
flowchart TD
    GEN["generate-readme.ts\nmain()"]
    CMS["cms-client.ts\nfetchAllPrompts\nfetchPromptCategories\nsortPrompts"]
    MDGEN["markdown-generator.ts\ngenerateMarkdown\nSUPPORTED_LANGUAGES"]
    I18N["i18n.ts\nt(key, locale)"]

    GEN -->|"imports"| CMS
    GEN -->|"imports"| MDGEN
    MDGEN -->|"imports"| I18N
    MDGEN -->|"imports"| CMS
```

Sources: [scripts/utils/markdown-generator.ts:93-111](), [scripts/generate-readme.ts:1-11]()

### Individual Prompt Rendering: `generatePromptSection`

Each prompt — whether featured or regular — is rendered by `generatePromptSection(prompt, index, locale)` in [scripts/utils/markdown-generator.ts:223-275](). It:

- Reads `prompt.translatedContent` if available, falling back to `prompt.content`
- Passes that content through `cleanPromptContent()` to strip any leading/trailing code-fence markers (` ``` `, ` ```json `, etc.)
- Checks whether the content contains `{argument` to decide whether to add a "🚀 Raycast Friendly" badge
- Appends a "Try it now" deep-link to `youmind.com/{localePrefix}/nano-banana-pro-prompts?id={prompt.id}`

The locale-to-URL conversion is handled by `getLocalePrefix(locale)` at [scripts/utils/markdown-generator.ts:46-55](), which maps `en` → `en-US` and `zh` → `zh-CN`, leaving all other codes (e.g. `ja-JP`, `fr-FR`) unchanged.

Sources: [scripts/utils/markdown-generator.ts:46-55](), [scripts/utils/markdown-generator.ts:67-91](), [scripts/utils/markdown-generator.ts:223-275]()

---

## Display Cap and Overflow Handling

The constant `MAX_REGULAR_PROMPTS_TO_DISPLAY` is set to `120` at [scripts/utils/markdown-generator.ts:40](). This limit exists because GitHub imposes content length restrictions on rendered Markdown files.

Inside `generateMarkdown`, the regular prompts array is sliced:

```
const displayedRegular = regular.slice(0, MAX_REGULAR_PROMPTS_TO_DISPLAY);
const hiddenCount = total - displayedRegular.length;
```

Note that `total` here is the **true CMS count** (from `fetchFeaturedPrompts`'s `totalDocs`), not just the count of fetched prompts. This means `hiddenCount` accurately represents how many prompts exist in the gallery but are not shown in the README.

When `hiddenCount > 0`, `generateAllPromptsSection` appends a "More Prompts Available" block that:
- States the exact number of hidden prompts
- Links directly to `youmind.com/{localePrefix}/nano-banana-pro-prompts` for the full browsable collection

Sources: [scripts/utils/markdown-generator.ts:40](), [scripts/utils/markdown-generator.ts:93-111](), [scripts/utils/markdown-generator.ts:290-317]()

---

## End-to-End Flow Summary

**Full pipeline: from trigger to committed README files**

```mermaid
sequenceDiagram
    participant "update-readme.yml"
    participant "generate-readme.ts\nmain()"
    participant "cms-client.ts"
    participant "markdown-generator.ts\ngenerateMarkdown()"
    participant "README*.md files"

    "update-readme.yml"->>"generate-readme.ts\nmain()": "npx tsx scripts/generate-readme.ts"
    loop "for each lang in SUPPORTED_LANGUAGES"
        "generate-readme.ts\nmain()">>"cms-client.ts": "fetchPromptCategories(lang.code)"
        "cms-client.ts"-->>"generate-readme.ts\nmain()": "allCategories: FilterCategory[]"
        "generate-readme.ts\nmain()">>"cms-client.ts": "fetchAllPrompts(lang.code, allCategories)"
        Note over "cms-client.ts": "fetchFeaturedPrompts + fetchPromptsByCategory\nper use-cases child; dedup via seenIds"
        "cms-client.ts"-->>"generate-readme.ts\nmain()": "docs: Prompt[], total: number"
        "generate-readme.ts\nmain()">>"cms-client.ts": "sortPrompts(docs, total)"
        "cms-client.ts"-->>"generate-readme.ts\nmain()": "SortedPrompts (featured, regular, stats)"
        "generate-readme.ts\nmain()">>"markdown-generator.ts\ngenerateMarkdown()": "generateMarkdown(sorted+categories, total, lang.code)"
        Note over "markdown-generator.ts\ngenerateMarkdown()": "t(key, locale) for all strings\ncleanPromptContent() per prompt\nslice regular to MAX_REGULAR_PROMPTS_TO_DISPLAY"
        "markdown-generator.ts\ngenerateMarkdown()"-->>"generate-readme.ts\nmain()": "markdown: string"
        "generate-readme.ts\nmain()">>"README*.md files": "fs.writeFileSync(lang.readmeFileName, markdown)"
    end
    "update-readme.yml"->>"update-readme.yml": "git add README*.md && git commit && git push"
```

Sources: [.github/workflows/update-readme.yml:1-48](), [scripts/generate-readme.ts:13-55](), [scripts/utils/cms-client.ts:251-285](), [scripts/utils/cms-client.ts:292-305](), [scripts/utils/markdown-generator.ts:93-111]()

---

# Page: CMS Sync Pipeline

# CMS Sync Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)
- [scripts/utils/image-uploader.ts](scripts/utils/image-uploader.ts)

</details>



This page describes the automated pipeline that moves an approved GitHub Issue prompt submission into the Payload CMS. It covers the workflow trigger conditions, the issue body parsing logic, image upload, and the create-or-update logic that writes to the CMS.

For background on how the CMS data then flows into the README files, see the README Generation Pipeline [2.1](#2.1). For the contributor's perspective on filling out the submission form, see Contributing Prompts [3](#3).

---

## Overview

When a maintainer adds the `approved` label to a prompt submission issue, the `sync-approved-to-cms.yml` workflow fires. It runs `sync-approved-to-cms.ts`, which parses the issue body, uploads any referenced images, and writes the prompt record to the CMS via the `cms-client.ts` API wrapper. After the sync completes, the workflow posts a confirmation comment and closes the issue.

**End-to-end flow diagram:**

```mermaid
sequenceDiagram
    participant M as "Maintainer"
    participant GH as "GitHub Issue"
    participant WF as "sync-approved-to-cms.yml"
    participant S as "sync-approved-to-cms.ts"
    participant IU as "image-uploader.ts"
    participant CMS as "Payload CMS (CMS_HOST)"

    M->>GH: "Adds 'approved' label"
    GH->>WF: "issues: labeled event"
    WF->>WF: "Check: label=='approved'\nAND labels contains 'prompt-submission'"
    WF->>S: "npx tsx sync-approved-to-cms.ts\n(env: ISSUE_NUMBER, ISSUE_BODY, CMS_HOST, CMS_API_KEY, GITHUB_TOKEN)"
    S->>S: "parseIssue(issueBody) → IssueFields"
    loop "for each image URL"
        S->>IU: "uploadImageToCMS(url)"
        IU->>CMS: "GET url → fetch image bytes"
        IU->>CMS: "POST /api/media (FormData)"
        CMS-->>IU: "Media { id, url, ... }"
        IU-->>S: "media.id"
    end
    S->>CMS: "findPromptByGitHubIssue(issueNumber)"
    CMS-->>S: "Prompt | null"
    alt "Prompt not found"
        S->>CMS: "createPrompt(promptData)"
    else "Prompt found"
        S->>CMS: "updatePrompt(id, promptData)"
    end
    WF->>GH: "createComment (confirmation message)"
    S->>GH: "issues.update state='closed'"
```

Sources: [.github/workflows/sync-approved-to-cms.yml:1-59](), [scripts/sync-approved-to-cms.ts:116-246]()

---

## Workflow Trigger and Label Conditions

The workflow is defined in [.github/workflows/sync-approved-to-cms.yml:1-59](). It listens for the `issues: labeled` event, which fires whenever any label is added to any issue (including already-closed issues).

Two conditions must both be true before the `sync` job runs:

| Condition | Expression |
|---|---|
| The label just added is `approved` | `github.event.label.name == 'approved'` |
| The issue already carries `prompt-submission` | `contains(join(github.event.issue.labels.*.name, ' '), 'prompt-submission')` |

The `prompt-submission` label is automatically applied when a contributor opens an issue via the `submit-prompt.yml` template [.github/ISSUE_TEMPLATE/submit-prompt.yml:4](). The `approved` label must be added manually by a maintainer.

If both conditions are not met, the job is skipped entirely — no steps run.

Sources: [.github/workflows/sync-approved-to-cms.yml:14-23]()

---

## Environment Variables

The `Parse issue and submit to CMS` step passes the following environment variables to the script:

| Variable | Source | Purpose |
|---|---|---|
| `CMS_HOST` | `secrets.CMS_HOST` | Base URL of the Payload CMS instance |
| `CMS_API_KEY` | `secrets.CMS_API_KEY` | API key for CMS authentication |
| `GITHUB_TOKEN` | `secrets.GITHUB_TOKEN` | Authenticates Octokit calls (close issue, post comment) |
| `GITHUB_REPOSITORY` | `github.repository` | Used to split owner and repo name for Octokit |
| `ISSUE_NUMBER` | `github.event.issue.number` | Identifies the issue being processed |
| `ISSUE_BODY` | `github.event.issue.body` | The raw Markdown body of the issue |

Sources: [.github/workflows/sync-approved-to-cms.yml:39-47]()

---

## Issue Body Parsing

**Module and data structure relationships:**

```mermaid
graph TD
    ENV["ISSUE_BODY\n(env var)"]
    PARSE["parseIssue(issueBody)\nscripts/sync-approved-to-cms.ts:71"]
    CLEAN["cleanFieldValue(value)\nscripts/sync-approved-to-cms.ts:62"]
    MAP["FIELD_NAME_MAP\nscripts/sync-approved-to-cms.ts:27"]
    LANGMAP["LANGUAGE_MAP\nscripts/sync-approved-to-cms.ts:36"]
    FIELDS["IssueFields\nscripts/sync-approved-to-cms.ts:9"]

    ENV --> PARSE
    PARSE --> CLEAN
    PARSE --> MAP
    MAP --> FIELDS
    FIELDS --> LANGMAP
    LANGMAP --> PROMPTDATA["promptData: Partial<Prompt>"]
    FIELDS --> PROMPTDATA
```

Sources: [scripts/sync-approved-to-cms.ts:9-113]()

### `parseIssue()`

[scripts/sync-approved-to-cms.ts:71-114]()

The issue body follows the structured format produced by `submit-prompt.yml`. Each field is preceded by a `### ` heading. `parseIssue()` splits the body on newlines and accumulates text under each heading key, converting the heading text to a lowercase snake_case key (e.g. `Generated Image URLs` → `generated_image_urls`).

After collecting raw key-value pairs, two transformations are applied:

1. **Field name normalization** via `FIELD_NAME_MAP` [scripts/sync-approved-to-cms.ts:27-33]() — some keys produced by converting the issue template labels differ from the form field `id` attributes. The map corrects these aliases back to the canonical field names:

    | Alias key | Canonical key |
    |---|---|
    | `generated_image_urls` | `image_urls` |
    | `original_author` | `author_name` |
    | `author_profile_link` | `author_link` |
    | `prompt_language` | `language` |
    | `need_reference_images_` | `need_reference_images` |

2. **Value cleaning** via `cleanFieldValue()` [scripts/sync-approved-to-cms.ts:62-69]() — trims whitespace and returns `undefined` for empty strings or the GitHub placeholder string `_No response_`.

### `IssueFields` Interface

[scripts/sync-approved-to-cms.ts:9-24]()

After parsing and normalization, the result is typed as `IssueFields`. Both the canonical field names and their aliases may be present simultaneously for compatibility.

| Field | Notes |
|---|---|
| `prompt_title` | Maps to `Prompt.title` |
| `prompt` | Maps to `Prompt.content` |
| `description` | Maps to `Prompt.description` |
| `need_reference_images` | String `"true"` or `"false"` from dropdown |
| `image_urls` | One URL per line; also aliased as `generated_image_urls` |
| `author_name` | Also aliased as `original_author` |
| `author_link` | Also aliased as `author_profile_link` |
| `source_link` | Optional; maps to `Prompt.sourceLink` |
| `language` | Display name; also aliased as `prompt_language` |

### Language Mapping

[scripts/sync-approved-to-cms.ts:36-57]()

`parseLanguage()` converts the display name selected in the dropdown (e.g. `"Japanese (日本語)"`) to a locale code (e.g. `"ja-JP"`) using `LANGUAGE_MAP`. If the name is not found, `"en"` is returned as the default.

---

## Image Upload

[scripts/utils/image-uploader.ts:1-56]()

`uploadImageToCMS(imageUrl)` handles downloading each image from its original URL and re-uploading it to the CMS media library.

**Steps:**
1. `fetch(imageUrl)` — downloads the image bytes.
2. Extracts the `content-type` header and derives a filename from the last path segment of the URL (query string stripped).
3. Constructs a `FormData` payload with a single `file` field containing a `Blob` of the image bytes.
4. `POST /api/media` with `Authorization: users API-Key ${CMS_API_KEY}`.
5. Returns the `Media` object from `data.doc`, which includes the CMS-assigned `id` and hosted `url`.

If any single upload fails, the error is logged but the loop continues for remaining images [scripts/sync-approved-to-cms.ts:162-169](). The successfully uploaded media IDs are collected in `uploadedMediaIds`.

```mermaid
flowchart TD
    URLS["originalImageUrls\n(string[])"]
    LOOP["for each url"]
    FETCH["fetch(url)\ndownload bytes"]
    FORM["new FormData()\nappend file Blob"]
    POST["POST CMS_HOST/api/media\nAuthorization: users API-Key CMS_API_KEY"]
    RESP["data.doc: Media\n{ id, url, ... }"]
    IDS["uploadedMediaIds.push(media.id)"]
    ERR["console.error\ncontinue loop"]

    URLS --> LOOP
    LOOP --> FETCH
    FETCH -->|"ok"| FORM
    FETCH -->|"error"| ERR
    FORM --> POST
    POST -->|"ok"| RESP
    POST -->|"error"| ERR
    RESP --> IDS
```

Sources: [scripts/utils/image-uploader.ts:12-56](), [scripts/sync-approved-to-cms.ts:153-170]()

---

## Prompt Data Assembly

[scripts/sync-approved-to-cms.ts:175-214]()

After parsing and image upload, `main()` assembles a `Partial<Prompt>` object:

| `promptData` field | Source |
|---|---|
| `model` | Hardcoded `'nano-banana-pro'` |
| `title` | `fields.prompt_title` |
| `content` | `fields.prompt` |
| `description` | `fields.description` |
| `sourceMedia` | `originalImageUrls` (the raw input URLs) |
| `media` | `uploadedMediaIds` (CMS media relation IDs) |
| `author.name` | `fields.author_name` |
| `author.link` | `fields.author_link` (omitted if absent) |
| `language` | Result of `parseLanguage(fields.language)` |
| `sourcePublishedAt` | `issue.data.created_at` |
| `sourceMeta.github_issue` | `issueNumber` |
| `sourceLink` | `fields.source_link` (omitted if absent) |
| `needReferenceImages` | `fields.need_reference_images === 'true'` (omitted if absent) |

Note that `sourceMedia` stores the original external URLs while `media` stores the CMS-internal relation IDs from the upload step. Both fields are populated when images are present.

Sources: [scripts/sync-approved-to-cms.ts:175-214]()

---

## Create or Update Logic

[scripts/sync-approved-to-cms.ts:172-225]()

Before writing to the CMS, `findPromptByGitHubIssue(issueNumber)` [scripts/utils/cms-client.ts:310-342]() queries the CMS for an existing prompt where `sourceMeta.github_issue` equals the current issue number and `model` equals `nano-banana-pro`. This ensures that re-running the workflow (e.g. if a maintainer re-labels the issue) performs an update rather than creating a duplicate.

```mermaid
flowchart TD
    FIND["findPromptByGitHubIssue(issueNumber)\nGET /api/prompts?where[sourceMeta.github_issue][equals]=N"]
    FOUND{"Prompt | null"}
    CREATE["createPrompt(promptData)\nPOST /api/prompts"]
    UPDATE["updatePrompt(id, promptData)\nPATCH /api/prompts/:id"]
    RESULT["Prompt (with CMS id)"]

    FIND --> FOUND
    FOUND -->|"null"| CREATE
    FOUND -->|"Prompt"| UPDATE
    CREATE --> RESULT
    UPDATE --> RESULT
```

- `createPrompt()` [scripts/utils/cms-client.ts:347-369]() — `POST /api/prompts`. The prompt is published immediately with no draft state.
- `updatePrompt(id, data)` [scripts/utils/cms-client.ts:374-397]() — `PATCH /api/prompts/:id`.

Both functions use `Authorization: users API-Key ${CMS_API_KEY}`.

Sources: [scripts/utils/cms-client.ts:310-397](), [scripts/sync-approved-to-cms.ts:172-225]()

---

## Issue Closure and Confirmation Comment

After the sync script completes, two final actions run:

1. **Issue closure** — performed inside `sync-approved-to-cms.ts` [scripts/sync-approved-to-cms.ts:227-238]() via `octokit.issues.update(..., { state: 'closed' })`. This only runs if the issue is currently open.

2. **Confirmation comment** — posted by the `Comment on issue` step in the workflow [.github/workflows/sync-approved-to-cms.yml:49-58]() using `actions/github-script`. The comment body is hardcoded and tells the contributor:
   - Their prompt has been approved and synced.
   - It will appear in the README within 4 hours (the README generation schedule; see [2.1](#2.1)).
   - A link to the YouMind web gallery.

Sources: [.github/workflows/sync-approved-to-cms.yml:49-58](), [scripts/sync-approved-to-cms.ts:227-238]()

---

## Error Handling

| Scenario | Behavior |
|---|---|
| `ISSUE_NUMBER` not set | `main()` throws; script exits with code 1 |
| Issue lacks `prompt-submission` label | Script logs a skip message and exits with code 0 |
| Individual image upload fails | Error is logged; loop continues for remaining images |
| CMS `createPrompt` or `updatePrompt` fails | Error propagates; script exits with code 1 |
| CMS API returns non-OK status | Throws `CMS API error: <statusText>` |

Sources: [scripts/sync-approved-to-cms.ts:116-244](), [scripts/utils/image-uploader.ts:40-55](), [scripts/utils/cms-client.ts:186-188]()

---

# Page: Contributing Prompts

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

# Page: Script Reference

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

# Page: cms-client.ts

# cms-client.ts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)

</details>



`scripts/utils/cms-client.ts` is the single module responsible for all communication with the Payload CMS instance at `cms-assets.youmind.com`. It provides typed interfaces for CMS data shapes and exports async functions used by both the README generation pipeline and the CMS sync pipeline.

For details on how these functions are called during README generation, see [2.1](#2.1). For the sync pipeline that uses `createPrompt`, `updatePrompt`, and `findPromptByGitHubIssue`, see [2.2](#2.2).

---

## Configuration

The module reads two environment variables at the top level [scripts/utils/cms-client.ts:4-5]():

| Variable | Purpose |
|---|---|
| `CMS_HOST` | Base URL of the Payload CMS instance, e.g. `https://cms-assets.youmind.com` |
| `CMS_API_KEY` | API key used in the `Authorization: users API-Key <key>` header on every request |

Both variables must be present in the environment before any function is called. See [6](#6) for setup instructions and the `.env.example` reference [.env.example:1-2]().

---

## Data Interfaces

### `Media`

[scripts/utils/cms-client.ts:7-102]()

Represents a file uploaded to the CMS `/api/media` collection. Fields of note:

| Field | Type | Notes |
|---|---|---|
| `id` | `number` | Primary key |
| `url` | `string \| null` | Full-resolution URL |
| `thumbnailURL` | `string \| null` | Auto-generated thumbnail |
| `sizes` | object | Named size variants: `tiny`, `thumbnail`, `square`, `small`, `medium`, `large`, `xlarge`, `og` |
| `focalX`, `focalY` | `number \| null` | Focal point for cropping |
| `mimeType`, `filesize`, `width`, `height` | various | File metadata |

### `Prompt`

[scripts/utils/cms-client.ts:104-133]()

The central data type. Every fetch and write function uses this shape.

| Field | Type | Notes |
|---|---|---|
| `id` | `number` | Primary key |
| `model` | `string` | Filter value; always `"nano-banana-pro"` for this collection |
| `title` | `string` | Display title |
| `description` | `string` | Short description |
| `content` | `string` | The prompt text itself |
| `translatedContent` | `string` | Locale-specific translation of `content` |
| `sourceLink` | `string` | Optional origin URL |
| `sourcePublishedAt` | `string` | ISO date of original publication |
| `sourceMedia` | `string[]` | Normalized image URL array (populated by `processPromptImages`) |
| `media` | `Media[]` | CMS-hosted images (takes precedence over `sourceMedia`) |
| `video` | `{ url, thumbnail? }` | Optional video with thumbnail |
| `author` | `{ name, link? }` | Attribution |
| `language` | `string` | BCP-47 locale code |
| `featured` | `boolean` | Whether to appear in the featured section |
| `sort` | `number` | Manual sort order |
| `needReferenceImages` | `boolean` | Whether the prompt requires the user to supply input images |
| `sourceMeta` | `Record<string, any>` | Arbitrary metadata; `sourceMeta.github_issue` stores the originating issue number |
| `imageCategories` | object | References to `PromptCategory` arrays under `useCases`, `styles`, `subjects` |

### `PromptCategory`

[scripts/utils/cms-client.ts:402-409]()

Raw CMS category shape returned from `/api/prompt-categories`.

| Field | Type |
|---|---|
| `id` | `number` |
| `title` | `string` |
| `slug` | `string` |
| `parent` | `PromptCategory \| null` |
| `featured` | `boolean` |
| `sort` | `number` |

### `FilterCategory`

[scripts/utils/cms-client.ts:414-422]()

A flattened version of `PromptCategory` produced inside `fetchPromptCategories`. The parent relationship is resolved into `parentId` and `parentSlug` for easy filtering, avoiding the need to re-traverse the tree.

| Field | Notes |
|---|---|
| `parentSlug` | Key field used in `fetchAllPrompts` to select only `"use-cases"` children |
| `parentId` | Numeric ID of the parent category |

### `CategoryGroup`

[scripts/utils/cms-client.ts:427-432]()

A grouped view of categories sharing a common parent. Not directly used by the fetch functions but exported for consumers that want to render a structured category tree.

| Field | Type |
|---|---|
| `parentId` | `number \| null` |
| `parentTitle` | `string \| null` |
| `parentSlug` | `string \| null` |
| `children` | `FilterCategory[]` |

---

## Exported Functions

### Function Summary

| Function | HTTP Method | Endpoint | Exported |
|---|---|---|---|
| `fetchAllPrompts` | GET (via helpers) | `/api/prompts` | ✓ |
| `fetchPromptCategories` | GET | `/api/prompt-categories` | ✓ |
| `sortPrompts` | — (pure) | — | ✓ |
| `findPromptByGitHubIssue` | GET | `/api/prompts` | ✓ |
| `createPrompt` | POST | `/api/prompts` | ✓ |
| `updatePrompt` | PATCH | `/api/prompts/:id` | ✓ |
| `fetchFeaturedPrompts` | GET | `/api/prompts` | ✗ (internal) |
| `fetchPromptsByCategory` | GET | `/api/prompts` | ✗ (internal) |
| `processPromptImages` | — (pure) | — | ✗ (internal) |

---

### `fetchAllPrompts`

[scripts/utils/cms-client.ts:251-285]()

**Signature:** `fetchAllPrompts(locale?: string, allCategories?: FilterCategory[]): Promise<{ docs: Prompt[], total: number }>`

The primary read function used by the README generation pipeline. It assembles a complete, deduplicated list of prompts for a given locale by combining two sub-queries:

1. Calls `fetchFeaturedPrompts(locale)` to retrieve prompts with `featured = true`.
2. Filters `allCategories` to only those where `parentSlug === "use-cases"`, producing `useCaseCategories`.
3. Iterates over each `useCaseCategory` and calls `fetchPromptsByCategory`.
4. Deduplicates: a `Set<number>` called `seenIds` is pre-populated with the IDs of all featured prompts. Any prompt from a category fetch whose ID is already in `seenIds` is skipped.

The returned `total` is the `totalDocs` count from the featured query, which reflects the real total in the CMS rather than the count of items downloaded.

**Deduplication flow diagram:**

```mermaid
flowchart TD
    A["fetchAllPrompts(locale, allCategories)"] --> B["fetchFeaturedPrompts(locale)"]
    B --> C["seenIds = new Set(featuredPrompts.map(p => p.id))"]
    A --> D["useCaseCategories = allCategories.filter(parentSlug === 'use-cases')"]
    D --> E["for each category"]
    E --> F["fetchPromptsByCategory(category.id, category.title, locale)"]
    F --> G{"prompt.id in seenIds?"}
    G -- "yes" --> H["skip"]
    G -- "no" --> I["seenIds.add(id)\ncategoryPrompts.push(prompt)"]
    I --> E
    C --> J["docs = featuredPrompts + categoryPrompts"]
    J --> K["return { docs, total: totalDocs }"]
```

Sources: [scripts/utils/cms-client.ts:251-285]()

---

### `fetchFeaturedPrompts` (internal)

[scripts/utils/cms-client.ts:161-196]()

Fetches up to 30 prompts from `/api/prompts` with the filters:
- `model = "nano-banana-pro"`
- Sort: `[-featured, sort, -sourcePublishedAt]`

After fetching, it applies two additional in-process filters:
- Retains only docs where `featured === true`
- Retains only docs where `sourceMedia.length > 0` (after `processPromptImages` normalization)

Sources: [scripts/utils/cms-client.ts:161-196]()

---

### `fetchPromptsByCategory` (internal)

[scripts/utils/cms-client.ts:201-243]()

**Signature:** `fetchPromptsByCategory(categoryId: number, categoryTitle: string, locale: string): Promise<Prompt[]>`

Fetches up to 20 prompts filtered by:
- `model = "nano-banana-pro"`
- `imageCategories.useCases contains categoryId`

Sort order: `[sort, -sourcePublishedAt]`.

After fetching, it:
1. Runs `processPromptImages` on each result.
2. Filters out prompts with no images.
3. Prepends `categoryTitle` to each prompt's `title` as `"<categoryTitle> - <originalTitle>"`.

Sources: [scripts/utils/cms-client.ts:201-243]()

---

### `processPromptImages` (internal)

[scripts/utils/cms-client.ts:143-156]()

A pure transformation that normalizes the `sourceMedia` field on a `Prompt`:

- If `media` (CMS-hosted) is present, extracts URLs from that array.
- Otherwise, uses the existing `sourceMedia` array, and appends `video.thumbnail` if a video is present.

The result is a flat `string[]` of image URLs assigned back to `sourceMedia`.

Sources: [scripts/utils/cms-client.ts:143-156]()

---

### `fetchPromptCategories`

[scripts/utils/cms-client.ts:442-508]()

**Signature:** `fetchPromptCategories(locale?: string): Promise<{ allCategories: FilterCategory[], featuredCategories: FilterCategory[] }>`

Fetches all categories from `/api/prompt-categories` filtered by `campaign contains "nano-banana-pro-prompts"` with `sort` ordering and a limit of `9999` (effectively all).

Transforms each raw `PromptCategory` into a `FilterCategory` by resolving the `parent` field (which can be an ID number or a populated object) into `parentId` and `parentSlug`.

`featuredCategories` is a further subset: only leaf-level categories (those that are not themselves parents of other categories) where `featured === true`.

Sources: [scripts/utils/cms-client.ts:442-508]()

---

### `sortPrompts`

[scripts/utils/cms-client.ts:292-305]()

**Signature:** `sortPrompts(prompts: Prompt[], total?: number): { all, featured, regular, stats }`

A pure function. Splits a flat `Prompt[]` into:

| Property | Content |
|---|---|
| `all` | The original array unchanged |
| `featured` | Prompts where `featured === true` |
| `regular` | Prompts where `featured !== true` |
| `stats.total` | `total` argument if provided, otherwise `prompts.length` |
| `stats.featured` | Count of featured prompts |

The optional `total` parameter exists so that callers can pass the real CMS total (from `fetchAllPrompts`) rather than the count of locally fetched docs.

Sources: [scripts/utils/cms-client.ts:292-305]()

---

### `findPromptByGitHubIssue`

[scripts/utils/cms-client.ts:310-342]()

**Signature:** `findPromptByGitHubIssue(issueNumber: string): Promise<Prompt | null>`

Queries `/api/prompts` with:
- `sourceMeta.github_issue equals issueNumber`
- `model equals "nano-banana-pro"`
- `limit: 1`

Returns the first matching `Prompt`, or `null` if none exists. Used by `sync-approved-to-cms.ts` to decide whether to call `createPrompt` or `updatePrompt`.

Sources: [scripts/utils/cms-client.ts:310-342]()

---

### `createPrompt`

[scripts/utils/cms-client.ts:347-369]()

**Signature:** `createPrompt(data: Partial<Prompt>): Promise<Prompt | null>`

`POST /api/prompts` with the supplied data as a JSON body. Prompts are created directly in published state — there is no draft step.

Throws a descriptive error including the response body text on failure.

Sources: [scripts/utils/cms-client.ts:347-369]()

---

### `updatePrompt`

[scripts/utils/cms-client.ts:374-397]()

**Signature:** `updatePrompt(id: number, data: Partial<Prompt>): Promise<Prompt | null>`

`PATCH /api/prompts/:id` with the supplied data as a JSON body. Only fields present in `data` are modified.

Throws a descriptive error including the response body text on failure.

Sources: [scripts/utils/cms-client.ts:374-397]()

---

## Module Dependency Diagram

This diagram maps the internal call graph of `cms-client.ts` and which external scripts consume each export.

```mermaid
graph TD
    subgraph "scripts/utils/cms-client.ts"
        fetchAllPrompts["fetchAllPrompts(locale, allCategories)"]
        fetchFeaturedPrompts["fetchFeaturedPrompts(locale)"]
        fetchPromptsByCategory["fetchPromptsByCategory(categoryId, categoryTitle, locale)"]
        processPromptImages["processPromptImages(item)"]
        fetchPromptCategories["fetchPromptCategories(locale)"]
        sortPrompts["sortPrompts(prompts, total?)"]
        findPromptByGitHubIssue["findPromptByGitHubIssue(issueNumber)"]
        createPrompt["createPrompt(data)"]
        updatePrompt["updatePrompt(id, data)"]
    end

    subgraph "scripts/generate-readme.ts"
        GEN_FA["fetchAllPrompts"]
        GEN_FPC["fetchPromptCategories"]
        GEN_SP["sortPrompts"]
    end

    subgraph "scripts/sync-approved-to-cms.ts"
        SYNC_FIND["findPromptByGitHubIssue"]
        SYNC_CREATE["createPrompt"]
        SYNC_UPDATE["updatePrompt"]
    end

    subgraph "scripts/utils/markdown-generator.ts"
        MD_FA["fetchAllPrompts"]
        MD_FPC["fetchPromptCategories"]
    end

    subgraph "Payload CMS /api"
        EP_PROMPTS["/api/prompts"]
        EP_CATEGORIES["/api/prompt-categories"]
        EP_MEDIA["/api/media"]
    end

    fetchAllPrompts --> fetchFeaturedPrompts
    fetchAllPrompts --> fetchPromptsByCategory
    fetchFeaturedPrompts --> processPromptImages
    fetchPromptsByCategory --> processPromptImages

    fetchFeaturedPrompts --> EP_PROMPTS
    fetchPromptsByCategory --> EP_PROMPTS
    fetchPromptCategories --> EP_CATEGORIES
    findPromptByGitHubIssue --> EP_PROMPTS
    createPrompt --> EP_PROMPTS
    updatePrompt --> EP_PROMPTS

    GEN_FA --> fetchAllPrompts
    GEN_FPC --> fetchPromptCategories
    GEN_SP --> sortPrompts
    MD_FA --> fetchAllPrompts
    MD_FPC --> fetchPromptCategories

    SYNC_FIND --> findPromptByGitHubIssue
    SYNC_CREATE --> createPrompt
    SYNC_UPDATE --> updatePrompt
```

Sources: [scripts/utils/cms-client.ts:1-509]()

---

## API Query Parameter Summary

All read functions use `qs-esm`'s `stringify` to serialize query parameters. The table below summarizes the filters each function applies.

| Function | `model` filter | Category filter | `limit` | `locale` |
|---|---|---|---|---|
| `fetchFeaturedPrompts` | `nano-banana-pro` | — | 30 | ✓ |
| `fetchPromptsByCategory` | `nano-banana-pro` | `imageCategories.useCases contains <id>` | 20 | ✓ |
| `findPromptByGitHubIssue` | `nano-banana-pro` | `sourceMeta.github_issue equals <n>` | 1 | ✗ |
| `fetchPromptCategories` | — | `campaign contains "nano-banana-pro-prompts"` | 9999 | ✓ |

Sources: [scripts/utils/cms-client.ts:161-196](), [scripts/utils/cms-client.ts:201-243](), [scripts/utils/cms-client.ts:310-342](), [scripts/utils/cms-client.ts:442-508]()

---

# Page: markdown-generator.ts

# markdown-generator.ts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



`scripts/utils/markdown-generator.ts` is the module responsible for assembling the full Markdown text of each localized README file. It receives sorted prompt data from the CMS client and produces a complete, locale-specific Markdown document by calling a series of section-builder functions, each of which delegates string lookup to the i18n layer.

This page covers only the Markdown generation module. For the upstream data-fetching functions (`fetchAllPrompts`, `sortPrompts`, etc.) see page [4.1](). For the translation strings and `t()` function see page [4.3](). For the orchestration script that calls `generateMarkdown` in a loop, see page [2.1]().

---

## Module Overview

**File:** `scripts/utils/markdown-generator.ts`

The module exports two public values:

| Export | Kind | Purpose |
|---|---|---|
| `SUPPORTED_LANGUAGES` | `LanguageConfig[]` | Ordered list of all 16 supported locales with display names and target filenames |
| `generateMarkdown` | function | Main entry point; assembles a full README string for one locale |

It also defines `MAX_REGULAR_PROMPTS_TO_DISPLAY` as a module-level constant that caps how many non-featured prompts appear inline in the README.

Sources: [scripts/utils/markdown-generator.ts:1-111]()

---

## SUPPORTED_LANGUAGES and LanguageConfig

[scripts/utils/markdown-generator.ts:15-38]()

The `LanguageConfig` interface has three fields:

| Field | Type | Purpose |
|---|---|---|
| `code` | `string` | BCP 47 locale code used for i18n lookups and URL prefixes |
| `name` | `string` | Display name rendered in the language navigation badges |
| `readmeFileName` | `string` | Output filename written to the repository root |

`SUPPORTED_LANGUAGES` is a constant array of 16 `LanguageConfig` objects. The order of the array determines the order of language badges rendered in every README. The English entry maps to `README.md`; all other locales map to `README_<code>.md`.

**Supported locales:**

| Code | Display Name | Output File |
|---|---|---|
| `en` | English | `README.md` |
| `zh` | 简体中文 | `README_zh.md` |
| `zh-TW` | 繁體中文 | `README_zh-TW.md` |
| `ja-JP` | 日本語 | `README_ja-JP.md` |
| `ko-KR` | 한국어 | `README_ko-KR.md` |
| `th-TH` | ไทย | `README_th-TH.md` |
| `vi-VN` | Tiếng Việt | `README_vi-VN.md` |
| `hi-IN` | हिन्दी | `README_hi-IN.md` |
| `es-ES` | Español | `README_es-ES.md` |
| `es-419` | Español (Latinoamérica) | `README_es-419.md` |
| `de-DE` | Deutsch | `README_de-DE.md` |
| `fr-FR` | Français | `README_fr-FR.md` |
| `it-IT` | Italiano | `README_it-IT.md` |
| `pt-BR` | Português (Brasil) | `README_pt-BR.md` |
| `pt-PT` | Português | `README_pt-PT.md` |
| `tr-TR` | Türkçe | `README_tr-TR.md` |

Sources: [scripts/utils/markdown-generator.ts:15-38]()

---

## Internal Types

`SortedPrompts` is a module-internal interface (not exported) that defines the shape of the data parameter accepted by `generateMarkdown`:

[scripts/utils/markdown-generator.ts:4-13]()

```
SortedPrompts {
  all:        Prompt[]
  featured:   Prompt[]
  regular:    Prompt[]
  stats:      { total: number; featured: number }
  categories?: FilterCategory[]
}
```

`Prompt` and `FilterCategory` are imported from `cms-client.ts`. The `all` field is present in the type but `generateMarkdown` only destructures `featured`, `regular`, `stats`, and `categories`.

Sources: [scripts/utils/markdown-generator.ts:1-13]()

---

## generateMarkdown

**Signature:** `generateMarkdown(data: SortedPrompts, total: number, locale: string = 'en'): string`

[scripts/utils/markdown-generator.ts:93-111]()

`total` is the full count of non-featured prompts as returned by the CMS (which may exceed `MAX_REGULAR_PROMPTS_TO_DISPLAY`). `data.regular` may be the same list; the function slices it internally.

The function:
1. Slices `regular` to at most `MAX_REGULAR_PROMPTS_TO_DISPLAY` entries.
2. Computes `hiddenCount = total - displayedRegular.length`.
3. Calls each section builder in order and concatenates the results.

**Section assembly order:**

```mermaid
flowchart TD
    A["generateMarkdown(data, total, locale)"] --> B["generateHeader(locale)"]
    B --> C["generateLanguageNavigation(locale)"]
    C --> D["generateGalleryCTA(categories, locale)"]
    D --> E["generateTOC(locale)"]
    E --> F["generateWhatIs(locale)"]
    F --> G["generateStats(stats, locale)"]
    G --> H["generateFeaturedSection(featured, locale)"]
    H --> I["generateAllPromptsSection(displayedRegular, hiddenCount, locale)"]
    I --> J["generateContribute(locale)"]
    J --> K["generateFooter(locale)"]
    K --> L["return md string"]
```

Sources: [scripts/utils/markdown-generator.ts:93-111]()

---

## Section Builder Functions

All section builders are unexported module-private functions. Each returns a Markdown string fragment.

**Module structure diagram:**

```mermaid
graph TD
    GM["generateMarkdown"] --> GH["generateHeader"]
    GM --> GLN["generateLanguageNavigation"]
    GM --> GCTA["generateGalleryCTA"]
    GM --> GTOC["generateTOC"]
    GM --> GWI["generateWhatIs"]
    GM --> GS["generateStats"]
    GM --> GFS["generateFeaturedSection"]
    GM --> GAPS["generateAllPromptsSection"]
    GM --> GC["generateContribute"]
    GM --> GF["generateFooter"]

    GCTA --> GCS["generateCategoriesSection"]
    GFS --> GPS["generatePromptSection"]
    GAPS --> GPS

    GPS --> CPC["cleanPromptContent"]
    GCTA --> GLP["getLocalePrefix"]
    GCS --> GLP
    GPS --> GLP
    GF --> GLP
    GAPS --> GLP

    GPS --> T["t() from i18n.ts"]
    GH --> T
    GLN --> T
    GCTA --> T
    GWI --> T
    GS --> T
    GFS --> T
    GAPS --> T
    GC --> T
    GF --> T
```

Sources: [scripts/utils/markdown-generator.ts:113-450]()

### generateHeader

[scripts/utils/markdown-generator.ts:113-131]()

Renders the repository title, badge row (Awesome, GitHub stars, license, CI status, PRs Welcome), subtitle, and copyright notice. All display strings come from `t()` calls with keys `aiRecommendPromo`, `title`, `subtitle`, and `copyright`.

### generateLanguageNavigation

[scripts/utils/markdown-generator.ts:133-159]()

Iterates `SUPPORTED_LANGUAGES` and emits one shields.io badge per locale. The current locale badge uses color `brightgreen` with text `Current`; all others use `lightgrey` with text `Click%20to%20View`. The badge links to each locale's `readmeFileName`.

### generateGalleryCTA

[scripts/utils/markdown-generator.ts:161-198]()

Emits the "View in Web Gallery" section including:
- A cover image (`public/images/nano-banana-pro-prompts-cover-en.png` or `-zh.png` depending on locale).
- A prominent gallery link using `getLocalePrefix(locale)` to build the URL.
- A feature-comparison table (GitHub README vs. youmind.com Gallery).
- Optionally, a categories section via `generateCategoriesSection`.

Cover image selection: `zh` and `zh-TW` locales use the `zh` variant; all others use `en`.

### generateCategoriesSection

[scripts/utils/markdown-generator.ts:200-221]()

Called from `generateGalleryCTA` when `categories.length > 0`. Groups `FilterCategory` items by `parentId === null` (parent categories, rendered as bold list items without links) and their children (rendered as linked list items). Category URLs are built as `https://youmind.com/<localePrefix>/nano-banana-pro-prompts?categories=<slug>`.

### generateTOC

[scripts/utils/markdown-generator.ts:343-364]()

Emits a fixed-structure table of contents with nine anchor links. Anchor targets use English GitHub slugs (e.g. `#-view-in-web-gallery`) regardless of locale, since GitHub auto-generates anchors from heading text and the headings themselves are translated.

### generateWhatIs

[scripts/utils/markdown-generator.ts:366-394]()

Emits the "What is Nano Banana Pro?" section with a feature bullet list and a Raycast integration subsection. All content is translated via `t()`.

### generateStats

[scripts/utils/markdown-generator.ts:319-341]()

Emits a centered Markdown table with three rows: total prompts, featured count, and last-updated timestamp. The timestamp is generated with `new Date().toLocaleString(locale, { timeZone: 'UTC', dateStyle: 'full', timeStyle: 'long' })`, so it reflects the build time in locale-appropriate formatting.

### generateFeaturedSection

[scripts/utils/markdown-generator.ts:277-288]()

Emits the `## 🔥 Featured Prompts` section. Returns an empty string if `featured` is empty. Delegates each prompt to `generatePromptSection`.

### generateAllPromptsSection

[scripts/utils/markdown-generator.ts:290-317]()

Emits `## 📋 All Prompts` followed by all entries in `displayedRegular`. If `hiddenCount > 0`, appends a `## 📚 More Prompts Available` notice with the count and a link to the web gallery. The hardcoded sentence "Due to GitHub's content length limitations, we can only display the first `MAX_REGULAR_PROMPTS_TO_DISPLAY` regular prompts…" is not translated.

### generatePromptSection

[scripts/utils/markdown-generator.ts:223-275]()

The core per-prompt renderer. Produces:

| Element | Source |
|---|---|
| Title heading | `prompt.title` |
| Language badge | `prompt.language.toUpperCase()` |
| Featured badge | `prompt.featured` flag |
| Raycast badge | presence of `{argument` substring in cleaned content |
| Description | `prompt.description` |
| Prompt code block | `cleanPromptContent(prompt.translatedContent \|\| prompt.content)` |
| Images | `prompt.sourceMedia[]` array, `width=700` for featured, `width=600` for regular |
| Details block | author name+link, source link, published date, language |
| Try it now link | `https://youmind.com/<localePrefix>/nano-banana-pro-prompts?id=<prompt.id>` |

Published date is formatted with `new Date(prompt.sourcePublishedAt).toLocaleDateString(locale, { year, month, day })`.

### generateContribute

[scripts/utils/markdown-generator.ts:396-416]()

Emits the contribution instructions as a numbered list linking to the GitHub issue template URL for `submit-prompt.yml`.

### generateFooter

[scripts/utils/markdown-generator.ts:418-450]()

Emits the license section, acknowledgements, star history chart, and a centered action bar. Embeds `new Date().toISOString()` as a sub-caption timestamp.

Sources: [scripts/utils/markdown-generator.ts:113-450]()

---

## Utility Functions

### cleanPromptContent

[scripts/utils/markdown-generator.ts:67-91]()

Strips Markdown code-fence markers that may have been stored in the CMS alongside the raw prompt text. Handles four cases in order:

1. Leading ` ``` ` or ` ```<language> ` at the start of the string.
2. Trailing ` ``` ` at the end of the string.
3. Embedded code-fence lines in the middle of multi-line content.
4. Leading/trailing whitespace via `.trim()`.

This prevents double-fencing when `generatePromptSection` wraps the content in its own ` ``` ` block.

### getLocalePrefix

[scripts/utils/markdown-generator.ts:46-55]()

Maps internal locale codes to URL path segments used on `youmind.com`:

| Input `locale` | Output URL prefix |
|---|---|
| `en` | `en-US` |
| `zh` | `zh-CN` |
| anything else | unchanged (e.g. `zh-TW`, `ja-JP`) |

Used in gallery links, category links, per-prompt "Try it now" links, and the footer action bar.

Sources: [scripts/utils/markdown-generator.ts:46-91]()

---

## MAX_REGULAR_PROMPTS_TO_DISPLAY

[scripts/utils/markdown-generator.ts:40]()

```
const MAX_REGULAR_PROMPTS_TO_DISPLAY = 120;
```

A hard cap on the number of non-featured prompts rendered inline in any README. When the CMS contains more than 120 regular prompts, `generateAllPromptsSection` shows only the first 120 and appends a gallery link directing readers to the full collection. The `hiddenCount` is calculated as `total - displayedRegular.length`, where `total` is the complete count passed by the caller (not the length of the sliced array).

Sources: [scripts/utils/markdown-generator.ts:40](), [scripts/utils/markdown-generator.ts:96-98](), [scripts/utils/markdown-generator.ts:300-313]()

---

## Data Flow Through generateMarkdown

**Diagram: Data inputs and outputs of generateMarkdown**

```mermaid
flowchart LR
    CMS["cms-client.ts\nsortPrompts() result"] -- "SortedPrompts\n(featured, regular,\nstats, categories)" --> GM["generateMarkdown\n(markdown-generator.ts)"]
    TOTAL["total: number\n(full CMS count)"] --> GM
    LOCALE["locale: string\ne.g. 'ja-JP'"] --> GM
    I18N["i18n.ts\nt() function"] --> GM
    GM -- "Markdown string" --> GEN["generate-readme.ts\nwrites to readmeFileName"]
```

Sources: [scripts/utils/markdown-generator.ts:93-111](), [scripts/utils/i18n.ts:1342-1364]()

---

## Relationship to Other Modules

```mermaid
graph LR
    GEN["scripts/generate-readme.ts"] -- "imports SUPPORTED_LANGUAGES,\ngenerateMarkdown" --> MDGEN["scripts/utils/markdown-generator.ts"]
    MDGEN -- "imports t()" --> I18N["scripts/utils/i18n.ts"]
    MDGEN -- "imports Prompt,\nFilterCategory" --> CMS["scripts/utils/cms-client.ts"]
    GEN -- "imports fetchAllPrompts,\nfetchPromptCategories,\nsortPrompts" --> CMS
```

`markdown-generator.ts` does not call the CMS directly; it only uses the `Prompt` and `FilterCategory` type definitions from `cms-client.ts`. All network I/O happens upstream in `generate-readme.ts` before `generateMarkdown` is invoked.

Sources: [scripts/utils/markdown-generator.ts:1-2]()

---

# Page: i18n.ts

# i18n.ts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



`scripts/utils/i18n.ts` is the internationalization module for the README generation pipeline. It provides the `Translation` interface, a catalog of 16 locale objects, the `I18N` lookup map, and the `t()` function used by `markdown-generator.ts` to produce localized README content. This page covers the interface contract, each supported locale, and the `t()` function's resolution and substitution logic.

For how `t()` is called during README generation, see [4.2](#4.2). For the list of supported language codes and their output filenames, also see [4.2](#4.2).

---

## Translation Interface

[scripts/utils/i18n.ts:1-91]()

The `Translation` interface defines the complete set of string keys that every locale object must supply. All keys are typed as `string`. The table below groups them by the README section they serve.

| Group | Keys |
|---|---|
| **Header / promo** | `title`, `subtitle`, `copyright`, `gemini3Promo`, `aiRecommendPromo`, `christmasPromo` |
| **Gallery CTA table** | `viewInGallery`, `browseGallery`, `galleryFeatures`, `githubReadme`, `youmindGallery`, `visualLayout`, `linearList`, `masonryGrid`, `search`, `ctrlFOnly`, `fullTextSearch`, `aiGenerate`, `aiOneClickGen`, `mobile`, `basic`, `fullyResponsive`, `categories`, `categoryBrowsing`, `browseByCategory` |
| **Gallery features list** | `galleryFeature1`, `galleryFeature2`, `galleryFeature3`, `galleryFeature4` |
| **Section headings** | `toc`, `whatIs`, `stats`, `featuredPrompts`, `allPrompts`, `howToContribute`, `license`, `acknowledgements`, `starHistory` |
| **Stats table** | `totalPrompts`, `lastUpdated`, `metric`, `count`, `featured` |
| **Prompt entry** | `description`, `prompt`, `generatedImages`, `details`, `author`, `source`, `published`, `tryItNow`, `handPicked`, `sortedByDate` |
| **Overflow / more prompts** | `morePrompts`, `morePromptsDesc`, `viewAll` |
| **"What is" section** | `whatIsIntro`, `multimodalUnderstanding`, `highQualityGeneration`, `fastIteration`, `diverseStyles`, `preciseControl`, `complexScenes`, `learnMore`, `raycastIntegration`, `raycastDescription`, `example`, `raycastExample`, `raycastUsage` |
| **Contribute section** | `welcomeContributions`, `githubIssue`, `submitNewPrompt`, `fillForm`, `submitWait`, `approvedSync`, `appearInReadme`, `note`, `noteContent`, `seeContributing` |
| **Footer** | `licensedUnder`, `autoGenerated`, `submitPrompt`, `starRepo` |

Sources: [scripts/utils/i18n.ts:1-91]()

---

## Locale Objects and the I18N Map

[scripts/utils/i18n.ts:93-1340]()

Each locale is a `const` object that satisfies the `Translation` interface. Most locales use the spread-and-override pattern to inherit from a base object, reducing duplication.

| Variable | Base | Locale codes in `I18N` |
|---|---|---|
| `en` | *(fully defined)* | `'en'` |
| `zh` | *(fully defined)* | `'zh'` |
| `zhTW` | spreads `zh`, overrides with Traditional Chinese | `'zh-TW'` |
| `ja` | spreads `en` | `'ja-JP'` |
| `ko` | spreads `en` | `'ko-KR'` |
| `de` | spreads `en` | `'de-DE'` |
| `fr` | spreads `en` | `'fr-FR'` |
| `es` | spreads `en` | `'es-ES'`, `'es-419'` |
| `it` | spreads `en` | `'it-IT'` |
| `pt` | spreads `en` | `'pt-BR'`, `'pt-PT'` |
| `tr` | spreads `en` | `'tr-TR'` |
| `vi` | spreads `en` | `'vi-VN'` |
| `th` | spreads `en` | `'th-TH'` |
| `hi` | spreads `en` | `'hi-IN'` |

The `I18N` map is declared at [scripts/utils/i18n.ts:1323-1340]() as `Record<string, Translation>`. Two entries deliberately point to the same object as their counterpart:

- `'es-419'` → `es` (same object as `'es-ES'`)
- `'pt-PT'` → `pt` (same object as `'pt-BR'`)

These are aliased in the map, but the `t()` function also contains explicit fallback branches for these codes (see below).

**Locale object inheritance diagram**

```mermaid
graph TD
    EN["en\n(fully defined)"]
    ZH["zh\n(fully defined)"]
    ZHTW["zhTW\n(spreads zh)"]
    JA["ja\n(spreads en)"]
    KO["ko\n(spreads en)"]
    DE["de\n(spreads en)"]
    FR["fr\n(spreads en)"]
    ES["es\n(spreads en)"]
    IT["it\n(spreads en)"]
    PT["pt\n(spreads en)"]
    TR["tr\n(spreads en)"]
    VI["vi\n(spreads en)"]
    TH["th\n(spreads en)"]
    HI["hi\n(spreads en)"]

    EN --> JA
    EN --> KO
    EN --> DE
    EN --> FR
    EN --> ES
    EN --> IT
    EN --> PT
    EN --> TR
    EN --> VI
    EN --> TH
    EN --> HI
    ZH --> ZHTW
```

Sources: [scripts/utils/i18n.ts:93-1340]()

---

## The `t()` Function

[scripts/utils/i18n.ts:1342-1364]()

`t` is the single exported lookup function consumed by `markdown-generator.ts`.

**Signature**

```
t(key: keyof Translation, locale: string, params?: Record<string, string>): string
```

### Fallback Resolution

The function resolves a translated string in three ordered steps:

**Resolution diagram**

```mermaid
flowchart TD
    A["t(key, locale, params)"]
    B{"I18N[locale] exists\nand has key?"}
    C["use I18N[locale][key]"]
    D{"locale === 'es-419'?"}
    E["use I18N['es-ES'][key]\nor en[key]"]
    F{"locale === 'pt-PT'?"}
    G["use I18N['pt-BR'][key]\nor en[key]"]
    H["use en[key]\nor key itself"]
    PARAMS{"params\nprovided?"}
    REPLACE["replace {{name}}\nwith params[name]"]
    RETURN["return text"]

    A --> B
    B -- yes --> C
    B -- no --> D
    D -- yes --> E
    D -- no --> F
    F -- yes --> G
    F -- no --> H
    C --> PARAMS
    E --> PARAMS
    G --> PARAMS
    H --> PARAMS
    PARAMS -- yes --> REPLACE
    PARAMS -- no --> RETURN
    REPLACE --> RETURN
```

In code terms ([scripts/utils/i18n.ts:1346-1356]()):

1. **Exact match**: `I18N[locale]` is checked; if the locale key exists in the map and the specific translation key is truthy, that string is used.
2. **Regional Spanish fallback**: if `locale === 'es-419'`, look in `I18N['es-ES']` then fall back to `en`.
3. **Portuguese fallback**: if `locale === 'pt-PT'`, look in `I18N['pt-BR']` then fall back to `en`.
4. **Default English fallback**: all other unrecognized locales resolve through `en[key]`, or if that is also absent, the raw key string is returned as-is.

### Parameter Substitution

[scripts/utils/i18n.ts:1358-1362]()

After the string is resolved, if `params` is provided, the function runs a `replace` over the text using the pattern `/\{\{(\w+)\}\}/g`. Each `{{name}}` placeholder is replaced with `params[name]`. If `params[name]` is `undefined`, the placeholder is left intact as `{{name}}`.

This syntax is currently used for the `christmasPromo` key, which contains `{{link}}`:

```
'🎄 ... click [here 🔗]({{link}}) to try it out 🎁'
```

A caller passes `params: { link: 'https://...' }` to substitute the URL at call time.

### Usage in markdown-generator.ts

The `t()` function is called throughout `markdown-generator.ts` with a `locale` string passed down from `generateMarkdown`. Every section-building helper (`generateHeader`, `generateStats`, `generatePromptSection`, etc.) receives `locale` and calls `t(key, locale)` inline to obtain the correct string.

**Call-site diagram**

```mermaid
graph LR
    GM["generateMarkdown(data, total, locale)"]
    GH["generateHeader(locale)"]
    GNAV["generateLanguageNavigation(locale)"]
    GCTA["generateGalleryCTA(categories, locale)"]
    GTOC["generateTOC(locale)"]
    GWHAT["generateWhatIs(locale)"]
    GSTAT["generateStats(stats, locale)"]
    GFEAT["generateFeaturedSection(featured, locale)"]
    GALL["generateAllPromptsSection(regular, hiddenCount, locale)"]
    GCON["generateContribute(locale)"]
    GFOOT["generateFooter(locale)"]
    GPROMPT["generatePromptSection(prompt, index, locale)"]
    T["t(key, locale, params?)"]

    GM --> GH
    GM --> GNAV
    GM --> GCTA
    GM --> GTOC
    GM --> GWHAT
    GM --> GSTAT
    GM --> GFEAT
    GM --> GALL
    GM --> GCON
    GM --> GFOOT
    GFEAT --> GPROMPT
    GALL --> GPROMPT

    GH --> T
    GCTA --> T
    GTOC --> T
    GWHAT --> T
    GSTAT --> T
    GFEAT --> T
    GPROMPT --> T
    GCON --> T
    GFOOT --> T
```

Sources: [scripts/utils/markdown-generator.ts:1-451](), [scripts/utils/i18n.ts:1342-1364]()

---

# Page: sync-approved-to-cms.ts and image-uploader.ts

# sync-approved-to-cms.ts and image-uploader.ts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)
- [scripts/utils/image-uploader.ts](scripts/utils/image-uploader.ts)

</details>



This page documents the two scripts responsible for ingesting an approved GitHub issue submission into the CMS: `scripts/sync-approved-to-cms.ts` (the orchestrator) and `scripts/utils/image-uploader.ts` (the image upload helper). Together they form the write side of the CMS sync pipeline.

For the GitHub Actions workflow that invokes these scripts, see [GitHub Workflows](#5). For the CMS API functions they call (`createPrompt`, `updatePrompt`, `findPromptByGitHubIssue`), see [cms-client.ts](#4.1). For the overall pipeline overview, see [CMS Sync Pipeline](#2.2).

---

## Overview

When a maintainer adds the `approved` label to a `prompt-submission` issue, the `sync-approved-to-cms.yml` workflow runs `scripts/sync-approved-to-cms.ts`. The script:

1. Reads the raw issue body from the `ISSUE_BODY` environment variable.
2. Parses it into structured `IssueFields`.
3. Uploads each image URL to the CMS via `uploadImageToCMS`.
4. Creates or updates the prompt record in the CMS.
5. Closes the GitHub issue.

**Entry point:** `main()` in [scripts/sync-approved-to-cms.ts:116-244]()

---

## Data Structures

### IssueFields

`IssueFields` is the parsed representation of a single issue body. It maps directly to the fields defined in the `submit-prompt.yml` issue template.

[scripts/sync-approved-to-cms.ts:9-24]()

| Field | Type | Description |
|---|---|---|
| `prompt_title` | `string` | Title of the prompt |
| `prompt` | `string` | The raw prompt text |
| `need_reference_images` | `string` | `"true"` or `"false"` from a dropdown |
| `description` | `string` | Short description of the prompt |
| `image_urls` | `string` | Newline-separated list of image URLs |
| `author_name` | `string` | Display name of the prompt author |
| `author_link` | `string` | URL to the author's profile |
| `source_link` | `string` | URL to the original source post |
| `language` | `string` | Language code (after mapping) |

Several fields have alternate names that appear in the raw issue body. The alternate names are resolved via `FIELD_NAME_MAP`.

---

### FIELD_NAME_MAP

The GitHub issue template uses human-readable section headings (e.g. `### Generated Image URLs`). When parsed, these become lowercased, underscore-separated keys (e.g. `generated_image_urls`). `FIELD_NAME_MAP` normalizes these back to the canonical `IssueFields` keys.

[scripts/sync-approved-to-cms.ts:27-33]()

| Raw parsed key | Canonical key |
|---|---|
| `generated_image_urls` | `image_urls` |
| `original_author` | `author_name` |
| `author_profile_link` | `author_link` |
| `prompt_language` | `language` |
| `need_reference_images_` | `need_reference_images` |

The trailing underscore variant (`need_reference_images_`) arises because the section heading `### Need Reference Images` produces a trailing underscore when the heading ends with a space before the newline.

Sources: [scripts/sync-approved-to-cms.ts:27-33]()

---

### LANGUAGE_MAP

`LANGUAGE_MAP` converts the human-readable language selection from the issue form into a locale code stored in the CMS. The `parseLanguage()` helper uses it; if the input does not match any key, it defaults to `'en'`.

[scripts/sync-approved-to-cms.ts:36-57]()

| Issue form value | Locale code |
|---|---|
| `English` | `en` |
| `Chinese (中文)` | `zh` |
| `Traditional Chinese (繁體中文)` | `zh-TW` |
| `Japanese (日本語)` | `ja-JP` |
| `Korean (한국어)` | `ko-KR` |
| `Thai (ไทย)` | `th-TH` |
| `Vietnamese (Tiếng Việt)` | `vi-VN` |
| `Hindi (हिन्दी)` | `hi-IN` |
| `Spanish (Español)` | `es-ES` |
| `Latin American Spanish (Español Latinoamérica)` | `es-419` |
| `German (Deutsch)` | `de-DE` |
| `French (Français)` | `fr-FR` |
| `Italian (Italiano)` | `it-IT` |
| `Brazilian Portuguese (Português do Brasil)` | `pt-BR` |
| `European Portuguese (Português)` | `pt-PT` |
| `Turkish (Türkçe)` | `tr-TR` |

Sources: [scripts/sync-approved-to-cms.ts:36-53]()

---

## Functions

### parseIssue

```
async function parseIssue(issueBody: string): Promise<IssueFields>
```

[scripts/sync-approved-to-cms.ts:71-114]()

Parses the raw Markdown issue body into an `IssueFields` object. The algorithm:

1. Splits the body by newline.
2. Treats any line starting with `### ` as the start of a new field section. The heading text becomes the field key by lowercasing and replacing whitespace runs with `_`.
3. Accumulates subsequent lines as the field value until the next `### ` heading.
4. After collecting all raw key/value pairs, applies `FIELD_NAME_MAP` to normalize keys.
5. Calls `cleanFieldValue` on every value before storing it.
6. Retains both the original and canonical key names for backward compatibility.

**Merge behavior:** If both a raw key and its mapped canonical key are present (e.g. both `generated_image_urls` and `image_urls` appear), the mapped field value is preferred, but only if it has content.

Sources: [scripts/sync-approved-to-cms.ts:71-114]()

---

### cleanFieldValue

```
function cleanFieldValue(value: string | undefined): string | undefined
```

[scripts/sync-approved-to-cms.ts:62-69]()

Strips whitespace and returns `undefined` for:
- Empty strings
- The literal string `_No response_` — the placeholder GitHub inserts when a required form field is left blank.

This ensures that optional CMS fields are omitted rather than set to a placeholder string.

Sources: [scripts/sync-approved-to-cms.ts:62-69]()

---

### main (orchestration)

```
async function main(): Promise<void>
```

[scripts/sync-approved-to-cms.ts:116-244]()

**Diagram: main() orchestration flow**

```mermaid
flowchart TD
    A["main()"] --> B["Read ISSUE_NUMBER\nfrom env"]
    B --> C["octokit.issues.get()\nfetch issue metadata + labels"]
    C --> D{"Has 'prompt-submission' label?"}
    D -->|"No"| E["process.exit(0)\nskip silently"]
    D -->|"Yes"| F["parseIssue(ISSUE_BODY)\n→ IssueFields"]
    F --> G["Split image_urls by newline\nfilter valid http URLs"]
    G --> H["for each URL:\nuploadImageToCMS(url)\n→ Media.id"]
    H --> I["findPromptByGitHubIssue(issueNumber)\n→ existingPrompt or null"]
    I --> J{"existingPrompt?"}
    J -->|"Yes"| K["updatePrompt(existingPrompt.id, promptData)"]
    J -->|"No"| L["createPrompt(promptData)"]
    K --> M["octokit.issues.update(state=closed)\nif issue still open"]
    L --> M
    M --> N["Done"]
```

Sources: [scripts/sync-approved-to-cms.ts:116-244]()

**promptData construction**

The `promptData` object passed to `createPrompt` or `updatePrompt` is built as follows:

| `Prompt` field | Source |
|---|---|
| `model` | Hard-coded `'nano-banana-pro'` |
| `title` | `fields.prompt_title` |
| `content` | `fields.prompt` |
| `description` | `fields.description` |
| `sourceMedia` | Original image URLs from `fields.image_urls` |
| `media` | Array of `Media.id` values returned by `uploadImageToCMS` |
| `author.name` | `fields.author_name` |
| `author.link` | `fields.author_link` (omitted if empty) |
| `language` | `parseLanguage(fields.language \|\| fields.prompt_language)` |
| `sourcePublishedAt` | `issue.data.created_at` from GitHub API |
| `sourceMeta.github_issue` | `issueNumber` (used for deduplication lookup) |
| `sourceLink` | `fields.source_link` (omitted if empty) |
| `needReferenceImages` | `fields.need_reference_images === 'true'` |

`sourceMedia` stores the original user-supplied URLs for reference. `media` is the CMS relation field pointing to the uploaded `Media` documents. Both are populated from the same source image list.

Sources: [scripts/sync-approved-to-cms.ts:186-214]()

---

## image-uploader.ts

### uploadImageToCMS

```
async function uploadImageToCMS(imageUrl: string): Promise<Media>
```

[scripts/utils/image-uploader.ts:12-56]()

Downloads an image from an external URL and uploads it to the CMS `/api/media` endpoint.

**Diagram: uploadImageToCMS data flow**

```mermaid
sequenceDiagram
    participant "sync-approved-to-cms.ts" as SYNC
    participant "uploadImageToCMS" as UPL
    participant "External URL" as EXT
    participant "CMS /api/media" as CMS

    SYNC->>"uploadImageToCMS": "imageUrl: string"
    "uploadImageToCMS"->>"External URL": "fetch(imageUrl)"
    "External URL"-->>"uploadImageToCMS": "ArrayBuffer + content-type header"
    "uploadImageToCMS"->>"uploadImageToCMS": "extract filename from URL path\n(strip query string)"
    "uploadImageToCMS"->>"uploadImageToCMS": "new Blob([buffer], {type})\nformData.append('file', blob, filename)"
    "uploadImageToCMS"->>"CMS /api/media": "POST with Authorization header\nand multipart FormData body"
    "CMS /api/media"-->>"uploadImageToCMS": "{ doc: Media }"
    "uploadImageToCMS"-->>SYNC: "Media object (contains Media.id)"
```

Sources: [scripts/utils/image-uploader.ts:12-56]()

**Steps in detail:**

1. `fetch(imageUrl)` — downloads the image. Throws if the response is not OK.
2. `imageResponse.arrayBuffer()` — reads the body into memory.
3. `contentType` — taken from the `content-type` response header, defaulting to `image/jpeg`.
4. `filename` — extracted by taking the last path segment of the URL and stripping any query string parameters.
5. A `Blob` is constructed from the buffer and appended to a `FormData` instance under the key `'file'`.
6. `POST ${CMS_HOST}/api/media` — the `Authorization` header uses the same `users API-Key` scheme as `cms-client.ts`. The `Content-Type` header is **not** set manually, allowing the `fetch` implementation to assign the correct multipart boundary.
7. The response body is parsed as `{ doc: Media }` and the `Media` object is returned.

If any step throws, the error propagates to the caller in `main()`. `main()` catches per-image errors and continues with the remaining images rather than aborting the whole sync.

Sources: [scripts/utils/image-uploader.ts:12-56](), [scripts/sync-approved-to-cms.ts:162-170]()

---

## Module Dependency Map

**Diagram: sync-approved-to-cms.ts module relationships**

```mermaid
graph TD
    SYNC["scripts/sync-approved-to-cms.ts\nmain()\nparseIssue()\ncleanFieldValue()\nparseLanguage()"]
    OCTOKIT["@octokit/rest\noctokit.issues.get()\noctokit.issues.update()"]
    IMG["scripts/utils/image-uploader.ts\nuploadImageToCMS()"]
    CMS["scripts/utils/cms-client.ts\nfindPromptByGitHubIssue()\ncreatePrompt()\nupdatePrompt()"]
    CMSSRV["Payload CMS\nPOST /api/media\nGET /api/prompts\nPOST /api/prompts\nPATCH /api/prompts/:id"]
    GH["GitHub API\nGET /repos/.../issues/:number\nPATCH /repos/.../issues/:number"]

    SYNC -->|"imports"| IMG
    SYNC -->|"imports"| CMS
    SYNC -->|"uses"| OCTOKIT
    IMG -->|"POST /api/media"| CMSSRV
    CMS -->|"GET /api/prompts\nPOST /api/prompts\nPATCH /api/prompts/:id"| CMSSRV
    OCTOKIT -->|"REST calls"| GH
```

Sources: [scripts/sync-approved-to-cms.ts:1-6](), [scripts/utils/image-uploader.ts:1-4]()

---

## Environment Variables

Both files read their CMS credentials from environment variables set by the workflow.

| Variable | Used by | Purpose |
|---|---|---|
| `CMS_HOST` | `image-uploader.ts`, `cms-client.ts` | Base URL of the Payload CMS instance |
| `CMS_API_KEY` | `image-uploader.ts`, `cms-client.ts` | API key for the `users API-Key` authorization scheme |
| `GITHUB_TOKEN` | `sync-approved-to-cms.ts` | Authenticates Octokit for issue reads and updates |
| `ISSUE_NUMBER` | `sync-approved-to-cms.ts` | The GitHub issue number being processed |
| `ISSUE_BODY` | `sync-approved-to-cms.ts` | The raw Markdown body of the issue |
| `GITHUB_REPOSITORY` | `sync-approved-to-cms.ts` | `owner/repo` string used to construct Octokit calls |

Sources: [scripts/sync-approved-to-cms.ts:116-131](), [scripts/utils/image-uploader.ts:4-5]()

---

# Page: GitHub Workflows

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

# Page: Configuration and Setup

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