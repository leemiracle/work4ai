<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 5 Data Model, Validation and Auditing · fetched 2026-11-17 -->

# Data Model, Validation and Auditing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_superleads_common.py](scripts/_superleads_common.py)
- [scripts/audit_delivery.py](scripts/audit_delivery.py)
- [scripts/audit_product_market_analysis.py](scripts/audit_product_market_analysis.py)
- [scripts/export_workbook.py](scripts/export_workbook.py)
- [scripts/schema_validation.py](scripts/schema_validation.py)
- [scripts/validate_research_graph.py](scripts/validate_research_graph.py)
- [shared/policies/cross-platform-rules.md](shared/policies/cross-platform-rules.md)
- [shared/schemas/research-graph.schema.json](shared/schemas/research-graph.schema.json)
- [tests/test_schema_validation.py](tests/test_schema_validation.py)
- [tests/test_zero_config_export.py](tests/test_zero_config_export.py)

</details>



## Purpose and Scope
This section provides a high-level overview of the Superleads JSON graph data model and the rigorous gate chain that governs how data flows from raw intake and collection through validation and auditing, culminating in delivery and export. Superleads models research sessions as interconnected JSON graphs (`ResearchGraph` and `ProductMarketAnalysisGraph`) defined by strict local JSON schemas. Before any artifact can be exported to spreadsheets or Markdown reports, it must successfully pass through a deterministic validation and delivery audit pipeline.

For deep technical details, schema definitions, validation rules, and consistency scripts, see the respective child pages:
- [Schemas and Graph Structures](#5.1)
- [Graph Validation and Delivery Audit](#5.2)
- [Rule Ownership and Consistency Checks](#5.3)

---

## 5.1 Schemas and Graph Structures

Superleads structures all domain state inside JSON graph documents. These documents tie together runs, briefs, plans, candidates, sources, observations, entities, claims, and contact points [scripts/_superleads_common.py:89-95](). The schema repository under `shared/schemas/` houses Draft 2020-12 compatible JSON schemas (`research-graph.schema.json`, `product-market-analysis.schema.json`, `run.schema.json`, `plan.schema.json`, and `brief.schema.json`) [shared/schemas/research-graph.schema.json:1-10]().

To maintain hermetic portability across agent environments, schema validation is handled locally by `scripts/schema_validation.py`, which resolves references without contacting external URIs or requiring active network access [scripts/schema_validation.py:1-21]().

For detailed schema definitions, referencing strategies, and field specifications, see [Schemas and Graph Structures](#5.1).

```mermaid
graph TD
    A["UserIntake / NL Input"] --> B["schema_validation.py"]
    B --> C["shared/schemas/research-graph.schema.json"]
    B --> D["shared/schemas/run.schema.json"]
    B --> E["shared/schemas/brief.schema.json"]
    B --> F["shared/schemas/plan.schema.json"]
    C --> G["ResearchGraph JSON Document"]
```
*Figure 5.1: Schema validation and graph loading structure connecting `schema_validation.py` to graph schemas.*

Sources: `scripts/schema_validation.py:1-21`, `shared/schemas/research-graph.schema.json:1-10`, `scripts/_superleads_common.py:89-95`

---

## 5.2 Graph Validation and Delivery Audit

The core quality control mechanism in Superleads is a sequential gate chain: **Validate → Audit → Export**. 

1. **Validation (`validate_research_graph.py`)**: Checks structural integrity, foreign key references among ID fields, anchor text constraints, and translation derivations [scripts/validate_research_graph.py:1-74]().
2. **Delivery Audit (`audit_delivery.py` / `audit_product_market_analysis.py`)**: Evaluates whether the validated graph meets readiness conditions for formal business delivery, verifying minimum content presence, review provenance, and evidence support scopes [scripts/audit_delivery.py:1-42](), [scripts/audit_product_market_analysis.py:1-19]().
3. **Export (`export_workbook.py`)**: Consumes audited graphs to generate workbooks or markdown reports [scripts/export_workbook.py:1-32]().

```mermaid
graph TD
    RG["ResearchGraph JSON"] --> V["validate_research_graph.py"]
    V -->|Invariants Pass| A["audit_delivery.py"]
    A -->|Delivery Status Checked| E["export_workbook.py"]
    E --> W["XLSX/CSV Workbooks & Markdown Reports"]
```
*Figure 5.2: The validation, auditing, and export gate chain linking `validate_research_graph.py`, `audit_delivery.py`, and `export_workbook.py`.*

Sources: `scripts/validate_research_graph.py:1-74`, `scripts/audit_delivery.py:1-42`, `scripts/audit_product_market_analysis.py:1-19`, `scripts/export_workbook.py:1-32`

For comprehensive documentation on error codes, attestation requirements, and audit rules, see [Graph Validation and Delivery Audit](#5.2).

---

## 5.3 Rule Ownership and Consistency Checks

Because Superleads rules must be mirrored between the repository root (`SKILL.md`, `references/`, `scripts/`) and the packaged distribution mirror (`plugins/superleads/`), consistency maintenance is automated [plugins/superleads/]() (see [Rule Ownership and Consistency Checks](#5.3)). 

The repository maintains strict rule boundaries defined in `meta/rule-ownership.md`. Consistency check scripts (`scripts/check_superleads_rule_consistency.py` and test suites `tests/test_rule_consistency.py`) scan the codebase to prevent drift between root governance files and plugin runtime assets.

For information on rule synchronization, metadata contracts, and validation tests, see [Rule Ownership and Consistency Checks](#5.3).

Sources: `shared/policies/cross-platform-rules.md:1-10`

---

