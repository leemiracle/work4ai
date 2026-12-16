<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · page 3 Automation Pipeline · fetched 2026-11-19 -->

# Automation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sync-approved-to-cms.yml](.github/workflows/sync-approved-to-cms.yml)
- [.github/workflows/update-readme.yml](.github/workflows/update-readme.yml)
- [scripts/generate-readme.ts](scripts/generate-readme.ts)
- [scripts/sync-approved-to-cms.ts](scripts/sync-approved-to-cms.ts)

</details>



The **Automation Pipeline** is the architectural backbone of the `awesome-gpt-image-2` repository. It ensures that the localized README files and the web gallery remain synchronized with the underlying Payload CMS data. The system is designed to be "hands-off," using GitHub Actions to handle periodic updates and community-driven content ingestion.

### High-Level Architecture

The pipeline bridges three distinct environments: **GitHub Issues** (for community submissions), **Payload CMS** (the source of truth for prompt data), and the **GitHub Repository** (where localized READMEs are hosted).

```mermaid
graph TD
    subgraph "GitHub Interface"
        Issue["GitHub Issue (Submission)"]
        README["README_*.md (16 Locales)"]
    end

    subgraph "Automation Scripts (TypeScript)"
        SyncScript["sync-approved-to-cms.ts"]
        GenScript["generate-readme.ts"]
    end

    subgraph "Data Layer"
        CMS[("Payload CMS")]
    end

    Issue -- "Label: 'approved'" --> SyncScript
    SyncScript -- "POST /api/prompts" --> CMS
    CMS -- "GET /api/prompts" --> GenScript
    GenScript -- "fs.writeFileSync" --> README
```
**Sources:**
- [.github/workflows/sync-approved-to-cms.yml:1-59]()
- [.github/workflows/update-readme.yml:1-68]()
- [scripts/generate-readme.ts:13-55]()
- [scripts/sync-approved-to-cms.ts:116-173]()

---

### Workflow Components

The automation logic is split into two primary functional paths: **Content Ingestion** and **Content Distribution**.

#### 1. Content Ingestion (Issue to CMS)
When a user submits a prompt via the GitHub Issue template, the system waits for a maintainer to apply the `approved` label. This triggers a synchronization script that parses the natural language issue body into structured data for the CMS.

*   **Trigger:** `labeled` event on GitHub Issues [.github/workflows/sync-approved-to-cms.yml:3-5]().
*   **Logic:** Uses `parseIssue()` to convert Markdown headers (e.g., `### Prompt Title`) into key-value pairs [.scripts/sync-approved-to-cms.ts:71-114]().
*   **Mapping:** Uses `FIELD_NAME_MAP` to normalize user-facing labels to database fields [.scripts/sync-approved-to-cms.ts:27-33]().
*   **Image Handling:** Downloads images from URLs provided in the issue and uploads them to the CMS media library using `uploadImageToCMS()` [.scripts/sync-approved-to-cms.ts:160-170]().

For details on the submission logic, see [TypeScript Scripts](#3.2).

#### 2. Content Distribution (CMS to README)
To keep the repository's 16 localized README files updated, a scheduled job fetches the latest prompts from the CMS and regenerates the Markdown files.

*   **Schedule:** Runs twice daily via cron (`0 0,12 * * *`) [.github/workflows/update-readme.yml:4-6]().
*   **Localization:** Iterates through `SUPPORTED_LANGUAGES`, fetching localized content for each locale [.scripts/generate-readme.ts:16-17]().
*   **Generation:** Calls `generateMarkdown()` to build the visual grid and category sections seen in the repository [.scripts/generate-readme.ts:35-39]().
*   **Persistence:** Commits changes back to the `main` branch with a retry mechanism to handle concurrent push conflicts [.github/workflows/update-readme.yml:57-65]().

For details on the generation process, see [GitHub Actions Workflows](#3.1).

---

### System Entity Mapping

The following diagram maps the high-level automation concepts to specific code entities and API endpoints.

```mermaid
classDiagram
    class GitHub_Actions {
        update-readme.yml
        sync-approved-to-cms.yml
    }
    class TypeScript_Scripts {
        generate-readme.ts
        sync-approved-to-cms.ts
        parseIssue()
        generateMarkdown()
    }
    class Payload_CMS_API {
        /api/prompts
        /api/media
        /api/prompt-categories
    }

    GitHub_Actions --> TypeScript_Scripts : executes via npx tsx
    TypeScript_Scripts --> Payload_CMS_API : fetchAllPrompts()
    TypeScript_Scripts --> Payload_CMS_API : uploadImageToCMS()
```
**Sources:**
- [.github/workflows/update-readme.yml:41]()
- [.github/workflows/sync-approved-to-cms.yml:47]()
- [scripts/generate-readme.ts:4-11]()
- [scripts/sync-approved-to-cms.ts:3-4]()

---

### Sub-Pages

| Page | Description |
| :--- | :--- |
| **[GitHub Actions Workflows](#3.1)** | Technical breakdown of YAML configurations, cron schedules, and permission scopes for the four primary workflows. |
| **[TypeScript Scripts](#3.2)** | Detailed documentation of the parsing logic, field mapping, and Markdown generation engine. |
| **[CMS Integration (Payload CMS)](#3.3)** | Overview of the Payload CMS data models, API authentication, and media management. |

---

