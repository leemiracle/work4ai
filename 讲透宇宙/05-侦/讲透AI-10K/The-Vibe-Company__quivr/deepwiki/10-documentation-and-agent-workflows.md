<!-- source: DeepWiki mcp.deepwiki.com · repo The-Vibe-Company/quivr · page 10 Documentation and Agent Workflows · fetched 2026-11-19 -->

# Documentation and Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs-site/api-reference/overview.mdx](docs-site/api-reference/overview.mdx)
- [docs-site/guides/described-alerts.mdx](docs-site/guides/described-alerts.mdx)
- [docs-site/index.mdx](docs-site/index.mdx)
- [docs-site/reference/compatibility.mdx](docs-site/reference/compatibility.mdx)
- [docs-site/reference/known-limits.mdx](docs-site/reference/known-limits.mdx)
- [docs-site/run-quivr/dedicated-vector-host.mdx](docs-site/run-quivr/dedicated-vector-host.mdx)
- [docs-site/run-quivr/record-search-measurements.mdx](docs-site/run-quivr/record-search-measurements.mdx)
- [docs-site/run-quivr/rerank-with-jev.mdx](docs-site/run-quivr/rerank-with-jev.mdx)
- [docs/adr/0004-documentation-rules-are-enforced-by-ci-only.md](docs/adr/0004-documentation-rules-are-enforced-by-ci-only.md)
- [docs/agents/documentation.md](docs/agents/documentation.md)
- [docs/agents/domain.md](docs/agents/domain.md)
- [docs/agents/fleet-workflow.md](docs/agents/fleet-workflow.md)
- [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md)
- [docs/agents/triage-labels.md](docs/agents/triage-labels.md)
- [scripts/docs.py](scripts/docs.py)
- [scripts/test_docs.py](scripts/test_docs.py)

</details>



## Purpose and Scope

This parent page provides an overview of the documentation infrastructure, publishing systems, and AI-agent development workflows used across the Quivr repository. Quivr maintains strict automated controls over both its human-facing documentation (`docs-site/`) and internal contributor notes (`docs/`), enforcing compliance via automated verification scripts [scripts/docs.py:1-46](). Concurrently, the repository implements a structured multi-agent fleet protocol governed by repository instructions [AGENTS.md:1-43]() and task definitions [docs/agents/issue-tracker.md:1-101]() to coordinate autonomous workers and human operators.

For deep technical details on documentation site structures, inventories, and agent coordination protocols, refer to the child pages:
- [Docs Sites and Inventory](#10.1)
- [Agent Skills and Fleet Workflow](#10.2)

```mermaid
graph TD
    Title["Documentation Infrastructure Mapping"]
    NL_Inventory["Documentation Inventory"] --> CE_InventoryToml["docs/inventory.toml:1-44"]
    NL_Enforcement["Documentation Verification Script"] --> CE_DocsPy["scripts/docs.py:1-46"]
    NL_PublicSite["Mintlify Site Source"] --> CE_DocsSite["docs-site/index.mdx:1-84"]

    CE_InventoryToml --> CE_DocsPy
    CE_DocsPy --> CE_DocsSite
```
*Sources: [docs/inventory.toml:1-44](), [scripts/docs.py:1-46](), [docs-site/index.mdx:1-84]()*

---

## 10.1. Docs Sites and Inventory

The repository separates internal architectural documentation from the public user-facing documentation site (`docs-site/`). Public documentation is structured around Mintlify configurations, providing guides, API references, and plugin catalogs. Internal notes, architectural decision records (ADRs), and domain inventories are strictly enforced by automated Python linting tools [scripts/docs.py:1-46]() which validate page budgets, relative link integrity, and inventory mappings in `docs/inventory.toml`.

For full details on Mintlify layouts, configuration files, and documentation validation enforcement, see [Docs Sites and Inventory](#10.1).

```mermaid
graph TD
    Title["Agent Fleet Workflow Mapping"]
    NL_Instructions["Repository Agent Rules"] --> CE_AgentsMd["AGENTS.md:1-44"]
    NL_Workflow["Fleet Workflow Protocol"] --> CE_FleetWorkflow["docs/agents/fleet-workflow.md:1-61"]
    NL_Tracker["Issue Tracker Guide"] --> CE_IssueTracker["docs/agents/issue-tracker.md:1-102"]

    CE_AgentsMd --> CE_FleetWorkflow
    CE_FleetWorkflow --> CE_IssueTracker
```
*Sources: [AGENTS.md:1-43](), [docs/agents/fleet-workflow.md:1-60](), [docs/agents/issue-tracker.md:1-101]()*

---

## 10.2. Agent Skills and Fleet Workflow

Autonomous coding agents and human developers operate under a strict fleet workflow protocol defined in repository instructions [AGENTS.md:1-43]() and fleet coordination specifications [docs/agents/fleet-workflow.md:1-60](). Linear serves as the central database for agent claims, tracking phases, and runtime assignments, while task decomposition and specifications follow standardized templates outlined in issue tracker documentation [docs/agents/issue-tracker.md:1-101](). Workers plan, implement, and ship pull requests without merging, leaving branch integration exclusively to designated coordinators.

For comprehensive details on agent skills, runtimes, triage labels, and fleet synchronization protocols, see [Agent Skills and Fleet Workflow](#10.2).

*Sources: [AGENTS.md:1-43](), [docs/agents/fleet-workflow.md:1-60](), [docs/agents/issue-tracker.md:1-101]() *

---

