<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [SPEC.md](SPEC.md)
- [docs/outreach/messages/2026-11-10/opentabletdriver-import.md](docs/outreach/messages/2026-11-10/opentabletdriver-import.md)
- [news/2026-10-17-whats-inside.md](news/2026-10-17-whats-inside.md)
- [news/2026-11-10-mice-tablets-razer.md](news/2026-11-10-mice-tablets-razer.md)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/mcp/server.json](packages/mcp/server.json)

</details>



OpenDeviceDB is an open directory of devices whose protocols or firmware have been reverse-engineered, designed to prevent humans and AI agents from duplicating existing reverse-engineering work [`README.md:10-11`]. It aggregates over 30,000 devices across 37 external source databases (`OpenWrt`, `Zigbee2MQTT`, `libgphoto2`, `Tasmota`, `ESPHome`, etc.) and combines them with hand-curated YAML device records, free reusable web components, an MCP (Model Context Protocol) server for AI agents, and static site generation (`README.md:13-28`, `SPEC.md:17-24`).

This is a parent wiki page providing a high-level system overview. For detailed instructions, workspace setup, and repository conventions, see [Getting Started and Repo Conventions](#1.1). For policies, licensing, and changelogs, see [Project Policy, Licensing and News](#1.2).

---

## System Architecture and Code Entities

The repository is structured as an npm monorepo with workspaces (`package.json:6-9`), maintaining zero server-side databases (`SPEC.md:31`). All site pages, API endpoints, and MCP search backends are compiled directly from file-system records under `data/` using `@opendevicedb/core` (`SPEC.md:31,80-83`).

```mermaid
graph TD
  User["Human / AI Agent"] -->|"Browser / CLI / MCP"| Core["@opendevicedb/core (`packages/core/src/index.ts`)"]
  Core -->|"Validates Schema"| Schema["`schema/device.schema.json`"]
  Core -->|"Reads Curated"| Curated["Curated Records (`data/devices/**/*.yaml`)"]
  Core -->|"Reads Snapshots"| Imported["Imported Snapshots (`data/imported/*.json`)"]
  Core -->|"Generates Views"| Site["Astro Static Site (`site/`)"]
  Core -->|"Exposes Tools"| MCP["MCP Server (`packages/mcp`)"]
  
  subclassDef default fill:none,stroke:#333,stroke-width:1px;
```

**Sources:** `package.json:6-9`, `SPEC.md:28-34,76-84`, `packages/core/package.json:6-9`

---

## Repository Layout and Workspaces

The repository layout divides responsibilities into data storage, parsing packages, frontend applications, and specifications:

| Directory / Workspace | Role and Contents |
|-----------------------|-------------------|
| `data/devices/` | Hand-curated YAML records organized by vendor and model (`SPEC.md:28,77`). |
| `data/imported/` | Automated JSON snapshots fetched from external ecosystem databases (`SPEC.md:32,78`). |
| `packages/core/` | TypeScript core library handling schema validation, loading, merging, and searching (`SPEC.md:80`, `packages/core/package.json:6-9`). |
| `packages/importers/` | Importer modules that fetch, parse, and normalize external sources (`SPEC.md:81`). |
| `packages/mcp/` | Model Context Protocol server exposing search, lookup, and claim tools to AI agents (`README.md:19`, `SPEC.md:82`). |
| `packages/components/` | Reusable web components and application modules (`README.md:38-40`). |
| `site/` | Astro static site generating the user directory, device pages, and JSON API endpoints (`SPEC.md:83-89`). |
| `knowledge/` | Specifications and implementation notes for composable applications and pilots (`README.md:41-42`). |
| `docs/` | Research documentation, experimental indexes (such as `docs/fwupd-index.md`), and outreach ledgers (`README.md:44-49`). |

**Sources:** `README.md:38-49`, `SPEC.md:76-84`, `package.json:6-9`

---

## Data and Processing Pipeline

Data flows from external upstream databases and hand-written YAML entries through validation scripts into static assets and the MCP server.

```mermaid
graph LR
  External["External Sources"] -->|"npm run import (`packages/importers`)"| Imported["`data/imported/*.json`"]
  Curated["`data/devices/**/*.yaml`"] -->|"Schema Check (`packages/core`)"| Validator["`npm run validate` (`schema/device.schema.json`)"]
  Imported --> Validator
  Validator --> Output["Static API (`site/`) & MCP Server (`packages/mcp`)"]
  
  subclassDef default fill:none,stroke:#333,stroke-width:1px;
```

**Sources:** `README.md:52-57`, `SPEC.md:28-34,76-84`

---

## Key Workflows and npm Scripts

Root management scripts coordinate validation, data imports, frontend development, and agent servers:

```json
{
  "scripts": {
    "validate": "npm run validate -w @opendevicedb/core",
    "import": "npm run import -w @opendevicedb/importers --",
    "dev": "npm run dev -w site",
    "mcp": "npm run start -w @opendevicedb/mcp",
    "components:build": "node scripts/build-components.ts --write"
  }
}
```
* `npm run validate`: Verifies all device records against `schema/device.schema.json` (`README.md:53`).
* `npm run import -- all`: Refreshes external snapshots in `data/imported/` (`README.md:54`).
* `npm run dev`: Launches the Astro website locally (`README.md:55`).
* `npm run mcp`: Starts the MCP server on stdio (`README.md:56`).

**Sources:** `package.json:10-27`, `README.md:51-57`

---

## Child Pages

For granular technical specifications, refer to the child pages:
- [Getting Started and Repo Conventions](#1.1) — Installation procedures, npm script references, workspace layouts, Node/Rust runtime requirements, and SPEC.md/POLICY.md enforcement rules.
- [Project Policy, Licensing and News](#1.2) — POLICY.md guidelines, LICENSE-DATA terms, evidence and claim standards, and release changelog history.

**Sources:** `README.md:36`, `SPEC.md:1-47`

---

