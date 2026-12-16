<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 5 Reporting, Workflows, and Productivity Plugins · fetched 2026-11-16 -->

# Reporting, Workflows, and Productivity Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [plugins/ludus/.codex-plugin/plugin.json](plugins/ludus/.codex-plugin/plugin.json)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

This section provides a high-level overview of the non-security-operations plugins within the SpecterOps skills repository. While offensive security plugins focus on direct tradecraft and analysis, productivity and workflow plugins streamline administrative overhead, report generation, exercise tracking, development scaffolding, research synthesis, and cyber range provisioning. 

These capabilities are organized into modular plugins that integrate with AI assistants such as Codex and Claude Code via standardized manifests (`.codex-plugin/plugin.json` and `.claude-plugin/plugin.json`) [README.md:5-7, README.md:70] and are cataloged in `tools/maintenance/catalog.toml:41-68`.

Sources: `README.md:1-125`, `tools/maintenance/catalog.toml:41-68`

---

## 5.1 Report Drafting and Timeline Plugins

The reporting and tracking ecosystem encompasses the `report-drafting` and `report-timeline` plugins [README.md:122, README.md:124]. The `report-drafting` plugin provides skills for drafting finding reports, maintaining operation logs (`ghostwriter-oplog`), and interacting with Ghostwriter instances via Model Context Protocol (`ghostwriter-mcp`) [README.md:122]. This enables operators to synchronize assessment artifacts directly with centralized reporting platforms.

The `report-timeline` plugin consolidates multi-source timelines into unified chronological artifacts [README.md:124]. It ingests terminal recordings (`timeline-asciinema`), C2 activity from Cobalt Strike and Mythic (`timeline-cobaltstrike`, `timeline-mythic`), and platform logs (`timeline-ghostwriter`), processing them through normalization and consolidation workflows (`timeline-consolidator`, `timeline-workflow`).

For deep technical details, configuration schemas, and step-by-step operator workflows, see [Report Drafting and Timeline Plugins](#5.1).

### Timeline Consolidation Architecture

```mermaid
graph TD
    sub511[""timeline-asciinema""] --> sub512[""timeline-consolidator""]
    sub512[""timeline-cobaltstrike""] --> sub512
    sub513[""timeline-mythic""] --> sub512
    sub514[""timeline-ghostwriter""] --> sub512
    sub512 --> sub515[""timeline-workflow""]
```
*Figure 5.1: Mapping of multi-source timeline plugins to the consolidation pipeline.*

Sources: `README.md:122-124`, `tools/maintenance/catalog.toml:41-53`

---

## 5.2 Development Workflows, Research, and Ludus

Productivity and development infrastructure are supported by `workflows-development`, `workflows-research`, `codex-observability`, and the `ludus` plugin [README.md:113, README.md:115, README.md:125, README.md:128]. 

- **workflows-development**: Focuses on repository hygiene, git operations (`git-cleanup`, `git-preflight`, `git-merge`), automated `README` generation, and project scaffolding for Python and security tools (`scaffold-python`, `scaffold-security`) [README.md:113].
- **workflows-research**: Provides structured methodologies for source-backed research, information synthesis, and reference verification [README.md:115].
- **codex-observability**: Delivers activity reporting and telemetry workflows to monitor assistant execution and token usage [README.md:125].
- **ludus**: Manages Proxmox-backed cyber range infrastructure configurations, providing full API, CLI, and deployment references [README.md:128, plugins/ludus/.codex-plugin/plugin.json:14-17].

For detailed technical breakdowns, script implementations, and range deployment guides, see [Development Workflows, Research, and Ludus](#5.2).

### Productivity and Range Provisioning Entity Mapping

```mermaid
graph TD
    sub521[""workflows-development""] --> sub522[""scaffold-python""]
    sub521 --> sub523[""git-preflight""]
    sub524[""workflows-research""] --> sub525[""source-research""]
    sub526[""ludus""] --> sub527[""cyber-range-api""]
    sub528[""codex-observability""] --> sub529[""telemetry-reporting""]
```
*Figure 5.2: Relationship between productivity workflows and underlying execution entities.*

Sources: `README.md:113-128`, `plugins/ludus/.codex-plugin/plugin.json:1-37`

---

