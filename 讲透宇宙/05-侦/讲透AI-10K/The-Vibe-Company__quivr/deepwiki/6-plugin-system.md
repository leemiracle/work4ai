<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 6 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contracts/plugins/v0/README.md](contracts/plugins/v0/README.md)
- [contracts/plugins/v0/fixtures/index.json](contracts/plugins/v0/fixtures/index.json)
- [docs-site/reference/plugin-protocol.mdx](docs-site/reference/plugin-protocol.mdx)
- [docs-site/run-quivr/upgrade-a-plugin.mdx](docs-site/run-quivr/upgrade-a-plugin.mdx)
- [internal/adapters/pluginhttp/ingestion.go](internal/adapters/pluginhttp/ingestion.go)
- [internal/adapters/pluginhttp/ingestion_pages.go](internal/adapters/pluginhttp/ingestion_pages.go)
- [internal/adapters/pluginhttp/ingestion_test.go](internal/adapters/pluginhttp/ingestion_test.go)
- [internal/adapters/pluginhttp/live.go](internal/adapters/pluginhttp/live.go)
- [internal/adapters/postgres/plugins_test.go](internal/adapters/postgres/plugins_test.go)
- [internal/adapters/postgres/rebuild_model_test.go](internal/adapters/postgres/rebuild_model_test.go)
- [internal/content/plugin.go](internal/content/plugin.go)
- [internal/plugins/features.go](internal/plugins/features.go)
- [internal/plugins/features_test.go](internal/plugins/features_test.go)
- [internal/plugins/live_test.go](internal/plugins/live_test.go)
- [internal/plugins/registry/recipe.go](internal/plugins/registry/recipe.go)
- [internal/plugins/registry/registry.go](internal/plugins/registry/registry.go)
- [internal/plugins/registry/registry_test.go](internal/plugins/registry/registry_test.go)
- [internal/plugins/work.go](internal/plugins/work.go)
- [sdks/go/README.md](sdks/go/README.md)
- [sdks/go/quivrplugin/api.gen.go](sdks/go/quivrplugin/api.gen.go)
- [sdks/python/README.md](sdks/python/README.md)
- [sdks/python/src/quivr_plugin/api_versions.py](sdks/python/src/quivr_plugin/api_versions.py)
- [sdks/python/src/quivr_plugin/models.py](sdks/python/src/quivr_plugin/models.py)

</details>



## Purpose and Scope

The Plugin System in Quivr provides an extensible HTTP-based plugin architecture that decouples core engine capabilities—such as normalization, ingestion, vector embedding, retrieval, connectors, and alerting—from the Go execution engine (`github.com/The-Vibe-Company/quivr`) [contracts/plugins/v0/README.md:1-4](). Plugins run as independent HTTP services communicating via language-neutral Plugin Protocol v0 schemas and manifests [contracts/plugins/v0/README.md:1-8]().

For detailed technical specifications, configuration options, and implementation specifics, refer to the child pages:
- [Plugin Protocol and Manifests](#6.1) — Contracts, `quivr-plugin.yaml` schemas, API version ranges, and conformance suites.
- [Registry, Pinning and Activation](#6.2) — Internal registries (`internal/plugins/registry`), recipes, plans, rollback, live client layer, and admin activation endpoints [internal/plugins/registry/registry.go:1-8]().
- [Plugin SDKs and Developer Tooling](#6.3) — Go (`sdks/go`) and Python (`sdks/python`) SDK packages, scaffolding templates, devhost, and fake plugins [sdks/python/src/quivr_plugin/models.py:1-5]().
- [First-Party Plugins](#6.4) — Core ingestion, retrieval, reranking, alerts, and connector plugins under `plugins/` [internal/adapters/postgres/plugins_test.go:23-26]().

---

## Architecture Overview

Quivr never spawns or manages plugin child processes directly; operators run plugins externally at designated HTTP addresses and register them with the engine [internal/plugins/registry/registry.go:1-6](). The engine validates registered plugins using built-in contract runners, records immutable Pipeline Plans, and dispatches contributions dynamically through adapters like `pluginhttp.Ingestor` [internal/adapters/pluginhttp/ingestion.go:21-29]().

### Plugin Engine Interaction Architecture

```mermaid
graph TD
    A["Quivr Engine API / Worker"] -->|"Call Contribution"| B["pluginhttp.Ingestor / Live Client"]
    B -->|"Signed HTTP Request"| C["External Plugin Service"]
    C -->|"JSON Response / Segments"| B
    B -->|"Contract Validation"| D["Ingestion Pipeline"]
```
Sources: `[internal/adapters/pluginhttp/ingestion.go:140-153]`, `[internal/adapters/postgres/plugins_test.go:78-85]()`

---

## Plugin Protocol and Manifests

The foundation of Quivr's extensibility is the versioned Plugin Protocol v0, defined by authoritative JSON schemas in `contracts/plugins/v0/` and shared shapes in `contracts/shared/v0/manifest.schema.json` [contracts/plugins/v0/README.md:1-70](). Each plugin provides a `quivr-plugin.yaml` manifest specifying its contributions (normalizer, subscription, connector, ingestion, retrieval) [contracts/plugins/v0/README.md:44-61](), engine compatibility ranges, and configuration schemas.

For deep technical details on schema definitions, version negotiation, and fixture testing, see [Plugin Protocol and Manifests](#6.1).

Sources: `[contracts/plugins/v0/README.md:1-64]()`

---

## Registry, Pinning and Activation

Managed by `internal/plugins/registry`, the plugin registry tracks known plugins, active Pipeline Plans, and registration lifecycles (`registered`, `validated`, `active`, `draining`, `inactive`, `rejected`) [internal/plugins/registry/registry.go:39-46](). Operators promote validated plugins via admin endpoints (`/v0/admin/plugins`), generating atomic plan transitions that workers poll and follow without engine restarts [docs-site/run-quivr/upgrade-a-plugin.mdx:30-55](). Work items pin to their active plan to guarantee consistent execution during upgrades [internal/plugins/work.go:32-35]().

For details on recipes, rolling back plans, and live client invocation layers, see [Registry, Pinning and Activation](#6.2).

Sources: `[internal/plugins/registry/registry.go:1-8]`, `[docs-site/run-quivr/upgrade-a-plugin.mdx:30-55]`, `[internal/plugins/work.go:32-35]()`

---

## Plugin SDKs and Developer Tooling

To facilitate external plugin development, Quivr provides official SDK packages in Go (`sdks/go`) and Python (`sdks/python`) [sdks/python/src/quivr_plugin/models.py:1-5](). These libraries implement protocol codecs, HTTP servers, tracing integration, and testing harnesses. Developer tooling includes the `quivr plugin dev` CLI command and test suites to validate plugin conformance before deployment [docs-site/run-quivr/upgrade-a-plugin.mdx:70-75]().

For scaffolding templates, fake plugins, and CLI commands, see [Plugin SDKs and Developer Tooling](#6.3).

Sources: `[sdks/python/src/quivr_plugin/models.py:1-5]`, `[docs-site/run-quivr/upgrade-a-plugin.mdx:70-75]()`

---

## First-Party Plugins

Quivr includes a suite of first-party plugins located in the `plugins/` directory [internal/adapters/postgres/plugins_test.go:23-26](). These cover core engine capabilities such as text normalization (`pdf-text`), ingestion and embedding generation (`core-ingest`, `hosted-embed`), search reranking (`jev-rerank`), monitoring and alerts (`alerts`), and data acquisition connectors (`rss`, `x-list`, `m365-mail`, `object-storage-archive`).

For implementation roles, configuration specifications, and tokenizers for each first-party plugin, see [First-Party Plugins](#6.4).

Sources: `[internal/adapters/postgres/plugins_test.go:23-26]()`

---

