<!-- source: DeepWiki mcp.deepwiki.com · repo agentscope-ai/AgentTeams · page 9 Migration & Advanced Operations · fetched 2026-11-16 -->

# Migration & Advanced Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install/agentteams-apply.sh](install/agentteams-apply.sh)
- [tests/check-apply-wrapper-flags.sh](tests/check-apply-wrapper-flags.sh)

</details>



This page provides an overview of migrating standalone AI agent instances into managed **AgentTeams** workers, declarative YAML resource management, ZIP-based worker imports, and documentation/translation workflows. 

As a PARENT page, this section covers high-level concepts and architectures. For in-depth guides, configuration schemas, and step-by-step instructions, refer to the child pages:
- **[Declarative Resource Management](#9.1)** — Managing Workers, Teams, Humans, and Managers via YAML (`agentteams.io/v1beta1`), `agt apply`, `install/agentteams-apply.sh`, kubectl short names, and the three-tier organization model including `spec.workerMembers`.
- **[Worker Migration & Import](#9.2)** — Migrating a standalone OpenClaw instance to an AgentTeams Worker with the `migrate` skill, dependency analysis, configuration adaptation, packaging, and the import script.
- **[Documentation, Blog & Translation Pipeline](#9.3)** — How documentation, blogs, and design docs are organized, plus the localization workflow (`translate.yml`).

---

## 1. Declarative Resource Management

AgentTeams adopts a Kubernetes-style declarative approach for managing platform resources via `ResourceHandler` [agentteams-controller/internal/server/resource_handler.go:25-29](). Users define the desired state of the system in YAML files, which are applied via the wrapper script `install/agentteams-apply.sh` or the `agt` CLI [install/agentteams-apply.sh:2-11](). The controller reconciles these configurations into physical entities including containers, Matrix accounts, and MinIO storage [docs/usage/resource-management.md:1-4]().

The wrapper script `install/agentteams-apply.sh` handles container detection (`docker` or `podman`) and copies resource YAML files into the `/tmp/import` directory of the `agentteams-manager` container before forwarding to `agt apply` [install/agentteams-apply.sh:45-99](). It explicitly validates and rejects unsupported flags like `--prune`, `--dry-run`, or `--watch` prior to runtime invocation [tests/check-apply-wrapper-flags.sh:13-20](), [install/agentteams-apply.sh:34-40]().

**Diagram: Declarative Resource Reconciliation**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DesiredStateYAML"]
    end

    subgraph "CodeEntitySpace"
        B["agentteams-controller"] --> C["WorkerReconciler"]
        B --> D["TeamReconciler"]
        C --> E["ResourceHandler"]
        D --> E
    end

    subgraph "RuntimeInfrastructure"
        E --> F["DockerContainer"]
        E --> G["MatrixRoom"]
        E --> H["MinIOBucket"]
    end

    A --> B
```
Sources: [install/agentteams-apply.sh:1-99](), [tests/check-apply-wrapper-flags.sh:1-26](), [agentteams-controller/internal/server/resource_handler.go:25-56]()

For detailed YAML specifications, field references, and usage instructions, see [Declarative Resource Management](#9.1).

---

## 2. Worker Migration & Import

AgentTeams provides specialized tooling to migrate existing **OpenClaw** instances into the managed environment. This process preserves the agent's personality (`SOUL.md`) and behavior rules (`AGENTS.md`) while adapting them to the AgentTeams runtime [migrate/skill/SKILL.md:6-18]().

### Migration Workflow Summary
1. **Analysis**: The agent runs `analyze.sh` to scan for tool dependencies [migrate/skill/SKILL.md:62-76]().
2. **Adaptation**: `AGENTS.md` and `SOUL.md` are adapted with `agentteams-builtin` markers [migrate/skill/SKILL.md:20-42]().
3. **Packaging**: `generate-zip.sh` packages the assets into a ZIP file with a `manifest.json` and a generated `Dockerfile` [migrate/skill/scripts/generate-zip.sh:102-182]().
4. **Import**: The import script processes the package via `PackageHandler` and `ResourceHandler` [migrate/skill/scripts/generate-zip.sh:4-5](), [agentteams-controller/internal/server/resource_handler.go:73-131]().

**Diagram: Migration Artifact Transformation**
```mermaid
graph TD
    subgraph "NaturalLanguageAndOpenClawSpace"
        A["migration.zip"] --> B["manifest.json"]
        A --> C["Dockerfile"]
        A --> D["config/SOUL.md"]
    end

    subgraph "CodeEntitySpace"
        E["agtCLI"] -- "POST_/api/v1/packages" --> F["PackageHandler"]
        E -- "POST_/api/v1/workers" --> G["ResourceHandler"]
        G -- "Reconcile" --> H["WorkerReconciler"]
    end

    subgraph "CloudNativeEntities"
        H --> I["DockerContainer"]
        H --> J["MatrixUser"]
        H --> K["MinIOPrefix"]
    end

    B -.-> G
    C -.-> I
    D -.-> K
```
Sources: [migrate/skill/scripts/generate-zip.sh:102-182](), [migrate/skill/SKILL.md:62-76](), [agentteams-controller/internal/server/resource_handler.go:73-131]()

For a comprehensive migration guide, see [Worker Migration & Import](#9.2).

---

## 3. Documentation, Blog & Translation Pipeline

The `docs/` directory contains documentation structured in English and localized mirrors (such as `docs/zh-cn/`). Alongside design documents and blog entries, the platform uses automated GitHub Actions workflows to keep translated documentation in sync.

For details on how documentation is structured, edited, and synchronized via `translate.yml`, see [Documentation, Blog & Translation Pipeline](#9.3).

Sources: [docs/usage/resource-management.md:1-5]()

---

