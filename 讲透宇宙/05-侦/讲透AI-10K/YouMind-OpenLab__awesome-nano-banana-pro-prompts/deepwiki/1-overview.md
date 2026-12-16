<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-nano-banana-pro-prompts · page 1 Overview · fetched 2026-11-19 -->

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

