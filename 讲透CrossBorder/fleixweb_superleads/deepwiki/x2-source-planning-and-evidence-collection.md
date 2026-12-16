<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · extra page Source Planning and Evidence Collection · fetched 2026-11-17 -->

# Source Planning and Evidence Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/product_market_collection_merge_cases.json](evals/cases/product_market_collection_merge_cases.json)
- [evals/cases/product_market_collection_pipeline_cases.json](evals/cases/product_market_collection_pipeline_cases.json)
- [evals/cases/product_market_source_collection_cases.json](evals/cases/product_market_source_collection_cases.json)
- [evals/cases/product_market_source_plan_cases.json](evals/cases/product_market_source_plan_cases.json)
- [evals/fixtures/source_collection_fail_local_path_input.json](evals/fixtures/source_collection_fail_local_path_input.json)
- [evals/fixtures/source_collection_fail_scope_mismatch_input.json](evals/fixtures/source_collection_fail_scope_mismatch_input.json)
- [evals/fixtures/source_collection_fail_token_url_input.json](evals/fixtures/source_collection_fail_token_url_input.json)
- [evals/fixtures/source_collection_fail_unopened_with_excerpt_input.json](evals/fixtures/source_collection_fail_unopened_with_excerpt_input.json)
- [evals/fixtures/source_collection_official_product_page_input.json](evals/fixtures/source_collection_official_product_page_input.json)
- [evals/fixtures/source_collection_official_product_page_output.json](evals/fixtures/source_collection_official_product_page_output.json)
- [evals/fixtures/source_collection_output_fail_duplicate_source_id.json](evals/fixtures/source_collection_output_fail_duplicate_source_id.json)
- [evals/fixtures/source_collection_output_fail_fact_objects.json](evals/fixtures/source_collection_output_fail_fact_objects.json)
- [evals/fixtures/source_collection_output_fail_not_evidence_false.json](evals/fixtures/source_collection_output_fail_not_evidence_false.json)
- [evals/fixtures/source_collection_output_fail_scope_mismatch.json](evals/fixtures/source_collection_output_fail_scope_mismatch.json)
- [evals/fixtures/source_collection_pdf_url_shell_input.json](evals/fixtures/source_collection_pdf_url_shell_input.json)
- [evals/fixtures/source_collection_pdf_url_shell_output.json](evals/fixtures/source_collection_pdf_url_shell_output.json)
- [evals/fixtures/source_collection_restricted_input.json](evals/fixtures/source_collection_restricted_input.json)
- [evals/fixtures/source_collection_restricted_output.json](evals/fixtures/source_collection_restricted_output.json)
- [evals/fixtures/source_plan_bulk_roro_brief.json](evals/fixtures/source_plan_bulk_roro_brief.json)
- [evals/fixtures/source_plan_hts_alias_us_china_brief.json](evals/fixtures/source_plan_hts_alias_us_china_brief.json)
- [evals/fixtures/source_plan_missing_target_brief.json](evals/fixtures/source_plan_missing_target_brief.json)
- [evals/fixtures/source_plan_origin_without_export_country_brief.json](evals/fixtures/source_plan_origin_without_export_country_brief.json)
- [evals/fixtures/source_plan_uniqlo_textile_us_brief.json](evals/fixtures/source_plan_uniqlo_textile_us_brief.json)
- [evals/fixtures/source_plan_xingheng_lithium_us_brief.json](evals/fixtures/source_plan_xingheng_lithium_us_brief.json)
- [evals/run_product_market_collection_pipeline_evals.py](evals/run_product_market_collection_pipeline_evals.py)
- [evals/run_product_market_source_collection_evals.py](evals/run_product_market_source_collection_evals.py)
- [evals/run_product_market_source_plan_evals.py](evals/run_product_market_source_plan_evals.py)
- [scripts/compile_product_market_evidence.py](scripts/compile_product_market_evidence.py)
- [scripts/plan_product_market_sources.py](scripts/plan_product_market_sources.py)
- [scripts/run_product_market_collection_pipeline.py](scripts/run_product_market_collection_pipeline.py)
- [shared/references/product-market-evidence-notes.example.json](shared/references/product-market-evidence-notes.example.json)
- [shared/references/product-outbound-market-intake.md](shared/references/product-outbound-market-intake.md)
- [tests/test_product_market_evidence_compiler.py](tests/test_product_market_evidence_compiler.py)

</details>



## Overview and Scope

This page covers the technical implementation of source planning, manual collection pipelines, and evidence compilation for the Product Outbound Market Analysis route within Superleads. The machinery described here operates under a strict **planning-only and evidence-boundary** philosophy: scripts such as `scripts/plan_product_market_sources.py` [scripts/plan_product_market_sources.py:1-7]() and `scripts/compile_product_market_evidence.py` [scripts/compile_product_market_evidence.py:1-8]() never search the web, open arbitrary URLs, crawl domains, or generate unverified market facts. Instead, they translate market briefs into auditable query plans, consume explicit opened observations, and compile them into structured graph objects without violating foundational boundaries.

Sources: `scripts/plan_product_market_sources.py`, `scripts/compile_product_market_evidence.py`, `scripts/run_product_market_collection_pipeline.py`

---

## 1. Source Planning Architecture (`plan_product_market_sources.py`)

The source planning phase ingests a market-analysis brief and produces an auditable query plan and selected seed Source Packs. The core script `scripts/plan_product_market_sources.py` [scripts/plan_product_market_sources.py:1-25]() enforces an execution level of `source_plan_only` and tags the output with `not_evidence: true`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Market Brief Intake"] --> B["Country & Product Aliases Resolution"]
        B --> C["Trigger Tag Matching"]
    end
    subgraph "Code Entity Space"
        C --> D["plan_product_market_sources.py"]
        D --> E["shared/source_packs/product_market_seed_packs.json"]
        E --> F["Generated Query Plan & Selected Source Packs"]
    end
    
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Bridging Natural Language Intake to Code Entity Source Planning.*

### Key Functions and Aliases
- **Country Aliasing**: `COUNTRY_ALIASES` [scripts/plan_product_market_sources.py:28-71]() normalizes various national designations (e.g., `"usa"`, `"840"`, `"美国"`, `"united states"`) into standardized jurisdiction strings.
- **Brief Field Aliases**: `BRIEF_FIELD_ALIASES` [scripts/plan_product_market_sources.py:86-201]() maps multilingual user inputs and shorthand terms to strict schema fields like `product_name`, `target_country_or_region`, `candidate_hs_hts`, and `origin_country_or_region`.
- **Trigger Packs**: `COMMON_TRIGGER_PACKS` [scripts/plan_product_market_sources.py:203-216]() evaluates specific product trigger tags (such as `lithium_battery`, `dangerous_goods`, or `textile`) to append specialized compliance and logistics query groups.

Sources: `scripts/plan_product_market_sources.py`

---

## 2. Source Packs and Query Templates

Source Packs are defined within `shared/source_packs/product_market_seed_packs.json` [evals/cases/product_market_source_plan_cases.json:5-5]() and loaded dynamically during the planning phase. Each pack bundles specific query templates (`qt_us_market_access_by_trigger`, `qt_us_duty_by_candidate_hs`, `qt_origin_proof_requirement`, etc.) [evals/cases/product_market_source_plan_cases.json:37-45]() tailored to distinct regulatory domains.

When a brief specifies a destination market (e.g., `United States`) and an export declaration context (e.g., `China`), `COUNTRY_TO_PACK` [scripts/plan_product_market_sources.py:73-84]() automatically selects general access packs, import tax packs, origin-proof packs, and transpacific logistics packs without executing live HTTP requests.

```mermaid
graph TD
    subgraph "Code Entity Space"
        G["product_market_seed_packs.json"] --> H["plan_product_market_sources.py"]
        H --> I["qt_us_market_access_by_trigger"]
        H --> J["qt_us_duty_by_candidate_hs"]
        H --> K["qt_us_origin_proof_requirement"]
        H --> L["qt_cn_export_country_requirements"]
    end

    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Seed Pack and Query Template Expansion.*

Sources: `scripts/plan_product_market_sources.py`, `evals/cases/product_market_source_plan_cases.json`

---

## 3. Collection Pipeline Execution (`run_product_market_collection_pipeline.py`)

The manual source collection merge/export pipeline is orchestrated by `scripts/run_product_market_collection_pipeline.py` [scripts/run_product_market_collection_pipeline.py:1-14](). As a convenience wrapper around lower-level collection and merge scripts, it executes a deterministic sequence:

1. `collect_product_market_sources.build_collection` [scripts/run_product_market_collection_pipeline.py:24]()
2. `merge_product_market_collection.build_merge_result` [scripts/run_product_market_collection_pipeline.py:25]()
3. Validation, auditing, and optional export [scripts/run_product_market_collection_pipeline.py:26]()

### Pipeline Guardrails
The pipeline strictly prohibits automated network interactions:
- `does_not_search_web = True` [scripts/run_product_market_collection_pipeline.py:122]()
- `does_not_open_sources = True` [scripts/run_product_market_collection_pipeline.py:123]()
- `does_not_fetch_or_download_sources = True` [scripts/run_product_market_collection_pipeline.py:124]()
- `does_not_create_search_logs = True` [scripts/run_product_market_collection_pipeline.py:125]()
- `does_not_create_evidence_cards = True` [scripts/run_product_market_collection_pipeline.py:126]()
- `does_not_create_matrix_rows = True` [scripts/run_product_market_collection_pipeline.py:127]()

New sources are appended exclusively as traceability entries under information sources and pending review items, preventing unverified URL injections from modifying the core factual matrix.

Sources: `scripts/run_product_market_collection_pipeline.py`

---

## 4. Evidence Compiler (`compile_product_market_evidence.py`)

The graph compiler script `scripts/compile_product_market_evidence.py` [scripts/compile_product_market_evidence.py:1-10]() processes concise, opened-source notes and integrates them into existing product-market graph structures. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Opened Source Observations & Notes"] --> N["Extracted Attribute Values & Quotations"]
    end
    subgraph "Code Entity Space"
        N --> O["compile_product_market_evidence.py"]
        O --> P["validate_product_market_analysis.py"]
        O --> Q["EvidenceCard & MatrixRowRecord Integration"]
    end

    style O fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style Q fill:none,stroke:#000,stroke-width:1px
```
*Diagram 3: Evidence Compilation and Validation Flow.*

### Compiler Constraints
- **Graph Compiler Role**: The compiler never searches, opens URLs, classifies authority levels, or upgrades note statuses autonomously [scripts/compile_product_market_evidence.py:5-8]().
- **Input Keys**: Accepts structured roots under `NOTE_ROOT_KEYS` (`product_attributes`, `authority_notes`, `matrix_row_templates`, `evidence_notes`) [scripts/compile_product_market_evidence.py:52]().
- **Validation Gate**: Compiled graphs are subsequently validated using `validate_product_market_analysis.validate_graph()` [scripts/compile_product_market_evidence.py:19]() to ensure schema compliance across all twelve standard sheets [scripts/compile_product_market_evidence.py:38-51]().

Sources: `scripts/compile_product_market_evidence.py`, `tests/test_product_market_evidence_compiler.py`

---

## 5. Evaluation Fixtures and Test Harness

Quality assurance for source planning and collection is enforced through dedicated eval fixtures and runner suites:

| Suite Name | Runner Script | Case Definition File | Purpose |
| :--- | :--- | :--- | :--- |
| **Source Plan Evals** | `evals/run_product_market_source_plan_evals.py` [evals/run_product_market_source_plan_evals.py:1-18]() | `evals/cases/product_market_source_plan_cases.json` [evals/cases/product_market_source_plan_cases.json:1-6]() | Asserts correct pack selection, template inclusion, alias normalization, and `source_plan_only` boundary rules. |
| **Collection Pipeline Evals** | `evals/run_product_market_collection_pipeline_evals.py` [evals/run_product_market_collection_pipeline_evals.py:1-18]() | `evals/cases/product_market_collection_pipeline_cases.json` [evals/cases/product_market_collection_pipeline_cases.json:1-5]() | Validates collect-merge-validate workflows and rejects invalid token URLs, local paths, or unopened excerpts. |
| **Compiler Unit Tests** | `unittest` framework | `tests/test_product_market_evidence_compiler.py` [tests/test_product_market_evidence_compiler.py:1-12]() | Guards attribute projection, evidence note mapping, and graph validation integration. |

Sources: `evals/run_product_market_source_plan_evals.py`, `evals/cases/product_market_source_plan_cases.json`, `evals/cases/product_market_collection_pipeline_cases.json`, `tests/test_product_market_evidence_compiler.py`

---

