<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [HANDOFF.md](HANDOFF.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/run_evals.py](evals/run_evals.py)
- [meta/decision-log.md](meta/decision-log.md)

</details>



Superleads is a foreign-trade customer discovery and market research Skill Suite packaged as an evidence-backed plugin for Claude Code, Codex, and Hermes [.codex-plugin/plugin.json:1-4] [README.md:1-7]. Designed for B2B sales teams, export manufacturers, and trade specialists, the system provides structured capabilities to discover prospective overseas buyers, perform single-entity due diligence, and analyze product outbound market requirements [README.md:5-7] [README.en.md:5-7]. 

The core architecture operates under a strict evidence-boundary philosophy: raw search snippets are treated purely as discovery clues rather than verified facts, and every downstream claim or entity resolution must maintain traceable lineage back to opened and captured sources [README.md:33-38] [meta/decision-log.md:54-58]. Superleads supports three distinct business routes: bulk customer development, customer background research, and product outbound market analysis [meta/decision-log.md:3-8] [README.en.md:16-23].

## System Architecture and Code Mapping

User intent expressed in natural language is classified into concrete business routes and mapped onto execution state schemas and validation gates [TASKS.md:3-9]. The following diagram illustrates the flow from natural language intake to core code entities.

```mermaid
graph TD
    Title["Figure 1: Natural Language Intake to Code Entity Mapping"]
    NL["UserNaturalLanguageInput"] -->|"Classify Intake"| RouteScript["scripts/route_superleads_intake.py"]
    RouteScript -->|"Bulk Route"| BulkMode["bulk_customer_development"]
    RouteScript -->|"Background Route"| BackMode["customer_background_research"]
    RouteScript -->|"Market Route"| MarketMode["product_outbound_market_analysis"]
    BulkMode --> RunSchema["shared/schemas/run.json"]
    BackMode --> RunSchema
    MarketMode --> MarketSchema["shared/schemas/product-market-analysis.json"]
    RunSchema --> Preflight["scripts/preflight_capabilities.py"]
    MarketSchema --> Compiler["scripts/compile_product_market_evidence.py"]
```
Sources: `scripts/route_superleads_intake.py`, `shared/schemas/run.json`, `shared/schemas/product-market-analysis.json`, `scripts/preflight_capabilities.py`, `scripts/compile_product_market_evidence.py`

## Repository Layout

The repository is structured into isolated functional domains separating skill contracts, core runtime logic, validation scripts, evaluation fixtures, and authoritative specifications [.codex-plugin/plugin.json:17-17] [TASKS.md:50-56]:

- `skills/`: Agent skill contracts and entry prompt definitions (`using-superleads`, `researching-customer-background`, `analyzing-product-outbound-market`).
- `shared/`: Shared schemas (`shared/schemas/`), reference examples (`shared/references/`), and structural policies.
- `scripts/`: Executable runtime tools for capability preflight (`scripts/preflight_capabilities.py`), input prechecks (`scripts/precheck_superleads_uat_input.py`), evidence compilation (`scripts/compile_product_market_evidence.py`), and Markdown/workbook exporters (`scripts/export_superleads_markdown.py`, `scripts/export_workbook.py`).
- `evals/`: Test harnesses (`evals/run_evals.py`), behavioural cases, and verification suites.
- `spec/`: Authoritative markdown specification slices (1–36) governing data models, boundary rules, and execution contracts.
- `plugins/`: Lean runtime distribution packages built automatically for marketplace deployment [TASKS.md:50-56].

The build and packaging architecture ensures that only necessary runtime files are bundled into distribution targets, verified by automated distribution tests.

```mermaid
graph TD
    Title["Figure 2: Lean Runtime Package Build and Distribution Pipeline"]
    RootFiles["RootRepositoryFiles"] -->|"Build Package"| BuildScript["scripts/build_superleads_plugin_package.py"]
    BuildScript --> LeanPkg["dist/superleads"]
    LeanPkg -->|"Verify Integrity"| CheckScript["scripts/check_superleads_plugin_distribution.py"]
    CheckScript --> Marketplace["MarketplaceManifests"]
    Marketplace --> HostCache["HostRuntimeCache"]
```
Sources: `scripts/build_superleads_plugin_package.py`, `scripts/check_superleads_plugin_distribution.py`, `.claude-plugin/marketplace.json`

## Child Pages

For detailed technical documentation on specific subsystems, consult the following child pages:

- [Installation and Distribution](#1.1) — Marketplace manifests (`.claude-plugin`, `.codex-plugin`, `.agents/plugins`), install/update commands per host, Windows considerations, `requirements.txt`, and the lean runtime package under `plugins/superleads` built by `scripts/build_superleads_plugin_package.py` and verified by `scripts/check_superleads_plugin_distribution.py` [TASKS.md:50-56] [.claude-plugin/marketplace.json:1-18].
- [Repository Map and Conventions](#1.2) — Mirroring root sources into plugins, roles of `shared/references` versus `shared/internal-stages` and `shared/policies`, specification slices, `meta/decision-log.md`, `HANDOFF.md`/`TASKS.md` workflows, and versioning discipline [meta/decision-log.md:1-113] [TASKS.md:1-56].

Sources: `CHANGELOG.md`, `TASKS.md`, `HANDOFF.md`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `meta/decision-log.md`, `README.md`, `docs/superleads-common-commands.md`, `evals/run_evals.py`

---

