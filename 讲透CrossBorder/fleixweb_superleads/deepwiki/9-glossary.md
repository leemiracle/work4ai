<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [HANDOFF.md](HANDOFF.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/cases/product_market_analysis_cases.json](evals/cases/product_market_analysis_cases.json)
- [evals/cases/superleads_user_visible_output_cases.json](evals/cases/superleads_user_visible_output_cases.json)
- [evals/run_evals.py](evals/run_evals.py)
- [evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md](evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md)
- [meta/decision-log.md](meta/decision-log.md)
- [scripts/export_product_market_workbook.py](scripts/export_product_market_workbook.py)
- [scripts/route_superleads_intake.py](scripts/route_superleads_intake.py)
- [scripts/superleads_execution_state.py](scripts/superleads_execution_state.py)
- [scripts/validate_product_market_analysis.py](scripts/validate_product_market_analysis.py)
- [scripts/validate_superleads_user_visible_output.py](scripts/validate_superleads_user_visible_output.py)
- [shared/references/default-discovery-reference.md](shared/references/default-discovery-reference.md)
- [shared/references/status-labels.md](shared/references/status-labels.md)
- [shared/schemas/product-market-analysis.schema.json](shared/schemas/product-market-analysis.schema.json)
- [tests/test_superleads_execution_state.py](tests/test_superleads_execution_state.py)
- [tests/test_superleads_task_modes.py](tests/test_superleads_task_modes.py)
- [tests/test_user_visible_boundary_projection.py](tests/test_user_visible_boundary_projection.py)

</details>



## Purpose and Scope

This wiki page defines the authoritative technical vocabulary, data objects, runtime contracts, and validation concepts used across the Superleads codebase. It serves as a cross-reference for developers, maintainers, and automated agents interacting with the repository at https://github.com/fleixweb/superleads. Each term includes its definition, operational behavior, and direct code pointers to its implementation or schema definition.

---

## 1. Routing, Task Modes, and Tiers

### L1 / L2
- **Definition**: The two operational tiers of Superleads research. **L1 (Discovery / Fast Tier)** focuses on quick public-signal collection, candidate pool extraction, and optional signal supplementation without deep contact-attribution validation. **L2 (Formal / Deep Tier)** performs rigorous verification, contact ownership mapping, audit checks, and official workbook compilation.
- **Code Pointers**: Defined conceptually in `shared/references/default-discovery-reference.md` and enforced in `scripts/audit_delivery.py` and `scripts/export_workbook.py`.
- **Sources**: `shared/references/default-discovery-reference.md:1-103` [shared/references/default-discovery-reference.md](), `scripts/audit_delivery.py:1-50` [scripts/audit_delivery.py]()

### discovery_snapshot
- **Definition**: A task mode representing rapid, breadth-first discovery of matching customer entities from public web sources, yielding a discovery candidate pool without forcing full L2 verification overhead.
- **Code Pointers**: Implemented and classified in `scripts/superleads_task_modes.py` and `scripts/route_superleads_intake.py`.
- **Sources**: `scripts/superleads_task_modes.py:1-60` [scripts/superleads_task_modes.py](), `scripts/route_superleads_intake.py:1-75` [scripts/route_superleads_intake.py]()

### formal_research
- **Definition**: A deep-verification task mode triggered when an audited standard development list or comprehensive background report is requested, invoking complete graph validation and audit rules.
- **Code Pointers**: Classified in `scripts/superleads_task_modes.py` and audited via `scripts/audit_delivery.py`.
- **Sources**: `scripts/superleads_task_modes.py:20-80` [scripts/superleads_task_modes.py](), `scripts/audit_delivery.py:1-65` [scripts/audit_delivery.py]()

### material_triage
- **Definition**: A preliminary task mode for reviewing, validating, and structuring user-supplied source materials, documents, or raw input data before executing deeper research or evidence compilation.
- **Code Pointers**: Handled in `scripts/superleads_task_modes.py` and evaluated via `scripts/precheck_superleads_uat_input.py`.
- **Sources**: `scripts/superleads_task_modes.py:10-50` [scripts/superleads_task_modes.py](), `scripts/precheck_superleads_uat_input.py:1-45` [scripts/precheck_superleads_uat_input.py]()

### route names
- **Definition**: The programmatic and user-facing identifiers for the three distinct business pathways supported by Superleads: `bulk_customer_development`, `customer_background_research`, and `product_outbound_market_analysis`.
- **Code Pointers**: Classified in `scripts/route_superleads_intake.py` and validated in `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `scripts/route_superleads_intake.py:50-150` [scripts/route_superleads_intake.py](), `scripts/validate_superleads_user_visible_output.py:57-88` [scripts/validate_superleads_user_visible_output.py]()

```mermaid
graph TD
    Intake["Natural Language Prompt"] --> Classify["route_superleads_intake.py: classify()"]
    Classify --> RouteBulk["bulk_customer_development"]
    Classify --> RouteBack["customer_background_research"]
    Classify --> RouteMarket["product_outbound_market_analysis"]
    RouteBulk --> ModeL1["discovery_snapshot (L1)"]
    RouteBulk --> ModeL2["formal_research (L2)"]
    RouteBack --> ModeBack["Customer Background Research"]
    RouteMarket --> ModeMarket["Product Outbound Market Analysis"]

    classDef default stroke:#000,fill:none;
```
*Sources: `scripts/route_superleads_intake.py:1-156` [scripts/route_superleads_intake.py](), `scripts/superleads_task_modes.py:1-90` [scripts/superleads_task_modes.py]()*

---

## 2. Bulk Customer Development & Delivery Entities

### candidate pool
- **Definition**: The L1 primary delivery structure consisting of a collection of discovered candidate entities, their basic attributes, and their signal summaries without requiring full entity normalization.
- **Code Pointers**: Defined in `shared/references/default-discovery-reference.md` and exported via `scripts/export_superleads_markdown.py`.
- **Sources**: `shared/references/default-discovery-reference.md:14-48` [shared/references/default-discovery-reference.md](), `scripts/export_superleads_markdown.py:30-90` [scripts/export_superleads_markdown.py]()

### standard development list
- **Definition**: An audited L2 delivery product consisting of an official workbook as the primary artifact plus a companion Markdown report, verifying business relevance and contact attribution.
- **Code Pointers**: Validated in `scripts/audit_delivery.py` and exported in `scripts/export_workbook.py`.
- **Sources**: `scripts/audit_delivery.py:1-80` [scripts/audit_delivery.py](), `scripts/export_workbook.py:20-110` [scripts/export_workbook.py]()

### initial_lead_list
- **Definition**: A historical or narrowly scoped nomenclature referencing the base L1 public-signal supplement subset, separated from full social, map, and trade summary sections unless explicitly requested.
- **Code Pointers**: Documented in `CHANGELOG.md` and validated in `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `CHANGELOG.md:45-53` [CHANGELOG.md](), `scripts/validate_superleads_user_visible_output.py:104-116` [scripts/validate_superleads_user_visible_output.py]()

### business_relevance_status
- **Definition**: A candidate property classifying business fit into one of five mutually exclusive states: `directly_related`, `possibly_related`, `insufficient_information`, `identity_pending`, or `explicitly_excluded_or_unrelated`.
- **Code Pointers**: Defined in `shared/references/default-discovery-reference.md` and tested in `tests/test_user_visible_boundary_projection.py`.
- **Sources**: `shared/references/default-discovery-reference.md:51-70` [shared/references/default-discovery-reference.md](), `tests/test_user_visible_boundary_projection.py:63-92` [tests/test_user_visible_boundary_projection.py]()

### UnassignedContactLead
- **Definition**: A data record representing an extracted public contact point (e.g., email, phone, contact form) that has not yet undergone rigorous entity attribution or ownership verification.
- **Code Pointers**: Managed within execution state helpers in `scripts/superleads_execution_state.py`.
- **Sources**: `scripts/superleads_execution_state.py:1-120` [scripts/superleads_execution_state.py]()

```mermaid
graph TD
    Pool["Candidate Pool (L1)"] --> Re {"business_relevance_status evaluated?"}
    Re -->|Direct/Possible| Match["Entity Matched & Observed"]
    Re -->|Pending/Insufficient| Unres["Unresolved / Identity Pending"]
    Match --> Audit["audit_delivery.py: audit_graph()"]
    Audit --> Standard["Standard Development List (L2)"]
    Standard --> Workbook["export_workbook.py: export_workbook"]

    classDef default stroke:#000,fill:none;
```
*Sources: `shared/references/default-discovery-reference.md:26-70` [shared/references/default-discovery-reference.md](), `scripts/audit_delivery.py:1-75` [scripts/audit_delivery.py]()*

---

## 3. Graph Models & Evidence Structures

### ResearchGraph
- **Definition**: The core JSON schema graph structure containing runs, briefs, plans, candidates, search logs, sources, observations, entities, and claims for customer research routes.
- **Code Pointers**: Defined in `shared/schemas/research-graph.schema.json` and validated by `scripts/validate_research_graph.py`.
- **Sources**: `shared/schemas/research-graph.schema.json:1-100` [shared/schemas/research-graph.schema.json](), `scripts/validate_research_graph.py:1-90` [scripts/validate_research_graph.py]()

### ProductMarketAnalysisGraph
- **Definition**: An independent JSON schema graph structure for the product outbound market analysis route, modeling trade premises, product attributes, evidence cards, and matrix rows.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and validated in `scripts/validate_product_market_analysis.py`.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:1-120` [shared/schemas/product-market-analysis.schema.json](), `scripts/validate_product_market_analysis.py:1-110` [scripts/validate_product_market_analysis.py]()

### TradePremise
- **Definition**: A structural record in product market analysis defining geo-roles (seller/export declaration country, country of origin, actual port of departure, and destination country/market).
- **Code Pointers**: Modeled in `shared/schemas/product-market-analysis.schema.json` and checked in `meta/decision-log.md`.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:20-60` [shared/schemas/product-market-analysis.schema.json](), `meta/decision-log.md:14-18` [meta/decision-log.md]()

### EvidenceCard
- **Definition**: A structured card uniting opened source observations, excerpts, corroboration records, freshness records, and authority verification records into a verifiable claim unit.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and compiled via `scripts/compile_product_market_evidence.py`.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:40-90` [shared/schemas/product-market-analysis.schema.json](), `scripts/compile_product_market_evidence.py:1-89` [scripts/compile_product_market_evidence.py]()

### MatrixRowRecord
- **Definition**: A row entry within the product market analysis output matrix representing an evaluated domain (such as tariffs, regulatory access, or logistics) backed by EvidenceCards.
- **Code Pointers**: Validated in `scripts/validate_product_market_analysis.py` and exported via `scripts/export_product_market_workbook.py`.
- **Sources**: `scripts/validate_product_market_analysis.py:30-100` [scripts/validate_product_market_analysis.py](), `scripts/export_product_market_workbook.py:1-90` [scripts/export_product_market_workbook.py]()

### SearchLog / Source / Observation / Claim
- **Definition**: The fundamental provenance chain where a query produces a `SearchLog`, leading to an opened `Source`, capturing a verbatim `Observation`, and resulting in a grounded `Claim`.
- **Code Pointers**: Defined across `shared/schemas/research-graph.schema.json` and validated by graph validation scripts.
- **Sources**: `shared/schemas/research-graph.schema.json:50-150` [shared/schemas/research-graph.schema.json]()

```mermaid
graph TD
    SearchLog["SearchLog (Query & Results)"] --> Source["Source (Target URL / Entry)"]
    Source --> Observation["Observation (Verbatim Excerpt)"]
    Observation --> EvidenceCard["EvidenceCard (Corroborated)"]
    EvidenceCard --> MatrixRow["MatrixRowRecord / Candidate Signal"]
    MatrixRow --> Graph["ResearchGraph / ProductMarketAnalysisGraph"]

    classDef default stroke:#000,fill:none;
```
*Sources: `shared/schemas/research-graph.schema.json:1-120` [shared/schemas/research-graph.schema.json](), `shared/schemas/product-market-analysis.schema.json:1-100` [shared/schemas/product-market-analysis.schema.json]()*

---

## 4. Evidence Boundary and Quality Records

### CorroborationRecord
- **Definition**: A record verifying that a claim or observation is supported by multiple independent, non-colliding source observations.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and evaluated in market validation rules.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:60-95` [shared/schemas/product-market-analysis.schema.json]()

### FreshnessRecord
- **Definition**: A metadata record capturing the observation date, validity window, and recency status of a gathered source to prevent stale data from being treated as current.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and tested in eviction/validation test suites.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:70-105` [shared/schemas/product-market-analysis.schema.json]()

### AuthorityVerificationRecord
- **Definition**: An evaluation record ensuring that evidence backing high-stakes regulatory, tariff, or compliance claims originates from official, authoritative, or primary sources rather than aggregate summaries.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and enforced by market analysis validators.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:80-115` [shared/schemas/product-market-analysis.schema.json]()

```mermaid
graph TD
    Raw["Raw Claim / Observation"] --> Corroboration["CorroborationRecord (Multi-Source Check)"]
    Raw --> Freshness["FreshnessRecord (Recency & Validity Window)"]
    Raw --> Authority["AuthorityVerificationRecord (Primary Source Check)"]
    Corroboration --> Valid["Valid EvidenceCard"]
    Freshness --> Valid
    Authority --> Valid

    classDef default stroke:#000,fill:none;
```
*Sources: `shared/schemas/product-market-analysis.schema.json:60-120` [shared/schemas/product-market-analysis.schema.json]() *

---

## 5. Runtime Machinery, Delivery, and Packaging

### capability gate
- **Definition**: A preflight check verifying whether host capabilities (`search.web`, `source.open`, `browser.render`, `document.extract`) are available, unknown, or blocked before executing research routines.
- **Code Pointers**: Implemented in `scripts/preflight_capabilities.py`.
- **Sources**: `scripts/preflight_capabilities.py:1-100` [scripts/preflight_capabilities.py]()

### artifact-directory ladder
- **Definition**: A three-level file-delivery hierarchy: host-provided artifact directory, writable workspace root, and chat-only fallback. Ensures robust file export across diverse execution hosts.
- **Code Pointers**: Documented in `CHANGELOG.md` and implemented in `scripts/export_workbook.py`.
- **Sources**: `CHANGELOG.md:51-63` [CHANGELOG.md](), `scripts/export_workbook.py:1-50` [scripts/export_workbook.py]()

### no-script delivery contract
- **Definition**: The authoritative contract regulating Markdown and table layout structures for no-script and standard outputs, ensuring fixed section orders and canonical headers.
- **Code Pointers**: Documented in `CHANGELOG.md` and enforced via `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `CHANGELOG.md:34-44` [CHANGELOG.md](), `scripts/validate_superleads_user_visible_output.py:20-103` [scripts/validate_superleads_user_visible_output.py]()

### claimed-path attestation
- **Definition**: An audit and measurement protocol that verifies whether executed execution paths match stated tasks and records git snapshots, timing metrics, and pass/fail gates.
- **Code Pointers**: Implemented in `scripts/measure_superleads_uat.py`.
- **Sources**: `scripts/measure_superleads_uat.py:1-55` [scripts/measure_superleads_uat.py]()

### lean runtime package
- **Definition**: The stripped-down distribution artifact (`dist/superleads/`) containing only necessary manifests, hooks, skills, scripts, shared modules, and specs, built specifically for plugin marketplaces.
- **Code Pointers**: Built by `scripts/build_superleads_plugin_package.py` and verified by `scripts/check_superleads_plugin_distribution.py`.
- **Sources**: `CHANGELOG.md:100-102` [CHANGELOG.md](), `scripts/build_superleads_plugin_package.py:1-60` [scripts/build_superleads_plugin_package.py]()

```mermaid
graph TD
    Preflight["Preflight Checks (preflight_capabilities.py)"] --> Ladder["Artifact Directory Ladder (Host -> Workspace -> Chat)"]
    Ladder --> Export["Export Workbooks & Markdown"]
    Export --> Package["Lean Runtime Package (build_superleads_plugin_package.py)"]
    Package --> UAT["Attestation & Measurement (measure_superleads_uat.py)"]

    classDef default stroke:#000,fill:none;
```
*Sources: `scripts/preflight_capabilities.py:1-90` [scripts/preflight_capabilities.py](), `scripts/build_superleads_plugin_package.py:1-55` [scripts/build_superleads_plugin_package.py](), `scripts/measure_superleads_uat.py:1-50` [scripts/measure_superleads_uat.py]() *

---

## 6. Guardrails and Validation Vocabulary

### user-visible status words
- **Definition**: The mandatory, localized vocabulary required in user-facing reports (such as `已匹配主体`, `主体待确认`, `信息不足`, `来源受限`) to prevent ambiguous or misleading status presentations.
- **Code Pointers**: Validated in `scripts/validate_superleads_user_visible_output.py` and tested in `tests/test_user_visible_boundary_projection.py`.
- **Sources**: `scripts/validate_superleads_user_visible_output.py:20-88` [scripts/validate_superleads_user_visible_output.py](), `tests/test_user_visible_boundary_projection.py:63-112` [tests/test_user_visible_boundary_projection.py]()

### internal language leakage
- **Definition**: A defect where internal runtime identifiers, schema class names, script filenames (e.g., `EvidenceCard`, `SearchLog`, `preflight_capabilities.py`), or stack traces leak into user-facing Markdown or chat responses.
- **Code Pointers**: Guarded against in `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `scripts/validate_superleads_user_visible_output.py:190-251` [scripts/validate_superleads_user_visible_output.py]()

```mermaid
graph TD
    Output["Generated Output Text"] --> CheckLeak["validate_superleads_user_visible_output.py (Leakage Check)"]
    Output --> CheckWords["Verify User-Visible Status Words"]
    CheckLeak -->|Pass| Clean["Deliver to User"]
    CheckLeak -->|Fail| Reject["Reject Output (Internal Language Detected)"]
    CheckWords -->|Pass| Clean
    CheckWords -->|Fail| Reject

    classDef default stroke:#000,fill:none;
```
*Sources: `scripts/validate_superleads_user_visible_output.py:1-251` [scripts/validate_superleads_user_visible_output.py]() *