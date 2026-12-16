<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 8 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin-audit.mjs](plugin-audit.mjs)
- [plugins.mjs](plugins.mjs)
- [plugins/_engine.mjs](plugins/_engine.mjs)
- [plugins/apify/index.mjs](plugins/apify/index.mjs)
- [plugins/gmail/index.mjs](plugins/gmail/index.mjs)
- [plugins/notion/index.mjs](plugins/notion/index.mjs)
- [tests/plugin-audit.test.mjs](tests/plugin-audit.test.mjs)
- [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs](tests/plugin-run-isolation-and-gmail-dryrun.test.mjs)
- [tests/plugin-symlink-discovery.test.mjs](tests/plugin-symlink-discovery.test.mjs)
- [tests/plugins-config-preservation.test.mjs](tests/plugins-config-preservation.test.mjs)

</details>



The **Plugin System** is an opt-in integration layer designed to extend `career-ops` with capabilities that require authentication, API keys, or external service communication. While the core engine remains local-first and zero-key, plugins allow users to bridge their job search data with external tools like Notion, Gmail, or specialized scrapers without compromising the integrity of the core data contract [docs/PLUGINS.md:3-6]().

### Purpose and Philosophy
Plugins are strictly additive and follow a **fail-open** design: a malformed or missing plugin will log a warning but never crash the core system [plugins/_engine.mjs:14-17](). The system enforces a **Human-in-the-Loop** requirement; plugins are prohibited from performing auto-submissions or autonomous writes to the web-facing tracker [plugins/_engine.mjs:159-160]().

### System Architecture

The architecture separates discovery, validation, and execution into distinct phases managed by the `plugins/_engine.mjs` host.

#### Code Entity Map: Host to Plugin Interface
The following diagram illustrates how the CLI host interacts with plugin entities.

**Diagram: Plugin Execution Flow**
```mermaid
graph TD
    subgraph "Host Space (CLI)"
        A["plugins.mjs"] -- "invokes" --> B["plugins/_engine.mjs"]
        B -- "reads" --> C["config/plugins.yml"]
        B -- "validates" --> D["manifest.json"]
    end

    subgraph "Plugin Entity Space"
        E["index.mjs"] -- "exports" --> F["Hooks"]
        F -- "ingest()" --> G["Job[]"]
        F -- "export(snapshot, ctx)" --> H["External API"]
        F -- "search(query, ctx)" --> G
    end

    B -- "loads" --> E
    G -- "written by engine to" --> I["data/pipeline.md"]
```
Sources: [plugins.mjs:12-17](), [plugins/_engine.mjs:109-125](), [plugins/_engine.mjs:151-160]()

### Trust Model & Registry
Career-ops uses a multi-tier trust model to balance flexibility with supply-chain security. Trust is derived from the filesystem location and the `plugins-registry/` catalog, rather than user-editable lockfiles [plugins/_registry.mjs:92-94]().

| Badge | Meaning | Logic |
| :--- | :--- | :--- |
| `📦 bundled` | Reviewed in-tree, auto-updated. | Lives in `plugins/` [plugins/_registry.mjs:93-94]() |
| `✓ approved` | Community plugin pinned to an exact SHA. | SHA matches `plugins-registry/<id>.json` [plugins/_registry.mjs:98]() |
| `⚠️ off-registry` | Installed from a repo at an unreviewed commit. | SHA mismatch with registry [plugins/_registry.mjs:97]() |
| `❓ unverified` | Locally installed, not in the registry. | No registry entry found [plugins/_registry.mjs:96]()

**Registry Enforcement**
The registry consists of individual JSON files per plugin in `plugins-registry/` [plugins/_registry.mjs:52-57](). The `plugin-registry-validate` workflow ensures that every entry points to a valid GitHub repository, a 40-hex commit SHA, and declares appropriate `allowedHosts` [plugins/_registry.mjs:116-136](), [.github/workflows/plugin-registry-validate.yml:36-43]().

Sources: [docs/PLUGINS.md:25-36](), [plugins/_registry.mjs:92-109]()

### Core Hook Types
Plugins interact with the system through five specific hook kinds [plugins/_engine.mjs:35]():

1.  **`provider`**: Integrates directly with `scan.mjs` to add new job source scrapers.
2.  **`ingest`**: Pulls new leads from external sources (e.g., Gmail labels).
3.  **`search`**: Queries external databases (e.g., Notion) for existing records.
4.  **`notify`**: Sends alerts based on pipeline changes.
5.  **`export`**: Mirrors a read-only snapshot of the tracker to external tools.

For technical details on implementing these hooks, see [Plugin Architecture & Development](#8.1).

### Bundled Plugins (Reference Seeds)
The codebase includes several "Reference Seeds" in the `plugins/` directory. These serve as stable, reviewed examples that users can copy to build maintained successors [docs/PLUGINS.md:74-77]().

*   **Notion (`plugins/notion/`)**: Mirrors the `applications.md` tracker to a Notion database and allows searching Notion for job leads [plugins/notion/index.mjs:7-15]().
*   **Gmail (`plugins/gmail/`)**: Extracts job URLs from emails under a specific label (e.g., "Job Leads") and adds them to the pipeline [plugins/gmail/index.mjs:7-14]().
*   **Apify (`plugins/apify/`)**: Connects to Apify actors for high-volume web scraping [plugins/apify/index.mjs:7-10]().

For a catalog of available community plugins, see [Bundled Plugins & Registry](#8.2).

### Security and Isolation
While plain ESM does not provide a hard sandbox, the engine enforces several safety layers:
*   **Restricted Egress**: Plugins must use `ctx.fetch`, which enforces the `allowedHosts` declared in the manifest [docs/PLUGINS.md:47-49]().
*   **Static Audit**: The `plugin-audit.mjs` script scans for forbidden modules like `child_process`, `worker_threads`, or direct `eval` calls [plugin-audit.mjs:20-26](), [plugin-audit.mjs:102-111]().
*   **Reserved Environment**: Plugins are blocked from declaring or accessing core secrets like `GEMINI_API_KEY` or `OPENAI_API_KEY` via their manifests [plugins/_engine.mjs:44-51]().
*   **Symlink Handling**: The plugin discovery mechanism correctly handles symlinked plugin directories, ensuring that plugins developed in separate checkouts can be integrated without issues, while also gracefully skipping dangling symlinks [tests/plugin-symlink-discovery.test.mjs:1-13](), [tests/plugin-symlink-discovery.test.mjs:91-133]().
*   **Configuration Preservation**: The system prevents accidental overwrites of `config/plugins.yml` if it is malformed, ensuring that user configurations are not lost due to parsing errors [tests/plugins-config-preservation.test.mjs:1-16](), [tests/plugins-config-preservation.test.mjs:69-81]().
*   **Dry Run Isolation**: The `dryRun` context flag ensures that plugins do not perform state-changing operations (e.g., saving processed IDs) when in dry-run mode [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs:59-103]().

Sources: [plugin-audit.mjs:95-114](), [plugins/_engine.mjs:37-51](), [tests/plugin-symlink-discovery.test.mjs:1-13](), [tests/plugin-symlink-discovery.test.mjs:91-133](), [tests/plugins-config-preservation.test.mjs:1-16](), [tests/plugins-config-preservation.test.mjs:69-81](), [tests/plugin-run-isolation-and-gmail-dryrun.test.mjs:59-103]()

***

### Child Pages
*   [Plugin Architecture & Development](#8.1) — Detailed guide on the `manifest.json` schema, the `ctx` object, and building custom hooks.
*   [Bundled Plugins & Registry](#8.2) — Deep dive into specific bundled plugins and the process for getting a community plugin approved.

---

