<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · page 6 Local Development Setup · fetched 2026-11-19 -->

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/LOCAL_DEVELOPMENT.md](docs/LOCAL_DEVELOPMENT.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [tsconfig.json](tsconfig.json)

</details>



This page provides a technical guide for developers to configure and run the automation scripts within the `awesome-gpt-image-2` repository locally. The setup allows for testing README generation and issue synchronization before deploying changes to GitHub Actions.

## Prerequisites

To run the automation pipeline locally, the following environment is required:

*   **Node.js**: Version 20 or higher [docs/LOCAL_DEVELOPMENT.md:5-5]().
*   **Package Manager**: `pnpm` is recommended (as specified in the lockfile and package configuration), though `npm` is supported [package.json:21-21](), [docs/LOCAL_DEVELOPMENT.md:6-6]().
*   **CMS Access**: Credentials for a Payload CMS instance [docs/LOCAL_DEVELOPMENT.md:7-7]().

## Installation

Install the project dependencies using the following command:

```bash
pnpm install
```
Sources: [docs/LOCAL_DEVELOPMENT.md:14-14](), [package.json:10-21]()

## Environment Configuration

The scripts rely on environment variables to authenticate with the CMS and GitHub. A template is provided in `.env.example` [package.json:1-3]().

### Required Variables (Core)
These are mandatory for running the README generation script (`pnpm run generate`).

| Variable | Description |
| :--- | :--- |
| `CMS_HOST` | The base URL of the Payload CMS instance (e.g., `https://your-cms-host.com`) |
| `CMS_API_KEY` | The API key used for authenticated requests to CMS endpoints |

### Optional Variables (Issue Sync)
These are required only if you are testing the `sync-approved-to-cms.ts` script locally.

| Variable | Description |
| :--- | :--- |
| `GITHUB_TOKEN` | A Personal Access Token (classic) with `repo` scope |
| `GITHUB_REPOSITORY` | The target repository (e.g., `YouMind-OpenLab/awesome-gpt-image-2`) |
| `ISSUE_NUMBER` | The ID of the GitHub Issue to parse and sync |
| `ISSUE_BODY` | (Optional) Mock issue content for local testing |

Sources: [docs/LOCAL_DEVELOPMENT.md:29-68](), [.env.example:1-3]()

## Available Scripts

The project defines two primary entry points in `package.json` [package.json:6-9]():

### 1. README Generation
```bash
pnpm run generate
```
This executes `tsx scripts/generate-readme.ts`. It fetches prompt data from the CMS, iterates through 16 locales, and regenerates the localized `README.md` files [docs/LOCAL_DEVELOPMENT.md:38-47]().

### 2. Issue Synchronization
```bash
pnpm run sync
```
This executes `tsx scripts/sync-approved-to-cms.ts`. It parses a specific GitHub issue, uploads associated media to the CMS, and creates a new Prompt record [docs/LOCAL_DEVELOPMENT.md:80-83]().

## Technical Implementation

### Environment Variable Loading
Both scripts utilize `dotenv` to load variables from the `.env` file into `process.env` at the very start of execution [docs/LOCAL_DEVELOPMENT.md:94-98]().

**Variable Priority:**
1.  **System Environment Variables**: Highest priority (overrides `.env`) [docs/LOCAL_DEVELOPMENT.md:104-104]().
2.  **`.env` File**: Loaded by `dotenv/config` [docs/LOCAL_DEVELOPMENT.md:105-105]().
3.  **Defaults**: Hardcoded values within the scripts [docs/LOCAL_DEVELOPMENT.md:106-106]().

### Data Flow: Local Development

The following diagram illustrates how the local environment interacts with external services during script execution.

**System Entity Mapping**
"Natural Language Space" -> "Code Entity Space"
*   **Config Loader** -> `dotenv/config` [docs/LOCAL_DEVELOPMENT.md:97-97]()
*   **README Script** -> `scripts/generate-readme.ts` [package.json:7-7]()
*   **Sync Script** -> `scripts/sync-approved-to-cms.ts` [package.json:8-8]()
*   **HTTP Client** -> `node-fetch` [package.json:18-18]()

```mermaid
graph TD
    subgraph "Local Environment"
        ENV[".env file"] -->|loads| PROC["process.env"]
        PROC -->|auth| GEN["scripts/generate-readme.ts"]
        PROC -->|auth| SYNC["scripts/sync-approved-to-cms.ts"]
        
        GEN -->|writes| RM["README.md / README_*.md"]
    end

    subgraph "External Services"
        GEN <-->|GET /api/prompts| CMS["Payload CMS"]
        SYNC <-->|GET /repos/:owner/:repo/issues| GH["GitHub API"]
        SYNC -->|POST /api/media| CMS
        SYNC -->|POST /api/prompts| CMS
    end

    style ENV stroke-dasharray: 5 5
```
Sources: [docs/LOCAL_DEVELOPMENT.md:145-156](), [package.json:6-9]()

## Security Best Practices

*   **Git Exclusion**: The `.env` file is included in `.gitignore` to prevent accidental leakage of `CMS_API_KEY` or `GITHUB_TOKEN` [docs/LOCAL_DEVELOPMENT.md:117-117]().
*   **Credential Isolation**: Developers should use a local or staging CMS instance for testing rather than the production environment [docs/LOCAL_DEVELOPMENT.md:172-176]().
*   **Token Scope**: GitHub tokens should be limited to the minimum required permissions (`repo` scope for issue management) [docs/LOCAL_DEVELOPMENT.md:74-74]().

## Troubleshooting

| Error | Cause | Resolution |
| :--- | :--- | :--- |
| `CMS API error: 401` | Invalid `CMS_API_KEY` | Verify key permissions and ensure `CMS_HOST` has no trailing slash [docs/LOCAL_DEVELOPMENT.md:130-133](). |
| `ISSUE_NUMBER not provided` | Missing env var for sync | Provide `ISSUE_NUMBER` in `.env` or via CLI: `ISSUE_NUMBER=1 pnpm run sync` [docs/LOCAL_DEVELOPMENT.md:135-138](). |
| `Failed to fetch image` | Network/Access issue | Check if image URLs in the issue body are publicly accessible [docs/LOCAL_DEVELOPMENT.md:140-144](). |

Sources: [docs/LOCAL_DEVELOPMENT.md:128-144]()

---

