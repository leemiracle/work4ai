<!-- source: DeepWiki mcp.deepwiki.com · repo datahub-project/datahub · page 8 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-website/.gitignore](docs-website/.gitignore)
- [docs-website/README.md](docs-website/README.md)
- [docs-website/docusaurus.config.js](docs-website/docusaurus.config.js)
- [docs-website/generateDocsDir.ts](docs-website/generateDocsDir.ts)
- [docs-website/package.json](docs-website/package.json)
- [docs-website/sidebars.js](docs-website/sidebars.js)
- [docs-website/src/components/Feedback/styles.module.scss](docs-website/src/components/Feedback/styles.module.scss)
- [docs-website/src/css/custom.css](docs-website/src/css/custom.css)
- [docs-website/src/pages/docs/_components/DropDownFilter/search.module.scss](docs-website/src/pages/docs/_components/DropDownFilter/search.module.scss)
- [docs-website/src/pages/docs/_components/SearchBar/index.jsx](docs-website/src/pages/docs/_components/SearchBar/index.jsx)
- [docs-website/src/pages/docs/_components/SearchBar/search.module.scss](docs-website/src/pages/docs/_components/SearchBar/search.module.scss)
- [docs-website/src/pages/index.js](docs-website/src/pages/index.js)
- [docs-website/src/styles/global.scss](docs-website/src/styles/global.scss)
- [docs-website/src/theme/NavbarItem/DocsVersionDropdownNavbarItem.js](docs-website/src/theme/NavbarItem/DocsVersionDropdownNavbarItem.js)
- [docs-website/src/theme/NavbarItem/styles.module.scss](docs-website/src/theme/NavbarItem/styles.module.scss)
- [docs-website/static/imgs/observe/custom/custom-sql-smart-assertion.png](docs-website/static/imgs/observe/custom/custom-sql-smart-assertion.png)
- [docs-website/yarn.lock](docs-website/yarn.lock)
- [docs/api/tutorials/assertions.md](docs/api/tutorials/assertions.md)
- [docs/api/tutorials/sdk/bulk-assertions-sdk.md](docs/api/tutorials/sdk/bulk-assertions-sdk.md)
- [docs/managed-datahub/observe/anomaly-detection.md](docs/managed-datahub/observe/anomaly-detection.md)
- [docs/managed-datahub/observe/assertion-backfill.md](docs/managed-datahub/observe/assertion-backfill.md)
- [docs/managed-datahub/observe/assertions.md](docs/managed-datahub/observe/assertions.md)
- [docs/managed-datahub/observe/column-assertions.md](docs/managed-datahub/observe/column-assertions.md)
- [docs/managed-datahub/observe/custom-sql-assertions.md](docs/managed-datahub/observe/custom-sql-assertions.md)
- [docs/managed-datahub/observe/data-health-dashboard.md](docs/managed-datahub/observe/data-health-dashboard.md)
- [docs/managed-datahub/observe/freshness-assertions.md](docs/managed-datahub/observe/freshness-assertions.md)
- [docs/managed-datahub/observe/schema-assertions.md](docs/managed-datahub/observe/schema-assertions.md)
- [docs/managed-datahub/observe/volume-assertions.md](docs/managed-datahub/observe/volume-assertions.md)
- [docs/managed-datahub/release-notes/v_0_3_15.md](docs/managed-datahub/release-notes/v_0_3_15.md)
- [docs/managed-datahub/release-notes/v_0_3_16.md](docs/managed-datahub/release-notes/v_0_3_16.md)
- [docs/managed-datahub/release-notes/v_0_3_17.md](docs/managed-datahub/release-notes/v_0_3_17.md)
- [metadata-ingestion/docs/sources/metadata-file/file_recipe.yml](metadata-ingestion/docs/sources/metadata-file/file_recipe.yml)
- [metadata-ingestion/docs/sources/powerbi-report-server/powerbi-report-server_pre.md](metadata-ingestion/docs/sources/powerbi-report-server/powerbi-report-server_pre.md)
- [metadata-ingestion/docs/sources/powerbi-report-server/powerbi-report-server_recipe.yml](metadata-ingestion/docs/sources/powerbi-report-server/powerbi-report-server_recipe.yml)
- [metadata-ingestion/examples/library/assertion_add_tag.py](metadata-ingestion/examples/library/assertion_add_tag.py)
- [metadata-ingestion/examples/library/run_assertion_with_parameters.py](metadata-ingestion/examples/library/run_assertion_with_parameters.py)
- [metadata-ingestion/scripts/docgen_types.py](metadata-ingestion/scripts/docgen_types.py)

</details>



The DataHub Documentation System collects, processes, and serves documentation content from across the codebase. This page explains how the documentation is structured, generated, and published to the official documentation site at `https://docs.datahub.com`.

## Overview

DataHub's documentation system uses [Docusaurus](https://docusaurus.io/) to generate a static documentation website. The system collects markdown files from throughout the repository, processes them via `generateDocsDir.ts`, and combines them with auto-generated API reference docs into the `genDocs/` directory that Docusaurus then builds.

**Documentation pipeline overview:**

```mermaid
flowchart TD
    subgraph "Inputs"
        md["Markdown files (repo-wide)"]
        gql["GraphQL schema (.graphql)"]
        pdl["PDL metadata models"]
        pycode["Python ingestion sources"]
    end

    subgraph "Gradle/Yarn generation tasks"
        gqlTask["generateGraphQLSchema → graphql/combined.graphql"]
        modelDocGen[":metadata-ingestion:modelDocGen"]
        docGen[":metadata-ingestion:docGen"]
        pySDK["yarn _generate-python-sdk (sphinx)"]
        gqlMD["yarn _generate-graphql"]
        docsScript["generateDocsDir.ts → docs/"]
    end

    subgraph "Docusaurus build"
        genDocs["genDocs/ (assembled source)"]
        sidebarsjs["sidebars.js"]
        docusaurusConfig["docusaurus.config.js"]
        staticSite["Static HTML/CSS/JS (build/)"]
    end

    md --> docsScript
    gql --> gqlTask --> gqlMD --> genDocs
    pdl --> modelDocGen --> genDocs
    pycode --> docGen --> genDocs
    pycode --> pySDK --> genDocs
    docsScript --> genDocs
    genDocs --> docusaurusConfig
    sidebarsjs --> docusaurusConfig
    docusaurusConfig --> staticSite
```

Sources: [docs-website/generateDocsDir.ts:1-24](), [docs-website/docusaurus.config.js:1-14](), [docs-website/package.json:5-23]()

## Documentation Sources

Documentation in DataHub comes from two categories:

1. **Markdown files** — Written by contributors and stored throughout the repository (e.g., `docs/`, `metadata-ingestion/`, module `README.md` files).
2. **Auto-generated docs** — Produced at build time from:
   - GraphQL schemas → `graphql/` markdown via `docusaurus-graphql-plugin` [docs-website/package.json:43-43]()
   - Python SDK → Sphinx-generated markdown via `sphinx/` [docs-website/package.json:14-14]()
   - Metadata models → `:metadata-ingestion:modelDocGen` Gradle task
   - Ingestion sources → `:metadata-ingestion:docGen` Gradle task

### Markdown File Collection (`list_markdown_files`)

The `list_markdown_files` function collects markdown files by running `git ls-files` plus a glob for pre-generated files under `docs/generated/` [docs-website/generateDocsDir.ts:62-76](). Files matching any pattern in `filter_patterns` are excluded (e.g., `.github/`, `docs-website/`, `contrib/`, `metadata-ingestion/archived/`) [docs-website/generateDocsDir.ts:111-136]().

**Per-file processing pipeline (`generateDocsDir.ts` main loop):**

```mermaid
flowchart LR
    A["filepath (string)"]
    B["markdown_guess_title()"]
    C["markdown_add_slug()"]
    D["markdown_add_edit_url()"]
    E["markdown_rewrite_urls()"]
    F["markdown_enable_specials()"]
    G["markdown_process_inline_directives()"]
    H["markdown_process_command_output()"]
    I["write_markdown_file() → docs/"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
```

Sources: [docs-website/generateDocsDir.ts:62-137](), [docs-website/generateDocsDir.ts:630-660]()

## Build Process

The build is orchestrated through `package.json` Yarn scripts. The main entry point is `yarn run generate` [docs-website/package.json:17-17]().

**Ordered build steps:**

| Step | Yarn Script | Output |
|------|-------------|--------|
| 1 | `_generate-graphql` | `docs/graphql/` [docs-website/package.json:13-13]() |
| 2 | `_generate-python-sdk` | `docs/python-sdk/` [docs-website/package.json:14-14]() |
| 3 | `_generate-docs-dir-script` | `docs/` (processed repo markdown) [docs-website/package.json:15-15]() |
| 4 | `generate` | `genDocs/` (assembled source) [docs-website/package.json:17-17]() |
| 5 | `build` | `build/` (static site) [docs-website/package.json:8-8]() |

The `generate-rsync` script (`yarn generate-rsync`) is an incremental variant that uses `rsync --checksum` instead of a full copy, useful during development [docs-website/package.json:18-18]().

Sources: [docs-website/package.json:5-23]()

## Documentation Processing

### Markdown Transformations

Each markdown file undergoes several transformations before it's included in the documentation site:

| Transformation | Description |
|----------------|-------------|
| Title Extraction | Extracts or generates titles from content [docs-website/generateDocsDir.ts:211-257]() |
| Slug Generation | Creates a URL-friendly slug via `get_slug` [docs-website/generateDocsDir.ts:160-179]() |
| Edit URL Addition | Adds a GitHub edit URL link [docs-website/generateDocsDir.ts:265-275]() |
| URL Rewriting | Rewrites relative URLs via `markdown_rewrite_urls` [docs-website/generateDocsDir.ts:289-366]() |
| Special Processing | Handles directives like `{{ inline ... }}` [docs-website/generateDocsDir.ts:407-458]() |

### Special Directives

`generateDocsDir.ts` handles three preprocessing directives:

**1. `{{ inline ... }}` — Inline file content**

Handled by `markdown_process_inline_directives()`. The path must be absolute (repo root–relative). The optional `show_path_as_comment` flag prepends a comment line with the source path [docs-website/generateDocsDir.ts:407-458]().

**2. `{{ command-output ... }}` — Inject subprocess output**

Handled by `markdown_process_command_output()`. The command runs from the repo root; only stdout is captured [docs-website/generateDocsDir.ts:460-494]().

**3. `<!--HOSTED_DOCS_ONLY ... HOSTED_DOCS_ONLY-->` — Conditional content**

Handled by `markdown_enable_specials()`. Content between these markers is stripped from the raw source but included in the generated site [docs-website/generateDocsDir.ts:384-398]().

### URL Rewriting (`markdown_rewrite_urls`)

`markdown_rewrite_urls()` rewrites references to ensure links work in the hosted site:

| URL type | Behavior |
|----------|----------|
| Starts with `https://docs.datahub.com` | Stripped to a local path [docs-website/generateDocsDir.ts:312-316]() |
| Relative path with code extensions | Resolved to a GitHub blob URL [docs-website/generateDocsDir.ts:333-339]() |
| Relative `.md` path | Left as-is for Docusaurus resolution [docs-website/generateDocsDir.ts:327-328]() |
| Relative image | Rewritten to a relative path for bundling [docs-website/generateDocsDir.ts:340-345]() |

Sources: [docs-website/generateDocsDir.ts:289-366]()

## Document Structure and Navigation

### Sidebar Configuration (`sidebars.js`)

`sidebars.js` exports the `overviewSidebar` structure [docs-website/sidebars.js:4-5](). This array contains `type: "html"` section dividers, `type: "category"` groups, and `type: "doc"` leaf nodes [docs-website/sidebars.js:7-117]().

**Sidebar Hierarchy (Conceptual):**

```mermaid
flowchart TD
    sidebar["overviewSidebar (sidebars.js)"]

    subgraph "Getting Started"
        gs1["'What Is DataHub?' category"]
        gs2["'Core Capabilities' category"]
    end

    subgraph "Features"
        f1["'Ask DataHub' (saasOnly)"]
        f2["'Agent Context Kit'"]
        f3["'Assertions' category"]
    end

    sidebar --> gs1
    sidebar --> gs2
    sidebar --> f1
    sidebar --> f2
    sidebar --> f3
```

**Key sidebar behaviors:**
- `className: "saasOnly"` — Adds a cloud icon badge to DataHub Cloud–only pages [docs-website/sidebars.js:70-70]().
- `type: "doc"` with `id` — Points to a specific markdown file by its generated ID [docs-website/sidebars.js:23-23]().
- `type: "generated-index"` — Creates an index page for a category [docs-website/sidebars.js:41-41]().

Sources: [docs-website/sidebars.js:1-225](), [docs-website/src/styles/global.scss:123-138]()

## Website Configuration (`docusaurus.config.js`)

`docusaurus.config.js` is the central configuration file. It sets the `url` to `https://docs.datahub.com` [docs-website/docusaurus.config.js:7-7]() and configures the navbar with items like "Docs" and "Integrations" [docs-website/docusaurus.config.js:123-135]().

### Versioning

The site displays a static version label (e.g., `1.4.0`) in the navbar [docs-website/docusaurus.config.js:137-141](). Legacy version dropdowns are temporarily disabled but preserved as commented-out configuration [docs-website/docusaurus.config.js:142-187]().

Sources: [docs-website/docusaurus.config.js:1-200]()

### Release Notes Generation

`generateDocsDir.ts` fetches GitHub release data using `Octokit` [docs-website/generateDocsDir.ts:25-38](). The `generate_releases_markdown()` function synthesizes a `releases.md` page, embedding release bodies from the last 90 days and normalizing heading levels [docs-website/generateDocsDir.ts:527-613]().

Sources: [docs-website/generateDocsDir.ts:527-613]()

## Visual Styling

Styles are managed via `global.scss`. It defines CSS variables for the Infima framework [docs-website/src/styles/global.scss:9-61]() and includes complex animations like the `shimmer-banner` used in the announcement bar [docs-website/src/styles/global.scss:123-208]().

Sources: [docs-website/src/styles/global.scss:1-240]()

---

