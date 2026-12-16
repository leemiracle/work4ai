<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 4 Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [apps/daemon/src/cli.ts](apps/daemon/src/cli.ts)
- [apps/daemon/src/plugins/atoms/build-test.ts](apps/daemon/src/plugins/atoms/build-test.ts)
- [apps/daemon/src/plugins/atoms/patch-edit.ts](apps/daemon/src/plugins/atoms/patch-edit.ts)
- [apps/daemon/src/plugins/atoms/token-map.ts](apps/daemon/src/plugins/atoms/token-map.ts)
- [apps/daemon/src/plugins/doctor.ts](apps/daemon/src/plugins/doctor.ts)
- [apps/daemon/src/plugins/events.ts](apps/daemon/src/plugins/events.ts)
- [apps/daemon/src/plugins/index.ts](apps/daemon/src/plugins/index.ts)
- [apps/daemon/src/plugins/stats.ts](apps/daemon/src/plugins/stats.ts)
- [apps/daemon/src/plugins/trust.ts](apps/daemon/src/plugins/trust.ts)
- [apps/daemon/src/plugins/until.ts](apps/daemon/src/plugins/until.ts)
- [apps/daemon/tests/cli-startup.test.ts](apps/daemon/tests/cli-startup.test.ts)
- [apps/daemon/tests/media-generate-structured-error.test.ts](apps/daemon/tests/media-generate-structured-error.test.ts)
- [apps/daemon/tests/plugins-build-test.test.ts](apps/daemon/tests/plugins-build-test.test.ts)
- [apps/daemon/tests/plugins-events-buffer.test.ts](apps/daemon/tests/plugins-events-buffer.test.ts)
- [apps/daemon/tests/plugins-events-purge.test.ts](apps/daemon/tests/plugins-events-purge.test.ts)
- [apps/daemon/tests/plugins-events-stats.test.ts](apps/daemon/tests/plugins-events-stats.test.ts)
- [apps/daemon/tests/plugins-genui-component.test.ts](apps/daemon/tests/plugins-genui-component.test.ts)
- [apps/daemon/tests/plugins-patch-edit-atomic.test.ts](apps/daemon/tests/plugins-patch-edit-atomic.test.ts)
- [apps/daemon/tests/plugins-patch-edit.test.ts](apps/daemon/tests/plugins-patch-edit.test.ts)
- [apps/daemon/tests/plugins-stats.test.ts](apps/daemon/tests/plugins-stats.test.ts)
- [apps/daemon/tests/plugins-token-map.test.ts](apps/daemon/tests/plugins-token-map.test.ts)
- [apps/daemon/tests/plugins-tool-token-gate.test.ts](apps/daemon/tests/plugins-tool-token-gate.test.ts)
- [apps/daemon/tests/plugins-trust.test.ts](apps/daemon/tests/plugins-trust.test.ts)
- [docs/plans/plugins-implementation.md](docs/plans/plugins-implementation.md)
- [docs/plugins-spec.md](docs/plugins-spec.md)
- [docs/plugins-spec.zh-CN.md](docs/plugins-spec.zh-CN.md)
- [docs/schemas/open-design.plugin.v1.json](docs/schemas/open-design.plugin.v1.json)
- [packages/contracts/src/plugins/manifest.ts](packages/contracts/src/plugins/manifest.ts)
- [packages/contracts/tests/plugins-manifest.test.ts](packages/contracts/tests/plugins-manifest.test.ts)
- [packages/plugin-runtime/src/adapters/agent-skill.ts](packages/plugin-runtime/src/adapters/agent-skill.ts)
- [tools/pack/docker-compose.yml](tools/pack/docker-compose.yml)
- [tools/pack/helm/open-design/Chart.yaml](tools/pack/helm/open-design/Chart.yaml)
- [tools/pack/helm/open-design/values.yaml](tools/pack/helm/open-design/values.yaml)

</details>



The Plugin System provides the foundational mechanism by which Open Design (OD) extends its capabilities, unifying everything from design systems and prototypes to exports and integrations (such as Figma) into modular components [CHANGELOG.md:12-14](). This page serves as a high-level overview of the plugin engine, its manifests, runtime packages, registry protocols, marketplace publishing, snapshots, and workflow lanes.

For detailed technical specs, follow the child links below:
- **[Plugin Manifest & Protocol](#4.1)** — `open-design.json` manifest and `SKILL.md` protocol specs.
- **[Plugin Engine: Atoms, Snapshots & Installation](#4.2)** — Daemon plugin subsystem, atoms, pipelines, simulation, and snapshots.
- **[Official Plugins & Skills Catalog](#4.3)** — Catalog under `plugins/_official/`, community paths, and design templates.
- **[Authoring & Publishing a Plugin](#4.4)** — Creating plugins, CLI validation tools (`od plugin doctor`), and marketplace registry publishing.

---

## Architecture & Big Picture

Open Design approaches plugins through an agent-era lens: rather than running as local UI processes with proprietary RPC sockets, plugins represent packaged workflows and context bundles. The user or system selects a workflow, the daemon parses its manifest via `packages/plugin-runtime` and `apps/daemon/src/plugins/registry.ts`, and the code agent consumes the package through standard project generation pipelines [docs/plugins-spec.md:13-22](), [docs/plans/plugins-implementation.md:33-58]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["User Prompt or Marketplace Click"]
    end

    subgraph "CodeEntitySpace"
        Manifest["packages/contracts/src/plugins/manifest.ts"]
        Registry["apps/daemon/src/plugins/registry.ts"]
        Apply["apps/daemon/src/plugins/apply.ts"]
        SnapshotWriter["apps/daemon/src/plugins/snapshots.ts"]
    end

    UserQuery --> Registry
    Registry --> Manifest
    Manifest --> Apply
    Apply --> SnapshotWriter
```
Sources: [docs/plugins-spec.md:36-56](), [docs/plans/plugins-implementation.md:33-53]()

---

## Core Sub-Topics

### Manifests & Protocol
Plugins combine a portable `SKILL.md` file with an optional `open-design.json` sidecar. The sidecar provides structured marketplace metadata, typed input parameters via `PluginManifest`, and execution capabilities without breaking compatibility with standard agent runners [docs/plugins-spec.md:7-14](), [docs/plans/plugins-implementation.md:20-24](). The `PluginManifestSchema` in `packages/contracts/src/plugins/manifest.ts` defines the structure of `open-design.json`, including fields for `name`, `version`, `description`, `od` extension fields, and `pipeline` stages [packages/contracts/src/plugins/manifest.ts:139-176]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SkillFile["SKILL.md"]
        Sidecar["open-design.json"]
    end

    subgraph "CodeEntitySpace"
        AgentSkillAdapter["packages/plugin-runtime/adapters/agent-skill.ts"]
        PluginManifestSchema["packages/contracts/src/plugins/manifest.ts::PluginManifestSchema"]
    end

    SkillFile --> AgentSkillAdapter
    Sidecar --> PluginManifestSchema
    AgentSkillAdapter --> PluginManifestSchema
```
Sources: [docs/plugins-spec.md:7-10](), [docs/plans/plugins-implementation.md:20-34](), [packages/contracts/src/plugins/manifest.ts:139-176]()

### Plugin Engine: Atoms, Snapshots & Installation
The daemon centralizes stateful operations: `apps/daemon/src/plugins/installer.ts` handles acquisition (local folders, GitHub tarballs, and HTTPS archives), while `apps/daemon/src/plugins/snapshots.ts` manages the `applied_plugin_snapshots` persistence table [docs/plans/plugins-implementation.md:51-53](). The plugin engine orchestrates "atoms" which are named capabilities exposed by the OD daemon, such as `patch-edit` [apps/daemon/src/plugins/atoms/patch-edit.ts:1-42](), `token-map` [apps/daemon/src/plugins/atoms/token-map.ts:1-10](), and `build-test` [apps/daemon/src/plugins/atoms/build-test.ts:1-10](). These atoms can be assembled into pipelines with `repeat` and `until` expressions for iterative development loops [packages/contracts/src/plugins/manifest.ts:73-78](), [docs/plugins-spec.md:77-78](). The `doctorPlugin` function in `apps/daemon/src/plugins/doctor.ts` validates atom references and pipeline configurations [apps/daemon/src/plugins/doctor.ts:62-108]().

### Official Plugins & Skills Catalog
Official plugins, atoms, scenarios, and design templates reside in structured directories such as `plugins/_official/` and are exposed through the faceted gallery components in the UI (`CommunityView.tsx`) [apps/web/src/components/CommunityView.tsx:1-15](), [apps/web/tests/community-view.test.tsx:37-57]().

### Authoring & Publishing a Plugin
Plugin authors utilize the OD CLI toolchain (`od plugin doctor`, `od plugin simulate`, `od plugin publish`) to validate schemas, verify asset structures, and contribute to the community registry [docs/plans/plugins-implementation.md:57-57](). The `od plugin` subcommand in `apps/daemon/src/cli.ts` provides various functionalities for managing plugins, including `install`, `list`, `info`, `uninstall`, `apply`, and `doctor` [apps/daemon/src/cli.ts:141-164](). The `doctorPlugin` function [apps/daemon/src/plugins/doctor.ts:43-169]() performs comprehensive checks, including manifest validation, atom reference verification, and connector probe validation.

---

Sources:
[CHANGELOG.md:12-14]()
[docs/plugins-spec.md:7-22]()
[docs/plugins-spec.zh-CN.md:7-22]()
[docs/plans/plugins-implementation.md:20-58]()
[apps/daemon/src/plugins/installer.ts:1-15]()
[apps/web/src/components/CommunityView.tsx:1-15]()
[apps/web/tests/community-view.test.tsx:37-57]()
[packages/contracts/src/plugins/manifest.ts:139-176]()
[packages/contracts/src/plugins/manifest.ts:73-78]()
[docs/plugins-spec.md:77-78]()
[apps/daemon/src/plugins/atoms/patch-edit.ts:1-42]()
[apps/daemon/src/plugins/atoms/token-map.ts:1-10]()
[apps/daemon/src/plugins/atoms/build-test.ts:1-10]()
[apps/daemon/src/plugins/doctor.ts:43-169]()
[apps/daemon/src/plugins/doctor.ts:62-108]()
[apps/daemon/src/cli.ts:141-164]()

---

