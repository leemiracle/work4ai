<!-- source: DeepWiki mcp.deepwiki.com · repo fleixweb/superleads · page 6 Delivery and Export Pipeline · fetched 2026-11-17 -->

# Delivery and Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/superleads_markdown_delivery_cases.json](evals/cases/superleads_markdown_delivery_cases.json)
- [evals/run_superleads_markdown_delivery_evals.py](evals/run_superleads_markdown_delivery_evals.py)
- [evals/user_visible_outputs/bulk_customer_development_us_generator_aftermarket.md](evals/user_visible_outputs/bulk_customer_development_us_generator_aftermarket.md)
- [scripts/_superleads_common.py](scripts/_superleads_common.py)
- [scripts/check_superleads_formal_markdown_delivery.py](scripts/check_superleads_formal_markdown_delivery.py)
- [scripts/export_superleads_markdown.py](scripts/export_superleads_markdown.py)
- [scripts/export_workbook.py](scripts/export_workbook.py)
- [scripts/validate_research_graph.py](scripts/validate_research_graph.py)
- [tests/test_public_enrichment.py](tests/test_public_enrichment.py)

</details>



## Purpose and Scope
The Delivery and Export Pipeline is the final gate in Superleads where audited internal research graphs and analysis matrices are transformed into user-visible workbooks (XLSX/CSV) and structured Markdown reports. This tier operates as a strict rendering and validation layer: it does not perform web searches, open external sources, or synthesize new business facts. Instead, it projects structured data into business language while enforcing rigorous user-visible guardrails, internal leakage filters, and footer contracts.

For deep technical details on each export and validation subsystem, refer to the following child pages:
- [Workbook Export](#6.1)
- [Markdown Delivery Export](#6.2)
- [User-Visible Output Guardrails](#6.3)

---

## 6.1. Workbook Export
Audited research graphs and market analysis structures are serialized into tabular workbook formats supporting both XLSX and UTF-8-SIG CSV modes. The workbook exporter dynamically builds sheets based on the active review mode and business route (e.g., initial candidate pools, standard development lists, or market analysis matrices).

Workbook generation is handled primarily by `scripts/export_workbook.py` and `scripts/export_product_market_workbook.py`. These scripts manage sheet creation, manifest generation, contact export status filtering (`ready`, `export_with_source_note`, `hold_no_source`, `hold_inferred`), and local path leak scanning to ensure that raw file paths or internal IDs never escape into user deliverables.

For full implementation details, sheet structures, and manifest handling, see [Workbook Export](#6.1).

**Sources:** `scripts/export_workbook.py:1-139`, `scripts/export_superleads_markdown.py:27-38`

---

## 6.2. Markdown Delivery Export
Once workbooks or matrices are built, Superleads renders them into conversational, user-facing Markdown reports using `scripts/export_superleads_markdown.py`. This script serves as a thin delivery layer across the three business routes: bulk customer development, customer background research, and product outbound market analysis.

The Markdown exporter applies fixture patching, string formatting, and a set of internal string replacements (`_safe_text`) to translate internal terminology (such as `EvidenceCard`, `SearchLog`, or `eval`) into user-friendly business phrasing (such as `证据记录`, `搜索记录`, `检查`). It also enforces the mandatory footer contract via `superleads_user_guidance.py` and runs claimed-path checks to verify byte-for-byte delivery integrity.

For details on route builders, internal replacement maps, and formal delivery references, see [Markdown Delivery Export](#6.2).

**Sources:** `scripts/export_superleads_markdown.py:1-124`, `scripts/export_superleads_markdown.py:1-48`

---

## 6.3. User-Visible Output Guardrails
To prevent hallucinations, overclaims, and internal schema leaks, all rendered Markdown outputs pass through a final validation gate implemented by `scripts/validate_superleads_user_visible_output.py`. 

This validator checks generated artifacts for internal language leakage, ungrounded value judgments (such as pricing recommendations or purchase probabilities), route crossings, and basis-status integrity. It ensures that status projection vocabulary strictly adheres to the definitions established in the Superleads kernel specifications (Slice AE).

For a complete breakdown of error codes, validation checks, and output guardrails, see [User-Visible Output Guardrails](#6.3).

**Sources:** `scripts/export_superleads_markdown.py:42`, `evals/cases/superleads_markdown_delivery_cases.json:1-5`

---

## Pipeline Architecture & Code Entity Mapping

The following diagram illustrates how natural-language requests and internal graph states flow through the delivery and export pipeline into concrete code modules and user-facing artifacts.

### Delivery and Export Pipeline Flow
```mermaid
graph TD
    Graph["AuditedResearchGraph"] --> ExportWorkbook["export_workbook.py"]
    Graph --> ExportMarketWorkbook["export_product_market_workbook.py"]
    
    ExportWorkbook --> XLSX["XLSX / CSV Workbooks"]
    ExportMarketWorkbook --> MarketSheets["Market Matrix Sheets"]
    
    Graph --> ExportMarkdown["export_superleads_markdown.py"]
    ExportMarkdown --> SafeText["_safe_text() & _md_escape()"]
    SafeText --> Footer["superleads_user_guidance.py"]
    
    Footer --> Validator["validate_superleads_user_visible_output.py"]
    Validator --> UserMarkdown["User-Visible Markdown Report"]
    
    style Graph fill:#f9f,stroke:#333,stroke-width:2px
    style ExportMarkdown fill:#f9f,stroke:#333,stroke-width:2px
    style Validator fill:#f9f,stroke:#333,stroke-width:2px
    style UserMarkdown fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** `scripts/export_superleads_markdown.py:1-48`, `scripts/export_workbook.py:1-41`, `evals/cases/superleads_markdown_delivery_cases.json:1-5`

---

