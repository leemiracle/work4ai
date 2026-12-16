<!-- source: DeepWiki mcp.deepwiki.com · repo garrytan/gbrain · page 11 Configuration & Deployment · fetched 2026-11-19 -->

# Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [VERSION](VERSION)
- [docs/architecture/canonical-writers.tsv](docs/architecture/canonical-writers.tsv)
- [docs/architecture/system-of-record.md](docs/architecture/system-of-record.md)
- [docs/guides/error-codes.md](docs/guides/error-codes.md)
- [docs/guides/repair.md](docs/guides/repair.md)
- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [docs/guides/write-refusals.md](docs/guides/write-refusals.md)
- [llms-full.txt](llms-full.txt)
- [package.json](package.json)
- [scripts/module-size-limits.tsv](scripts/module-size-limits.tsv)
- [scripts/page-body-readers-baseline.tsv](scripts/page-body-readers-baseline.tsv)
- [src/commands/config.ts](src/commands/config.ts)
- [src/commands/repair.ts](src/commands/repair.ts)
- [src/core/behavior-change-notice.ts](src/core/behavior-change-notice.ts)
- [src/core/cli-flag-registry.generated.ts](src/core/cli-flag-registry.generated.ts)
- [src/core/config.ts](src/core/config.ts)
- [src/core/error-registry.ts](src/core/error-registry.ts)
- [src/core/persistence/prepared-maintenance.ts](src/core/persistence/prepared-maintenance.ts)
- [src/core/persistence/preview-approval.ts](src/core/persistence/preview-approval.ts)
- [src/core/repair/core.ts](src/core/repair/core.ts)
- [src/core/repair/registry.ts](src/core/repair/registry.ts)
- [test/fix-wave-5-integration.test.ts](test/fix-wave-5-integration.test.ts)
- [test/fixtures/goldens/exports/runtime.json](test/fixtures/goldens/exports/runtime.json)
- [test/fixtures/goldens/exports/types.json](test/fixtures/goldens/exports/types.json)
- [test/postgres-unit-arms.txt](test/postgres-unit-arms.txt)
- [test/repair-explicit-only.test.ts](test/repair-explicit-only.test.ts)

</details>



## Purpose & Scope

This section provides a high-level overview of GBrain's configuration system, environment variable precedence, and deployment topologies. It also covers the schema of `GBrainConfig` and its dual-plane architecture, supported deployment targets, plugin bundles, and the automated release workflow that ensures reliable multi-platform binary distribution.

For detailed technical information on each sub-topic, consult the corresponding child pages: [Recipes & Integration Connectors](#11.1), [Skillify, Skillpack & Resolver Management](#11.2), and [Plugin Bundles & Variants](#11.3).

---

## Configuration Management

GBrain's configuration management follows a layered, dual-plane architecture combining environment variables, local configuration files, and database-driven overrides to tune runtime behavior and credentials for external services.

### The GBrainConfig Schema & Dual-Plane Architecture

The core configuration contract is defined by the `GBrainConfig` TypeScript interface, found in `[src/core/config.ts:33-144]()`. This schema specifies allowed configuration keys, their types, and intended planes—either "file-plane" (local file and env) or "database-plane" (stored config rows).

Key properties include:

| Property | Type | Description |
|---|---|---|
| `engine` | `'postgres'` \| `'pglite'` | Indicates which database engine implementation is active (`[src/core/config.ts:34-34]()`). |
| `database_url` | `string` | PostgreSQL connection string for Supabase or other Postgres backends (`[src/core/config.ts:77-77]()`). |
| `database_path` | `string` | Filesystem path for local SQLite-based PGLite storage (`[src/core/config.ts:78-78]()`). |
| `openai_api_key` | `string` | API key for OpenAI models (`[src/core/config.ts:79-79]()`). |
| `anthropic_api_key` | `string` | API key for Anthropic models (`[src/core/config.ts:80-80]()`). |
| `voyage_api_key` | `string` | API key for the Voyage embedding and reranking service (`[src/core/config.ts:89-89]()`). |
| `embedding_model` | `string` | Model identifier for embedding generation (`[src/core/config.ts:136-136]()`). |
| `embedding_dimensions` | `number` | Dimensionality of the embeddings vector space (`[src/core/config.ts:137-137]()`). |
| `push`, `hooks`, `backup` | Objects with specialized keys | Various gate and debounce settings read by engine-free hook lanes on the file-plane (`[src/core/config.ts:37-71]()`). |
| `memory` | Object with `auto_writeback` and visibility posture keys | Dual-plane config status mirrored from DB plane for engine-free bootstrap and hooks (`[src/core/config.ts:49-57]()`). |
| `brain.audience` | `string` | Declared brain audience, mirroring DB-plane authoritative setting (`[src/core/config.ts:48-48]()`). |
| Various third-party API keys | `string` | Credentials such as `openrouter_api_key`, `dashscope_api_key`, `litellm_api_key`, etc. (`[src/core/config.ts:87-134]()`). |

#### Dual-Plane Configuration

- **File Plane** (`~/.gbrain/config.json` + process.env): Hosts credentials, hooks, push gates, backup intervals, and self-upgrade settings. Used by engine-free children like stop hooks and bootstrap-harness lanes.

- **Database Plane**: Stores authoritative values for runtime state and some gated config; mirrored selectively to the file plane when necessary (`memory.*`, `brain.audience`) to keep engine-free components consistent.

Write paths respect these planes, e.g., `gbrain config set <vendor>_api_key` writes only to the file plane since providers read keys from there (`[src/commands/config.ts:20-140]()`).

### Configuration Loading Precedence

The effective configuration is resolved as follows (`[src/core/config.ts:1-154]()`):

1. **Environment Variables**: Highest precedence. Supports e.g. `GBRAIN_DATABASE_URL`, `DATABASE_URL`, and all credentials (e.g., `OPENAI_API_KEY`).

2. **Local Configuration File (~/.gbrain/config.json)**: Contains persisted user settings and gate flags; resolved by file-plane readers.

3. **Database Plane Override**: Certain config keys are stored and authoritative in the DB, merged late in the load sequence via `[src/core/config-db-merge.ts:1-10]()`.

### Diagram: Configuration Loading Flow

Title: Configuration Loading Flow
```mermaid
graph TD
    subgraph "Environment_Plane"
        EVars["Process Env: GBRAIN_DATABASE_URL, API Keys, etc."]
    end

    subgraph "File_Plane"
        ConfigFile["~/.gbrain/config.json"]
    end

    subgraph "Database_Plane"
        DBConfig["Database config rows config_table"]
    end

    Start["loadConfig() Call"] --> ReadFile["Load ~/.gbrain/config.json"]
    ReadFile --> MergeFile["Merge file-plane config"]
    EVars --> MergeFile
    MergeFile --> MergeDB["Apply DB-plane overrides"]
    DBConfig --> MergeDB
    MergeDB --> Final["GBrainConfig Schema composite config"]
```

Sources: `[src/core/config.ts:1-154]()`, `[src/commands/config.ts:20-140]()`, `[src/core/config-db-merge.ts:1-15]()`

---

## Deployment Topologies

GBrain supports various deployment models suited for local single-user brains, cloud-hosted multi-user services, or agent-embedded runtime environments.

### Supported Deployment Targets

1. **Local PGLite Mode**

   - Uses the `PGLiteEngine` (`[src/core/pglite-engine.ts:1-20]()`), a lightweight file-backed engine storing the brain in local SQLite/WASM-backed files.
   - Configuration specifies `engine: "pglite"` and a local `database_path`.
   - Ideal for personal brains with minimal external dependencies or in situations without a dedicated Postgres server.

2. **Hosted Supabase/Postgres Mode**

   - Uses `PostgresEngine` (`[src/core/postgres-engine.ts:20-36]()`) connecting over network via `database_url`, commonly a Supabase-hosted PostgreSQL instance.
   - Supports concurrent multi-client access, cloud backups, and scaling.
   - Configuration includes `engine: "postgres"`.

3. **Remote MCP Server with OAuth**

   - Runs the MCP server via `gbrain serve`, exposing Model Context Protocol tools over HTTP.
   - Supports OAuth 2.1 flows for multi-user secure access (`[src/mcp/http-server.ts:1-20]()`).
   - Integrates with agents like Claude Code, Codex, OpenClaw, etc.

### Diagram: Deployment Architecture

Title: Deployment Architecture
```mermaid
graph TD
    subgraph "Local_Deployment"
        UserCLI["User CLI gbrain"]
        PGLiteEngine["PGLiteEngine src/core/pglite-engine.ts"]
        LocalFS["Local FS database_path"]
        UserCLI --> PGLiteEngine
        PGLiteEngine --> LocalFS
    end

    subgraph "Cloud_Deployment"
        Agents["Agents & MCP Clients"]
        Server["gbrain serve MCP HTTP Server"]
        PostgresEngine["PostgresEngine src/core/postgres-engine.ts"]
        CloudDB["Postgres DB Supabase or managed"]

        Agents --> Server
        Server --> PostgresEngine
        PostgresEngine --> CloudDB
    end
```

Sources: `[src/core/config.ts:30-86]()`, `[src/core/pglite-engine.ts:1-30]()`, `[src/core/postgres-engine.ts:1-35]()`

---

## Plugin Bundles & Variants

GBrain distributes core capabilities as curated plugin bundles that encapsulate skills, tools, and configuration tailored to different personas or use-cases.

- Plugin manifests such as `openclaw.plugin.json` (`[openclaw.plugin.json:1-130]()`), `.claude-plugin` (`[plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34]()`), `.codex-plugin` (`[plugin-variants/gbrain-coding/.codex-plugin/plugin.json:1-39]()`) declare tool availability, skill subsets, and surface modes.

- Bundles are located in the `plugin/` directory (`[plugin/README.md:1-23]()`) and included by default in hosted MCP server deployments.

- Variants like `gbrain-coding` (`[plugin-variants/gbrain-coding/README.md:1-14]()`) or `gbrain-daily` (`[plugin-variants/gbrain-daily/README.md:1-14]()`) are preconfigured bundles selecting skill subsets for focused workflows.

For comprehensive details about plugin manifests, skill subsets, and distribution, refer to [Plugin Bundles & Variants](#11.3).

Sources: `[openclaw.plugin.json:1-130]()`, `[plugin/README.md:1-23]()`, `[plugin-variants/gbrain-coding/README.md:1-14]()`, `[plugin-variants/gbrain-daily/README.md:1-14]()`, `[plugin-variants/gbrain-coding/.codex-plugin/plugin.json:1-39]()`, `[plugin-variants/gbrain-daily/.claude-plugin/plugin.json:1-34]()`

---

## Release Workflow

GBrain maintains an automated continuous distribution pipeline hosted in GitHub Actions (`.github/workflows/release.yml`) to build, test, attest, and publish multi-platform releases systematically.

### Release Pipeline Overview

1. **Version Validation** — Reads the `VERSION` file (`[VERSION:1]()`) on the `master` branch and validates consistency.
2. **Build Matrix** — Builds binaries on predefined platforms (`darwin-arm64`, `linux-x64`) using Bun (`[package.json:50-50]()`).
3. **Smoke Test** — Runs compiled binaries invoking `--version` to verify expected outputs (`[package.json:92-92]()`).
4. **Provenance Attestation** — Generates Sigstore OIDC-based build provenance attestations for supply chain security.
5. **Release Publication** — Creates GitHub releases with autogenerated changelog notes and attaches artifacts.

### Diagram: Release Pipeline Workflow

Title: Release Pipeline Workflow
```mermaid
graph TD
    Trigger["Push to master: updates to VERSION"] --> VersionCheck["Validate release version and artifacts"]
    VersionCheck --> BuildJob["Multi-platform bun build"]
    BuildJob --> SmokeTest["Smoke test: binary --version"]
    SmokeTest --> ProvAttest["Generate Sigstore build provenance"]
    ProvAttest --> PublishRelease["Publish GitHub Release with artifacts"]
```

Sources: `[package.json:50-50]()`, `[package.json:92-92]()`, `[VERSION:1]()`

---

## Further Subsections

For detailed exploration of configuration and deployment related subsystems, see:

- **11.1 Recipes & Integration Connectors** — Integration recipes (Twilio voice, X collector, email/calendar sync, ngrok, agent voice, Google connectors), SSRF protection, the trust model, credential gateway, and the Resolver SDK.
- **11.2 Skillify, Skillpack & Resolver Management** — Skill scaffolding and checking with `gbrain skillify`, skillpack bundling, installation and update, routing via `RESOLVER.md`, resolvable checking gates, and code templates.
- **11.3 Plugin Bundles & Variants** — Plugin manifest formats, the plugin distribution structure, curated skill subsets in plugin variants like `gbrain-coding` and `gbrain-daily`.

---

# Bridging Natural Language Space to Code Entity Space

### Diagram 1: From Natural Language Configuration to Code Entities in `src/core/config.ts`

Title: Natural Language to Code Entity Mapping in Config
```mermaid
graph TD
    NLConfig["Natural Language: Configuration Parameters"]
    GBrainConfig["src/core/config.ts: GBrainConfig Interface"]

    NLConfig --> GBrainConfig

    subgraph ConfigFields
        engine["engine: 'postgres'|'pglite'"]
        dbUrl["database_url"]
        dbPath["database_path"]
        openAIKey["openai_api_key"]
        anthropicKey["anthropic_api_key"]
        embeddingModel["embedding_model"]
        memoryKeys["memory.auto_writeback, memory.visibility_posture"]
        pushGate["push.allow_unverified_remote"]
    end

    GBrainConfig --> engine
    GBrainConfig --> dbUrl
    GBrainConfig --> dbPath
    GBrainConfig --> openAIKey
    GBrainConfig --> anthropicKey
    GBrainConfig --> embeddingModel
    GBrainConfig --> memoryKeys
    GBrainConfig --> pushGate
```

Sources: `[src/core/config.ts:33-144]()`

---

### Diagram 2: Configuration Loading Call Paths in `src/core/config.ts`

Title: Configuration Loading Call Paths
```mermaid
graph TD
    loadConfigCall["loadConfig()"]
    loadConfigFileOnly["loadConfigFileOnly()"]
    readFileSync["readFileSync ~/.gbrain/config.json"]
    applyDbMerge["applyDbPlaneReadSideMerge()"]
    envVarRead["dotenvValuesForKey / process.env Read"]

    loadConfigCall --> readFileSync
    readFileSync --> loadConfigFileOnly
    loadConfigCall --> envVarRead
    loadConfigCall --> applyDbMerge
    applyDbMerge --> loadConfigFileOnly
```

Sources: `[src/core/config.ts:1-154]()`, `[src/core/config-db-merge.ts:1-10]()`

---

